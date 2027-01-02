import logging
import time
import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from src import embed
from src.bm25 import search
from src.hybrid import EMBED_WEIGHT, POOL, fuse, spell_out
from src.index import load_index
from src.snippet import make_snippet
from src.text import tokenize

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("notes_search")

app = FastAPI(title = 'Notes Search')
app.mount("/pdfs", StaticFiles(directory="data"), name= "pdfs")

index, doc_lengths, avg_length = load_index()
model = embed.load_model()
chunk_ids, chunk_vectors = embed.load_embeddings()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return "User-agent: *\nAllow: /\n"

@app.get("/health")
def health():
    return {"status": "ok", "pages": len(doc_lengths), "chunks": len(chunk_ids)}

@app.get("/search")
def search_notes(q: str, k: int = Query(10, ge=1, le=50), mode: Literal["bm25", "embed", "hybrid"] = "bm25", via: str = ""):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty")
    searched = spell_out(q) if mode == "hybrid" else q
    terms = tokenize(searched)
    missing = [t for t in terms if t not in index]
    start = time.time()
    if mode == "embed":
        ranked = embed.search(q, model, chunk_ids, chunk_vectors, top_k=k)
    elif mode == "hybrid":
        depth = max(k, POOL)
        by_meaning = embed.search(searched, model, chunk_ids, chunk_vectors, top_k=depth)
        by_words = search(searched, index, doc_lengths, avg_length, top_k=depth)
        ranked = fuse([by_meaning, by_words], weights=[EMBED_WEIGHT, 1], top_k=k)
    else:
        ranked = search(q, index, doc_lengths, avg_length, top_k=k)
    ms = (time.time() - start) * 1000
    conn = sqlite3.connect("pages.db")
    results = []
    for page_id, score in ranked:
        file, page, text = conn.execute("SELECT file, page, text FROM pages WHERE id = ?", (page_id,)).fetchone()
        results.append({"file": file, "page": page, "score": round(score, 3), "snippets": make_snippet(text,terms)})
    conn.close()
    top = f"{results[0]['file']} p{results[0]['page']}" if results else "-"
    logger.info("search q=%r via=%r mode=%s results=%d top=%s ms=%.1f", q, via[:30], mode, len(results), top, ms)
    return {"query": q, "searched": searched, "mode": mode, "terms": terms, "missing": missing, "took_ms": round(ms, 2), "results": results}
