# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

In llama.cpp, the suffixes Q4_K_M, Q5_K_M, and Q8_0 indicate the quantization level used for storing model weights, where the number represents the nominal bit depth per weight and the letter indicates the specific algorithm variant [2]. The Q4_K_M format stores approximately 4.9 bits per weight, while Q8_0 stores about 8.5 bits per weight [2]. Regarding the trade-off between size and quality, Q4_K_M is considered the best general-purpose default that keeps quality close to the original at under a third of the 16-bit size [2]. It offers a balanced compromise, raising perplexity by roughly 0.175 to 0.18 compared to full precision [2]. Q5_K_M provides a measurably closer approximation to the original model but requires a 15 to 35% bigger file than Q4_K_M [1]. Specifically, for an 8B model, Q5_K_M uses about 5.33 GiB of storage compared to 4.58 GiB for Q4_K_M [2]. This format is recommended when one can afford more memory and wants to preserve more quality, particularly for coding and tool calling tasks [2]. Q8_0 is described as a near-lossless option where the difference from 16-bit is usually within noise [1]. It is the preferred choice when memory consumption is less important, offering effectively zero quality loss with a perplexity increase of only +0.003 [2]. However, Q8_0 results in a significantly larger file size, such as 7.96 GiB for an 8B model versus 4.58 GiB for Q4_K_M [2]. On hardware where memory bandwidth is the bottleneck for inference, smaller models like Q4_K_M are often faster because they require fewer bytes to transfer from memory [3]. Conversely, Q8_0 runs slower on GPU, generating approximately 95 tokens per second on an RTX 4090 compared to 135 tokens per second for Q4_K_M [11]. Users with spare memory should prefer Q5_K_M or Q6_K for a better balance between accuracy and resource usage [1]. If the model does not quite fit into available memory, Q4_K_M remains the standard choice for normal use cases [3].

## Sources

[1] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[2] GGUF Quantization: Q4_K_M vs Q5_K_M vs Q8, GGUF vs MLX - vdf.ai  
    https://vdf.ai/blog/gguf-quantization-levels/
[3] GGUF Quantization Explained: Q4, Q5, Q6, Q8 Compared  
    https://canitrun.dev/guides/quantization-explained/
[4] Choosing a GGUF Model: K-Quants, I-Quants, and Legacy Formats  
    https://kaitchup.substack.com/p/choosing-a-gguf-model-k-quants-i
[5] GGUF explained: Q4_K_M, Q8, FP8 and MXFP4 compared · gpu.nz  
    https://gpu.nz/en/guides/gguf-quantization-explained
[6] GGUF Quants Compared: Q4_K_M vs Q4_K_S vs IQ4_XS vs IQ4_NL  
    https://kaitchup.substack.com/p/choosing-a-gguf-model-k-quants-i
[7] GGUF Quants Compared: Q4_K_M vs Q4_K_S vs IQ4_XS vs IQ4_NL  
    https://kaitchup.substack.com/p/choosing-a-gguf-model-k-quants-i
[8] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 (2026) · N…  
    https://nadhebe.com/guides/gguf-quantization-explained-q4-k-m-q5-k-m-q8-0/
[9] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[10] llama.cpp/tools/quantize/README.md at master - GitHub  
    https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md
[11] GGUF Optimization: A Technical Deep Dive (Part 1 of 2)  
    https://medium.com/@michael.hannecke/gguf-optimization-a-technical-deep-dive-for-practitioners-ce84c8987944
