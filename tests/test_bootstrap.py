import pytest

from src.bootstrap import interval

def test_the_same_gap_on_every_search_leaves_no_doubt():
    assert interval([0.5] * 30) == pytest.approx((0.5, 0.5))

def test_a_gap_on_most_searches_is_above_zero():
    low, high = interval([1.0] * 20 + [0.0] * 10)
    assert 0 < low < high

def test_a_gap_that_comes_from_one_search_could_be_luck():
    low, high = interval([1.0] + [0.0] * 29)
    assert low == 0 
    assert high > 0
