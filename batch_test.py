import glob, os, time, collections
from app.detector import detect_defects, detect_batch

paths = sorted(glob.glob("data/batch_demo/**/*.jpg", recursive=True))
truth = [os.path.basename(os.path.dirname(p)) for p in paths]
print(len(paths), "images")

detect_defects(paths[0])                       # warm-up: first GPU call is slow

t0 = time.time()
single = [detect_defects(p) for p in paths[:60]]
t_single = time.time() - t0

t0 = time.time()
res, bad = detect_batch(paths)
t_batch = time.time() - t0

print(f"single loop : {60 / t_single:.1f} images/s")
print(f"batched     : {len(res) / t_batch:.1f} images/s  (unreadable: {len(bad)})")

same = sum(a["defect_type"] == b["defect_type"] for a, b in zip(single, res[:60]))
print(f"batch vs single agree on {same}/60")

answered = [(r, y) for r, y in zip(res, truth) if r["defect_type"] != "uncertain"]
acc = sum(r["defect_type"] == y for r, y in answered) / len(answered)
print(f"answered {len(answered)}/{len(res)}, accuracy when answered {acc:.3f}")
print(collections.Counter(r["defect_type"] for r in res))