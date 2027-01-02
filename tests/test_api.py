import os
import logging
import sqlite3

import pytest

if not (os.path.exists("index.pkl") and os.path.exists("embeddings.npz")):
    pytest.skip("needs pages.db, index.pkl and embeddings.npz: run ingest, index and embed first", allow_module_level=True)

from fastapi.testclient import TestClient   # noqa: E402

from src.api import app    # noqa: E402
from src.evaluate import make_ranker, to_pages   # noqa: E402
from src.hybrid import EMBED_WEIGHT   # noqa: E402

client = TestClient(app)

def test_search_returns_results():
    response = client.get("/search", params={"q": "binary search tree"})
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "binary search tree"
    assert len(data["results"]) > 0
    assert {"file", "page", "score", "snippets"} <= data["results"][0].keys()
    assert data["terms"] == ["binary","search","tree"]

def test_k_limits_number_of_results():
    response = client.get("/search", params={"q": "sort", "k": 1})
    assert len(response.json()["results"]) == 1

def test_empty_query_is_rejected():
    response = client.get("/search", params={"q": "   "})
    assert response.status_code == 400
    assert response.json()["detail"] == "Query must not be empty"

def test_missing_query_is_rejected():
    response = client.get("/search")
    assert response.status_code == 422

def test_home_page_has_search_box():
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="search-form' in response.text
    assert 'CC BY-NC-SA' in response.text
    assert 'id="feedback"' in response.text
    assert 'value="hybrid" checked' in response.text
    assert '"&via=" + encodeURIComponent(visit)' in response.text

def test_missing_pdf_gives_404():
    response = client.get("/pdfs/no-such-file.pdf")
    assert response.status_code == 404

def test_result_link_opens_the_pdf():
    first = client.get("/search", params={"q": "heap"}).json()["results"][0]
    response = client.get('/pdfs/'+first["file"])
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["pages"] > 0

def test_search_is_logged(caplog):
    caplog.set_level(logging.INFO, logger="notes_search")
    client.get("/search", params={"q": "heap sort"})
    assert "q='heap sort'" in caplog.text
    assert "results=10" in caplog.text

def test_log_says_which_link_a_search_came_from(caplog):
    caplog.set_level(logging.INFO, logger="notes_search")
    client.get("/search", params={"q": "heap sort", "via": "friends-k3x9"})
    client.get("/search", params={"q": "heap sort"})
    assert "q='heap sort' via='friends-k3x9' mode=" in caplog.text
    assert "q='heap sort' via='' mode=" in caplog.text

def test_a_long_link_name_is_cut_but_the_search_still_works(caplog):
    caplog.set_level(logging.INFO, logger="notes_search")
    respose = client.get("/search", params={"q": "heap sort", "via": "x" * 500})
    assert respose.status_code == 200
    assert "via='" + "x" * 30 + "' mode=" in caplog.text

def test_search_reports_missing_words():
    response = client.get("/search", params={"q": "quicksort time complexity"})
    assert response.json()["missing"] == ["quicksort"]

def test_k_outside_1_to_50_is_rejected():
    for bad_k in [0, -1, 51]:
        response = client.get("/search", params={"q": "heap", "k": bad_k})
        assert response.status_code == 422

def test_robots_txt_allows_everything():
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text == "User-agent: *\nAllow: /\n"

def test_meaning_search_finds_a_word_the_notes_never_use():
    exact = client.get("/search", params={"q": "heapsort"}).json()
    meaning = client.get("/search", params={"q": "heapsort", "mode": "embed"}).json()
    assert exact["results"] == []
    assert meaning["mode"] == "embed"
    assert meaning["results"][0]["file"] == "MIT Algorithms lecture-8.pdf"

def test_unknown_mode_is_rejected():
    response = client.get("/search", params={"q": "heap", "mode": "magic"})
    assert response.status_code == 422

def test_shared_link_opens_the_search_page():
    response = client.get("/", params= {"q": "heapsort", "mode": "embed"})
    assert response.status_code == 200
    assert 'id="search-form' in response.text

def test_hybrid_mode_gives_the_ranking_i_measured():
    rank = make_ranker("hybrid", EMBED_WEIGHT)
    conn = sqlite3.connect("pages.db")
    for query in ["pq", "heapsort", "dijkstra"]:
        data = client.get("/search", params={"q": query, "mode": "hybrid"}).json()
        live = [(result["file"], result["page"]) for result in data["results"]]
        assert live == to_pages(conn, rank(query))
    conn.close()

def test_top_3_hybrid_results_are_the_first_3_of_the_top_10():
    top_10 = client.get("/search", params={"q": "pq", "mode": "hybrid", "k": 10}).json()["results"]
    top_3 = client.get("/search", params={"q": "pq", "mode": "hybrid", "k": 3}).json()["results"]
    assert len(top_10) == 10
    assert top_3 == top_10[:3]

def test_asking_for_more_results_does_not_change_the_first_10():
    top_10 = client.get("/search", params={"q": "dijkstra", "mode": "hybrid", "k": 10}).json()["results"]
    top_50 = client.get("/search", params={"q": "dijkstra", "mode": "hybrid", "k": 50}).json()["results"]
    assert len(top_50) == 50
    assert top_50[:10] == top_10

def test_only_both_mode_spells_out_short_forms():
    both = client.get("/search", params={"q": "pq", "mode": "hybrid"}).json()
    exact = client.get("/search", params={"q": "pq", "mode": "bm25"}).json()
    assert both["query"] == "pq"
    assert both["searched"] == "priority queue"
    assert both["terms"] == ["priority", "queue"]
    assert exact["searched"] == "pq"
