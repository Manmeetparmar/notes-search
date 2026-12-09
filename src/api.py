import time
import sqlite3

from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse

from src.bm25 import search
from src.index import load_index

app = FastAPI(title = 'Notes Search')

index, doc_lengths, avg_length = load_index()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/search")
def search_notes(q: str, k: int = 10):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty")
    start = time.time()
    ranked = search(q, index, doc_lengths, avg_length, top_k=k)
    ms = (time.time() - start) * 1000
    conn = sqlite3.connect("pages.db")
    results = []
    for page_id, score in ranked:
        file, page, text = conn.execute("SELECT file, page, text FROM pages WHERE id = ?", (page_id,)).fetchone()
        results.append({"file": file, "page": page, "score": round(score, 3), "snippets": text[:200]})
    conn.close()
    return {"query": q, "took_ms": round(ms, 2), "results": results}