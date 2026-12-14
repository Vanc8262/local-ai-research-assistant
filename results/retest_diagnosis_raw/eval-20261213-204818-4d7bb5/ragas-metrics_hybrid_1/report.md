# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas framework evaluates a Retrieval-Augmented Generation (RAG) pipeline by focusing on four primary, load-bearing metrics divided across the generation and retrieval layers [1, 8, 16].

Each core metric checks a specific aspect of pipeline performance:

1. **Faithfulness (Generation Layer)**
   * **What it checks:** It assesses whether the generated answer is factually grounded in the retrieved context, effectively measuring for hallucinations [2, 15, 16].
   * **How it works:** An LLM judge breaks the generated answer down into individual atomic claims and checks whether each claim can be inferred from or is supported by the retrieved context [3, 9]. The resulting score is the fraction of supported claims out of the total claims made [3, 9].

2. **Answer Relevancy / Response Relevancy (Generation Layer)**
   * **What it checks:** It evaluates whether the generated answer directly addresses the user's prompt or question intent, penalizing off-topic, evasive, incomplete, or redundant responses [2, 10, 15].
   * **How it works:** It measures how pertinent the response is to the given input [2]. For instance, some methods evaluate this by checking the mean cosine similarity between the original user input and a set of artificial questions reverse-generated from the response [17].

3. **Context Precision (Retrieval Layer)**
   * **What it checks:** It evaluates the signal-to-noise ratio of the retrieval pipeline by assessing whether the most useful and relevant chunks are ranked near the top (i.e., high ranking quality with minimal noise near the top) [1, 10, 11].
   * **How it works:** Each retrieved context is judged for its usefulness or relevance to the question (often evaluated against a reference answer or via the generated response), and higher scores are awarded when relevant items are prioritized at higher ranks [1, 3, 11].

4. **Context Recall (Retrieval Layer)**
   * **What it checks:** It determines whether the retrieval component successfully fetched all the necessary information and documents required to answer the question, thereby identifying retrieval gaps [3, 10, 15].
   * **How it works:** Because it measures whether anything was missed, it requires a ground-truth reference answer [1]. The reference answer is split into individual claims, and each claim is checked against the retrieved context to see how much of the reference is covered [1, 3].

## Sources

[1] RAG Evaluation Framework — Measuring Performance with RAGAS | Nodelog  
    https://www.thivelab.com/en/blog/rag-series-04-ragas-evaluation
[2] RAG Evaluation and ragas – mainri  
    https://mainri.ca/2026/07/16/rag-evaluation-and-ragas
[3] RAGAS Tutorial: Evaluate RAG With Faithfulness, Precision, Recall  
    https://thegenaimagazine.com/rag-evaluation-with-ragas-tutorial-faithfulness-context-precision-recall
[4] Ragas RAG Evaluation Framework | Engineering Playbook  
    https://devfloor9.github.io/engineering-playbook/docs/agentic-ai-platform/operations-mlops/governance/ragas-evaluation
[5] RAG Evaluation Frameworks: Ragas and Alternatives  
    https://jacar.es/en/retrieval-evaluation-frameworks-ragas-and-similar
[6] Ragas: RAG Evaluation Framework | LeadAI Review | AI Dev Setup  
    https://leadai.dev/context/ragas
[7] How to Evaluate a RAG Pipeline: RAGAS, RAG Triad & Production Checklist  
    https://mljourney.com/how-to-evaluate-a-rag-pipeline-ragas-the-rag-triad-and-a-production-checklist
[8] RAGAS: Automated RAG Evaluation (Metrics, Reference-Free Scoring, 2026)  
    https://benchmarkingagents.com/ragas
[9] Ragas RAG Evaluation Metrics Complete Guide 2026 | QASkills.sh  
    https://qaskills.sh/blog/ragas-rag-evaluation-metrics-complete-guide
[10] DeepEval vs Ragas: LLM and RAG Evaluation Compared (2026) | QASkills.sh  
    https://qaskills.sh/blog/deepeval-vs-ragas-llm-evaluation-2026
[11] RAGAS: Framework for Reference-Free RAG Evaluation | Inference Systems  
    https://inferensys.com/glossary/evaluation-driven-development/rag-evaluation-metrics/ragas
[12] The RAG Evaluation Framework You Need | FACTA  
    https://facta.dev/blog/understanding-rag-part-iv-ragas-other-evaluation-frameworks-machinelearningmaste
[13] RAGAS: Evaluating RAG Pipelines | QABattle  
    https://www.qabattle.com/blog/ragas-rag-evaluation
[14] Ragas tool check: evaluation for RAG and AI agents | Cyber Ivy  
    https://cyber-ivy.com/en/articles/ragas-llm-evaluation-tool-check-2026-07
[15] RAGAS, TruLens, DeepEval: LLM Evaluation Frameworks (2026)  
    https://atlan.com/know/llm-evaluation-frameworks-compared
[16] What Is Ragas? Free RAG Evaluation Explained (2026)  
    https://aitestingguide.com/what-is-ragas
[17] Ragas Explained: What It Measures and What It Assumes  
    https://ragexplainedbetter.com/evaluation/ragas
[18] RAGAS Eval Framework: Custom Metrics for Grounded Generation 2026 — johal.in  
    https://johal.in/ragas-eval-framework-custom-metrics-for-grounded-generation-2026
[19] DeepEval vs Ragas in 2026 — Best RAG Evaluation Framework Compared | QASkills.sh  
    https://qaskills.sh/blog/deepeval-vs-ragas-rag-evaluation-2026
[20] RAG Evaluation Architecture: Faithfulness, Context Precision, and RAGAS-Style Metrics (2026) - IoT Digital Twin PLM  
    https://iotdigitaltwinplm.com/rag-evaluation-metrics-ragas-faithfulness-architecture-2026
[21] RAG Evaluation: Metrics, Tools, and the Context Gap (2026)  
    https://atlan.com/know/how-to-evaluate-rag-systems-explained
[22] Ragas Evaluation: The Complete RAG Metrics Tutorial (2026) | QASkills.sh  
    https://qaskills.sh/blog/ragas-llm-evaluation-guide
[23] LLM Evaluation Metrics Frameworks 2026  
    https://www.ainomam.com/post/llm-evaluation-metrics-frameworks-2026-7-best-tools-compared-20260723
[24] What Is Ragas? Free RAG Evaluation Explained (2026)  
    https://aitestingguide.com/what-is-ragas
[28] What is RAGAS?  
    https://www.deepchecks.com/glossary/ragas
