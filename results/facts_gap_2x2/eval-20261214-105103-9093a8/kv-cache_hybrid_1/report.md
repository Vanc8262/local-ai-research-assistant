# What is the KV cache in LLM inference, and how does it trade memory for speed?

### What is the KV Cache?

In Large Language Model (LLM) inference, the **KV cache (key-value cache)** is a dedicated space in high-speed GPU memory used to store the intermediate Key ($K$) and Value ($V$) vectors computed during the self-attention layers for previously processed tokens [6], [10].

During autoregressive text generation, the model produces text one token at a time [10][12]. Each new token must "attend" to all preceding tokens in the sequence [10], [12]. Without a KV cache, generating the $N$-th token requires the model to recompute the attention projections and hidden states for the entire sequence from scratch, leading to a redundant quadratic complexity of $O(N^2)$ in compute [2], [8], [11].

With a KV cache, the model avoids this repeated work [1]. When a new token is generated, the model computes only its specific query, key, and value vectors, appends the new key and value to the cache, and reuses the cached history for the attention calculation [1]. This reduces the computational complexity of generating the $N$-th token to linear time ($O(N)$) [2], [11].

### How it Trades Memory for Speed (The Compute-Memory Trade-Off)

The KV cache is a classic engineering illustration of trading **GPU memory (VRAM) for GPU compute speed** [2], [11], [13]:

1. **Gaining Speed (Saving Compute):**
   By retaining historical keys and values in memory, the KV cache transforms each generation step's projections from a heavy matrix-matrix multiplication into a lightweight matrix-vector multiplication [2]. It eliminates redundant calculations, dropping generation latency drastically and making real-time, responsive text generation and conversational AI practical [6], [7].
2. **Paying with Memory (VRAM Consumption):**
   This massive speedup comes at a heavy cost to GPU memory [2], [3]. The size of the KV cache is not static; it grows linearly with the sequence length (context length), the model's architecture (number of layers and attention heads), and the concurrency level (number of active requests/users being served simultaneously) [1], [3], [10], [12].

   The storage requirement scales approximately with:
   $$\text{2} \times \text{layers} \times \text{KV heads} \times \text{head dimension} \times \text{tokens} \times \text{bytes per element}$$ [1]

3. **The Bottleneck Shift (Memory-Bandwidth Bound):**
   Because the GPU must read the entire growing KV cache from VRAM at every single generation step to compute attention, the system's performance bottleneck shifts [2][5][6]. While the model saves arithmetic operations (FLOPs), it becomes heavily memory-bandwidth-bound [2], [5], [6]. The GPU's arithmetic units can end up sitting idle, waiting for the massive KV cache to stream in from memory, which caps context lengths and restricts how many concurrent users a GPU can serve [2], [5].

### Managing the Trade-Off
Because the KV cache often consumes more memory than the model weights themselves during long-context or high-concurrency workloads, modern inference engines rely on advanced optimization techniques [11]. These include **KV cache quantization** (compressing vectors into lower-precision formats like 8-bit or 4-bit to reduce memory footprint and bandwidth costs) [1], [4], [5] and **PagedAttention** (allocating KV cache memory dynamically in small, non-contiguous blocks to prevent massive memory waste from pre-allocating worst-case sequence lengths) [2], [3], [11], [12].

## Sources

[1] KV Cache can consume more GPU memory than the LLM weights themselves. This is one of the most important trade-offs in modern LLM inference. KV caching avoids redundant computation by storing… | Mayank A.  
    https://www.linkedin.com/posts/curiouslearner_kv-cache-can-consume-more-gpu-memory-than-activity-7527700601116471297-9_XB
[2] KV Cache by hand - DEV Community  
    https://dev.to/lewis_won/kv-cache-by-hand-26i4
[3] The KV Cache in LLM Inference Explained-OneSource Cloud  
    https://www.onesourcecloud.net/cms/what-is-kv-cache-llm-inference.html
[4] Unlocking Longer Generation with Key-Value Cache Quantization  
    https://huggingface.co/blog/kv-cache-quantization
[5] The KV cache, why LLM inference is memory-bound, not compute-bound - DEV Community  
    https://yo+challenge@dev.to/iwtlp/the-kv-cache-why-llm-inference-is-memory-bound-not-compute-bound-4b6p
[6] Medium  
    https://pub.towardsai.net/the-secret-behind-fast-llm-inference-unlocking-the-kv-cache-9c13140b632d?source=rss------artificial_intelligence-5
[7] The Secret Behind Fast LLM Inference: Unlocking the KV Cache  
    https://pub.towardsai.net/the-secret-behind-fast-llm-inference-unlocking-the-kv-cache-9c13140b632d
[8] What is a KV cache, and why does it make LLM inference faster?  
    https://sebastianraschka.com/faq/docs/kv-cache.html
[9] Understanding and Coding the KV Cache in LLMs from Scratch  
    https://magazine.sebastianraschka.com/p/coding-the-kv-cache-in-llms
[10] What is a KV cache in LLM inference? | Netra Runtime  
    https://netraruntime.com/learn/kv-cache
[11] What Is KV Cache in LLMs? A 2026 Guide.  
    https://www.buildfastwithai.com/blogs/kv-cache-llms-explained
[12] What is KV Cache? | LLM Inference Optimization | Inference Systems  
    https://inferensys.com/glossary/large-language-model-operations/llm-deployment-and-serving/kv-cache
[13] What Is a KV Cache? | TrueFoundry  
    https://www.truefoundry.com/glossary/kv-cache
