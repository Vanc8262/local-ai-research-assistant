# Citation check

- Claims: 5
- Citation coverage: 80% (1 uncited)
- Citation accuracy: 25% (1 supported, 3 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 3 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited, 3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) Source mentions the version number 2.4.1 only in the context of a specific tool used for testing scenarios . [1]
  - [1] partial. the model's quote is not in the source: The source explicitly states that the tool uses mypy 2.4.1 in its description.
- **partial** (0 of 2 sources) Sources , , and others reference the version number 2.4.1 exclusively to define a threshold below which a specific software extension is vulnerable to an unauthenticated file upload remote code execution flaw . [2][4]
  - [2] partial. the decider doubts it (p 0.13, confidence 0.43); The source explicitly lists version 2.4.1 as the patched version where versions below are vulnerable.
  - [4] partial. the decider doubts it (p 0.13, confidence 0.43); The source explicitly lists version 2.4.1 as the patched version where the vulnerability ends, supporting the claim that versions below 2.4.1 are vulnerable.
  - [2+4] unsupported. The sources state that versions below 2.4.1 are vulnerable and 2.4.1+ is patched, rather than exclusively defining 2.4.1 as the threshold.
- **partial** (0 of 1 sources) Source uses a similar numeric format (2026.4.16) but identifies it solely as a project identifier related to an electronic competition rather than defining semantic versioning rules . [3]
  - [3] partial. the model's quote is not in the source: The source explicitly uses the semantic versioning format v1.0.0, while identifying itself as an electronic competition project rather than defining general rules.
- **uncited** Consequently, none of the available sources state the meaning of the individual numbers in a semantic version string or provide guidance on incrementing them. 
