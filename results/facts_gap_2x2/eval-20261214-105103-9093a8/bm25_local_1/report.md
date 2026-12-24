# What is BM25, and what do its k1 and b parameters control?

BM25 is a bag-of-words retrieval function that ranks documents based on query terms appearing in each document regardless of their proximity [2]. It functions as a probabilistic ranking function widely used in information retrieval that assigns scores to documents based on their relevance to a query [7]. It is a family of scoring functions with slightly different components and parameters [5]. BM25 breaks the search query into individual terms and scores how well every document matches based on three main signals: term frequency, inverse document frequency, and document length normalization [2]. In simplified form, BM25 can be thought of as a sum of IDF multiplied by adjusted term frequency for each term [3]. The full BM25 formula includes tunable parameters k1 and b which make the model adaptable across different datasets and document types [2].

The parameter k1 controls how quickly term frequency saturates in the scoring calculation [7]. Specifically, k1 is the coefficient that determines the scale and shape of the sub linear term frequency normalization formula [1]. These tunable parameters allow the function to reduce the impact of very frequent terms and normalize for document length effectively [2]. Empirical studies suggest that while k1 is generally set to a term-independent constant, optimizing retrieval performance may require setting it in a term-specific way [1]. Default values such as k1=1.2 and b=0.75 are often inherited from Lucene but may be miscalibrated for short-text corpora like e-commerce catalogs [4]. Modifications like BM25F extend the original model to handle structured documents with multiple weighted fields [5].

## Sources

[1] Adaptive term frequency normalization for BM25  
    https://doi.org/10.1145/2063576.2063871
[2] What is BM25? Formula, Ranking Factors, and Example  
    https://www.paradedb.com/learn/search-concepts/bm25
[3] What is BM25? Formula, Ranking Factors, and Example  
    https://www.paradedb.com/learn/search-concepts/bm25
[4] joseperezaguera/tantivy-bm25-issue-401-data  
    https://github.com/joseperezaguera/tantivy-bm25-issue-401-data
[5] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
[6] Integrating the Probabilistic Models BM25/BM25F into Lucene  
    http://arxiv.org/abs/0911.5046
[7] What " binary selection" exists in BM25?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/130836/what-binary-selection-exists-in-bm25
[8] Document Major Construction of BM25 Postings in leCore  
    https://doi.org/10.5281/zenodo.23520786
