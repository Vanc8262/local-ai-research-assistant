# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

Reciprocal Rank Fusion (RRF) is a method that merges rankings from multiple retrieval systems, which are often complementary in how they model relevance [7]. In a hybrid retrieval system, RRF can combine the rankings from vector similarity search and full-text keyword matching [1]. A method involving BM25 and TF-IDF can use RRF to merge the rankings of each search result [3][6].

Specific implementations of RRF merging involve:
*   The combination of semantic search (using a vector store) and full text search (using an SQLite FTS5 index) can be merged using Reciprocal Rank Fusion [2]. In one such system, the signal weights used for the vector search, BM25, and knowledge graph were 0.50, 0.35, and 0.15, respectively, and it utilized a smoothing constant of 60 to stabilize scores [2].
*   Standard RRF assigns uniform weights to all retrievers regardless of the query characteristics [4].
*   One variation, Adaptive RRF, derives per-query retriever weights by scoring a small pilot set of top-ranked documents using a cross-encoder [4].
*   RRF is sensitive to its parameters [7], and static rank-fusion methods like RRF use the same fusion behavior across all queries [8].

## Sources

[1] vstash: Local-First Hybrid Retrieval with Adaptive Fusion for LLM Agents  
    https://huggingface.co/papers/2604.15484
[2] Hybrid Retrieval-Augmented Generation with Knowledge Graph Expansion, RRF Fusion, and Per-Chunk Grounded Evaluation for Enterprise Document Search  
    http://arxiv.org/abs/2609.01617v1
[3] LDWZ-BC/rag-literature  
    https://github.com/LDWZ-BC/rag-literature
[4] Beyond Uniform RRF: Query-Adaptive Weighting for Rank Fusion  
    https://doi.org/10.5281/zenodo.21445962
[5] CHSR-RRF: A curriculum-gated hybrid retrieval framework with reciprocal rank fusion and leakage-aware benchmarking for educational RAG  
    https://arxiv.org/abs/2609.02913
[6] Jisoopak0822/operational-rag-portfolio  
    https://github.com/Jisoopak0822/operational-rag-portfolio
[7] An Analysis of Fusion Functions for Hybrid Retrieval  
    https://huggingface.co/papers/2210.11934
[8] Unified Ranking Across Retrieval Channels: A Large-Scale E-Commerce Approach  
    http://arxiv.org/abs/2602.23530v4
