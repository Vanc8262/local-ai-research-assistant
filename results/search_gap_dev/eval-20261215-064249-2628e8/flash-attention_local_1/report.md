# How does FlashAttention speed up attention in transformers?

Transformers are slow and memory-hungry on long sequences because the time and memory complexity of self-attention are quadratic in sequence length [1]. Approximate attention methods have attempted to address this problem by trading off model quality to reduce the compute complexity, but often do not achieve wall-clock speedup [1]. A missing principle identified is making attention algorithms IO-aware — accounting for reads and writes between levels of GPU memory [2]. FlashAttention is an IO-aware exact attention algorithm that uses tiling to reduce the number of memory reads/writes between GPU high bandwidth memory (HBM) and GPU on-chip SRAM [1]. By never materializing the full attention matrix while still producing mathematically equivalent results to the standard attention mechanism, FlashAttention avoids reading and writing the large N × N attention matrix to HBM [2]. Instead, FlashAttention breaks the computation into blocks (tiles) that fit in fast SRAM [5]. It loads tiles of Q, K, V from HBM to fast SRAM, computes attention for that tile entirely in SRAM, updates the output incrementally, and discards intermediate results [5]. Rather than separate operations (matmul → softmax → matmul), FlashAttention fuses everything into a single GPU kernel [5]. This means no writing intermediate results to HBM and no separate kernel launches, which have overhead [5]. All operations happen in fast SRAM [5]. FlashAttention trains Transformers faster than existing baselines, achieving 15% end-to-end wall-clock speedup on BERT-large compared to the MLPerf 1.1 training speed record [1]. It achieves a 3× speedup on GPT-2 and a 2.4× speedup on long-range arena [2]. FlashAttention-2 reached 50% to 73% of theoretical peak on an A100, about twice the original FlashAttention [8]. FlashAttention-2 cut non-matmul FLOPs, parallelized even a single head across thread blocks, and split work between warps to reduce shared-memory traffic [6]. FlashAttention-3 uses Hopper-only hardware features to lift H100 utilization from about 35% to about 75% in FP16 [8]. FlashAttention-3 exploits asynchrony of the Tensor Cores and TMA to overlap overall computation and data movement via warp-specialization [10]. It interleaves block-wise matmul and softmax operations [10]. It adds block quantization and incoherent processing that leverages hardware support for FP8 low-precision [10]. FlashAttention-3 achieves speedup on H100 GPUs by 1.5-2.0× with FP16 reaching up to 740 TFLOPs/s (75% utilization) [6]. With FP8, FlashAttention-3 reaches close to 1.2 PFLOPs/s [10]. FlashAttention-3 validates that FP8 achieves 2.6× lower numerical error than a baseline FP8 attention [10]. Hardware warp specialization divides GPU warps into dedicated Producer warps issuing memory loads and Consumer warps executing FP8/FP16 tensor core math [9]. Tensor Memory Accelerator (TMA) transfers multidimensional tensors directly between HBM and SRAM asynchronously [9]. Ping-Pong Buffering completely overlaps softmax computation with matrix multiplications, pushing GPU hardware utilization from 35% up to 75% of theoretical roofline [9]. By decoupling asynchronous memory transfers from tensor math, FlashAttention-3 pushes actual throughput from 300 TFLOPS to over 700 TFLOPS on an H100 [9]. On 8K to 64K token sequences, FlashAttention-3 runs up to two times faster in FP16 [9]. FlashAttention elaborated an approach to speed up attention on GPUs through minimizing memory reads/writes [10]. FlashAttention-3 builds on three hardware features specific to the Hopper GPU architecture [7]. FlashAttention-3 rewrites the algorithm to saturate the new hardware after FA2 left Hopper's tensor cores idle during memory-bound phases [7]. FlashAttention-3 achieves up to 1,613 TFLOPS at 71% utilization on B200 with BF16 [5]. Blackwell scales tensor core throughput faster than shared memory bandwidth and exponential units, so the bottlenecks moved again [8]. FlashAttention-4 targets Blackwell (and Hopper) [8]. PyTorch provides functions like torch.backends.cuda.enable_flash_sdp() to globally enable or disable FlashAttention [14]. The function torch.backends.cuda.is_flash_attention_available() checks if PyTorch was built with FlashAttention for scaled_dot_product_attention [15]. The function torch.backends.cuda.can_use_flash_attention(params, debug=False) checks if FlashAttention can be utilized given parameters including tensors for query, key, value, an optional attention mask, dropout rate, and a flag indicating if the attention is causal [15].

## Sources

[1] [2205.14135] FlashAttention: Fast and Memory-Efficient Exact Attention ...  
    https://arxiv.org/abs/2205.14135
[2] FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness  
    https://arxiv.org/html/2205.14135v2
[3] GitHub - togethercomputer/flash-attention-3: Fast and memory-efficient ...  
    https://github.com/togethercomputer/flash-attention-3
[4] The FlashAttention CUDA Kernel Line by Line  
    http://www.stephendiehl.com/posts/flash_attention/
[5] FlashAttention | LLM Inference Handbook  
    https://handbook.modular.com/kernel-optimization/flashattention/
[6] FlashAttention Explained: Attention Is Memory-Bound, and Why the Fix Is Exact (Not an Approximation) - DEV Community  
    https://dev.to/m_t_ramkrushna/flashattention-explained-attention-is-memory-bound-and-why-the-fix-is-exact-not-an-approximation-3llj
[7] FlashAttention-3: How Hopper GPU Features Push Attention to 740 TFLOPS · PromptingIndex  
    https://promptingindex.com/blog/flash-attention-3-explained
[8] FlashAttention 2 vs 3: What Changed and Who Needs It  
    https://www.aquanode.io/blog/flash-attention-2-vs-3
[9] FlashAttention-3 Explained: Hardware Warp Specialization & TMA | Architecture  
    https://www.youtube.com/watch?v=JuZBdX9eHdI
[10] FlashAttention-3:Fast and Accurate Attention with Asynchrony and Low ...  
    https://arxiv.org/html/2407.08608v2
[11] [2407.08608] FlashAttention-3: Fast and Accurate Attention with ...  
    https://arxiv.org/abs/2407.08608
[12] Transformer (deep learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Transformer_(deep_learning)
[13] Transformer (deep learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Transformer_(deep_learning)
[14] torch.nn.functional.scaled_dot_product_attention  
    http://127.0.0.1:8090/content/devdocs_en_pytorch_2026-10/generated/torch.nn.functional.scaled_dot_product_attention
[15] torch.backends  
    http://127.0.0.1:8090/content/devdocs_en_pytorch_2026-10/backends
[16] torch.backends  
    http://127.0.0.1:8090/content/devdocs_en_pytorch_2026-10/backends
[17] Softmax function  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Softmax_function
[18] Aliasing (computing)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Aliasing_(computing)
[19] Trading off "Memory" vs "Optimization"  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/4361/trading-off-memory-vs-optimization
[20] Program optimization  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Program_optimization
[21] For neural networks, is mini-batching done purely because of memory constraints?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/589298/for-neural-networks-is-mini-batching-done-purely-because-of-memory-constraints
[22] Optimizing compiler  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Optimizing_compiler
[23] Llama.cpp  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Llama.cpp
