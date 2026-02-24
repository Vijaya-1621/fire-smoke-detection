import os
import torch
from torchvision import models, transforms
from PIL import Image
import torch.nn as nn

DEVICE = torch.device("cpu")

# Load model
model = models.resnet18(weights=None)
model.fc = nn.Linear(model.fc.in_features, 3)
model.load_state_dict(torch.load("models/baseline_resnet18.pth", map_location=DEVICE))
model.eval()

classes = ["fire", "normal", "smoke"]

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

SMOKE_LIKE_DIR = "dataset/smoke_like"

counts = {c: 0 for c in classes}
total = 0

print("🔥 Evaluating smoke_like images...\n")

for img_name in os.listdir(SMOKE_LIKE_DIR):
    if not img_name.lower().endswith((".jpg", ".jpeg", ".png")):
        continue

    img_path = os.path.join(SMOKE_LIKE_DIR, img_name)
    image = Image.open(img_path).convert("RGB")
    image = transform(image).unsqueeze(0)

    with torch.no_grad():
        output = model(image)
        pred = torch.argmax(output, 1).item()
        counts[classes[pred]] += 1
        total += 1

print("📊 Smoke-like prediction distribution:")
for cls, cnt in counts.items():
    print(f"{cls:7s}: {cnt}")

print(f"\nTotal smoke_like images tested: {total}")
