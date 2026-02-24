import cv2
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

VIDEO_PATH = os.path.join(BASE_DIR, "..", "sample_frames", "video", "smoke.mp4")
OUTPUT_DIR = os.path.join(BASE_DIR, "..", "sample_frames", "frames")

FRAME_GAP = 1

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Video exists:", os.path.exists(VIDEO_PATH))

cap = cv2.VideoCapture(VIDEO_PATH)
print("Video opened:", cap.isOpened())

total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print("Total frames reported:", total_frames)

count = 0
saved = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    if count % FRAME_GAP == 0:
        frame_name = f"frame_{saved:04d}.jpg"
        out_path = os.path.join(OUTPUT_DIR, frame_name)

        if cv2.imwrite(out_path, frame):
            saved += 1
        else:
            print("❌ Failed to write:", out_path)

    count += 1

cap.release()

print(f"✅ Extracted {saved} frames into {OUTPUT_DIR}")