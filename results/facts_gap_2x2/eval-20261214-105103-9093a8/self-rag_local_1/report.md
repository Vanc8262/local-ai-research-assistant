# How does Self-RAG differ from standard retrieval-augmented generation?

Standard Retrieval-Augmented Generation (RAG) is described as an *ad hoc* approach that augments large language models with the retrieval of relevant knowledge to decrease factual inaccuracies stemming from sole reliance on parametric knowledge [1]. However, standard RAG often involves indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary or if the passages are relevant [1]. This indiscriminate process can diminish the versatility of the large language model or lead to unhelpful response generation [1]. Additionally, traditional RAG systems are noted to rely on generally pre-trained LLMs and retrievers which often fall short in specialized domains and applications [8]. Traditional RAG systems are also constrained by static workflows and lack the adaptability required for multi-step reasoning and complex task management [14]. In many medical applications, the predominantly single-round, static retrieval paradigm of RAG misaligns with the multi-stage process of clinical reasoning [4]. Furthermore, traditional RAG methods are limited by their reliance on a fixed number of retrieved documents, often leading to incomplete or noisy information [3]. Existing RAG systems relying on simplistic single-pass pipelines also fall short on complex, multi-hop queries requiring multi-step reasoning and evidence aggregation [6]. Standard cross-encoders used in some retrieval architectures may demote unstated second-hop passages [7]. Finally, existing MIA methods targeting RAG systems predominantly focus on the textual modality while the visual modality remains relatively underexplored [13].

Self-RAG differs from this standard approach by introducing a framework that enhances an LM's quality and factuality through retrieval and self-reflection [1]. Unlike standard RAG which uses a fixed number of passages, Self-RAG trains a single arbitrary LM that adaptively retrieves passages on-demand [1]. It utilizes special tokens called reflection tokens to generate and reflect on retrieved passages and its own generations [1]. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements [1]. Experiments show that Self-RAG significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks including Open-domain QA, reasoning, and fact verification [1]. Specifically, Self-RAG shows significant gains in improving factuality and citation accuracy for long-form generations relative to ChatGPT and retrieval-augmented Llama2-chat [1]. Researchers made LMs learn to notice their own mistakes and retrieve knowledge to correct themselves within this framework [1]. Early results show improvements in factual accuracy using this method [2]. By adapting retrieval and reflection, Self-RAG addresses the issue where indiscriminate retrieval diminishes LM versatility found in standard approaches [1].

## Sources

[1] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection  
    https://huggingface.co/papers/2310.11511
[2] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection  
    http://arxiv.org/abs/2310.11511v1
[3] SAM-RAG: An Self-adaptive Framework for Multimodal Retrieval-Augmented Generation  
    https://doi.org/10.1109/ijcnn64981.2025.11227819
[4] SEMA-RAG: A Self-Evolving Multi-Agent Retrieval-Augmented Generation Framework for Medical Reasoning  
    http://arxiv.org/abs/2605.17101v3
[5] Modular RAG: Transforming RAG Systems into LEGO-like Reconfigurable Frameworks  
    https://doi.org/10.1145/3837856
[6] FARSIQA: Faithful and Advanced RAG System for Islamic Question Answering  
    http://arxiv.org/abs/2510.25621v1
[7] Ontology-RAG: Zero-LLM-Index Subject-Document Ontologies and Receiver-Typed VirtualSet Traversal for Multi-Hop Reasoning  
    http://arxiv.org/abs/2612.05414v1
[8] RAG-Studio: Towards In-Domain Adaptation of Retrieval Augmented Generation Through Self-Alignment  
    https://doi.org/10.18653/v1/2024.findings-emnlp.41
[9] Speculative RAG: Enhancing Retrieval Augmented Generation through Drafting  
    https://huggingface.co/papers/2407.08223
[10] Online-Optimized RAG for Tool Use and Function Calling  
    http://arxiv.org/abs/2509.20415v2
[11] OA-RAG: Ontology-based Agentic RAG for Faithful LLM Reasoning  
    https://arxiv.org/abs/2610.36335
[12] Ontology-RAG: Zero-LLM-Index Subject-Document Ontologies and Receiver-Typed VirtualSet Traversal for Multi-Hop Reasoning  
    https://huggingface.co/papers/2612.05414
[13] MrM: Black-Box Membership Inference Attacks against Multimodal RAG Systems  
    http://arxiv.org/abs/2506.07399v1
[14] Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG  
    http://arxiv.org/abs/2501.09136
