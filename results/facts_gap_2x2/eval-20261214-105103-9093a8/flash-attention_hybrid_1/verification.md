# Citation check

- Claims: 16
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (16 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 4 (decider errors: 0 of 36 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) Computing the softmax function normally requires access to the entire row of attention scores simultaneously to calculate the normalization denominator (sum of exponents) . [7][14][15]
  - [7] unsupported. The source states that FlashAttention uses an 'online softmax procedure' which contradicts the claim that computing softmax normally requires simultaneous access to the entire row.
  - [14] supported. The text explicitly states that standard softmax requires the full row of attention scores to compute the normalization.
  - [15] supported. The text explicitly states that standard attention needs the full matrix to compute softmax, implying the requirement for simultaneous access to the entire row.
