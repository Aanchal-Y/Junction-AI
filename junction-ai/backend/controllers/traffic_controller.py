"""
Traffic controller — junction snapshots, signal plans, forecasting, emergency.
Supports multi-city via city_key path param.
"""
from flask import request, jsonify
import time
import threading
import math as _m
import random as _r
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import Config
from data import junctions_data as J
from services.tomtom_service import TomTomService
from services.traffic_ai_service import SignalOptimizer, EmergencyRouter
from services.predictor_service import CongestionPredictor


# ─── Singletons ────────────────────────────────────────────────────────
tomtom = TomTomService(Config.TOMTOM_API_KEY)
optimizer = SignalOptimizer()
predictor = CongestionPredictor()
emergency_router = EmergencyRouter()


# In-memory junction state — keyed by junction id (unique across all cities)
junction_state: dict[str, dict] = {}
_state_lock = threading.RLock()


def _seed_history(jid: str):
    base = 0.3 + (hash(jid) % 100) / 250
    now = time.time()
    out = []
    for k in range(20):
        wave = 0.08 * _m.sin(k / 3.0)
        jit = _r.uniform(-0.04, 0.04)
        v = max(0.05, min(0.95, base + wave + jit))
        out.append({"ts": now - (20 - k) * 30, "N": v, "S": v * 0.95,
                    "E": v * 1.05, "W": v * 0.92})
    return out


def _ensure_state(jid: str):
    with _state_lock:
        if jid not in junction_state:
            junction_state[jid] = {
                "history": _seed_history(jid),
                "last_update": 0,
                "emergency_active": False,
                "emergency_direction": None,
                "current_phase": "NS",
                "phase_start": time.time(),
                "signal_plan": optimizer.default_plan(),
            }
        return junction_state[jid]


def _refresh_junction(city_key: str, jid: str) -> dict:
    j = J.get_junction(city_key, jid)
    if not j:
        return {}
    state = _ensure_state(jid)

    densities = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(tomtom.flow, point["lat"], point["lon"]): direction for direction, point in j["approaches"].items()}
        for fut in as_completed(futures):
            direction = futures[fut]
            flow = fut.result()
            densities[direction] = flow["density"]
            densities[f"{direction}_speed"] = flow["speed"]
            densities[f"{direction}_free"] = flow["free_flow"]

    sample = {"ts": time.time(), "N": densities.get("N", 0), "S": densities.get("S", 0),
              "E": densities.get("E", 0), "W": densities.get("W", 0)}
    state["history"].append(sample)
    state["history"] = state["history"][-120:]

    plan = optimizer.optimize(densities, emergency=state["emergency_active"],
                              emergency_direction=state["emergency_direction"])
    state["signal_plan"] = plan
    state["last_update"] = time.time()

    forecast = predictor.predict(state["history"])

    avg = sum(densities.get(d, 0) for d in ["N", "S", "E", "W"]) / 4
    if avg > 0.75:   status = "CRITICAL"
    elif avg > 0.5:  status = "HEAVY"
    elif avg > 0.25: status = "MODERATE"
    else:            status = "FLOWING"

    return {
        "id": jid, "name": j["name"],
        "city": city_key, "city_name": j["city_name"],
        "lat": j["lat"], "lon": j["lon"],
        "densities": densities, "signal_plan": plan, "forecast": forecast,
        "status": status, "avg_density": round(avg, 3),
        "emergency_active": state["emergency_active"],
        "emergency_direction": state["emergency_direction"],
        "current_phase": state["current_phase"],
        "phase_elapsed": round(time.time() - state["phase_start"], 1),
        "last_update": state["last_update"],
    }


# ─── Public controller methods ─────────────────────────────────────────
def list_cities_handler():
    return jsonify({"cities": J.list_cities()})


def list_junctions_handler(city_key):
    if not J.get_city(city_key):
        return jsonify({"error": "unknown city"}), 404
    return jsonify({
        "city": J.get_city(city_key)["name"],
        "city_key": city_key,
        "center": J.get_city(city_key)["center"],
        "zoom": J.get_city(city_key)["zoom"],
        "junctions": J.list_junctions(city_key),
    })


def junction_detail_handler(city_key, jid):
    data = _refresh_junction(city_key, jid)
    if not data:
        return jsonify({"error": "junction not found"}), 404
    return jsonify(data)


def junction_snapshot_handler(city_key, jid):
    j = J.get_junction(city_key, jid)
    if not j:
        return jsonify({"error": "not found"}), 404
    state = _ensure_state(jid)
    return jsonify({
        "id": jid, "city": city_key,
        "current_phase": state["current_phase"],
        "phase_elapsed": round(time.time() - state["phase_start"], 1),
        "signal_plan": state["signal_plan"],
        "emergency_active": state["emergency_active"],
    })


def emergency_handler(city_key, jid):
    j = J.get_junction(city_key, jid)
    if not j:
        return jsonify({"error": "not found"}), 404
    body = request.get_json(silent=True) or {}
    state = _ensure_state(jid)
    state["emergency_active"] = bool(body.get("active", True))
    state["emergency_direction"] = body.get("direction", "N")
    if state["emergency_active"]:
        state["current_phase"] = state["emergency_direction"]
        state["phase_start"] = time.time()
    else:
        # User requested to clear the emergency; properly revert to normal phase
        if state["current_phase"] not in ["NS", "EW"]:
            state["current_phase"] = "NS"
            state["phase_start"] = time.time()
    return jsonify({
        "ok": True,
        "emergency_active": state["emergency_active"],
        "emergency_direction": state["emergency_direction"],
        "route": emergency_router.route(j, state["emergency_direction"]),
    })


def overview_handler(city_key):
    if not J.get_city(city_key):
        return jsonify({"error": "unknown city"}), 404
    out = []
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        junctions = J.list_junctions(city_key)
        # Using executor.map to preserve order
        results = executor.map(lambda j: _refresh_junction(city_key, j["id"]), junctions)
        
        for d in results:
            if not d: continue
            out.append({
                "id": d["id"], "name": d["name"], "lat": d["lat"], "lon": d["lon"],
                "status": d["status"], "avg_density": d["avg_density"],
                "emergency_active": d["emergency_active"],
            })
            
    return jsonify({
        "city_key": city_key,
        "city_name": J.get_city(city_key)["name"],
        "junctions": out,
        "center": J.get_city(city_key)["center"],
        "zoom": J.get_city(city_key)["zoom"]
    })


def metrics_handler(city_key):
    if not J.get_city(city_key):
        return jsonify({"error": "unknown city"}), 404

    junctions = J.list_junctions(city_key)
    total = 0
    crit = heavy = flowing = mod = 0
    emergencies = 0
    for j in junctions:
        state = _ensure_state(j["id"])
        if not state["history"]:
            continue
        s = state["history"][-1]
        d = (s["N"] + s["S"] + s["E"] + s["W"]) / 4
        total += d
        if d > 0.75:   crit += 1
        elif d > 0.5:  heavy += 1
        elif d > 0.25: mod += 1
        else:          flowing += 1
        if state["emergency_active"]:
            emergencies += 1

    n = max(1, len(junctions))
    avg = total / n
    ai_wait = 18 + avg * 22
    fixed_wait = 35 + avg * 45
    saved = max(0, round((fixed_wait - ai_wait) / fixed_wait * 100, 1))
    return jsonify({
        "city_key": city_key,
        "city_name": J.get_city(city_key)["name"],
        "total_junctions": len(junctions),
        "critical": crit, "heavy": heavy, "moderate": mod, "flowing": flowing,
        "emergencies": emergencies,
        "avg_density": round(avg, 3),
        "ai_wait_avg": round(ai_wait, 1),
        "fixed_wait_avg": round(fixed_wait, 1),
        "saved_pct": saved,
        "throughput_per_hour": int(1800 - avg * 900),
    })


# ─── Background phase ticker (started by app.py) ───────────────────────
def phase_ticker():
    while True:
        time.sleep(1)
        now = time.time()
        with _state_lock:
            for jid, state in junction_state.items():
                plan = state["signal_plan"]
                if state["emergency_active"]:
                    state["current_phase"] = state["emergency_direction"] or "N"
                    continue
                phase = state["current_phase"]
                elapsed = now - state["phase_start"]
                green = plan["green_NS"] if phase == "NS" else plan["green_EW"]
                if elapsed >= green:
                    state["current_phase"] = "EW" if phase == "NS" else "NS"
                    state["phase_start"] = now


def start_phase_ticker():
    threading.Thread(target=phase_ticker, daemon=True).start()
