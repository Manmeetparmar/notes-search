import sqlite3
import sys

from src.evaluate import first_hit_rank, load_questions, make_ranker, to_pages

def better(bm25_rank, embed_rank):
    if bm25_rank is None and embed_rank is None:
        return "neither"
    if bm25_rank == embed_rank:
        return "same"
    if bm25_rank is None:
        return "embed"
    if embed_rank is None:
        return "bm25"
    if bm25_rank < embed_rank:
        return "bm25"
    return "embed"

def show(rank):
    return "-" if rank is None else str(rank)

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "eval/questions.csv"
    rank_bm25 = make_ranker("bm25")
    rank_embed = make_ranker("embed")
    conn = sqlite3.connect("pages.db")
    questions = load_questions(path)
    counts = {"bm25": 0, "embed": 0, "same": 0, "neither": 0}
    best_total = 0
    print(" bm25 embed  query")
    for query, relevant in questions:
        b = first_hit_rank(to_pages(conn, rank_bm25(query)), relevant)
        e = first_hit_rank(to_pages(conn, rank_embed(query)), relevant)
        winner = better(b, e)
        counts[winner] += 1
        if winner != "same":
            print(f"{show(b):>5} {show(e):>5}  {query}  ({winner})")
        best = e if winner == "embed" else b
        if best is not None:
            best_total += 1 / best
    conn.close()
    n = len(questions)
    print(f"\n{path}: {n} questions | embed better {counts['embed']} | bm25 better {counts['bm25']} | same {counts['same']} | neither {counts['neither']}")
    print(f"MRR if we always picked the better method: {best_total / n:.2f}")

if __name__ == "__main__":
    main()
