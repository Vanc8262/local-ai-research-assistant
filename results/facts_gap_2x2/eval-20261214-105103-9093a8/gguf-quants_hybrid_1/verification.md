# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (19 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 29 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 3 sources) Size: Roughly 7.95 GiB for an 8B model (~8.5 bits per weight)—nearly double the size of Q4_K_M . [1][3][5]
  - [1] partial. the decider doubts it (p 0.68, confidence 0.10); The source explicitly lists the Q8_0 quantization type for Llama 3.1 8B as having 8.50 bits per weight and a file size of 7.95 GiB.
  - [3] supported. The source explicitly states that Q8_0 has 8.50 bits per weight, results in a 7.95 GiB file for an 8B model, and is roughly twice the VRAM size of Q4_K_M.
  - [5] unsupported. The source states Q4_K_M is roughly half the size of Q8_0, but the claim incorrectly specifies 'nearly double the size of Q4_K_M' while citing an 8B model size that contradicts the source's own calculation for the 8B model.
- **supported** (1 of 2 sources) Quality: Practically lossless, with a negligible perplexity increase (approx. +0.002 to +0.003 over F16) . [2][5]
  - [2] supported. The source explicitly states that Q8_0 has a perplexity increase of +0.0026 and is 'Practically lossless'.
  - [5] unsupported. missing: 0.002, 0.003. The source reports a perplexity increase of +2.79% for Q4_K_M and +0.89% for Q5_K_M, while the claim specifies an increase of approx. +0.002 to +0.003 (which corresponds to roughly +0.02% to +0.03%).
- **supported** (1 of 3 sources) 柏 Trade-off: From a practical inference perspective, several sources critically note that Q8_0 is often "overpriced" in storage . [5][9][10]
  - [5] partial. The passage confirms the size difference and perplexity gap but attributes the 'overpriced' status to negligible performance gains relative to cost rather than explicitly stating Q8_0 is overpriced.
  - [9] supported. The source explicitly states that Q8_0 is 'overpriced in storage for daily use' due to its large size relative to quality gains.
  - [10] unsupported. The source states that Q8_0 is near-lossless and suitable when memory allows, rather than noting it as overpriced.
- **supported** (1 of 3 sources) Because the quality gap between Q5_K_M/Q6_K and Q8_0 is microscopic for most 7B+ models, the massive jump in file size and VRAM usage is usually "not worth the size premium" for daily use . [5][9][10]
  - [5] partial. The source explicitly states the perplexity gap between Q8_0 and Q4_K_M is 0.02% (derived from 3.7% vs 19.6% relative to F16), whereas the claim describes the gap between Q5_K_M and Q8_0 as 'microscopic' without providing specific metrics for that pair, making the support only partial.
  - [9] supported. The source explicitly states that Q8_0 is virtually identical in quality to FP16 and notes it is not usually worth the size premium over Q6_K or Q5_K_M for inference.
  - [10] unsupported. The source states that Q8_0 is 'Near-lossless' and Q6_K is 'High quality', implying the gap between them is significant rather than microscopic, which contradicts the claim.
- **supported** (2 of 3 sources) Q8_0 is best reserved for debugging, benchmarking, or as a base file if you plan to re-quantize . [5][7][9]
  - [5] supported. The source explicitly states that Q8_0 serves as the base file for re-quantization plans.
  - [7] unsupported. The source states Q8_0 is for when quality matters most and has excellent quality, whereas the claim says it is best reserved for debugging/benchmarking/re-quantizing.
  - [9] supported. The source explicitly lists 'Benchmarking and debugging' as the best use case for Q8_0 and notes it is not worth the size premium for inference.
