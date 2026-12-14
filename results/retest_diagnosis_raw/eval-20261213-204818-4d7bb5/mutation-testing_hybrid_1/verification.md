# Citation check

- Claims: 17
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (17 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 31 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) They are typically excluded from calculations , . [2][13]
  - [2] supported. The source explicitly states that equivalent mutants are excluded from the mutation score calculation.
  - [13] unsupported. The provided text does not contain information about what entities are excluded from calculations.
- **supported** (2 of 3 sources) High Mutation Score: A high score indicates that the test suite is highly sensitive to modifications . [2][23][29]
  - [2] supported. The passage explicitly states that a high mutation score indicates high sensitivity to code modifications.
  - [23] unsupported. The source states that the 'biggest value' of mutation testing is understanding why mutations survive rather than simply achieving a high score.
  - [29] supported. The passage explicitly states that a high mutation score indicates a robust (sensitive) test suite.
- **supported** (1 of 2 sources) This exposes a false sense of security—meaning tests execute the code lines, but fail to assert whether the code actually produces correct results , . [8][24]
  - [8] supported. The source explicitly states that high code coverage combined with undetected mutations indicates assertions execute code without verifying correct results, matching the claim.
  - [24] unsupported. The source discusses mutation scores and detecting faults but does not contain the specific phrasing about tests executing code lines while failing to assert correct results.
