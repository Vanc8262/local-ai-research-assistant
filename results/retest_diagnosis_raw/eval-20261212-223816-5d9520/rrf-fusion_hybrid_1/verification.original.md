# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 95% (18 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0)
- Result: fails (1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) $d$ is a candidate document . [1][9]
  - [1] unsupported. The claim uses a variable '$d$' which is not defined or mentioned in the provided passages.
  - [9] supported. The source explicitly defines $d$ as a candidate document chunk in the context of the RRF formula.
- **partial** (0 of 2 sources) $M$ represents the set of retrieval systems (lexical and vector search running in parallel) . [1][9]
  - [1] unsupported. The letter M is not mentioned in the provided passages.
  - [9] partial. The source defines M as the set of search algorithms (Vector Search and BM25), which aligns with the concept of lexical and vector search but uses different terminology.
  - [1+9] partial. the decider doubts it (p 0.13, confidence 0.45); Source 9 explicitly defines M as the set of search algorithms (Vector Search and BM25), and Source 1 confirms these systems run in parallel.
