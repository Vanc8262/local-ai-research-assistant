# Report repair

- Claims: 17 before, 17 after
- Citation coverage: 94% before, 100% after
- Citation accuracy: 94% before, 100% after
- Changes: 1 cited, 1 rewritten, 0 removed

## Changes

- **cited** $$\text{Mutation Score} = \left(\frac{\text{Killed Mutants}}{\text{Total Mutants} - \text{Equivalent Mutants}}\right) \times 100$$
  - now: $$\text{Mutation Score} = \left(\frac{\text{Killed Mutants}}{\text{Total Mutants} - \text{Equivalent Mutants}}\right) \times 100$$ [11]
  - why: The passage explicitly states the formula for calculating the mutation score matching the claim.
- **rewritten** High Mutation Score: A high score (e.g., 80% to 90%+) indicates that the test suite is robust, highly sensitive to modifications, and capable of catching simulated defects , , .
  - now: High Mutation Score: A high score indicates that the test suite is highly sensitive to modifications [2][23][29].
  - why: The source confirms the sensitivity aspect but does not explicitly mention 'robust' or 'catching simulated defects' in the provided text.; The source explicitly states that a high mutation score is not the primary goal and emphasizes understanding surviving mutations rather than just having a robust suite.; source does not mention 80%, 90%; The source explicitly states that a high mutation score indicates a robust test suite, which aligns with the core assertion of the claim.; no source mentions 80%; The sources collectively confirm that a high mutation score indicates a robust, sensitive test suite capable of detecting defects (killed mutants).
