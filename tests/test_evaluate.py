import os
import sqlite3

import pytest

from src.evaluate import first_hit_rank, load_questions, recall_at_k, reciprocal_rank
from src.text import tokenize
from src.rephrase import is_keywords

RELEVANT = {("lec8.pdf", 5), ("lec8.pdf", 6)}


def test_recall_counts_relevant_pages_in_top_5():
    results = [("lec8.pdf", 5), ("lec1.pdf", 2), ("lec8.pdf", 6)]
    assert recall_at_k(results, RELEVANT) == 1.0

def test_recall_ignores_pages_after_top_5():
    results = [("x.pdf", 1)] * 5 + [("lec8.pdf", 5)]
    assert recall_at_k(results, RELEVANT) == 0.0

def test_reciprocal_rank_uses_first_hit():
    results = [("x.pdf", 1), ("lec8.pdf", 6), ("lec8.pdf", 5)]
    assert reciprocal_rank(results, RELEVANT) == 0.5

def test_reciprocal_rank_is_zero_when_nothing_found():
    assert reciprocal_rank([("x.pdf", 1)], RELEVANT) == 0.0

def test_first_hit_rank_counts_from_1_and_is_none_when_nothing_found():
    assert first_hit_rank([("x.pdf", 1), ("lec8.pdf", 6)], RELEVANT) == 2
    assert first_hit_rank([("x.pdf", 1)], RELEVANT) is None

@pytest.mark.skipif(not os.path.exists("pages.db"), reason="needs pages.db: run ingest first")
def test_every_label_is_a_real_page():
    conn = sqlite3.connect("pages.db")
    for path in ["eval/questions.csv", "eval/classmates.csv", "eval/heldout.csv", "eval/heldout2.csv", "eval/shortforms.csv"]:
        for query, relevant in load_questions(path):
            for file, page in relevant:
                row = conn.execute("SELECT 1 FROM pages WHERE file = ? AND page = ?", (file, page)).fetchone()
                assert row is not None, f"{path}: '{query}' points to {file} page {page}, which is not in pages.db"
    conn.close()

def test_heldout_searches_are_new():
    seen = set()
    for path in ["eval/questions.csv", "eval/classmates.csv"]:
        for query, _ in load_questions(path):
            seen.add(" ".join(tokenize(query)))
    for path, size in [("eval/heldout.csv", 30), ("eval/heldout2.csv", 60)]:
        queries = [" ".join(tokenize(query)) for query, _ in load_questions(path)]
        assert "" not in queries
        assert len(queries) == len(set(queries)) == size
        assert seen.isdisjoint(queries)
        seen.update(queries)

def test_questions_are_not_counted_as_keyword_searches():
    assert is_keywords("heap sort")
    assert not is_keywords("How does BFS work")
