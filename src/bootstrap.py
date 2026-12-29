import sqlite3
import sys

import numpy as np

from src.evaluate import load_questions, make_ranker, recall_at_k, reciprocal_rank, to_pages
from src.hybrid import EMBED_WEIGHT

ROUNDS = 10_000

def interval(gaps, rounds=ROUNDS, seed=0):
    gaps = np.array(gaps)
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, len(gaps), size=(rounds, len(gaps)))
    averages = gaps[picks].mean(axis=1)
    low, high = np.percentile(averages, [2.5, 97.5])
    return low, high

def report(name, gaps):
    low, high = interval(gaps)
    verdict = "not proven" if low <= 0 <= high else "clear gap"
    print(f"{name:<8} {np.mean(gaps):+.3f}   95% interval {low:+.3f} to {high:+.3f}   {verdict}")

def collect_gaps(method_a, method_b, paths):
    rank_a = make_ranker(method_a, EMBED_WEIGHT)
    rank_b = make_ranker(method_b, EMBED_WEIGHT)
    conn = sqlite3.connect("pages.db")
    rr_gaps, recall_gaps = [], []
    for path in paths:
        for query, relevant in load_questions(path):
            pages_a = to_pages(conn, rank_a(query))
            pages_b = to_pages(conn, rank_b(query))
            rr_gaps.append(reciprocal_rank(pages_a, relevant) - reciprocal_rank(pages_b, relevant))
            recall_gaps.append(recall_at_k(pages_a, relevant) - recall_at_k(pages_b, relevant))
    conn.close()
    return rr_gaps, recall_gaps

def main():
    method_a, method_b, paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    rr_gaps, recall_gaps = collect_gaps(method_a, method_b, paths)
    print(f"{method_a} minus {method_b}, {len(rr_gaps)} searches")
    report("MRR", rr_gaps)
    report("recall@5", recall_gaps)

if __name__ == "__main__":
    main()
