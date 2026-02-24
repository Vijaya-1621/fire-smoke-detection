# src/infer_frame.py
import torch
from torchvision import transforms, models
from PIL import Image

DEVICE = "cpu"
MODEL_PATH = "../models/baseline_resnet18.pth"
CLASSES = ["fire", "normal", "smoke"]

# Load model
model = models.resnet18(weights=None)
model.fc = torch.nn.Linear(model.fc.in_features, len(CLASSES))
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# Image preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

def predict_frame(image_path):
    """
    Input: image path
    Output: (label, confidence)
    """
    img = Image.open(image_path).convert("RGB")
    img = transform(img).unsqueeze(0)  # (1, C, H, W)

    with torch.no_grad():
        logits = model(img)
        probs = torch.softmax(logits, dim=1)[0]

    idx = torch.argmax(probs).item()
    label = CLASSES[idx]
    confidence = probs[idx].item()

    return label, confidence
