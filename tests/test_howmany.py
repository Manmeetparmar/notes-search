from src.howmany import chance_of_clear_gap

def test_a_win_on_every_search_is_always_clear():
    assert chance_of_clear_gap([0.5] * 10, size=30, tries=100) == 1

def test_wins_and_losses_that_cancel_are_rarely_clear():
    assert chance_of_clear_gap([1.0, -1.0] * 10, size=30, tries=100) < 0.1

def test_more_searches_give_a_better_chance():
    gaps = [1.0] * 4 + [-0.5] * 2 + [0.0] * 14
    assert chance_of_clear_gap(gaps, size=100, tries=200) > chance_of_clear_gap(gaps, size=20, tries=200)
