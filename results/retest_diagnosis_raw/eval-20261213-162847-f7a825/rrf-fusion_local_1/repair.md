# Report repair

- Claims: 8 before, 8 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 88% before, 100% after
- Changes: 0 cited, 1 rewritten, 0 removed

## Changes

- **rewritten** A method involving BM25 and TF-IDF can use RRF to merge the rankings of each search result because the two search methods have different score calculation methods , .
  - now: A method involving BM25 and TF-IDF can use RRF to merge the rankings of each search result [3][6].
  - why: The passages describe using BM25 and dense retrieval (BGE-M3) with RRF, but they never mention TF-IDF or state that RRF is used due to different score calculation methods.; The source mentions the use of BM25, TF-IDF, and RRF together, but it does not explain the reason why RRF is used to merge rankings due to different score calculation methods.; The sources confirm that BM25, TF-IDF, and RRF are used together as a basic search method, but do not state why their score calculation methods are different.
