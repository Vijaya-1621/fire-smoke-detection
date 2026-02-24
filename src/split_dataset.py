print("🚀 split_dataset.py STARTED")

import os
import shutil
import random

random.seed(42)

SOURCE_DIR = "dataset"
TARGET_DIR = "dataset_split"

SPLITS = {
    "train": 0.7,
    "val": 0.15,
    "test": 0.15
}

CLASSES = ["fire", "smoke", "normal"]
IMG_EXT = (".jpg", ".jpeg", ".png")

def ensure_dirs():
    for split in SPLITS:
        for cls in CLASSES:
            os.makedirs(os.path.join(TARGET_DIR, split, cls), exist_ok=True)

def list_images(path):
    if not os.path.exists(path):
        return []
    return [
        os.path.join(path, f)
        for f in os.listdir(path)
        if f.lower().endswith(IMG_EXT)
    ]

def split_and_copy(files, cls):
    if len(files) == 0:
        print(f"⚠️ No images found for {cls}")
        return

    random.shuffle(files)
    n = len(files)

    t = int(n * SPLITS["train"])
    v = t + int(n * SPLITS["val"])

    split_map = {
        "train": files[:t],
        "val": files[t:v],
        "test": files[v:]
    }

    for split, imgs in split_map.items():
        for img in imgs:
            shutil.copy2(
                img,
                os.path.join(TARGET_DIR, split, cls, os.path.basename(img))
            )

def main():
    ensure_dirs()

    fire = list_images(os.path.join(SOURCE_DIR, "fire"))
    smoke = list_images(os.path.join(SOURCE_DIR, "smoke"))
    normal = list_images(os.path.join(SOURCE_DIR, "normal"))

    split_and_copy(fire, "fire")
    split_and_copy(smoke, "smoke")
    split_and_copy(normal, "normal")

    print("✅ dataset_split created")
    print(f"Fire       : {len(fire)}")
    print(f"Smoke      : {len(smoke)}")
    print(f"Normal     : {len(normal)}")

if __name__ == "__main__":
    main()
