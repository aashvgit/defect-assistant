# profile.py
import glob, time, torch
from PIL import Image
from app.detector import _tfm, _model, device

paths = sorted(glob.glob("data/batch_demo/**/*.jpg", recursive=True))[:64]
sync = torch.mps.synchronize if device == "mps" else (lambda: None)

t0 = time.time()
xs = [_tfm(Image.open(p).convert("RGB")) for p in paths]
t_load = time.time() - t0

x = torch.stack(xs).to(device)
with torch.no_grad():
    _model(x[:32]); sync()                 # warm-up
    t0 = time.time()
    _model(x[:32]); _model(x[32:]); sync()
t_model = time.time() - t0

print(f"load + preprocess: {64 / t_load:.0f} images/s")
print(f"model forward    : {64 / t_model:.0f} images/s")