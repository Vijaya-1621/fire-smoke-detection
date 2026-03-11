# src/temporal_logic.py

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

        fire_frames = 0
        smoke_frames = 0

        # -------------------------------
        # Count stable detections
        # -------------------------------

        for label, conf in self.history:
            if label == "fire" and conf >= self.fire_thresh:
                fire_frames += 1

            if label == "smoke" and conf >= self.smoke_thresh:
                smoke_frames += 1

        # -------------------------------
        # Smoke Warning
        # -------------------------------

        if smoke_frames >= int(self.window * 0.5):
            return 1

        fire_detected = fire_frames >= int(self.window * 0.6)

        # -------------------------------
        # Emergency Logic (Stable Version)
        # -------------------------------

        if fire_detected and len(self.area_history) >= self.window:

            areas = list(self.area_history)

            # Average first half and last half
            first_avg = sum(areas[:self.window // 2]) / (self.window // 2)
            last_avg = sum(areas[self.window // 2:]) / (self.window // 2)

            growth_ratio = (last_avg - first_avg) / (first_avg + 1e-6)

            # --------------------------------------------------
            # 1️⃣ Block tiny flames (even if zoomed)
            # --------------------------------------------------
            if last_avg < 0.08:
                return 2

            # --------------------------------------------------
            # 2️⃣ Detect sudden spike (camera zoom detection)
            # --------------------------------------------------
            max_jump = max(
                abs(areas[i] - areas[i - 1])
                for i in range(1, len(areas))
            )

            if max_jump > 0.05:
                # Sudden area jump = camera movement
                return 2

            # --------------------------------------------------
            # 3️⃣ Real Emergency Condition
            # --------------------------------------------------
            if last_avg > 0.12 and growth_ratio > 0.6:
                return 3

        # -------------------------------
        # Fire Warning
        # -------------------------------

        if fire_detected:
            return 2

        return 0