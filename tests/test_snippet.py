from src.snippet import make_snippet

def test_snippet_shows_the_first_match():
    text = "intro " * 50 + "heap sort is fast"
    assert "heap sort" in make_snippet(text,["heap"])

def test_snippet_does_not_cut_a_word():
    text = "intro " * 50 + "heap sort is fast"
    assert make_snippet(text,["heap"]).startswith("intro")

def test_snippet_falls_back_to_the_start():
    assert make_snippet("Binary search TrEE",["heap"]) == "Binary search TrEE"
