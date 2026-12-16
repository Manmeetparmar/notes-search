import numpy as np

from src.embed import normalize, top_pages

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
    