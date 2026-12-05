from src.text import clean,tokenize

def test_tokenize_lowercases():
    assert tokenize("Binary SEARCH Tree") == ["binary", "search", "tree"]


def test_tokenize_drops_stop_words():
    assert tokenize("the heap of a tree") == ["heap", "tree"]


def test_tokenize_drops_punctuation_and_single_letters():
    assert tokenize("O(n log n)!") == ["log"]


def test_clean_joins_hyphenated_words():
    assert clean("algo-\nrithm") == "algorithm"


def test_clean_fixes_ligatures_and_spaces():
    assert clean("  ﬁnd   the\n\nmax  ") == "find the max"