# Citation check

- Claims: 11
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (11 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0 of 24 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 2 (together) sources) Where $r_m(d)$ is the rank of document $d$ in retrieval method $m$ (e.g., keyword or vector search) . [3][13]
  - [3] partial. the model's quote is not in the source: The source defines rank_i(d) as the rank of document d in result list i, which corresponds to the rank in a specific retrieval method.
  - [13] unsupported. The source uses the notation $r_m(d)$ in the RRF formula, but never explicitly defines it as 'the rank of document $d$ in retrieval method $m$.'
  - [3+13] supported. The sources define the rank in a retrieval list (i) as the rank in a specific method (m).
- **supported** (0 of 3 (together) sources) Furthermore, it requires no training data, score normalization, or complex hyperparameter tuning, making it the default hybrid fusion mechanism utilized across major search platforms like Elasticsearch, OpenSearch, and Azure AI Search . [1][2][11]
  - [1] partial. the decider doubts it (p 0.71, confidence 0.14); The source confirms RRF is the default method across the specified platforms and operates without score normalization.
  - [2] unsupported. The source mentions that Reciprocal Rank Fusion needs no score normalization or tuning, but it never states that this mechanism is the default utilized across major platforms like Elasticsearch or OpenSearch.
  - [11] partial. The source confirms RRF requires no training data but does not mention its utilization across specific platforms or the lack of score normalization and complex tuning.
  - [1+2+11] supported. The sources collectively confirm that RRF requires no training data, score normalization, or tuning, and is the default fusion method used by the specified search platforms.
