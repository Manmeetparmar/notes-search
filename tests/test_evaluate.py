import os
import sqlite3

import pytest

from src.evaluate import load_questions, recall_at_k, reciprocal_rank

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

@pytest.mark.skipif(not os.path.exists("pages.db"), reason="needs pages.db: run ingest first")
def test_every_label_is_a_real_page():
    conn = sqlite3.connect("pages.db")
    for path in ["eval/questions.csv", "eval/classmates.csv"]:
        for query, relevant in load_questions(path):
            for file, page in relevant:
                row = conn.execute("SELECT 1 FROM pages WHERE file = ? AND page = ?", (file, page)).fetchone()
                assert row is not None, f"{path}: '{query}' points to {file} page {page}, which is not in pages.db"
    conn.close()
