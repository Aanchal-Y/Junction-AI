"""Recent searches controller — protected."""
from flask import g, request, jsonify
from models import recent_search_model as M
from middleware.validation import sanitize


def list_searches():
    return jsonify({"searches": M.list_for_user(g.user["id"], limit=10)})


def add_search():
    data = request.get_json(silent=True) or {}
    query = sanitize(data.get("query", ""))
    if not query:
        return jsonify({"error": "query required"}), 400
    lat = data.get("lat")
    lon = data.get("lon")
    try:
        lat = float(lat) if lat is not None else None
        lon = float(lon) if lon is not None else None
    except (TypeError, ValueError):
        lat = lon = None
    sid = M.add(g.user["id"], query, lat, lon)
    return jsonify({"ok": True, "id": sid}), 201


def clear_searches():
    M.clear_for_user(g.user["id"])
    return jsonify({"ok": True})
