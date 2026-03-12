import cv2 
import os
from datetime import datetime
import pygame
from collections import deque
import threading
import time
from infer_frame import predict_frame
from flame_utils import get_flame_area
from telegram_notifier import send_telegram_alert
from notifier import send_alert
from location_service import get_live_location


# -------------------------------
# Siren setup
# -------------------------------

siren_on = False
siren_available = False

try:
    pygame.mixer.init()

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SIREN_PATH = os.path.join(BASE_DIR, "..", "siren.wav")

    pygame.mixer.music.load(SIREN_PATH)
    pygame.mixer.music.set_volume(1.0)

    siren_available = True
    print("🔊 Siren system ready")

except Exception as e:
    print("⚠ Audio not available:", e)


# -------------------------------
# Background alert function
# -------------------------------

def send_alert_thread(video_path, confidence):

    try:
        lat, lng, city, emails = get_live_location()
        maps_link = f"https://maps.google.com/?q={lat},{lng}"

        send_alert(
        video_path=video_path,
        accuracy=confidence * 100,
        location_text=city,
        to_emails=emails
        )

        message = f"""
🔥 FIRE EMERGENCY ALERT

Confidence: {confidence*100:.2f}%

Location:
{maps_link}

City: {city}
"""

        send_telegram_alert(message, video_path)

        print("📧 Email alert sent successfully")

    except Exception as e:
        print("❌ Email failed:", e)


# -------------------------------
# Webcam
# -------------------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open webcam")
    exit()

print("🚀 Fire Monitoring Started")
print("Press q to exit")


# -------------------------------
# Recording parameters
# -------------------------------

FPS = 20
PRE_RECORD_SECONDS = 15
POST_RECORD_SECONDS = 15

buffer_size = FPS * PRE_RECORD_SECONDS
frame_buffer = deque(maxlen=buffer_size)

post_record_frames = 0


# -------------------------------
# Recording setup
# -------------------------------

fourcc = cv2.VideoWriter_fourcc(*'XVID')

video_writer = None
recording = False
current_video_path = None
fire_event_active = False
alert_sent = False
last_record_time = 0
RECORD_COOLDOWN = 60   # seconds
# -------------------------------
# Detection variables
# -------------------------------

frame_count = 0
label = "normal"
confidence = 0.0

critical_frames = 0
CRITICAL_THRESHOLD = 12
flame_history = []
FLICKER_WINDOW = 6

# -------------------------------
# Main loop
# -------------------------------

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.resize(frame, (640, 480))

    frame_buffer.append(frame.copy())

    frame_count += 1


    # CNN prediction
    if frame_count % 3 == 0:
        label, confidence = predict_frame(frame)


    # Flame detection
    flame_area, frame_area = get_flame_area(frame)

    relative_area = flame_area / frame_area if frame_area > 0 else 0
    # store flame history
    flame_history.append(relative_area)

    if len(flame_history) > FLICKER_WINDOW:
        flame_history.pop(0)
    # Detect flame flicker
    flicker_detected = False

    if len(flame_history) == FLICKER_WINDOW:

        variation = max(flame_history) - min(flame_history)

        # fire flickers, sun does not
        if variation > 0.002:
            flicker_detected = True
    # Improve detection
    if flame_area > 1500:
        relative_area = max(relative_area, 0.03)

    if label == "fire" and confidence > 0.75:
        relative_area = max(relative_area, 0.05)


    # Severity estimation
    if label == "fire" and confidence > 0.70 and relative_area > 0.003:

        if relative_area < 0.02:
            severity = "MEDIUM"
        else:
            severity = "CRITICAL"

    else:
        severity = "LOW"


    # Stable fire detection
    if severity == "CRITICAL" and label == "fire" and confidence > 0.80:
        critical_frames += 1
    else:
        critical_frames = 0


    # reset event when fire disappears
    if severity != "CRITICAL" and not recording:
        fire_event_active = False
        alert_sent = False

    # Start recording when fire stable
    if (critical_frames >= CRITICAL_THRESHOLD and not fire_event_active and not recording and relative_area>0.02):
        fire_event_active = True

        if siren_available and not siren_on:
            pygame.mixer.music.play(-1)
            siren_on = True

        os.makedirs("recordings", exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        current_video_path = f"recordings/emergency_{timestamp}.avi"

        video_writer = cv2.VideoWriter(
            current_video_path,
            fourcc,
            FPS,
            (frame.shape[1], frame.shape[0])
        )

        # write 15 sec before fire
        for bf in frame_buffer:
            video_writer.write(bf)

        recording = True
        post_record_frames = FPS * POST_RECORD_SECONDS

        print("🔴 Recording started")

        # send alerts in background
        if not alert_sent:

            threading.Thread(
                target=send_alert_thread,
                args=(current_video_path, confidence),
                daemon=True
            ).start()

            alert_sent = True


    # Recording control
    if recording:

        if post_record_frames > 0:
            video_writer.write(frame)
            post_record_frames -= 1

        else:
            video_writer.release()
            recording = False

            if siren_available and siren_on:
                pygame.mixer.music.stop()
                siren_on = False

            print("🟢 Recording finished (30 sec clip)")


    # Display status

    if severity == "CRITICAL":
        text = "EMERGENCY FIRE"
        color = (0,0,255)

    elif severity == "MEDIUM":
        text = "FIRE WARNING"
        color = (0,165,255)

    else:
        text = "NORMAL"
        color = (0,255,0)


    cv2.putText(frame,
                f"{text} | Conf: {confidence:.2f}",
                (20,40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                color,
                3)

    cv2.putText(frame,
                f"Flame Area: {relative_area*100:.2f}%",
                (20,80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2)

    cv2.putText(frame,
                f"Severity: {severity}",
                (20,120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2)


    cv2.imshow("CCTV Fire Monitoring System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()

if recording:
    video_writer.release()

if siren_available:
    pygame.mixer.music.stop()

cv2.destroyAllWindows()