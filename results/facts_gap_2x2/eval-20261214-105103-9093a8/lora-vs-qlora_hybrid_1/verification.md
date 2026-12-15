# Citation check

- Claims: 10
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (10 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 15 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Double Quantization (DQ): Standard 4-bit quantization requires storing high-precision (typically FP32 or FP16) scaling factors (constants) for blocks of weights to map them back during dequantization, which adds a significant memory overhead , . [2][10]
  - [2] unsupported. The source states that standard 4-bit quantization stores high-precision scaling factors but explicitly introduces Double Quantization as a method to 'quantize the scale factors themselves' to reduce this overhead, contradicting the claim that storing them adds significant overhead without solution.
  - [10] supported. The passage explicitly confirms that double quantization involves quantizing both weights and constants to reduce memory overhead.
