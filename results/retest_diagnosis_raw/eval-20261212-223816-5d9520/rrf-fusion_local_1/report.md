# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

Reciprocal Rank Fusion (RRF) is utilized to combine ranked result lists from various retrieval methods, such as vector similarity search and full-text keyword matching [1, 2, 6, 7, 8].

Specific implementations of RRF merging include:
*   One system combines vector similarity search with full-text keyword matching via RRF [1].
*   Another framework integrates BM25 and a triplet-tuned Sentence Transformer model using RRF [2].
*   DocuSearch merges three complementary sources of evidence—semantic search over a Qdrant vector store, BM25 full text search over an SQLite FTS5 index, and Knowledge Graph neighbor expansion—through RRF [3].
*   In DocuSearch, these three ranked lists are merged using specific signal weights: 0.50 for vector search, 0.35 for BM25, and 0.15 for the knowledge graph, and a smoothing constant of 60 is used to stabilize scores [3].
*   A hybrid retrieval system for COVID-19 literature employs RRF fusion, which achieved the best relevance [8].
*   Another hybrid search utilizes RRF to merge dense and sparse vectors, setting the smoothing constant ($\kappa$) to 60 [3].

RRF can be modified through adaptive techniques:
*   Standard RRF assigns uniform weights to all retrievers, irrespective of the query characteristics [5].
*   Adaptive RRF is a lightweight extension that estimates retriever quality for each query by scoring a small pilot set of top-ranked documents with a cross-encoder, and then computes weighted fusion scores [5].
*   Adaptive RRF also incorporates adaptive per-query IDF weighting [1].

## Sources

[1] vstash: Local-First Hybrid Retrieval with Adaptive Fusion for LLM Agents  
    https://huggingface.co/papers/2604.15484
[2] Reciprocal Rank Fusion Based Hybrid Dense–Sparse Information Retrieval on Code-Mixed Banglish Social Media Text  
    https://ceur-ws.org/Vol-4173/T3-7.pdf
[3] Hybrid Retrieval-Augmented Generation with Knowledge Graph Expansion, RRF Fusion, and Per-Chunk Grounded Evaluation for Enterprise Document Search  
    http://arxiv.org/abs/2609.01617v1
[4] An Analysis of Fusion Functions for Hybrid Retrieval  
    https://huggingface.co/papers/2210.11934
[5] Beyond Uniform RRF: Query-Adaptive Weighting for Rank Fusion  
    https://doi.org/10.5281/zenodo.21445962
[6] CHSR-RRF: A curriculum-gated hybrid retrieval framework with reciprocal rank fusion and leakage-aware benchmarking for educational RAG  
    https://arxiv.org/abs/2609.02913
[7] namenick91/nomotex-rag-tutor-demo  
    https://github.com/namenick91/nomotex-rag-tutor-demo
[8] Hybrid Retrieval for COVID-19 Literature: Comparing Rank Fusion and Projection Fusion with Diversity Reranking  
    https://huggingface.co/papers/2604.13728
