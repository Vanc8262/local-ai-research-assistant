# How does the HNSW index find approximate nearest neighbours in a vector database?

Every vector in the database exists at layer 0 and is connected to its 16 nearest neighbors [1]. A random sample of vectors in layer 0 are also copied into layer 1, and these layer-1 copies are connected to 16 nearest layer-1 neighbors [1]. A random sample of vectors in layer 1 are also copied into layer 2, and these layer-2 copies are connected to 16 nearest layer-2 neighbors [1]. When a vector query comes in, it starts at the highest layer and finds the nearest-neighbor vector to the input query’s vector [1]. It then descends to the next layer down and searches only the current best node's nearest neighbors for the one closest to the input query’s vector [3]. It continues descending to lower layers, searching only the immediate neighbors of the current best node found in the layer above for the closest one [1]. At query time HNSW starts at an entry point on the top layer and greedily walks to nearer neighbors until it cannot improve [2]. Then it drops one layer and repeats until layer 0, where it expands an `ef`-sized candidate list and returns the top-k [2]. The search covers most of the distance in one hop on the top layer, and each lower layer then needs only a step or two to refine it [4]. Every HNSW index has one fixed entry point, which is a node that lives on the highest layer [4]. On each upper layer, the search moves to whichever neighbor is closest to the query until no neighbor is closer [4]. Here it only tracks the single best node because the goal is just to find the right region [4]. The search starts at an entry node in the highest layer and compares its neighbors with the query to move to a closer node when one is available [8]. When greedy progress stops, it descends a layer from the current node and repeats until reaching the base layer [8]. At the base layer, it maintains a bounded set of promising candidates and expands promising nodes by scoring their unvisited neighbors before returning the best `k` results found [8]. A search starts at an entry point in the sparse top layer, greedily moves toward the region closest to the query vector, then drops down a layer once no further progress can be made [7]. This “zoom in” process repeats until it reaches layer 0, where it performs a fine-grained local search to find the true nearest neighbours [7]. The search enters at the top and walks towards the query in each layer and drops to the next [24]. Then it keeps the `EF` nearest nodes it finds in layer 0 and returns the `K` nearest of them [24]. Think of driving across a country where motorways get you to the right region in a few long hops, main roads get you to the right town, and local streets find the exact house [25]. A search starts at the top, where a few long hops cross the whole space, then drops to denser layers for the finer steps [26]. To answer query q, HNSW descends from the highest layer down to layer 1 using a greedy search with beam size 1 [19]. Then it runs a beam search of size efSearch on layer 0 to gather k candidate neighbors [19]. To find the closest nodes to a query, HNSW starts at the top layer with an entry point and performs a greedy search [20]. It then descends layer by layer, refining the search at each level until reaching the bottom layer, where the final approximate nearest neighbours are found [20]. At the top layer, use the greedy local search routine on the k-ANN graph to get an approximate nearest neighbor at that layer [21]. Using the approximate nearest neighbor found in the previous layer as an entry point, find an approximate nearest neighbor in the next layer with the same method [21]. Repeat until the bottom-most layer is reached, then use the entry point to find multiple nearest neighbors [21]. Carry the best node from the current layer as the entry point for the next layer down [23]. Reach the bottom layer (L0) and switch from greedy to beam search with ef_search width [23]. Maintain ef_search candidates in a priority queue and explore neighbors of all candidates until no improvement is found [23]. Return top-k results from the ef_search candidates by returning the k nearest to the query [23]. Start broad, move toward the right region, then search locally [18]. HNSW does not magically know the nearest vector; instead, it follows connections in the graph [18]. If one of those connected vectors is closer to the query, it moves there [18]. Then it examines that vector’s neighbors, and if another neighbor is even closer, it moves again [18]. The index is a stack of graphs where Layer 0 is the base graph containing all N vectors [19]. Each layer above contains a sparser subset drawn from a geometric distribution [19]. Most of the space is pruned in the sparse upper layers, while the dense lower layer only needs local exploration [19]. An HNSW index stores its graph in layers where every vector is in layer 0, and each higher layer holds a smaller sample of the layer below [24]. A search enters at the top, walks towards the query in each layer and drops to the next [24]. Then it keeps the `EF` nearest nodes it finds in layer 0 and returns the `K` nearest of them [24]. Connect every vector to a handful of its nearest neighbors and search by starting anywhere and keeping moving to whichever neighbor is closer to the query [10]. This is greedy search where you stop at a local minimum when no neighbor is closer [25]. Building the index is mostly searching where each new vector looks for its own neighbours using the graph that already exists [26]. HNSW links each vector to its nearest neighbours and answers a query with a greedy walk [26]. Layers are express lanes where each layer up keeps about 1 in M vectors so a search crosses the space in a few long hops and then refines [26]. To find nearest neighbors, you start at some entry point in the graph and greedily walk toward your query vector, always moving to whichever neighbor is closer to the query [27]. Because the graph connects similar vectors, this greedy walk quickly gets you to the right neighborhood [27]. Given a query vector, start at some fixed "entry point" vertex and look at that vertex's neighbors [22]. If any of them are closer to the query vector than the current vertex, then move to that vertex [22]. Repeat until a local optimum is found [22]. Use the greedy local search routine on the k-ANN graph to get an approximate nearest neighbor at that layer [21]. Using the approximate nearest neighbor found in the previous layer as an entry point, find an approximate nearest neighbor in the next layer with the same method [21]. Repeat until the bottom-most layer is reached, then use the entry point to find multiple nearest neighbors [21]. Find the nearest neighbor before moving to the layer below it [12]. Then traverse the graph again to find its nearest neighbor in the second layer [12]. This process repeats until we've reached the nearest neighbor in the bottommost graph [12].

## Sources

[1] vector database  
    https://www.glennklockwood.com/garden/vector-database
[2] HNSW Explained: The Index Behind Most Vector Search  
    https://ragexplainedbetter.com/indexing/hnsw
[3] Vector Search — how HNSW finds nearest neighbours  
    https://software-engineer-blog.com/content/vector-search-how-hnsw-finds-nearest-neighbours?id=118
[4] HNSW Explained: How Vector Search Finds a Needle in a Billion-Vector Haystack  
    https://www.intelligentmachines.blog/post/hnsw-explained-how-vector-search-finds-a-needle-in-a-billion-vector-haystack
[5] HNSW Explained: How Vector Search Finds a Needle in a Billion-Vector Haystack  
    https://www.intelligentmachines.blog/post/hnsw-explained-how-vector-search-finds-a-needle-in-a-billion-vector-haystack
[6] Hierarchical Navigable Small Worlds (HNSW) | Pinecone  
    https://www.pinecone.io/learn/series/faiss/hnsw
[7] HNSW (Hierarchical Navigable Small Worlds) — AI Glossary | Superteams.ai  
    https://www.superteams.ai/glossary/hnsw-hierarchical-navigable-small-worlds
[8] How a vector database works: HNSW, IVF and FAISS  
    https://www.networkershome.com/fundamentals/generative-ai/vector-database
[9] HNSW — Glossary | Auryth  
    https://auryth.ai/en/glossary/hnsw
[10] Vector Search (HNSW) — Approximate Nearest Neighbors & the Graph Behind RAG | Unseel  
    https://unseel.com/cs/vector-search-hnsw
[11] Greedy Search for Approximate Nearest Neighbor | Grasp  
    https://grasp.study/courses/baa9e1a4-6d86-4372-b6c0-0415154b4b91/modules/e242e603-751f-4967-a790-0ec78990d781/lessons/112e4fcb-716f-480e-bdff-4e69626a989a
[12] Understanding Hierarchical Navigable Small Worlds (HNSW)  
    https://zilliz.com/learn/hierarchical-navigable-small-worlds-HNSW?__hstc=175614333.6694e1c5b8259356fcccdd9cfcb617fb.1726617600232.1726617600233.1726617600234.1&__hssc=175614333.1.1726617600235&__hsfp=451136374
[13] What is approximate nearest neighbor search? | Exabase glossary  
    https://exabase.io/glossary/approximate-nearest-neighbor
[14] Vector Search (HNSW) — Approximate Nearest Neighbors & the Graph Behind RAG | Unseel  
    https://unseel.com/cs/vector-search-hnsw
[15] Approximate Nearest Neighbor Search: How HNSW Graphs Work · BytePatterns  
    https://bytepatterns.com/blog/approximate-nearest-neighbor-search-how-hnsw-works
[16] Why Vector Databases Need Approximate Nearest Neighbor (ANN): HNSW Graphs and the Curse of Dimensionality - DEV Community  
    https://dev.to/syed_anzar/why-vector-databases-need-approximate-nearest-neighbor-ann-hnsw-graphs-and-the-curse-of-3o23
[17] HNSW Explained: How Vector Search Finds Neighbors Fast · Lycoris Technologies  
    https://lycoristechnologies.com/blog/hnsw-approximate-nearest-neighbor-search
[18] Approximate Nearest Neighbor Search with HNSW: How Vector Databases Find Similar Data Fast  
    https://www.linkedin.com/pulse/approximate-nearest-neighbor-search-hnsw-how-vector-databases-paul-jh5zc
[19] HNSW: Approximate Nearest Neighbor Search for Vector Databases | Faculty of Information Technology  
    https://fit.neu.edu.vn/en/post/hnsw-approximate-nearest-neighbor-search-for-vector-databases
[20] Vector Indexes: HNSW vs IVFFLAT vs IVF_RaBitQ  
    https://kodesage.ai/en/blog-1/article/vector-indexes-hnsw-vs-ivfflat-vs-ivf-rabitq/28
[21] HNSW - LanceDB  
    https://lancedb.github.io/lancedb/concepts/index_hnsw
[22] HNSW - LanceDB  
    https://lancedb.github.io/lancedb/concepts/index_hnsw
[23] HNSW Explained: Hierarchical Navigable Small World Graphs for Vector Search  
    https://app-lab.ai/blog/hnsw-explained
[24] Vector indexes | Vector search | SurrealDB Docs  
    https://surrealdb.com/docs/learn/data-models/vector-search/vector-indexes
[25] HNSW Explained: How Vector Search Finds Nearest Neighbors Fast | Jaskamal Kainth  
    https://jaskamalkainth.github.io/blog_posts/hnsw-explained.html
[26] How HNSW Finds the Nearest Vector | Hien Hoang  
    https://hien.dev/2026/11/02/how-hnsw-finds-the-nearest-vector
[27] Approximate Nearest Neighbor Search | Vespa Learn  
    https://learn.vespa.ai/vector-search/ann-search
[28] database-learning-path/topics/14-vector-search/reading-hnsw-paper.md at master · AviAvni/database-learning-path · GitHub  
    https://github.com/AviAvni/database-learning-path/blob/master/topics/14-vector-search/reading-hnsw-paper.md
[29] Understanding Hierarchical Navigable Small Worlds (HNSW)  
    https://xiaofan.luan@zilliz.com/learn/hierarchical-navigable-small-worlds-HNSW
