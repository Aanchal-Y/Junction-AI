"""AI signal optimizer (density-weighted Webster) + emergency vehicle router."""


class SignalOptimizer:
    MIN_GREEN = 12
    MAX_GREEN = 60
    AMBER = 3

    def default_plan(self) -> dict:
        return {"green_NS": 25, "green_EW": 25, "amber": self.AMBER,
                "cycle": 56, "ratio_NS": 0.5, "confidence": 0.5, "reason": "default"}

    def optimize(self, densities: dict, emergency: bool = False, emergency_direction=None) -> dict:
        n = densities.get("N", 0.5); s = densities.get("S", 0.5)
        e = densities.get("E", 0.5); w = densities.get("W", 0.5)
        ns_d = (n + s) / 2
        ew_d = (e + w) / 2

        if emergency and emergency_direction in ("N", "S", "NS"):
            return {"green_NS": self.MAX_GREEN, "green_EW": self.MIN_GREEN, "amber": self.AMBER,
                    "cycle": self.MAX_GREEN + self.MIN_GREEN + 2 * self.AMBER, "ratio_NS": 0.85,
                    "confidence": 1.0, "reason": "emergency_NS"}
        if emergency and emergency_direction in ("E", "W", "EW"):
            return {"green_NS": self.MIN_GREEN, "green_EW": self.MAX_GREEN, "amber": self.AMBER,
                    "cycle": self.MAX_GREEN + self.MIN_GREEN + 2 * self.AMBER, "ratio_NS": 0.15,
                    "confidence": 1.0, "reason": "emergency_EW"}

        total = ns_d + ew_d
        if total < 0.05:
            return self.default_plan()

        ratio_ns = ns_d / total
        green_ns = self.MIN_GREEN + (self.MAX_GREEN - self.MIN_GREEN) * ratio_ns
        green_ew = self.MIN_GREEN + (self.MAX_GREEN - self.MIN_GREEN) * (1 - ratio_ns)
        load = 0.7 + 0.6 * total
        green_ns *= load / 1.3
        green_ew *= load / 1.3

        green_ns = max(self.MIN_GREEN, min(self.MAX_GREEN, round(green_ns)))
        green_ew = max(self.MIN_GREEN, min(self.MAX_GREEN, round(green_ew)))

        return {"green_NS": green_ns, "green_EW": green_ew, "amber": self.AMBER,
                "cycle": green_ns + green_ew + 2 * self.AMBER, "ratio_NS": round(ratio_ns, 2),
                "confidence": round(0.6 + 0.4 * min(1, total), 2), "reason": "ai_adaptive"}


class EmergencyRouter:
    def route(self, junction: dict, direction: str) -> dict:
        return {
            "junction_id": junction["id"],
            "direction": direction,
            "action": "GREEN_WAVE",
            "clear_path_seconds": 25,
            "approach_point": junction.get("approaches", {}).get(direction, {}),
            "instructions": [
                f"Pre-empt {direction} approach to GREEN",
                "Hold opposing phases on RED",
                "Suppress conflicting pedestrian phases",
                "Clear downstream junction within 25s",
            ],
        }
