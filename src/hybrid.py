from collections import defaultdict

from src.text import tokenize

RRF_K = 60
EMBED_WEIGHT = 4
POOL = 50
SHORT_FORMS = {"algo": "algorithm", "dp": "dynamic programming", "pq": "priority queue"}

def spell_out(query):
    words = " ".join(tokenize(query))
    return SHORT_FORMS.get(words, query)

def fuse(rankings, weights=None, top_k=10, k=RRF_K):
    if weights is None:
        weights = [1] * len(rankings)
    scores = defaultdict(float)
    for ranking, weight in zip(rankings, weights, strict=True):
        for rank, (page_id, _) in enumerate(ranking, start=1):
            scores[page_id] += weight / (k + rank)
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return ranked[:top_k]
