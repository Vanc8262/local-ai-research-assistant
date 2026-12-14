# Report repair

- Claims: 19 before, 19 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 95% before, 100% after
- Changes: 1 cited, 0 rewritten, 0 removed

## Changes

- **cited** It retains only the smallest set of tokens—the "nucleus"—whose cumulative probabilities add up to the threshold $p$ (e.g., $p = 0.90$ for 90% of the mass) .
  - now: It retains only the smallest set of tokens—the "nucleus"—whose cumulative probabilities add up to the threshold $p$ (e.g., $p = 0.90$ for 90% of the mass) [14].
  - why: The passage explicitly states that top_p selects the smallest subset of tokens whose probabilities sum to at least p.
