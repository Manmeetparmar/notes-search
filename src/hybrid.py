from collections import defaultdict

RRF_K = 60

def fuse(rankings, top_k=10, k=RRF_K):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, (page_id, _) in enumerate(ranking, start=1):
            scores[page_id] += 1 / (k + rank)
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return ranked[:top_k]
