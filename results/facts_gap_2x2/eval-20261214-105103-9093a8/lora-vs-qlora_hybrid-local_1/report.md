# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

While standard LoRA typically requires loading the base model in 16-bit precision (such as FP16 or BF16) [1], QLoRA (Quantized Low-Rank Adaptation) builds upon LoRA by introducing specific memory-saving mechanisms that reduce VRAM requirements by over 95% compared to full fine-tuning [1]. This allows massive models (such as 65B or 70B parameter models) to be fine-tuned on consumer-grade or single-unit GPUs [1, 3].

QLoRA achieves this reduced memory footprint compared to standard LoRA through three core technical innovations:

1. **4-bit NormalFloat (NF4) Quantization:**
   Unlike standard fixed-width 4-bit integer (INT4) quantization, QLoRA compresses the pretrained base model weights into a 4-bit NormalFloat (NF4) data type [1, 3]. NF4 is information-theoretically optimal for weights that follow a normal distribution because it assigns more quantization "notches" to high-density regions around zero using a non-linear look-up table [3]. Importantly, while the base model weights are stored in 4-bit to save memory, they are de-quantized into a higher precision data type (such as bf16) during the forward and backward passes when computing gradients that backpropagate into the Low-Rank Adapters [3, 5].

2. **Double Quantization (DQ):**
   QLoRA introduces double quantization to further compress the memory footprint by quantizing the quantization constants themselves (the rescaling constants used when mapping parameters into specific ranges) [1, 3, 5]. This technique saves an average of about 0.37 bits per parameter, which accumulates into significant memory savings for large models [5].

3. **Paged Optimizers:**
   To handle memory spikes during training that would otherwise cause Out-of-Memory (OOM) errors, QLoRA utilizes paged optimizers [1, 3]. These optimizers leverage CPU RAM as a temporary buffer to offload data during peak VRAM usage [1].

## Sources

[1] QLoRA Deep Dive: Efficient LLM Fine-Tuning with NF4 & Paged ...  
    https://kuriko-iwai.com/research/qlora-efficient-llm-finetuning-nf4-double-quantization
[2] LoRA vs. QLoRA - Red Hat  
    https://www.redhat.com/en/topics/ai/lora-vs-qlora
[3] QLoRA: Efficient Finetuning of Quantized LLMs  
    http://arxiv.org/abs/2305.14314v1
[4] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://doi.org/10.52202/075280-0441
[5] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://huggingface.co/papers/2305.14314
[6] ESMBind and QBind: LoRA, QLoRA, and ESM-2 for Predicting Binding Sites and Post Translational Modification  
    https://doi.org/10.1101/2023.11.13.566930
[7] Efficient Domain Adaptation of Open Language Models for Enterprise Analytics Agents Using LoRA and QLoRA  
    https://doi.org/10.5281/zenodo.22117132
[8] LoRA (machine learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LoRA_(machine_learning)
