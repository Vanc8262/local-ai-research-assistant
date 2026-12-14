# What is BM25, and what do its k1 and b parameters control?

BM25 is an improved ranking function that refines the classic TF-IDF approach by introducing non-linear term frequency saturation and document length normalization [13]. It operates within the Probabilistic Relevance Framework and relies on a sparse retrieval model using an inverted index for efficient lexical matching [12]. The algorithm's core parameters are `k1` and `b`, which allow engineers to tune the impact of term frequency saturation and length normalization, respectively [12].

The **k1** parameter controls term-frequency saturation [1]. Specifically, it sets the saturation point so that a term's contribution cannot exceed a certain limit however often it repeats [1]. This parameter determines how quickly the score plateaus as term frequency increases [15]. A low `k1` (close to 0) means the score flattens almost immediately, making it barely matter whether a term appears once or ten times [4]. Conversely, a high `k1` lets additional occurrences keep contributing meaningfully for longer [4]. At `k1 = 0`, term frequency is ignored entirely and only the rarity of terms (IDF) matters [4]. Standard defaults for `k1` typically range from 1.2 to 2.0, with 1.2 being the most cited single value [2].

The **b** parameter controls document-length normalization [1]. It dictates how much document length affects scoring on a scale from 0 to 1 [4]. A value of `b = 1` fully normalizes by document length, assuming higher term counts in longer documents are just a side effect of length [4]. A value of `b = 0` switches length normalization off completely, ignoring document length entirely [1]. Higher values of `b` penalize longer documents more heavily, while lower values reduce this penalty [3]. When `b` is set to 0, long documents have an unfair advantage because their higher term counts are not adjusted [6]. Default values for `b` are commonly set to 0.75 in engines like Lucene and Elasticsearch [1].

Together, these two parameters define the non-linear response surface of the saturation function, making BM25 highly adaptable to different retrieval tasks [6]. They govern the behavior of the model such that terms appearing very frequently in a single document contribute diminishing returns to the score, and the length of a document is factored in to prevent bias towards longer texts [13]. Domain-specific tuning without retraining allows optimization via grid search against relevance judgments on a development set [3].

## Sources

[1] What Is BM25? — AgentsCamp  
    https://agentscamp.com/glossary/bm25
[2] BM25 | GEO Glossary  
    https://aisearchglossary.com/terms/bm25
[3] What is BM25? The Standard Sparse Retrieval Function | Inference Systems  
    https://inferensys.com/glossary/answer-engine-architecture/re-ranking-and-scoring-models/bm25
[4] What Is BM25? How the Best Matching Algorithm Works - ScienceInsights  
    https://scienceinsights.org/what-is-bm25-how-the-best-matching-algorithm-works
[5] Medium  
    https://arshad404.medium.com/what-is-bm25-the-ranking-formula-behind-search-engines-c9c79c0a0dbd?source=rss------ai-5
[6] What is the b Parameter in BM25? | Glossary | Inference Systems  
    https://inferensys.com/glossary/semantic-search-and-entity-recognition/bm25-algorithm/b-parameter
[7] LlamaIndex BM25 Tuning for Better RAG Retrieval  
    https://www.weblineglobal.com/blog/llamaindex-bm25-tuning-rag-retrieval
[8] BM25 Made Easy: Visualizing the Core of Modern Search - ML Digest  
    https://ml-digest.com/bm25
[9] BM25 formula: k1 and b parameters | Hybrid Search Advanced Course | The Neural Base  
    https://theneuralbase.com/hybrid-search/learn/advanced/bm25-formula-k1-and-b-parameters
[10] BM25 Okapi Ranking Calculator | MetricGate  
    https://metricgate.com/docs/bm25-okapi-ranking
[11] BM25 in ML Systems — Complete Guide (2026) | 123ofAI  
    https://123ofai.com/articles/blocks/bm25
[12] What is BM25? The Okapi Ranking Algorithm Explained | Inference Systems  
    https://inferensys.com/glossary/semantic-search-and-entity-recognition/bm25-algorithm/bm25-okapi-bm25
[13] BM25: Definition & Use in AI Search & RAG | Inference Systems  
    https://inferensys.com/glossary/retrieval-augmented-generation-architectures/retrieval-evaluation-metrics/bm25
[14] BM25とは？読み方・計算式とk1・bの意味、Python実装（rank_bm25・bm25s）  
    https://www.issoh.co.jp/tech/details/4388
[15] BM25: The Ranking Function Behind Most Search Engines  
    https://www.ml4devs.com/what-is/bm25
[16] How BM25 Improves TF-IDF with Saturation and Length Normalization | Ranking Algorithms (TF-IDF, BM25) - System Overflow  
    https://www.systemoverflow.com/learn/search-ranking/ranking-algorithms/how-bm25-improves-tf-idf-with-saturation-and-length-normalization
[17] BM25: Probabilistic Ranking Function for Search | Inference Systems  
    https://inferensys.com/glossary/retrieval-augmented-generation-architectures/query-understanding-engines/bm25
[18] BM25 Ranking Function Overview  
    https://www.emergentmind.com/topics/bm25-ranking-function
[19] https://learncodecamp.net/bm-25/  
    https://learncodecamp.net/bm-25
[20] BM25 | AIWiki Malaysia  
    https://aiwiki.com.my/wiki/bm25
[21] What Is BM25 | Arize AI  
    https://arize.com/glossary/bm25
[22] BM25 Ranking Function | Skills | Asgard AI  
    https://www.asgard-ai.com/ecosystem/skills/skill-algo-ecom-bm25
[23] Deep Dive into BM25+: Tuning Parameters for Large‑Scale Enterprise Search | martinuke0's Blog  
    https://martinuke0.github.io/posts/2026-10-01-deep-dive-into-bm25-tuning-parameters-for-largescale-enterprise-search
[26] What is BM25? Meaning, Architecture, Examples, Use Cases, and How to Measure It (2026 Guide) – DataOps School  
    https://dataopsschool.com/blog/bm25
[27] What is BM25? The Standard Sparse Retrieval Function | Inference Systems  
    https://inferensys.com/glossary/answer-engine-architecture/re-ranking-and-scoring-models/bm25
