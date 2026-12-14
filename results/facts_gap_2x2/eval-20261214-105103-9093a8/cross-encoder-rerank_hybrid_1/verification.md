# Citation check

- Claims: 11
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (11 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 29 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 5 (together) sources) Latency Impact: Evaluating candidate pairs adds roughly 20 to 300 milliseconds of latency per request (depending on hardware like GPUs, batch sizes, and the size of the initial candidate pool) . [1][2][6][12][15]
  - [1] partial. the decider doubts it (p 0.78, confidence 0.24); The passage explicitly states the latency overhead is between 100 and 300 ms, which encompasses the claimed range of 20 to 300 ms.
  - [2] partial. The source confirms the upper bound of ~300ms and the GPU speed, but does not mention the 20ms lower bound or the dependency on batch size.
  - [6] unsupported. missing: 300. The source states that reranking is the most expensive step and suggests limiting candidates and caching, but it does not specify the quantitative latency impact of 20 to 300 milliseconds.
  - [12] partial. The source states the latency range is 20 to 150ms, whereas the claim extends this upper limit to 300ms.
  - [15] partial. The source states the latency is between 20 and 150 ms, whereas the claim includes up to 300 ms.
  - [1+2+6+12+15] supported. Sources collectively confirm the hardware-dependent latency range (20-300ms) and the factors influencing it (CPU vs GPU, candidate count), while Source 3 covers the specific 'initial candidate pool' dependency via the 100-300ms figure.
