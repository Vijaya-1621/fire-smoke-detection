from collections import deque

class TemporalAnalyzer:

    def __init__(self, window=10, fire_thresh=0.75, smoke_thresh=0.6):
        self.window = window
        self.fire_thresh = fire_thresh
        self.smoke_thresh = smoke_thresh

        self.history = deque(maxlen=window)
        self.area_history = deque(maxlen=window)

    def update(self, label, confidence, relative_area):
        self.history.append((label, confidence))
        self.area_history.append(relative_area)

    def get_alert_level(self):

        fire_score = 0
        smoke_score = 0

        for label, conf in self.history:
            if label == "fire" and conf >= self.fire_thresh:
                fire_score += conf

            if label == "smoke" and conf >= self.smoke_thresh:
                smoke_score += conf

        # Smoke warning
        if smoke_score >= 3.0:
            return 1

        fire_detected = fire_score >= 3.0

        # Emergency logic (sustained growth + large area)
        if fire_detected and len(self.area_history) >= 10:

            areas = list(self.area_history)

            first_avg = sum(areas[:5]) / 5
            last_avg = sum(areas[-5:]) / 5

            growth_ratio = (last_avg - first_avg) / (first_avg + 1e-6)

            # Block tiny flames (candle)
            if first_avg < 0.01:
                return 2

            # Real emergency
            if last_avg > 0.05 and growth_ratio > 0.5:
                return 3

        if fire_detected:
            return 2

        return 0