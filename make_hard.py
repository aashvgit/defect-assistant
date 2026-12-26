import glob, os
from PIL import Image, ImageFilter
from app.detector import detect_defects

os.makedirs("data/hard", exist_ok=True)
for src in sorted(glob.glob("data/samples/*_241.jpg")):
    im = Image.open(src).convert("RGB")
    for r in [4, 6, 8]:
        out = f"data/hard/{os.path.basename(src)[:-4]}_blur{r}.jpg"
        im.filter(ImageFilter.GaussianBlur(r)).save(out)
        res = detect_defects(out)
        print(f"{os.path.basename(out):36s} {res['defect_type']:16s} {res['confidence']:.3f}  runner-up: {res['top3'][1]['defect']}")