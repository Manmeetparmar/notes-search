from src.index import build_index


PAGES = [
    (1, "binary search tree"),
    (2, "heap sort and heap insert"),
    (3, "binary heap"),
]


def test_word_points_to_its_pages():
    index, _, _ = build_index(PAGES)
    assert index["binary"] == {1: 1, 3: 1}


def test_repeated_word_is_counted():
    index, _, _ = build_index(PAGES)
    assert index["heap"] == {2: 2, 3: 1}


def test_missing_word_is_not_in_index():
    index, _, _ = build_index(PAGES)
    assert "graph" not in index


def test_page_lengths_and_average():
    _, doc_lengths, avg_length = build_index(PAGES)
    assert doc_lengths == {1: 3, 2: 4, 3: 2}
    assert avg_length == 3.0
