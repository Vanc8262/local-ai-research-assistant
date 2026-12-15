# How does the HNSW index find approximate nearest neighbours in a vector database?

Hierarchical Navigable Small World (HNSW) is an algorithm designed to find items similar to a query item in a large collection without comparing the query with every item one by one [5]. Searching an HNSW graph involves descending through its layers one at a time, starting with a fast, low-effort walk through the sparse upper layers and finishing with a more thorough, wider search once the query reaches the dense base layer [1]. The core idea relies on the small-world phenomenon, where any two nodes in certain networks can be reached in surprisingly few hops [2]. Instead of comparing a query against every vector, which could require millions of comparisons, HNSW exploits this principle to make approximately 100 comparisons [2]. A simple navigable small-world graph connects each vector to its nearest neighbors and starts search at a random entry point, but this approach has a problem where the greedy walk can get stuck in a region that is locally optimal but globally suboptimal [2]. HNSW solves this issue with a hierarchy consisting of multiple layers of the same graph, each progressively sparser [2]. Higher layers contain fewer nodes and provide long-range "highways" for fast traversal, while lower layers are denser [7]. As the name suggests, HNSW searches a layered hierarchical graph to quickly identify neighborhoods of similar points to a given query vector [6]. Each node in the index belongs to a random layer drawn from an exponential distribution, and higher layers contain fewer nodes [7]. During the search process, the algorithm descends through these layers to refine the candidate set until it finds the approximate nearest neighbours [1]. Graph-based indexes utilizing this method have established themselves as the overwhelmingly dominant paradigm for efficient and scalable approximate near-neighbor search over vector embeddings [6].

## Sources

[1] How does HNSW search a graph, step by step?  
    https://hierarchicalnavigablesmallworld.com/docs/algorithms-and-theory/search-algorithm/
[2] HNSW Explained - Spector Documentation  
    https://spectrayan.github.io/spector/deep-dives/hnsw-explained/
[3] Hierarchical navigable small world - Wikipedia  
    https://en.wikipedia.org/wiki/Hierarchical_navigable_small_world
[4] Approximate Nearest Neighbor Search using HNSW Index  
    https://docs.vespa.ai/en/approximate-nn-hnsw.html
[5] Down with the Hierarchy: The 'H' in HNSW Stands for "Hubs"  
    https://arxiv.org/html/2412.01940v3
[6] Down with the Hierarchy: The 'H' in HNSW Stands for "Hubs"  
    https://arxiv.org/abs/2412.01940v3
[7] Building a Pure-Python HNSW Index from Scratch  
    https://martinuke0.github.io/posts/2026-11-16-building-a-pure-python-hnsw-index-from-scratch/
[8] Multimodal Hybrid Retrieval-Augmented Generation for Scientific ...  
    https://arxiv.org/pdf/2607.24799
