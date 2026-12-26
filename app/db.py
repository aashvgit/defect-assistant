import sqlite3
from datetime import datetime

DB = "data/inspections.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS inspections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                image TEXT,
                defect_type TEXT NOT NULL,
                confidence REAL,
                line TEXT,
                source TEXT NOT NULL DEFAULT 'live'
            )""")

def log_inspection(result, line="unknown", source="live", ts=None):
    init_db()
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO inspections (ts, image, defect_type, confidence, line, source) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (ts or datetime.now().isoformat(timespec="seconds"),
             result.get("image"), result["defect_type"],
             result["confidence"], line, source))

def query(sql, max_rows=50):
    s = sql.strip().rstrip(";")
    if ";" in s or not s.lower().startswith(("select", "with")):
        return {"error": "Only a single SELECT query is allowed."}
    init_db()
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)   # read-only connection
    try:
        cur = con.execute(s)
        cols = [d[0] for d in cur.description]
        return {"columns": cols, "rows": cur.fetchmany(max_rows)}
    except sqlite3.Error as e:
        return {"error": str(e)}
    finally:
        con.close()

def log_many(results, line="unknown", source="batch", ts=None):
    init_db()
    ts = ts or datetime.now().isoformat(timespec="seconds")
    with sqlite3.connect(DB) as con:
        con.executemany(
            "INSERT INTO inspections (ts, image, defect_type, confidence, line, source) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [(ts, r["image"], r["defect_type"], r["confidence"], line, source)
             for r in results])
