import pytest

from src.hybrid import fuse, spell_out
from src.evaluate import load_questions

def test_page_in_both_lists_comes_first():
    embed = [(2, 0.9), (3, 0.8)]
    bm25 = [(1, 9.0), (2, 5.0)]
    ranked = fuse([embed, bm25])
    assert [page_id for page_id, _ in ranked] == [2, 1, 3]

def test_score_adds_one_over_k_plus_rank_from_each_list():
    page_id, score = fuse([[(7, 0.5)], [(7, 12.0)]])[0]
    assert page_id == 7
    assert score == pytest.approx(1 / 61 + 1 / 61)

def test_only_the_order_matters_not_the_scores():
    assert fuse([[(1, 50.0), (2, 0.1)]]) == fuse([[(1, 0.6), (2, 0.59)]])

def test_page_found_by_one_method_is_kept():
    ranked = fuse([[(4, 0.6), (5, 0.5)], []])
    assert [page_id for page_id, _ in ranked] == [4, 5]

def test_on_a_tie_the_first_list_wins():
    ranked = fuse([[(1, 0.9)], [(2, 8.0)]])
    assert [page_id for page_id, _ in ranked] == [1, 2]

def test_a_bigger_weight_makes_that_list_count_more():
    embed = [(1, 0.9), (2, 0.8)]
    bm25 = [(2, 9.0), (1, 5.0), (3, 1.0)]
    assert fuse([embed, bm25], weights=[1, 3])[0][0] == 2
    assert fuse([embed, bm25], weights=[3, 1])[0][0] == 1

def test_every_list_needs_a_weight():
    with pytest.raises(ValueError):
        fuse([[(1, 0.9)], [(2, 8.0)]], weights=[3])

def test_a_short_form_on_its_own_is_spelled_out():
    assert spell_out("pq") == "priority queue"
    assert spell_out("DP") == "dynamic programming"
    assert spell_out("algos") == "algorithm"

def test_longer_searches_are_not_changed():
    assert spell_out("Dijkstra pq running time") == "Dijkstra pq running time"
    assert spell_out("heap sort") == "heap sort"

def test_asking_words_around_a_short_form_are_ignored():
    for query in ["what is dp", "what does dp mean", "full form of dp", "What's DP?"]:
        assert spell_out(query) == "dynamic programming"

def test_a_longer_question_about_a_short_form_is_not_changed():
    for query in ["what is the running time of dp", "how does dijkstra work", "what is"]:
        assert spell_out(query) == query

def test_heldout_searches_are_not_changed():
    for path in ["eval/heldout.csv", "eval/heldout2.csv"]:
        for query, _ in load_questions(path):
            assert spell_out(query) == query
