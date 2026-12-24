# What is the KV cache in LLM inference, and how does it trade memory for speed?

Based on the provided sources, the Key-Value (KV) cache is a transient state or memory footprint generated during Large Language Model (LLM) inference (particularly during the decoding phase) that scales with sequence length and batch size [1, 11].

### How the KV Cache Trades Memory for Speed

The KV cache fundamentally represents a trade-off between **computation/speed** and **memory footprint**:

* **Accelerating Inference (Speed):** Traditionally stored in high-speed GPU memory (like HBM), the KV cache accelerates the decoding phase of LLM inference [1] and helps avoid redundant prefill computations by allowing the model to reuse past token information [10].
* **Consuming Massive Memory:** Because the KV cache must store the key and value tensors for every attention layer across tokens, its memory footprint grows rapidly with longer contexts and larger batch sizes [3, 11]. In real-world enterprise settings, the total volume of stored KV cache frequently outgrows the capacity of GPU memory [1], leading to severe memory constraints, bandwidth bottlenecks, and high infrastructure costs [3, 5].

To manage this trade-off without bottlenecking inference, modern systems employ various strategies to optimize the KV cache—such as offloading it to host CPU memory or remote storage [1], utilizing heterogeneous memory systems [3], applying low-bit or asymmetric quantization (e.g., quantizing keys and values differently) [5, 8], or utilizing recallable semantic compression techniques (like ClusterKV) to maintain speed while drastically shrinking the memory footprint [9].

## Sources

[1] LMCache: An Efficient KV Cache Layer for Enterprise-Scale LLM Inference  
    http://arxiv.org/abs/2510.09665
[2] LMCache: An Efficient KV Cache Layer for Enterprise-Scale LLM Inference  
    http://arxiv.org/abs/2510.09665v2
[3] Accelerating LLM Inference via Dynamic KV Cache Placement in Heterogeneous Memory System  
    http://arxiv.org/abs/2508.13231v2
[4] Accelerating LLM Inference via Dynamic KV Cache Placement in Heterogeneous Memory System  
    https://doi.org/10.1109/lca.2025.3622724
[5] XQuant: Breaking the Memory Wall for LLM Inference with KV Cache Rematerialization  
    https://huggingface.co/papers/2508.10395
[6] KVTuner: Sensitivity-Aware Layer-Wise Mixed-Precision KV Cache Quantization for Efficient and Nearly Lossless LLM Inference  
    https://huggingface.co/papers/2502.04420
[7] @adlrocha Beyond The Code | Substack  
    https://adlrocha.substack.com/
[8] PolyKV: A Shared Asymmetrically-Compressed KV Cache Pool for Multi-Agent LLM Inference  
    http://arxiv.org/abs/2604.24971v1
[9] ClusterKV: Manipulating LLM KV Cache in Semantic Space for Recallable Compression  
    https://huggingface.co/papers/2412.03213
[10] C$^2$KV: Compressed and Composable KV Cache Reuse for Efficient LLM Inference  
    http://arxiv.org/abs/2607.17715v1
[11] InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management  
    https://huggingface.co/papers/2406.19707
[12] InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management  
    http://arxiv.org/abs/2406.19707
[13] What is the complete formula to get LLM VRAM usage?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48472/what-is-the-complete-formula-to-get-llm-vram-usage
