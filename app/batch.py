import os, time, collections
from app.detector import detect_batch
from app.db import log_many

EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
ROOT = os.path.realpath("data")     # only folders inside data/ are allowed
MAX_IMAGES = 5000

def inspect_folder(folder_path: str, line: str = "unknown") -> dict:
    folder = os.path.realpath(folder_path)
    if os.path.commonpath([folder, ROOT]) != ROOT or not os.path.isdir(folder):
        return {"error": "Folder must exist inside the project's data/ directory."}
    paths = sorted(os.path.join(r, f) for r, _, fs in os.walk(folder)
                   for f in fs if os.path.splitext(f)[1].lower() in EXTS)
    if not paths:
        return {"error": "No images found in that folder."}
    over = max(0, len(paths) - MAX_IMAGES)
    paths = paths[:MAX_IMAGES]

    t0 = time.time()
    results, bad = detect_batch(paths)
    secs = max(time.time() - t0, 1e-6)
    log_many(results, line=line, source="batch")

    counts = collections.Counter(r["defect_type"] for r in results)
    lowest = sorted(results, key=lambda r: r["confidence"])[:5]
    return {
        "folder": folder_path,
        "classified": len(results),
        "skipped_over_limit": over,
        "unreadable_count": len(bad),
        "seconds": round(secs, 2),
        "images_per_second": round(len(results) / secs, 1),
        "counts": dict(counts),
        "uncertain_share": round(counts.get("uncertain", 0) / max(len(results), 1), 3),
        "least_confident": [{"image": os.path.basename(r["image"]),
                             "best_guess": r["best_guess"],
                             "confidence": r["confidence"]} for r in lowest],
    }