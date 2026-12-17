import sys
import time

import numpy as np
from fastembed import TextEmbedding

from src.index import load_pages

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDINGS_PATH = "embeddings.npz"
CHUNK_WORDS = 100
OVERLAP_WORDS = 20

def load_model():
    return TextEmbedding(MODEL_NAME)

def normalize(vectors):
    return vectors / np.linalg.norm(vectors, axis=-1, keepdims=True)

def split_into_chunks(text, size=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    chunks = []
    start = 0
    while True:
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            return chunks
        start += size - overlap

def build_embeddings(pages, model, size=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    ids, texts = [], []
    for page_id, text in pages:
        for chunk in split_into_chunks(text, size, overlap):
            ids.append(page_id)
            texts.append(chunk)
    vectors = np.array(list(model.embed(texts)))
    return np.array(ids), normalize(vectors)


def save_embeddings(ids, vectors, path = EMBEDDINGS_PATH):
    np.savez(path, ids=ids,vectors=vectors)

def load_embeddings(path = EMBEDDINGS_PATH):
    data = np.load(path)
    return data["ids"], data["vectors"]

def top_pages(query_vector, ids, vectors, top_k=10):
    scores = vectors @ query_vector
    best = {}
    for i in np.argsort(-scores):
        page_id = int(ids[i])
        if page_id not in best:
            best[page_id] = float(scores[i])
            if len(best) == top_k:
                break
    return list(best.items())

def search(query, model, ids, vectors, top_k=10):
    query_vector = normalize(next(model.embed([query])))
    return top_pages(query_vector, ids, vectors, top_k)

if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else CHUNK_WORDS
    overlap = int(sys.argv[2]) if len(sys.argv) > 2 else OVERLAP_WORDS
    start = time.time()
    model = load_model()
    ids, vectors = build_embeddings(load_pages(), model, size, overlap)
    save_embeddings(ids, vectors)
    print(f"{len(np.unique(ids))} pages, {len(ids)} chunks of {size} words ({overlap} overlap), {time.time() - start:.1f} s")

    