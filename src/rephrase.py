import sqlite3

from src.evaluate import load_questions, make_ranker, reciprocal_rank, to_pages
from src.hybrid import EMBED_WEIGHT
from src.tune import TUNING_SETS

WORDINGS = ["{}", "what is {}", "how does {} work", "what does {} mean", "tell me about {}"]
QUESTION_WORDS = {"what", "how", "why", "do", "does"}

def is_keywords(query):
    return not QUESTION_WORDS & set(query.lower().split())

def main():
    searches = [(query, relevant) for path in TUNING_SETS for query, relevant in load_questions(path) if is_keywords(query)]
    rankers = [make_ranker("bm25"), make_ranker("embed"), make_ranker("hybrid",embed_weight=EMBED_WEIGHT)]
    conn = sqlite3.connect("pages.db")
    print(f"{len(searches)} keyword searches, MRR")
    print(f"{'':20} bm25  embed  hybrid")
    for wording in WORDINGS:
        scores = []
        for rank in rankers:
            total = sum(reciprocal_rank(to_pages(conn,rank(wording.format(query))), relevant) for query, relevant in searches)
            scores.append(total / len(searches))
        print(f"{wording:20} {scores[0]:.2f}  {scores[1]:.2f}   {scores[2]:.2f}")
    conn.close()

if __name__ == "__main__":
    main()
