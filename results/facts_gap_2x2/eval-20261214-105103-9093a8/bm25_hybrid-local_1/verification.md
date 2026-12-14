# Citation check

- Claims: 10
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (10 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 13 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) BM25 applies a sublinear term frequency normalization formula to prevent a single term from unfairly dominating the score after a certain threshold . [1][2]
  - [1] unsupported. The provided text describes the function of the adjustment but does not explicitly state that the formula is 'sublinear'.
  - [2] supported. The source explicitly states that BM25 uses a sublinear term frequency normalization formula.
- **supported** (1 of 2 sources) It determines the strength with which a document’s length—measured against the average document length of the corpus ($\text{avgdl}$)—is penalized or normalized . [1][8]
  - [1] unsupported. The source mentions parameter 'b' controls how strongly document length is normalized but does not contain the specific claim about determining strength based on document length measured against avgdl.
  - [8] supported. The source explicitly states that parameter b adjusts the effect of document length normalization.
