import numpy as np
import pytest

from src.embed import normalize, top_pages, split_into_chunks

def test_normalize_makes_every_vector_length_one():
    vectors = normalize(np.array([[3.0, 4.0], [0.0, 2.0]]))
    assert np.allclose(vectors, [[0.6, 0.8], [0.0, 1.0]])

def test_top_pages_ranks_by_cosine_similarity():
    ids = np.array([10, 20, 30])
    vectors = normalize(np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]))
    query = normalize(np.array([1.0, 0.2]))
    ranked = top_pages(query, ids, vectors, top_k=2)
    assert [page_id for page_id, _ in ranked] == [10, 30]
    assert ranked[0][1] > ranked[1][1]

def test_short_text_is_one_chunk():
    assert split_into_chunks("a b c", size=5, overlap=2) == ["a b c"]

def test_chunks_overlap_and_cover_every_word():
    text = " ".join(str(n) for n in range(10))
    chunks = split_into_chunks(text, size=4, overlap=1)
    assert chunks == ["0 1 2 3", "3 4 5 6", "6 7 8 9"]

def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        split_into_chunks("a b c", size=2, overlap=2)

def test_top_pages_lists_each_page_once_with_its_best_chunk():
    ids = np.array([10, 10, 20])
    vectors = normalize(np.array([[1.0, 0.0], [1.0, 0.4], [0.0, 1.0]]))
    query = normalize(np.array([1.0, 0.2]))
    ranked = top_pages(query, ids, vectors, top_k=2)
    assert [page_id for page_id, _ in ranked] == [10, 20]
    assert ranked[0][1] == pytest.approx(max(vectors[:2] @ query))
