# What is HyDE (Hypothetical Document Embeddings) in retrieval?

**HyDE (Hypothetical Document Embeddings)** is a zero-shot retrieval technique used in semantic search and Retrieval-Augmented Generation (RAG) to find relevant documents without requiring prior training on task-specific data or explicit relevance-labeled data [1, 2, 5].

### How HyDE Works

The HyDE process typically unfolds in two main steps:

1. **Hypothetical Document Generation:** When a user submits a search query, a language model (such as an instruction-following LLM) is used to generate a "fake" or hypothetical answer to that query [1, 2, 5]. Although this generated document is unreal and may contain inaccuracies or false details, it successfully captures the expected relevance patterns, terminology, and semantic context of a real answer [3, 5].
2. **Vector Embedding and Retrieval:** The hypothetical document is then converted into a vector embedding using an unsupervised encoder (such as a contrastively learned encoder like Contriever) [1, 5]. This embedding is placed into a vector space alongside real documents [1, 2]. The system then retrieves actual documents from the corpus based on vector similarity to the hypothetical document [1, 5]. The dense bottleneck of the encoder helps filter out any incorrect details present in the generated text while using the semantic neighborhood to anchor the search to the actual corpus [5].

### Advantages and Limitations

* **Versatility and Zero-Shot Performance:** Because it does not rely on training datasets or relevance labels, HyDE can generalize well across various tasks (such as web search, question answering, and fact verification) and multiple languages [2, 3, 5]. It often outperforms standard unsupervised dense retrievers and performs comparably to fine-tuned models [2, 5].
* **Computational and Latency Costs:** While HyDE enhances semantic relevance—particularly for complex prompts—it introduces notable computational overhead [6].
* **Enhancements:** To further optimize HyDE, recent studies explore combining it with traditional pseudo-relevance feedback (PRF) models—such as Rocchio—to better extract and weight expansion terms, thereby improving retrieval accuracy [4].

## Sources

[1] HyDE based semantic search enabled on the OpenAI forum - Forum f…  
    https://community.openai.com/t/hyde-based-semantic-search-enabled-on-the-openai-forum/361207
[2] Better RAG with HyDE - Hypothetical Document Embeddings - Zilliz…  
    http://zilliz.com/learn/improve-rag-and-information-retrieval-with-hyde-hypothetical-document-embeddings
[3] Better RAG with HyDE - Hypothetical Document Embeddings - Zilliz…  
    http://zilliz.com/learn/improve-rag-and-information-retrieval-with-hyde-hypothetical-document-embeddings
[4] Revisiting Feedback Models for HyDE  
    http://arxiv.org/abs/2511.19349v1
[5] Precise Zero-Shot Dense Retrieval without Relevance Labels  
    https://huggingface.co/papers/2212.10496
[6] Assessing RAG and HyDE on 1B vs. 4B-Parameter Gemma LLMs for Personal Assistants Integretion  
    http://arxiv.org/abs/2506.21568v1
[7] AutoMIR: Effective Zero-Shot Medical Information Retrieval without Relevance Labels  
    https://huggingface.co/papers/2410.20050
[8] Ask Twice, Search Once: Semantic Query Augmentation with a Weighted Retriever  
    http://arxiv.org/abs/2612.09303v2
