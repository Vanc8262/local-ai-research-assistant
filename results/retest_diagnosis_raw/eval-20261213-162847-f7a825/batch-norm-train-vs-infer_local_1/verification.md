# Citation check

- Claims: 6
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (4 supported, 0 partial, 0 unsupported, 2 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 4 calls)
- Check errors: 2 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 unchecked)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unchecked** (0 of 1 sources) When the network has been trained, the normalization uses the population statistics instead of the mini-batch statistics . [8]
  - [8] unchecked. check error (parse): model reply was not a verdict: ```json { "verdict": "supported", "quote": "For this, once the network has been trained, we use the normalization $$\hat{x} = \frac{x - E[x]}{ \sqrt{Var[x] + \epsilon}}$$ using the population , rather than mini-batch...", "reason": "The source directly states that after training, population statisti
- **unchecked** (0 of 1 sources) The normalization performed post-training is given by the equation $\hat{x} = \frac{x - E[x]}{ \sqrt{Var[x] + \epsilon}}$ . [8]
  - [8] unchecked. check error (parse): model reply was not a verdict: ```json { "verdict": "supported", "quote": "For this, once the network has been trained, we use the normalization $$\hat{x} = \\frac{x - E[x]}{ \\sqrt{Var[x] + \\epsilon}}$$ using the population", "reason": "The cited passage explicitly states that normalization after training is given by the specif
