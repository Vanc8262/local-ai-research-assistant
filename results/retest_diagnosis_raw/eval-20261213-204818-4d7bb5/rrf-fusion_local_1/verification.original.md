# Citation check

- Claims: 15
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 60% (9 supported, 3 partial, 3 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 11 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (3 unsupported, 3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unsupported** (0 of 1 sources) This method combines multiple retrieval systems, typically fusing lexical and semantic search results, but it treats every retriever equally without adapting to specific query traits . [2]
  - [2] unsupported. The source discusses convex combination which adapts weights via parameter tuning, contradicting the claim that the method treats every retriever equally.
- **unsupported** (0 of 1 sources) Other configurations set a fixed kappa value, like $\kappa = 60$, specifically for merging dense and sparse vector outputs . [10]
  - [10] unsupported. The provided passages describe a RAG system using hybrid search but do not mention setting a fixed kappa value of 60.
- **unsupported** (0 of 1 sources) Because of this static nature, RRF may fail to account for differences in retriever quality differentials between specific queries . [1]
  - [1] unsupported. The source indicates that Adaptive RRF *can* identify retriever quality differentials, contradicting the claim that standard RRF fails to do so due to its static nature.
- **partial** (0 of 1 sources) Even when RRF outperforms alternatives in certain domains, studies have found it sensitive to its parameters compared to convex combination methods . [2]
  - [2] partial. the decider doubts it (p 0.18, confidence 0.32); The source explicitly states that RRF is sensitive to its parameters, which supports the claim regarding its sensitivity compared to other methods.
- **partial** (0 of 1 sources) Educational applications sometimes apply metadata constraints before retrieval and then combine sparse and dense search with reciprocal rank fusion to enforce validity . [7]
  - [7] partial. The source confirms the use of metadata constraints and the combination of sparse/dense search with reciprocal rank fusion, but does not explicitly mention 'enforcing validity' in that specific sentence.
- **partial** (0 of 1 sources) Mathematical community question answering systems also utilize RRF to combine several component approaches, including term selection, augmentation, and re-weighting strategies . [9]
  - [9] partial. the decider doubts it (p 0.70, confidence 0.12); The passage explicitly states that RRF is used to combine the mentioned component approaches.
