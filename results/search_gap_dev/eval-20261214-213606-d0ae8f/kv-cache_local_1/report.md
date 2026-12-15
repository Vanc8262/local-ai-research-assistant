# What is the KV cache in LLM inference, and how does it trade memory for speed?

The key-value (KV) cache is the memory that a large language model uses during inference to store the key and value tensors from every previously processed token [3]. By caching these representations, the model avoids recomputing attention for the entire sequence at each step, which significantly accelerates generation while consuming substantial VRAM [3]. This mechanism allows the system to enable low-latency, high-throughput LLM inference serving by storing KV tensors during autoregressive decoding [1]. However, its memory footprint scales linearly with context length, imposing critical bottlenecks on GPU memory capacity, memory bandwidth, and inference throughput as production LLMs push context windows from thousands to millions of tokens [2]. Every saved computation comes with a cost in memory, and that cost compounds quickly as sequences grow longer and models grow larger [6]. The KV cache eliminates redundant computation during autoregressive generation by storing keys and values from previous tokens instead of recomputing key and value projections for every token at every generation step [6]. As long-running agent workloads proceed, the KV cache grows linearly with batch size and context length [3]. Under long-context operation, the KV cache overtakes parameters as the dominant consumer of high-bandwidth memory [4]. Efficient KV cache management has thus become a first-order challenge for scalable LLM deployment [2]. To maximize utilization, existing inference engines evict finished requests' KV cache if new requests are waiting [7]. PagedAttention enables non-contiguous KV cache management, allowing systems to avoid the problems associated with contiguous KV cache storage [5]. Quantization techniques reduce the bit width of keys and values, such as using 4-bit precision, to cut high-bandwidth memory usage in half compared to FP16 [4]. Eviction policies manage KV cache growth with intelligence by deciding which tokens to evict or compress, addressing the problem of unbounded context growth [5]. Paging strategies address the problem with contiguous KV cache by implementing non-contiguous KV cache solutions like PagedAttention [5]. The KV cache can be automatically evicted to free up GPU memory, providing robust performance under edge cases [7].

## Sources

[1] [2607.08057] Towards Efficient Large Language Model Serving: A Survey ...  
    https://arxiv.org/abs/2607.08057
[2] KV Cache Optimization Strategies for Scalable and Efficient LLM Inference  
    https://arxiv.org/pdf/2603.20397
[3] The Ultimate Guide to KV Cache Optimization for LLM Inference (2026)  
    https://www.gpuyard.com/tutorials/howto/optimize-kv-cache/
[4] KV Cache Management 2026: FP8 KV, MoE Memory Profiles, CPU/NVMe Offload ...  
    https://kga-it.com/en/blog/ml-inference-kv-cache-management-2026
[5] LLM KV Cache Compression: Quantization, Eviction &  
    https://www.probackend.com/ai-infrastructure/llm-kv-cache-compression-techniques-2026
[6] KV Cache Memory for LLM Inference - Interactive  
    https://mbrenndoerfer.com/writing/kv-cache-memory-calculation-llm-inference-gpu
[7] Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling …  
    https://arxiv.org/abs/2511.02230
[8] What is the complete formula to get LLM VRAM usage?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48472/what-is-the-complete-formula-to-get-llm-vram-usage
[9] LLM Inference Optimization 2026: Serving, Batching, KV Cache  
    https://ailearningguides.com/llm-inference-optimization-2026-serving-batching-kv-cache/
