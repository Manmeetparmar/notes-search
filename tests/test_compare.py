from src.compare import better


def test_the_lower_rank_is_better():
    assert better(3, 1) == "embed"
    assert better(1, 6) == "bm25"
    
def test_finding_the_page_beats_missing_it():
    assert better(None, 4) == "embed"
    assert better(2, None) == "bm25"

def test_same_rank_and_both_missing():
    assert better(2, 2) == "same"
    assert better(None, None) == "neither"