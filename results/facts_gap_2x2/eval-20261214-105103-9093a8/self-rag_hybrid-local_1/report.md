# How does Self-RAG differ from standard retrieval-augmented generation?

* **Retrieval Strategy (On-Demand vs. Indiscriminate):** Standard RAG approaches typically operate in an *ad hoc* or unconditional manner, indiscriminately retrieving and incorporating a fixed number of passages for every query regardless of whether external knowledge is actually necessary or relevant [1], [8]. In contrast, Self-RAG retrieves information *on-demand* [1]. It can dynamically decide when retrieval is required, execute multiple retrievals when needed, or completely skip retrieval if the model's parametric knowledge is sufficient [4], [8].
* **Use of Special "Reflection Tokens":** A core distinguishing feature of Self-RAG is its integration of special tokens called reflection tokens during the generation process [1]. These tokens allow the model to critique and evaluate its own behavior and outputs at a fine-grained level [4]. For example, the model predicts tokens to assess whether a retrieved passage is relevant, whether the generated text is supported by the evidence, and how useful the final output is [6].
* **Inference-Phase Controllability:** Because Self-RAG generates reflection tokens as an integral part of its output, the language model becomes controllable during the inference phase [1], [4]. This enables users or the system to tailor the model's behavior and generation path to diverse task requirements or preferences using specialized decoding strategies (such as segment-wise beam search) [4].
* **Self-Critique and Factuality Performance:** While standard RAG can reduce factual inaccuracies compared to relying solely on parametric memory, it can still introduce unhelpful responses due to poor passage incorporation [1]. Self-RAG addresses this by training the language model to not only generate text but also critique itself and validate evidence [1][8]. Consequently, Self-RAG yields higher faithfulness scores and improved citation accuracy—particularly in open-domain QA, reasoning, fact verification, and long-form generation tasks—though this enhanced critique mechanism can come at the cost of increased latency [1], [8].

## Sources

[1] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection  
    https://huggingface.co/papers/2310.11511
[2] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection  
    http://arxiv.org/abs/2310.11511v1
[3] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/25f7be9694d7b32d5cc670927b8091e1-Abstract-Conference.html
[4] anikch/self_RAG  
    https://github.com/anikch/self_RAG
[5] AfreenAhmed405/Hybrid-SelfRAG  
    https://github.com/AfreenAhmed405/Hybrid-SelfRAG
[6] youyou354/19_SelfRag  
    https://github.com/youyou354/19_SelfRag
[7] Divyanshrana01/Self-RAG-Pipeline  
    https://github.com/Divyanshrana01/Self-RAG-Pipeline
[8] Design and Evaluation of Agentic RAG Systems: Native, Self-RAG, and Adaptive RAG  
    https://doi.org/10.1109/icc-cns70518.2026.11606102
[9] Replace, Don't Expand: Mitigating Context Dilution in Multi-Hop RAG via Fixed-Budget Evidence Assembly  
    https://huggingface.co/papers/2512.10787
