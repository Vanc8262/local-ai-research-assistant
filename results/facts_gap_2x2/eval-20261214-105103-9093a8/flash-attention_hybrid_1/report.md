# How does FlashAttention speed up attention in transformers?

FlashAttention speeds up attention in transformers not by reducing the total number of floating-point operations (FLOPs), but by eliminating the true performance bottleneck: **memory input/output (I/O) traffic** between the GPU's slow, large High-Bandwidth Memory (HBM) and its fast, small on-chip SRAM [1, 5, 8].

Standard attention implementations are heavily memory-bounded [1][6][7]. They compute the $N \times N$ attention matrix ($QK^T$), apply scaling and softmax, multiply by $V$, and repeatedly write and re-read these massive intermediate matrices through slow HBM [1, 6, 7]. For long sequences, this causes the GPU to spend most of its time waiting on memory rather than doing actual computation [8].

### 1. Blockwise Tiling
Instead of materializing the full $N \times N$ attention matrix in HBM, FlashAttention splits the input query ($Q$), key ($K$), and value ($V$) matrices into small blocks (tiles) that fit directly into the GPU's fast on-chip SRAM [1, 2, 6]. The algorithm loads these blocks into SRAM, computes attention outputs block-by-block, and updates the final results without ever writing the massive intermediate score matrix to HBM [1, 6, 15].

### 2. Online Softmax
Computing the softmax function normally requires access to the entire row of attention scores simultaneously to calculate the normalization denominator (sum of exponents) [7, 14, 15]. FlashAttention uses an **online softmax** algorithm, which allows the softmax normalization to be computed incrementally and adjusted block-by-block using a running maximum and scaling factors [7, 14]. This mathematically precise approach ensures the output remains identical to standard attention without needing the full matrix [14, 18].

### 3. Kernel Fusion
Standard attention launches multiple separate GPU kernels, forcing intermediate data to be written to HBM and read back repeatedly [6, 17]. FlashAttention fuses all attention operations (matrix multiplications, scaling, masking, and softmax) into a single, unified GPU kernel [1, 6, 17]. Data is loaded into SRAM once, processed completely, and only the final output is written back to HBM [10, 17].

### 4. Recomputation During the Backward Pass
During model training, the backward pass normally requires storing the large $N \times N$ intermediate attention probability matrix to calculate gradients, creating a quadratic memory cost ($O(N^2)$) [1, 6]. FlashAttention avoids storing this matrix entirely; instead, it saves only the lightweight softmax normalization statistics (such as block maxima and log-sum-exp) from the forward pass [1, 2, 6]. During backpropagation, it recomputes the necessary attention blocks on-the-fly inside SRAM using the saved statistics [1, 2]. Critically, this trades a modest amount of extra compute (FLOPs) for a massive reduction in slow HBM reads/writes—a favorable trade because compute is substantially faster than memory access on modern GPUs [1, 5, 6].

## Sources

[1] FlashAttention Explained: Attention Is Memory-Bound, and Why the Fix Is Exact (Not an Approximation) - DEV Community  
    https://dev.to/m_t_ramkrushna/flashattention-explained-attention-is-memory-bound-and-why-the-fix-is-exact-not-an-approximation-3llj
[2] FlashAttention 1/2/3: Transformer attention optimizations  
    https://www.allpcb.com/allelectrohub/flashattention-123-transformer-attention-optimizations
[3] FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (2022)  
    https://www.cs.toronto.edu/~cmaddis/courses/csc2541_w25/presentations/sharma_hocevar_flashattention.pdf
[4] FlashAttention | LLM Inference Handbook  
    https://handbook.modular.com/kernel-optimization/flashattention
[5] FlashAttention: IO-Aware Attention Algorithm for LLMs | Inference Systems  
    https://inferensys.com/glossary/inference-optimization-and-latency-reduction/kv-cache-management/flashattention
[6] Flash Attention: The Engine Behind Efficient Transformers  
    https://www.snackonai.com/p/flash-attention-the-engine-behind-efficient-transformers-e6f3
[7] How FlashAttention Speeds Up LLM Training  
    https://sebastianraschka.com/faq/docs/flashattention-why-it-mattered.html
[8] FlashAttention Explained: Making Transformers Fast Without Approximation  
    https://www.machinelearningatscale.com/blog/flash-attention-explained
[9] FlashAttention: I/O-Aware Attention Algorithm for Efficient AI | Inference Systems  
    https://inferensys.com/glossary/small-language-model-engineering/efficient-model-architectures/flashattention
[10] FlashAttention: How an IO-Aware Algorithm Cuts Memory Overhead in Exact Attention | EffectStory  
    https://effectstory.com/en/articles/flashattention-io-aware-exact-attention-memory-optimization
[11] [Paper Review] FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness  
    https://velog.io/@dnkim419/Paper-Review-FlashAttention-Fast-and-Memory-Efficient-Exact-Attention-with-IO-Awareness
[12] FlashAttention: Optimized Self-Attention  
    https://www.emergentmind.com/topics/flashattention
[13] FlashAttention: Fast Transformer Training with Long Sequences · Hazy Research  
    https://hazyresearch.stanford.edu/blog/2023-01-12-flashattention-long-sequences
[14] Flash Attention - Learn AI  
    https://ai.miraheze.org/wiki/Flash_Attention
[15] Flash Attention - by Akhilesh Manda - Project Whitepaper  
    https://projectwhitepaper.substack.com/p/flash-attention
[16] FlashAttention: Memory-Efficient Attention  
    https://www.emergentmind.com/topics/flashattention-algorithm
[17] FlashAttention - An Optimized Attention Algorithm  
    https://systems-analysis.ru/eng/FlashAttention
[18] What Is FlashAttention? | TrueFoundry  
    https://www.truefoundry.com/glossary/flash-attention
[19] FlashAttention | LLM Inference Handbook  
    https://www.bentoml.com/llm/inference-optimization/flashattention
[20] FlashAttention: The IO-aware breakthrough powering faster transformers  
    https://medium.com/@saurabhk1/flashattention-the-io-aware-breakthrough-powering-faster-transformers-e8728edcc7a9
[21] Medium  
    https://medium.com/@afafel/flashattention-paged-attention-gpu-sorcery-for-blazing-fast-transformers-9307df8a3f3f
