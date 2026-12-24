# How does speculative decoding speed up LLM text generation?

Speculative decoding speeds up Large Language Model (LLM) text generation by using a smaller draft model to generate a sequence of candidate tokens, which are then verified by a larger target model in a single forward pass [8]. This approach allows multiple tokens to be generated per decoding step instead of just one, effectively cutting latency by roughly two to three times compared to standard autoregressive decoding [8]. The speedup relies upon the draft model predicting outputs for the target model, after which the target model verifies these proposals using a modified rejection sampling scheme that preserves the original output distribution [8]. Consequently, the technique produces identical results to standard decoding while significantly reducing the number of sequential calls required for generation [2].

The performance gain depends heavily on the choice of the draft model, particularly its latency, rather than its capability in language modeling [1]. Existing methods often face a trade-off between acceptance rate and decoding speed due to the limited capacity of the draft model, which makes it difficult to ensure efficiency across diverse tasks [3]. To address the bottleneck where the output embedding matrix dominates drafting time, some approaches select a vocabulary subset per decoding step to achieve higher acceptance lengths and increased average throughput [4]. Other strategies reduce unnecessary calls to the larger target LLM by using a low-complexity verifier trained to predict if draft tokens would be accepted, invoking the target LLM only when a token is deemed unacceptable [2]. Furthermore, dynamic programming algorithms can find optimal tree structures for speculated tokens to improve scalability and robustness across different hardware platforms [5]. Restructuring the speculative batch as a tree reduces generation costs and increases the expected tokens per batch [6]. Finally, adapting the edge draft LLM configuration and tuning the speculative decoding length at runtime can optimize end-to-end throughput in collaborative edge-cloud environments [7].

## Sources

[1] Decoding Speculative Decoding  
    https://doi.org/10.18653/v1/2025.naacl-long.328
[2] Speeding up Speculative Decoding via Sequential Approximate Verification  
    https://huggingface.co/papers/2502.04557
[3] Automatic Task Detection and Heterogeneous LLM Speculative Decoding  
    https://huggingface.co/papers/2505.08600
[4] Speculative Decoding with a Speculative Vocabulary  
    http://arxiv.org/abs/2602.13836v2
[5] Sequoia: Scalable and Robust Speculative Decoding  
    https://doi.org/10.52202/079017-4116
[6] Accelerating LLM Inference with Staged Speculative Decoding  
    http://arxiv.org/abs/2308.04623v1
[7] ELIAS: Efficient LLM Inference via Adaptive Speculative Decoding in the Collaborative Edge-Cloud Continuum  
    http://arxiv.org/abs/2612.13901v1
[8] Speculative decoding  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Speculative_decoding
