# How does the HNSW index find approximate nearest neighbours in a vector database?

The Hierarchical Navigable Small World (HNSW) index finds approximate nearest neighbors (ANN) by utilizing a fully graph-based, multi-layer structure built from nested subsets of stored elements [1].

The mechanism works through the following structural and operational principles:

* **Graph Structure and Hierarchy:** Each vector is represented as a node connected to its nearest neighbors via bidirectional edges to form a navigable graph [3]. HNSW organizes these nodes into a multi-layer hierarchical structure (a set of proximity graphs) [1]. The top layers contain fewer nodes with long-range connections for coarse navigation, while the lower layers are progressively denser with short-range connections [3].
* **Layer Assignment:** The maximum layer in which any given element is present is determined randomly using an exponentially decaying probability distribution [1]. This design separates links by their characteristic distance scales, closely resembling skip-list structures and enabling logarithmic complexity scaling [1].
* **Traversal-Based Search:** A query begins at an entry point in the topmost layer [1, 3]. The search algorithm traverses ("jumps") through neighboring nodes, progressively zooming in on the region of interest as it moves down through the hierarchical layers [3].
* **Performance and Trade-offs:** By starting the search from the upper layers and taking advantage of scale separation, HNSW achieves high performance and logarithmic complexity scaling compared to traditional Navigable Small World (NSW) structures [1]. Additionally, employing a heuristic to select proximity graph neighbors boosts performance at high recall and with highly clustered data [1]. Overall, HNSW trades a small, measurable amount of recall for massive speed gains in large-scale vector similarity searches [3].

## Sources

[1] Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs  
    http://arxiv.org/abs/1603.09320v4
[2] Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs  
    https://huggingface.co/papers/1603.09320
[3] Fast Approximate Search: HNSW - Qdrant  
    https://qdrant.tech/course/beginners/module-2/hnsw/
[4] A Comparative Study of HNSW Implementations for Scalable Approximate Nearest Neighbor Search  
    https://doi.org/10.36227/techrxiv.175321947.71782908/v1
[5] Approximate Nearest Neighbor Search using HNSW Index  
    https://docs.vespa.ai/en/approximate-nn-hnsw.html
[6] asad-mj/micro-vectordb  
    https://github.com/asad-mj/micro-vectordb
[7] Rewind-HNSW: Memory-Efficient Rewindable HNSW  
    https://arxiv.org/abs/2612.03064
[8] REWEAVE: Online Learning for Workload-Adaptive HNSW Indexes  
    https://arxiv.org/abs/2611.16060
[9] hyperskill-content/further-steps-with-qdrant  
    https://github.com/hyperskill-content/further-steps-with-qdrant
[10] comptech-winter-school/image-finder  
    https://github.com/comptech-winter-school/image-finder
[11] kunal190399/collectible-visual-search  
    https://github.com/kunal190399/collectible-visual-search
[12] shaebaratheon/vector-index-ann-engine  
    https://github.com/shaebaratheon/vector-index-ann-engine
[13] whoashish115/wintergreen  
    https://github.com/whoashish115/wintergreen
