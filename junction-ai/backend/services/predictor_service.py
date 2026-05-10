"""Congestion predictor — exponential smoothing + linear trend forecasting."""
import statistics


class CongestionPredictor:
    ALPHA = 0.4

    def predict(self, history: list) -> dict:
        if not history:
            return self._empty()

        series = [(h.get("N", 0) + h.get("S", 0) + h.get("E", 0) + h.get("W", 0)) / 4
                  for h in history]

        if len(series) < 3:
            cur = series[-1]
            return {"now": round(cur, 3), "in_5min": round(cur, 3),
                    "in_10min": round(cur, 3), "in_15min": round(cur, 3),
                    "trend": "stable", "confidence": 0.4,
                    "history_points": len(series), "series": [round(v, 3) for v in series]}

        # Exponential smoothing
        smooth = series[0]
        for v in series[1:]:
            smooth = self.ALPHA * v + (1 - self.ALPHA) * smooth

        # Linear trend (last 12)
        recent = series[-12:]
        n = len(recent)
        xs = list(range(n))
        mx = sum(xs) / n
        my = sum(recent) / n
        num = sum((xs[i] - mx) * (recent[i] - my) for i in range(n))
        den = sum((x - mx) ** 2 for x in xs) or 1
        slope = num / den

        def step(k):
            return round(max(0.0, min(1.0, smooth + slope * k)), 3)

        if slope > 0.012:   trend = "rising"
        elif slope < -0.012: trend = "falling"
        else:                trend = "stable"

        try:
            var = statistics.pvariance(recent)
        except statistics.StatisticsError:
            var = 0
        confidence = round(max(0.3, min(0.95, 1 - var * 4)), 2)

        return {
            "now": round(series[-1], 3),
            "in_5min": step(5), "in_10min": step(10), "in_15min": step(15),
            "trend": trend, "slope": round(slope, 4),
            "confidence": confidence, "history_points": len(series),
            "series": [round(v, 3) for v in series[-30:]],
        }

    def _empty(self):
        return {"now": 0, "in_5min": 0, "in_10min": 0, "in_15min": 0,
                "trend": "unknown", "confidence": 0, "history_points": 0, "series": []}
