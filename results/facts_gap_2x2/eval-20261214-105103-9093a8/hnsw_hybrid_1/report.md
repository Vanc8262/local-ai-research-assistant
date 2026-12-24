# How does the HNSW index find approximate nearest neighbours in a vector database?

The Hierarchical Navigable Small World (HNSW) index finds approximate nearest neighbours in a vector database by organizing vectors into a multi-layered, hierarchical proximity graph, operating much like a skip list combined with small-world networks [5, 9, 18]. Instead of performing a brute-force scan of every vector in the dataset, HNSW executes a structured, multi-step search path [14][1].

### 1. The Multi-Layer Graph Structure
* **Layer 0 (Base Layer):** Contains every vector node in the database, densely connected to its closest local neighbors (bounded by parameters like $M$ or $M_0$) [2, 8, 10].
* **Upper Layers (Hierarchy):** Each successively higher layer contains a progressively smaller, exponentially sparser random subset of vectors from the layer below [9, 16, 18]. The topmost layer contains only a handful of nodes linked by long-distance edges [9, 17].

### 2. The Search Process (Descent and Greedy Routing)
When a query vector arrives, the search follows a "zoom-in" or "highway-to-local-streets" model [2, 3]:
1. **Entry Point:** The search begins at a fixed entry point located on the highest, sparsest layer [1, 4, 11].
2. **Greedy Routing on Upper Layers:** On the upper layers, the algorithm performs a greedy walk (often with a beam/candidate size of 1) [1, 9]. It evaluates the neighbors of the current node, "jumps" to whichever neighbor is closest to the query vector, and repeats this until it hits a local minimum where no further neighbor brings it closer [2, 11].
3. **Layer Descent:** Once a local minimum is reached on a layer, the algorithm drops down to the corresponding node in the layer directly beneath it [2, 11]. The best node found in the upper layer serves as the entry point for the next layer down [18].
4. **Final Refinement at Layer 0:** Because the upper layers act as express lanes that quickly transport the search to the correct general region, the search arrives at Layer 0 already very close to the target [2, 13, 17]. At Layer 0, the algorithm widens its scope by expanding a candidate list of size `ef` (also referred to as `efSearch` or `hnsw_ef`) to perform a thorough, fine-grained local search [1, 3, 5].
5. **Result Retrieval:** Finally, the index extracts and returns the top-$k$ nearest neighbors from the evaluated candidates [1, 8, 18].

### Critical Trade-offs and Considerations
* **Performance:** By bypassing the vast majority of the vector space through sparse upper-layer hops, HNSW achieves sub-millisecond query performance with a time complexity of roughly $O(\log N)$ in practice, requiring only a fraction of the total vectors to be visited [11, 15].
* **Accuracy vs. Latency:** The returned result is strictly approximate [1]. The accuracy and speed of the search can be tuned using the `efSearch` parameter; a higher `efSearch` expands parallel exploration paths and improves recall at the cost of higher latency, while a too-small `ef` or sparse graph configuration can cause the greedy walk to get trapped in a local minimum and miss true neighbors [1, 5, 12].

## Sources

[1] HNSW Explained: The Index Behind Most Vector Search  
    https://ragexplainedbetter.com/indexing/hnsw
[2] Vector Search — how HNSW finds nearest neighbours  
    https://software-engineer-blog.com/content/vector-search-how-hnsw-finds-nearest-neighbours?id=118
[3] HNSW (Hierarchical Navigable Small Worlds) — AI Glossary | Superteams.ai  
    https://www.superteams.ai/glossary/hnsw-hierarchical-navigable-small-worlds
[4] HNSW Explained: How Vector Search Finds a Needle in a Billion-Vector Haystack  
    https://www.intelligentmachines.blog/post/hnsw-explained-how-vector-search-finds-a-needle-in-a-billion-vector-haystack
[5] What is HNSW (Hierarchical Navigable Small World)? — About Vector Database  
    https://aboutvectordatabase.com/learn/what-is-hnsw-hierarchical-navigable-small-world
[6] How a vector database works: HNSW, IVF and FAISS  
    https://www.networkershome.com/fundamentals/generative-ai/vector-database
[7] Approximate Nearest Neighbor Search | Vespa Learn  
    https://learn.vespa.ai/vector-search/ann-search
[8] Vector indexes | Vector search | SurrealDB Docs  
    https://surrealdb.com/docs/learn/data-models/vector-search/vector-indexes
[9] HNSW: Approximate Nearest Neighbor Search for Vector Databases | Faculty of Information Technology  
    https://fit.neu.edu.vn/en/post/hnsw-approximate-nearest-neighbor-search-for-vector-databases
[10] vector database  
    https://www.glennklockwood.com/garden/vector-database
[11] Why Vector Databases Need Approximate Nearest Neighbor (ANN): HNSW Graphs and the Curse of Dimensionality - DEV Community  
    https://dev.to/syed_anzar/why-vector-databases-need-approximate-nearest-neighbor-ann-hnsw-graphs-and-the-curse-of-3o23
[12] HNSW Explained: How Vector Search Finds Nearest Neighbors Fast | Jaskamal Kainth  
    https://jaskamalkainth.github.io/blog_posts/hnsw-explained.html
[13] Approximate Nearest Neighbor Search: How HNSW Graphs Work · BytePatterns  
    https://bytepatterns.com/blog/approximate-nearest-neighbor-search-how-hnsw-works
[14] How HNSW Finds the Nearest Vector | Hien Hoang  
    https://hien.dev/2026/11/02/how-hnsw-finds-the-nearest-vector
[15] What is approximate nearest neighbor search? | Exabase glossary  
    https://exabase.io/glossary/approximate-nearest-neighbor
[16] HNSW (Hierarchical Navigable Small World) — Knowledge Base  
    https://yobitel.com/knowledge-base/hnsw-algorithm
[17] Graph mechanics of Hierarchical Navigable Small World (HNSW) indexing in vector databases | Vectree  
    https://vectree.io/c/graph-mechanics-of-hierarchical-navigable-small-world-hnsw-indexing-in-vector-databases
[18] HNSW (Hierarchical Navigable Small Worlds) Index - Vector Database from Scratch  
    https://skyzh.github.io/vector-db-from-scratch/cpp-06-02-hnsw.html
[19] Hierarchical navigable small world - Wikipedia  
    https://en.wikipedia.org/wiki/Hierarchical_navigable_small_world#:~:text=Hierarchical%20navigable%20small%20world%20(HNSW,used%20for%20searching%20vector%20data.
