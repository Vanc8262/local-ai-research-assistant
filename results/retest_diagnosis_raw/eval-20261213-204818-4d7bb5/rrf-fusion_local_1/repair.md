# Report repair

- Claims: 15 before, 10 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 60% before, 100% after
- Changes: 0 cited, 1 rewritten, 5 removed

## Changes

- **removed** This method combines multiple retrieval systems, typically fusing lexical and semantic search results, but it treats every retriever equally without adapting to specific query traits .
  - why: The source discusses convex combination which adapts weights via parameter tuning, contradicting the claim that the method treats every retriever equally.
- **removed** Other configurations set a fixed kappa value, like $\kappa = 60$, specifically for merging dense and sparse vector outputs .
  - why: The provided passages describe a RAG system using hybrid search but do not mention setting a fixed kappa value of 60.
- **removed** Because of this static nature, RRF may fail to account for differences in retriever quality differentials between specific queries .
  - why: The source indicates that Adaptive RRF *can* identify retriever quality differentials, contradicting the claim that standard RRF fails to do so due to its static nature.
- **removed** Even when RRF outperforms alternatives in certain domains, studies have found it sensitive to its parameters compared to convex combination methods .
  - why: its rewrite failed too: the decider doubts it (p 0.02, confidence 0.87); The passage explicitly states that RRF is sensitive to its parameters.
- **rewritten** Educational applications sometimes apply metadata constraints before retrieval and then combine sparse and dense search with reciprocal rank fusion to enforce validity .
  - now: Educational applications sometimes apply metadata constraints before retrieval and then combine sparse and dense search with reciprocal rank fusion [7].
  - why: The source confirms the use of metadata constraints and the combination of sparse/dense search with reciprocal rank fusion, but does not explicitly mention 'enforcing validity' in that specific sentence.
- **removed** Mathematical community question answering systems also utilize RRF to combine several component approaches, including term selection, augmentation, and re-weighting strategies .
  - why: the decider doubts it (p 0.70, confidence 0.12); The passage explicitly states that RRF is used to combine the mentioned component approaches.
