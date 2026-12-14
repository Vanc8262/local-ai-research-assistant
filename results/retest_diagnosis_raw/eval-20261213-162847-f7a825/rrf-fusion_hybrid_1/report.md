# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

In hybrid retrieval, combining results from keyword search (such as BM25) and vector search poses a challenge because their raw score scales are fundamentally incompatible—for instance, keyword scores have no upper limit, whereas cosine similarity vector scores typically fall within a restricted range (e.g., 0.333 to 1.00) [11].

Reciprocal Rank Fusion (RRF) resolves this by entirely bypassing raw scores and focusing solely on the ordinal rank positions of documents within each result list [2, 11, 13].

### How the RRF Mechanism Works

1. **Independent Parallel Retrieval:** The system executes keyword search and vector search in parallel, each producing its own ranked list of document results where ranks typically start at 1 for the top result [1, 3, 8, 11].
2. **Applying the RRF Formula:** For every document appearing in one or more of the result lists, RRF calculates a combined score by summing the reciprocal of its rank adjusted by a constant $k$ across all lists [1, 3, 5, 9]:
   $$\text{RRF\_score}(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
   * Where $r_m(d)$ is the rank of document $d$ in retrieval method $m$ (e.g., keyword or vector search) [3, 13].
   * If a document does not appear in a specific retriever's result list, its contribution from that list is treated as zero (or as having an infinite rank) [3, 10, 11].
3. **The Role of the Constant $k$:** Typically set to a default value of $k \approx 60$ (originating from the 2009 Cormack, Clarke, and Büttcher SIGIR paper), this constant serves to dampen the disproportionate impact of top-ranked outliers and smooths out differences between lower ranks [1, 3, 12, 15]. While $k$ can be tuned, empirical studies note that performance is generally robust and not critically sensitive to values between 20 and 100 [1, 9].
4. **Final Consensus Sorting:** The documents are re-sorted in descending order based on their aggregated RRF scores [5, 6, 11, 15].

### Why RRF is Effective
By utilizing this rank-based aggregation, RRF inherently rewards **consensus**—boosting documents that perform well across *both* keyword and vector searches over documents that might rank exceptionally high in only one list but are completely absent from the other [7, 10]. Furthermore, it requires no training data, score normalization, or complex hyperparameter tuning, making it the default hybrid fusion mechanism utilized across major search platforms like Elasticsearch, OpenSearch, and Azure AI Search [1, 2, 11].

## Sources

[1] Reciprocal Rank Fusion explained for SEOs: how hybrid search merges BM25 and vector ranked lists. - Ben Jablonski  
    https://benjaminjablonski.com/learn/technical-seo/reciprocal-rank-fusion-explained-for-seos
[2] Hybrid Search: Keyword Plus Semantic Retrieval | Ultralytics  
    https://www.ultralytics.com/glossary/hybrid-search
[3] Reciprocal Rank Fusion (RRF) for Hybrid Search  
    https://apxml.com/courses/advanced-vector-search-llms/chapter-3-hybrid-search-approaches/rrf-fusion-algorithms
[4] How to Implement Reciprocal Rank Fusion - Adaptive Recall  
    https://www.adaptiverecall.com/vector-search/reciprocal-rank-fusion.php
[5] Hybrid Search: Combining Keyword and Vector Search for Better Retrieval - Perivitta Rajendran  
    https://pr-peri.github.io/blogpost/2026/03/05/blogpost-hybrid-search.html
[6] Hybrid Search: Combining Keyword and Semantic Retrieval | self.md  
    https://self.md/concepts/hybrid-search
[7] Building a Hybrid Search System: Combining Vector and Lexical Search with Reciprocal Rank Fusion | Anablock  
    https://blog.anablock.com/blog/hybrid-search-vector-lexical-rrf
[8] Reciprocal Rank Fusion: The Algorithm Behind Hybrid Search  
    https://app-lab.ai/blog/reciprocal-rank-fusion
[9] Hybrid Search: Combining Vectors and Keywords | Elegant Software Solutions  
    https://www.elegantsoftwaresolutions.com/blog/hybrid-search-production-patterns
[10] Hybrid Search for RAG: Keyword + Vector Retrieval  
    https://mudassirkhan.me/blog/hybrid-search-rag
[11] Medium  
    https://medium.com/@techsayan01/reciprocal-rank-fusion-rrf-explained-why-hybrid-search-adds-ranks-not-scores-b1e7d8d933fa
[12] Implement Hybrid Search and Ranking - Training | Microsoft Learn  
    https://learn.microsoft.com/en-us/training/modules/design-implement-intelligent-search-with-sql/06-implement-hybrid-search-ranking
[13] Medium  
    https://cleverzone.medium.com/07-hybrid-search-reciprocal-rank-fusion-rrf-39b6b78482c0
[14] Reciprocal Rank Fusion for Hybrid Retrieval — Solution  
    https://tieroneprep.com/questions/reciprocal-rank-fusion-for-hybrid-retrieval
[15] This topic explains how to use the RRF algorithm in Hologres to merge full-text and vector search results. This dual-channel retrieval method, combined with scalar filtering, significantly improves hybrid search accuracy. - Hologres - Alibaba Cloud Documentation Center  
    https://www.alibabacloud.com/help/en/hologres/user-guide/implement-hybrid-search-with-rrf
