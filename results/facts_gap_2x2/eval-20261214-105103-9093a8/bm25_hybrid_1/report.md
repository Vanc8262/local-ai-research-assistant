# What is BM25, and what do its k1 and b parameters control?

### What is BM25?

BM25 (short for Best Matching 25) is a ranking function and probabilistic retrieval algorithm used by search engines and information retrieval systems to estimate the relevance of documents to a given search query [9]. Developed as part of the Okapi retrieval systems, it remains a production-standard algorithm over three decades after its introduction [2, 8].

The BM25 algorithm calculates a relevance score by summing scores for each query term, combining Inverse Document Frequency (IDF) with a non-linear term frequency (TF) component that features built-in document length normalization [2, 3, 9]. Its formula is typically represented as:

$$\text{score}(D, Q) = \sum \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$ [7]

where $f(q_i, D)$ is the term frequency, $|D|$ is the document length, and $\text{avgdl}$ is the average document length across the corpus [2, 9].

### What Do the $k_1$ and $b$ Parameters Control?

BM25’s behavior is primarily governed by two tunable hyperparameters, $k_1$ and $b$, which allow the algorithm to be customized for specific domains and document collections [1, 9].

#### 1. The $k_1$ Parameter (Term Frequency Saturation)
* **What it controls:** The $k_1$ parameter controls how quickly the term frequency (TF) component saturates [1, 6].
* **Mechanism:** Instead of allowing a raw, linear count where a term appearing 100 times scores 100 times higher than a term appearing once, BM25 applies a non-linear saturation curve [1]. The $k_1$ parameter determines the slope and ceiling of this saturation [1, 4].
* **Effect of values:**
  * **Higher values (e.g., 1.2 to 2.0 or higher):** Slower saturation [1][4][9]. Additional occurrences of a term continue to contribute meaningfully to the score for a longer time, making the system more sensitive to term repetition [1, 4, 9].
  * **Lower values:** Faster saturation. The score flattens almost immediately, meaning that a term appearing a few times yields nearly the same weight as if it appeared dozens of times, effectively preventing keyword stuffing [4, 12].
  * **At $k_1 = 0$:** Term frequency is completely ignored, reducing the evaluation to a binary "contains the term or not" based purely on term rarity (IDF) [2, 4, 11].

#### 2. The $b$ Parameter (Document Length Normalization)
* **What it controls:** The $b$ parameter controls the strength of document length normalization, dictating how heavily longer documents are penalized [1, 6, 9].
* **Mechanism:** Longer documents naturally accumulate higher term frequencies simply by virtue of being longer, which can give them an unfair advantage [2, 7].
* **Effect of values:**
  * **$b = 1.0$ (Full Normalization):** Applies maximum normalization [4][7][9]. Longer documents are heavily penalized under the assumption that their higher term counts are merely a side effect of their length [4, 7, 9].
  * **$b = 0.0$ (No Normalization):** Disables length normalization entirely, treating documents of vastly different sizes (such as a 100-word text and a 10,000-word document) equally regarding length [4, 7, 9, 11].
  * **Common Defaults:** Most implementations use a default of $b = 0.75$, which provides a moderate, generally effective balance across most text corpora [1, 3, 5]. Domain-specific adjustments (such as lower $b$ for short texts like tweets, or higher $b$ for lengthy legal documents) can further optimize retrieval performance [12].

## Sources

[1] What is BM25? The Standard Sparse Retrieval Function | Inference Systems  
    https://inferensys.com/glossary/answer-engine-architecture/re-ranking-and-scoring-models/bm25
[2] BM25とは？読み方・計算式とk1・bの意味、Python実装（rank_bm25・bm25s）  
    https://www.issoh.co.jp/tech/details/4388
[3] How BM25 Improves TF-IDF with Saturation and Length Normalization | Ranking Algorithms (TF-IDF, BM25) - System Overflow  
    https://www.systemoverflow.com/learn/search-ranking/ranking-algorithms/how-bm25-improves-tf-idf-with-saturation-and-length-normalization
[4] What Is BM25? How the Best Matching Algorithm Works - ScienceInsights  
    https://scienceinsights.org/what-is-bm25-how-the-best-matching-algorithm-works
[5] Medium  
    https://arshad404.medium.com/what-is-bm25-the-ranking-formula-behind-search-engines-c9c79c0a0dbd?source=rss------ai-5
[6] BM25 Ranking 2D: Understanding the Probabilistic Search…  
    https://www.mysimulator.uk/articles/bm25-ranking-2d-understanding-the-probabilistic-search-algorithm
[7] BM25 Made Easy: Visualizing the Core of Modern Search - ML Digest  
    https://ml-digest.com/bm25
[8] BM25 | GEO Glossary  
    https://aisearchglossary.com/terms/bm25
[9] BM25: Definition & Use in AI Search & RAG | Inference Systems  
    https://inferensys.com/glossary/retrieval-augmented-generation-architectures/retrieval-evaluation-metrics/bm25
[10] What Is BM25? Definition and Role in Search Ranking  
    https://www.visibilitystack.ai/academy/content-engineering/bm25-algorithm
[11] Implementing BM25 Ranking with Lucene: Precision, Tuning, and Production Trade-offs | martinuke0's Blog  
    https://martinuke0.github.io/posts/2026-09-12-implementing-bm25-ranking-with-lucene-precision-tuning-and-production-trade-offs
[12] BM25 Algorithm for Text Retrieval | Abhik Sarkar  
    https://www.abhik.ai/concepts/embeddings/bm25-algorithm?from=hybrid-retrieval-systems&learning=retrieval&returnConcept=hybrid-retrieval-systems
