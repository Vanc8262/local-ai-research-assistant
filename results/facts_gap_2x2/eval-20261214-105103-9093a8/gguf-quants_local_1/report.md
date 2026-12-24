# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

GGUF is a single-file format designed for running open models with llama.cpp and applications built on it [1]. GGUF quantization shrinks a model by storing each weight in fewer bits, such that Q8_0 uses about 8 bits, Q5_K_M about 5 bits, and Q4_K_M about 4 to 5 bits per weight [1]. Fewer bits mean a smaller, faster file with some quality loss [1]. The digit following the 'Q' indicates the number of bits used for each quantized weight memory storage [5]. The 'K' signifies grouped quantization, which uses a per-group scale and zero point alongside the weights [5]. The suffix 'M' stands for medium precision, while 'S' would stand for small precision, indicating that Q4_K_M keeps more sensitive parts of the model at higher precision than Q4_K_S [1]. Q8_0 is roughly 8 bits and is considered a near-lossless format where the difference from 16-bit is usually within noise [4]. Q4_K_M uses about a quarter of the memory of the 16-bit original [6]. Q4_K_M is often chosen as the standard choice because it keeps good quality while fitting comfortably on personal hardware [6]. If you have spare memory, Q5_K_M or Q6_K offers measurably closer results to the original for a 15 to 35% bigger file [3]. Choosing Q5_K_M allows for a good balance and provides more room for context [6]. Q8_0 gives results very close to the original but requires about twice the size of Q4_K_M [6]. Lower quantization levels exist for tight memory spots, but they cost more in quality [6]. Quantization consistently improves storage and inference efficiency [8]. Accuracy changes vary across models and precision levels, meaning there is no universal degradation pattern [8]. For chat, summaries, and general tasks, Q4_K_M is usually sufficient [6]. Code generation, multi-step math, and less common languages are areas where quality loss shows first, so choosing Q5_K_M or Q6_K is recommended if memory permits [6]. When comparing quantizations, Qwen Q4_K_M matched its BF16 accuracy, whereas Llama Q6_K achieved the highest quantized accuracy for that specific model [8]. A study found that exact W4A8 prefill runs faster than certain other formats and at lower peak VRAM [11]. Some matrix units are fastest on INT8 operations, requiring specific scaling methods that affect how these quantization types perform [11]. Smaller files often generate faster when memory bandwidth is the limit, though dequantization has its own cost and results vary by hardware [6]. You should test the specific file on your machine rather than assuming lower bits means more speed [6]. The Hugging Face table lists the base k-quant types at these bits per weight as of November 2026: Q2_K at 2.625, Q3_K at 3.4375, Q4_K at 4.5, Q5_K at 5.5, and Q6_K at 6.5625 [1]. Q8_0 is roughly 8 bits [1]. IQ formats, such as IQ3_XXS, are newer schemes aimed at very low bit counts [1].

## Sources

[1] GGUF Quantization Explained: Q4_K_M vs Q8 - Acta Ai  
    https://acta.ai/blogs/gguf-quantization-explained
[2] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)  
    https://www.agenticwire.news/article/q4-k-m-vs-q5-k-m
[3] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[4] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[5] Demystifying LLM Quantization Suffixes: What Q4_K_M, Q8_0, and ...  
    https://medium.com/@paul.ilvez/demystifying-llm-quantization-suffixes-what-q4-k-m-q8-0-and-q6-k-really-mean-0ec2770f17d3
[6] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0  
    https://beingneuron.com/gguf-quantization-explained/
[7] Data and code for: Performance and energy of quantized LLM inference on a laptop CPU (llama.cpp, Q2_K to Q8_0, AMD Ryzen 5 5625U)  
    https://doi.org/10.5281/zenodo.25152933
[8] Post-Training Weight Quantization in Small Language Models: Reasoning–Efficiency Trade-offs Across GGUF Precision Levels  
    https://github.com/PrakyathMC/quantization-reasoning-slm_research/releases/tag/v1.0.1
[9] drwjkirkpatrick-web/hermes-llm-transmission  
    https://github.com/drwjkirkpatrick-web/hermes-llm-transmission
[10] ohgeebtw/geezuz-qwen3.8-27b-dual-gpu  
    https://github.com/ohgeebtw/geezuz-qwen3.8-27b-dual-gpu
[11] Integer-Exact Microscaling: Accurate 4-Bit Weight Formats for INT8 Matrix Units  
    https://arxiv.org/abs/2611.00486
