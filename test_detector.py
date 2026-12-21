import glob
from app.detector import detect_defects, device

print("running on:", device)
for path in sorted(glob.glob("data/samples/*.jpg")):
    print(detect_defects(path))