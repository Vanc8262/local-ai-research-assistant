# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (14 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 32 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (3 of 4 sources) It uses second-order error information (an approximate inverse Hessian matrix) to measure the error introduced by rounding a weight and actively pushes that error correction into the unquantized weights remaining in the layer . [1][3][4][6]
  - [1] supported. The text confirms the mechanism of using error information to adjust unquantized weights.
  - [3] unsupported. The passages describe GPTQ as using 'error information' generally but do not mention 'second-order error information' or an 'approximate inverse Hessian matrix'.
  - [4] supported. The passage explicitly states that GPTQ uses second-order error information to adjust weights not yet rounded, matching the claim.
  - [6] supported. The passages confirm the method uses second-order information via the inverse Hessian matrix to actively push error correction into unquantized weights.
- **supported** (3 of 4 sources) GPTQ: Relies on heavier, iterative matrix-heavy computations (calculating the Hessian per layer), making its calibration process slower and more computationally intensive . [4][7][9][10]
  - [4] supported. The passage explicitly states that GPTQ requires heavier computation involving the Hessian per layer compared to AWQ.
  - [7] unsupported. The source states GPTQ uses Hessian matrix information but does not describe these computations as 'heavier', 'iterative', or 'matrix-heavy' nor explicitly attribute slowness to the computation type itself.
  - [9] supported. The passage explicitly describes GPTQ's process as iterative and matrix-heavy due to Hessian computation, directly supporting the claim about its computational intensity.
  - [10] supported. The passage confirms GPTQ relies on iterative computations involving the calculation of an approximate second-order Hessian per layer to adjust weights.
- **supported** (1 of 2 sources) AWQ: Primarily optimized and targeted for standard 4-bit quantization . [4][9]
  - [4] unsupported. The source states that '4-bit is the usual target' for AWQ and mentions it can work below 4 bits, but does not explicitly claim that AWQ is 'primarily optimized and targeted for standard 4-bit quantization'.
  - [9] supported. The passage explicitly states that AWQ is optimized for 4-bit while GPTQ handles lower bit depths.
