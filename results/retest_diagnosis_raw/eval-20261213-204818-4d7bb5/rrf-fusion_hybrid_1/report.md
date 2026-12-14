# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

Reciprocal Rank Fusion (RRF) merges the ranked result lists from keyword search (such as sparse BM25 retrieval) and vector search (dense semantic retrieval) by relying exclusively on the position of documents rather than their raw relevance scores [3, 9, 11].

### 1. Discarding Raw Scores
A primary challenge in hybrid retrieval is that keyword search scores (like unbounded BM25 term frequencies) and vector search scores (like cosine similarity bounded between 0 and 1) operate on fundamentally incompatible scales [8, 11, 20]. RRF solves this mismatch entirely by ignoring raw similarity scores and evaluating only the ordered rank positions of documents within each list [3, 8, 10].

### 2. The Core Formula
For any document $d$, RRF calculates a combined score by summing the reciprocal of its rank across all individual retrieval lists ($N$) [1, 2, 7]:

$$\text{RRF\_Score}(d) = \sum_{i=1}^{N} \frac{1}{k + \text{rank}_i(d)}$$

Where:
- $\text{rank}_i(d)$ is the position (typically 1-indexed) of document $d$ in the $i$-th retrieval list [1, 3, 7].
- $k$ is a smoothing constant (commonly set to a default value of 60 based on empirical studies by Cormack, Clarke, and Büttcher) [1, 2, 11, 14].

### 3. Handling Missing Documents and Agreement
- **Absence from a List:** If a document appears in one list (e.g., keyword search) but is completely absent from another (e.g., vector search), its contribution from the missing list is treated as zero (or effectively infinite rank) [1, 16].
- **Consensus Boosting:** When a document appears in both result lists, it accumulates contributions from both sources [5, 17]. Because RRF sums these reciprocal values, documents that achieve strong consensus across both keyword and vector search naturally rise to the top of the final merged ranking, effectively balancing lexical precision with semantic relevance [7, 11, 17].

### 4. The Role of the Constant $k$
The constant $k$ (typically 60) acts as a smoothing parameter that dampens the exaggerated influence of top-ranked positions [2, 6, 7]. Without $k$, the mathematical gap between rank 1 and rank 2 would disproportionately dominate the final score [10]. Increasing $k$ flattens the scoring curve, making the fusion less sensitive to minor shifts in top positions and giving lower-ranked or uniquely overlapping results a fair opportunity to contribute [1, 4, 10].

## Sources

[1] Reciprocal Rank Fusion (RRF) for Hybrid Search  
    https://apxml.com/courses/advanced-vector-search-llms/chapter-3-hybrid-search-approaches/rrf-fusion-algorithms
[2] Hybrid Search: Combining Full-Text and Vector Search - Library  
    https://www.grizzlypeaksoftware.com/library/hybrid-search-combining-full-text-and-vector-search-xdugcmo5
[3] Hybrid Search: BM25, Vector & Reranking Reference 2026  
    https://www.digitalapplied.com/blog/hybrid-search-bm25-vector-reranking-reference-2026
[4] Reciprocal Rank Fusion (RRF): How It Works and When to Use It  
    https://bigdataboutique.com/blog/reciprocal-rank-fusion-how-it-works-and-when-to-use-it
[5] Hybrid Search Explained: BM25 + Vectors + RRF (2026) | DataAspirant  
    https://dataaspirant.com/blog/hybrid-search
[6] Reciprocal Rank Fusion (RRF): Definition & Use in Hybrid Search | Inference Systems  
    https://inferensys.com/glossary/agentic-memory-and-context-management/memory-retrieval-mechanisms/reciprocal-rank-fusion-rrf
[7] Reciprocal Rank Fusion (RRF) | Hybrid Search Score Fusion | Inference Systems  
    https://inferensys.com/glossary/vector-database-infrastructure/hybrid-and-filtered-search/reciprocal-rank-fusion-rrf
[8] Hybrid Search with Reciprocal Rank Fusion: The 10-Line Algorithm Behind Better RAG Retrieval  
    https://www.linkedin.com/pulse/hybrid-search-reciprocal-rank-fusion-10-line-behind-rag-attupurath-ys2ac
[9] Reciprocal Rank Fusion: Hybrid Search and RAG Retrieval Explained  
    https://emergent.sh/glossary/reciprocal-rank-fusion
[10] Medium  
    https://medium.com/@milesk_33/vector-proximity-vs-keyword-match-designing-a-hybrid-search-pipeline-with-reciprocal-rank-fusion-08b08a27e881
[11] Hybrid Search: Keyword Plus Semantic Retrieval | Ultralytics  
    https://www.ultralytics.com/glossary/hybrid-search
[12] Optimizing RAG with Hybrid Search and Reciprocal Rank Fusion in 2026 - Zomer Gregorio  
    https://zomer.vercel.app/blogs/optimizing-rag-hybrid-search-rrf-2026-1
[13] Hybrid Fusion: Combining Dense and Sparse Retrieval | Ailog RAG  
    https://app.ailog.fr/en/blog/guides/hybrid-retrieval-fusion
[14] Medium  
    https://medium.com/@techsayan01/reciprocal-rank-fusion-rrf-explained-why-hybrid-search-adds-ranks-not-scores-b1e7d8d933fa
[15] Optimizing Hybrid Search Query with Reciprocal Rank Fusion (RRF) | Server | MariaDB Documentation  
    https://mariadb.com/docs/server/reference/sql-structure/vectors/optimizing-hybrid-search-query-with-reciprocal-rank-fusion-rrf
[16] Combining Vector and Full-Text Search with Reciprocal Rank Fusion - DEV Community  
    https://dev.to/royalpinto007/combining-vector-and-full-text-search-with-reciprocal-rank-fusion-16mj
[17] LM-Kit.NET Reciprocal Rank Fusion (RRF): Merge Retrieval Results in C# .NET  
    https://docs.lm-kit.com/lm-kit-net/guides/glossary/reciprocal-rank-fusion.html
[18] This topic explains how to use the RRF algorithm in Hologres to merge full-text and vector search results. This dual-channel retrieval method, combined with scalar filtering, significantly improves hybrid search accuracy. - Hologres - Alibaba Cloud Documentation Center  
    https://www.alibabacloud.com/help/en/hologres/user-guide/implement-hybrid-search-with-rrf
[19] Reciprocal Rank Fusion (RRF): Definition & Use in Hybrid Search | Inference Systems  
    https://inferensys.com/glossary/agentic-memory-and-context-management/memory-retrieval-mechanisms/reciprocal-rank-fusion-rrf
[20] Medium  
    https://medium.com/@techsayan01/reciprocal-rank-fusion-rrf-explained-why-hybrid-search-adds-ranks-not-scores-b1e7d8d933fa
[21] Hybrid Search RAG: Combining Keyword and Vector Search  
    https://www.rapidfire.ai/learn/hybrid-search-rag
