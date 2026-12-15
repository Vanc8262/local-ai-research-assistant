# How does the HNSW index find approximate nearest neighbours in a vector database?

HNSW finds approximate nearest neighbours by organizing vectors into a multi-layered graph where each layer represents a simplified navigable small world network [3]. At query time, the search begins at an entry point on the topmost layer, which is sparse and allows for long-range jumps [6]. The algorithm then greedily walks to nearer neighbours within that layer until it cannot improve its position further [1]. Once no improvement is possible, the search drops down one layer and repeats this greedy descent process until it reaches the bottom-most layer (layer 0) [6]. On layer 0, which contains all data points with dense local links, the algorithm expands a candidate list sized by the `ef` parameter to keep the best candidates found during the descent [1]. Finally, it returns the top-k results from this expanded candidate list [1].

This layered approach allows the index to navigate quickly from coarse, long-range shortcuts to fine-grained local detail without scanning the entire corpus [6]. By visiting only a few hundred nodes out of millions, HNSW achieves logarithmic complexity scaling, O(log n), rather than the linear O(N) time required for brute-force approaches [6][11]. The graph structure ensures that the average length of the path between any given data point and another remains short due to the high connectivity of each small world structure [5].

The result is inherently approximate because the graph-based method may miss true neighbours even when they exist in the collection, particularly if the graph is too sparse or the `ef` parameter is set too low [1]. The accuracy of the search depends heavily on the `ef` knob, which determines how broadly the query explores the finished graph; higher values generally improve recall at the cost of memory and latency [17]. Parameters such as `M`, which limits the number of connections per node, also influence indexing size and time while determining the density of the graph [5]. Because HNSW is designed for incremental inserts without requiring a full rebuild, it maintains navigability as new vectors are added to the existing graph structure [20]. However, hard deletions can risk disconnecting the graph, so implementations often use soft deletes (tombstones) where deleted vectors are marked dead but remain in the graph structure until periodically rebuilt [6][10].

## Sources

[1] HNSW Explained: The Index Behind Most Vector Search  
    https://ragexplainedbetter.com/indexing/hnsw
[2] Hierarchical Navigable Small World  
    https://hierarchicalnavigablesmallworld.com/
[3] What is a Hierarchical Navigable Small World | MongoDB  
    https://www.mongodb.com/resources/basics/hierarchical-navigable-small-world
[4] Exact vs Approximate (HNSW) Nearest Neighbors in Vector Databases  
    https://www.youtube.com/watch?v=9NvO-VdjY80
[5] How hnsw algorithms boost search performance  
    https://redis.io/blog/how-hnsw-algorithms-can-improve-search
[6] Vector Search (HNSW) — Approximate Nearest Neighbors & the Graph Behind RAG | Unseel  
    https://unseel.com/cs/vector-search-hnsw
[7] HNSW - LanceDB  
    https://lancedb.github.io/lancedb/concepts/index_hnsw
[8] What is Approximate Nearest Neighbour (ANN) Search? | Glossary  
    https://superlinked.com/glossary/what-is-approximate-nearest-neighbour-search
[9] Vector indexes | Vector search | SurrealDB Docs  
    https://surrealdb.com/docs/learn/data-models/vector-search/vector-indexes
[10] HNSW Index Explained: Fast Vector Search (2026) | DataAspirant  
    https://dataaspirant.com/blog/hnsw-index-explained/
[11] Medium  
    https://medium.com/@wtaisen/hnsw-indexing-in-vector-databases-simple-explanation-and-code-3ef59d9c1920
[12] Building a Pure-Python HNSW Index from Scratch  
    https://martinuke0.github.io/posts/2026-11-16-building-a-pure-python-hnsw-index-from-scratch/
[13] Hierarchical navigable small world - Wikipedia  
    https://en.wikipedia.org/wiki/Hierarchical_navigable_small_world
[14] Approximate Nearest Neighbor Search using HNSW Index  
    https://docs.vespa.ai/en/approximate-nn-hnsw.html
[15] HNSW: Faster approximate KNN search with HNSW early termination | Elasticsearch Labs  
    https://www.elastic.co/search-labs/blog/hnsw-knn-search-early-termination
[16] Vector Search Algorithms — HNSW, ANN & Similarity Metrics Explained (2026)  
    https://myengineeringpath.dev/genai-engineer/vector-search/
[17] HNSW Explained: The Index Behind Most Vector Search  
    https://ragexplainedbetter.com/indexing/hnsw
[18] Vector Databases for Production RAG (2026): Pinecone vs Qdrant vs Milvus vs pgvector - DEV Community  
    https://yo+challenge@dev.to/locionic/vector-databases-for-production-rag-2026-pinecone-vs-qdrant-vs-milvus-vs-pgvector-4fim
[19] Vector Databases for Production RAG (2026): Pinecone vs Qdrant vs Milvus vs pgvector - DEV Community  
    https://yo@dev.to/locionic/vector-databases-for-production-rag-2026-pinecone-vs-qdrant-vs-milvus-vs-pgvector-4fim
[20] How do vector indexes handle dynamic updates (inserts or deletes of vectors)? For instance, what are the challenges of updating an Annoy index compared to an HNSW index?  
    https://milvus.io/ai-quick-reference/how-do-vector-indexes-handle-dynamic-updates-inserts-or-deletes-of-vectors-for-instance-what-are-the-challenges-of-updating-an-annoy-index-compared-to-an-hnsw-index
[21] HNSW: meaning of "length scale" and "characteristic radius"  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/454680/hnsw-meaning-of-length-scale-and-characteristic-radius
[22] Addressing Variable Observation Counts in Event-Driven Forecasting (2026 Projection)  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/137792/addressing-variable-observation-counts-in-event-driven-forecasting-2026-projec
[23] HNSW Vector Graph Optimization in 2026: Tuning M, efConstruction ...  
    https://mojostudio.in/blog/vector-databases-hnsw-graph-pruning-ef-construction-2026
[24] When More Cores Hurts: The Vector Database Scaling Paradox in HPC  
    https://arxiv.org/html/2606.08950v1
[25] Question about Vector Search: Cosine Search vs. HNSW  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/45917/question-about-vector-search-cosine-search-vs-hnsw
[26] HNSW Indexing Fundamentals - Qdrant  
    https://qdrant.tech/course/essentials/day-2/what-is-hnsw
