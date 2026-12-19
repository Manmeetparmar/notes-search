# Feedback round 1 (13 to 15 Dec 2026)

## How I collected it
- Shared the live site with classmates on Sunday 13 Dec (a LinkedIn post and personal
  messages), and sent one reminder on Monday.
- The server logs every search: the words, how many pages came back and the top page.
- A 4-question Google Form, linked at the top of the page.
- I only keep the searches here, no names and no times.

## What came in
- 78 logged searches. 3 were my own checks, so 75 came from classmates.
- 70 of them arrived in one burst, several per second, so that was one tester running
  a list of searches. The same person filled in the form. I count them as 1 tester.
- The other searches came from 2 or 3 more people typing by hand.
- 1 form answer. It said none of their searches found a useful page in the top 5, and
  listed the page each search should have found, which made labelling easy.
- Small numbers, but every search is real use I didn't write myself.

## How I sorted the searches
69 different searches (ignoring capital letters). For each one I checked the top 5
results and opened the PDFs.

| Group | Count | Searches |
|---|---|---|
| Worked: right page in the top 5 | 45 | e.g. dijkstra, avl, LCS, master theorem, subset sum |
| A. In the notes, but not in the top 5 | 2 | sorting (7th), binary search tree delete (23rd) |
| B. Written differently from the notes | 5 | heapsort, mergesort, djikstra, SRTBOT, dp |
| C. No right page in the notes | 15 | quicksort, quicksort time complexity, kruskal, kruskal minimum spanning tree, mst, prim, union find, union, rabin karp, string matching, red black tree (named, not taught), O(n log n), subproblems, Dsa, Reality gap |
| Only common words | 2 | the, a |

Why the A searches rank low:
- **sorting**: my stemmer only removes plurals, so "sorting" doesn't match "sort".
- **binary search tree delete**: the page that explains deleting never says "search"
  (the name "binary search tree" comes on the next page). Summary tables that list
  "binary", "search", "tree" and "delete(k)" together win.
- Close call: **BFS** only just worked (5th). The page that teaches it mostly writes
  "breadth-first search", and later pages that only mention BFS use the short form more.

Every A and B miss is the same problem: the words typed are not the words on the right
page (vocabulary mismatch). That is what embedding search should fix in week 3. I did
not change BM25 for these searches, because they are now part of my test set.

## Test set
The 45 + 2 + 5 = 52 searches with a right page are in `eval/classmates.csv`, labelled
with the lecture and recitation pages that teach the topic. I kept the ones that
worked too: a set made only of BM25's failures would make any new method look better.

BM25 on these 52: recall@5 = 0.73, MRR = 0.67.

## Bugs and design feedback
| Feedback | What I did |
|---|---|
| Joined words and typos give 0 results | Week 3 (embeddings). Since 14 Dec the page names the word it couldn't find |
| Out-of-syllabus searches showed unrelated pages | Fixed 14 Dec: the page says "Not in these notes: quicksort." |
| First load took about 50 s | Free hosting sleeps when idle. The page warns about it. Not fixing |
| Layout on laptop and phone | Fine |
| The form was called "Untitled form" | Renamed it |
| `/search?k=0` or `k=-1` gave odd results (found by testing odd inputs myself) | Fixed 15 Dec: `k` must be 1 to 50 |
