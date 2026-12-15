# How does speculative decoding speed up LLM text generation?

Speculative decoding speeds up large language model inference by allowing a smaller, faster draft model to propose multiple candidate tokens that a larger target model verifies in a single forward pass [1]. Traditionally, autoregressive generation processes tokens sequentially, requiring a full forward pass for every single token produced [2]. In contrast, speculative decoding transforms this process by proposing several tokens simultaneously before verification, which reduces latency by roughly two to three times [2]. Correct guesses made by the draft model are kept, while the first incorrect guess triggers a correction step where the target model generates the correct token from its own distribution [2]. This mechanism ensures that the final output matches what the large model would have produced on its own without sacrificing accuracy [7]. The technique works transparently with sampling settings like temperature and top-p because the correction step preserves the target model's original output distribution [2].

Several variants of speculative decoding exist beyond the standard two-model approach [10]. Medusa attaches extra lightweight decoding heads directly to the target model itself to predict tokens at different future positions without using a separate draft model [10]. EAGLE performs autoregression on the target model's internal feature representations rather than on tokens directly, achieving significant latency reductions [10]. MTP (Multi-Token Prediction) uses specialized prediction heads baked into the model architecture during training to propose multiple future tokens in a single forward pass [1]. SpecGuard proposes selecting the most consistent draft step using model-internal signals like attention-based grounding scores and log-probability-based confidence scores [3]. Principled Coarse-Graining (PCG) verifies proposals at the level of Acoustic Similarity Groups for speech models instead of exact token matching to increase acceptance rates [4].

Practical implementation involves managing tradeoffs between speedup gains and system overhead [1]. If the acceptance rate drops below 40%, the overhead of speculative decoding is not worth it and should be disabled [1]. Verification time as a percentage of cycle time should stay within a range of 42-95% for optimal performance [1]. Speculative decoding shines for latency-sensitive, low-concurrency serving scenarios but may not yield maximum throughput under heavy load compared to aggressive batching [2]. Memory efficiency is improved by quantizing the draft model's key-value (KV) cache while keeping the target cache in BF16 precision [8]. Grouped per-channel keys can mitigate negative impacts on acceptance rates caused by naive per-token quantizers [8]. Benchmarking with realistic prompts across various task domains is crucial to navigate the tradeoff between acceleration and draft overhead [7].

## Sources

[1] Speculative Decoding: 20-50% Faster LLM Inference  
    https://www.glukhov.org/llm-performance/optimization/speculative-decoding/
[2] Speculative Decoding: Faster LLM Inference | Levelop  
    https://levelop.dev/blog/speculative-decoding-speed-up-llm-inference
[3] From Tokens to Steps: Verification-Aware Speculative Decoding for ...  
    https://arxiv.org/abs/2604.15244
[4] [2511.13732] Principled Coarse-Grained Acceptance for Speculativ…  
    https://arxiv.org/abs/2511.13732
[5] Boosting LLM Inference Speed Using Speculative Decoding  
    https://towardsdatascience.com/boosting-llm-inference-speed-using-speculative-decoding-0cb0bf36d001/
[6] How Speculative Decoding Boosts vLLM Performance by up to 2.8x |…  
    https://blog.vllm.ai/2024/10/17/spec-decode.html
[7] Co-Designing AI Models Using Speculative Decoding for Faster LLM ...  
    https://developer.nvidia.com/blog/co-designing-ai-models-using-speculative-decoding-for-faster-llm-inference/
[8] Memory-Efficient Speculative Decoding with Quantized Draft KV Cache  
    https://arxiv.org/abs/2611.20565
[9] Speculative Decoding's Hidden Cost: The KV Cache ... - DigitalOcean  
    https://www.digitalocean.com/community/tutorials/speculative-decoding-kv-cache-capacity
[10] Speculative decoding  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Speculative_decoding
[11] KV Cache Compression — TensorRT LLM  
    https://nvidia.github.io/TensorRT-LLM/examples/llm_kv_cache_compression.html
[12] Memory-Efficient Speculative Decoding with Quantized Draft KV Cache  
    https://arxiv.org/pdf/2611.20565
