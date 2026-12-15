# Citation check

- Claims: 1
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (1 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 1 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 4 sources) Mixture-of-experts language models decide which experts process each token using a small classifier known as a gate. In a standard sparsely-gated MoE layer, this gate computes a score for all parallel FFN modules upon each token. Only the highest-scoring modules are activated. The choice of gating function is often softmax. Instead of performing a weighted sum of all the experts, hard MoE chooses only the highest ranked expert. Some architectures, such as DeepSeek-V2, adopt variants that add shared experts which are always activated. DeepSeek-V3 uses the sigmoid function to compute affinity scores and applies normalization among all selected affinity scores to produce gating values. For routing, the system calculates token-to-expert affinity scores for all routed experts. The set comprising the K highest scores among these affinity scores is selected for the t-th token. Hierarchical MoE designs separate experts in early spatial layers from those in deeper semantic stages using first and second order gating functions. The total prediction in such systems involves weighting functions applied at multiple levels to determine the final output. Load balancing strategies ensure that the expert load on each sequence remains balanced to prevent routing collapse. These mechanisms allow the model to divide the problem space into homogeneous regions where specific experts handle specific tokens. [1][7][5][6]
  - [1] partial. The source confirms the concept of dividing problem space into homogeneous regions but does not provide details on gating functions, specific model versions like DeepSeek, or load balancing strategies.
  - [7] unsupported. The provided text snippets discuss general MoE theory, Gaussian Mixture Models, GLaM, Switch Transformers, and NLLB-200, but they do not contain any information regarding DeepSeek-V2, DeepSeek-V3, their specific gating mechanisms (sigmoid/affinity), shared experts, or hierarchical MoE designs.
  - [5] partial. The source confirms the specific gating mechanism for DeepSeek-V3 mentioned in the claim but does not support the other general statements about MoE architecture.
  - [6] supported. The passage explicitly confirms that DeepSeek-V3 uses a sigmoid function for affinity scores and normalizes them to produce gating values.
