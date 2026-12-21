import random
from datetime import datetime, timedelta
from app.db import init_db, log_inspection

random.seed(42)
init_db()

DEFECTS = ["crazing", "inclusion", "patches", "pitted_surface",
           "rolled-in_scale", "scratches"]
# each line has a different defect mix, so the analysis has something to find
WEIGHTS = {
    "line_A": [3, 2, 2, 2, 3, 2],
    "line_B": [1, 2, 1, 1, 2, 8],   # lots of scratches
    "line_C": [2, 1, 6, 3, 1, 1],   # lots of patches
}

now = datetime.now()
for _ in range(400):
    line = random.choice(list(WEIGHTS))
    defect = random.choices(DEFECTS, weights=WEIGHTS[line])[0]
    ts = (now - timedelta(days=random.uniform(0, 30))).isoformat(timespec="seconds")
    log_inspection(
        {"image": "synthetic", "defect_type": defect,
         "confidence": round(random.uniform(0.75, 1.0), 3)},
        line=line, source="synthetic", ts=ts)

print("seeded 400 synthetic rows")