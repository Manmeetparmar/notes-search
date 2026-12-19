from src.text import clean,stem,tokenize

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

def test_stem_makes_plurals_singular():
    assert [stem(w) for w in  ["algorithms", "trees", "queries", "structures"]] == ["algorithm", "tree", "query", "structure"]

def test_stem_leaves_short_and_ss_words_alone():
    assert [stem(w) for w in ["bus","class","sort"]] == ["bus","class","sort"]
