# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 93% (13 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 5 (decider errors: 0 of 26 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 3 sources) The full repository codebase at the specific commit state from right before the bug was fixed or the feature request was handled . [3][9][13]
  - [3] unsupported. The passages state the agent receives the codebase 'at the state it was in when the bug was filed', which contradicts the claim that it is the state 'right before the bug was fixed'.
  - [9] partial. the decider doubts it (p 0.68, confidence 0.10); The passage explicitly states that the task provides the code from the state before the fix, matching the claim.
  - [13] supported. The passage explicitly states that the repository snapshot used in SWE-bench instances is taken at the commit just before the fix.
- **partial** (0 of 1 sources) The Human-Authored Solution as a Rubric: The pipeline splits the merged human pull request to construct the test environment and grading rubric . [1]
  - [1] partial. the model's quote is not in the source: The source explicitly states that the pipeline splits a merged human PR into the 'gold patch' (source changes) and the 'test patch', noting that 'The human PR provides both the answer key and the grader for free' and that SWE-bench 'reuses the maintainers' own tests as the rubric.'
