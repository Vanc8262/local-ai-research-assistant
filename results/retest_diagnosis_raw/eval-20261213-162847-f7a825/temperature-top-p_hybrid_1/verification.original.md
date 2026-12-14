# Citation check

- Claims: 26
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (26 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 4 (decider errors: 0 of 55 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) It does not remove or truncate any tokens from the vocabulary; instead, it reshapes the entire probability distribution . [1][19]
  - [1] supported. The passage states that Temperature reshapes the entire probability distribution rather than removing tokens.
  - [19] unsupported. The source explicitly states that Top-p introduces a hard truncation of the distribution's tail, contradicting the claim.
- **supported** (1 of 2 sources) Truncation and Renormalization: All tokens falling outside this cumulative threshold are completely discarded and assigned a probability of zero . [7][19]
  - [7] unsupported. The source describes the mechanism for choosing a set of tokens based on a cumulative threshold (Top P), but it does not explicitly state that all tokens outside this threshold are assigned a probability of zero.
  - [19] supported. The passage explicitly states that tokens outside the nucleus (the cumulative threshold) have their probabilities set to zero while the remaining tokens are renormalized.
