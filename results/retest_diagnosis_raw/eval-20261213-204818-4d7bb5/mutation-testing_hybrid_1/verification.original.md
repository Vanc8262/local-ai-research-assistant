# Citation check

- Claims: 17
- Citation coverage: 94% (1 uncited)
- Citation accuracy: 94% (15 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 28 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited, 1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) They are typically excluded from calculations , . [2][13]
  - [2] supported. The source explicitly states that equivalent mutants are excluded from the mutation score calculation.
  - [13] unsupported. The provided text does not contain information about what entities are excluded from calculations.
- **uncited** $$\text{Mutation Score} = \left(\frac{\text{Killed Mutants}}{\text{Total Mutants} - \text{Equivalent Mutants}}\right) \times 100$$ 
- **partial** (0 of 3 sources) High Mutation Score: A high score (e.g., 80% to 90%+) indicates that the test suite is robust, highly sensitive to modifications, and capable of catching simulated defects , , . [2][23][29]
  - [2] partial. missing: 80%, 90%. The source confirms the sensitivity aspect but does not explicitly mention 'robust' or 'catching simulated defects' in the provided text.
  - [23] partial. missing: 80%. The source explicitly states that a high mutation score is not the primary goal and emphasizes understanding surviving mutations rather than just having a robust suite.
  - [29] partial. missing: 80%, 90%. source does not mention 80%, 90%; The source explicitly states that a high mutation score indicates a robust test suite, which aligns with the core assertion of the claim.
  - [2+23+29] partial. missing: 80%. no source mentions 80%; The sources collectively confirm that a high mutation score indicates a robust, sensitive test suite capable of detecting defects (killed mutants).
- **supported** (1 of 2 sources) This exposes a false sense of security—meaning tests execute the code lines, but fail to assert whether the code actually produces correct results , . [8][24]
  - [8] supported. The source explicitly states that high code coverage combined with undetected mutations indicates assertions execute code without verifying correct results, matching the claim.
  - [24] unsupported. The source discusses mutation scores and detecting faults but does not contain the specific phrasing about tests executing code lines while failing to assert correct results.
