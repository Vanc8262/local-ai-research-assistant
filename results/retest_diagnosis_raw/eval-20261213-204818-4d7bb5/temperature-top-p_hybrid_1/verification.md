# Citation check

- Claims: 23
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (23 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 35 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) All other low-probability tokens in the tail are completely discarded and cannot be chosen , . [1][10]
  - [1] supported. The source explicitly states that tokens outside the nucleus sum are discarded and cannot be chosen.
  - [10] unsupported. The source states that top-p discards the 'long tail' rather than 'all other low-probability tokens', implying some low-probability tokens remain eligible.
- **supported** (1 of 2 sources) The size of the nucleus directly depends on the temperature setting , . [1][14]
  - [1] supported. The text explicitly states that because temperature runs before top-p, the size of the nucleus is dependent on the temperature setting.
  - [14] unsupported. The source states that raising temperature widens the nucleus but does not state that the nucleus size directly depends on the temperature setting.
- **supported** (1 of 2 sources) For example, raising the temperature flattens the distribution, which spreads out the probability mass and widens the nucleus—allowing significantly more tokens into the pool for the same $p$ value , . [1][14]
  - [1] unsupported. The source states that raising temperature above 1.0 spreads out probability mass and widens the nucleus (allowing more tokens), while the claim incorrectly describes this as flattening the distribution and widening the nucleus at the same time for higher temperatures without distinguishing the direction of change relative to T=1.0, making it partially contradictory rather than fully supported.
  - [14] supported. The passage explicitly states that raising the temperature widens the nucleus due to the application order.
