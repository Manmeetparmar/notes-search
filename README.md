# notes-search
![tests](https://github.com/Manmeetparmar/notes-search/actions/workflows/tests.yml/badge.svg)

A search engine for lecture notes, written from scratch in Python: an inverted index,
BM25 ranking, a FastAPI backend and a small search page. It currently searches the
MIT 6.006 algorithms lecture notes.

**Try it live:** https://notes-search.onrender.com
(free hosting: if nobody has used it for 15 minutes, the first load can take up to a minute while the server wakes up)
Every search has its own link, e.g. [heapsort, matched by meaning](https://notes-search.onrender.com/?q=heapsort&mode=embed).

**Demo (under 2 minutes):** "heapsort" by exact words finds nothing; by meaning, the heap sort page comes first.

https://github.com/user-attachments/assets/59e4a5ee-2ea3-42eb-b3f0-3e26ce839a48

**Testing with an AI assistant:** AI tools may refuse this site. While the free server sleeps, Render answers
/robots.txt with "Disallow: /" for it, and tools remember that for a while. They also only open links a person
pastes into the chat, e.g. https://notes-search.onrender.com/search?q=heapsort. If a tool refuses, use the site in a browser.

## Progress
- Day 1: ingested 39 MIT 6.006 PDFs (lectures + recitations), 236 pages, 2.2 s
- Day 2: text cleaning (ligatures, hyphenated words, whitespace) and tokenizer, with tests
- Day 3: inverted index built from scratch: 236 pages, 3059 unique words, 0.02 s
- Day 4: BM25 ranking from scratch + command-line search, 0.05 to 0.10 ms per query
- Day 5: evaluation with 30 hand-labelled questions; skipped 39 licence pages,
  added plural stemming, removed repeated page header.
  Now: 197 pages, 2686 unique words, 110 KB index, 27 tests passing
- Week 2: search page at / with snippets around the match, highlighted query words, and links that open the PDF
  at the right page. It handles a search with no matches, a missing PDF and the server being down.
- Deployed on Render with Docker, so anyone can search the notes online. It only redeploys after both CI jobs pass.
- First feedback round: the page now says which search words aren't in the notes at all (e.g. "quicksort"),
  instead of quietly showing pages that only match the other words.
- Week 3: embedding search with all-MiniLM-L6-v2 (run with fastembed on ONNX Runtime, no PyTorch),
  cosine similarity in NumPy, compared with BM25 on both test sets.
- Pages split into 100-word chunks (20 words overlap) so the model reads every word, not just the first
  256 tokens; a page scores as its best chunk.
- Embedding search is live: "Match by: exact words / meaning" on the page (`/search?mode=embed` in the API).
  The model is built into the Docker image, so the server never downloads it while running.
- Compared the two methods question by question (`src/compare.py`): embeddings win more often,
  but BM25 still wins on exact terms like "pq".
- Every search is a shareable link (`/?q=heapsort&mode=embed`): the page reads the search from the address,
  and updates the address after each search without adding steps to the Back button.
- Hybrid search, first try: reciprocal rank fusion of the BM25 and embedding rankings (`src/hybrid.py`).
  About level with embeddings alone so far (see Results).
- 30 held-out test searches on topics the first two sets barely cover, committed before running any method on
  them. The hybrid's embedding weight is tuned only on the other 82 searches (`src/tune.py`).
- Hybrid search is live and is the page's default: "Match by: both / exact words / meaning" (`/search?mode=hybrid`
  in the API). A test checks that the site gives the same ranking that `src/evaluate.py` measures.
- Paired bootstrap (`src/bootstrap.py`): checks whether a gap between two methods could be luck. Hybrid over BM25 is
  clear on the 82 tuning searches and just misses on the 30 held-out ones.
- The hybrid now merges the top 50 of each list instead of the top 10, so asking the API for more results never
  changes the first ones.
- Worked out how many test searches are needed (`src/howmany.py`), then ran one test, planned in advance, on 60 new
  held-out searches (`eval/heldout2.csv`). The hybrid clearly beats BM25 there too, and ties with embeddings on MRR.
- Short searches like "pq" and "dp" now work: a search that is only a short form is swapped for its full words,
  and the page says so. Longer searches are left alone, because swapping there made results slightly worse.
- "what is dp" now works like "dp". Measured how question wording changes each method (`src/rephrase.py`): BM25 drops
  a lot, embeddings hardly at all.
- Searches from a shared link are now marked in the log, and `src/readlog.py` turns the log into a list of new real
  searches. The next test, on searches from real people, is planned under Results.

## Results

### My 30 test questions
| Version | recall@5 | MRR |
|---|---|---|
| BM25 baseline | 0.65 | 0.61 |
| + licence pages removed | 0.65 | 0.60 |
| + plural stemming | 0.63 | 0.61 |
| + repeated header removed | 0.62 | 0.60 |
| + "algorithm" label fixed | 0.63 | 0.62 |
| Embeddings (all-MiniLM-L6-v2, whole page) | 0.71 | 0.67 |
| Embeddings, 100-word chunks | 0.74 | 0.68 |
| Hybrid: BM25 + embeddings, reciprocal rank fusion | 0.72 | 0.67 |

Cleaning fixes made the data correct but barely changed ranking (changes of
0.01 to 0.02 are about one question). The 2 remaining misses, "DP" and "algo",
need the search to understand meaning, not just match words. Embedding search
still misses both: the model splits "DP" into "d" + "p" and doesn't know what it stands for.

### 52 real searches from classmates
In December 2026 I shared the live site with classmates and logged every search.
I kept each search that has a right page in the notes (52, most from one tester),
labelled it, and saved it as a second test set: `eval/classmates.csv`.

| Version | recall@5 | MRR |
|---|---|---|
| BM25 | 0.73 | 0.67 |
| Embeddings (all-MiniLM-L6-v2, whole page) | 0.74 | 0.77 |
| Embeddings, 100-word chunks | 0.85 | 0.82 |
| Hybrid: BM25 + embeddings, reciprocal rank fusion | 0.83 | 0.83 |

Embeddings found heapsort, mergesort, djikstra, SRTBOT and the BST delete page, which BM25 missed.
They lost on short exact terms: "pq" dropped out of the top 10 and "avl" fell from 1st to 6th.
The model reads at most 256 tokens and drops the rest, which was about half of my text.
So I split pages into 100-word chunks with 20 words of overlap and score each page by its best chunk.
100 words is about 160 tokens (about 200 on formula-heavy pages), so every word is read.
I picked 100 from that limit, not from these scores: 80 and 120 words gave 0.80 and 0.77 here,
and moved my own 30 questions up and down, so the test sets are too small to choose between them.

These are short keyword searches, which suit word matching, so the score is higher
than on my own longer questions. Every miss is the right topic in different words:
heapsort, mergesort, djikstra, SRTBOT and dp are written differently in the notes, and
the page that explains deleting from a binary search tree never uses the word "search".
I kept every labelled search, not only the misses: a test set made only of BM25's
failures would make any new method look better by default.
What came in and how I sorted it: `notes/feedback.md`.

### Question by question
Averages hide which searches each method gets right, so `src/compare.py` runs both on every
question and compares the rank of the first right page.

| Test set | Embeddings better | BM25 better | Same rank | Neither in top 10 | MRR if I always picked the better one |
|---|---|---|---|---|---|
| My 30 questions | 10 | 6 | 12 | 2 | 0.79 (BM25 0.62, embeddings 0.68) |
| 52 classmates' searches | 18 | 6 | 27 | 1 | 0.87 (BM25 0.67, embeddings 0.82) |

Embeddings win on misspellings, joined-up words and different wording: heapsort, djikstra,
mergesort, SRTBOT, binary search tree delete. BM25 wins when the search uses an exact word
the right page uses: "pq" (the model doesn't know it means priority queue) and long, specific
searches like "Dijkstra priority queue running time with a binary heap". Neither finds "DP"
or "algo". Each method wins searches the other loses, so combining them should beat both.
That's next: hybrid search.

### Hybrid search, first try
`src/hybrid.py` merges the two top-10 lists with reciprocal rank fusion (RRF): a page gets
1/(60 + rank) from each list it is in, and pages are sorted by the total. It uses positions,
not scores, because BM25 scores and cosine similarities are on different scales. 60 is the
usual value from the paper that introduced RRF (Cormack et al., 2009); I didn't tune it.

It comes out about level with embeddings alone (tables above), far from the 0.87 that picking
the better method for each search would give. With 60, a page in both lists always scores at
least 2/70, more than any page in only one list (at most 1/61), so every page both methods
found comes first. That helps when both find the right page ("Dijkstra running time": 2nd to
1st) and rescues "pq" (outside the top 10 to 6th). But when only one method finds it, it sinks:
"binary search tree delete" falls from 4th to 8th, and "sorting", 7th by BM25, drops out of
the top 10. Next is deciding how much to trust each method. A change of 0.01 is about one
search here, so I'll add more test searches before tuning anything.

### Tuning the hybrid, and a held-out test
The first two test sets label 85 of the 197 pages, mostly popular topics. So I added 30 more searches on
topics they barely cover (`eval/heldout.csv`; now 138 pages are labelled): 10 keyword searches, 10 full
questions and 10 casual ones. They were drafted with an AI tool, and three that didn't match their pages
were rewritten. I committed the file before running any method on it.

`src/tune.py` tries different weights for the embedding list on the other 82 searches. Weight 4 was best
(MRR 0.788, against 0.769 with equal weights and 0.768 for embeddings alone), but 3 to 10 are nearly the
same. Then I ran the held-out set once:

| 30 held-out searches | recall@5 | MRR |
|---|---|---|
| BM25 | 0.68 | 0.74 |
| Embeddings, 100-word chunks | 0.82 | 0.81 |
| Hybrid, equal weights | 0.82 | 0.83 |
| Hybrid, embedding weight 4 | 0.78 | 0.87 |

With weight 4, the first right page is higher than with embeddings alone on 5 searches and lower on 1, so
MRR goes up from 0.81 to 0.87. The cost is recall@5: on 3 searches a right page drops out of the top 5.
The 82 tuning searches show the same pattern, but smaller (MRR 0.77 to 0.79, recall@5 0.81 to 0.80).
30 searches are too few to be sure, so I read this as a good sign, not proof.

### Why the page now searches with both
The page used to open on exact words (BM25), so anyone who didn't touch the switch got only that. The table compares
that old default with the hybrid (embedding weight 4). "First" counts searches where the top result is a right page:

| Test set | BM25: first | Hybrid: first | BM25: MRR | Hybrid: MRR |
|---|---|---|---|---|
| My 30 questions | 14 | 16 | 0.62 | 0.67 |
| 52 classmates' searches | 27 | 41 | 0.67 | 0.86 |
| 30 held-out searches | 20 | 24 | 0.74 | 0.86 |

The weight was tuned on the first two sets, so the held-out row is the fair one. Two costs: a search takes a few
milliseconds instead of under 0.1, and it always returns 10 pages, even for a word the notes don't contain. The page
still says "Not in these notes: ..." in that case. The API's default is still `mode=bm25`, so old API links
give the same results as before.

### How sure am I about these gaps?
A gap on 30 searches can come from a few lucky ones. `src/bootstrap.py` checks this with a paired bootstrap: take the
gap between two methods on each search, draw the same number of searches again at random (repeats allowed), average
them, and do that 10,000 times. The middle 95% of those averages is the interval. If it includes 0, the gap isn't proven.

| Hybrid compared with | Searches | MRR gap | 95% interval | Verdict |
|---|---|---|---|---|
| BM25 | 82 tuning | +0.138 | +0.058 to +0.220 | clear gap |
| BM25 | 30 held-out | +0.121 | -0.007 to +0.248 | not proven |
| Embeddings | 82 tuning | +0.021 | -0.016 to +0.058 | not proven |
| Embeddings | 30 held-out | +0.045 | -0.037 to +0.129 | not proven |

The hybrid clearly beats BM25 on the tuning searches. The held-out gap is nearly as big, but 30 searches are just too
few to confirm it. I can't claim that the hybrid beats embeddings alone. The weight was tuned on the 82 searches, so
those rows are slightly kind to the hybrid.

### 60 more held-out searches
30 searches were too few, so `eval/heldout2.csv` adds 20 keyword searches, 20 full questions and 20 casual ones
(now 174 pages are labelled). I wrote the keyword searches. The other 40 were drafted with an AI tool that had
already read the notes and the results above, so they may not sound like real students. The tool also checked the
labels against the PDFs, and the labels of 14 searches were corrected before any method was run on them.

### How many searches are enough?
`src/howmany.py` answers this before I collect anything. It treats the gaps on the 82 tuning searches as typical,
draws a test set of a given size from them 1,000 times, and counts how often the interval is above 0:

| Searches | Chance of a clear win over BM25 | Over embeddings |
|---|---|---|
| 30 | 58% | 20% |
| 60 | 85% | 23% |
| 100 | 97% | 27% |
| 400 | 100% | 69% |

So my first 30 were only a bit better than a coin flip, and 60 is enough for BM25 (80% is the usual target). A win
over embeddings would need more than 400, so I'm not trying to show one.

**The plan, committed before running anything on the new set:** `eval/heldout2.csv` has 60 new searches, 20 keyword
searches, 20 full questions and 20 casual ones (the section above says who wrote them). There is one main test, run
once: MRR, hybrid minus BM25, on these 60 alone. If the 95% interval is above 0, I call the gap proven. If it isn't,
I say so and don't add more searches until it is. The first 30 aren't mixed in, because I've already seen their
result.

### Result on the 60 new searches
| Method | recall@5 | MRR | Right page first |
|---|---|---|---|
| BM25 | 0.63 | 0.63 | 32 |
| Embeddings, 100-word chunks | 0.71 | 0.76 | 39 |
| Hybrid, embedding weight 4 | 0.76 | 0.76 | 38 |

| Hybrid compared with | MRR gap | 95% interval | Verdict |
|---|---|---|---|
| BM25 (the main test) | +0.132 | +0.035 to +0.228 | clear gap |
| Embeddings | +0.000 | -0.045 to +0.048 | not proven |

The main test is a clear gap: the hybrid beats BM25 on searches that played no part in tuning. The gap is smaller on
the 20 keyword searches I wrote (+0.09) than on the 40 AI-drafted ones (+0.15). Keyword searches also suit BM25
better, so I can't say which of the two is the reason.

The hybrid does not beat embeddings alone. Its lead of 0.045 on the first 30 searches doesn't show up here, so I
don't count on it. It is still the page's default, because it isn't measurably worse either and I won't change it
over noise.

### Merging 50 pages from each list, not 10
The hybrid used to merge the top 10 of each list, or more if someone asked the API for more results. That was a bug:
the order of the first 10 depended on how many were requested (asking for 20 changed them on 64 of the 82 tuning
searches). Now it always merges 50, the most the API lets anyone ask for, so the order stays the same. The search
page always asks for 10, so visitors never saw the bug.

I chose 50 to fix that, not for the score. On the tuning searches MRR stayed at 0.788 and recall@5 went from 0.799 to
0.815. On the held-out set, run once after choosing 50, recall@5 stayed at 0.78 and MRR went from 0.87 to 0.86. The
tables in "Hybrid search, first try" and "Tuning the hybrid, and a held-out test" were measured with 10.

### Short searches like "pq" and "dp"
The hybrid still missed "pq", "dp" and "algo". The notes introduce BFS, DFS and DAG next to their full names, but
never these three, so neither method could link them. `src/hybrid.py` now has a small list of full names. If the
whole search is one of these short forms, it is swapped. "Exact words" still searches for exactly what was typed.

My first version swapped short forms inside longer searches too. The 82 tuning searches gave both versions the same
score, because only one longer search there has a short form. So I took the 12 tuning searches that contain the full
words and retyped them with the short form (`eval/shortforms.csv`):

| 12 retyped searches | recall@5 | MRR |
|---|---|---|
| Before | 0.69 | 0.69 |
| Every short form swapped | 0.78 | 0.67 |
| Swapped only if it's the whole search | 0.78 | 0.79 |

On the 82 tuning searches MRR goes from 0.788 to 0.827 and recall@5 from 0.815 to 0.852. That is not evidence that
new searches get better: the whole gain comes from four searches ("DP", "dp", "algo" and "pq"), and I wrote the list
because I saw them fail. What I can say is that nothing else changes. No held-out search is only a short form (a test
checks this), so the held-out results above still hold. The tuning-set numbers in the sections above are from before
this change.

Questions such as "what is dp" or "full form of pq" are now swapped too: asking words ("what", "does", "mean", ...)
are ignored when looking for a short form. "what is dp" went from 32nd to 1st. No tuning or held-out search changes.

### Does it matter how you ask?
"what is heapsort" should find the same page as "heapsort". `src/rephrase.py` rewords the 71 keyword searches of the
tuning sets and measures MRR again:

| Wording | BM25 | Embeddings | Hybrid |
|---|---|---|---|
| as typed | 0.65 | 0.77 | 0.83 |
| what is ... | 0.55 | 0.79 | 0.80 |
| how does ... work | 0.60 | 0.76 | 0.79 |
| what does ... mean | 0.47 | 0.79 | 0.78 |
| tell me about ... | 0.45 | 0.76 | 0.75 |

Embeddings hardly notice. BM25 treats "tell" as a rare, important word, because only 2 pages contain it, and that
pulls the hybrid down too. I tried dropping asking words from the BM25 half: the reworded searches improve (0.75 to
0.79 for "tell me about ..."), but a script made those, and on the 82 real searches only two move, one up and one
down. It would also change 52 of the 90 held-out searches, which I can't use for a fair test again. So it isn't live.
It needs new real searches first.

### Next test: searches from real people
49 of the 90 held-out searches are full questions, but only 2 of the 52 real ones are. So the held-out sets don't show
how people really type. And in the December round, 70 of the 75 searches came from one tester. This round is meant to
fix both.

**The plan, committed before sharing the link:**
- People get a link ending in `?via=friends`. The page adds a random code for each visit, so the log shows which
  searches belong together, but not who typed them. I don't use that link for my own checks.
- `src/readlog.py` keeps only new searches: no repeats, nothing from the older test sets, at most 10 from one visit.
- They are labelled by reading the notes, before any method is run on them. Searches with no right page in the notes
  are counted, but can't be scored.
- There is one main test, run once: MRR, hybrid (weight 4) minus BM25. It runs when 60 searches are labelled, or on
  31 January 2027 with whatever is there. If the 95% interval is above 0, I call the gap proven.
- Going by the 90 held-out searches, 60 searches have a 76% chance of showing a clear gap. If this one isn't clear, I
  say so.
- The asking-words fix above isn't part of this test, because it only affects searches with asking words. If fewer
  than 1 in 5 of the new searches are questions, I drop it.

## How to run
```
pip install -r requirements.txt
python3 -m src.ingest                  # PDFs in data/ -> pages.db
python3 -m src.index                   # pages.db -> index.pkl
python3 -m src.embed                   # pages.db -> embeddings.npz, 100-word chunks (downloads the 90 MB model once)
python3 -m src.embed 120 24            # the same with another chunk size and overlap (in words)
python3 -m src.search "heap sort"      # top 10 pages in the terminal
uvicorn src.api:app --reload           # API at http://127.0.0.1:8000/docs | search page at http://127.0.0.1:8000/
python3 -m src.evaluate                # recall@5 and MRR on my 30 questions
python3 -m src.evaluate eval/classmates.csv   # the same on 52 real searches
python3 -m src.evaluate eval/classmates.csv embed   # the same with embedding search
python3 -m src.evaluate eval/classmates.csv hybrid  # BM25 + embeddings, merged by rank
python3 -m src.evaluate eval/classmates.csv hybrid 4   # the same with embedding weight 4, as on the live site
python3 -m src.tune                    # tries embedding weights and pool sizes on the 82 tuning searches
python3 -m src.bootstrap hybrid bm25 eval/heldout.csv   # could the gap between two methods be luck?
python3 -m src.bootstrap hybrid bm25 eval/heldout2.csv  # the main test, on the 60 new searches
python3 -m src.howmany hybrid bm25 eval/questions.csv eval/classmates.csv   # how many searches would show the gap?
python3 -m src.evaluate eval/heldout.csv hybrid 4   # held-out searches, embedding weight 4
python3 -m src.evaluate eval/shortforms.csv hybrid 4   # 12 tuning searches retyped with pq, dp and algo
python3 -m src.rephrase                # the same searches reworded as questions, all three methods
python3 -m src.readlog real.log        # new real searches from a copy of the server log
python3 -m src.compare eval/classmates.csv          # both methods, question by question
python3 -m pytest                      # 77 tests (API tests need index.pkl and embeddings.npz)
```
Or run everything in Docker (it builds the index and the embeddings inside the image):
```
docker build -t notes-search .
docker run -p 8000:8000 notes-search   # then open http://127.0.0.1:8000/
```

## Data and licence
The PDFs in `data/` are the lecture notes and recitations of
[MIT 6.006 Introduction to Algorithms, Spring 2020](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/).
They are kept in this repo so the app can be built from it alone.
pages.db, index.pkl and embeddings.npz are built from them and are not committed.

Erik Demaine, Jason Ku, and Justin Solomon. 6.006 Introduction to Algorithms. Spring 2020.
Massachusetts Institute of Technology: MIT OpenCourseWare, https://ocw.mit.edu/.
License: [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Deployment
The live site runs on [Render](https://render.com)'s free tier. Render builds the
Dockerfile from this repo and redeploys when a push to `main` passes both CI jobs.
It sends traffic to a new version only after `/health` answers.

The embedding model (90 MB) is downloaded while the image is built and saved inside it.
`HF_HUB_OFFLINE=1` stops the running server from downloading anything, so a missing model fails
loudly in CI instead of slowing down every cold start. Measured in Docker at the free tier's limits
(0.1 CPU, 512 MB): memory went from 37 MB to 192 MB, startup from 6 s to 11 s, and a meaning
search takes about 5 to 8 ms on the server.
