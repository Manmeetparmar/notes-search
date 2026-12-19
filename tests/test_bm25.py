from src.index import build_index
from src.bm25 import search

PAGES = [
    (1, "binary search tree"),
    (2, "heap sort and heap insert"),
    (3, "binary heap"),
    (4, "graph traversal breadth first search"),
]

def test_page_with_more_matches_ranks_first():
    index, lengths, avg = build_index(PAGES)
    results = search("heap", index, lengths, avg)
    assert results[0][0] == 2

def test_page_matching_both_words_wins():
    index, lengths, avg = build_index(PAGES)
    results = search("binary heap", index, lengths, avg)
    assert results[0][0] == 3

def test_unknown_word_returns_nothing():
    index, lengths, avg = build_index(PAGES)
    results = search("dijkstra", index, lengths, avg)
    assert results == []
