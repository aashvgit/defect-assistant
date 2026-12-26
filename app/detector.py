import torch, torch.nn as nn
from torchvision import transforms, models
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

device = "mps" if torch.backends.mps.is_available() else "cpu"

_ckpt = torch.load("models/defect_model_446bfe49.pt", map_location="cpu")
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

def detect_defects(image_path: str, min_conf: float = 0.9) -> dict:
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

def _load(p):
    try:
        return p, _tfm(Image.open(p).convert("RGB")), None
    except Exception as e:
        return p, None, str(e)[:80]

def detect_batch(paths, min_conf: float = 0.9, batch_size: int = 32, workers: int = 4):
    """Classify many images in batches. Returns (results, unreadable)."""
    results, bad = [], []
    with ThreadPoolExecutor(workers) as ex:
        for i in range(0, len(paths), batch_size):
            loaded = list(ex.map(_load, paths[i:i + batch_size]))
            bad += [{"image": p, "error": e} for p, t, e in loaded if t is None]
            ok = [(p, t) for p, t, e in loaded if t is not None]
            if not ok:
                continue
            x = torch.stack([t for _, t in ok]).to(device)
            with torch.no_grad():
                probs = torch.softmax(_model(x), dim=1).cpu()
            for (p, _), pr in zip(ok, probs):
                conf, idx = pr.max(0)
                guess = CLASSES[idx.item()]
                results.append({
                    "image": p,
                    "defect_type": guess if conf.item() >= min_conf else "uncertain",
                    "best_guess": guess,
                    "confidence": round(conf.item(), 3),
                })
    return results, bad
