# How does FlashAttention speed up attention in transformers?

FlashAttention speeds up attention in transformers by addressing the performance bottlenecks of standard attention mechanisms, which are traditionally slow and memory-hungry on long sequences because their time and memory complexity scale quadratically with sequence length [1].

The primary mechanisms by which FlashAttention achieves its speedups include:

* FlashAttention introduces an "IO-aware" algorithm that accounts for reads and writes across levels of the GPU memory hierarchy [1]. By exploiting the asymmetric GPU memory hierarchy, it significantly reduces HBM access [1].
* **Tiling:** FlashAttention uses tiling to load blocks of the input sequence from HBM into the much faster on-chip SRAM, compute the attention locally, and incrementally update the output without ever materializing the full quadratic attention matrix in HBM [1].
* **Online Softmax Integration:** Calculating attention traditionally involves matrix operations interspersed with softmax rescaling that require processing the entire input sequence [4]. FlashAttention builds on online softmax computation to integrate softmax calculations directly with matrix arithmetic, enabling tiled computation that is independent of sequence length [4].

Subsequent iterations have further enhanced these speedups through architectural and hardware-specific optimizations:
* **FlashAttention-2** improves GPU work partitioning and parallelism by reducing non-matmul FLOPs, parallelizing computation across thread blocks even for a single head, and minimizing communication through shared memory within each thread block [3].
* **FlashAttention-3** leverages newer hardware (such as Hopper GPUs) by exploiting asynchrony in Tensor Cores and TMA (Tensor Memory Accelerator) to overlap computation with data movement via warp-specialization, interleaving block-wise matmul and softmax operations, and utilizing FP8 low-precision support [2].
* **FlashAttention-4** adapts to asymmetric hardware scaling on newer architectures like Blackwell (B200/GB200) by utilizing fully asynchronous MMA operations, software-emulated exponential and conditional softmax rescaling, and tensor memory to reduce shared memory traffic [8].

## Sources

[1] FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness  
    https://doi.org/10.52202/068431-1189
[2] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision  
    https://huggingface.co/papers/2407.08608
[3] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning  
    http://arxiv.org/abs/2307.08691v1
[4] FLASH-D: FlashAttention with Hidden Softmax Division  
    http://arxiv.org/abs/2505.14201v1
[5] HiFA4: Training-Free 4-bit FlashAttention on Ascend HIF4 NPUs for LLM Inference  
    http://arxiv.org/abs/2607.04302v1
[6] MpFA: Hardware-Efficient Train-Free QK4V8 FlashAttention Kernels on Blackwell GPUs  
    http://arxiv.org/abs/2609.33135v2
[7] Accelerating LLM Inference Throughput via Asynchronous KV Cache Prefetching  
    http://arxiv.org/abs/2504.06319v2
[8] FlashAttention-4: Algorithm and Kernel Pipelining Co-Design for Asymmetric Hardware Scaling  
    http://arxiv.org/abs/2603.05451
[9] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/98ed250b203d1ac6b24bbcf263e3d4a7-Abstract-Conference.html
[10] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning  
    https://huggingface.co/papers/2307.08691
[11] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision  
    http://arxiv.org/abs/2407.08608v2
