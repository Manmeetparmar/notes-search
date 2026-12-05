# Data cleaning notes

## Data
- 39 MIT 6.006 PDFs (lectures + recitations), 236 pages after ingest
- Search latency: 0.05 to 0.10 ms per query

## Problems found in the extracted text
| Problem | Real example | Status |
|---|---|---|
| Licence page at the end of each PDF | recitation-11 p6: "MIT OpenCourseWare https://ocw.mit.edu ... Terms of Use" (39 such pages, 17% of the index) | not fixed |
| Same header on every page 1 | "Introduction to Algorithms: 6.006 Massachusetts Institute of Technology Instructors: Erik Demaine, Jason Ku, and Justin Solomon" | not fixed |
| Code line numbers become text | recitation-7 p8: "1 2 3 4 5 ... 51" | not fixed |
| Maths symbols broken | "a 6=0" should be a ≠ 0, "n2" should be n² | not fixing (hard, low value) |
| Page number at start of text | "5 Lecture 8: Binary Heaps" | harmless |
| fi/fl ligatures, extra whitespace | fixed by clean() | fixed |

## Search queries that gave bad results
| Query | What went wrong | Why |
|---|---|---|
| "dynamic programing" | DP pages only 4th and 5th; "dynamic array" pages won | typo: "programing" matches nothing, so only "dynamic" counted |
| "DP" | only 1 result | abbreviation not linked to "dynamic programming" |
| "algo" | 0 results | no partial-word matching ("algo" is not "algorithm") |
| "VECTOR" | 0 results | no synonyms (the notes say "array") |
| "BIG O" | only 3 results | "o" is dropped as a single letter, so only "big" is searched |
| "data structure" | singular and plural don't match | no stemming: "structure" is not "structures" |
| "quick sort" | results are just about "sort" | quicksort isn't in these notes, but we don't say "no good match" |

## Queries that worked well
- "heap sort": Lecture 8 (Binary Heaps) is #1, and 7 of the top 10 are heap pages
- "AVL", "binary": the right lectures are at the top

## Fix next
1. Skip the licence pages during ingest
2. Remove the repeated page-1 header
3. Simple stemming (structures becomes structure)
