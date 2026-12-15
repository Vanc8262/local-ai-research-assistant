# What is BM25, and what do its k1 and b parameters control?

**What is BM25?**

Okapi BM25 (where "BM" stands for "Best Matching") is a probabilistic ranking function widely used in information retrieval and search engines to estimate the relevance of documents to a given search query [3, 4, 8]. As a bag-of-words retrieval function, it calculates an overall relevance score by evaluating the query terms present in each document, regardless of term proximity [3].

The BM25 score is computed by summing the contributions of individual query terms based on three primary signals [1]:
1. **Term Frequency (TF):** Documents that mention a query term more frequently generally receive higher scores [1]. BM25 applies a sublinear term frequency normalization formula to prevent a single term from unfairly dominating the score after a certain threshold [1, 2].
2. **Inverse Document Frequency (IDF):** Rare terms are given higher weights than common terms, ensuring that distinctive words contribute more to the relevance score [1].
3. **Document Length Normalization:** It adjusts for the fact that longer documents tend to contain more words (and potentially more term occurrences) by factoring in the document's length relative to the average document length in the corpus [4].

### What do the $k_1$ and $b$ parameters control?

The BM25 formula includes two primary tunable tuning parameters, $k_1$ and $b$, which allow the algorithm to be adapted across different datasets, document types, and search workloads [1, 8]:

* **The $k_1$ parameter controls term frequency saturation:**
  Traditionally treated as a term-independent constant (with default values often around $1.2$), advanced approaches have also explored estimating $k_1$ dynamically and term-specifically [2, 6].

* **The $b$ parameter controls document length normalization:**
  It determines the strength with which a document’s length—measured against the average document length of the corpus ($\text{avgdl}$)—is penalized or normalized [1, 8].

## Sources

[1] What is BM25? Formula, Ranking Factors, and Example  
    https://www.paradedb.com/learn/search-concepts/bm25
[2] Adaptive term frequency normalization for BM25  
    https://doi.org/10.1145/2063576.2063871
[3] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
[4] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
[5] TF-IDF and BM25 Are Exact KL Divergences  
    https://arxiv.org/abs/2609.14016
[6] joseperezaguera/tantivy-bm25-issue-401-data  
    https://github.com/joseperezaguera/tantivy-bm25-issue-401-data
[7] coqueiroz/laboratorio-bm25  
    https://github.com/coqueiroz/laboratorio-bm25
[8] What " binary selection" exists in BM25?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/130836/what-binary-selection-exists-in-bm25
