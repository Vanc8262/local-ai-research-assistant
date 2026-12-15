# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

QLoRA addresses the issue of LoRA fine-tuning still requiring substantial GPU memory, which becomes prohibitive for very large LLMs [1]. It combines LoRA's parameter efficiency with 4-bit quantization, enabling fine-tuning of 65B parameter models on a single 48GB GPU while preserving full 16-bit fine-tuning task performance [1]. The core idea behind QLoRA is that LoRA fine-tuning can be further optimized by quantizing the base model weights to 4 bits while keeping the adapter weights at full precision [1]. This approach allows QLoRA to reduce the average memory requirements from >780GB to <48GB without degrading performance [1]. QLoRA takes a different approach by quantizing the entire base model to 4 bits, which dramatically reduces the memory footprint of the frozen parameters [2]. The LoRA adapters themselves remain in higher precision (typically 16-bit or bfloat16) to preserve training stability and final model quality [2]. QLoRA achieves an additional 4x reduction in memory usage compared to standard LoRA, bringing the total memory savings to approximately 75% or more compared to naive fine-tuning approaches [2]. During fine-tuning, the quantized base model weights remain frozen in their 4-bit precision, while only the small LoRA adapter matrices are trained in full precision [3]. QLoRA can achieve up to 60% greater VRAM savings compared to LoRA [3]. By combining quantization with LoRA, QLoRA significantly reduces VRAM usage making fine-tuning feasible on consumer-grade GPUs [4]. QLoRA trades training throughput for memory efficiency, typically being 15-25% slower per training step compared to standard LoRA due to the on-the-fly dequantization overhead [7]. The primary culprit for QLoRA's slower performance is dequantization overhead: during the forward pass, 4-bit weights must be converted back to FP16/BF16 for computation, adding latency [15]. QLoRA introduces paged optimizers to manage memory spikes by offloading optimizer states to CPU memory when needed [16]. Double quantization further reduces memory by quantizing the quantization constants themselves [16]. QLoRA achieves a four-fold reduction in memory usage compared to standard LoRA [23]. QLoRA keeps that frozen base in 4-bit NormalFloat (NF4), quantizes the quantization constants a second time, and uses paged optimizers to absorb memory spikes [11]. A 7 billion-parameter model requires about 16 GB of VRAM with 16-bit LoRA, but only 6 GB of VRAM when using 4-bit QLoRA [23]. Even a massive 70 billion-parameter model can be fine-tuned with about 48 GB of VRAM using 4-bit QLoRA, which fits on a single A100 80 GB GPU [23]. QLoRA enables fine-tuning of 30-billion-parameter models on a single 24 GB consumer GPU [24].

## Sources

[1] QLoRA — FinLoRA Documentation 1.0 documentation  
    https://finlora-docs.readthedocs.io/en/latest/lora_methods/qlora.html
[2] QLoRA vs LoRA Comparison | AI Wiki  
    https://artificial-intelligence-wiki.com/ai-development/training-and-fine-tuning/qlora-vs-lora-comparison
[3] LoRA QLoRA: Fine-Tuning LLMs on Consumer Hardware — Curo  
    https://curohq.com/blogs/lora-qlora-fine-tuning-llms-on-consumer-hardware
[4] Fine-Tuning Large Language Models (LLMs) Using QLoRA - GeeksforGeeks  
    https://www.geeksforgeeks.org/nlp/fine-tuning-large-language-models-llms-using-qlora
[5] QLoRA vs LoRA: Memory-Efficient Fine-Tuning Compared | Inference Systems  
    https://inferensys.com/differences/small-language-models-slms-vs-foundation-models/parameter-efficient-fine-tuning-tools/qlora-vs-lora
[6] LoRA vs QLoRA: Key Differences for LLM Fine-Tuning  
    https://www.gamut.so/blog/lora-vs-qlora
[7] QLoRA Fine-tuning in ML Systems — Complete Guide (2026) | 123ofAI  
    https://123ofai.com/articles/blocks/qlora-fine-tuning
[8] QLoRA Architecture — QLoRA: 4-Bit Quantization for Efficient Fine-Tuning  
    https://mbrenndoerfer.com/writing/qlora-quantized-lora-memory-efficient-fine-tuning/qlora-architecture
[9] Medium  
    https://medium.com/@mangeshjadhav126/lora-vs-qlora-the-smartest-way-to-fine-tune-llms-on-limited-gpu-memory-230085e8f2ca
[10] GPU VRAM Requirements to Fine-Tune LLMs in 2026: Full, LoRA, and QLoRA ...  
    https://www.spheron.network/blog/gpu-vram-requirements-fine-tune-llm-2026/
[11] LoRA vs QLoRA vs Full Fine-Tuning: VRAM by Model Size  
    https://quantacloud.net/guides/lora-qlora-full-fine-tuning-vram
[12] LoRA vs QLoRA vs Full Fine-Tuning: 2026 Benchmarks | Hassan Nazir  
    https://hassannazir.dev/blogs/lora-vs-qlora-vs-full-finetuning-2026
[13] QLoRA vs LoRA: Complete Fine-Tuning Guide for LLMs - gpu.fm  
    https://www.gpu.fm/blog/qlora-vs-lora-fine-tuning-guide
[14] 🔎 LoRA and QLoRA: Efficient Fine-Tuning for Large Language Models | WaterCrawl Blog  
    https://watercrawl.dev/blog/LoRA-and-QLoRA
[15] LoRA vs QLoRA: Fine-Tuning Comparison 2026 | Misar.Blog  
    https://www.misar.blog/@synor/articles/lora-vs-qlora-finetuning
[16] QLoRA vs LoRA (2026): Which Fine-Tuning Method Is Better? - Ertas AI  
    https://www.ertas.ai/compare/qlora-vs-lora
[17] Fine-Tuning Open Source LLMs with LoRA and QLoRA · Dasroot  
    https://dasroot.net/posts/2026/04/fine-tuning-open-source-llms-lora-qlora
[18] [2305.14314] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://arxiv.org/abs/2305.14314
[19] GauravGoyalAI on Instagram: "🔥 LoRA vs QLoRA: Fine-tune LLMs without needing massive GPU memory! Want to fine-tune a 7B or 70B la…"  
    https://www.instagram.com/reel/De5i4jsTpb1
[20] LoRA vs QLoRA vs Full Fine-Tuning: LLM Fine-Tuning Explained  
    https://yashvavaliya.vercel.app/blog/fine-tuning-llms-lora-qlora-explained
[21] LoRA vs. QLoRA  
    http://www.redhat.com/en/topics/ai/lora-vs-qlora
[22] LLM finetuning advice  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/133929/llm-finetuning-advice
[23] Fine-Tuning LLMs with LoRA and QLoRA on Runpod  
    https://www.runpod.io/articles/guides/maximizing-efficiency-fine-tuning-large-language-models-with-lora-and-qlora-on-runpod
[24] LoRA (machine learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LoRA_(machine_learning)
[25] LoRA (machine learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LoRA_(machine_learning)
[26] Fine-Tuning using LoRA and QLoRA - GeeksforGeeks  
    https://www.geeksforgeeks.org/deep-learning/fine-tuning-using-lora-and-qlora/
