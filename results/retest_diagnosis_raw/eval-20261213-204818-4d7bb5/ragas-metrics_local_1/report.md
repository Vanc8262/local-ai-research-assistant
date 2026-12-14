# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas framework implements four core metrics to evaluate a RAG pipeline [1]. These metrics assess three specific dimensions: the ability of the retrieval system to identify relevant and focused context passages [3]. The dimension checks the ability of the LLM to exploit such passages faithfully [3]. The third dimension evaluates the quality of the generation itself [3]. The framework allows for reference-free evaluation, meaning it does not rely on ground truth human annotations for these checks [3]. One of the metrics, Faithfulness, specifically checks if the generated answer makes factual claims supported by the retrieved context, scoring cases like "I don't know" as correct because they make no factual claims to check [1]. A third metric, Context precision, evaluates how well the retrieved context matches the needs of the answer [2].

## Sources

[1] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[2] Ucaybas/rag-eval-starter  
    https://github.com/Ucaybas/rag-eval-starter
[3] RAGAs: Automated Evaluation of Retrieval Augmented Generation  
    https://doi.org/10.18653/v1/2024.eacl-demo.16
[4] Ragas: Automated Evaluation of Retrieval Augmented Generation  
    http://arxiv.org/abs/2309.15217
[5] kai2055/incident-postmortem-assistant  
    https://github.com/kai2055/incident-postmortem-assistant
[6] Big Mama Rag  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Big_Mama_Rag
[7] Is Agentic RAG worth it? An experimental comparison of RAG approaches  
    https://doi.org/10.18653/v1/2026.acl-industry.5
[8] Shwethamohan08/ai-engineering-assistant  
    https://github.com/Shwethamohan08/ai-engineering-assistant
