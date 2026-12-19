from pathlib import Path
import sqlite3
import time
from pypdf import PdfReader
from src.text import clean

DATA_DIR = Path("data")
DB_PATH = "pages.db"

def main():
    start = time.time()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS pages")
    cur.execute("CREATE TABLE pages (id INTEGER PRIMARY KEY, file TEXT, page INTEGER, text TEXT)")

    pdfs = sorted(DATA_DIR.glob("*.pdf"))
    saved, skipped = 0, 0
    for p in pdfs:
        try:
            reader = PdfReader(p)
        except Exception as e:
            print(f"Could not read {p.name}: {e}")
            continue
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            text = clean(text)
            if len(text.strip()) < 50:
                skipped += 1
                continue
            if text.startswith("MIT OpenCourseWare"):
                skipped += 1
                continue
            cur.execute("INSERT INTO pages (file, page, text) VALUES (?, ?, ?)", (p.name, i + 1, text))
            saved += 1

    conn.commit()
    conn.close()
    print(f"{len(pdfs)} files, {saved} pages saved, {skipped} skipped, {time.time() - start:.1f} s")

if __name__ == "__main__":
    main()
