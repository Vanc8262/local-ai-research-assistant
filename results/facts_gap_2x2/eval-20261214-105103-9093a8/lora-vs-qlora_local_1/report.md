# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

QLoRA reduces memory use compared with LoRA by freezing a pretrained language model that has been converted to 4-bit quantization before fine-tuning begins [1]. By using this quantized base model, QLoRA allows the fine-tuning of a 65B parameter model on a single 48GB GPU, a task described as infeasible for regular fine-tuning [1]. Full fine-tuning of a similar 70B model without PEFT requires roughly four times the VRAM needed for QLoRA [3]. Specifically, full fine-tuning multiplies VRAM requirements by roughly four times because memory is needed for optimizer states, which keep two extra copies of the weights, and for gradients [3]. In contrast, QLoRA (which uses 4-bit quantization plus LoRA adapters) can fine-tune a 70B model on a single 96GB GPU [3]. To achieve further memory savings, QLoRA introduces 4-bit NormalFloat (NF4), a new data type that is information theoretically optimal for normally distributed weights [1]. It also employs double quantization to reduce the average memory footprint by quantizing the quantization constants [1]. Additionally, QLoRA utilizes paged optimizers to manage memory spikes during training [1]. While standard LoRA reduces trainable parameters by approximately 10,000 times compared to full weight matrices, QLoRA adds the layer of 4-bit quantization to the base model to drastically cut the initial memory footprint required for the main weights [1][8].

## Sources

[1] QLoRA: Efficient Finetuning of Quantized LLMs  
    http://arxiv.org/abs/2305.14314v1
[2] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://doi.org/10.52202/075280-0441
[3] Hugging Face Hardware Requirements & GPU Guide - VRLA Tech  
    https://vrlatech.com/vrla-tech-workstations/hugging-face/?srsltid=AY6E961dD_a-iUUudLSeh4sbiN-WuCwTCS4PCMJKQEADecLLPpsNk8J8
[4] Profiling LoRA/QLoRA Fine-Tuning Efficiency on Consumer GPUs: An RTX 4060 Case Study  
    https://huggingface.co/papers/2509.12229
[5] Profiling LoRA/QLoRA Fine-Tuning Efficiency on Consumer GPUs: An RTX 4060 Case Study  
    http://arxiv.org/abs/2509.12229v1
[6] Run Big LLMs on Small GPUs: A Hands-On Guide to 4-bit ...  
    https://alain-airom.medium.com/run-big-llms-on-small-gpus-a-hands-on-guide-to-4-bit-quantization-and-qlora-40e9e2c95054
[7] QA-LoRA: Quantization-Aware Low-Rank Adaptation of Large Language Models  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/e6c2e85db1f1039177c4495ccd399ac4-Abstract-Conference.html
[8] LoRA (machine learning)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LoRA_(machine_learning)
