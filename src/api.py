import logging
import time
import sqlite3

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from src.bm25 import search
from src.index import load_index
from src.snippet import make_snippet
from src.text import tokenize

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("notes_search")

app = FastAPI(title = 'Notes Search')
app.mount("/pdfs", StaticFiles(directory="data"), name= "pdfs")

index, doc_lengths, avg_length = load_index()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return "User-agent: *\nAllow: /\n"

@app.get("/health")
def health():
    return {"status": "ok", "pages": len(doc_lengths)}

@app.get("/search")
def search_notes(q: str, k: int = Query(10, ge=1, le=50)):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty")
    terms = tokenize(q)
    missing = [t for t in terms if t not in index]
    start = time.time()
    ranked = search(q, index, doc_lengths, avg_length, top_k=k)
    ms = (time.time() - start) * 1000
    conn = sqlite3.connect("pages.db")
    results = []
    for page_id, score in ranked:
        file, page, text = conn.execute("SELECT file, page, text FROM pages WHERE id = ?", (page_id,)).fetchone()
        results.append({"file": file, "page": page, "score": round(score, 3), "snippets": make_snippet(text,terms)})
    conn.close()
    top = f"{results[0]['file']} p{results[0]['page']}" if results else "-"
    logger.info("search q=%r results=%d top=%s ms=%.1f", q, len(results), top, ms)
    return {"query": q, "terms": terms, "missing": missing, "took_ms": round(ms, 2), "results": results}