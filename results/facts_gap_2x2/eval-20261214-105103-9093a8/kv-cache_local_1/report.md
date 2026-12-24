# What is the KV cache in LLM inference, and how does it trade memory for speed?

The KV cache is a mechanism that stores Keys and Values to avoid re-computation of attention for the entire sequence at every step, which significantly improves inference efficiency [10]. This cache can be of significant size, sometimes even larger than for the LLM parameters, making it critical for dependable operation such as in the presence of soft memory errors [7]. To trade memory for speed, systems often preload the KV cache and account for the number of KV tensors required, which depends on the number of multi-attention layers [1]. When context lengths increase, long contexts pose challenges including high memory costs of the KV cache and increased latency due to extensive memory accesses [4].

To manage these memory costs, some methods compress the KV cache by evicting tokens permanently or recalling them at the granularity of pages divided by textual positions, though both approaches can degrade model accuracy and output quality [4]. PolyKV addresses this by having multiple concurrent inference agents share a single, asymmetrically compressed KV cache pool rather than allocating a separate cache per agent [2]. In this system, Keys are quantized at int8 to preserve softmax stability while Values are compressed using TurboQuant MSE with Fast Walsh-Hadamard Transform rotation and 3-bit Lloyd-Max quantization [2]. On a Llama-3-8B model with 15 agents sharing a 4K-token context, PolyKV reduces KV cache memory from 19.8 GB to 0.45 GB, achieving a 97.7% reduction [2]. Another approach, FuseSpill, handles KV Cache spillover by analyzing system costs quantitatively and orchestrating swaps across heterogeneous devices to boost throughput on memory-constrained GPUs [3]. ClusterKV achieves efficient and accurate recallable compression by recalling tokens at the granularity of semantic clusters instead of permanent eviction or page-based granularity [4]. With a 1k to 2k KV cache budget, ClusterKV attains negligible accuracy loss across various tasks with 32k context lengths [4]. Selective protection schemes have also been proposed where only the two most significant bits of the KV cache are protected because they are critical for dependable operation [7]. Errors increasing the amplitude of the values cause a larger performance loss, so protecting specific bits helps maintain quality under fault conditions [7]. Proper LLM inference servers like vLLM implement best practices including continuous batching and paged attention to handle parallel processing effectively [6].

## Sources

[1] What is the complete formula to get LLM VRAM usage?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48472/what-is-the-complete-formula-to-get-llm-vram-usage
[2] PolyKV: A Shared Asymmetrically-Compressed KV Cache Pool for Multi-Agent LLM Inference  
    http://arxiv.org/abs/2604.24971v1
[3] Efficient KV Cache Spillover Management on Memory-Constrained GPU for LLM Inference  
    https://doi.org/10.1109/tpds.2025.3626974
[4] ClusterKV: Manipulating LLM KV Cache in Semantic Space for Recallable Compression  
    https://huggingface.co/papers/2412.03213
[5] @adlrocha Beyond The Code | Substack  
    https://adlrocha.substack.com/
[6] Improving GPU Utilization in LLM Inference System  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/129075/improving-gpu-utilization-in-llm-inference-system
[7] Dependable Operation of Large Language Models against Soft Memory Errors: The Quantized Key-Value (KV) Cache Scenario  
    https://doi.org/10.36227/techrxiv.177219978.81733697/v1
[8] Hambuger516/shared-kv-completion-control  
    https://github.com/Hambuger516/shared-kv-completion-control
[9] Breaking the Memory Wall: A Survey of Key-Value (KV) Cache Compression for Efficient Large Language Model (LLM) Inference  
    https://doi.org/10.2139/ssrn.7273098
[10] Iamyulx/kv-cache-transformer  
    https://github.com/Iamyulx/kv-cache-transformer
