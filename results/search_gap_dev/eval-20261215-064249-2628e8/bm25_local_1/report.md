# What is BM25, and what do its k1 and b parameters control?

BM25, also called Okapi BM25 or Best Match 25, is a probabilistic ranking function used by search engines and information retrieval systems to estimate how relevant a document is to a given query [1]. It belongs to the broader Probabilistic Relevance Framework developed in the 1970s and 1980s by Stephen Robertson, Karen Sparck Jones, and collaborators [3]. It measures term frequency and document relevance more accurately than the traditional TF-IDF approach [14]. The algorithm computes a relevance score using three main components: Term Frequency (TF), Inverse Document Frequency (IDF), and Document Length Normalization [12].

The parameter `k₁` controls term-frequency saturation [1]. Higher values of `k₁` give more weight to repeated terms [2]. Lower values flatten the curve faster, treating a term's second occurrence almost as valuable as its tenth [4]. Setting `k₁ = 0` reduces the term-frequency factor to a binary indicator, recovering the Binary Independence Model [1]. Very large `k₁` causes BM25 to behave like raw tf-idf with no saturation [1]. The default `k₁ = 1.2` sits at the low end of the range reported as reasonably good across many experiments (`1.2 < k₁ < 2`) [3]. When `k₁` is increased, the term-frequency saturation slows down, meaning raw counts matter more [3]. Conversely, a lower `k₁` forces rapid saturation [4]. If `k₁` is set to infinity, the term frequency impact becomes linear with no saturation [4].

The parameter `b` controls length normalization [2]. A value of `b = 0` disables length normalization entirely [1]. A value of `b = 1` applies length normalization fully [1]. Increasing `b` imposes a stronger penalty on long documents [3]. This adjustment levels the playing field because longer documents naturally have higher raw term frequencies but are not inherently more relevant [2]. The default `b = 0.75` is a compromise that works well on mixed collections [1]. Homogeneous corpora often prefer lower `b`, while corpora that span several orders of magnitude in length favor values close to `1` [1]. Verbose articles benefit from higher `b`, while short product titles may need lower `b` [2]. Documents touching on several different topics in a broad way often benefit by choosing a larger `b` so that irrelevant topics are penalized [8].

Both parameters are tuning knobs that control how much term frequency matters and how much document length should be penalized in relevance scoring [6]. They allow precise calibration to specific collections [2]. Optimal values depend on the type of documents and queries [1]. Domain-specific adjustments are essential, as optimal parameters vary by corpus characteristics [14]. In collections with highly varied document lengths, higher `b` values enhance normalization to prevent bias toward longer documents [3]. While most production systems use defaults of `k₁=1.2` and `b=0.75`, these often need adjustment based on corpus statistics and search goals [7]. Changing `k₁` and `b` at query time is one of the most powerful levers for tuning search quality without reindexing [7].

## Sources

[1] BM25 (Okapi BM25) | AI Wiki  
    https://aiwiki.ai/wiki/bm25
[2] What is BM25? The Okapi Ranking Algorithm Explained | Inference Systems  
    https://inferensys.com/glossary/semantic-search-and-entity-recognition/bm25-algorithm/bm25-okapi-bm25
[3] https://aiwiki.ai/wiki/bm25/raw  
    https://aiwiki.ai/wiki/bm25/raw
[4] k1 Parameter in BM25: Term Frequency Saturation  
    https://inferensys.com/glossary/semantic-search-and-entity-recognition/bm25-algorithm/k1-parameter
[5] BM25 Ranking 2D: Understanding the Probabilistic Search  
    https://www.mysimulator.uk/articles/bm25-ranking-2d-understanding-the-probabilistic-search-algorithm/
[6] BM25 formula: k1 and b parameters | Hybrid Search Advanced Course | The ...  
    https://theneuralbase.com/hybrid-search/learn/advanced/bm25-formula-k1-and-b-parameters/
[7] BM25 formula: k1 and b parameters | Hybrid Search Advanced Course | The Neural Base  
    https://theneuralbase.com/hybrid-search/learn/advanced/bm25-formula-k1-and-b-parameters
[8] Practical BM25 - Part 3: Considerations for Picking b and k1 in ...  
    https://www.elastic.co/blog/practical-bm25-part-3-considerations-for-picking-b-and-k1-in-elasticsearch
[9] Practical BM25 - Part 3: Considerations for Picking b and k1 in ...  
    https://www.elastic.co/blog/practical-bm25-part-3-considerations-for-picking-b-and-k1-in-elasticsearch
[10] Practical BM25 - Part 3: Considerations for Picking b and k1 in ...  
    https://www.elastic.co/blog/practical-bm25-part-3-considerations-for-picking-b-and-k1-in-elasticsearch
[11] Mastering BM25: How to Tune Search Relevance in Large‑Scale Indexes  
    https://martinuke0.github.io/posts/2026-10-05-mastering-bm25-how-to-tune-search-relevance-in-largescale-indexes/
[12] What is BM25 (Best Matching 25) Algorithm - GeeksforGeeks  
    https://www.geeksforgeeks.org/nlp/what-is-bm25-best-matching-25-algorithm/
[13] Okapi BM25 - Wikipedia  
    https://en.wikipedia.org/wiki/Okapi_BM25
[14] Okapi BM25 — Grokipedia  
    https://grokipedia.com/page/Okapi_BM25
[15] Okapi BM25: a non-binary model  
    https://nlp.stanford.edu/IR-book/html/htmledition/okapi-bm25-a-non-binary-model-1.html#bm25-1
[16] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
