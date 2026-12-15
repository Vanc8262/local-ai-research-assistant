# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

QLoRA (Quantized Low-Rank Adaptation) reduces memory usage compared to standard LoRA primarily by compressing the frozen base model's weights and metadata, whereas standard LoRA keeps the base model in full precision (such as 16-bit floats) [1], [2].

The specific mechanisms QLoRA uses to achieve this reduced memory footprint include:

* **4-bit NormalFloat (NF4) Quantization:** Standard LoRA operates with a base model in 16-bit precision (FP16 or BFloat16), requiring 16 bits per parameter [1]. QLoRA compresses the frozen base model to 4 bits per parameter using a novel data type called NormalFloat4 (NF4), which is information-theoretically optimal for normally distributed weights [1]. This achieves an approximate 4x memory reduction for the base model weights alone [1], [3]. For example, this reduces a 70B model's base weight memory from roughly 140 GB down to about 35 GB [2].
* **Double Quantization (DQ):** Standard 4-bit quantization requires storing high-precision (typically FP32 or FP16) scaling factors (constants) for blocks of weights to map them back during dequantization, which adds a significant memory overhead [2], [10]. QLoRA introduces "double quantization," which compresses these scaling constants themselves (e.g., quantizing 16-bit or 32-bit scale factors into 8-bit floats with a higher-level super-scale) [2], [3].
* **Paged Optimizers:** While not directly reducing static model size, QLoRA incorporates paged optimizers (utilizing NVIDIA's Unified Memory via the `bitsandbytes` library) to manage transient memory spikes [3], [4]. During training, if long sequences or large batches cause memory spikes that would otherwise trigger out-of-memory (OOM) crashes, the paged optimizer automatically pages optimizer states between the GPU and CPU RAM [3], [5].

Despite these deep compressions to the base model, QLoRA retains full-precision (16-bit) active LoRA adapters that are trained while the base weights remain frozen and dequantized on-the-fly during the forward and backward passes [1], [4], [14].

## Sources

[1] QLoRA vs LoRA: Memory-Efficient Fine-Tuning Compared | Inference Systems  
    https://inferensys.com/differences/small-language-models-slms-vs-foundation-models/parameter-efficient-fine-tuning-tools/qlora-vs-lora
[2] QLoRA: 4-bit Base + Full-Precision Adapters  
    https://ashraf-bhuiyan.com/blog/lora-02-qlora
[3] LoRA vs QLoRA: A Practical Guide to Efficient LLM Fine‑Tuning | martinuke0's Blog  
    https://martinuke0.github.io/posts/2026-01-06-lora-vs-qlora-a-practical-guide-to-efficient-llm-finetuning
[4] QLoRA: 4-Bit NF4, Double Quantization & Paged Optimizers | LLMs Blog  
    https://www.llms.blog/posts/qlora-mathematical-foundations-of-4-bit-normalfloat-quantization-double-quantization-and-paged-optimizers
[5] QLoRA — Knowledge Base  
    https://yobitel.com/knowledge-base/qlora
[6] QLoRA: 4-bit Quantization and LoRA | ShShell.com  
    https://www.shshell.com/blog/fine-tuning-module-9-lesson-3-qlora
[7] QLoRA (Quantized LoRA) — LLM Concepts — Brain Drip  
    https://braindrip.blog/courses/llm-concepts/06-parameter-efficient-fine-tuning/qlora
[8] 4-bit QLoRA: Definition & How It Works for LLM Fine-Tuning | Inference Systems  
    https://inferensys.com/glossary/parameter-efficient-fine-tuning/peft-for-large-language-models/4-bit-qlora
[9] LoRA QLoRA: Fine-Tuning LLMs on Consumer Hardware — Curo  
    https://curohq.com/blogs/lora-qlora-fine-tuning-llms-on-consumer-hardware
[10] QLoRA: Efficient Fine-Tuning of Quantized Language Models - Interactive  
    https://mbrenndoerfer.com/writing/qlora-efficient-finetuning-quantized-language-models
[11] QLoRA: 4-Bit Quantization for Efficient Fine-Tuning - Interactive  
    https://mbrenndoerfer.com/writing/qlora-quantized-lora-memory-efficient-fine-tuning
[12] QLoRA (4-bit LoRA) — Scalata  
    https://scalata.ai/resources/model-training/qlora
[13] QLoRA & DoRA: Quantized & Weight-Decomposed Low-Rank Adaptat  
    https://www.youtube.com/watch?v=lV8tsr-qK1k
[14] QLoRA: Quantized Low-Rank Adaptation for Efficient AI Fine-Tuning | Inference Systems  
    https://inferensys.com/glossary/parameter-efficient-fine-tuning/low-rank-adaptation-lora/qlora
[15] What Is QLoRA? | TrueFoundry  
    https://www.truefoundry.com/glossary/qlora
[16] LoRA vs QLoRA | Which LLM Fine-Tuning Method Should You Choose? | Uplatz  
    https://www.youtube.com/watch?v=7kq_yclzGXk
[17] QLoRA Theory — Belgavi.AI Lab  
    https://aicassindra.com/blogs/transformer_math/tm_qlora_theory.html
[18] QLoRA Deep Dive: Efficient LLM Fine-Tuning with NF4 & Paged Optimizers  
    https://kuriko-iwai.com/qlora-efficient-llm-finetuning-nf4-double-quantization
[19] QLoRA Explained — LLM Quantization | Machinoai  
    https://www.machinoai.in/research/qlora-efficient-finetuning-quantized-llms
[20] QLoRA Explained: NF4 & Double Quantization Foundations | LLMs Blog  
    https://www.llms.blog/posts/normalfloat-nf4-and-double-quantization-the-information-theoretic-foundations-of-qlora
[21] What is QLoRA (quantized low-rank adaptation)?  
    https://glossary.cloud/terms/qlora-quantized-low-rank-adaptation
