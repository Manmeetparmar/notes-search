import csv
import sqlite3
import sys

from src import embed
from src.bm25 import search
from src.hybrid import fuse, POOL, spell_out
from src.index import load_index

def load_questions(path = "eval/questions.csv"):
    questions = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            relevant = set()
            for item in row["relevant"].split("|"):
                file, page = item.rsplit(":", 1)
                relevant.add((file.strip(), int(page)))
            questions.append((row["query"], relevant))
    return questions

def recall_at_k(results, relevant, k=5):
    found = sum(1 for page in results[:k] if page in relevant)
    return found / len(relevant)

def first_hit_rank(results, relevant):
    for rank, page in enumerate(results, start=1):
        if page in relevant:
            return rank
    return None

def reciprocal_rank(results,relevant):
    rank = first_hit_rank(results, relevant)
    return 1.0 / rank if rank is not None else 0.0

def make_ranker(method, embed_weight=1):
    if method == "hybrid":
        rank_embed = make_ranker("embed")
        rank_bm25 = make_ranker("bm25")
        def rank(query, top_k=10):
            query = spell_out(query)
            by_meaning = rank_embed(query, POOL)
            by_words = rank_bm25(query, POOL)
            return fuse([by_meaning, by_words], weights=[embed_weight, 1], top_k=top_k)
    elif method == "embed":
        model = embed.load_model()
        ids, vectors = embed.load_embeddings()
        def rank(query, top_k=10):
            return embed.search(query, model, ids, vectors, top_k=top_k)
    else:
        index, doc_lengths, avg_length = load_index()
        def rank(query, top_k=10):
            return search(query, index, doc_lengths, avg_length,top_k=top_k)
    return rank

def to_pages(conn, ranked):
    return [conn.execute("SELECT file, page FROM pages WHERE id = ?", (page_id,)).fetchone() for page_id, _ in ranked]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "eval/questions.csv"
    method = sys.argv[2] if len(sys.argv) > 2 else "bm25"
    embed_weight = float(sys.argv[3]) if len(sys.argv) > 3 else 1
    rank = make_ranker(method, embed_weight)
    conn = sqlite3.connect("pages.db")
    questions = load_questions(path)
    total_recall, total_rr, first = 0.0, 0.0, 0
    for query, relevant in questions:
        results = to_pages(conn, rank(query))
        r = recall_at_k(results, relevant)
        rr = reciprocal_rank(results, relevant)
        total_recall += r
        total_rr += rr
        if rr == 1.0:
            first += 1
        if rr == 0.0:
            print("MISS:", query)
    conn.close()
    n = len(questions)
    print(f"\n{path} ({method}): {n} questions | recall@5 = {total_recall/n:.2f} | MRR = {total_rr/n:.2f} | right page first: {first}")

if __name__ == "__main__":
    main()
