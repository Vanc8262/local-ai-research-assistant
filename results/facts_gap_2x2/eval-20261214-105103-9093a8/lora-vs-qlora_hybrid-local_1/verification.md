# Citation check

- Claims: 9
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (9 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 14 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Importantly, while the base model weights are stored in 4-bit to save memory, they are de-quantized into a higher precision data type (such as bf16) during the forward and backward passes when computing gradients that backpropagate into the Low-Rank Adapters . [3][5]
  - [3] unsupported. The provided text states that gradients backpropagate through a frozen, 4-bit quantized model, but does not explicitly mention de-quantizing the base weights to bf16 for the forward pass.
  - [5] supported. The passage explicitly confirms that weights are stored in 4-bit but de-quantized to bf16 for forward and backward passes.
