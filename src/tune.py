import sqlite3

from src.evaluate import load_questions, to_pages, reciprocal_rank, make_ranker, recall_at_k
from src.hybrid import fuse, EMBED_WEIGHT, POOL, spell_out

TUNING_SETS = ["eval/questions.csv", "eval/classmates.csv"]
EMBED_WEIGHTS = [1, 2, 3, 4, 5, 7, 10]
POOLS = [10, 20, 50, 100]

def score(searches, conn, weight, pool):
    total_rr, total_recall = 0.0, 0.0
    for by_meaning, by_words, relevant in searches:
        ranked = fuse([by_meaning[:pool], by_words[:pool]], weights=[weight, 1])
        pages = to_pages(conn, ranked)
        total_rr += reciprocal_rank(pages, relevant)
        total_recall += recall_at_k(pages, relevant)
    return total_rr / len(searches), total_recall / len(searches)

def main():
    rank_embed = make_ranker("embed")
    rank_bm25 = make_ranker("bm25")
    searches = []
    for path in TUNING_SETS:
        for query, relevant in load_questions(path):
            query = spell_out(query)
            searches.append((rank_embed(query, max(POOLS)), rank_bm25(query, max(POOLS)), relevant))
    conn = sqlite3.connect("pages.db")
    print(f"tuning on {len(searches)} searches")
    for pool in POOLS:
        mrr, recall = score(searches, conn, EMBED_WEIGHT, pool)
        print(f"embed weight {EMBED_WEIGHT:>2}, pool {pool:>3}: MRR = {mrr:.3f} | recall@5 = {recall:.3f}")
    for weight in EMBED_WEIGHTS:
        mrr, recall = score(searches, conn, weight, POOL)
        print(f"embed weight {weight:>2}, pool {POOL:>3}: MRR = {mrr:.3f} | recall@5 = {recall:.3f}")
    conn.close()

if __name__ == "__main__":
    main()
