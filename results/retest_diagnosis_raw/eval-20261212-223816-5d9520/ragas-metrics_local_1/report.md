# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas framework is a suite of metrics designed for the reference-free evaluation of Retrieval Augmented Generation (RAG) pipelines [4], [5]. It implements four core RAG metrics [1], [2], [3].

The core metrics used by the Ragas framework are context precision, context recall, answer faithfulness, and answer relevancy [8].

These metrics evaluate several dimensions of RAG architectures [4], [5]:
*   The ability of the retrieval system to identify relevant and focused context passages [4], [5].
*   The ability of the LLM to exploit context passages in a faithful way [4], [5].
*   The quality of the generation itself [4], [5].

Specific metrics mentioned include:
*   Faithfulness [1]
*   Answer relevancy [1], [8]
*   Context precision and context recall [8]

It is noted that standard RAG metrics penalize correct refusals [1].

## Sources

[1] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[2] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[3] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[4] RAGAs: Automated Evaluation of Retrieval Augmented Generation  
    https://doi.org/10.18653/v1/2024.eacl-demo.16
[5] Ragas: Automated Evaluation of Retrieval Augmented Generation  
    http://arxiv.org/abs/2309.15217
[6] kai2055/incident-postmortem-assistant  
    https://github.com/kai2055/incident-postmortem-assistant
[7] kai2055/incident-postmortem-assistant  
    https://github.com/kai2055/incident-postmortem-assistant
[8] Optimizing RAG Pipelines for Arabic: A Systematic Analysis of Core Components  
    http://arxiv.org/abs/2506.06339
