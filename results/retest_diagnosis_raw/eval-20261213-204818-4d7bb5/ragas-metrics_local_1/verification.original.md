# Citation check

- Claims: 9
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 44% (4 supported, 3 partial, 2 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 5 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 unsupported, 3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unsupported** (0 of 1 sources) The second dimension checks the ability of the LLM to exploit those passages faithfully . [3]
  - [3] unsupported. The source lists 'ability of the LLM to exploit such passages faithfully' as a dimension but does not specify that it corresponds to the 'second dimension'.
- **partial** (0 of 1 sources) The framework allows for reference-free evaluation, meaning it does not rely on ground truth human annotations for these checks . [4]
  - [4] partial. the model's quote is not in the source: The source explicitly states that the framework evaluates dimensions without relying on ground truth human annotations.
- **partial** (0 of 1 sources) Another metric, Answer relevancy, reverse-engineers a question from the answer to see if it maps back to the original query . [1]
  - [1] partial. the decider doubts it (p 0.58, confidence 0.02); The source explicitly states that Answer relevancy reverse-engineers a question from the answer and fails to map a refusal back to the original query.
- **partial** (0 of 1 sources) A third metric, Context precision, evaluates how well the retrieved context matches the needs of the answer . [1]
  - [1] partial. The passages define Context precision as checking if retrieved chunks are relevant to the question (which implies matching needs), though the full definition sentence is cut off in the provided text.
- **unsupported** (0 of 1 sources) The fourth metric mentioned in the implementation suite is often associated with grounding or hallucination detection, though the specific name varies by integration (e.g., DeepEval suite components) . [1]
  - [1] unsupported. The source mentions implementing 'four core RAG metrics' but does not identify them by name nor specify that the fourth one is associated with grounding or hallucination detection.
