# How does speculative decoding speed up LLM text generation?

Speculative decoding speeds up Large Language Model (LLM) text generation by transforming the standard, slow autoregressive generation process—where the model outputs only one token at a time—into a "draft-then-verify" pipeline [3, 8].

The mechanism accelerates inference through the following steps:

1. **Draft Token Generation:** A smaller, lightweight model (often called a draft model, drafter, or speculator) quickly proposes a sequence of multiple candidate tokens (or n-grams) based on the context [1, 3, 6, 8].
2. **Parallel Verification:** Instead of processing these tokens sequentially, the larger, more powerful target LLM evaluates all the proposed candidate tokens simultaneously in a single forward pass [5, 7, 8]. Through a modified rejection sampling scheme, the target model verifies the tokens to ensure they match its own output distribution, preserving the exact quality and results of standard decoding without sacrificing text accuracy [1, 5, 8].
3. **Efficiency and Speedups:** By validating multiple tokens in a single parallel pass, speculative decoding typically cuts wall-clock latency and accelerates overall LLM inference speed by roughly 2 to 3 times (and up to 5x or more depending on advanced optimizations and hardware setups) [4, 6, 8].

The overall performance and speedup of speculative decoding depend heavily on factors such as the draft model's latency and the chosen draft model [1][5][2].

## Sources

[1] Decoding Speculative Decoding  
    https://doi.org/10.18653/v1/2025.naacl-long.328
[2] Automatic Task Detection and Heterogeneous LLM Speculative Decoding  
    https://huggingface.co/papers/2505.08600
[3] CONTEXTUAL CORRECTION OF PARALLEL DRAFTS FOR SPECULATIVE DECODING  
    https://arxiv.org/pdf/2610.12570
[4] Speculative Decoding: Exploiting Speculative Execution for Accelerating Seq2seq Generation  
    http://arxiv.org/abs/2203.16487v6
[5] Distributed Adaptive Speculative Decoding: Accelerating Large Language Model Inference With Context-Aware Draft Selection  
    https://doi.org/10.1109/isdfs69419.2026.11459120
[6] Accelerating Production LLMs with Combined Token/Embedding Speculators  
    https://huggingface.co/papers/2404.19124
[7] ELIAS: Efficient LLM Inference via Adaptive Speculative Decoding in the Collaborative Edge-Cloud Continuum  
    http://arxiv.org/abs/2612.13901v1
[8] Speculative decoding  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Speculative_decoding
[9] KV Cache  
    https://www.ultralytics.com/glossary/kv-cache
