import sqlite3

from src.evaluate import load_questions, to_pages, reciprocal_rank, make_ranker
from src.hybrid import fuse

TUNING_SETS = ["eval/questions.csv", "eval/classmates.csv"]
EMBED_WEIGHTS = [1, 2, 3, 4, 5, 7, 10]

def main():
    rank_embed = make_ranker("embed")
    rank_bm25 = make_ranker("bm25")
    searches = []
    for path in TUNING_SETS:
        for query, relevant in load_questions(path):
            searches.append((rank_embed(query), rank_bm25(query), relevant))
    conn = sqlite3.connect("pages.db")
    print(f"tuning on {len(searches)} searches")
    for weight in EMBED_WEIGHTS:
        total = 0.0
        for by_meaning, by_words, relevant in searches:
            ranked = fuse([by_meaning, by_words], weights=[weight,1])
            total += reciprocal_rank(to_pages(conn, ranked), relevant)
        print(f"embed weight {weight:>2}: MRR = {total / len(searches):.3f}")
    conn.close()

if __name__ == "__main__":
    main()
