# Citation check

- Claims: 8
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 88% (7 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 7 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 2 sources) A method involving BM25 and TF-IDF can use RRF to merge the rankings of each search result because the two search methods have different score calculation methods , . [3][6]
  - [3] unsupported. The passages describe using BM25 and dense retrieval (BGE-M3) with RRF, but they never mention TF-IDF or state that RRF is used due to different score calculation methods.
  - [6] partial. The source mentions the use of BM25, TF-IDF, and RRF together, but it does not explain the reason why RRF is used to merge rankings due to different score calculation methods.
  - [3+6] partial. The sources confirm that BM25, TF-IDF, and RRF are used together as a basic search method, but do not state why their score calculation methods are different.
