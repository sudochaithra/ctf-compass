import hashlib
import pathlib
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = str(ROOT / "ctf_compass.db")
WRITEUPS = ROOT / "data" / "writeups"


def fingerprint(root=WRITEUPS):
    """Hash of every writeup path + content, so the DB refreshes when files change."""
    h = hashlib.sha1()
    for p in sorted(pathlib.Path(root).rglob("*.md")):
        h.update(str(p.relative_to(root)).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def load_writeups(root=WRITEUPS, db=DB):
    """Read <root>/<category>/*.md into SQLite. Category = folder name."""
    root = pathlib.Path(root)
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE IF NOT EXISTS writeups("
                "id INTEGER PRIMARY KEY, title TEXT, category TEXT, source TEXT, text TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
    con.execute("DELETE FROM writeups")
    for p in sorted(root.rglob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.strip()), p.stem)
        con.execute("INSERT INTO writeups(title, category, source, text) VALUES (?,?,?,?)",
                    (title, p.relative_to(root).parts[0], str(p.relative_to(root)), text))
    con.execute("INSERT OR REPLACE INTO meta VALUES ('fp', ?)", (fingerprint(root),))
    con.commit()
    con.close()


def ensure_fresh(root=WRITEUPS, db=DB):
    """Rebuild the DB if it is missing or the writeup files changed. Returns the fingerprint."""
    fp = fingerprint(root)
    try:
        con = sqlite3.connect(db)
        row = con.execute("SELECT v FROM meta WHERE k='fp'").fetchone()
        con.close()
    except sqlite3.Error:
        row = None
    if not row or row[0] != fp:
        load_writeups(root, db)
    return fp


def read_all(db=DB):
    con = sqlite3.connect(db)
    df = pd.read_sql("SELECT title, category, source, text FROM writeups", con)
    con.close()
    return df


if __name__ == "__main__":
    ensure_fresh()
    print(f"loaded {len(read_all())} writeups")
