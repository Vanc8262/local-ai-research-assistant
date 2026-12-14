# Citation check

- Claims: 17
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 71% (12 supported, 3 partial, 2 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 13 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 unsupported, 3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) The Ragas framework uses a suite of metrics to evaluate both the retrieval and generation stages of a RAG pipeline . [1]
  - [1] partial. The passage identifies specific metrics used by Ragas, such as context precision and response relevancy, which span both retrieval and generation stages.
- **partial** (0 of 1 sources) Context Recall [1]
  - [1] partial. the model's quote is not in the source: The source defines Context Recall as a retrieval metric that checks for missing chunks the answer needed.
- **unsupported** (0 of 1 sources) Faithfulness: This is one generation metric that checks whether the LLM exploited passages faithfully . [5]
  - [5] unsupported. The passages mention the need to evaluate 'the ability of the LLM to exploit such passages in a faithful way,' but they do not define a specific metric named 'Faithfulness.'
- **unsupported** (0 of 2 sources) Answer Relevancy / Response Relevancy: These metrics are used to check the quality of the generation . [4][5]
  - [4] unsupported. The passages mention that RAGAs metrics evaluate the quality of the generation but do not mention the specific metrics 'Answer Relevancy' or 'Response Relevancy'.
  - [5] unsupported. The source mentions that the quality of the generation itself is one dimension evaluated by a suite of metrics, but it does not mention the specific metrics 'Answer Relevancy' or 'Response Relevancy'.
- **partial** (0 of 1 sources) Noise Sensitivity: This is also listed as a generation metric . [1]
  - [1] partial. The source lists Noise Sensitivity as a Ragas RAG metric but does not explicitly classify it as a generation metric.
