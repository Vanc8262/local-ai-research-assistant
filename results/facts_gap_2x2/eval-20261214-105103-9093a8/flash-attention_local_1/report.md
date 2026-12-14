# How does FlashAttention speed up attention in transformers?

FlashAttention speeds up attention in transformers by exploiting the asymmetric GPU memory hierarchy to achieve significant memory savings, changing memory usage from quadratic to linear in sequence length, and providing a runtime speedup of 2-4 times compared to optimized baselines without approximation [4]. It addresses the inefficiency of standard softmax methods through careful management of blocks to minimize data copying between GPU caches [6]. FlashAttention achieves this speedup by reducing memory reads/writes rather than relying solely on computation speed [1]. To further improve performance, FlashAttention-2 was developed with better work partitioning and parallelism to address suboptimal work partitioning between different thread blocks and warps on the GPU, which causes low-occupancy or unnecessary shared memory reads/writes [4]. Specifically, FlashAttention-2 tweaks the algorithm to reduce the number of non-matmul FLOPs, parallelizes the attention computation across different thread blocks to increase occupancy, and distributes work between warps within each thread block to reduce communication through shared memory [5]. These improvements yield around 2 times speedup compared to FlashAttention, reaching 50-73% of the theoretical maximum FLOPs/s on A100 GPUs [4]. FlashAttention-3 adds new techniques to exploit capabilities present in recent hardware, such as Hopper GPUs, by overlapping overall computation and data movement via warp-specialization using the asynchrony of Tensor Cores and TMA [1]. It also interleaves block-wise matmul and softmax operations and uses block quantization and incoherent processing that leverages hardware support for FP8 low-precision [2]. These methods allow FlashAttention-3 to reach close to 1.2 PFLOPs/s with FP8 on H100 GPUs, achieving 75% utilization with FP16 and 740 TFLOPs/s [1]. FlashAttention-3 validates that it achieves 2.6 times lower numerical error than a baseline FP8 attention when using FP8 [1]. FlashAttention-2 achieved only 35% utilization on the H100 GPU [1]. Standard attention layers suffer because their runtime and memory increase quadratically in the sequence length, making them the main bottleneck in scaling to longer sequences [5].

## Sources

[1] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision  
    https://huggingface.co/papers/2407.08608
[2] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision  
    https://doi.org/10.52202/079017-2193
[3] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision  
    http://arxiv.org/abs/2407.08608v2
[4] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/98ed250b203d1ac6b24bbcf263e3d4a7-Abstract-Conference.html
[5] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning  
    http://arxiv.org/abs/2307.08691v1
[6] Transformer (deep learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Transformer_(deep_learning)
[7] Softmax function  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Softmax_function
[8] Cache-oblivious algorithm  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Cache-oblivious_algorithm
