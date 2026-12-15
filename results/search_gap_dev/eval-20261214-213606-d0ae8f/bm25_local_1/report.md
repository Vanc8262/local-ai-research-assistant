# What is BM25, and what do its k1 and b parameters control?

BM25, also known as Best Matching 25 or Okapi BM25, is a probabilistic ranking function widely used in information retrieval to assign scores to documents based on their relevance to a query [1]. It functions as an enhancement of the TF-IDF model that incorporates term frequency saturation and document length normalization to improve retrieval performance [1]. The algorithm ranks a set of documents based on query terms appearing in each document regardless of their proximity within the document [6]. Its fuller name includes the reference to the Okapi information retrieval system implemented at London's City University in the 1980s and 1990s [5].

The parameter $k_1$ controls the term frequency saturation curve within the BM25 formula [2]. It dictates how quickly the score contribution from additional term occurrences plateaus, balancing the influence of term frequency against document length normalization [2]. A higher $k_1$ value allows term frequency impact to become linear with no saturation, whereas a lower value forces rapid saturation so that a term's second occurrence is treated almost as valuable as its tenth [2]. Typical default values for $k_1$ range around 1.2 to 2, though valid ranges can extend from 0 to infinity or typically 0 to 3 depending on the implementation [1][2]. Setting $k_1$ to 0 ignores term frequency entirely, resulting in binary term presence only [2]. Setting $k_1$ to infinity makes term frequency impact linear without any saturation [2]. Testing $k_1$ values between 0.5 and 2.5 allows tuning the system to prefer exact matches over repetition or to reward repetition heavily, respectively [4].

The parameter $b$ controls the degree of document length normalization in the BM25 scoring function [2]. A typical default value for $b$ is 0.75, which represents a balance where long documents are weighted with higher term frequencies but penalized for their length [1][4]. Setting $b$ to 0 disables length normalization, giving long documents an unfair advantage if they contain repeated terms [2]. Choosing a larger $b$ value benefits documents that touch on several different topics broadly by penalizing irrelevant topics more strongly [3]. Conversely, smaller $b$ values might favor concise, focused documents [4].

Together, $k_1$ and $b$ act as tuning knobs that control how much term frequency matters and how much document length should be penalized in relevance scoring [4]. They allow the algorithm to solve problems faced by raw term frequency models, such as unfairly scoring long documents like technical manuals or research papers that naturally contain more word repetitions [4]. The optimal values for these parameters depend heavily on corpus characteristics and the specific retrieval framework being used [4]. Most production systems, including Elasticsearch 8.x+, Pinecone, and Qdrant, use $k_1=1.2$ and $b=0.75$ as defaults [4]. However, picking these parameters generally is not the first step when users are struggling to find documents quickly; other techniques like boosting exact phrases or adding synonyms are often tried first [3]. Ultimately, one should test any parameters set because relevance is tightly bound to having similar documents with similar language and structure in the same index [3].

## Sources

[1] BM25 Explained: How the Ranking Function Works, with Python Code  
    https://learncodecamp.net/bm-25/
[2] k1 Parameter in BM25: Term Frequency Saturation  
    https://inferensys.com/glossary/semantic-search-and-entity-recognition/bm25-algorithm/k1-parameter
[3] Practical BM25 - Part 3: Considerations for Picking b and k1 in ...  
    https://www.elastic.co/blog/practical-bm25-part-3-considerations-for-picking-b-and-k1-in-elasticsearch
[4] BM25 formula: k1 and b parameters | Hybrid Search Advanced Course | The ...  
    https://theneuralbase.com/hybrid-search/learn/advanced/bm25-formula-k1-and-b-parameters/
[5] Okapi BM25 - Wikipedia  
    https://en.wikipedia.org/wiki/Okapi_BM25
[6] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
[7] Using BM25 to rank words  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/75839/using-bm25-to-rank-words
[8] What " binary selection" exists in BM25?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/130836/what-binary-selection-exists-in-bm25
