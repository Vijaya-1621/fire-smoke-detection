import os
import shutil
from datetime import datetime

from infer_frame import predict_frame
from temporal_logic import TemporalAnalyzer
from flame_utils import get_flame_area



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRAME_DIR = os.path.join(BASE_DIR, "..", "sample_frames", "frames")
analyzer = TemporalAnalyzer(
    window=10,
    fire_thresh=0.75,
    smoke_thresh=0.6
)

print("🚀 System started (Frame-level inference)...")

final_level = 0
last_warning_frame = -50
frame_index = 0


for frame_name in sorted(os.listdir(FRAME_DIR)):

    if not frame_name.lower().endswith((".jpg", ".png", ".jpeg")):
        continue

    frame_index += 1
    frame_path = os.path.join(FRAME_DIR, frame_name)

    # 🔥 CNN prediction
    label, confidence = predict_frame(frame_path)

    # 🔥 Flame area calculation
    flame_area, frame_area = get_flame_area(frame_path)
    relative_area = flame_area / frame_area if frame_area > 0 else 0

    # 🔥 Update temporal analyzer
    analyzer.update(label, confidence, relative_area)
    level = analyzer.get_alert_level()

    print(
        f"{frame_name} → {label} ({confidence:.2f}) | "
        f"Relative Area: {relative_area:.4f}"
    )

    # Track highest level
    if level > final_level:
        final_level = level

    # 🚨 EMERGENCY
    if level == 3:
        print("🚨 EMERGENCY: RAPIDLY GROWING FIRE")

        os.makedirs("alerts", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_path = f"alerts/fire_alert_{timestamp}.jpg"

        shutil.copy(frame_path, save_path)
        print(f"📸 Snapshot saved at: {save_path}")
        break

    # ⚠ FIRE WARNING
    elif level == 2 and frame_index - last_warning_frame > 20:
        print("⚠ WARNING: FIRE DETECTED")
        last_warning_frame = frame_index

    # 🌫 SMOKE WARNING
    elif level == 1 and frame_index - last_warning_frame > 20:
        print("⚠ WARNING: PERSISTENT SMOKE DETECTED")
        last_warning_frame = frame_index


# ===============================
# FINAL DECISION
# ===============================

print("\n========== FINAL RESULT ==========")

if final_level == 3:
    print("🚨 FINAL STATUS: EMERGENCY FIRE")
elif final_level == 2:
    print("⚠ FINAL STATUS: FIRE WARNING")
elif final_level == 1:
    print("⚠ FINAL STATUS: SMOKE WARNING")
else:
    print("✅ FINAL STATUS: NORMAL")

print("==================================")
print("✅ System finished.")
