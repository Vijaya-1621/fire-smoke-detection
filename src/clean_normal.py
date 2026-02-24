import os
import shutil

SRC_DIR = "dataset_split/train/normal"
DEST_DIR = "dataset/smoke_like"

os.makedirs(DEST_DIR, exist_ok=True)

keywords = [
    "fog", "haze", "steam", "smoke",
    "factory", "dust", "mist", "light"
]

moved = 0

for img in os.listdir(SRC_DIR):
    img_lower = img.lower()
    if any(k in img_lower for k in keywords):
        src_path = os.path.join(SRC_DIR, img)
        dst_path = os.path.join(DEST_DIR, img)
        shutil.move(src_path, dst_path)
        moved += 1

print(f"✅ Moved {moved} images to dataset/smoke_like")

