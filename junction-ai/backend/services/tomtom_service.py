"""TomTom Traffic API client. Falls back to a realistic simulation if no key / API down."""
import requests
import time
import math
import random


class TomTomService:
    BASE_FLOW = "https://api.tomtom.com/traffic/services/4/flowSegmentData/relative0/10/json"

    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self._cache = {}
        self._ttl = 30  # TomTom updates ~once/min, 30s cache fine

    def flow(self, lat: float, lon: float) -> dict:
        """Return density 0-1 + speed metrics for a given point."""
        key = f"{lat:.5f},{lon:.5f}"
        cached = self._cache.get(key)
        if cached and time.time() - cached[0] < self._ttl:
            return cached[1]

        if not self.api_key:
            payload = self._simulated(lat, lon)
            self._cache[key] = (time.time(), payload)
            return payload

        try:
            r = requests.get(
                self.BASE_FLOW,
                params={"key": self.api_key, "point": f"{lat},{lon}"},
                timeout=4,
            )
            if r.status_code == 200:
                d = r.json().get("flowSegmentData", {})
                cs = d.get("currentSpeed", 1) or 1
                fs = d.get("freeFlowSpeed", 1) or 1
                density = max(0.0, min(1.0, 1 - (cs / fs)))
                payload = {
                    "density": round(density, 3),
                    "speed": cs,
                    "free_flow": fs,
                    "confidence": d.get("confidence", 0),
                    "source": "tomtom",
                }
                self._cache[key] = (time.time(), payload)
                return payload
        except Exception:
            pass

        payload = self._simulated(lat, lon)
        self._cache[key] = (time.time(), payload)
        return payload

    def _simulated(self, lat: float, lon: float) -> dict:
        """Time-of-day curve + per-point variation when API unavailable."""
        hr = (time.time() / 3600) % 24
        morning = math.exp(-((hr - 9) ** 2) / 4)
        evening = math.exp(-((hr - 18) ** 2) / 4)
        base = 0.20 + 0.55 * max(morning, evening)
        seed = (lat * 1000 + lon * 1000) % 100 / 100
        jitter = random.uniform(-0.12, 0.12) + (seed - 0.5) * 0.2
        density = max(0.05, min(0.97, base + jitter))
        free = 60
        speed = max(5, free * (1 - density))
        return {
            "density": round(density, 3),
            "speed": round(speed, 1),
            "free_flow": free,
            "confidence": 0.85,
            "source": "simulated",
        }
