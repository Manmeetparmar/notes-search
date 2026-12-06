# notes-search
This is a search engine for your notes, it helps identify and rank important topics with help of all the previous papers and give the main pdf pages.it is currently in the initial phase 
## Progress
- Day 1: ingested 39 MIT 6.006 PDFs, 236 pages, 2.2 s
- Day 3: inverted index: 236 pages, 3059 unique words, 163 words per page on average, 124 KB, 0.01 s
## Results (30 test questions)
| Version | recall@5 | MRR |
|---|---|---|
| BM25 baseline | 0.65 | 0.61 |
| BM25, licence pages removed | 0.65 | 0.60 |