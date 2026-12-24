# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

In `llama.cpp`, GGUF quantization formats reduce the precision used to store model weights, shrinking the file size and lowering memory and hardware requirements to make large language models easier to deploy locally [1, 5].

The specific quantization types **Q4_K_M**, **Q5_K_M**, and **Q8_0** mean the following:

* **Q4_K_M (Medium K-Quant):** This uses a "K-quant" recipe where different parts of the model use mixed precision rather than a flat bit-width [1].
* **Q8_0:** This is an older, simpler quantization scheme rather than a K-quant type [1].

### Size vs. Quality Trade-offs

* **Quality Loss:** Fewer bits inherently carry some risk of quality loss [1]. However, the performance drop is not always uniform or severe, and it depends heavily on the task, the model architecture, and the aggressiveness of the quantization [1, 8].
  * However, aggressive or lower-bit quantization can reveal limitations first in tasks that require precise long-context tracking, such as meeting summaries (where details like dates or names might be mishandled) [1].

## Sources

[1] GGUF Quantization Explained: Q4_K_M vs Q8 - Acta Ai  
    https://acta.ai/blogs/gguf-quantization-explained
[2] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)  
    https://www.agenticwire.news/article/q4-k-m-vs-q5-k-m
[3] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[4] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[5] Which Quantization Should I Use? A Unified Evaluation of llama.cpp Quantization on Llama-3.1-8B-Instruct  
    http://arxiv.org/abs/2601.14277
[6] Data and code for: Performance and energy of quantized LLM inference on a laptop CPU (llama.cpp, Q2_K to Q8_0, AMD Ryzen 5 5625U)  
    https://doi.org/10.5281/zenodo.25152933
[7] ohgeebtw/geezuz-qwen3.8-27b-dual-gpu  
    https://github.com/ohgeebtw/geezuz-qwen3.8-27b-dual-gpu
[8] Post-Training Weight Quantization in Small Language Models: Reasoning–Efficiency Trade-offs Across GGUF Precision Levels  
    https://github.com/PrakyathMC/quantization-reasoning-slm_research/releases/tag/v1.0.1
