# How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

QLoRA reduces memory use compared to LoRA by backpropagating gradients through a frozen, 4-bit quantized pretrained language model into Low Rank Adapters~(LoRA), whereas standard LoRA keeps the frozen weights in 16-bit precision which takes 2 bytes per weight [8]. By using 4-bit NormalFloat (NF4), a new data type that is information theoretically optimal for normally distributed weights, QLoRA stores the model weights using approximately 0.5 bytes each instead of the 2 bytes required for bfloat16 weights used in standard LoRA [8]. This quantization cuts down the model size by 3.76x, allowing the fine-tuning of large models like a 65B parameter model on a single 48GB GPU which would be impossible using regular finetuning due to memory overhead [2]. To further reduce the average memory footprint, QLoRA employs double quantization to reduce the average memory footprint by quantizing the quantization constants [1]. Additionally, QLoRA utilizes paged optimizers to manage memory spikes that occur during the training process [1]. Consequently, QLoRA is slower than LoRA because every layer is dequantized on each step, but it is chosen when GPU memory is the bottleneck rather than computation speed [8]. Even though the forward or backward calculations still require 16-bit precision and activations, gradients, and optimizer states are stored as 16-bit floats, the primary reduction in memory usage comes from storing the frozen base model weights in 4-bit format while only updating the small trainable adapter matrices [6].

## Sources

[1] [2305.14314] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://arxiv.org/abs/2305.14314
[2] QLoRA: Efficient Finetuning of Quantized LLMs - arXiv.org  
    https://arxiv.org/html/2305.14314
[3] QLoRA: Efficient Finetuning of Quantized LLMs  
    https://doi.org/10.52202/075280-0441
[4] QLoRA: Efficient Finetuning of Quantized LLMs - GitHub  
    https://github.com/artidoro/qlora
[5] QLoRA: Efficient Finetuning of Quantized LLMs - arXiv.org  
    https://arxiv.org/html/2305.14314v1
[6] QLoRA and 4-bit Quantization · Chris McCormick  
    https://mccormickml.com/2024/09/14/qlora-and-4bit-quantization/
[7] Mastering QLoRa : A Deep Dive into 4-Bit Quantization and LoRa ...  
    https://manalelaidouni.github.io/4Bit-Quantization-Models-QLoRa.html
[8] Fine-tune Gemma 4 with LoRA and QLoRA  
    https://gemma.ai/tuning/qlora/
[9] Fine-Tuning using LoRA and QLoRA - GeeksforGeeks  
    https://www.geeksforgeeks.org/deep-learning/fine-tuning-using-lora-and-qlora/
[10] LoRA vs. QLoRA  
    http://www.redhat.com/en/topics/ai/lora-vs-qlora
