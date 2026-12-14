# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

Standard Reciprocal Rank Fusion (RRF) merges ranked result lists by assigning uniform weights to all retrievers regardless of query characteristics [1]. In some implementations, RRF uses a smoothing constant, such as 60, to stabilize scores during the fusion process [6]. Despite its dominance, standard RRF applies the same fusion behavior across all queries, which limits its ability to adapt to context or model interactions among channel signals [4]. While standard RRF often achieves high absolute relevance scores, such as an nDCG@10 of 0.828 in scientific literature contexts, other fusion methods like projection-based vector fusion can achieve faster latency while delivering lower absolute scores [5]. To address these limitations, adaptive approaches derive per-query retriever weights by scoring a small pilot set of top-ranked documents with a cross-encoder [1]. By evaluating as few as 10 documents per retriever, these extensions estimate retriever quality for each query and compute weighted fusion scores accordingly [1]. In e-commerce scenarios, static rank-fusion methods are reformulated into channel-aware learning-to-rank problems that incorporate channel-specific scores and recent aggregate query-item behavior [4]. Educational applications sometimes apply metadata constraints before retrieval and then combine sparse and dense search with reciprocal rank fusion [7]. A hybrid mathematics platform merges two separate outputs from theory and practice searches using Reciprocal Rank Fusion to ensure both document types appear in the final context [10]. Enterprise document search systems merge three distinct ranked lists—vector search, full text search, and knowledge graph expansion—through Reciprocal Rank Fusion with assigned signal weights [6].

## Sources

[1] Beyond Uniform RRF: Query-Adaptive Weighting for Rank Fusion  
    https://doi.org/10.5281/zenodo.21445962
[2] An Analysis of Fusion Functions for Hybrid Retrieval  
    https://huggingface.co/papers/2210.11934
[3] BrendanJamesLynskey/RAG_08_Two_Step_Retrieval_Architecture  
    https://github.com/BrendanJamesLynskey/RAG_08_Two_Step_Retrieval_Architecture
[4] Unified Ranking Across Retrieval Channels: A Large-Scale E-Commerce Approach  
    http://arxiv.org/abs/2602.23530v4
[5] Hybrid Retrieval for COVID-19 Literature: Comparing Rank Fusion and Projection Fusion with Diversity Reranking  
    https://huggingface.co/papers/2604.13728
[6] Hybrid Retrieval-Augmented Generation with Knowledge Graph Expansion, RRF Fusion, and Per-Chunk Grounded Evaluation for Enterprise Document Search  
    http://arxiv.org/abs/2609.01617v1
[7] CHSR-RRF: A curriculum-gated hybrid retrieval framework with reciprocal rank fusion and leakage-aware benchmarking for educational RAG  
    https://arxiv.org/abs/2609.02913
[8] Query Attribute Modeling: Improving search relevance with Semantic Search and Meta Data Filtering  
    https://huggingface.co/papers/2508.04683
[9] Exploiting Query Reformulation and Reciprocal Rank Fusion in Math-Aware Search Engines  
    https://doi.org/10.1145/3704268.3742687
[10] namenick91/nomotex-rag-tutor-demo  
    https://github.com/namenick91/nomotex-rag-tutor-demo
