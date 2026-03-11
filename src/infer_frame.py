import torch
import cv2
from torchvision import transforms, models
from PIL import Image
import os

CLASSES = ["fire", "smoke", "normal"]

DEVICE = "cpu"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "..", "models", "baseline_resnet18.pth")

# -------------------------------
# Load Model
# -------------------------------

model = models.resnet18(weights=None)
model.fc = torch.nn.Linear(model.fc.in_features, len(CLASSES))

model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# -------------------------------
# Image Transform
# -------------------------------

transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485,0.456,0.406],
        std=[0.229,0.224,0.225]
    )
])


# -------------------------------
# Prediction Function
# -------------------------------

def predict_frame(frame):

    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img)

    img = transform(img).unsqueeze(0)

    with torch.no_grad():
        logits = model(img)
        probs = torch.softmax(logits, dim=1)[0]

    idx = torch.argmax(probs).item()

    label = CLASSES[idx]
    confidence = probs[idx].item()

    return label, confidence                       