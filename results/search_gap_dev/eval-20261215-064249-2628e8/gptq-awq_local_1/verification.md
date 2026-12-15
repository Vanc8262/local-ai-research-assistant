# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (14 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 20 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 3 sources) However, when paired with the Marlin kernel designed for Ampere/Ada/Hopper GPUs, AWQ achieves ultra-fast throughput (e.g., ~741 tok/s on an H200) that surpasses GPTQ (~712 tok/s) and offers better accuracy retention . [9][26][27]
  - [9] unsupported. missing: 741, 712. The source recommends AWQ with Marlin kernels for Hopper GPUs but does not provide specific throughput numbers like 741 tok/s or mention that this performance surpasses GPTQ.
  - [26] supported. The source explicitly confirms that AWQ paired with the Marlin kernel achieves ~741 tok/s on an H200, surpassing the implied performance of other setups and noting the context of better efficiency compared to default kernels.
  - [27] partial. the decider doubts it (p 0.79, confidence 0.25); The source explicitly states that AWQ with the Marlin kernel achieved 741 tokens/sec on an H200.
- **supported** (1 of 2 sources) GPTQ remains competitive and is preferred for extreme compression levels (3-bit or 2-bit) and legacy hardware support (e.g., Turing-era GPUs) where AWQ may be unstable or unsupported . [14][25]
  - [14] supported. The passages explicitly confirm that GPTQ is preferred for 3-bit/2-bit compression and legacy hardware like Turing-era GPUs due to AWQ instability.
  - [25] unsupported. The source states that GPTQ is used as a fallback when no AWQ checkpoint exists and is suitable for older GPUs, but it does not explicitly claim that GPTQ is preferred specifically for extreme compression levels like 3-bit or 2-bit.
