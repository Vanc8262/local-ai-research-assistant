# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 95% (18 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0)
- Result: fails (1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 3 sources) It retains only the smallest set of tokens—the "nucleus"—whose cumulative probabilities add up to the threshold $p$ (e.g., $p = 0.90$ for 90% of the mass) . [1][6][10]
  - [1] partial. missing: 0.90, 90%. source does not mention 0.90, 90%; The source explicitly states that top-p keeps the smallest set of tokens whose probabilities sum to at least p.
  - [6] partial. missing: 0.90. source does not mention 0.90; The source explicitly defines Top-p sampling as keeping the smallest set of tokens whose cumulative probability reaches the threshold p.
  - [10] partial. missing: 0.90. source does not mention 0.90; The source states that top-p truncates the distribution dynamically, keeping only the tokens required to reach the cumulative probability threshold p.
  - [1+6+10] partial. missing: 0.90. no source mentions 0.90; Source 6 explicitly defines top-p as keeping the smallest set of tokens whose cumulative probability reaches the threshold p, using the 0.9 example.
- **supported** (1 of 2 sources) Conversely, lowering the temperature sharpens the distribution so aggressively that the top token may single-handedly fulfill the $p$ threshold, rendering top-p largely redundant . [20][25]
  - [20] unsupported. The passages show that temperature sharpens the distribution, but the examples provided still require multiple tokens to reach the top-p threshold.
  - [25] supported. The source explicitly states that a low temperature can make top-p nearly irrelevant because the top token dominates the nucleus.
