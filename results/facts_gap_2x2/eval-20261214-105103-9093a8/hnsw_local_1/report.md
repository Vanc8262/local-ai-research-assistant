# How does the HNSW index find approximate nearest neighbours in a vector database?

HNSW (Hierarchical Navigable Small World) is a graph-based approach designed for approximate K-nearest neighbor search that enhances performance and scalability through a multi-layer hierarchical structure [2]. Each vector is a node connected to its nearest neighbors by bidirectional edges, forming a navigable graph [1]. The index incrementally builds a multi-layer structure consisting from hierarchical sets of proximity graphs representing nested subsets of stored elements [2]. Elements are placed in layers such that the maximum layer containing an element is selected randomly with an exponentially decaying probability distribution [2]. This construction allows the resulting graphs to resemble previously studied Navigable Small World structures while ensuring links are separated by their characteristic distance scales [2]. The top layer of the graph contains few nodes with long-range connections, whereas lower layers are denser with short-range connections [1]. Search operations begin at the top layer, where the algorithm "jumps" through neighbors to zoom in on the region of interest before descending to subsequent layers [1]. Starting the search from the upper layer combined with utilizing scale separation boosts performance compared to non-hierarchical NSW structures and enables logarithmic complexity scaling [2]. The algorithm trades some recall for massive speed gains when searching millions of vectors instead of computing similarity against every single one via brute force [1]. Tunable parameters such as m, ef_construct, and hnsw_ef exist to balance search speed, recall, memory usage, and indexing time [1]. In high-dimensional datasets, a flat navigable small world graph can retain latency and recall performance essentially identical to the original HNSW algorithm but with less memory overhead because a well-connected highway of hub nodes performs the same function as the hierarchical layers [8]. When versioning support is required for evolving collections, Rewind-HNSW stores each vector and its latest adjacency list only once, rolling back to older versions on demand using reverse deltas that store older adjacency lists as differences from newer ones [3]. Each historical query traverses exactly the graph of its target version, which requires that version's topology rather than just the visible vectors [4].

## Sources

[1] Fast Approximate Search: HNSW - Qdrant  
    https://qdrant.tech/course/beginners/module-2/hnsw/
[2] Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs  
    https://huggingface.co/papers/1603.09320
[3] Rewind-HNSW: Memory-Efficient Rewindable HNSW  
    http://arxiv.org/abs/2612.03064v1
[4] Rewind-HNSW: Memory-Efficient Rewindable HNSW  
    https://arxiv.org/abs/2612.03064
[5] Question about Vector Search: Cosine Search vs. HNSW  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/45917/question-about-vector-search-cosine-search-vs-hnsw
[6] Approximate Nearest Neighbor Search using HNSW Index  
    https://docs.vespa.ai/en/approximate-nn-hnsw.html
[7] HNSW: meaning of "length scale" and "characteristic radius"  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/454680/hnsw-meaning-of-length-scale-and-characteristic-radius
[8] Down with the Hierarchy: The 'H' in HNSW Stands for "Hubs"  
    http://arxiv.org/abs/2412.01940v3
[9] Down with the Hierarchy: The ‘H’ in HNSW Stands for “Hubs”  
    https://doi.org/10.1007/978-3-032-21324-2_3
[10] comptech-winter-school/image-finder  
    https://github.com/comptech-winter-school/image-finder
[11] UNIFY: Unified Index for Range Filtered Approximate Nearest Neighbors Search  
    https://doi.org/10.14778/3717755.3717770
[12] kunal190399/collectible-visual-search  
    https://github.com/kunal190399/collectible-visual-search
