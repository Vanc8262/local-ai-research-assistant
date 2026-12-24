# What is the KV cache in LLM inference, and how does it trade memory for speed?

A KV cache (key-value cache) stores the attention keys and values computed for previous tokens so the model does not recompute them for every new token [1]. It saves those tensors after they are first computed, allowing each new token to only perform work related to itself rather than processing the entire sequence again [1]. This technique transforms the computational cost of generating a sequence from quadratic (O(n²)) to linear (O(n)) for the decode phase by avoiding redundant calculations [13]. The fundamental trade-off is that the system exchanges GPU memory for GPU compute speed to avoid these redundant calculations [17].

Regarding memory usage, the cache grows with the number of tokens in context and the number of concurrent requests [1]. Specifically, the memory footprint for a single sequence of length *l* is approximately 2 * n * h * l * d_k, where *d_k* is the key dimension [3]. For example, a 70B model serving a single request with an 8,192-token context uses over 20 GB of KV cache [15]. Because the cache occupies memory proportional to the sequence length, long prompts and many simultaneous users can fill GPU memory quickly [1].

Traditionally, naive implementations pre-allocate memory for the maximum possible sequence length for every request, which can lead to significant waste if requests are shorter than the allocated space [2]. Research indicated that such naive memory management could result in 60-80% of allocated KV cache memory being wasted [2]. To address this, techniques like PagedAttention treat the KV cache as non-contiguous, pageable memory, allowing for flexible allocation and deallocation [3]. Modern systems often use block-sparse KV management or dynamic cache allocation to reduce fragmentation and memory waste [12]. Despite these optimizations, the memory bill remains large because every concurrent user has their own KV cache, meaning serving many users at once is limited by GPU memory rather than GPU math [6].

The speed-up achieved through caching is substantial, with acceleration ratios typically reaching 10x to 100x depending on prompt length, model size, and hardware [7]. However, the cache introduces a bottleneck where memory bandwidth, not FLOPs, sets the speed because each generation step must read the entire cache from GPU memory [6]. As the cache grows, reading it dominates the step, causing the GPU's arithmetic units to often sit idle waiting for the data to stream in [6]. Consequently, context windows have limits because a longer context creates a bigger KV cache, consuming more memory and requiring more bandwidth per step [6]. When available memory becomes insufficient due to larger caches, serving systems may need to move or discard cached state, which can increase latency and reduce throughput [10].

## Sources

[1] What is a KV cache in LLM inference? | Netra Runtime  
    https://netraruntime.com/learn/kv-cache
[2] What Is KV Cache in LLMs? A 2026 Guide.  
    https://www.buildfastwithai.com/blogs/kv-cache-llms-explained
[3] What is KV Cache? | LLM Inference Optimization | Inference Systems  
    https://inferensys.com/glossary/large-language-model-operations/llm-deployment-and-serving/kv-cache
[4] What Is a KV Cache? | TrueFoundry  
    https://www.truefoundry.com/glossary/kv-cache
[5] How does KV caching speed up LLM inference? | Machinoai  
    https://www.machinoai.in/concepts/large-language-models/how-does-kv-caching-speed-up-llm-inference
[6] The KV cache, why LLM inference is memory-bound, not compute-bound - DEV Community  
    https://yo+challenge@dev.to/iwtlp/the-kv-cache-why-llm-inference-is-memory-bound-not-compute-bound-4b6p
[7] Understanding KV-Cache - The Core Acceleration Technology for LLM Inference | Wilson Wu  
    https://wilsonwu.me/blog/2025/kv-cache-in-llm#%E5%BD%B1%E5%93%8D%E4%BA%86%E6%A8%A1%E5%9E%8B%E7%9A%84%E6%9E%B6%E6%9E%84%E8%AE%BE%E8%AE%A1%E4%B8%8E%E8%A1%8C%E4%B8%9A%E8%B5%B0%E5%90%91
[8] General Compute — KV Cache in LLM Inference: How It Works and Why It Matters  
    https://www.generalcompute.com/blog/kv-cache-in-llm-inference-how-it-works-and-why-it-matters
[9] KV Cache Explained: Why It Makes LLM Inference Much Faster | Yotta Labs  
    https://www.yottalabs.ai/post/kv-cache-explained-why-it-makes-llm-inference-much-faster
[10] What Is a KV Cache? Why It Matters for LLM Inference Speed  
    https://drivenets.com/resources/kv-cache-why-it-matters-for-llm-inference-speed
[11] KV Cache Explained: The Hidden Mechanism Behind Faster LLM Inference | nasscom | The Official Community of Indian IT Industry  
    https://community.nasscom.in/communities/ai/kv-cache-explained-hidden-mechanism-behind-faster-llm-inference
[12] Understanding KV-Cache - The Core Acceleration Technology for LLM Inference | Wilson Wu  
    https://wilsonwu.me/blog/2025/kv-cache-in-llm#%E9%80%89%E6%8B%A9%E5%90%88%E9%80%82%E7%9A%84-attention-%E6%9E%B6%E6%9E%84
[13] KV Cache Optimization for LLM Inference Guide | GMI Cloud  
    https://www.gmicloud.ai/en/blog/kv-cache-optimization-for-llm-inference-how-cache-aware-serving-reduces-cost-and-latency
[14] KV Cache Memory: Sizing LLM Inference  
    https://sesen.ai/blog/kv-cache-llm-inference-memory
[15] KV Cache Management — Latency Optimization: TTFT, Batching, Speculative Decoding  
    https://mbrenndoerfer.com/writing/latency-optimization-batching-streaming-monitoring-llm-serving/kv-cache-management
[16] The KV Cache in LLM Inference Explained-OneSource Cloud  
    https://www.onesourcecloud.net/cms/what-is-kv-cache-llm-inference.html
[17] What Is KV Cache in LLMs? A 2026 Guide.  
    https://www.buildfastwithai.com/blogs/kv-cache-llms-explained
[18] What is KV Cache? | LLM Inference Optimization Guide | Inference Systems  
    https://inferensys.com/glossary/large-language-model-operations/cost-and-resource-management/kv-cache
[19] Characterizing KV-Cache Performance in Large Language Model Inference: Context Length, Attention Architecture, and GPU Memory Residency  
    https://www.mdpi.com/2079-9268/16/4/52/pdf
