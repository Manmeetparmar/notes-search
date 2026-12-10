## Progress
- Day 1: ingested 39 MIT 6.006 PDFs (lectures + recitations), 236 pages, 2.2 s
- Day 2: text cleaning (ligatures, hyphenated words, whitespace) and tokenizer, with tests
- Day 3: inverted index built from scratch: 236 pages, 3059 unique words, 0.02 s
- Day 4: BM25 ranking from scratch + command-line search, 0.05 to 0.10 ms per query
- Day 5: evaluation with 30 hand-labelled questions; skipped 39 licence pages,
  added plural stemming, removed repeated page header.
  Now: 197 pages, 2686 unique words, 110 KB index, 27 tests passing
- Week 2: search page at / with snippets around the match, highlighted query words, and links that open the PDF at the right page, also added edge cases like  no pdf exist and add text for when word not found or when the server is down.


## Results (30 test questions)
| Version | recall@5 | MRR |
|---|---|---|
| BM25 baseline | 0.65 | 0.61 |
| + licence pages removed | 0.65 | 0.60 |
| + plural stemming | 0.63 | 0.61 |
| + repeated header removed | 0.62 | 0.60 |
| + "algorithm" label fixed | 0.63 | 0.62 |

Cleaning fixes made the data correct but barely changed ranking (changes of
0.01 to 0.02 are about one question). The 2 remaining misses, "DP" and "algo",
need the search to understand meaning, not just match words. Next step:
embedding search, compared on the same 30 questions.

## How to run
pip install -r requirements.txt
python3 -m src.ingest                  # PDFs in data/ -> pages.db
python3 -m src.index                   # pages.db -> index.pkl
python3 -m src.search "heap sort"      # top 10 pages in the terminal
uvicorn src.api:app --reload           # API at http://127.0.0.1:8000/docs | search page at http://127.0.0.1:8000/
python3 -m src.evaluate                # recall@5 and MRR on 30 questions
python3 -m pytest                      # 27 tests (API tests need index.pkl)