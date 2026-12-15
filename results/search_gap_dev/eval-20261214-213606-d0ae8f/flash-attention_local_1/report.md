# How does FlashAttention speed up attention in transformers?

Transformers are slow and memory-hungry on long sequences because the time and memory complexity of self-attention are quadratic in sequence length [1]. Approximate attention methods have attempted to address this problem by trading off model quality to reduce the compute complexity, but often do not achieve wall-clock speedup [1]. We argue that a missing principle is making attention algorithms IO-aware -- accounting for reads and writes between levels of GPU memory [1]. We propose FlashAttention, an IO-aware exact attention algorithm that uses tiling to reduce the number of memory reads/writes between GPU high bandwidth memory (HBM) and GPU on-chip SRAM [1]. We analyze the IO complexity of FlashAttention, showing that it requires fewer HBM accesses than standard attention, and is optimal for a range of SRAM sizes [1]. The core innovation of Flash Attention is processing attention in blocks while maintaining numerical stability through careful tracking of maximum values and partial sums [2]. The algorithm achieves memory efficiency by never materializing the full attention matrix while still producing mathematically equivalent results to the standard attention mechanism [2]. FlashAttention elaborated an approach to speed up attention on GPUs through minimizing memory reads/writes [3]. However, it has yet to take advantage of new capabilities present in recent hardware, with FlashAttention-2 achieving only 35% utilization on the H100 GPU [3]. We develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to overlap overall computation and data movement via warp-specialization [5]. We also interleave block-wise matmul and softmax operations [5]. Furthermore, we utilize block quantization and incoherent processing that leverages hardware support for FP8 low-precision [5]. FlashAttention-2 uses a synchronous execution model per warp, which was built for the older Ampere architecture [8]. On Hopper, FlashAttention-2 cannot use the new asynchronous hardware, resulting in the H100 card running at only 35% of theoretical peak [8]. FA1 established the core insight: recomputing attention on-chip is faster than reading a materialized attention matrix from HBM [7]. FA2 improved the parallelism strategy so more of the GPU's threads were doing useful work [7]. FA3 added Hopper-specific features that FA2's kernel design couldn't use [7]. FA4 targets Blackwell SM100 and is covered in the FlashAttention-4 guide [7]. Modern frameworks auto-detect the GPU architecture and select the appropriate version without any configuration needed [7]. vLLM v0.6+ and SGLang v0.4+ pick FA3 on H100/H200, FA4 on B200/B300, and FA2 on A100/L40S without any configuration needed [7]. FlashAttention-3 shows its full power only on Hopper GPUs, namely H100 and H200 [8]. Older clusters need a hardware upgrade before switching kernels [8]. FlashAttention-3 requires CUDA 12.3 or newer and PyTorch 2.2 or newer, with CUDA 12.8 recommended [8].

## Sources

[1] [2205.14135] FlashAttention: Fast and Memory-Efficient Exact Attention ...  
    https://arxiv.org/abs/2205.14135
[2] The FlashAttention CUDA Kernel Line by Line  
    http://www.stephendiehl.com/posts/flash_attention/
[3] [2407.08608] FlashAttention-3: Fast and Accurate Attention with ...  
    https://arxiv.org/abs/2407.08608
[4] FlashAttention-3: Fast and Accurate Attention with Asynchrony ... - PyTorch  
    https://pytorch.org/blog/flashattention-3/
[5] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low ...  
    https://papers.nips.cc/paper_files/paper/2024/hash/7ede97c3e082c6df10a8d6103a2eebd2-Abstract-Conference.html
[6] FlashAttention-3 unleashes the power of H100 GPUs for LLMs | Ven…  
    https://venturebeat.com/ai/flashattention-3-unleashes-the-power-of-h100-gpus-for-llms/
[7] FlashAttention 2 vs FlashAttention 3: H100 and H200 Speedups, FP8 ...  
    https://www.spheron.network/blog/flashattention-2-vs-flashattention-3-h100-h200-guide/
[8] FlashAttention-3 on H100: 128k context throughput 2026  
    https://adamusesai.com/en/news/flashattention-3-on-h100-128k-context-token-throughput
