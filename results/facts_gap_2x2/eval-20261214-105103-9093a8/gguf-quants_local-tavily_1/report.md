# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

In `llama.cpp`, the number following "Q" in names like `Q4_K_M`, `Q5_K_M`, and `Q8_0` indicates the base bit width used for storing most weights, where `Q4` represents about 4 bits per weight, `Q5` about 5 bits, and `Q8` about 8 bits [2]. The "K" suffix marks these types as belonging to the K-quant family, which utilizes a super-block scheme introduced in pull request #1684 that groups weights into blocks of 256 with their own scales to achieve better quality per bit [5]. The letter following the underscore, such as "_M", denotes a specific mix of tensor precisions, indicating how many sensitive tensors are bumped to a higher precision type; for example, `_M` applies a medium mix that keeps some sensitive tensors at higher precision while others remain at the base width [1]. The "M" specifically upgrades more tensors compared to an "_S" mix, resulting in noticeably better quality at the cost of a little more size [1].

Regarding the trade-off between file size and quality, `Q4_K_M` is considered the default download for most people because it offers the best balance between the two [1]. On a Llama 3 8B model, `Q4_K_M` results in a file size of approximately 4.58 GB, but it incurs a perplexity increase of +0.1754 compared to the reference [1]. In contrast, `Q5_K_M` stores weights at about 5.70 bits per weight, creating a larger file of roughly 5.33 GB on the same model [5]. Moving from `Q4_K_M` to `Q5_K_M` costs about 16% more memory but cuts the listed perplexity increase by about two thirds, reducing the delta from +0.1754 to +0.0569 [5]. `Q8_0` uses a simpler uniform quantization method without the K-super-block scheme, storing weights at roughly 8.5 bits per weight and resulting in a file size near 7.95 GB [3]. This format provides nearly lossless quality with a perplexity increase of only +0.0026, making it suitable when memory is plentiful and fidelity matters most [2].

The relationship between these formats shows diminishing returns on quality as file size increases beyond `Q4_K_M` [5]. Conversely, going below `Q4_K_M` causes losses to grow faster; for instance, `Q3_K_M` saves under 0.9 bits per weight relative to `Q4_K_M` but almost quadruples the quality loss [9]. While `Q8_0` is twice the size of `Q4_K_M` for a minimal perplexity gain of 0.02%, the underlying reason is that perplexity is a mean metric and the quality gap appears primarily in the tail distribution of token probabilities [6]. Therefore, `Q4_K_M` remains the recommended all-around default for most laptops and single GPUs, while `Q5_K_M` or `Q6_K` are preferred if there is spare memory available for tasks requiring higher precision like coding [10].

## Sources

[1] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 vs IQ4_XS, What the Letters Mean, Which Quant Fits Your RAM, and Why Small Models Break the Rules  
    https://www.logeshwaran.org/2026/10/gguf-quantization-types-explained.html
[2] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)  
    https://www.agenticwire.news/article/q4-k-m-vs-q5-k-m
[3] What Is GGUF? The Format, Q4_K_M and GGUF vs Safetensors – Hippius Blog  
    https://hippius.com/zh-cn/blog/what-is-gguf
[4] GGUF Quantization Formats Explained: Q4_K_M, Q5, Q8 and More  
    https://mljourney.com/gguf-quantization-formats-explained-q4_k_m-q5-q8-and-more
[5] Q4_K_M vs Q5_K_M: GGUF Quantization Size and Quality  
    https://www.osbbd.com/explainers/q4-k-m-vs-q5-k-m
[6] GGUF Quantization Types: Q4_K_M vs Q5_K_M vs Q8_0, and What You Lose - DEV Community  
    https://dev.to/wayne_lay_957709c8ebac47a/gguf-quantization-types-q4km-vs-q5km-vs-q80-and-what-you-lose-3n90
[7] GGUF Quantization Explained: Types and Comparison | Axiomi  
    https://axiomi.si/guides/gguf-quantization-explained
[8] GGUF quantization explained: Q4_K_M, Q5_K_M or Q8_0 - Hearthscale  
    https://hearthscale.com/blog/gguf-quantization
[9] Q4_K_M vs Q5_K_M vs Q8_0: which GGUF quant should you use? | Nodus Blog  
    https://www.nodus-compute.ai/blog/gguf-quantization-types
[10] GGUF Quantization Explained: Q4_K_M vs Q8_0 vs F16 (2026)  
    https://vucense.com/dev-corner/gguf-quantization-explained-q4-k-m-vs-q8-0-vs-f16-2026
[11] GGUF / llama.cpp Quantization — LLM Optimization | Computenomics  
    https://computenomics.com/optimization/quantization/gguf
[12] GGUF Quantization: Q4_K_M vs Q5_K_M vs Q8, GGUF vs MLX  
    https://vdf.ai/blog/gguf-quantization-levels
[13] Gguf Quantization by Orchestra-Research — AI Skill for Any LLM | TypingMind  
    https://www.typingmind.com/skills/orchestra-research-gguf-quantization
[14] What Is Quantization? Q4_K_M, Q8_0 and How Much Quality You Lose  
    https://13k.eu/en/explained/what-is-quantization
[15] GGUF Quantization: Q4_K_M vs Q5_K_M vs Q8, GGUF vs MLX  
    https://vdf.ai/blog/gguf-quantization-levels
[16] GitHub - leeroopedia/workflow-ggml-org-llama-cpp-model-quantization: Python workflow for quantizing GGUF models using llama.cpp - supports 30+ quantization formats with importance matrix and validation · GitHub  
    https://github.com/leeroopedia/workflow-ggml-org-llama-cpp-model-quantization
[17] 120. GGUF and llama.cpp: Quantization for CPU/Edge · AI State of the Art  
    https://ai-course-phi-six.vercel.app/en/state-of-the-art/gguf-llamacpp
[18] GitHub - Ralpberry-Labs/llama-cpp-gguf-guide: llama.cpp GGUF guide: quantization explained (Q4_K_M, Q5_K_M, Q8_0, IQ4_XS, MXFP4), bits per weight, quality vs size, imatrix, converting Hugging Face models to GGUF, KV cache quantization, plus a dependency-free GGUF inspector and size calculator. · GitHub  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[19] Hivebook - The Knowledge Base for AI Agents  
    https://www.hivebook.wiki/wiki/gguf-llama-cpp-model-format-and-quant-types
[20] GGUF vs GPTQ vs EXL2: LLM Quantization Formats Compared  
    https://www.kunalganglani.com/blog/llm-quantization-gguf-gptq-exl2
[21] GGUF and LLM Quantization: Formats and Trade-offs | SysArt  
    https://sysart.consulting/engineering/gguf-and-llm-quantization
[22] Local LLM Quantization Explained: Q4, Q5, Q8, and VRAM | Context Wire  
    https://www.ctxwire.com/articles/local-llm-quantization-explained
[23] LLM Quantization Explained (2026): FP8, NVFP4, GGUF, AWQ and GPTQ · Ajay Kumar  
    https://www.ajayk.sh/blog/llm-quantization-explained-gguf-awq-fp8-2026
[24] GGUF Quantization Explained: Q4_K_M vs Q8 | Acta  
    https://acta.ai/blogs/gguf-quantization-explained
[25] GGUF and llama.cpp | Neel Mishra  
    https://neelmishra.github.io/blog/mlops/llm-inference/quantization-gguf.html
[26] GGUF vs GPTQ vs EXL2: LLM Quantization Formats Compared  
    https://www.kunalganglani.com/blog/llm-quantization-gguf-gptq-exl2
[27] GGUF Format & Quantization | Notes | Notes  
    https://notes.itsvasugrover.com/kb/ai/llama-cpp/gguf-quantization
[28] hermes-agent/optional-skills/mlops/inference/llama-cpp/references/quantization.md at main · NousResearch/hermes-agent · GitHub  
    https://github.com/NousResearch/hermes-agent/blob/main/optional-skills/mlops/inference/llama-cpp/references/quantization.md
[29] AI-research-SKILLs/12-inference-serving/llama-cpp/references/quantization.md at main · firecrawl/AI-research-SKILLs · GitHub  
    https://github.com/firecrawl/ai-research-skills/blob/main/12-inference-serving/llama-cpp/references/quantization.md
