# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

QLoRA reduces memory use compared with LoRA primarily by quantizing the pre-trained base model weights to 4-bit precision, whereas LoRA operates on full precision weights [1]. By storing values in data types like NF4, which uses about 4.127 bits instead of standard 16 or 32 bits, QLoRA significantly lowers the memory requirement for the frozen base parameters [1]. While LoRA reduces trainable parameters, it still requires loading full-precision model weights into memory, which remains the fundamental bottleneck [2]. In contrast, QLoRA freezes the base model in a compressed 4-bit state while only training small LoRA adapters in higher precision, such as bfloat16 [9].

To further minimize overhead, QLoRA employs double quantization, which quantizes the scaling factors or constants used to map between quantized and full-precision values to lower precisions like 8-bit [2]. Additionally, QLoRA utilizes paged optimizers that store optimizer states efficiently in CPU RAM and swap them into GPU memory only when needed, preventing out-of-memory crashes during training spikes [3].

Although QLoRA achieves superior memory efficiency, it trades off some speed, being potentially 50% to 200% slower than LoRA [1]. The process involves dequantizing the 4-bit frozen weights on-the-fly inside fused CUDA kernels for matrix multiplication, which adds to the step time despite the memory benefits [9]. Consequently, while LoRA prioritizes performance and is faster when sufficient VRAM is available, QLoRA prioritizes memory efficiency to make fine-tuning feasible on hardware with limited resources [14].

## Sources

[1] LoRA QLoRA: Fine-Tuning LLMs on Consumer Hardware — Curo  
    https://curohq.com/blogs/lora-qlora-fine-tuning-llms-on-consumer-hardware
[2] QLoRA: Efficient Fine-Tuning of Quantized Language Models - Interactive  
    https://mbrenndoerfer.com/writing/qlora-efficient-finetuning-quantized-language-models
[3] 🔎 LoRA and QLoRA: Efficient Fine-Tuning for Large Language Models | WaterCrawl Blog  
    https://watercrawl.dev/blog/LoRA-and-QLoRA
[4] LoRA vs QLoRA: A Comprehensive Comparison | by Adarsh Singh Dikhit | Medium  
    https://medium.com/@to.adarshsingh/lora-vs-qlora-a-comprehensive-comparison-ff12117d669b
[5] What Is QLoRA? | TrueFoundry  
    https://www.truefoundry.com/glossary/qlora
[6] LoRA vs QLoRA | Which LLM Fine-Tuning Method Should You Choose? | Uplatz  
    https://www.youtube.com/watch?v=7kq_yclzGXk
[7] LoRA vs QLoRA: A Practical Guide to Efficient LLM Fine‑Tuning | martinuke0's Blog  
    https://martinuke0.github.io/posts/2026-01-06-lora-vs-qlora-a-practical-guide-to-efficient-llm-finetuning
[8] Fine-Tuning Large Language Models (LLMs) Using QLoRA - GeeksforGeeks  
    https://www.geeksforgeeks.org/nlp/fine-tuning-large-language-models-llms-using-qlora
[9] QLoRA — Knowledge Base  
    https://yobitel.com/knowledge-base/qlora
[10] Free LoRA & QLoRA Fine-Tuning Visualizer | Simulations4All  
    https://simulations4all.com/simulations/lora-qlora-fine-tuning-visualizer
[11] Fine-Tuning Open Source LLMs with LoRA and QLoRA · Dasroot  
    https://dasroot.net/posts/2026/04/fine-tuning-open-source-llms-lora-qlora
[12] Quantized LoRA (QLoRA) Explained  
    https://apxml.com/courses/fine-tuning-adapting-large-language-models/chapter-4-parameter-efficient-fine-tuning/qlora-introduction
[13] LoRA & QLoRA: Fine-tuning LLMs on a Budget : Guide  
    https://tensoria.fr/en/blog/lora-qlora-fine-tuning-guide
[14] LoRA QLoRA: Fine-Tuning LLMs on Consumer Hardware — Curo  
    https://curohq.com/blogs/lora-qlora-fine-tuning-llms-on-consumer-hardware
[15] QLoRA Architecture — QLoRA: 4-Bit Quantization for Efficient Fine-Tuning  
    https://mbrenndoerfer.com/writing/qlora-quantized-lora-memory-efficient-fine-tuning/qlora-architecture
[16] QLoRA: 4-Bit Fine-Tuning for Large Models | Ultralytics  
    https://www.ultralytics.com/glossary/qlora
[17] Efficiently Fine-tuning Large Language Models with QLoRA: An Introductory Guide – Data & Design Lab  
    https://www.dndlab.org/2024/10/31/efficiently-fine-tuning-large-language-models-with-qlora-an-introductory-guide
[18] 4-bit QLoRA: Definition & How It Works for LLM Fine-Tuning | Inference Systems  
    https://inferensys.com/glossary/parameter-efficient-fine-tuning/peft-for-large-language-models/4-bit-qlora
[19] QLoRA: Fine-Tuning LLMs on Consumer GPUs with 4-bit Quantization | DevTechTools Blog  
    https://devtechtools.org/zh/blog/qlora-fine-tuning-llms-4-bit-quantization-consumer-gpus
[20] Understanding Low-Rank Adaptation (LoRA): A Revolution in Fine-Tuning Large Language Models  
    https://wadezhu@huggingface.co/blog/Neural-Hacker/lora
[21] QLoRA vs LoRA: Memory-Efficient Fine-Tuning Compared | Inference Systems  
    https://inferensys.com/differences/small-language-models-slms-vs-foundation-models/parameter-efficient-fine-tuning-tools/qlora-vs-lora
[22] Comprehensive Review of Fine-Tuning LLM Libraries and Approaches  
    https://www.deepresearch.wiki/report/comprehensive-review-fine-tuning-llm-libraries-veqgqckgr85lchkua3me3jpu
[23] QLoRA vs LoRA: Memory-Efficient Fine-Tuning Compared | Inference Systems  
    https://inferensys.com/differences/small-language-models-slms-vs-foundation-models/parameter-efficient-fine-tuning-tools/qlora-vs-lora
[24] How Do I Fine-Tune LLMs on a Budget with LoRA and QLoRA?  
    https://www.runpod.io/articles/guides/how-to-fine-tune-large-language-models-on-a-budget
[25] Fine-Tuning LLMs with LoRA and QLoRA on Runpod  
    https://www.runpod.io/articles/guides/maximizing-efficiency-fine-tuning-large-language-models-with-lora-and-qlora-on-runpod
[26] Medium  
    https://medium.com/@mangeshjadhav126/lora-vs-qlora-the-smartest-way-to-fine-tune-llms-on-limited-gpu-memory-230085e8f2ca
[27] Evaluating LoRA, QLoRA, and Full Fine-Tuning on Compact Language Models Under Limited GPU Resources  
    https://www.atlantis-press.com/article/126023308.pdf
[28] GitHub - HarshTomar1234/PyTorch-LoRA-QLoRA: Pure PyTorch implementations of LoRA and QLoRA for memory-efficient fine-tuning of large language models and vision transformers. · GitHub  
    https://github.com/HarshTomar1234/PyTorch-LoRA-QLoRA
