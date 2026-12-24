# Citation check

- Claims: 12
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (12 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 8 (decider errors: 0 of 32 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 4 sources) This often introduces latency, computational overhead, and irrelevant noise for simple questions the model could answer using its internal parameters . [1][3][4][13]
  - [1] unsupported. The provided passages describe Self-RAG's ability to skip retrieval and handle various scenarios, but they do not contain the specific claim about introducing latency, computational overhead, or irrelevant noise for simple questions.
  - [3] partial. the decider doubts it (p 0.09, confidence 0.58); The source explicitly states that the adaptive retrieval mechanism reduces latency and prevents irrelevant context corruption.
  - [4] supported. The passage explicitly states that standard RAG always retrieves even when internal parameters suffice, causing latency and noise.
  - [13] supported. The passage explicitly states that standard RAG leads to computational overhead and information noise when retrieving documents unnecessarily, which aligns with the claim regarding latency and irrelevant noise.
