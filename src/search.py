import sqlite3
import sys
import time

from src.index import load_index
from src.bm25 import search

def main():
    query = " ".join(sys.argv[1:])
    if not query:
        print('Usage: python3 -m src.search "your question"')
        return
    index, doc_lengths, average_length = load_index()
    start = time.time()
    results = search(query, index, doc_lengths, average_length)
    ms = (time.time() - start) * 1000
    conn = sqlite3.connect("pages.db")
    print(f"Found {len(results)} results in {ms:.2f} ms")
    for rank , (page_id, score) in enumerate(results, start=1):
        file, page, text = conn.execute("SELECT file, page, text FROM pages WHERE id = ?", (page_id,)).fetchone()
        print(f"{rank}. {file} page {page} (score: {score:.4f})")
        print(f"   {text[:200]}...")
    conn.close()

if __name__ == "__main__":
    main()
