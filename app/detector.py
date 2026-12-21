import torch, torch.nn as nn
from torchvision import transforms, models
from PIL import Image

device = "mps" if torch.backends.mps.is_available() else "cpu"

_ckpt = torch.load("models/defect_model.pt", map_location="cpu")
CLASSES = _ckpt["classes"]

_model = models.resnet50()
_model.fc = nn.Linear(_model.fc.in_features, len(CLASSES))
_model.load_state_dict(_ckpt["state"])
_model = _model.to(device).eval()

_tfm = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

def detect_defects(image_path: str, min_conf: float = 0.6) -> dict:
    """Classify a surface image into one of the known defect types."""
    img = Image.open(image_path).convert("RGB")
    x = _tfm(img).unsqueeze(0).to(device)
    with torch.no_grad():
        probs = torch.softmax(_model(x), dim=1)[0].cpu()
    top = probs.topk(3)
    ranked = [{"defect": CLASSES[i], "confidence": round(p.item(), 3)}
              for p, i in zip(top.values, top.indices)]
    best = ranked[0]
    return {
        "image": image_path,
        "defect_type": best["defect"] if best["confidence"] >= min_conf else "uncertain",
        "confidence": best["confidence"],
        "top3": ranked,
    }