# What is the KV cache in LLM inference, and how does it trade memory for speed?

KV cache is the memory a Large Language Model uses during inference to store the key and value tensors of previously processed tokens so the model does not have to recompute attention for the entire sequence at each step [4]. This caching mechanism avoids redundant computation during autoregressive generation by storing keys and values from previous tokens once and reading them back later [3]. However, the memory footprint of the KV cache scales linearly with context length, imposing critical bottlenecks on GPU memory capacity, memory bandwidth, and inference throughput as production LLMs push context windows from thousands to millions of tokens [1]. During the decode phase where output tokens are generated autoregressively one at a time, the data transfer of weights, keys, values, and activations to the GPU dominates the latency, making this process a memory-bound operation rather than being limited by computation speed [2]. Consequently, efficient KV cache management has become a first-order challenge for scalable LLM deployment because its memory requirement grows linearly with batch size and sequence length [4].

To trade memory for speed, systems utilize techniques that reduce the total number of bytes occupied by the KV cache, specifically through quantization which reduces the numerical precision of stored values [10]. By compressing the key and value tensors in the self-attention mechanism, these methods reduce memory usage and improve computational efficiency [5]. Another strategy involves eviction-based strategies that remove entire token representations from the cache, such as the Heavy-Hitter Oracle (H2O) algorithm which identifies frequently accessed cached tokens and discards the rest [10]. Attention sink preservation protects necessary initial tokens from eviction while maintaining coherent generation for streaming applications, though this approach loses middle context which can degrade quality on tasks requiring long-range reasoning [10]. Cache quantization further addresses this by reducing bits per token, where even INT4 quantization often preserves sufficient similarity for acceptable generation quality despite providing 4x compression [10]. For models with an effective size below an 8-bit 8B model threshold, eviction provides a better memory–accuracy trade-off than KV cache quantization, whereas for larger models, quantization becomes an increasingly competitive strategy [7]. Hybrid approaches combine these orthogonal dimensions multiplicatively, where eviction reduces token count while quantization reduces bytes per token [10]. Additionally, adaptive KV-cache quantization adjusts precision based on model uncertainty to achieve a better accuracy–latency trade-off compared to static quantization [11].

## Sources

[1] KV Cache Optimization Strategies for Scalable and Efficient LLM Inference  
    https://arxiv.org/pdf/2603.20397
[2] Mastering LLM Techniques: Inference Optimization - NVIDIA Developer  
    https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/
[3] KV Cache Memory for LLM Inference - Interactive  
    https://mbrenndoerfer.com/writing/kv-cache-memory-calculation-llm-inference-gpu
[4] The Ultimate Guide to KV Cache Optimization for LLM Inference (2026)  
    https://www.gpuyard.com/tutorials/howto/optimize-kv-cache/
[5] KV Cache Compression for Inference Efficiency in LLMs: A Review  
    https://arxiv.org/html/2508.06297v1
[6] KV Cache Compression for Inference Efficiency in LLMs: A Review  
    https://arxiv.org/html/2508.06297v1
[7] NOT ALL BITS ARE EQUAL: SCALE-DEPENDENT MEMORY OPTIMIZATION STRATEGIES FOR REASONING MODELS  
    https://proceedings.iclr.cc/paper_files/paper/2026/file/71f003060ce1e8b6b4856023b67cda5d-Paper-Conference.pdf
[8] https://aclanthology.org/2026.acl-long.326.pdf  
    https://aclanthology.org/2026.acl-long.326.pdf
[9] 1 Introduction  
    https://aclanthology.org/2025.findings-acl.952.pdf
[10] KV Cache Compression: Eviction, Quantization & H2O Algorithm - Interactive  
    https://mbrenndoerfer.com/writing/kv-cache-compression-eviction-quantization-h2o-algorithm
[11] Don't Waste Bits! Adaptive KV-Cache Quantization for Lightweight On-Device LLMs  
    https://openaccess.thecvf.com/content/CVPR2026W/LoViF/papers/Boroujeni_Dont_Waste_Bits_Adaptive_KV-Cache_Quantization_for_Lightweight_On-Device_LLMs_CVPRW_2026_paper.pdf
[12] Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling …  
    https://arxiv.org/abs/2511.02230
[13] KV Cache Optimization Strategies for Scalable and Efficient LLM Inference  
    https://arxiv.org/pdf/2603.20397
[14] Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling …  
    https://arxiv.org/abs/2511.02230
[15] What is the complete formula to get LLM VRAM usage?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48472/what-is-the-complete-formula-to-get-llm-vram-usage
[16] Improving GPU Utilization in LLM Inference System  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/129075/improving-gpu-utilization-in-llm-inference-system
[17] Vicuna LLM  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Vicuna_LLM
[18] What is the complete formula to get LLM VRAM usage?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48472/what-is-the-complete-formula-to-get-llm-vram-usage
[19] LLM-as-a-Judge  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LLM-as-a-Judge
[20] Vicuna LLM  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Vicuna_LLM
[21] Club Brugge KV  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Club_Brugge_KV
[22] 2025 Subaru Hybrids: Crosstrek, Forester & Outback HEV Guide  
    https://autoedgeview.com/hybrid-guides/2025-subaru-hybrids-crosstrek-forester-outback-guide
[23] 2025 Subaru Hybrids: Crosstrek, Forester & Outback HEV Guide  
    https://autoedgeview.com/hybrid-guides/2025-subaru-hybrids-crosstrek-forester-outback-guide
