# How does FlashAttention speed up attention in transformers?

FlashAttention speeds up attention primarily by reducing memory traffic between the GPU's high-bandwidth memory (HBM) and its on-chip SRAM [1]. It achieves this by never materializing the full N × N attention matrix in HBM [2]. Instead, the algorithm splits queries, keys, and values into small tiles or blocks that fit within fast SRAM [3]. It loads one block of queries and key-value pairs into SRAM at a time rather than creating a full score matrix in HBM [3]. While processing these blocks, FlashAttention computes partial attention scores and updates running statistics using an online softmax method [25]. This allows the algorithm to combine results incrementally without writing the full matrix out to main memory [2]. This approach changes the memory complexity of attention from quadratic O(N²) to linear in sequence length [5]. The algorithm also fuses the softmax computation and matrix multiplication into a single kernel to eliminate overheads associated with separate operations [13]. During the backward pass, FlashAttention avoids storing large intermediate tensors like the full probability matrix; instead, it recomputes the necessary values on-the-fly using saved input blocks and online softmax statistics [11]. Consequently, FlashAttention delivers substantial improvements in throughput and wall-clock efficiency while computing exactly the same attention as standard methods [4].

## Sources

[1] FlashAttention | LLM Inference Handbook  
    https://handbook.modular.com/kernel-optimization/flashattention
[2] What Is FlashAttention? | TrueFoundry  
    https://www.truefoundry.com/glossary/flash-attention
[3] Flash Attention: How It Speeds Up Transformers on Modern GPUs  
    https://emergent.sh/glossary/flash-attention
[4] FlashAttention: Optimized Self-Attention  
    https://www.emergentmind.com/topics/flashattention
[5] What Is FlashAttention? | TrueFoundry  
    https://www.truefoundry.com/glossary/flash-attention
[6] What is Flash Attention and Why Is It So Fast?  
    https://outcomeschool.com/blog/decoding-flash-attention
[7] FlashAttention 1/2/3: Transformer attention optimizations  
    https://www.allpcb.com/allelectrohub/flashattention-123-transformer-attention-optimizations
[8] FlashAttention Explained: Attention Is Memory-Bound, and Why the Fix Is Exact (Not an Approximation) - DEV Community  
    https://dev.to/m_t_ramkrushna/flashattention-explained-attention-is-memory-bound-and-why-the-fix-is-exact-not-an-approximation-3llj
[9] FlashAttention: IO-Awareness, Online Softmax, and Tiling | LLMs Blog  
    https://www.llms.blog/posts/flashattention-io-aware-tiling-online-softmax-mathematics-memory-hierarchy-dynamics-and-kernel-evolution
[10] Flash Attention: Memory-Efficient Exact Attention  
    https://buildai.substack.com/p/flash-attention-memory-efficient
[11] FlashAttention: Fast, Memory-Efficient Attention for Transformers  
    https://www.linkedin.com/pulse/flashattention-fast-memory-efficient-attention-prasanna-biswas-n5l9c
[12] FlashAttention: Making Attention I/O-Aware  
    https://huggingface.co/blog/garg-aayush/flash-attention
[13] FlashAttention Wasn't a Math Trick: GPU Memory Traffic Was the Bottleneck - DEV Community  
    https://yo@dev.to/aiexplore369zoho/flashattention-wasnt-a-math-trick-gpu-memory-traffic-was-the-bottleneck-kip
[14] FlashAttention Algorithm - Interactive  
    https://mbrenndoerfer.com/writing/flashattention-algorithm-memory-efficient-gpu-tiling
[15] FlashAttention | LLM Inference Handbook  
    https://www.bentoml.com/llm/inference-optimization/flashattention
[16] How FlashAttention Speeds Up LLM Training  
    https://sebastianraschka.com/faq/docs/flashattention-why-it-mattered.html
[17] Medium  
    https://medium.com/@sudheersingh/flash-attention-making-transformers-faster-60250675fe70
[18] ⚡ FlashAttention: Speed Up Your LLM 🏎️ | Keep Deep Learning  
    https://jon-bown.github.io/blog/ml/2023/06/05/FlashAttention.html
[19] [2205.14135] FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness  
    https://arxiv.org/abs/2205.14135
[20] FlashAttention Explained: Making Transformers Fast Without Approximation  
    https://www.machinelearningatscale.com/blog/flash-attention-explained
[21] FlashAttention: Fast Transformer Training with Long Sequences · Hazy Research  
    https://hazyresearch.stanford.edu/blog/2023-01-12-flashattention-long-sequences
[22] Efficient Attention Mechanisms in Transformers: FlashAttention Implementation for Faster Training 2025 — johal.in  
    https://johal.in/efficient-attention-mechanisms-in-transformers-flashattention-implementation-for-faster-training-2025
[23] FlashAttention: Revolutionizing Transformers by Overcoming Hardware Performance Bottlenecks - AIFT  
    https://hkaift.com/flashattention-revolutionizing-transformers-by-overcoming-hardware-performance-bottlenecks
[24] Efficient Attention Implementations (FlashAttention)  
    https://apxml.com/courses/foundations-transformers-architecture/chapter-7-implementation-details-optimization/efficient-attention-flashattention
[25] Accelerating Transformer Inference: A Deep Dive into the Architecture and Performance of FlashAttention | Uplatz Blog  
    https://uplatz.com/blog/accelerating-transformer-inference-a-deep-dive-into-the-architecture-and-performance-of-flashattention
[26] Medium  
    https://medium.com/@afafel/flashattention-paged-attention-gpu-sorcery-for-blazing-fast-transformers-9307df8a3f3f
[27] Basic idea behind flash attention (V1) | Damek Davis’ Website  
    https://damek.github.io/random/basic-idea-behind-flash-attention
[28] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision | Tri Dao  
    https://tridao.me/blog/2024/flash3
[29] FlashAttention: The IO-aware breakthrough powering faster transformers  
    https://medium.com/@saurabhk1/flashattention-the-io-aware-breakthrough-powering-faster-transformers-e8728edcc7a9
[30] Stanford CRFM  
    https://crfm.stanford.edu/2023/07/17/flash2.html
