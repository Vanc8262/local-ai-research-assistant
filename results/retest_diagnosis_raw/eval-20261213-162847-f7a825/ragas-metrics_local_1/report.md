# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas framework uses a suite of metrics to evaluate both the retrieval and generation stages of a RAG pipeline [4]. These metrics evaluate different dimensions of RAG architectures, such as the ability of the retrieval system to identify relevant and focused context passages, the ability of the LLM to exploit context faithfully, and the quality of the generation itself [4, 5].

**Metrics related to the Retrieval Stage:**
The framework includes retrieval evaluation metrics that score whether the retriever returned the right chunks in the right order, which checks whether the right chunks came back [1]. Specific retrieval evaluation metrics mentioned include:
*   **Context Precision** [1]
*   **Context Recall [3]**
*   **Context Entities Recall** [1]
*   **Noise Sensitivity** [1]
*   **Recall@K and MRR** [8]

**Metrics related to the Generation Stage:**
Generation metrics check whether the answer used the retrieved context well [1]. These metrics assess the quality of the generation and how the LLM exploits the passages [4, 5]. Specific generation metrics include:
*   **Faithfulness:** This is one generation metric that checks whether the LLM exploited passages faithfully [1]. Faithfulness can decompose an answer into atomic statements and verify each against the retrieved context [6].
*   **Answer Relevancy / Response Relevancy:** These metrics are used to check the quality of the generation [1]. One implementation of ResponseRelevancy generates questions from the answer and compares embeddings [6].
*   **Factual Correctness:** This is a metric that checks answers against a reference [1].
*   **Groundedness:** This is listed as a generation metric [1].
*   **Noise Sensitivity:** This is also listed as a generation metric [6].

## Sources

[1] RAG Evaluation Metrics in 2026: Faithfulness & More  
    https://futureagi.com/blog/rag-evaluation-metrics-2025
[2] What Is Ragas?  
    https://futureagi.com/glossary/ragas
[3] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[4] RAGAs: Automated Evaluation of Retrieval Augmented Generation  
    https://doi.org/10.18653/v1/2024.eacl-demo.16
[5] Ragas: Automated Evaluation of Retrieval Augmented Generation  
    http://arxiv.org/abs/2309.15217
[6] tajiaoyezi/ragas-rs  
    https://github.com/tajiaoyezi/ragas-rs
[7] Why do most RAG pipelines fail at multi-step reasoning, even with correct chunk retrieval?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/669049/why-do-most-rag-pipelines-fail-at-multi-step-reasoning-even-with-correct-chunk
[8] RudraMoharana-99/SafeCore-AI  
    https://github.com/RudraMoharana-99/SafeCore-AI
