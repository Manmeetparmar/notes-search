from src.evaluate import recall_at_k, reciprocal_rank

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