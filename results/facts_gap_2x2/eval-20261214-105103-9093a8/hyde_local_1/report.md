# What is HyDE (Hypothetical Document Embeddings) in retrieval?

HyDE, which stands for Hypothetical Document Embeddings, is a technique used in semantic search to find documents based on similarities in semantic embedding [1]. It is a zero-shot learning technique, meaning it can make predictions about data it has not been trained on [1]. In the context of search, HyDE works by generating a hypothetical answer to a query using a language model [1]. This hypothetical answer is then embedded into a vector space, similar to how real documents are embedded [1]. When a search query comes in, similar real documents are retrieved based on vector similarity to the hypothetical document [1]. Specifically, HyDE uses an LLM to create a hypothetical answer to a query, which is turned into a vector embedding and placed in the same space as real documents [2]. When you search for something, the system finds real documents that best match this hypothetical answer [2]. To address the difficulty of creating effective fully zero-shot dense retrieval systems when no relevance label is available, HyDE first zero-shot instructs an instruction-following language model to generate a hypothetical document given a query [5]. The generated document captures relevance patterns but is unreal and may contain false details [5]. Then, an unsupervised contrastively learned encoder encodes the document into an embedding vector [5]. This vector identifies a neighborhood in the corpus embedding space, where similar real documents are retrieved based on vector similarity [5]. This second step grounds the generated document to the actual corpus, with the encoder's dense bottleneck filtering out the incorrect details [5]. For medical information retrieval, a novel approach called Self-Learning Hypothetical Document Embeddings (SL-HyDE) was introduced to tackle issues arising from the lack of relevance-labeled data [6]. SL-HyDE leverages large language models as generators to generate hypothetical documents based on a given query [6]. These generated documents encapsulate key medical context, guiding a dense retriever in identifying the most relevant documents [6]. The self-learning framework progressively refines both pseudo-document generation and retrieval, utilizing unlabeled medical corpora without requiring any relevance-labeled data [6]. Recent approaches have also evaluated whether leveraging feedback algorithms such as Rocchio to extract and weight expansion terms can substantially improve HyDE's effectiveness [3]. Other studies note that while HyDE enhances semantic relevance—particularly for complex physics prompts—it incurs an increase in response time and a non-negligible hallucination rate in personal-data retrieval compared to RAG [4]. Scaling model size magnifies HyDE's computational overhead and variability, positioning RAG as the pragmatic choice for on-device personal assistants powered by small-scale LLMs [4]. HyDE significantly outperforms the state-of-the-art unsupervised dense retriever Contriever and shows strong performance comparable to fine-tuned retrievers across various tasks and languages [5].

## Sources

[1] HyDE based semantic search enabled on the OpenAI forum - Forum f…  
    https://community.openai.com/t/hyde-based-semantic-search-enabled-on-the-openai-forum/361207
[2] Better RAG with HyDE - Hypothetical Document Embeddings - Zilliz…  
    http://zilliz.com/learn/improve-rag-and-information-retrieval-with-hyde-hypothetical-document-embeddings
[3] Revisiting Feedback Models for HyDE  
    http://arxiv.org/abs/2511.19349v1
[4] Assessing RAG and HyDE on 1B vs. 4B-Parameter Gemma LLMs for Personal Assistants Integretion  
    http://arxiv.org/abs/2506.21568v1
[5] Precise Zero-Shot Dense Retrieval without Relevance Labels  
    https://huggingface.co/papers/2212.10496
[6] AutoMIR: Effective Zero-Shot Medical Information Retrieval without Relevance Labels  
    https://huggingface.co/papers/2410.20050
[7] Okapi BM25  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Okapi_BM25
[8] Query Attribute Modeling: Improving search relevance with Semantic Search and Meta Data Filtering  
    https://huggingface.co/papers/2508.04683
