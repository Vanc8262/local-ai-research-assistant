# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas (Retrieval Augmented Generation Assessment) framework evaluates a RAG pipeline using four primary core metrics, dividing them between the generation side and the retrieval side [1, 6, 14].

### 1. Faithfulness
* **What it checks:** Measures the factual grounding and consistency of the generated answer against the retrieved context [2, 11]. It detects hallucinations by verifying whether all claims made in the answer can be inferred from or are supported by the provided context [1, 2, 9].
* **Mechanism:** An LLM breaks down the generated answer into individual atomic statements and judges whether each statement is entailed by the retrieved context [2, 5]. The score is calculated as the ratio of supported claims to the total number of claims made [5, 10].

### 2. Answer Relevancy (or Response Relevancy)
* **What it checks:** Evaluates how well the generated answer addresses the user's original query or prompt intent, ensuring the response remains on-topic and to the point [1, 3, 11, 13].
* **Interpretation:** A low score indicates that the output is incomplete, contains redundant information, is off-topic, or is unfocused [9, 15].

### 3. Context Precision
* **What it checks:** Evaluates the quality and precision of the retrieval component [3, 8]. Specifically, it measures whether the most useful and relevant chunks are ranked near the top of the retrieved results, helping to identify retrieval noise and irrelevant content [1, 3, 9, 11].
* **Mechanism:** An LLM-as-judge assesses each retrieved chunk against the query or reference answer to determine its relevance, with higher scores given when useful contexts are prioritized at higher ranks [4, 9, 10].

### 4. Context Recall
* **What it checks:** Measures whether the retrieval system successfully fetched *all* the necessary information and documents required to answer the query completely (comparing retrieval against a reference/ground-truth answer) [1, 3, 5, 11].
* **Mechanism:** The reference answer is decomposed into atomic claims, and the framework checks how many of those required points are present within the retrieved context [4, 5, 10]. A low score indicates that critical documents or information were missed [3, 10, 15].

## Sources

[1] How to Evaluate a RAG Pipeline: RAGAS, RAG Triad & Production Checklist  
    https://mljourney.com/how-to-evaluate-a-rag-pipeline-ragas-the-rag-triad-and-a-production-checklist
[2] RAGAS (RAG Assessment) - Definition & Framework | Inference Systems  
    https://inferensys.com/glossary/evaluation-driven-development/model-benchmarking-suites/ragas-rag-assessment
[3] RAG Evaluation Framework — Measuring Performance with RAGAS | Nodelog  
    https://www.thivelab.com/en/blog/rag-series-04-ragas-evaluation
[4] RAG Evaluation Framework — Measuring Performance with RAGAS | Nodelog  
    https://www.thivelab.com/en/blog/rag-series-04-ragas-evaluation
[5] RAGAS Tutorial: Evaluate RAG With Faithfulness, Precision, Recall  
    https://thegenaimagazine.com/rag-evaluation-with-ragas-tutorial-faithfulness-context-precision-recall
[6] RAGAS: Automated RAG Evaluation (Metrics, Reference-Free Scoring, 2026)  
    https://benchmarkingagents.com/ragas
[7] Ragas RAG Evaluation Metrics Complete Guide 2026 | QASkills.sh  
    https://qaskills.sh/blog/ragas-rag-evaluation-metrics-complete-guide
[8] Ragas RAG Evaluation Framework | Engineering Playbook  
    https://devfloor9.github.io/engineering-playbook/docs/agentic-ai-platform/operations-mlops/governance/ragas-evaluation
[9] RAG Evaluation and ragas – mainri  
    https://mainri.ca/2026/07/16/rag-evaluation-and-ragas
[10] RAGAS and G-Eval: Building an Enterprise-Grade RAG Evaluation System with Multi-Agent LangGraph  
    https://www.c-sharpcorner.com/article/ragas-and-g-eval-building-an-enterprise-grade-rag-evaluation-system-with-multi-agent-langgraph
[11] RAGAS: A Comprehensive Framework for RAG Evaluation and Synthetic Data Generation · GitHub  
    https://gist.github.com/donbr/1a1281f647419aaacb8673223b69569c
[12] RAGAS: Framework for Evaluating RAG Pipelines | Inference Systems  
    https://inferensys.com/glossary/retrieval-augmented-generation-architectures/retrieval-evaluation-metrics/ragas
[13] Ragas: RAG Evaluation Framework | LeadAI Review | AI Dev Setup  
    https://aidevsetup.com/context/ragas
[14] Evaluating RAG pipelines with Ragas + LangSmith  
    https://blog.langchain.com/evaluating-rag-pipelines-with-ragas-langsmith
[15] RAGAS: Evaluating RAG Pipelines | QABattle  
    https://www.qabattle.com/blog/ragas-rag-evaluation
[16] Ragas tool check: evaluation for RAG and AI agents | Cyber Ivy  
    https://cyber-ivy.com/en/articles/ragas-llm-evaluation-tool-check-2026-07
