# Citation check

- Claims: 15
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (15 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0 of 19 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 2 (together) sources) At 4-bit settings with group size 128, GPTQ and AWQ are within 0.1 perplexity points on most LLaMA-class models, though AWQ generally achieves superior perplexity retention specifically for models with emergent outlier features like Llama 3 and Mistral . [5][14]
  - [5] partial. the decider doubts it (p 0.61, confidence 0.03); The source explicitly confirms the accuracy difference metric and the specific performance advantage of AWQ for instruction-tuned models (which aligns with the 'emergent outlier features' context).
  - [14] unsupported. missing: 0.1. The source does not mention group size 128 nor does it provide specific perplexity point differences between GPTQ and AWQ for LLaMA-class models.
  - [5+14] supported. Source [5] confirms the specific metric and conditions for the first part of the claim, while Source [14] explicitly links superior performance to models with emergent outlier features like Llama 3 and Mistral.
