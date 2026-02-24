import cv2
import os
import time
from datetime import datetime
import pygame

from infer_frame import predict_frame
from temporal_logic import TemporalAnalyzer
from flame_utils import get_flame_area


# -------------------------------
# Configuration
# -------------------------------

MIN_RECORD_SECONDS = 20   # Minimum emergency recording duration


# -------------------------------
# Initialize Analyzer
# -------------------------------

analyzer = TemporalAnalyzer(
    window=10,
    fire_thresh=0.75,
    smoke_thresh=0.6
)


# -------------------------------
# Initialize Siren
# -------------------------------

pygame.mixer.init()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIREN_PATH = os.path.join(BASE_DIR, "..", "siren.wav")

pygame.mixer.music.load(SIREN_PATH)
pygame.mixer.music.set_volume(1.0)

siren_on = False


# -------------------------------
# Recording Variables
# -------------------------------

recording = False
video_writer = None
recording_start_time = None


# -------------------------------
# Open Webcam
# -------------------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open webcam")
    exit()

print("🚀 Real-time CCTV Fire Monitoring Started")
print("Press 'q' to quit")


# -------------------------------
# State Variables
# -------------------------------

current_state = 0
state_lock_frames = 0


while True:
    ret, frame = cap.read()
    if not ret:
        break

    temp_path = "temp_frame.jpg"
    cv2.imwrite(temp_path, frame)

    label, confidence = predict_frame(temp_path)

    flame_area, frame_area = get_flame_area(temp_path)
    relative_area = flame_area / frame_area if frame_area > 0 else 0

    analyzer.update(label, confidence, relative_area)
    level = analyzer.get_alert_level()

    # -------------------------------
    # Hysteresis
    # -------------------------------

    if level == 3:
        current_state = 3
        state_lock_frames = 45

    elif state_lock_frames > 0:
        state_lock_frames -= 1
        level = current_state

    else:
        current_state = level

    level = current_state


    # -------------------------------
    # Alert Handling
    # -------------------------------

    if level == 0:
        text = "NORMAL"
        color = (0, 255, 0)

        if siren_on:
            pygame.mixer.music.stop()
            siren_on = False

    elif level == 1:
        text = "SMOKE WARNING"
        color = (0, 255, 255)

        if siren_on:
            pygame.mixer.music.stop()
            siren_on = False

    elif level == 2:
        text = "FIRE WARNING"
        color = (0, 165, 255)

        if siren_on:
            pygame.mixer.music.stop()
            siren_on = False

    else:
        text = "EMERGENCY FIRE"
        color = (0, 0, 255)

        # Start Siren
        if not siren_on:
            pygame.mixer.music.play(-1)
            siren_on = True

            # Save snapshot
            os.makedirs("alerts", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            cv2.imwrite(f"alerts/emergency_{timestamp}.jpg", frame)

        # Start Recording
        if not recording:
            os.makedirs("recordings", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_path = f"recordings/emergency_{timestamp}.avi"

            fourcc = cv2.VideoWriter_fourcc(*"XVID")
            video_writer = cv2.VideoWriter(
                video_path,
                fourcc,
                20.0,
                (frame.shape[1], frame.shape[0])
            )

            recording = True
            recording_start_time = time.time()
            print("🎥 Recording started:", video_path)


    # -------------------------------
    # Recording Logic (Minimum Duration)
    # -------------------------------

    if recording:
        video_writer.write(frame)

        elapsed = time.time() - recording_start_time

        # Stop only if fire ended AND minimum duration reached
        if level != 3 and elapsed >= MIN_RECORD_SECONDS:
            video_writer.release()
            recording = False
            print("⛔ Recording stopped")


    # -------------------------------
    # Overlay Text
    # -------------------------------

    cv2.putText(
        frame,
        f"{text} | Conf: {confidence:.2f}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        color,
        3
    )

    cv2.putText(
        frame,
        f"Flame Area: {relative_area*100:.2f}%",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        color,
        2
    )

    cv2.imshow("CCTV Fire Monitoring System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


# -------------------------------
# Cleanup
# -------------------------------

if recording:
    video_writer.release()

pygame.mixer.music.stop()
cap.release()
cv2.destroyAllWindows()