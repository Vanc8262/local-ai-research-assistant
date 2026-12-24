# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

In `llama.cpp`, the GGUF quantization types **Q4_K_M**, **Q5_K_M**, and **Q8_0** represent different methods and target bit widths for compressing neural network weights to save file size and memory (RAM/VRAM) [1, 2, 7].

### What the Names Mean

*   **The Letter and Number Prefix (Q4, Q5, Q8):** This indicates the baseline bit-width used to store most of the weights [1]. Fewer bits result in smaller files but higher precision loss [1].
*   **The "K" Designation (K-quants):** `Q4_K_M` and `Q5_K_M` belong to the "K-quant" family [1]. Introduced in llama.cpp, K-quants group weights into larger "super-blocks" (such as 256 weights) and quantize the scaling factors of smaller sub-blocks within them to save space [1, 4].
*   **The "_0" Suffix (Q8_0):** Unlike K-quants, `Q8_0` uses a legacy uniform quantization method where all weights are blocked identically (e.g., blocks of 32 weights) with simple scaling factors, without secondary quantization of the scales [1, 4, 7].

### Trading Size Against Quality

The choice between these formats is a direct trade-off between memory consumption (file size and VRAM usage) and output quality (measured via perplexity degradation relative to the unquantized 16-bit float / F16 baseline) [2, 6].

#### 1. Q4_K_M (The Community Default)
*   **Size:** Roughly 4.58 GiB for an 8B model (averaging ~4.89 bits per weight) [3, 6].
*   **Quality:** Yields a modest perplexity increase (approx. +0.18 over F16 for Llama 3.1 8B) [3].
*   **Trade-off:** It is widely considered the best overall balance for speed and quality, serving as the standard default for normal use and memory-constrained setups [2, 4, 7, 9].

#### 2. Q5_K_M (The Step-Up Choice)
*   **Size:** Roughly 5.33 GiB for an 8B model (~5.70 bits per weight)—about 16% larger than Q4_K_M [1, 3].
*   Its perplexity increase is only about +0.06 over F16, cutting the quality loss of Q4_K_M by roughly two-thirds for a 16% increase in memory [2, 3, 6].
*   **Trade-off:** It is heavily praised as a "quality-focused default" or "the step-up that earns its VRAM" if you have spare memory headroom, offering diminishing returns compared to Q4_K_M without paying the heavy tax of larger formats [3, 7, 9].

#### 3. Q8_0 (Near-Lossless / Reference)
*   **Size:** Roughly 7.95 GiB for an 8B model (~8.5 bits per weight)—nearly double the size of Q4_K_M [1, 3, 5].
*   **Quality:** Practically lossless, with a negligible perplexity increase (approx. +0.002 to +0.003 over F16) [2, 5].
*   柏 **Trade-off:** From a practical inference perspective, several sources critically note that **Q8_0 is often "overpriced" in storage** [5][9][10]. Because the quality gap between Q5_K_M/Q6_K and Q8_0 is microscopic for most 7B+ models, the massive jump in file size and VRAM usage is usually "not worth the size premium" for daily use [5, 9, 10]. VRAM spent on a Q8_0 quant is often better utilized by running a *larger* model at a lower precision (e.g., running a 13B model at Q4_K_M instead of a 7B model at Q8_0) [3]. Q8_0 is best reserved for debugging, benchmarking, or as a base file if you plan to re-quantize [5, 7, 9].

## Sources

[1] What Is GGUF? The Format, Q4_K_M and GGUF vs Safetensors – Hippius Blog  
    https://hippius.com/zh-cn/blog/what-is-gguf
[2] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 vs IQ4_XS, What the Letters Mean, Which Quant Fits Your RAM, and Why Small Models Break the Rules  
    https://www.logeshwaran.org/2026/10/gguf-quantization-types-explained.html
[3] GGUF Quantization Guide 2026: Q4_K_M vs Q5_K_M vs Q8_0  
    https://www.aifoss.dev/blog/quantization-guide-llms-2026
[4] GitHub - Ralpberry-Labs/llama-cpp-gguf-guide: llama.cpp GGUF guide: quantization explained (Q4_K_M, Q5_K_M, Q8_0, IQ4_XS, MXFP4), bits per weight, quality vs size, imatrix, converting Hugging Face models to GGUF, KV cache quantization, plus a dependency-free GGUF inspector and size calculator. · GitHub  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[5] GGUF Quantization Types: Q4_K_M vs Q5_K_M vs Q8_0, and What You Lose - DEV Community  
    https://dev.to/wayne_lay_957709c8ebac47a/gguf-quantization-types-q4km-vs-q5km-vs-q80-and-what-you-lose-3n90
[6] Q4_K_M vs Q5_K_M: GGUF Quantization Size and Quality  
    https://www.osbbd.com/explainers/q4-k-m-vs-q5-k-m
[7] GGUF Quantization Formats Explained: Q4_K_M, Q5, Q8 and More  
    https://mljourney.com/gguf-quantization-formats-explained-q4_k_m-q5-q8-and-more
[8] LLM Quantization Explained: Q4 vs Q8, VRAM and Quality Loss  
    https://decodethefuture.org/en/llm-quantization-explained
[9] GGUF Quantization Levels: Q4_K_M, Q5_K_M, Q8_0 | QuantizeLab  
    https://quantizelab.dev/gguf-quantization
[10] GGUF and LLM Quantization: Formats and Trade-offs | SysArt  
    https://sysart.consulting/engineering/gguf-and-llm-quantization
