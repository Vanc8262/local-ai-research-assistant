# How does RRF merge the ranked result lists from keyword search and vector search in hybrid retrieval?

In hybrid retrieval, Reciprocal Rank Fusion (RRF) merges the ranked result lists from keyword search (such as BM25) and semantic vector search by relying strictly on the relative rank positions of documents rather than their raw scores [1, 3, 8].

### The Incompatibility Problem Solved by RRF
A primary challenge in hybrid search is score scale incompatibility: lexical scoring systems (like BM25) and semantic vector systems (like cosine similarity) output scores on completely different mathematical scales that cannot be meaningfully combined [3, 8]. While score normalization techniques (like min-max scaling) exist, they are fragile and susceptible to being skewed by outliers [8]. RRF bypasses this scale and calibration problem entirely by ignoring raw scores and focusing exclusively on each document's rank position [1, 3, 4, 8].

### How the RRF Formula Works
RRF computes a fused score for every document that appears in either (or both) of the retriever lists by summing reciprocal rank contributions [1, 4, 8]. The standard formula is:

$$\text{score}(d) = \sum_{m \in M} \frac{1}{k + \text{rank}(d)}$$

Where:
* $d$ is a candidate document [1, 9].
* $\text{rank}(d)$ is the position (or index) of the document in a given result list [4, 8].
* $k$ is a smoothing constant, which is conventionally set to a default value of $60$ in major search engines like Elasticsearch, OpenSearch, and Azure AI Search [1, 4, 8].

### Mechanics of the Fusion Process
1. **Parallel Retrieval:** The hybrid pipeline executes keyword search and vector search in parallel, each producing its own top-$N$ ranked list (typically collecting 20 to 50 results per retriever) [1, 7].
2. **Score Accumulation:** For every document present in a retriever's list, its positional rank is plugged into the RRF formula [2, 8].
   * A document appearing near the top of a list receives a higher fractional contribution than one appearing further down [4, 8].
   * If a document appears in *both* the keyword and vector result lists, its reciprocal rank scores from both lists are added together [2, 7, 8]. Documents appearing in only one list receive a score from just that single term [7].
3. **Dampening via Constant $k$:** The constant $k$ (typically 60) regulates the influence of top-ranked items versus consistent cross-list appearance [4]. A higher $k$ dampens the dominance of top-ranked items, giving more balanced weight to documents that consistently appear across multiple lists even at moderate rank positions [4]. Alternatively, some implementations adjust $k$ lower (e.g., to 30–40) if the use case prioritizes top-1 precision over broader top-10 recall [4].
4. **Final Ranking:** The algorithm aggregates the accumulated scores for all unique documents, sorts them in descending order by their fused RRF score, and outputs a single unified ranking list [2, 6, 8, 9].

Ultimately, RRF naturally surfaces and rewards documents that both lexical and semantic retrievers agree on, identifying choices that are genuinely relevant to the user's query [7, 8].

## Sources

[1] Reciprocal Rank Fusion explained for SEOs: how hybrid search merges BM25 and vector ranked lists. - Ben Jablonski  
    https://benjaminjablonski.com/learn/technical-seo/reciprocal-rank-fusion-explained-for-seos
[2] Hybrid Search - Combining BM25 and Vector Retrieval - Azure DocumentDB | Microsoft Learn  
    https://learn.microsoft.com/en-us/azure/documentdb/hybrid-search
[3] Hybrid Search RAG: How to Combine Keyword and Vector Search  
    https://www.lumay.ai/blogs/hybrid-search-rag
[4] Hybrid Search: BM25, Vector & Reranking Reference 2026  
    https://www.digitalapplied.com/blog/hybrid-search-bm25-vector-reranking-reference-2026
[5] Hybrid Search: Combining Full-Text and Vector Search - Library  
    https://www.grizzlypeaksoftware.com/library/hybrid-search-combining-full-text-and-vector-search-xdugcmo5
[6] Hybrid Search: Combining Keyword and Semantic Retrieval | self.md  
    https://self.md/concepts/hybrid-search
[7] Hybrid Search for RAG: Keyword + Vector Retrieval  
    https://mudassirkhan.me/blog/hybrid-search-rag
[8] What Is Hybrid Search? Keyword + Vector Combined | AI/TLDR  
    https://ai-tldr.dev/learn/rag/retrieval-and-reranking/what-is-hybrid-search
[9] Medium  
    https://cleverzone.medium.com/07-hybrid-search-reciprocal-rank-fusion-rrf-39b6b78482c0
