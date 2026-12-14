# Which core metrics does the Ragas framework use to evaluate a RAG pipeline, and what does each one check?

The Ragas framework uses four fundamental "load-bearing" core metrics to evaluate a RAG pipeline [1, 7], which collectively separate the evaluation of retrieval quality and generation quality [8, 11].

The four core metrics and what each one checks are:

1. **Faithfulness**
   * **What it checks:** Measures whether the generated answer is factually consistent and grounded entirely in the retrieved context, without introducing outside information or hallucinations [1, 4, 6].
   * **How it is evaluated:** An LLM judge breaks the generated answer down into individual claims or statements and checks whether each claim can be inferred from the retrieved context [2, 7, 10]. The score is calculated as the number of supported claims divided by the total number of claims made [2, 10].

2. **Answer Relevancy (or Response Relevancy)**
   * **What it checks:** Evaluates whether the generated response directly addresses the user's input question and stays on-topic [1, 4, 6].
   * **How it is evaluated:** It assesses the prompt and output format—often computed using embeddings and cosine similarity—to determine if the response answers what was actually asked without introducing redundant or irrelevant details [7].

3. **Context Precision**
   * **What it checks:** Evaluates whether the most relevant retrieved chunks are ranked near the top of the results rather than being buried among irrelevant or noisy context [1, 3, 8].
   * **How it is evaluated:** An LLM judge determines the usefulness or relevance of each retrieved context (often against a reference answer), yielding higher scores when useful contexts are positioned at the beginning of the retrieval list (mean precision@k) [3, 10].

4. **Context Recall**
   * **What it checks:** Measures the completeness of the retrieval step to see if the system found all the necessary information required to answer the question fully [1, 4, 8].
   * **How it is evaluated:** It splits a ground-truth reference answer into individual claims and checks whether each necessary fact is present in the retrieved context, acting as a "did we miss anything?" check [3, 10]. Because it measures coverage against what *should* have been found, this metric strictly requires a reference/ground-truth answer [1, 3, 10].

## Sources

[1] How to Evaluate a RAG Pipeline: RAGAS, RAG Triad & Production Checklist  
    https://mljourney.com/how-to-evaluate-a-rag-pipeline-ragas-the-rag-triad-and-a-production-checklist
[2] Ragas Explained: What It Measures and What It Assumes  
    https://ragexplainedbetter.com/evaluation/ragas
[3] RAG Evaluation Framework — Measuring Performance with RAGAS | Nodelog  
    https://www.thivelab.com/en/blog/rag-series-04-ragas-evaluation
[4] RAGAS Metrics - Obstetrics RAG Benchmark  
    https://www.mintlify.com/JhonHander/obstetrics-rag-benchmark/evaluation/ragas-metrics
[5] RAG Evaluation: Ragas Framework and Metrics — AI Engineering Core — RecallStack  
    https://recallstack.vercel.app/learning/ai-engineering/ai-engineering-core/rag-evaluation-ragas-metrics-triad
[6] Part 2: Basic Evaluation Workflow with Ragas | TheDataGuy  
    https://thedataguy.pro/blog/2025/04/basic-evaluation-workflow-with-ragas
[7] RAGAS: Automated RAG Evaluation (Metrics, Reference-Free Scoring, 2026)  
    https://benchmarkingagents.com/ragas
[8] What is RAGAS (Retrieval-Augmented Generation Assessment System)? Complete RAG Evaluation Framework Guide  
    https://www.articsledge.com/post/retrieval-augmented-generation-assessment-system-ragas
[9] Understanding RAGAS: A Comprehensive Framework for RAG System Evaluation - DEV Community  
    https://dev.to/angu10/understanding-ragas-a-comprehensive-framework-for-rag-system-evaluation-447n
[10] RAGAS Tutorial: Evaluate RAG With Faithfulness, Precision, Recall  
    https://thegenaimagazine.com/rag-evaluation-with-ragas-tutorial-faithfulness-context-precision-recall
[11] RAGAS - An evaluation framework for RAG Systems  
    https://www.linkedin.com/pulse/ragas-evaluation-framework-rag-systems-suhas-shirbavikar-hctsf
