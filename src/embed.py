import time

import numpy as np
from fastembed import TextEmbedding

from src.index import load_pages

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDINGS_PATH = "embeddings.npz"

def load_model():
    return TextEmbedding(MODEL_NAME)

def normalize(vectors):
    return vectors / np.linalg.norm(vectors, axis=-1, keepdims=True)

def build_embeddings(pages, model):
    ids = np.array([page_id for page_id, _ in pages])
    texts = [text for _, text in pages]
    vectors = np.array(list(model.embed(texts)))
    return ids, normalize(vectors)

def save_embeddings(ids, vectors, path = EMBEDDINGS_PATH):
    np.savez(path, ids=ids,vectors=vectors)

def load_embeddings(path = EMBEDDINGS_PATH):
    data = np.load(path)
    return data["ids"], data["vectors"]

def top_pages(query_vector, ids, vectors, top_k=10):
    scores = vectors @ query_vector
    best = np.argsort(-scores)[:top_k]
    return [(int(ids[i]), float(scores[i])) for i in best]

def search(query, model, ids, vectors, top_k=10):
    query_vector = normalize(next(model.embed([query])))
    return top_pages(query_vector, ids, vectors, top_k)

if __name__ == "__main__":
    start = time.time()
    model = load_model()
    ids, vectors = build_embeddings(load_pages(), model)
    save_embeddings(ids, vectors)
    print(f"{len(ids)} pages, {vectors.shape[1]} numbers per page, {time.time() - start:.1f} s")
    