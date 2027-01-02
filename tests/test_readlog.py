from src.readlog import read_log, pick_new

def test_reads_the_search_and_the_visit_from_a_log_line():
    log = """2027-01-02T12:00:00Z INFO notes_search: search q='heap sort' via='friends-k3x9' mode=hybrid results=10
2027-01-02T12:00:05Z INFO:     10.0.0.1:0 - "GET /search?q=heap+sort HTTP/1.1" 200 OK
2027-01-02T12:00:09Z INFO notes_search: search q="what's a heap" via='' mode=bm25 results=10"""
    assert read_log(log) == [("heap sort", "friends-k3x9"), ("what's a heap", "")]

def test_my_own_searches_are_left_out():
    searches = [("heap", ""), ("stack", "test-ab12"), ("queue", "friends-k3x9")]
    assert pick_new(searches, old=set()) == ["queue"]

def test_repeats_and_old_searches_are_left_out():
    searches = [("Heaps", "friends-aaaa"), ("heap", "friends-bbbb"), ("dijkstra", "friends-bbbb"), ("the", "friends-bbbb")]
    assert pick_new(searches, old={"dijkstra"}) == ["Heaps"]

def test_one_visit_gives_at_most_10_searches():
    searches = [(f"topic {n}", "friends-k3x9") for n in range(10, 80)] + [("hashing", "friends-aaaa")]
    assert pick_new(searches, old=set()) == [f"topic {n}" for n in range(10, 20)] + ["hashing"]
