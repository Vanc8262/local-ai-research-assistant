# Referee calibration extra pairs x001-x060 (bench v1, middle rule, holdout only)

60 new pairs for the holdout, none in calibration_v1.csv. Labels go in the `label` column of `calibration_v1_extra.csv`.

**Rule (agreed 2026-11-29):** judge only against the passages of this one source, not against what you know is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A sentence whose main point isn't in this source (including remarks about what other sources say) is `not_supported`. `unclear` only when you can't tell.


## x001: source [1] HyDE for RAG Explained: How Hypothetical Document Embeddings Boost ...

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** It bridges the semantic gap between a short question and a detailed answer .

> marily carbon dioxide from fossil fuel combustion, deforestation, and industrial processes…” (detailed paragraph) The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer , then searching for documents similar to that expanded answer. 2. How HyDE Works – The Magic Behind It Let me break down HyDE’s three-step process: Query Expansion : Take your question and use an AI model to generate a detailed hypothetical document that would answer your question Embedding : Convert this hypothetical document into a vector (numerical representation) Retrieval : Search for real documen

>  prompt styles alternative_prompt = PromptTemplate( input_variables = [ "question" ], template = """You are an expert researcher. A student asks: ' {question} ' Write a comprehensive paragraph that fully answers this question, including: - The main answer - Supporting details - Context and background - Relevant examples Answer:""" ) Continue Reading

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with 

> s page Continue reading ▸ 1. Python 0 / 85 ▸ 2. SQL 0 / 75 ▸ 3. Data Engineering 0 / 47 ▸ 4. Machine Learning 0 / 56 ▸ 5. Generative AI and NLP 0 / 111 ▼ Gen AI Ollama Tutorial Simple RAG Explained Hypothetical

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM B

> nue reading ▸ 1. Python 0 / 85 ▸ 2. SQL 0 / 75 ▸ 3. Data Engineering 0 / 47 ▸ 4. Machine Learning 0 / 56 ▸ 5. Generative AI and NLP 0 / 111 ▼ Gen AI Ollama Tutorial Simple RAG Explained Hypothetical

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM Build a BPE T

> blem We’re Solving Let me paint you a picture. You have a collection of documents and you ask: “What causes climate change?” Traditional search systems take your short question and try to match it against long, detailed documents. It’s like trying to find a needle in a haystack when you’re not even sure what the needle looks like. Here’s what usually happens: Your query: “What causes climate change?” (5 words) Document content: “Climate change results from increased greenhouse gas emissions, primarily carbon dioxide from fossil fuel combustion, deforestation, and industrial processes…” (detailed paragraph) The semantic gap between your short question and the detailed answer creates mismatche

> cial intelligence. It addresses specific problems by... #> ---------------------------------------- #> Result 3: engine that drives countless modern applications. At its core, #> financial applications of ml relies on statistical learning #> principles. Algorithms iteratively uncover patterns, relationships, or #> decisi... #> ---------------------------------------- You’ll often see that HyDE retrieves more relevant and comprehensive documents because it’s matching against a detailed answer rather than a short question. 11. Advanced: Creating a Complete HyDE function For more complex applications, you might want to wrap everything in a class. Here’s how you could structure it: def answer_qu


## x002: source [6] Difference in different quantization methods · ggml-org/llama.cpp ...

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Q5\_K\_M is described as "medium, low quality loss - recommended" .

> ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua

> er using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high quality loss 12 or Q3_K_M : 3.06G, +0.2437 ppl @ 7B - very small, very high quality loss 13 or Q3_K_L : 3.35G, +0.1803 ppl @ 7B - small, substantial quality loss 15 or Q4_K : alias for Q4_K_M 14 or Q4_K_S : 3.56G, +0.1149 ppl @ 7B - small, significant quality loss 15 or Q4_K_M : 3.80G, +0.0535 ppl @ 7B - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - larg

>  - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

> y loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high quality
...
ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substanti

> ts a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua
...
his question because the q8_0 version almost takes up as much space as the f16 

> und here: #1684 View full answer Replies: 4 comments · 10 replies Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply edited Uh oh! There was an error while loading. Please reload
...
 - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extre


## x003: source [5] What is a Hierarchical Navigable Small World - MongoDB

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** It constructs a hierarchical graph structure to enable efficient ANN search through a multi-layered graph , , , , .

> a small number of hops based on an entry point. By carefully organizing the data points and creating connections between them, HNSW ensures that the search process can efficiently traverse the dataset, even in high-dimensional spaces. How to build an HNSW HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph theory to navigate large datasets quickly and accurately by creating a hierarchical system where each level acts as a simplified overview of the one below it. Building an HNSW involves three major steps: constructing the HNSW index, querying vectors, and performing vector searches. HNSW i

> dimensional spaces. How to build an HNSW HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph theory to navigate large datasets quickly and accurately by creating a hierarchical system where each level acts as a simplified overview of the one below it. Building an HNSW involves three major steps: constructing the HNSW index, querying vectors, and performing vector searches. HNSW i
...
r experience, improve content discoverability, and boost SEO efforts. By implementing a logical and intuitive hierarchical structure, businesses can make it easier for users to navigate complex information and 

> earch for results similar to a selected product, search for images, etc. Investing time and effort into understanding and implementing a HNSW-based solution can lead to significant growth opportunit

HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph ...
...
ll worlds are used for high-dimensional similarity search and stand out due to their ability to efficiently find the nearest neighbors in large, multi-dimensional datasets. Hierarchical navigable small worlds were first introduced in a 2016 HNSW paper and have multiple implementations, including one in the Apache Lucene project. HNSW o

>  search for results similar to a selected product, search for images, etc. Investing time and effort into understanding and implementing a HNSW-based solution can lead to significant growth opportunities for your business. Learn more about HNSW and leverage the power of MongoDB Atlas Vector Search for performing semantic search with ANN queries that use the HNSW algorithm. Get Started With MongoDB Atlas Try Free

HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph ...
...
ll worlds are used for high-dimensional similarity search and stand out due to their ability to efficiently find the nea

> d, navigable, small world network. This structure allows for remarkably quick and accurate searches, even in vast, high-dimensional data spaces, mainly by use of skip lists. Its foundations relate to approximate nearest neighbors (ANN). ANNs are often used in vector similarity se
...
a small number of hops based on an entry point. By carefully organizing the data points and creating connections between them, HNSW ensures that the search process can efficiently traverse the dataset, even in high-dimensional spaces. How to build an HNSW HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph theo

> ll worlds are used for high-dimensional similarity search and stand out due to their ability to efficiently find the nearest neighbors in large, multi-dimensional datasets. Hierarchical navigable small worlds were first introduced in a 2016 HNSW paper and have multiple implementations, including one in the Apache Lucene project. HNSW operates by creating a multi-layered graph structure where each layer is a simplified, navigable, small world network. This structure allows for remarkably quick and accurate searches, even in vast, high-dimensional data spaces, mainly by use of skip lists. Its foundations relate to approximate nearest neighbors (ANN). ANNs are often used in vector similarity se


## x004: source [5] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** This makes it approximately 16.5% larger than `Q4_K_M` and achieves roughly a 65% size reduction from FP16 .

> Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7036 divided by 4.8944.

In concrete terms, that is 0.81 GB more for an 8B model, 1.41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] The practical rule follows from those numbers. If moving from Q4\_K\_M to Q5\_K\_M forces any layers off the GPU, stay on Q4\_K\_M, because layers that spill to system RAM should cost far more speed than the gap between the two quants. If both fit comfortably, Q5\_K\_M is a cheap upgrade by llama.cpp's 6.5% figure, but not on my M1, where it generated 38.31 tokens per second against 50.12. On Apple Silicon I would run both files through `llama-bench` before settling on Q5\_K\_M, and keep [...] The number is the base bit width. `Q4` stores most weights in 4 bits, `Q5` in 5 bits, `Q8` in 8 bits. The `K` marks a K-quant, the super-block scheme introduced in llama.cpp pull request #1684. In that design, the `Q4_K` type packs 8 blocks of 32 weights with 6-bit scales and minimums, which works out to 4.5 bits per weight; `Q5_K` uses the same layout at 5.5 bits per weight.

`Q4`
`Q5`
`Q8`
`K`
`Q4_K`
`Q5_K`


## x005: source [1] SHAP values via sparse Fourier representation

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** In the second stage, a closed-form formula can be introduced to compute SHAP values exactly using the Fourier representation, which linearizes the computation into a simple summation and is amenable to parallelization .

> resentations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation into a simple summation and is amenable to parallelization. As the Fourier approximation is computed only once, our method enables amortized SHAP value computation, achieving significant speedups over existing methods and a tunable trade-off between efficiency and precision.
...
[2410.06300v3] SHAP values via sparse Fourier representation Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Machine Learning arXiv:2410.

> DF HTML (experimental) Abstract: SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation into a simple summation and is amenable to parallelization. As the F

> lues are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation into a simple summation and is amenable to parallelization. As the F

SHAP (SHapley Additive exPlanations) values are a widely used method f

> closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation into a simple summation and is amenable to parallelization. As the F

SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em ex

> a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation, that ``linearizes'' the computation into a simple summation and is amenable to parallelization. As the Fourier approximation is computed only once, our method enables amortized SHAP value computation, achieving significant speedups over existing methods and a tunable trade-off between efficiency and precision. Comments: Published in 39th Conference on Neural Information Processing Systems (NeurIPS 2025) Subjects: Machine Learning (cs.LG) Cite as: arXiv:2410.06300 [cs.LG] (or arXiv:2410.06300v3 [cs.LG] for this version) https://doi.org/10.48550/arXiv.2410.06300 Focus to learn more arXiv-issued DOI 

> lue for arXiv's community? Learn more about arXivLabs . Which authors of this paper are endorsers? | Disable MathJax ( What is MathJax? )

SHAP (SHapley Additive exPlanations) values are a widely used method for local feature attribution in interpretable and explainable AI. We propose an efficient two-stage algorithm for computing SHAP values in both black-box setting and tree-based models. Motivated by spectral bias in real-world predictors, we first approximate models using compact Fourier representations, exactly for trees and approximately for black-box models. In the second stage, we introduce a closed-form formula for {\em exactly} computing SHAP values using the Fourier representation


## x006: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** The two critical parameters that control BM25's behavior are `k1` and `b` .

> erlap and BM25 scores zero, however perfect the answer. Embeddings exist precisely to bridge that gap. Embeddings' blindness runs the other way: they compress wording into meaning, so two strings that differ by one critical token, E4022 versus E4023 , land almost on top of each other in vector space. The exactness BM25 lives on is the very thing dense encoders smooth away. Real query logs contain both query types, interleaved and unannounced. That is why the honest answer to "BM25 or embeddings?" is almost always both. Run them in parallel, then fuse with Reciprocal Rank Fusion , which combines rankings by position rather than score. That last distinction is load-bearing: BM25 scores are unb

> trieval. 02 What is the difference between BM25 and TF-IDF? They share the same ingredients, term frequency and inverse document frequency, but BM25 fixes classic TF-IDF's two worst behaviours. First, saturation: in BM25 a term's contribution flattens after a few occurrences instead of growing linearly, so keyword stuffing stops paying. Second, tunable length normalisation: the b parameter explicitly controls how much long documents are discounted, rather than the incidental normalisation TF-IDF variants apply. In practice BM25 is simply the better-calibrated evolution, which is why Lucene replaced TF-IDF scoring with it as the default in 2016. 03 Is BM25 still relevant now that embeddings e

> will be able to: Read the BM25 formula and say what every symbol is doing there Explain term-frequency saturation and length normalisation from intuition, not memory Say what k1 and b control, what the defaults are, and when touching them is justified Run BM25 in Python with bm25s and tune it in Elasticsearch Predict which queries BM25 wins, which embeddings win, and why hybrid beats both Avoid the fusion mistake that quietly breaks hybrid search scores What you'll be able to do Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation Read the full formula and map each part to one of those three ideas Describe why k1 caps a term's contribution and what b=0 a

> ct identifiers, names and domain jargon, it remains brutally hard to beat. The intuition in three ideas # Strip the formula away and BM25 is three common-sense claims about relevance, each fixing a failure of the one before. Idea one: count the matches. A document mentioning your query term five times is probably more about it than a document mentioning it once. This is raw term frequency, and alone it is naive: a document repeating "python" two hundred times is spam, not two hundred times more relevant. Idea two: rare words carry the signal. In a corpus about programming, the word "the" matches everything and tells you nothing, while "pgvector" matches little and tells you everything. Inver

> relevant. Idea two: rare words carry the signal. In a corpus about programming, the word "the" matches everything and tells you nothing, while "pgvector" matches little and tells you everything. Inverse document frequency (IDF) weights each term by how rare it is across the corpus, so scarce terms dominate the score. Idea three: long documents get a handicap. A 10,000-word document mentions everything a few times by sheer bulk. Without correction, long documents win every query. BM25 normalises by document length relative to the corpus average, so a short focused answer can outrank an encyclopedia chapter. Everything in the formula is one of these three ideas wearing mathematical clothes. He

> n words are still counted, they just weigh almost nothing. Now the whole function. It looks dense; it is the three ideas and two tuning knobs, nothing more. score ( D , Q ) = q i ​ ∈ Q ∑ ​ IDF ( q i ​ ) ⋅ f ( q i ​ , D ) + k 1 ​ ⋅ ( 1 − b + b ⋅ avgdl ∣ D ∣ ​ ) f ( q i ​ , D ) ⋅ ( k 1 ​ + 1 ) ​ The full BM25 score of document D for query Q: for each query term, rarity (IDF) times a saturating function of its frequency f(q_i, D), corrected for document length |D| against the corpus average avgdl. k1 and b are the only knobs. Dissect it left to right. The sum says a document earns score independently from each query term it contains; there is no notion of word order or meaning, which is both BM

> Your embeddings fumble error codes, SKUs and names, and the algorithm that catches them was published in 1994. How BM25 scores relevance, what k1 and b actually do, and why every serious retrieval stack still runs it next to vectors. That is exactly why they fumble the queries where meaning is not the point: exact codes, product SKUs, function names, rare names. And in 2026 it is not legacy. This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. * Say what `k1` and `b` control, what the defaults are, and when touching them is justified. * Run BM25 in Python with bm25s and tune it in Elasticsearch. * Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation. * Describe why k1 caps a term's contribution and what b=0 and b=1 mean. * Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch.


## x007: source [9] Giving LLMs too much RoPE: A limit on Sutton’s Bitter Lesson — Bradley C. Love

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** Models such as Llama (1/2/3), Mistral, Qwen (1/2/3), DeepSeek (V2/V3), Gemma (2/3), Phi (3/4), Yi, and GPT-NeoX all utilize RoPE .

> imal patterns to emerge during training. However, these embeddings are limited by a fixed maximum sequence length, hindering generalization to longer contexts. Current Generation Embeddings: Back to Human Priors State-of-the-art models like LLaMA, Qwen, and DeepSeek use Rotary Position Embeddings (RoPE) ( Su et al., 2021 ). RoPE applies fixed, relative rotations in attention, reintroducing a human prior of long-term decay (Fig. 2) while enabling length extrapolation—a key advantage for modern LLMs. This shift seems to step back from the data-driven ideal, suggesting that learning from data may not always be optimal, especially given practical constraints like context length. Figure 2: RoPE s

> r capture nuanced patterns but risks instability. Are these oscillations beneficial or artifacts? They are unlikely to capture hierarchical structure in text, as peaks and troughs do not align across model sizes and architectures, but the periodicity may help distinguish positions, especially at greater distances. Share

State-of-the-art models like LLaMA, Qwen, and DeepSeek use Rotary Position Embeddings (RoPE) (Su et al., 2021). RoPE applies fixed, relative rotations in attention, reintroducing a human prior of long-term decay (Fig. 2) while enabling length extrapolation—a key advantage for modern LLMs. This shift seems to step back from the data-driven ideal, suggesting that learning from

> Giving LLMs too much RoPE: A limit on Sutton’s Bitter Lesson — Bradley C. Love " Bradley C. Love Giving LLMs too much RoPE: A limit on Sutton’s Bitter Lesson Published on June 11, 2025 , by Xiaoliang Luo, Bradley C. Love Introduction Sutton’s Bitter Lesson ( Sutton, 2019 ) argues that machine learning breakthroughs, like AlphaGo, BERT, and large-scale vision models, rely on general, computation-driven methods that prioritize learning from data over human-crafted priors. Large language models (LLMs) based on transformer architectures exemplify this trend, scaling effectively with data and compute. Yet, positional embeddings—a key transformer component—seem to challenge this philosophy. Most e

> beddings to RoPE in modern LLMs highlights a trade-off between Sutton’s data-driven ideal and practical scalability. Learnable embeddings align with the Bitter Lesson but are limited by fixed context lengths, while RoPE’s fixed decay enables length extrapolation at the cost of reintroducing human priors. Both fixed (e.g., sinusoidal) and learnable embeddings exhibit periodic oscillations, but in fixed embeddings, these are a byproduct, with decay as the intended design. Their purpose remains unclear. Intriguingly, learnable embeddings’ oscillations suggest partial convergence with fixed methods, but models like GPT-2 (all sizes) and OPT-350M show exaggerated oscillations, raising concerns ab

> lear. Intriguingly, learnable embeddings’ oscillations suggest partial convergence with fixed methods, but models like GPT-2 (all sizes) and OPT-350M show exaggerated oscillations, raising concerns about potential degenerative solutions or training artifacts. In contrast, models like Galactica-6.7B and larger OPT (and the smallest OPT) variants display more desirable decay with oscillations that adapt to training data and model scale. This flexibility, absent in RoPE’s rigid structure, may better capture nuanced patterns but risks instability. Are these oscillations beneficial or artifacts? They are unlikely to capture hierarchical structure in text, as peaks and troughs do not align across 

> itter Lesson but are limited by fixed context lengths, while RoPE’s fixed decay enables length extrapolation at the cost of reintroducing human priors. Both fixed (e.g., sinusoidal) and learnable embeddings exhibit periodic oscillations, but in fixed embeddings, these are a byproduct, with decay [...] Absolute learnable positional embeddings, used in models like BERT, GPT-1, GPT-2, Galactica, and OPT, align with Sutton’s Bitter Lesson by assigning trainable vectors to each position, allowing the model to learn positional relationships from data. This data-driven approach avoids human priors, theoretically enabling optimal patterns to emerge during training. However, these embeddings are limi

> State-of-the-art models like LLaMA, Qwen, and DeepSeek use Rotary Position Embeddings (RoPE) (Su et al., 2021). RoPE applies fixed, relative rotations in attention, reintroducing a human prior of long-term decay (Fig. 2) while enabling length extrapolation—a key advantage for modern LLMs. This shift seems to step back from the data-driven ideal, suggesting that learning from data may not always be optimal, especially given practical constraints like context length. [...] The shift from absolute learnable positional embeddings to RoPE in modern LLMs highlights a trade-off between Sutton’s data-driven ideal and practical scalability. Learnable embeddings align with the Bitter Lesson but are limited by fixed context lengths, while RoPE’s fixed decay enables length extrapolation at the cost of reintroducing human priors. Both fixed (e.g., sinusoidal) and learnable embeddings exhibit periodic oscillations, but in fixed embeddings, these are a byproduct, with decay [...] Absolute learnable positional embeddings, used in models like BERT, GPT-1, GPT-2, Galactica, and OPT, align with Sutton’s Bitter Lesson by assigning trainable vectors to each position, allowing the model to learn positional relationships from data. This data-driven approach avoids human priors, theoretically enabling optimal patterns to emerge during training. However, these embeddings are limited by a fixed maximum sequence length, hindering generalization to longer contexts.


## x008: source [16] Which Python Version Should I Use in 2026? | Krishnamohan Productions

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** It is important to note that while Source suggests Python 3.14.x is the "latest stable Python release that includes official installers" in 2026, this statement contradicts the explicit claim in Source that Python 3.15 is the "latest stable release" with a 2026 publication date .

> vailability subject to change.

In 2026, the best Python version for most users is the latest stable Python release that includes official installers, which is Python 3.14.x. It offers the newest features, long-term support, strong library compatibility, and easy installation on Windows and macOS. Older versions like Python 3.11 and 3.10 are still usable in specific cases, but source-only security releases (such as Python 3.11.14) are not recommended for everyday use unless required for compliance or enterprise environments. [...] Python versions move through clear lifecycle stages:

 Active – New features and improvements
 Bugfix – Stability and performance updates
 Security-only – Only cri

> Which Python Version Should I Use in 2026? | Krishnamohan Productions ← Back to blog Which Python Version Should I Use in 2026? February 1, 2026 tech Python Python Versions 2026 Upgrade Guide 📌 Quick Summary In 2026 , the best Python version for most users is the latest stable Python release that includes official installers , which is Python 3.14.x . It offers the newest features, long-term support, strong library compatibility, and easy installation on Windows and macOS. Older versions like Python 3.11 and 3.10 are still usable in specific cases, but source-only security releases (such as Python 3.11.14) are not recommended for everyday use unless required for compliance or enterprise envi

> pful, consider supporting me directly. ☕ Buy Me a Coffee Quick and easy support 🇮🇳 Razorpay Indian users — UPI, cards, netbanking 💳 PayPal International — cards & PayPal Support This Blog As an Amazon Associate I earn from qualifying purchases. 🎮 Shop Gaming Consoles Latest PS5, Xbox & Nintendo deals 🎧 Gaming Headsets Top-rated audio for gaming 🖥️ PC Gaming Gear Keyboards, mice & accessories 💿 New Game Releases Browse latest video games 📚 Game Dev Books Learn game design & development Prices & availability subject to change.

In 2026, the best Python version for most users is the latest stable Python release that includes official installers, which is Python 3.14.x. It offers the newest feat

> sions are harder to install even though they are still technically supported. 🏆 Recommended Python Version in 2026 (Most Users) ✅ Python 3.14.x (Best Overall Choice) Python 3.14.x is the best Python version to use in 2026 for most people. Why this version stands out: Latest stable release Official Windows and macOS installers Full support from the Python community Compatible with modern frameworks and libraries Long remaining support lifetime If you are starting a new project in 2026, Python 3.14.x should be your default choice . 🪟 Which Python Version Should Windows Users Use? Windows users should prioritize: Installer-based releases Automatic PATH configuration Minimal setup complexity Bes

> ing security updates Shorter support lifetimes Choosing the right version upfront saves time and avoids unnecessary upgrades later. 🧠 Understanding Python’s Release Lifecycle Python versions move through clear lifecycle stages: Active – New features and improvements Bugfix – Stability and performance updates Security-only – Only critical security fixes End of life – No updates at all Once a version reaches security-only , Windows and macOS installers are discontinued. This is why some Python versions are harder to install even though they are still technically supported. 🏆 Recommended Python Version in 2026 (Most Users) ✅ Python 3.14.x (Best Overall Choice) Python 3.14.x is the best Python v

> 4.x should be your default choice . 🪟 Which Python Version Should Windows Users Use? Windows users should prioritize: Installer-based releases Automatic PATH configuration Minimal setup complexity Best choice for Windows (2026): Python 3.14.x – Windows 64-bit installer Avoid: Source-only releases Security-only patch versions Manual builds unless absolutely necessary Installer-based versions prevent common errors like “Python not recognized.” 🍎 Which Python Version Should macOS Users Use? macOS users often have multiple Python versions on their system, which can be confusing. Best choice for macOS: Python 3.14.x via official installer or Homebrew Why: System Python should not be modified Pyth

> In 2026, the best Python version for most users is the latest stable Python release that includes official installers, which is Python 3.14.x. It offers the newest features, long-term support, strong library compatibility, and easy installation on Windows and macOS. Older versions like Python 3.11 and 3.10 are still usable in specific cases, but source-only security releases (such as Python 3.11.14) are not recommended for everyday use unless required for compliance or enterprise environments. [...] Python versions move through clear lifecycle stages:

 Active – New features and improvements
 Bugfix – Stability and performance updates
 Security-only – Only critical security fixes
 End of life – No updates at all

Once a version reaches security-only, Windows and macOS installers are discontinued. This is why some Python versions are harder to install even though they are still technically supported.

## 🏆 Recommended Python Version in 2026 (Most Users) [...] ## 🐍 Why Python Version Choice Matters in 2026

Python continues to evolve quickly. Each year brings:

 New language features
 Performance improvements
 Security updates
 Changes in library support

Using the wrong Python version in 2026 can lead to:

 Installation problems
 Incompatible libraries
 Missing security updates
 Shorter support lifetimes

Choosing the right version upfront saves time and avoids unnecessary upgrades later.

## 🧠 Understanding Python’s Release Lifecycle


## x009: source [17] The GIL Is Finally Dead: Free-Threaded Python Is Production-Ready in 2026 | BirJob

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** This slowdown, initially around 40% in Python 3.13, has been significantly reduced to approximately 5-10% in Python 3.14 , .

>  instead of multiple threads. The free-threaded build isn't perfect today. But the trajectory is clear: single-threaded overhead dropped from 40% (3.13) to 5-10% (3.14). Package compatibility went from "almost completely broken" to 51% in one year. Every major framework and build tool is adding support. Phase III, making free-threading the default, isn't a question of if, but when. I think the practical inflection point will be Python 3.15 or 3.16. By then, the long tail of C extension packages will be ported, the single-threaded overhead will be further reduced, and web frameworks will have battle-tested their free-threaded code paths. That's when you'll see widespread production adoption. 

> n, funding work on both the CPython implementation and ecosystem compatibility. Quansight Labs led the community coordination effort , tracking package compatibility and helping maintainers port their C extensions. What Changed Between 3.13 and 3.14 Python 3.13 introduced the free-threaded build as experimental. It worked, but with caveats, roughly 40% single-threaded overhead , limited package compatibility, and no official support guarantees. Python 3.14 is a different story: Single-threaded overhead dropped from ~40% to 5-10%. The specializing adaptive interpreter (PEP 659) was re-enabled for free-threaded mode, and numerous optimizations across the interpreter brought the penalty down dr

> ed Python is workloads where: You have multiple CPU-bound tasks that can run in parallel The tasks don't heavily share mutable state The inter-thread communication overhead of multiprocessing was your bottleneck You need shared memory access between parallel tasks For I/O-bound web applications, the story is more nuanced. A Django benchmark with free-threaded Python 3.14 showed approximately 2x throughput improvement for request handling, real, but not transformative for most web apps that are already I/O-bound and scale fine with async. Ecosystem Readiness: The 51% Mark A year ago, when Python 3.13 shipped, the ecosystem was "almost completely broken" on the free-threaded build. Most pip in

> ded overhead means you're paying a cost even when you're not using threads. But none of that should obscure how significant this is. Python's GIL has been the single biggest complaint about the language for two decades. It's the reason every "Python vs. Go" or "Python vs. Rust" comparison includes the paragraph about concurrency. It's the reason data scientists write multiprocessing code with shared-memory hacks instead of simple threads. It's the reason Python web servers run multiple processes instead of multiple threads. The free-threaded build isn't perfect today. But the trajectory is clear: single-threaded overhead dropped from 40% (3.13) to 5-10% (3.14). Package compatibility went fro

> ing work in Baku? IT roles open in Baku Backend, ML, DevOps, data engineering — aggregated from job boards and direct company sites, updated daily. Free, no signup. See the openings Bloga qayıt

Here's the reality: the default Python 3.14 build still has the GIL. You have to explicitly install or build the free-threaded variant. Most packages are still catching up, 51% compatibility is progress, not parity. Web frameworks are cautiously optimistic but not recommending production use yet. And the 5-10% single-threaded overhead means you're paying a cost even when you're not using threads.

But none of that should obscure how significant this is. [...] A year ago, when Python 3.13 shipped, the

>  5-10% single-threaded overhead means you're paying a cost even when you're not using threads.

But none of that should obscure how significant this is. [...] A year ago, when Python 3.13 shipped, the ecosystem was "almost completely broken" on the free-threaded build. Most `pip install` commands failed on anything beyond the simplest packages.

As of early 2026, 183 out of the 360 most-downloaded packages that ship native wheels have free-threaded wheels on PyPI, approximately 51% compatibility.

The critical packages are mostly ready:

Package

Free-Threaded Status

Notes

NumPy

Supported since 2.1

Some threading bottlenecks being addressed [...] The free-threaded build isn't perfect tod

> Here's the reality: the default Python 3.14 build still has the GIL. You have to explicitly install or build the free-threaded variant. Most packages are still catching up, 51% compatibility is progress, not parity. Web frameworks are cautiously optimistic but not recommending production use yet. And the 5-10% single-threaded overhead means you're paying a cost even when you're not using threads.

But none of that should obscure how significant this is. [...] A year ago, when Python 3.13 shipped, the ecosystem was "almost completely broken" on the free-threaded build. Most `pip install` commands failed on anything beyond the simplest packages.

As of early 2026, 183 out of the 360 most-downloaded packages that ship native wheels have free-threaded wheels on PyPI, approximately 51% compatibility.

The critical packages are mostly ready:

Package

Free-Threaded Status

Notes

NumPy

Supported since 2.1

Some threading bottlenecks being addressed [...] The free-threaded build isn't perfect today. But the trajectory is clear: single-threaded overhead dropped from 40% (3.13) to 5-10% (3.14). Package compatibility went from "almost completely broken" to 51% in one year. Every major framework and build tool is adding support. Phase III, making free-threading the default, isn't a question of if, but when.


## x010: source [19] What is 𝗥𝗲𝗔𝗰𝘁 𝗔𝗴𝗲𝗻𝘁 pattern? As with most of the Agentic System Design patterns, it is all about flow engineering - how you construct the initial prompt and how you route your system… | Aurimas Griciūnas | 31 comments

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** By intertwining reasoning and acting, ReAct enables LLMs to perform dynamic, robust, and factual task execution, making it a cornerstone for advanced AI agent systems .

> 𝟱. Repeat until either the User Query is answered or N steps are reached. ℹ️ Similar types of architectures are used to implement fully autonomous agents and agentic systems. The goal is to go beyond just CoT reasoning and allow the agent to reason continuously on actions it is taking in the real world. ❗️ Be sure to limit the amount of tools you give to your ReAct Agents. To many and your agent will get confused (try to stay bellow 10, less than 5 is even better). If you have many tools, start splitting your Agentic system into multiple Agents/Tasks. ✅ From my experience, this pattern works well as part of a larger Agentic System but is limited standalone. Learn how to work with ReAct patte

> se agents reliable. Like Reply 1 Reaction See more comments To view or add a comment, sign in 190,101 followers 1,071 Posts View Profile Follow Explore related topics How to Use Agentic AI for Better Reasoning How to Guide LLMs with Structured Prompts How to Use Step-by-Step Prompting in LLMs How to Improve Agent Performance With Llms How to Integrate Reasoning Agents Explore content categories Career Productivity Finance Soft Skills & Emotional Intelligence Project Management Education Technology Leadership Ecommerce User Experience Show more Show less Sign in to view more content Create your free account or sign in to continue your search Email or phone Password Show Forgot password? Sign 

> ent thinks, acts, observes the result, and repeats until the task is solved or a step limit is reached. It works best when the prompt is carefully designed, tools are limited, and the loop is tightly controlled. ReAct is powerful inside larger agent systems, but on its own it needs guardrails to stay reliable and efficient.

Like Reply  1 Reaction [...] ReAct is less a pattern and more a litmus test. Teams that treat it as a prompt trick stall. Teams that treat it as flow control between cognition, tools, and accountability actually ship. The hard part isn’t Reasoning + Action. It’s deciding where the loop is allowed to close without a human, and where it must surface state. In production, R

> ruct the initial prompt and how you route your system according to the outputs produced by the LLM. ReAct stands for Reasoning and Action. This means that the Agent is prompted to do both, reason about the actions it should take next and is provided the tools that it can use to act on the plan in the real world. After the actions are taken, they are used to reason [...] ReAct is an agent design pattern where an AI reasons about what to do next and then takes actions using tools in a loop. The agent thinks, acts, observes the result, and repeats until the task is solved or a step limit is reached. It works best when the prompt is carefully designed, tools are limited, and the loop is tightly 

> gned, tools are limited, and the loop is tightly controlled. ReAct is powerful inside larger agent systems, but on its own it needs guardrails to stay reliable and efficient.

Like Reply  1 Reaction [...] ReAct is less a pattern and more a litmus test. Teams that treat it as a prompt trick stall. Teams that treat it as flow control between cognition, tools, and accountability actually ship. The hard part isn’t Reasoning + Action. It’s deciding where the loop is allowed to close without a human, and where it must surface state. In production, ReAct breaks down unless you design: • bounded tool surfaces • explicit stop conditions • ownership when actions mutate the world Agents don’t fail from

> h most of the Agentic System Design patterns, it is all about flow engineering - how you construct the initial prompt and how you route your system according to the outputs produced by the LLM. ReAct stands for Reasoning and Action. This means that the Agent is prompted to do both, reason about the actions it should take next and is provided the tools that it can use to act on the plan in the real world. After the actions are taken, they are used to reason about the next steps. The implementations can vary, but on a high level you will see: 𝟭. The initial prompt is very important and is something that you would spend time tuning, on a high level: ➡️ You ask the LLM to solve the provided user

> What is 𝗥𝗲𝗔𝗰𝘁 𝗔𝗴𝗲𝗻𝘁 pattern? As with most of the Agentic System Design patterns, it is all about flow engineering - how you construct the initial prompt and how you route your system according to the outputs produced by the LLM. ReAct stands for Reasoning and Action. This means that the Agent is prompted to do both, reason about the actions it should take next and is provided the tools that it can use to act on the plan in the real world. After the actions are taken, they are used to reason [...] ReAct is an agent design pattern where an AI reasons about what to do next and then takes actions using tools in a loop. The agent thinks, acts, observes the result, and repeats until the task is solved or a step limit is reached. It works best when the prompt is carefully designed, tools are limited, and the loop is tightly controlled. ReAct is powerful inside larger agent systems, but on its own it needs guardrails to stay reliable and efficient.

Like Reply  1 Reaction [...] ReAct is less a pattern and more a litmus test. Teams that treat it as a prompt trick stall. Teams that treat it as flow control between cognition, tools, and accountability actually ship. The hard part isn’t Reasoning + Action. It’s deciding where the loop is allowed to close without a human, and where it must surface state. In production, ReAct breaks down unless you design: • bounded tool surfaces • explicit stop conditions • ownership when actions mutate the world Agents don’t fail from


## x011: source [10] Kubernetes Autoscaling: HPA, VPA, Karpenter and KEDA | Ivinco

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** Monitoring: The HPA controller periodically (default 15 seconds) fetches the current metric values from the Metrics API .

> r scalable workload to keep a metric, such as CPU use, near its target. It can't scale objects without a replica count, such as DaemonSets. How the HPA works The controller runs in kube-controller-manager and checks each HPA every 15 seconds by default. It reads the target's metrics and applies the algorithm : desiredReplicas = ceil(currentReplicas * currentValue / targetValue) If pods average 200m of CPU against a 100m target, the HPA doubles the replicas. It skips changes while the ratio stays within a tolerance of 0.1, or 10%. With several metrics, it uses the highest replica count. By default, it may add four pods or double the replicas , whichever is more, every 15 seconds. Before scali

> ips changes while the ratio stays within a tolerance of 0.1, or 10%. With several metrics, it uses the highest replica count. By default, it may add four pods or double the replicas, whichever is more, every 15 seconds. Before scaling down, it takes the highest recommendation from the last five minutes, so a short dip doesn't remove pods. The sync period, the tolerance and the five-minute window are [...] HPA, the Horizontal Pod Autoscaler, is a built-in Kubernetes API object and controller. It adds or removes replicas of a Deployment, StatefulSet or other scalable workload to keep a metric, such as CPU use, near its target. It can't scale objects without a replica count, such as DaemonSets.

> lica, or mode Off kubectl describe vpa HPA shows <unknown> targets kubectl get hpa prints <unknown> when the HPA status holds no current value for a metric, as the table printer behind kubectl get shows. That is normal for a short time after you create the HPA or new pods, until Metrics Server , which collects every 15 seconds, reports their usage. If it lasts, run kubectl describe hpa api -n shop . A ScalingActive condition of False , with a reason such as FailedGetResourceMetric , means the metric fetch failed. Then check these in order: Metrics Server. kubectl top pods -n shop should return numbers, and kubectl get apiservice v1beta1.metrics.k8s.io should show True under AVAILABLE. Reques

> be-prometheus-stack and the Prometheus Operator in production: Helm values, ServiceMonitors, alerts, CRD upgrades, storage and remote_write. Kubernetes Prometheus Monitoring Kubernetes on Bare Metal: On-Prem Setup and Day 2 How to run Kubernetes on bare metal and on-premise in 2026: provisioning, distributions, HA, load balancing, storage, upgrades, costs and our on-prem work. Kubernetes Bare Metal On-Premise

If pods average 200m of CPU against a 100m target, the HPA doubles the replicas. It skips changes while the ratio stays within a tolerance of 0.1, or 10%. With several metrics, it uses the highest replica count. By default, it may add four pods or double the replicas, whichever is more

> adds or removes replicas of a Deployment, StatefulSet or other scalable workload to keep a metric, such as CPU use, near its target. It can't scale objects without a replica count, such as DaemonSets.

### How the HPA works

The controller runs in kube-controller-manager and checks each HPA every 15 seconds by default. It reads the target's metrics and applies the algorithm: [...] The HPA changes how many pod replicas a workload runs, based on metrics such as CPU. Cluster Autoscaler changes how many nodes the cluster has. It adds nodes when pods can't be scheduled and removes nodes whose pods fit elsewhere. They work as a pair. The HPA creates pods, and Cluster Autoscaler gives them room.

#

> calable workload to keep a metric, such as CPU use, near its target. It can't scale objects without a replica count, such as DaemonSets.

### How the HPA works

The controller runs in kube-controller-manager and checks each HPA every 15 seconds by default. It reads the target's metrics and applies the algorithm: [...] The HPA changes how many pod replicas a workload runs, based on metrics such as CPU. Cluster Autoscaler changes how many nodes the cluster has. It adds nodes when pods can't be scheduled and removes nodes whose pods fit elsewhere. They work as a pair. The HPA creates pods, and Cluster Autoscaler gives them room.

### Which is better for scaling, Cluster Autoscaler or Karpenter?

> If pods average 200m of CPU against a 100m target, the HPA doubles the replicas. It skips changes while the ratio stays within a tolerance of 0.1, or 10%. With several metrics, it uses the highest replica count. By default, it may add four pods or double the replicas, whichever is more, every 15 seconds. Before scaling down, it takes the highest recommendation from the last five minutes, so a short dip doesn't remove pods. The sync period, the tolerance and the five-minute window are [...] HPA, the Horizontal Pod Autoscaler, is a built-in Kubernetes API object and controller. It adds or removes replicas of a Deployment, StatefulSet or other scalable workload to keep a metric, such as CPU use, near its target. It can't scale objects without a replica count, such as DaemonSets.

### How the HPA works

The controller runs in kube-controller-manager and checks each HPA every 15 seconds by default. It reads the target's metrics and applies the algorithm: [...] The HPA changes how many pod replicas a workload runs, based on metrics such as CPU. Cluster Autoscaler changes how many nodes the cluster has. It adds nodes when pods can't be scheduled and removes nodes whose pods fit elsewhere. They work as a pair. The HPA creates pods, and Cluster Autoscaler gives them room.

### Which is better for scaling, Cluster Autoscaler or Karpenter?


## x012: source [16] Kubernetes - Design HorizontalPodAutoscaler using Memory & CPU - dbi services | Blog

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** A crucial detail is that for resource metrics like CPU and memory, the `averageUtilization` is based on the resource *request* defined for the pods, not their *limit* .

> MORY(bytes) nginx-defaultbackend-1 1m 10Mi nginx-ingress-1 4m 81Mi nginx-ingress-2 8m 87Mi I have simplified the name of the pods to make it easier to read. The nginx-ingress deployment has currently 2 nginx-ingress pods (=currentReplicas in the formula) and nginx-defaultbackend is not part of it. currentMetricValue is the average value of all pods in this deployment, so (4 + 8) / 2 for the CPU and (81 + 87) / 2 for the memory. The desiredMetricValue of the formula comes from the resources of the container as defined in our deployment configuration: ... resources: limits: cpu: 200m memory: 4Gi requests: cpu: 100m memory: 2Gi ... Let’s start by understanding where the targets calculation of H

> e container as defined in our deployment configuration: ... resources: limits: cpu: 200m memory: 4Gi requests: cpu: 100m memory: 2Gi ... Let’s start by understanding where the targets calculation of HPA comes from. We had 4% for the memory and 6% for the CPU. This is calculated every 15 seconds by default. We use the following part of the formula: currentMetricValue / desiredMetricValue. It gives below for the memory: ((81 + 87) / 2) / (2 * 1024) = 0.0410 = 4% by keeping only the integer part currentMetricValue is the average of the memory metric for the 2 current pods and desiredMetricValue is the memory request of our deployment converted to Mi to use the same unit as currentMetricValue. T

> bserved that your application needs and add a safety margin. Finally do your design based on the physical capacity of the worker nodes that will host your application. You can use the command kubectl describe node <node_name> to have a view of all the resource requests and limits of all the pods currently hosted and running on that node. Also at the bottom you’ll see the total CPU and memory allocated for those pods that will give you some information about your node being under or overused. You can then decide to increase the resource request of your applications or just know you have capacity to add more applications in your cluster. Let’s finish with an example of such command by using ku

> 28Mi (0%) 256Mi (0%) 46d ns7 pod13 100m (0%) 200m (0%) 128Mi (0%) 256Mi (0%) 32d ns7 pod14 100m (0%) 200m (0%) 128Mi (0%) 256Mi (0%) 46d ns7 pod15 100m (0%) 200m (0%) 128Mi (0%) 256Mi (0%) 46d ns8 pod16 100m (0%) 2 (6%) 200Mi (0%) 2Gi (1%) 32d Allocated resources: (Total limits may be over 100 percent, i.e., overcommitted.) Resource Requests Limits -------- -------- ------ cpu 12025m (38%) 19700m (62%) memory 27098Mi (23%) 52132Mi (44%) Note that 1 CPU = 1000m and that there is a mix of both ways to define a CPU request. 2 is then equal to 2000m and if you add the CPU Requests of all pods you’ll find the total allocated resources of 12025m for the CPU. This node has 32 CPU and so 19700m or 1

>  can then decide to increase the resource request of your applications or just know you have capacity to add more applications in your cluster. Let’s finish with an example of such command by using kubectl describe node node01 Non-terminated Pods: (16 in total) Namespace Name CPU Requests CPU Limits Memory Requests Memory Limits Age --------- ---- ------------ ---------- --------------- ------------- --- ns1 pod1 350m (1%) 1 (3%) 512Mi (0%) 1536Mi (1%) 20d ns2 pod2 100m (0%) 4 (12%) 512Mi (0%) 4Gi (3%) 27d ns3 pod3 250m (0%) 250m (0%) 512Mi (0%) 1Gi (0%) 12d ns3 pod4 250m (0%) 250m (0%) 1Gi (0%) 1Gi (0%) 12d ns3 pod5 2 (6%) 2 (6%) 6Gi (5%) 6Gi (5%) 12d ns3 pod6 250m (0%) 1 (3%) 1Gi (0%) 2Gi 

> hts to consider to help you with this design. First, set the memory and CPU request properly in your resource (deployment in our example) and this comes after having observed the application. For example we have used in our example a request of 100m for the CPU. If you set it to 10m instead (which is the desiredMetricValue), let’s have a look at the consequences by using our example with 2 current pods with an average currentMetricValue of 100m: desiredReplicas = ceil[2 * (100 / 10)] = 20 In this configuration you would need (desire to be exact!) 20 pods! So it is important to set the request value properly that match a realistic need for that application. If by observing your application yo

> ```
desiredReplicas = ceil[3  1.03] = 4 
```

For at least 5 minutes now we will have 4 replicas and if the calculation of memory and CPU metrics stays below 50% then it will go down to 3. If for 5 more minutes the calculation still stay below 50% then we will go down to 2 replicas which is the minimum number of pods in our configuration.

## HPA tuning and autoscaling design [...] Now that we have refreshed our memory on the basics of HPA we can go further. To design and fine tune the autoscaling of an application (here the deployment of NGINX Ingress Controller) you will need to better understand how this calculation is done.

Here we use 2 metrics: memory and CPU. According to the Kubernetes documentation, “the HPA will calculate proposed replica counts for each metric, and then choose the one with the highest replica count”. It uses the following formula: [...] currentMetricValue is the average of the memory metric for the 2 current pods and desiredMetricValue is the memory request of our deployment converted to Mi to use the same unit as currentMetricValue.

The same logic applies to the CPU metric as follows:

```
((4 + 8) / 2) / 100 = 0.06 = 6% 
```

Now we can calculate the desiredReplicas:

```
desiredReplicas = ceil[2  0.04] = 1 for the memory desiredReplicas = ceil[2  0.06] = 1 for the CPU 
```


## x013: source [2] GGUF

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Q8\_0 is a specific quantization format supported by GGUF .

> el architecture or quantization scheme typically required code changes that broke compatibility with existing files. [ 6 ] As llama.cpp grew during 2023 to support additional architectures beyond Llama — including Mistral , Falcon, and others — these limitations became increasingly difficult to manage. GGUF was introduced on 21 August 2023 as a backwards-incompatible successor, with the specification formalized through pull request #302 in the ggerganov/ggml repository. [ 1 ] The format inherits GGJT's overall layout but replaces its flat hyperparameter list with a structured key–value metadata system, allowing new fields — architecture details, tokenizer vocabularies, training parameters — 

>  "gguf : universal format for ggml models (#302)" . GitHub . 21 August 2023 . Retrieved 18 May 2026 . ^ a b c d e f g h "GGUF" . GitHub – ggml-org/ggml . Retrieved 18 May 2026 . ^ "gguf · PyPI" . Retrieved 18 May 2026 . ^ a b c d e f g h "GGUF" . Hugging Face Documentation . Retrieved 18 May 2026 . ^ Rajput, Shubham. "An introduction to GGUF format" . Medium . Retrieved 18 May 2026 . ^ a b c Mucci, Tim. "GGUF versus GGML" . IBM . Retrieved 18 May 2026 . ^ a b c d e f "GGUF specification" . GitHub – ggml-org/ggml . Retrieved 18 May 2026 . ^ "Quantize Llama models with GGUF and llama.cpp" . Towards Data Science . Retrieved 18 May 2026 . ^ Cabezas, Darío (2024). "Quantization of Large Language 

> ackwards compatibility as support was added for other model architectures. [ 5 ] [ 6 ] It superseded previous formats used by the project such as GGML and is typically produced by converting models developed with a different machine-learning library such as PyTorch . [ 4 ] GGUF has become the standard format for distributing quantized large language models for local inference and is natively supported by tools such as llama.cpp, Ollama , LM Studio, GPT4All, Jan, and koboldcpp. [ 4 ] As of 2026, tens of thousands of GGUF checkpoints are hosted on Hugging Face , which provides first-class integration, including a metadata viewer, an inference endpoint service, and a JavaScript parser library. 

> tens of thousands of GGUF checkpoints are hosted on Hugging Face , which provides first-class integration, including a metadata viewer, an inference endpoint service, and a JavaScript parser library. [ 4 ] History The model file formats used by the llama.cpp project evolved through four named stages: GGML, GGMF, GGJT, and GGUF. [ 7 ] The original GGML format was a thin tensor container that hard-coded model hyperparameters and tokenizer information inside the loader; adding support for a new model architecture or quantization scheme typically required code changes that broke compatibility with existing files. [ 6 ] As llama.cpp grew during 2023 to support additional architectures beyond Llam

>  GGJT's overall layout but replaces its flat hyperparameter list with a structured key–value metadata system, allowing new fields — architecture details, tokenizer vocabularies, training parameters — to be added without modifying the loader or breaking older models. [ 7 ] The format itself has gone through three internal versions. Version 1 established the basic structure; version 2 added explicit alignment padding to support memory mapping; and version 3, the current version, added optional big-endian support. [ 2 ] Design GGUF focuses on quantization, the act of reducing precision in the model weights. This can lead to reduced memory usage and increased speed, albeit at the cost of reduced

> -endian support. [ 2 ] Design GGUF focuses on quantization, the act of reducing precision in the model weights. This can lead to reduced memory usage and increased speed, albeit at the cost of reduced model accuracy. [ 8 ] [ 6 ] The format is designed to be: Self-contained — a single file holds the tensors, the tokenizer and all metadata needed to load and run the model, eliminating the need for accompanying configuration files. [ 4 ] Memory-mappable — tensor data are aligned (by default to a 32-byte boundary) so that weights can be accessed directly through pointers without loading the entire file into RAM , allowing models larger than available memory to be served through operating-system 

> 
...
. [ 10 ] Several "K-quant" variants (such as Q4_K, Q5_K and Q6_K) use a block-based scheme with separate scale and minimum values per super-block, generally giving better quality at a given bit-width than the simpler legacy quantizations such as Q4_0 and Q8_0. [ 2 ] GGUF contains the information necessary for running a GPT-like language model such as the tokenizer vocabulary, context length, tensor info and other attributes. [ 11 ] File structure A GGUF file consists of four sequential sect


## x014: source [1] Mixture of Experts Explained - Hugging Face

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** The routing process can be represented by the formula: $y = \sum_{i=1}^{n} G(x)_i E_i(x)$ .

>  How can we solve this? A learned gating network (G) decides which experts (E) to send a part of the input: y = ∑ i = 1 n G ( x ) i E i ( x ) y = \sum_{i=1}^{n} G(x)_i E_i(x) y = i = 1 ∑ n ​ G ( x ) i ​ E i ​ ( x ) In this setup, all experts are run for all inputs - it’s a weighted multiplication. But, what happens if G is 0? If that’s the case, there’s no need to compute the respective expert operations and hence we save compute. What’s a typical gating function? In the most traditional s
...
communication costs between processors, computation costs, and memory for storing tensors. The initial experiments, in which both the experts and the gate networks were trained in bfloat16 , yielded mo

> expert, and the other five tokens might end in five different experts, leading to uneven batch sizes and underutilization . The Making MoEs go brrr section below will discuss other challenges and solutions. How can we solve this? A learned gating network (G) decides which experts (E) to send a part of the input: y = ∑ i = 1 n G ( x ) i E i ( x ) y = \sum_{i=1}^{n} G(x)_i E_i(x) y = i = 1 ∑ n ​ G ( x ) i ​ E i ​ ( x ) In this setup, all experts are run for all inputs - it’s a weighted multiplication. But, what happens if G is 0? If that’s the case, there’s no need to compute the respective expert operations and hence we save compute. What’s a typical gating function? In the most traditional s

> lar to the one discussed in the previous section: Random routing : in a top-2 setup, we always pick the top expert, but the second expert is picked with probability proportional to its weight. Expert capacity : we can set a threshold of how many tokens can be processed by one expert. If both experts are at capacity, the token is considered overflowed, and it’s sent to the next layer via residual connections (or dropped entirely in other projects). This concept will become one of the most important concepts for MoEs. Why is expert capacity needed? Since all tensor shapes are statically determined at compilation time, but we cannot know how many tokens will go to each expert ahead of time, we 

> rm well at low capacity factors (1-1.25) Switch Transformer authors also revisit and simplify the load balancing loss mentioned in the sections. For each Switch layer, the auxiliary loss is added to the total model loss during training. This loss encourages uniform routing and can be weighted using a hyperparameter. The authors also experiment with selective precision, such as training the experts with bfloat16 while using full precision for the rest of the computations. Lower precision reduces communication costs between processors, computation costs, and memory for storing tensors. The initial experiments, in which both the experts and the gate networks were trained in bfloat16 , yielded m

> communication costs between processors, computation costs, and memory for storing tensors. The initial experiments, in which both the experts and the gate networks were trained in bfloat16 , yielded more unstable training. This was, in particular, due to the router computation: as the router has an exponentiation function, having higher precision is important. To mitigate the instabilities, full precision was used for the routing as well. Using selective precision does not degrade quality and enables faster models This notebook showcases fine-tuning Switch Transformers for summarization, but we suggest first reviewing the fine-tuning section . Switch Transformers uses an encoder-decoder setu

> , 2025 Is there an updated version of this blogpost? On the state of MoEs? See translation 👍 3 3 + Reply arun-AiBharat Jul 21, 2025 Here is an illustration that helps you understand the routing process visually. Source See translation 👍 5 5 + Reply Rangeeshv Sep 19, 2025 Given a fixed computing budget, training a larger model for fewer steps is better than training a smaller model for more steps. Isn't this disproved by the Chinchilla paper? For training compute-optimal models, instead of undertraining large models, it's better to train smaller models with more tokens? (Or perhaps I'm getting something wrong here?) See translation 1 reply · tm23hgf Nov 28, 2025 Chinchilla paper actually show

> Dec 11, 2023 ... A gating network determines the weights for each expert. During training, both the expert and the gating are trained. Between 2010-2015, two ...
...
expert, and the other five tokens might end in five different experts, leading to uneven batch sizes and underutilization . The Making MoEs go brrr section below will discuss other challenges and solutions. How can we solve this? A learned gating network (G) decides which experts (E) to send a part of the input: y = ∑ i = 1 n G ( x 


## x015: source [3] Assessing RAG and HyDE on 1B vs. 4B-Parameter Gemma LLMs for Personal Assistants Integretion

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** It incurs a 25–40% increase in response time and a non-negligible hallucination rate when retrieving personal data .

> rt-term memory via MongoDB and long-term semantic storage via Qdrant, orchestrated through FastAPI and LangChain, and expose the system through a this http URL frontend. Across both model scales, RAG consistently reduces latency by up to 17\% and eliminates factual hallucinations when responding to user-specific and domain-specific queries. HyDE, by contrast, enhances semantic relevance--particularly for complex physics prompts--but incurs a 25--40\% increase in response time and a non-negligible hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe that scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computationa

> ough a React.js frontend. Across both model scales, RAG consistently reduces latency by up to 17\% and eliminates factual hallucinations when responding to user-specific and domain-specific queries. HyDE, by contrast, enhances semantic relevance--particularly for complex physics prompts--but incurs a 25--40\% increase in response time and a non-negligible hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe that scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computational overhead and variability. Our findings position RAG as the pragmatic choice for on-device personal assistants powered by small-scale LLMs.
...

> tAPI and LangChain, and expose the system through a this http URL frontend. Across both model scales, RAG consistently reduces latency by up to 17\% and eliminates factual hallucinations when responding to user-specific and domain-specific queries. HyDE, by contrast, enhances semantic relevance--particularly for complex physics prompts--but incurs a 25--40\% increase in response time and a non-negligible hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe that scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computationa
...
e hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe 

> e hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe that scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computational overhead and variability. Our findings position RAG as the pragmatic choice for on-device personal assistants powered by small-scale LLMs. Comments: Technical report as part of research project Subjects: Computation and Language (cs.CL) ACM classes: I.2.7 Cite as: arXiv:2506.21568 [cs.CL] (or arXiv:2506.21568v1 [cs.CL] for this version) https://doi.org/10.48550/arXiv.2506.21568 Focus to learn more arXiv-issued DOI via DataCite Submission history From: Andrejs Sorstkins [ view email ] [v1] Thu,

> scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computationa
...
e hallucination rate in personal-data retrieval. Comparing 1 B to 4 B models, we observe that scaling yields marginal throughput gains for baseline and RAG pipelines, but magnifies HyDE's computational overhead and variability. Our findings position RAG as the pragmatic choice for on-device personal assistants powered by small-scale LLMs. Comments: Technical report as part of research project Subjects: Computation and Language (cs.CL) ACM classes: I.2.7 Cite as: arXiv:2506.21568 [cs.CL] (or arXiv:2506.21568v1 [cs.CL] for this version) https://doi.org/10.48550/arXiv.2506.21568 Focus 

> ying large language models (LLMs) in edge and privacy-sensitive applications. This study evaluates the efficacy of two augmentation strategies--Retrieval-Augmented Generation (RAG) and Hypothetical Document Embeddings (HyDE)--on compact Gemma LLMs of 1 billion and 4 billion parameters, within the context of a privacy-first personal assistant. We implement short-term memory via MongoDB and long-term semantic storage via Qdrant, orchestrated through FastAPI and LangChain, and expose the system through a React.js frontend. Across both model scales, RAG consistently reduces latency by up to 17\% and eliminates factual hallucinations when responding to user-specific and domain-specific queries. H

> Resource efficiency is a critical barrier to deploying large language models (LLMs) in edge and privacy-sensitive applications. This study evaluates the efficacy of two augmentation strategies--Retrieval-Augmented Generation (RAG) and Hypothetical Document Embeddings (HyDE)--on compact Gemma LLMs of 1 billion and 4 billion parameters, within the context of a privacy-first personal assistant. We implement short-term memory via MongoDB and long-term semantic storage via Qdrant, orchestrated throug


## x016: source [17] Advanced RAG: Comparing GraphRAG, Corrective RAG, and Self-RAG

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Furthermore, the claim in one source that Self-RAG "requires significant work to build the knowledge graph" or that it's "only as good as the connections you have taught it to recognize" seems to conflate Self-RAG with other advanced RAG patterns like Graph RAG, which explicitly deal with structured knowledge , .

> You know how I know? Because I’ve seen the wreckage. The endless loading spinners. The politely worded nonsense it spits out. The outright lies.

Let’s be honest. Basic Retrieval-Augmented Generation is a fantastic demo and a terrible production strategy. It’s like giving a calculator to someone who doesn’t understand math. You’ll get an answer, sure. But you’ll have no idea if it’s right, and you won’t know _why_ it’s wrong when it inevitably blows up in your face. [...] Self Rag

# Advanced RAG: Comparing GraphRAG, Corrective RAG, and Self-RAG

Image 3: Abduldattijo

Abduldattijo

Follow

6 min read

·

Oct 5, 2025

[](

33

[](

[](

Listen

Share

## You’re Doing RAG Wrong. Let’s Talk About a Real Production System.

Stop. Just… stop. [...] Stop. Just… stop.

I see you. You’ve downloaded the latest `llamaindex` package, shoved a folder full of PDFs into a vector database, and now you’re showing off your little RAG demo that can answer questions about last year’s marketing reports. Cute. It's a parlor trick. A weekend project. It is absolutely, positively, not going to survive contact with the real world.


## x017: source [15] LoRA vs. QLoRA

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** This dynamic dequantization ensures numerical stability and maintains high accuracy, even though the weights are stored in a compressed format , , .

> larly to LoRA, it prioritizes efficiency that allows a faster, easier fine-tuning training process. Benefits include: Requires less memory than LoRA Helps avoid overfitting data Maintains high levels of accuracy Fast and lightweight model tuning How much accuracy do we lose when we quantize LLMs? Find out what happens when half-a-million quantized LLMs are evaluated . Explore other model enhancement techniques like Mixture of Experts (MoE) LoRA can be used all by itself as an efficient fine-tuning technique. QLoRA is an extension that adds layers of techniques to increase efficiency in addition to LoRA. QLoRA uses significantly less storage space. If you’re struggling to decide which techniq

> 1 yellow. During quantization, there is a risk that some data is so small that it is lost during the compression. For example, the 1 pink parameter is missing because it was such a small fraction of the parameter, it did not represent enough data to carry over into the compressed version. In this example, we compress the parameters from 12 to 4. But in reality, billions of parameters are being compressed into a finite number that can be manageably fine-tuned on a single GPU. Ideally, any lost data can be recovered from the original parameter when the newly trained matrix is added back to the original matrices, without losing precision or accuracy along the way. However, this is not guarantee

> ta can be recovered from the original parameter when the newly trained matrix is added back to the original matrices, without losing precision or accuracy along the way. However, this is not guaranteed. This technique combines high-performance computing with low-maintenance memory storage. This keeps the model extremely accurate while working with limited resources. Learn how quantized models handle long-context tasks QLoRA is a technique that emphasizes low maintenance memory requirements. Similarly to LoRA, it prioritizes efficiency that allows a faster, easier fine-tuning training process. Benefits include: Requires less memory than LoRA Helps avoid overfitting data Maintains high levels 

> t fine-tuning (PEFT) , a fine-tuning technique that has gained popularity because it is more resource-efficient than other methods of training large language models (LLMs) . LoRA and QLoRA both help fine-tune LLMs more efficiently, but differ in how they manipulate the model and utilize storage to reach intended results. Explore Red Hat AI LLMs are complex models made up of large numbers of parameters—some can reach into the billions. These parameters allow the model to be trained on a certain amount of information. More parameters means more data storage and, overall, a more capable model. Traditional fine-tuning requires the refitting (updating or adjusting) of each individual parameter in

> mount of information. More parameters means more data storage and, overall, a more capable model. Traditional fine-tuning requires the refitting (updating or adjusting) of each individual parameter in order to update the LLM. This can mean fine-tuning billions of parameters, which takes a large amount of compute time and money. Updating each parameter can lead to “overfitting,” a term used to describe an AI model that is learning “noise,” or unhelpful data, in addition to the general training data. What are foundation models? Imagine a teacher and their classroom. The class has learned math all year long. Just before the test, the teacher emphasizes the importance of long division. Now durin

>  fine-tuning also presents a significant cost when it comes to resources. QLoRA and LoRA are both fine-tuning techniques that provide shortcuts to improve the efficiency of full fine-tuning. Instead of training all of the parameters, it breaks the model down into matrices and only trains the parameters necessary to learn new information. To follow our metaphor, these fine-tuning techniques are able to introduce new topics efficiently, without distracting the model from other topics on the test. Learn more about parameter-efficient fine-tuning (PEFT) Red Hat AI The LoRA technique uses new parameters to train the AI model on new data. Instead of training the entire model and all of the pre-tra

> Its goal is to fine-tune a portion of the model using the storage and memory of a single graphics processing unit (GPU). It does this using a 4-bit NormalFloat (NF4)---a new data type that is capable of quantizing the matrices with even less memory than LoRA. By compressing the parameter into smaller, more manageable data, it can decrease the memory footprint required by up to 4 times its original size. [...] This technique combines high-performance computing with low-maintenance memory storage. This keeps the model extremely accurate while working with limited resources.

Learn how quantized models handle long-context tasks

## Benefits of QLoRA

QLoRA is a technique that emphasizes low maintenance memory requirements. Similarly to LoRA, it prioritizes efficiency that allows a faster, easier fine-tuning training process. Benefits include: [...] The “Q” in “QLoRA” stands for “quantized.” In this context, quantizing the model means compressing very complex, precise parameters (a lot of decimal numbers and a lot of memory) into a smaller, more concise parameter (less decimals and less memory).


## x018: source [7] An Introduction to SHAP Values and Machine Learning Interpretability | DataCamp

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

> ### Local accuracy

SHAP values add up to the difference between the expected model output and the actual output for a given input. This means that SHAP values provide an accurate and local interpretation of the model's prediction for a given input.

### Missingness

SHAP values are zero for missing or irrelevant features for a prediction. This makes SHAP values robust to missing data and ensures that irrelevant features do not distort the interpretation.

### Consistency [...] SHAP values are based on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative imp

> ased on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative impact. The magnitude is a measure of how strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?



>  strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?

Learn how to work with LLMs in Python right in your browser

Start Now

## SHAP Values in Machine Learning

SHAP values are a common way of getting a consistent and objective explanation of how each feature impacts the model's prediction.

> ### Local accuracy

SHAP values add up to the difference between the expected model output and the actual output for a given input. This means that SHAP values provide an accurate and local interpretation of the model's prediction for a given input.

### Missingness

SHAP values are zero for missing or irrelevant features for a prediction. This makes SHAP values robust to missing data and ensures that irrelevant features do not distort the interpretation.

### Consistency [...] SHAP values are based on game theory and assign an importance value to each feature in a model. Features with positive SHAP values positively impact the prediction, while those with negative values have a negative impact. The magnitude is a measure of how strong the effect is.

SHAP values are model-agnostic, meaning they can be used to interpret any machine learning model, including:

 Linear regression
 Decision trees
 Random forests
 Gradient boosting models
 Neural networks [...] SHAP values show how each feature affects each final prediction, the significance of each feature compared to others, and the model's reliance on the interaction between features.

## Looking to get started with Generative AI?

Learn how to work with LLMs in Python right in your browser

Start Now

## SHAP Values in Machine Learning

SHAP values are a common way of getting a consistent and objective explanation of how each feature impacts the model's prediction.


## x019: source [8] GGUF Quantization Explained: Q4_K_M vs Q8_0 vs F16 (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** This represents about a 50% size reduction from FP16 , but it's approximately twice the size of a `Q4_K_M` model and about 74% larger for an 8B model .

> Q4_K_M unless your runtime lacks K-quant support. Is Q8_0 worth the extra VRAM over Q4_K_M? Only once the model size is settled and VRAM is still left over. By perplexity Q8_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4_K_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8_0 on a smaller model or Q4_K_M on a larger one, the larger model is usually the better buy. In llama.cpp’s original K-quant tests, LLaMA 13B at Q4_K_M

> enchmark, so check your own prompts (recipes below). Quick Overview GGUF vs quantization: GGUF is the single-file container format used by llama.cpp and Ollama. (The name is often expanded as “GPT-Generated Unified Format”, but the specification never spells it out.) Quantization is the compression applied to the model weights stored inside that file. You always need a GGUF file; the quantization level inside it sets the balance between file size, memory use, speed and output quality. The winner for most people: Q4_K_M , llama.cpp’s medium 4-bit K-quant mix, at about 4.9 bits per weight. Ollama’s Q4_K_M builds are 4.9 GB for Llama 3.1 8B, 9.0 GB for Qwen2.5 14B and 43 GB for Llama 3.1 70B. I

> hat Q4_K_M loses in perplexity. The step from Q4_K_M to Q6_K is far larger than the step from Q6_K to Q8_0: llama.cpp lists perplexity increases of +0.175, +0.022 and +0.003 for the three on Llama 3 8B. We would spend the extra memory on code, maths or structured output, where one wrong token breaks the result. That is a judgement call: perplexity does not score those tasks separately. TurboQuant context: Google Research’s TurboQuant (ICLR 2026) compresses the KV cache, not the model weights. It would stack with GGUF quantization, but no GGUF runtime ships it: llama.cpp closed its implementation PR unmerged in June 2026, and there are no TurboQuant GGUF files. In practice, choosing a quantiz

> the mainstream choice because they spend their bits more carefully than the legacy formats at a similar file size. llama-quantize also offers ternary types (TQ1_0, TQ2_0) and an MXFP4 option for mixture-of-experts models; those are niche. The K-Quant Family (Recommended for 2026) K-quants arrived in llama.cpp in June 2023 ( PR #1684 ). They group weights into super-blocks of 256, split each super-block into sub-blocks of 16 or 32 weights with their own scales, and store those scales in 4 to 8 bits instead of at full precision. On top of the block format, the _S , _M and _L suffixes choose a per-tensor mix. Q4_K_M stores most tensors as Q4_K but uses Q6_K for the output layer and for about ha

> lexity README warns that the logit file is very large: 11 GiB for LLaMA 2 and 37 GiB for LLaMA 3 on the WikiText-2 test set. Use a short text file of your own (code, your language, your domain) to keep it small. A value of 0 means the distributions are identical. Use the same text, context size and build for every file you compare, and note that results on a short sample are noisy. The llama.cpp quantize README adds a table of bits per weight, file size and speed for every type on Llama 3.1 8B, and notes that accuracy loss is measured by perplexity or KL divergence. For code generation specifically: if you mainly use the model for code and have the VRAM, we suggest Q5_K_M over Q4_K_M. That i

> ges GGUF model downloads for you, but it does not choose a quantization for your hardware. Each short tag is an alias for one fixed build, usually Q4_K_M, so understanding quantization is how you pick the right variant. Selecting quantization in Ollama # Pull the default build: a fixed Q4_K_M, whatever your hardware ollama pull qwen3:14b # Pull a specific quantization explicitly ollama pull qwen3:14b-q4_K_M # 4-bit balanced (9.3GB, same build as qwen3:14b) ollama pull qwen3:14b-q8_0 # 8-bit near-lossless (16GB) ollama pull qwen3:14b-fp16 # Full precision (30GB) # Some models use long tag names: llama4:scout is a 67GB Q4_K_M build ollama pull llama4:17b-scout-16e-instruct-q8_0 # 117GB # Any o

> Use Q4\_K\_M unless you have a reason not to. It is llama.cpp’s medium 4-bit K-quant mix at about 4.9 bits per weight, so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8\_0. If VRAM is left over after the model and its KV cache fit, spend it on Q5\_K\_M, Q6\_K or Q8\_0, or on a larger model; each step up costs memory and buys a smaller quality gain than the last. Avoid Q2\_K and the IQ1/IQ2 types unless nothing [...] Q6_K 6.6 6.6 GB Near-lossless Precision-sensitive tasks
Q8_0 8.5 8.5 GB Near-lossless Plenty of VRAM for the model size
F16 16.0 16 GB Reference Full precision — rarely needed locally
(8B SIZE = Llama 3.1 8B download on Ollama; BITS = llama.cpp's measurement;
 QUALITY = our band for llama.cpp's perplexity figures; USE WHEN = our suggestion) [...] Only once the model size is settled and VRAM is still left over. By perplexity Q8\_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4\_K\_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8\_0 on a smaller model or Q4\_K\_M on a


## x020: source [5] Rotary Position Embedding (RoPE) — Knowledge Base

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** Models such as Llama (1/2/3), Mistral, Qwen (1/2/3), DeepSeek (V2/V3), Gemma (2/3), Phi (3/4), Yi, and GPT-NeoX all utilize RoPE .

> est way to see how long the model was actually trained for. Where it is used today: every modern decoder-only LLM RoPE is the default positional encoding for essentially every decoder-only LLM released since 2022. Open weights: Llama 1/2/3 (rope_theta = 10,000 in Llama 1/2, 500,000 in Llama 3.1), Qwen 1/2/3, Mistral 7B/Large, DeepSeek-V2/V3, Gemma 2/3, Phi-3/4, Yi, Falcon 3, Command R, Granite. Closed weights: every credible report (technical reports, model cards, residual evidence in tokenizer configs) suggests GPT-4o, Claude Sonnet, Gemini 2.5 and most other frontier closed models also use RoPE or RoPE-like rotation-based encodings. RoPE has also crossed modalities. Diffusion Transformers 

> Rotary Position Embedding (RoPE) — Knowledge Base Skip to main content TL;DR RoPE (Su et al. 2021, RoFormer, arXiv:2104.09864) injects position by rotating pairs of dimensions in Q and K by an angle m · θ_i, where m is the token index and θ_i is a per-dimension frequency. The dot product between a rotated query at position m and a rotated key at position n depends only on (m − n), so attention scores naturally capture relative position with no learned positional parameters. RoPE has displaced every competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it. Co

> ery competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it. Context extension to 128k+ tokens works by adjusting the base θ (Llama 3.1 uses 500,000 vs the original 10,000) or by re-scaling the position index (NTK-aware, Linear PI, YaRN, LongRoPE), often with a brief continued-pretraining phase. Implementation is a few dozen lines, the kernel is fused into Flash Attention 3 with zero extra HBM traffic, and it composes cleanly with GQA, MLA, FP8 and chunked prefill. Overview Self-attention as defined by Vaswani et al. is permutation-equivariant: shuffling th

> ext Window Extension of Large Language Models (Peng et al., 2023) · arXiv LongRoPE: Extending LLM Context Window Beyond 2 Million Tokens (Ding et al., 2024) · arXiv Llama 3 Technical Report · arXiv Efficient Streaming Language Models with Attention Sinks (Xiao et al., 2023) · arXiv Quick facts Introduced Su et al., 2021 (RoFormer) Paper arXiv:2104.09864 Operation 2D rotation on Q, K pairs by m·θ_i Default base θ 10,000 (original) / 500,000 (Llama 3.1) Default per-pair freq θ_i = base^(−2i/d_k) Applied to Q and K only (never V) Learned params Zero Used by Llama, Qwen, Mistral, DeepSeek, Gemma, Phi Long-context scaling Linear PI, NTK-aware, YaRN, LongRoPE Fused kernel Flash Attention 3 (Hopper

> pplied to Q and K only (never V) Learned params Zero Used by Llama, Qwen, Mistral, DeepSeek, Gemma, Phi Long-context scaling Linear PI, NTK-aware, YaRN, LongRoPE Fused kernel Flash Attention 3 (Hopper/Blackwell) 2D variant Used by SD3, FLUX, Sora for image/video Related entries Grouped-Query Attention (GQA) AI Foundations Transformer Architecture AI Foundations Self-Attention Mechanism AI Foundations vLLM Inference & Serving TensorRT-LLM Inference & Serving Flash Attention 3 Training Where Yobitel fits Yobibyte AI Cloud InferenceBench AI Marketplace Back Browse all entries Return to the encyclopedia hub and pick another topic. Build on this Deploy on Yobibyte Spin up the workload behind this

> el fits Yobibyte AI Cloud InferenceBench AI Marketplace Back Browse all entries Return to the encyclopedia hub and pick another topic. Build on this Deploy on Yobibyte Spin up the workload behind this entry on Yobibyte in minutes.

RoPE (Rotary Position Embedding), proposed by Su et al. in 2021, takes a different approach: encode position by rotating the Q and K vectors so that the dot product between query at position m and key at position n depends only on (m − n). Position information is baked into the geometry of Q and K rather than added to the residual stream. By mid-2026 it has won across the open-weights frontier: Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek-V2/V3, Gemma 2/3, Phi-3/4, 

> RoPE (Rotary Position Embedding), proposed by Su et al. in 2021, takes a different approach: encode position by rotating the Q and K vectors so that the dot product between query at position m and key at position n depends only on (m − n). Position information is baked into the geometry of Q and K rather than added to the residual stream. By mid-2026 it has won across the open-weights frontier: Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek-V2/V3, Gemma 2/3, Phi-3/4, Yi, and most other decoder-only [...] RoPE has displaced every competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it.
 Context extension to 128k+ tokens works by adjusting the base θ (Llama 3.1 uses 500,000 vs the original 10,000) or by re-scaling the position index (NTK-aware, Linear PI, YaRN, LongRoPE), often with a brief continued-pretraining phase. [...] Native long-context training: instead of post-hoc scaling, train at long context from scratch with a large base θ. Llama 3.1's rope\_theta = 500,000 (vs the original 10,000) makes the low-frequency dimensions rotate more slowly, naturally supporting 128k context. DeepSeek-V3 follows the same pattern. The downside is more expensive pretraining; the upside is the cleanest quality at the target length.


## x021: source [12] Issue #85 - Advanced Retrieval Strategies: HyDE

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Traditional dense retrieval methods can struggle when there is a significant "semantic gap" between short, informal user queries and longer, well-structured documents in a knowledge base .

> irst transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. [...] HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: the disparity between short, potentially informal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference betwe

> mal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. The power of HyDE lies in its ability to bridge the gap between query and document spaces. When a user submits a query, HyDE first transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. 🎉 15-Day Free Subscription Giveaway! 🎉 We love giving back to our 

> ormats before performing retrieval. In the past, we've explored other advanced retrieval strategies . You can review them here: Issue #66 - Advanced Retrieval Strategies: Query Translation I David Andrés · July 20, 2024 Read full story Issue #70 - Advanced Retrieval Strategies: Query Translation II David Andrés · August 25, 2024 Read full story Understanding HyDE HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: the disparity between short, potentially informal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for re

> g entirely in the document-document embedding space, this approach leverages the enriched context and semantic depth of the hypothetical document embeddings, yielding better alignment with the corpus compared to direct query-to-document matching . Retrieval Results: Based on the similarity scores, the system retrieves the most relevant documents from the corpus . The use of hypothetical documents as intermediaries bridges potential semantic gaps between the user’s query and the corpus content, significantly enhancing retrieval performance, particularly for complex or ambiguous queries . Each step builds on the previous one to ensure that the final results are both accurate and contextually r

> val Augmented Generation (RAG) systems: the disparity between short, potentially informal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference between queries and documents, potentially improving retrieval accuracy. The technique is also relatively simple to implement, requiring only a few additional LLM calls per query. By generating multiple hypothetical documents per query, it can capture different aspects of the information need, leading to more robust retrieval.

> when working with embedding models trained through contrastive learning on document-document pairs. These models, which learn to distinguish between semantically similar and dissimilar texts, benefit from HyDE's document-like query representations. It's especially useful when dealing with specialized domains that differ significantly from typical datasets that retrievers are trained on. In these cases, HyDE can help bridge the domain gap between queries and documents. HyDE can also be beneficial when your retrieval performance metrics, such as recall, aren't meeting expectations. By generating multiple hypothetical documents for each query, HyDE can capture different aspects of the informati

> The power of HyDE lies in its ability to bridge the gap between query and document spaces. When a user submits a query, HyDE first transforms it into a well-structured document that might contain the answer. While this generated document may contain inaccurate information, its structure and format more closely match the actual documents in the knowledge base, making retrieval more effective. [...] HyDE addresses a fundamental challenge in Retrieval Augmented Generation (RAG) systems: the disparity between short, potentially informal user queries and longer, well-structured documents. The technique works by using an LLM to generate a hypothetical document that answers the user's query, then using this generated document for retrieval instead of the original query. [...] It helps normalize the format difference between queries and documents, potentially improving retrieval accuracy. The technique is also relatively simple to implement, requiring only a few additional LLM calls per query. By generating multiple hypothetical documents per query, it can capture different aspects of the information need, leading to more robust retrieval.


## x022: source [12] PEP 779 – Criteria for supported status for free-threaded Python | peps.python.org

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** The decision for Phase III is dependent on factors like community support, willingness, and a clear demonstration of benefits .

> quirements for entering phase II only . The decision to make free-threaded Python the default (phase III) is very different, and we expect it will revolve around community support, willingness, and showing clear benefit. That’s left for a future PEP.) Open Issues Should the Stable ABI be a strong requirement for “supported” status of the free-threaded build? Copyright This document is placed in the public domain or under the CC0-1.0-Universal license, whichever is more permissive.

The acceptance of PEP 703 (Making the Global Interpreter Lock Optional in CPython), as announced by the Steering Council, describes three phases of development for the work to remove the Global Interpreter Lock. P

> cult to get right, but gives us easy to use APIs without too many pitfalls. Making more of CPython free-threading-safe is a relatively simple process, although we do probably need more documentation on [...] With these criteria satisfied, we believe Python 3.14 is the right time frame for phase II of PEP 703.

(Note that these are requirements for entering phase II only. The decision to make free-threaded Python the default (phase III) is very different, and we expect it will revolve around community support, willingness, and showing clear benefit. That’s left for a future PEP.)

## Open Issues

 Should the Stable ABI be a strong requirement for “supported” status of the free-threaded build?

> nefits, and we can only get there if more of the Python ecosystem starts supporting free-threaded Python. We currently have enough packages and tools supporting PEP 703 that it’s clear we’re on the right path, but not enough to make the final decision. In addition to giving the Python community time to make the changes necessary to support free-threaded Python, we expect to use phase II to show clear benefits in real-world applications, as well as clearly define the cost in terms of performance, support burden, and ecosystem complexity. Rationale In order for PEP 703 to be acceptable it should be desirable, stable, maintainable, performant (in CPU and memory), and ideally it should have Stab

>  PEP 387 ’s change policy. Internal documentation. We have multiple Core Developers working on free-threaded Python, including several who recently started working on fixing thread-safety issues in specific modules, but we probably need to shore up the introductory documentation for the internals of free-threaded Python. This should not be a problem to achieve for 3.14. With these criteria satisfied, we believe Python 3.14 is the right time frame for phase II of PEP 703 . (Note that these are requirements for entering phase II only . The decision to make free-threaded Python the default (phase III) is very different, and we expect it will revolve around community support, willingness, and sh

> hon 3.13, and includes making the free-threaded (GIL-less) Python build available but explicitly experimental . Phase II would make the free-threaded build officially supported but still optional, and phase III would make the free-threaded build the default. Because of the number of unknowns at the time, the criteria for moving to the next phase were left deliberately vague at the time. This PEP establishes clear expectations and requirements for moving to Phase II, making the free-threaded Python build officially supported. Note Eagle-eyed readers may have noticed an overlap in authors of this PEP and the Steering Council at the time of PEP 703 acceptance. The SC makeup has since changed, b

> ng free-threaded Python an officially supported build is important to signal that we’re now at a stage where the design is finalised, the APIs are usable and stable, and we’re satisfied the performance and complexity cost is not prohibitive. Moving to the “officially supported” stage is an important step towards making free-threaded Python the default build, and eventually the only one. Before we can decide we’re ready to make it the default, we need a much better picture of the costs and the benefits, and we can only get there if more of the Python ecosystem starts supporting free-threaded Python. We currently have enough packages and tools supporting PEP 703 that it’s clear we’re on the ri

> The acceptance of PEP 703 (Making the Global Interpreter Lock Optional in CPython), as announced by the Steering Council, describes three phases of development for the work to remove the Global Interpreter Lock. Phase I started early in the development of Python 3.13, and includes making the free-threaded (GIL-less) Python build available but explicitly experimental. Phase II would make the free-threaded build officially supported but still optional, and phase III would make the free-threaded [...] Maintainability: the majority of PEP 703’s design is relatively simple, with most complexity hidden away behind CPython’s existing C APIs. The implementation details of, for example, lockless list and dict APIs, which rely on QSBR, and deadlock-avoiding critical sections, may be complex and difficult to get right, but gives us easy to use APIs without too many pitfalls. Making more of CPython free-threading-safe is a relatively simple process, although we do probably need more documentation on [...] With these criteria satisfied, we believe Python 3.14 is the right time frame for phase II of PEP 703.

(Note that these are requirements for entering phase II only. The decision to make free-threaded Python the default (phase III) is very different, and we expect it will revolve around community support, willingness, and showing clear benefit. That’s left for a future PEP.)

## Open Issues

 Should the Stable ABI be a strong requirement for “supported” status of the free-threaded build?


## x023: source [14] The 6 Pillars of the AWS Well-Architected Framework (Tutorial)

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Examples & Practices: Deploying applications across multiple AWS Availability Zones, taking automatic backups, scaling horizontally to increase availability using services like Auto Scaling, Route 53 for DNS-level failover, and Elastic Load Balancing , , .

> e access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26] and let demand drive capacity automatically. Five, manage change and automation. Use system changes, patches,
[6:33] config updates, deployments. They should all flow through automated pipelines, not manual interventions. The key services for implementing this are one
[6:41] cloudatch for monitoring, autoscaling for dynamic capacity, route 53 for DNS level failover, elastic load balancing,

> The 6 Pillars of the AWS Well-Architected Framework (Tutorial) - YouTube About Press Copyright Contact us Creators Advertise Developers Terms Privacy Policy & Safety How YouTube works Test new features NFL Sunday Ticket © 2026 Google LLC

[9:13] The key design principles here are number one, implementing cloud financial management. Create a culture where the team understands and cares about cloud
[9:21] costs using things like advis cost explorer and budgets to track and forecast spenting spending. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual dema

> ng. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual demand. Three, [...] [4:14] Your data, your IM policies, your encryption. So some key design principles are number one, you got to implement a strong identity foundation.
[4:21] Apply lease privilege access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26

> [9:13] The key design principles here are number one, implementing cloud financial management. Create a culture where the team understands and cares about cloud
[9:21] costs using things like advis cost explorer and budgets to track and forecast spenting spending. Two, adopt a consumption model. Pay for what you use.
[9:30] Move away from always on infrastructure toward event-driven autoscaling and serverless platforms where costs fluctuate with actual demand. Three, [...] [4:14] Your data, your IM policies, your encryption. So some key design principles are number one, you got to implement a strong identity foundation.
[4:21] Apply lease privilege access everywhere.
[4:23] No one should have more access than they need. Use IM roles not users wherever possible and use the IM identity center for human access. Two, enable
[4:31] traceability. Every action in your AWS environment should be logged and auditable. Cloud Trail is your friend. [...] [6:26] and let demand drive capacity automatically. Five, manage change and automation. Use system changes, patches,
[6:33] config updates, deployments. They should all flow through automated pipelines, not manual interventions. The key services for implementing this are one
[6:41] cloudatch for monitoring, autoscaling for dynamic capacity, route 53 for DNS level failover, elastic load balancing,


## x024: source [2] llama.cpp/tools/quantize/README.md at master · ggml-org/llama.cpp · GitHub

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Prompt processing is measured at 821.81 tokens per second (at 512 context) .

> all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t perform that action at this time.

| Measure | Q4\_K\_S | Q4\_K\_M | Q5\_K\_S | Q5\_K\_M | Q6\_K | Q8\_0 |
 ---  ---  --- 
| bits/weight | 4.6672 | 4.8944 | 5.5704 | 5.7036 | 6.5633 | 8.5008 |
| size (GiB) | 4.36 | 4.58 | 5.21 | 5.33 | 6.14 | 7.95 |
| prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 |
| text generation t/s @ 128 | 76.71 ±0.20 | 71.93 ±1.52 | 69.53 ±0.18 | 67.23 ±1.08 | 58.67 ±3.13 | 50.93 ±0.08 | [...] ```
# n

> 3.9960 4.2979 4.6672 size (GiB) 2.78 2.95 3.41 3.74 4.02 4.36 prompt processing t/s @ 512 798.91 ±6.40 784.45 ±7.85 752.17 ±7.94 783.44 ±9.92 761.17 ±7.55 818.55 ±9.58 text generation t/s @ 128 90.01 ±0.12 79.85 ±0.20 69.84 ±0.18 71.68 ±0.22 69.38 ±0.49 76.71 ±0.20 Measure Q4_K_S Q4_K_M Q5_K_S Q5_K_M Q6_K Q8_0 bits/weight 4.6672 4.8944 5.5704 5.7036 6.5633 8.5008 size (GiB) 4.36 4.58 5.21 5.33 6.14 7.95 prompt processing t/s @ 512 818.55 ±9.58 821.81 ±21.44 752.52 ±0.99 758.69 ±7.43 812.01 ±10.82 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.

> 32.1 GB 4.9 GB 70B 280.9 GB 43.1 GB 405B 1,625.1 GB 249.1 GB Quantization Several quantization methods are supported. They differ in the resulting model disk size and inference speed. For example, meta-llama/Llama-3.1-8B Measure IQ1_S IQ1_M IQ2_XXS IQ2_XS IQ2_S IQ2_M bits/weight 2.0042 2.1460 2.3824 2.5882 2.7403 2.9294 size (GiB) 1.87 2.01 2.23 2.42 2.56 2.74 prompt processing t/s @ 512 858.88 ±1.22 847.99 ±0.47 852.39 ±0.85 826.99 ±12.51 783.55 ±13.73 787.68 ±7.00 text generation t/s @ 128 79.73 ±0.79 72.92 ±0.14 79.86 ±0.22 78.04 ±0.46 77.30 ±2.47 74.44 ±0.15 Measure IQ3_XXS IQ3_XS IQ3_S IQ3_M IQ4_XS IQ4_NL bits/weight 3.2548 3.4977 3.6606 3.7628 4.4597 4.6818 size (GiB) 3.04 3.27 3.42 3.

> 73 ±0.79 72.92 ±0.14 79.86 ±0.22 78.04 ±0.46 77.30 ±2.47 74.44 ±0.15 Measure IQ3_XXS IQ3_XS IQ3_S IQ3_M IQ4_XS IQ4_NL bits/weight 3.2548 3.4977 3.6606 3.7628 4.4597 4.6818 size (GiB) 3.04 3.27 3.42 3.52 4.17 4.38 prompt processing t/s @ 512 813.88 ±6.53 708.71 ±1.26 798.78 ±8.81 768.70 ±13.73 771.80 ±11.38 806.03 ±7.07 text generation t/s @ 128 73.95 ±0.20 71.67 ±0.54 69.31 ±0.63 70.15 ±0.33 77.51 ±0.20 76.63 ±0.28 Measure Q2_K_S Q2_K Q3_K_S Q3_K_M Q3_K_L Q4_K_S bits/weight 2.9697 3.1593 3.6429 3.9960 4.2979 4.6672 size (GiB) 2.78 2.95 3.41 3.74 4.02 4.36 prompt processing t/s @ 512 798.91 ±6.40 784.45 ±7.85 752.17 ±7.94 783.44 ±9.92 761.17 ±7.55 818.55 ±9.58 text generation t/s @ 128 90.01 

> 2 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.53 text generation t/s @ 128 29.17 ±0.04 Background information on llama-quantize k-quants k-quants improvements and i-quants #2707 #2807 #4773 - 2-bit i-quants (inference) #4856 - 2-bit i-quants (inference) #4861 - importance matrix #4872 - MoE models #4897 - 2-bit quantization #4930 - imatrix for all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t p

> oc) · 12.1 KB master / README.md Copy path Top File metadata and controls Preview Code Blame 196 lines (146 loc) · 12.1 KB Raw Copy raw file Download raw file Outline Edit and raw actions quantize This tool takes a GGUF input model file, typically in a high-precision format like F32 or BF16, and converts it to a quantized format. Quantization reduces the precision of model weights (e.g., from 32-bit floats to 4-bit integers), which shrinks the model's size and can speed up inference. This process however, may introduce some accuracy loss which is usually measured in Perplexity (ppl) and/or Kullback–Leibler Divergence (kld). This can be minimized by using a suitable imatrix file. You can also

> | Measure | Q4\_K\_S | Q4\_K\_M | Q5\_K\_S | Q5\_K\_M | Q6\_K | Q8\_0 |
 ---  ---  --- 
| bits/weight | 4.6672 | 4.8944 | 5.5704 | 5.7036 | 6.5633 | 8.5008 |
| size (GiB) | 4.36 | 4.58 | 5.21 | 5.33 | 6.14 | 7.95 |
| prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 |
| text generation t/s @ 128 | 76.71 ±0.20 | 71.93 ±1.52 | 69.53 ±0.18 | 67.23 ±1.08 | 58.67 ±3.13 | 50.93 ±0.08 | [...] ```
# naive Q4_K_M quantization using default settings and 8 CPU threads. Output will be "ggml-model-Q4_K_M.gguf" #
```

```
# quantize model enabling re-quantization, leaving the output tensor unquantized and all others quantized at the same level (Q4_K) #
```

```
# quantize model using an importance matrix for specified tensors only (attn_v and ffn_down) #
```

```
# quantize model setting output tensor to Q5_K_M, token embeddings to Q3_K_M, and keeping the input file's shards #
``` [...] When running the larger models, make sure you have enough disk space to store all the intermediate files. As the models are currently fully loaded into memory, you will need adequate disk space to save them and sufficient RAM to load them. At the moment, memory and disk requirements are the same. For example (Llama 3.1):

| Model | Original size | Quantized size (Q4\_K\_M) |
 --- 
| 8B | 32.1 GB | 4.9 GB |
| 70B | 280.9 GB | 43.1 GB |
| 405B | 1,625.1 GB | 249.1 GB |


## x025: source [7] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By exploiting the asymmetric GPU memory hierarchy, FlashAttention achieves significant memory saving, changing the memory complexity from quadratic to linear , .

> erimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly a

> igh-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitio

> ention-2 reaches training speed of up to 225 TFLOPs/s per A100 GPU (72\% model FLOPs utilization).
...
erimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$

> ease quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly a
...
to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning between

> to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning between different thread blocks and warps on the GPU, causing either low-occupancy or unnecessary shared memory reads/writes. We propose FlashAttention-2, with better work partitioning to address these issues. In particular, we (1) tweak the algorithm to reduce the number of non-matmul FLOPs (2) parallelize the at

> imental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image

Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant 


## x026: source [24] Direct Preference Optimization (DPO) vs. RLHF — Klu

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** Nevertheless, DPO's offline nature means its performance can be bounded by the training data and it may not generalize as well to out-of-distribution generations as online RL methods .

> nment). You have noticed severe length-bias issues in your DPO-aligned models. Choose GRPO (RLVR) if: Your target capability has a checkable reward: math answers, passing test suites, valid tool calls, schema-conformant output. You can afford online sampling during training (multiple generations per prompt). You are building reasoning behavior rather than tuning tone or preference. Choose RLHF (PPO) if: You are training a frontier-class foundational model from scratch. You have a dedicated AI research team capable of stabilizing RL training loops. You need the model to actively explore and discover novel solutions that are not present in an offline dataset. DPO has made alignment accessible 

> search team capable of stabilizing RL training loops. You need the model to actively explore and discover novel solutions that are not present in an offline dataset. DPO has made alignment accessible outside large, well-funded AI labs. Teams that understand its mathematical basis and limitations can build well-aligned custom models with much less engineering overhead. Frequently Asked Questions Does DPO completely replace SFT? No. Direct Preference Optimization requires a competent reference model to start. You must first perform Supervised Fine-Tuning (SFT) to teach the model the format and basic domain knowledge before applying DPO to align its preferences. How much preference data is need

> el to start. You must first perform Supervised Fine-Tuning (SFT) to teach the model the format and basic domain knowledge before applying DPO to align its preferences. How much preference data is needed for DPO? While foundation models use hundreds of thousands of preference pairs, highly targeted enterprise DPO can be effective with as few as 2,000 to 5,000 high-quality, domain-specific pairs. Did GRPO make DPO obsolete? No. GRPO and DPO solve different problems. GRPO needs a verifiable or model-scored reward computed online during training, which fits reasoning tasks. DPO learns from offline preference pairs, which fits subjective quality targets like tone, helpfulness, and safety where no

> l-scored reward computed online during training, which fits reasoning tasks. DPO learns from offline preference pairs, which fits subjective quality targets like tone, helpfulness, and safety where no automatic checker exists. Current post-training recipes, such as AI2's Tulu 3, use DPO for preference alignment and an RL stage for verifiable skills in the same pipeline. Can I use synthetic data for DPO? Yes. A common technique is Constitutional AI or AI feedback (RLAIF or DPO-AIF), where a stronger model, acting as an LLM-as-a-judge , generates responses and picks the winner, creating synthetic preference pairs that are then used to run DPO on a smaller, open-weights model. Key facts Compare

>  of y_l , it can inadvertently suppress valid tokens that happened to appear in the losing response. If the losing response started with a valid phrase like "Here is the summary you requested:" but ended poorly, DPO will decrease the probability of that opening phrase too. Over time, this can degrade the model's underlying language capabilities, a phenomenon known as likelihood displacement. 3. Out-of-Distribution (OOD) Degradation PPO explores the generation space during training, meaning the reward model evaluates outputs the policy is actively generating. DPO, however, is trained entirely on offline data (responses generated by some previous model). If the active policy begins generating 

> mory (the active model and the reference model) instead of the four PPO keeps (actor, [...] The practical rule: offline preference data and a subjective quality target favor DPO or a variant; a verifiable reward and a reasoning target favor GRPO-style RLVR. Frontier labs run both, in sequence.

## Known Limitations & Failure Modes of DPO

DPO has real limitations that enterprise AI teams should account for during implementation.

### 1. Length Bias [...] ### 3. Out-of-Distribution (OOD) Degradation

PPO explores the generation space during training, meaning the reward model evaluates outputs the policy is actively generating. DPO, however, is trained entirely on offline data (responses gener

> Here `y_w` is the winning response and `y_l` is the losing response, and `sigma` is the logistic sigmoid function. In plain terms, DPO increases the likelihood of the winning response and decreases the likelihood of the losing response, scaled by how far the active policy `pi` has diverged from the reference policy `pi_ref`. All of this runs on standard gradient descent, requiring only two models in memory (the active model and the reference model) instead of the four PPO keeps (actor, [...] The practical rule: offline preference data and a subjective quality target favor DPO or a variant; a verifiable reward and a reasoning target favor GRPO-style RLVR. Frontier labs run both, in sequence.

## Known Limitations & Failure Modes of DPO

DPO has real limitations that enterprise AI teams should account for during implementation.

### 1. Length Bias [...] ### 3. Out-of-Distribution (OOD) Degradation

PPO explores the generation space during training, meaning the reward model evaluates outputs the policy is actively generating. DPO, however, is trained entirely on offline data (responses generated by some previous model). If the active policy begins generating outputs that differ significantly from the training data, DPO provides no corrective signal, and the model can veer out of distribution and degrade in quality.


## x027: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** It's effectively a binary occurrence model, where the term's frequency in the document doesn't matter beyond 1 .

> b + b·|D|/avgdl) piece inflates the denominator for documents longer than average, applying the length handicap. Two knobs, k1 and b , and each deserves its own section, because they answer the two questions every search tuner eventually asks: how much should repetition matter, and how much should length matter? The saturation curve: what k1 really does # Set aside length normalisation for a moment (that is b = 0 ) and the frequency part of the formula becomes f·(k1+1) / (f + k1) . Watch what that does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would cont

> even scoring every candidate. No model inference, no matrix multiplication, no GPU anywhere on the query path: this is the structural reason the sparse leg of your hybrid stack is effectively free. BM25 in code: Python and Elasticsearch # bm25s_demo.py elasticsearch_settings.json Copy # pip install bm25s import bm25s corpus = [ "pgvector adds vector similarity search to Postgres" , "HNSW is the default index in most vector databases" , "BM25 ranks documents by term frequency and rarity" , "Error E4022 means the index build ran out of memory" , ] # Tokenise and index: stemming folds 'ranks' and 'ranking' together retriever = bm25s.BM25() retriever.index(bm25s.tokenize(corpus, stemmer = None )

> lisation. If your documents have structure, this is usually the highest-value upgrade, and it is what engines like Weaviate apply across properties in hybrid mode. BM25+ patches a subtle unfairness to very long documents: in plain BM25, a long document that does contain the term can score below the floor a short irrelevant document gets, and BM25+ adds a small constant so any occurrence always beats none. BM25L attacks the same bias by a different route. Both matter mainly at the long tail of document lengths; chunked RAG corpora rarely notice. The genuinely modern successor is learned sparse retrieval . Models like SPLADE keep BM25's sparse, inverted-index machinery but let a neural network

>  instead of comparing against everything. Second, scoring needs no model: every quantity in the formula (term counts, IDF, document lengths) is precomputed at indexing time, so scoring a candidate is a handful of multiplications. Engines like Lucene add block-max WAND on top, skipping whole blocks of documents whose best possible score cannot reach the current top-k. There is no model inference, matrix multiplication or GPU anywhere on the query path. 05 What do the k1 and b parameters do? k1 controls term-frequency saturation: how long repeated occurrences of a term keep adding score before the curve flattens near its k1+1 ceiling. Lower values mean matching at all is what counts; higher va

> at does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would contribute BM25 contribution: f(k1+1)/(f+k1) 1 1 1.00 2 2 1.38 5 5 1.77 10 10 1.96 100 100 2.17 (approaching the 2.2 ceiling) Illustrative arithmetic with k1 = 1.2 and length normalisation switched off: the contribution of one term as its count in a document grows. Raw counting would score the last row 100; BM25 caps the whole curve below k1 + 1 = 2.2. This is term-frequency saturation , and it is the single most important behaviour in the formula. The second occurrence of a term is worth a lot; the

> 100; BM25 caps the whole curve below k1 + 1 = 2.2. This is term-frequency saturation , and it is the single most important behaviour in the formula. The second occurrence of a term is worth a lot; the tenth adds little; the hundredth adds almost nothing. A document stuffed with a keyword gains essentially nothing over one that mentions it a handful of times, which is why BM25 killed the 1990s trick of invisible keyword walls. k1 is the shape of that curve. Lower it toward zero and the score barely cares whether a term appears once or fifty times, so matching at all is what counts; this suits short fields like titles. Raise it and repetition keeps paying for longer. That can suit long technic

> Your embeddings fumble error codes, SKUs and names, and the algorithm that catches them was published in 1994. How BM25 scores relevance, what k1 and b actually do, and why every serious retrieval stack still runs it next to vectors. That is exactly why they fumble the queries where meaning is not the point: exact codes, product SKUs, function names, rare names. And in 2026 it is not legacy. This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. * Say what `k1` and `b` control, what the defaults are, and when touching them is justified. * Run BM25 in Python with bm25s and tune it in Elasticsearch. * Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation. * Describe why k1 caps a term's contribution and what b=0 and b=1 mean. * Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch.


## x028: source [5] Interpreting Machine Learning Models with SHAP Values: Application to Crude Protein Prediction in Tamani Grass Pastures

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

> framework, SHAP values allow for the measurement of the individual contribution of each feature to a specific prediction. The prediction for a given instance is decomposed into additive contributions assigned to each variable, such that the sum of these parts equals the model’s output exactly—a property known as efficiency. This local decomposition faithfully represents the model’s behavior, as it accounts for all possible combinations of input features and computes their average marginal [...] Based on Shapley value theory, which originates from cooperative game theory, the SHAP approach fairly distributes the importance of each predictor variable by considering all possible combinations of

> ing the difference between the expected model output; this is the case if no information about the features are known (the base value, E[f(z)]) and the current prediction is f(x). In this framework, SHAP [...] A single variable may be associated with multiple instances, which vary in both color and SHAP values. This variation reflects the specific influence of each value on the model output. For example, for the variable N_DOSE, several pink points show positive SHAP values, indicating that higher N doses contribute to an increase in the prediction. Conversely, blue points show negative SHAP values, suggesting that lower N doses are associated with a reduction in the model output (Figure 4).

> Based on Shapley value theory, which originates from cooperative game theory, the SHAP approach fairly distributes the importance of each predictor variable by considering all possible combinations of features. SHAP values quantify the impact of each variable on the model’s prediction by computing the difference between the expected model output; this is the case if no information about the features are known (the base value, E[f(z)]) and the current prediction is f(x). In this framework, SHAP [...] A single variable may be associated with multiple instances, which vary in both color and SHAP values. This variation reflects the specific influence of each value on the model output. For exampl

> framework, SHAP values allow for the measurement of the individual contribution of each feature to a specific prediction. The prediction for a given instance is decomposed into additive contributions assigned to each variable, such that the sum of these parts equals the model’s output exactly—a property known as efficiency. This local decomposition faithfully represents the model’s behavior, as it accounts for all possible combinations of input features and computes their average marginal [...] Based on Shapley value theory, which originates from cooperative game theory, the SHAP approach fairly distributes the importance of each predictor variable by considering all possible combinations of features. SHAP values quantify the impact of each variable on the model’s prediction by computing the difference between the expected model output; this is the case if no information about the features are known (the base value, E[f(z)]) and the current prediction is f(x). In this framework, SHAP [...] A single variable may be associated with multiple instances, which vary in both color and SHAP values. This variation reflects the specific influence of each value on the model output. For example, for the variable N_DOSE, several pink points show positive SHAP values, indicating that higher N doses contribute to an increase in the prediction. Conversely, blue points show negative SHAP values, suggesting that lower N doses are associated with a reduction in the model output (Figure 4).


## x029: source [9] FlashAttention-2: Optimized Transformer Attention

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By implementing these techniques, FlashAttention achieves substantial speedups (2-4x for FlashAttention-1, up to 3x faster for FlashAttention-2 over previous FlashAttention, and 1.5-2.0x faster for FlashAttention-3 with FP16) .

> ar computation overhead. It introduces innovations such as online softmax fusion, 2D tiling for enhanced GPU occupancy, and split-Q partitioning to eliminate costly shared memory reductions. Empirical benchmarks show substantial speedups, achieving up to 3× faster performance on modern GPUs compared to traditional and previous FlashAttention approaches. FlashAttention-2 is an optimized attention kernel designed to address inefficiencies in transformer attention computation, particularly for long sequence processing. It extends the IO-aware tiling and online softmax methodology of FlashAttention , with significant enhancements in parallelism, memory access patterns, and arithmetic efficiency.

> ng the full S=QK⊺∈RN×N8 and S=QK⊺∈RN×N9 blocks. This fuse-execute approach eliminates intra-block shared-memory communication and synchronization, reducing cross-warp traffic by P=softmax(S)∈RN×N0 [...] FlashAttention-2 is an advanced attention kernel that enhances transformer efficiency by optimizing memory access patterns and reducing scalar computation overhead.
 It introduces innovations such as online softmax fusion, 2D tiling for enhanced GPU occupancy, and split-Q partitioning to eliminate costly shared memory reductions.
 Empirical benchmarks show substantial speedups, achieving up to 3× faster performance on modern GPUs compared to traditional and previous FlashAttention approaches.

> ( S ) ∈ R N × N P = \mathrm{softmax}(S) \in\mathbb{R}^{N \times N} P = softmax ( S ) ∈ R N × N 7 relative to FlashAttention, while preserving the matmul efficiency. The per-output-row state storage requirement is reduced (one float P = s o f t m a x ( S ) ∈ R N × N P = \mathrm{softmax}(S) \in\mathbb{R}^{N \times N} P = softmax ( S ) ∈ R N × N 8 instead of two). 4. Empirical Performance and Model-Level Results FlashAttention-2 achieves substantial speedups on the NVIDIA A100-80GB GPU in both kernel-level and end-to-end training settings. 4.1. Kernel-Level TFLOP/s Measured at P = s o f t m a x ( S ) ∈ R N × N P = \mathrm{softmax}(S) \in\mathbb{R}^{N \times N} P = softmax ( S ) ∈ R N × N 9, O =

>  TFLOP/s (~62%) 1.3B @ 8K tokens 72 TFLOP/s 170 TFLOP/s 220 TFLOP/s (~70%) 2.7B @ 2K tokens 149 TFLOP/s 189 TFLOP/s 205 TFLOP/s (~65%) 2.7B @ 8K tokens 80 TFLOP/s 175 TFLOP/s 225 TFLOP/s (~72%) FlashAttention-2 is consistently 1.3 O = P V ∈ R N × d O = PV \in\mathbb{R}^{N \times d} O = P V ∈ R N × d 4 faster than FlashAttention and up to O = P V ∈ R N × d O = PV \in\mathbb{R}^{N \times d} O = P V ∈ R N × d 5 faster than no-FlashAttn baselines. 5. Efficiency Relative to Matrix Multiplication and Remaining Obstacles Whereas optimized GEMM reaches 80–90% of theoretical peak due to fine-grained register/SRAM usage and lack of scalar operations, FlashAttention-2 achieves 50–73%. The dominant limi

> Remaining Obstacles Whereas optimized GEMM reaches 80–90% of theoretical peak due to fine-grained register/SRAM usage and lack of scalar operations, FlashAttention-2 achieves 50–73%. The dominant limiting factors are: Residual non-matmul operations (exp/log/pointwise scaling) capped at ~19 TFLOP/s Atomic additions for O = P V ∈ R N × d O = PV \in\mathbb{R}^{N \times d} O = P V ∈ R N × d 6 in the backward pass introduce DRAM stalls Register pressure and shared-memory allocation restrict block sizes to 64–128 Hardware advances such as H100’s TMA (async DMA), fourth-generation Tensor Cores with fp8, and faster exp/log primitives are projected to further reduce these inefficiencies. A plausible 

>  sequence processing. It extends the IO-aware tiling and online softmax methodology of FlashAttention , with significant enhancements in parallelism, memory access patterns, and arithmetic efficiency. Empirical benchmarks demonstrate substantial kernel- and model-level speedups across a range of hardware and sequence lengths, closing the gap to raw matrix multiplication efficiency on modern GPUs ( Dao, 2023 ). 1. Background and Baseline: FlashAttention The transformer architecture computes, for each attention head and sequence of length N N N with head dimension d d d : S = Q K ⊺ ∈ R N × N S = QK^\intercal \in\mathbb{R}^{N \times N} S = Q K ⊺ ∈ R N × N P = s o f t m a x ( S ) ∈ R N × N P = \

> A naïve implementation requires O(N2) memory for S and P, with O(N2d) FLOPs and O(N2) memory moves dominating runtime. FlashAttention executes attention in an on-chip tiled loop, avoiding redundant off-chip memory traffic by fusing online softmax computation with GEMM and never externalizing d0 or d1. This reduces memory usage to d2 and provides a 2–4× speedup over tuned PyTorch/CuDNN baselines. However, on NVIDIA A100 GPUs, this approach only achieves 25–40% of peak TFLOP/s due to limited [...] Within each thread block, standard FlashAttention used a split-K strategy, dividing S=QK⊺∈RN×N6 columns among warps and performing explicit reductions in shared memory. FlashAttention-2 instead assigns disjoint S=QK⊺∈RN×N7 row subsets to each warp, with all warps broadcasting and independently accessing the full S=QK⊺∈RN×N8 and S=QK⊺∈RN×N9 blocks. This fuse-execute approach eliminates intra-block shared-memory communication and synchronization, reducing cross-warp traffic by P=softmax(S)∈RN×N0 [...] FlashAttention-2 is an advanced attention kernel that enhances transformer efficiency by optimizing memory access patterns and reducing scalar computation overhead.
 It introduces innovations such as online softmax fusion, 2D tiling for enhanced GPU occupancy, and split-Q partitioning to eliminate costly shared memory reductions.
 Empirical benchmarks show substantial speedups, achieving up to 3× faster performance on modern GPUs compared to traditional and previous FlashAttention approaches.


## x030: source [2] Advanced HPA in Kubernetes

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** Another example: 8 pods averaging 70% usage with a 60% target yields `ceil(8 * (70/60)) = ceil(9.33) = 10` desired replicas .

> oo low or too high. Let’s go over an example first. I know it is simple math but we will dive into the philosophy of the formula and we need an example first. Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 5 and a maximum pod count of 14. Current deployment status is : 8 pods averaging %70 usage. desiredReplicas = ceil[8*(70/60)] = ceil(9.33) = 10 This is what’s happening under the hood Control loop checks HPA usage with a period controlled by the controller manager's “--horizontal-pod-autoscaler-sync-period” flag (with a default value of 15 seconds). Calculation above happens. If “currentMetricValue/desiredMetricValue” is too close to 1, scalin

> Value )]

What does this mean? Let’s break it down!

desiredReplicas: Replica count that will be sent to the controller after calculations.

ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13.

currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. [...] Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: 8 pods averaging %70 usage.

desiredReplicas = ceil[8\(70/60)] = ceil(9.33) = 10

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     


> value for scaling down operations, 0% for the scaling up operations. Pod metrics are skipped after the pod starts. This period can be set by the “--horizontal-pod-autoscaler-cpu-initialization-period” flag (with a default value of 300 seconds). Example Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 12 and a maximum pod count of 16. Current deployment status is : There are 14 total pods. 10 pods averaging %85 usage. 2 pods are failing. 2 pods are ready but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.

> Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: 8 pods averaging %70 usage.

desiredReplicas = ceil[8\(70/60)] = ceil(9.33) = 10

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     
   desiredReplicas = ceil[10\(85/60)] = ceil(14.16) = 15 > 14
2. It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in.
3. Failed pods and not ready pods are always 0% of the desired value.  
     
   Now average is [(10\85)+(2\0)]/12.

> dy but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.16) = 15 > 14 It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in. Failed pods and not ready pods are always 0% of the desired value. Now average is [(10*85)+(2*0)]/12 . Pods that have been ready but missing metrics are considered at desired usage for scaling up operations (Note that this is also 0% for scaling down operations). Now average is [(10*85)+(2*0)+(2*60)]/14 = 69.

> ics like thread-count. Although those fundamental functions serve most use-cases, if we are aware of what can be done more with HPA, we can find better solutions for our problems. Let’s start with internals HPA has an algorithm that looks like this: desiredReplicas = ceil[currentReplicas * ( currentMetricValue / desiredMetricValue )] What does this mean? Let’s break it down! desiredReplicas: Replica count that will be sent to the controller after calculations. ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13. currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. currentMetricValue: Current

> desiredReplicas = ceil[currentReplicas \ ( currentMetricValue / desiredMetricValue )]

What does this mean? Let’s break it down!

desiredReplicas: Replica count that will be sent to the controller after calculations.

ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13.

currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. [...] Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 5 and a maximum pod count of 14.

Current deployment status is: 8 pods averaging %70 usage.

desiredReplicas = ceil[8\(70/60)] = ceil(9.33) = 10

## 

## This is what’s happening under the hood [...] 1. Formula is applied on all normal pods.  
     
   desiredReplicas = ceil[10\(85/60)] = ceil(14.16) = 15 > 14
2. It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in.
3. Failed pods and not ready pods are always 0% of the desired value.  
     
   Now average is [(10\85)+(2\0)]/12.


## x031: source [15] K-fold cross validation

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** Test/Validation Set: The remaining single fold is held out and used as the test or validation set to evaluate the model's performance , , , , .

> rved.

1. Data splitting: The dataset is divided into k subsets (or folds) of roughly equal size. These subsets are disjoint, meaning that no data points are shared between them.
2. Model training and evaluation: The training and evaluation process is repeated k times, where each fold is used as a validation set once while the other k-1 folds are used for training. So, in each iteration, the model is trained on k-1 folds and evaluated on the remaining one. [...] 1. Reduced bias: Using multiple folds for training and evaluation helps to reduce bias in performance estimation compared to a single train-test split.
2. Efficient data utilization: k-fold cross-validation allows better utilization 

> e error Median absolute error Mean absolute percentage error Median absolute percentage error R squared Root mean squared. Advantages Some advantages of k-fold cross-validation are the following: Reduced bias: Using multiple folds for training and evaluation helps to reduce bias in performance estimation compared to a single train-test split. Efficient data utilization: k-fold cross-validation allows better utilization of available data, as all data points get to be part of both training and validation sets. Model comparison: k-fold cross-validation enables a fair comparison between different models since each model is evaluated on the same data subsets. K-fold visualizations After you run k

> olds for training and evaluation helps to reduce bias in performance estimation compared to a single train-test split.
2. Efficient data utilization: k-fold cross-validation allows better utilization of available data, as all data points get to be part of both training and validation sets.
3. Model comparison: k-fold cross-validation enables a fair comparison between different models since each model is evaluated on the same data subsets. [...] You are here:

# K-fold cross validation

K-fold is a Model evaluation option under the Machine Learning Predictions Algorithms & Settings section. K-fold cross-validation assesses the performance and robustness of a machine learning model by partitio

> 5 or 10, but other values can be used depending on the size and characteristics of the dataset. the default k value for Analytics Explorer is 5. The process The process of k-fold cross-validation involves the following steps: Data splitting: The dataset is divided into k subsets (or folds) of roughly equal size. These subsets are disjoint, meaning that no data points are shared between them. Model training and evaluation: The training and evaluation process is repeated k times, where each fold is used as a validation set once while the other k-1 folds are used for training. So, in each iteration, the model is trained on k-1 folds and evaluated on the remaining one. Performance metrics: Stand

> s used as a validation set once while the other k-1 folds are used for training. So, in each iteration, the model is trained on k-1 folds and evaluated on the remaining one. Performance metrics: Standard performance metrics are computed for each iteration. These metrics provide an indication of how well the model generalizes to unseen data. These metrics are listed under Median Metric for all Folds. You want to minimize the error metrics and maximize R squared and Root mean squared. Mean absolute error Median absolute error Mean absolute percentage error Median absolute percentage error R squared Root mean squared. Advantages Some advantages of k-fold cross-validation are the following: Redu

> idation sets. Model comparison: k-fold cross-validation enables a fair comparison between different models since each model is evaluated on the same data subsets. K-fold visualizations After you run k-fold model evaluation, four visualizations are produced: K-Fold Result Table—standard statistics per fold Median Metric for all Folds —median value for each statistic (listed above) Predicted vs Actual —scatter plot of predicted value (Y axis) vs actual value (X axis) Percentage Error per Fold —a line graph of the statistic metric of each fold, with the max, median, and min values plotted as horizontal lines. Note that you want to look out for unexplained spikes in these results. Referring to t

> 1. Data splitting: The dataset is divided into k subsets (or folds) of roughly equal size. These subsets are disjoint, meaning that no data points are shared between them.
2. Model training and evaluation: The training and evaluation process is repeated k times, where each fold is used as a validation set once while the other k-1 folds are used for training. So, in each iteration, the model is trained on k-1 folds and evaluated on the remaining one. [...] 1. Reduced bias: Using multiple folds for training and evaluation helps to reduce bias in performance estimation compared to a single train-test split.
2. Efficient data utilization: k-fold cross-validation allows better utilization of available data, as all data points get to be part of both training and validation sets.
3. Model comparison: k-fold cross-validation enables a fair comparison between different models since each model is evaluated on the same data subsets. [...] You are here:

# K-fold cross validation

K-fold is a Model evaluation option under the Machine Learning Predictions Algorithms & Settings section. K-fold cross-validation assesses the performance and robustness of a machine learning model by partitioning the data into multiple subsets, iteratively training and evaluating the model, and averaging the results to obtain a more reliable evaluation of the model's effectiveness.


## x032: source [15] 5 things you should know about pandas 2.0 - Eidos.ai

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** While the integration of PyArrow in pandas 2.0 marks a major milestone , it's important to approach its usage with certain considerations:

> rating Apache Arrow as a backend for DataFrame and Series operations. Apache Arrow provides better support for data types such as strings and missing values, which were limitations in NumPy. This change has been implemented in stages, starting with the addition of an API for Extension Arrays in pandas 1.5 and the implementation of a string data type based on Arrow in 2020. With the addition of Apache Arrow support for all data types in pandas 2.0, it marks a major milestone in the evolution of pandas and justifies the release of a new major version. Pandas 2 is backwards compatible By default, pandas 2.0 will continue to use the original data types when creating Series or DataFrame objects. 

> f our series about the possibilities of hand recognition technology. Here, we dive the design, training, and testing of a Hand Keypoint detector, a Neural Network capable of detecting and tracking hand movements. Marcelo Ortega 3/31/2023 Playing with 3D Body Detection with SMPLify-X Exploring how to extract a complete 3D human body pose from just a single image using SMPLify-X, a revolutionary method to generate a complex, expressive 3D model of the human body, including hands, face, and body Marcelo Ortega Let’s Start a Project Together! Contact Us

With the addition of Apache Arrow support for all data types in pandas 2.0, it marks a major milestone in the evolution of pandas and justifies

> andas and justifies the release of a new major version. Pandas 2 is backwards compatible By default, pandas 2.0 will continue to use the original data types when creating Series or DataFrame objects. This means that the changes in the way that data types are handled are optional and can be explicitly specified when needed, rather than being applied globally to all operations. This approach helps to ensure backwards compatibility for existing code, as it allows users to continue using the original data types by default, while also providing the flexibility to use the new Arrow-backed data types when desired. There are some incompatibilities, however. Check out the documentation for specifics.

>  PyArrow is the Python implementation of Apache Arrow and provides a set of APIs for working with Arrow data structures, as well as for reading and writing Arrow data from various data sources, such as CSV and Parquet. Starting with version 1.5, Apache Arrow support for all data types was added to pandas (though it was deemed experimental at the time). In pandas 2.0, this support was made official, with the pyarrow backend providing substantial memory usage reduction and performance improvements when dealing with non-numeric data types (see these examples ). This is especially true when compared to the numpy backend, which was not optimized for these types. By using Arrow, pandas can rely on

> suming. ‍ Copy-on-Write is a technique that avoids unnecessary copying of data by only copying the affected data when modifications are made, instead of copying the entire dataset. It provides efficient memory usage, improved performance, faster operations, data integrity, and simplified code management, making it a useful approach in various programming scenarios. ‍ Copy-on-Write improvements have been introduced in pandas 2.0, but are not enabled by default. However, it is possible to enable them either locally or globally, depending on your needs. Check out the commands here . ‍ In summary Pandas 2 introduces more efficient memory management options that can greatly simplify the work of u

> Eidos Blog - 5 things you should know about pandas 2.0 Back to Blog 5 things you should know about pandas 2.0 Valeria Romero May 3, 2023 Introduction On April 3, 2023, pandas 2.0 was released, marking a significant change in how data representation in memory is handled by pandas. Despite this change, the release has been designed to avoid breaking existing pandas code or disrupting users' familiarity with pandas. Pandas has been decoupling from its initial reliance on NumPy and gradually incorporating Apache Arrow as a backend for DataFrame and Series operations. Apache Arrow provides better support for data types such as strings and missing values, which were limitations in NumPy. This chan


## x033: source [9] Re-ranking for RAG - Cross-Encoder Guide | Data AI Hub

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** Furthermore, applying metadata filters *before* reranking can help refine the candidate set even further .

> oose based on ops preference and data sensitivity. Can I use an LLM as a reranker? Yes (LLM-as-judge), but it's 10–50x slower and more expensive than a dedicated cross-encoder. Use LLM reranking only for high-stakes queries where latency and cost are acceptable. Should I rerank before or after metadata filtering? After filtering. Apply tenant/permission filters during initial retrieval, then rerank the filtered candidates. Never rerank documents the user shouldn't access. What if reranking makes results worse? Rare, but possible if the reranker model doesn't match your domain. Evaluate on your test set. Try a different reranker model. Check if chunks are too long (truncation). Can I cache re

> Re-ranking for RAG - Cross-Encoder Guide | Data AI Hub Prerequisites RAG Embedding Models Hybrid Search Quick Summary Re-ranking uses cross-encoders to rescore a shortlist of retrieved documents for precision before LLM generation. One Analogy Initial retrieval is casting a wide net; reranking picks the best fish from the catch before serving dinner. Engineering Rule Retrieve 20–50 with bi-encoders, rerank to 3–5 with a cross-encoder — never skip measuring precision@3 on your golden set. Try the Reranking Lab Retrieve broadly with Hybrid RAG, then refine candidate ordering with a cross-encoder before selecting the final context for generation. Try Interactive Lab TL;DR TL;DR Why This Matters

>  Reranking Lab Retrieve broadly with Hybrid RAG, then refine candidate ordering with a cross-encoder before selecting the final context for generation. Try Interactive Lab TL;DR TL;DR Why This Matters The Problem Re-ranking Solves How We Got Here What Is Re-ranking? How Re-ranking Works Architecture Step-by-Step Flow Real Production Example Design Decisions Comparisons Common Mistakes Where It Breaks Down When NOT to Use Re-ranking Running in Production Related Guides Interview Questions Key Takeaways FAQs References Further Reading TL;DR Reranking re-scores retrieved documents using a cross-encoder that jointly evaluates query-document relevance - far more accurate than bi-encoder similarit

>  pipeline: Diagram: Production rerank architecture flowchart TB Q[User query] --> H[Hybrid retriever] H --> F[Metadata filters] F --> C[Candidates k=25] C --> D[Deduplicate by doc] D --> RR[Cross-encoder rerank] RR --> T[Top-n to LLM] T --> G[Generate + cite] RR --> Log[Score logging] Apply tenant and permission filters before reranking; log scores for failure diagnosis. Key parameters: Initial retrieval k : How many candidates to fetch (20–50) Rerank top-n : How many to pass to the LLM (3–5) Score threshold : Minimum reranker score to include (optional, model-dependent) Step-by-Step Flow Step 1: Configure initial retrieval for recall. Retrieve top-20 to top-50 using hybrid search . Cast a w

> on@3 and nDCG with and without reranking. A/B test with live traffic. Benchmark on your own corpus and query distribution — published reranker scores are useful for comparison but should not replace evaluation on production-like workloads. Security API rerankers send document text to third parties. Self-hosted for sensitive content. Apply metadata filters before reranking. Important Reranking is a common production pattern for RAG when initial retrieval recall is solid but precision@k is weak. Added latency is often ~100–300ms in typical deployments — measure precision@3 on your golden set and against your SLA before skipping it. Related Guides Concept guides RAG : The pipeline reranking imp

> dded latency is often ~100–300ms in typical deployments — measure precision@3 on your golden set and against your SLA before skipping it. Related Guides Concept guides RAG : The pipeline reranking improves. Hybrid Search : Initial retrieval that feeds the reranker. Embedding Models : Bi-encoders used before reranking. Retrieval Evaluation : Measure precision@3 and nDCG impact. Late Interaction Retrieval : Alternative or complementary precision stage. Metadata Filtering : Apply filters before reranking. ANN Indexes : First-stage recall that reranking depends on. Vector Search : Bi-encoder retrieval foundation. Rankings Best Vector Databases Comparisons Qdrant vs Pinecone · Pinecone vs Weaviat

> Reranking uses cross-encoders to precisely score query-document relevance after initial retrieval.
 Retrieve many (20–50), rerank to few (3–5) — a standard deployed pattern.
 Often one of the highest-ROI retrieval improvements after fixing recall@k.
 Always apply metadata filters before reranking, not after.
 Log reranker scores to diagnose retrieval vs ranking failures.
 Example production models (current as of writing): Cohere Rerank (API) and `bge-reranker-v2-m3` (self-hosted).

## FAQs [...] ```
sequenceDiagram participant U as User participant R as Retriever participant RR as Reranker participant L as LLM U->>R: question R->>R: hybrid top-25 R->>RR: query + 25 chunks RR->>RR: cross-encoder scores RR->>L: top-5 chunks + question L-->>U: answer + citations 
```

Reranking sits between retrieval and generation — typically 100–300ms for 25 document pairs.

## Architecture

Reranking sits between retrieval and generation in the query pipeline:

Diagram: Production rerank architecture [...] Managed APIs (Cohere Rerank) and open models (`bge-reranker-v2-m3`) made reranking accessible without training custom rankers. Vector databases such as Qdrant and Weaviate now integrate rerankers in query pipelines.

## What Is Re-ranking?

Re-ranking is a second-stage retrieval step that takes an initial set of candidate documents and reorders them by true relevance to the query. The reranker model (typically a cross-encoder) scores each query-document pair directly.


## x034: source [5] BM25’s other parameter - WTF is k3?

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** A lower `k1` means that term frequency saturates more quickly, implying that even a few occurrences of a term are highly significant, and further occurrences add little value.

> BM25’s other parameter - WTF is k3? Don't fill this out if you're human: Doug's search blog and newsletter Subscribe Learn more Check your email to confirm your subscription back home BM25’s other parameter - WTF is k3? March 6th, 2026 You may know BM25 lets you tune two parameters: k1: how quickly to saturate document term frequency’s contribution b: how much to bias towards below average length docs What you may NOT know is there is another parameter k3 What does k3 do? It handles repeated query terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So f

> ry terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So for the query, “Best dog toys for rambunctious dog” Lucene engines count dog twice Terrier, with k3=8, would count in 1.8 times: ((8 + 1) * 2) / (8 + 2) = 18 / 10 = 1.8 Which is right? For traditional search queries, we ignore k3. A few keywords usually don’t have repeated terms. In today’s question answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signup

> or humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear

> ne ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

> answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signups available here ​ ​ ​ This is part of Doug’s Daily Search tips - subscribe here Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents Learn the latest AI search skills with the authors of AI-Powered Search . Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parame

> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.


## x035: source [1] Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** Multi-threaded Performance: For CPU-bound applications designed with threading in mind, free-threaded Python can scale near-linearly, leading to substantial speedups and full utilization of multi-core hardware , , , , .

>  Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code. It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779). Single-threaded performance is 5-10% slower, but multi-threaded CPU-bound work scales near-linearly. Use sys._is_gil_enabled() to check your build and install free-threaded builds with the 't' suffix. Not all libraries are compatible yet; test thoroughly before adopting. Code Examples python import sys import threading import time def cpu_task (): total = 0 for i in range ( 10_000_000 ): total += i return total # Single-threaded timing start = time.perf_counter() for _ in range ( 4 ): c

> _time :.2f } s" ) print ( f "Parallel: { parallel_time :.2f } s" ) print ( f "Speedup: { serial_time / parallel_time :.2f } x" ) ✓ Completed

Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code.
 It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779).
 Single-threaded performance is 5-10% slower, but multi-threaded CPU-bound work scales near-linearly.
 Use `sys._is_gil_enabled()` to check your build and install free-threaded builds with the 't' suffix. [...] ### Key Concepts

 Free-threading: A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for P

> Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza Introduction Free-threaded Python (PEP 703, PEP 779) is the most significant change to CPython's execution model in decades: it removes the Global Interpreter Lock, allowing multiple OS threads to execute Python bytecode truly in parallel. This lesson covers what free-threading is, how it evolved, its performance characteristics, and how to check whether your Python build supports it. Key Concepts Free-threading : A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for Python code. PEP 703 : The proposal to make the GIL optional in CPython, first implemented experimentally in 

> ey had to use multiprocessing (with its serialization overhead and memory duplication) or rewrite hot loops in C. With free-threaded Python, they can use plain threading.Thread to distribute computation across all cores, getting near-linear speedup without changing their data structures or serializing arguments. Deep Dive The Evolution Python 3.13 : Experimental free-threading support (PEP 703) Python 3.14 : Officially supported (PEP 779), performance penalty reduced to 5-10% on single-threaded code Performance Characteristics Scenario GIL Python Free-Threaded Single-threaded Baseline ~5-10% slower (improved in 3.14) Multi-threaded CPU No speedup Near-linear scaling Multi-threaded I/O Good S

> code Performance Characteristics Scenario GIL Python Free-Threaded Single-threaded Baseline ~5-10% slower (improved in 3.14) Multi-threaded CPU No speedup Near-linear scaling Multi-threaded I/O Good Similar Checking Your Build python import sys # Check if free-threading is available if hasattr (sys, '_is_gil_enabled' ): if sys._is_gil_enabled(): print ( "GIL is enabled" ) else : print ( "Free-threaded mode!" ) else : print ( "Standard GIL Python" ) # Python version info print (sys.version) # Shows 't' suffix for free-threaded Installing Free-Threaded Python bash # Using pyenv pyenv install 3.13t # 't' suffix for free-threaded # Using conda conda create -n freethreaded python= 3.13 python_abi

> s and third-party libraries were written assuming the GIL. They may crash or produce incorrect results until they are updated for free-threading. Best Practices Test with both GIL and free-threaded builds — Run your test suite on both builds to catch thread-safety issues that were hidden by the GIL. Use sys._is_gil_enabled() for conditional behavior — When writing library code that must work on both builds, check the GIL status at runtime to choose the appropriate strategy. Summary Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code. It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (P

> Free-threaded Python removes the GIL, enabling true multi-threaded parallelism for CPU-bound Python code.
 It was introduced experimentally in Python 3.13 (PEP 703) and became officially supported in Python 3.14 (PEP 779).
 Single-threaded performance is 5-10% slower, but multi-threaded CPU-bound work scales near-linearly.
 Use `sys._is_gil_enabled()` to check your build and install free-threaded builds with the 't' suffix. [...] ### Key Concepts

 Free-threading: A CPython build mode that removes the GIL, enabling true multi-threaded parallelism for Python code.
 PEP 703: The proposal to make the GIL optional in CPython, first implemented experimentally in Python 3.13.
 PEP 779: The acceptance of free-threading as officially supported in Python 3.14.
 't' suffix: Free-threaded Python builds are identified by a 't' in their version string (e.g., `3.13t`).

### Real World Context [...] # Understanding Free-Threading

+15 Mana ✨

PEP 703 — Making the GIL Optional(DOCUMENTATION)

### Introduction

Free-threaded Python (PEP 703, PEP 779) is the most significant change to CPython's execution model in decades: it removes the Global Interpreter Lock, allowing multiple OS threads to execute Python bytecode truly in parallel. This lesson covers what free-threading is, how it evolved, its performance characteristics, and how to check whether your Python build supports it.


## x036: source [10] ELI5: State and locks : r/Terraform - Reddit

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** It ensures that only one person or process can make changes to a Terraform state file at any given time, preventing conflicts and overwrites .

> Reddit

It is specifically locking the Terraform state to prevent multiple Terraform processes from accessing and changing the state at the same time


## x037: source [4] BM25 Algorithm - KodeKloud

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** This makes the scoring more susceptible to the length bias that BM25 aims to correct .

> ,{\"data-numeric\":`true`,style:{textAlign:`right`},children:`0`}),_jsx(_components.td,{\"data-numeric\":`true`,style:{textAlign:`right`},children:`0.00`})]})]})]}),`\n`,_jsx(_components.p,{children:`If you use a naive term-frequency ranking, Doc A (50 occurrences) would rank highest. But when you consider density, Doc B is actually more focused on the query term despite having far fewer absolute mentions.`}),`\n`,_jsx(Frame,{children:_jsx(OptimizedImage,{src:`https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=e2e

> d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=e2ecdef7d414caa102ab17d51f021aeb`,alt:`The image illustrates the problem of length bias in TF-IDF by comparing three documents, showing differences in length (characters), keyword count, and keyword density. Doc A is longer with more keywords, while Docs B and C are shorter with varying densities.`,\"data-og-width\":`1920`,width:`1920`,\"data-og-height\":`1080`,height:`1080`,\"data-path\":`images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg`

> ata-og-width\":`1920`,width:`1920`,\"data-og-height\":`1080`,height:`1080`,\"data-path\":`images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg`,\"data-optimize\":`true`,\"data-opv\":`3`,srcset:`https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=280\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=d4a534f4432e4cb59a7425853a9b9133 280w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w

> f4432e4cb59a7425853a9b9133 280w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=560\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=ef084e5fd4d7cf4a6c3fbd0cf40db19d 560w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=840\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=bbb03f9825f21286a8b2b4f3e1da72eb 840w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retri

> u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=bbb03f9825f21286a8b2b4f3e1da72eb 840w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=1100\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=d11b01940f31e51ce0ef49275b5af2b7 1100w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=1650\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=ade8de427d368b3536044baf26127804 1650w, https://mintcdn.com/kodekloud-c4ac6

> thm/length-bias-tfidf-documents-comparison.jpg?w=1650\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=ade8de427d368b3536044baf26127804 1650w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg?w=2500\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=90f092f1832e50e38758e8bde12d17af 2500w`})}),`\n`,_jsx(_components.p,{children:`TF-IDF and simple term-frequency approaches can therefore be biased toward long documents or pages that repeat a term many times. This creates two problems: (1) long documents gain an unfair advantage simply by s

> # BM25 Algorithm. Explains the BM25 ranking function, why it improves on TF and TF-IDF by applying term saturation and length normalization for fairer document relevance. In this lesson we explain the BM25 ranking function, why it was developed, and how it improves on simple term-frequency (TF) and TF-IDF approaches. But when you consider density, Doc B is actually more focused on the query term despite having far fewer absolute mentions.TF-IDF and simple term-frequency approaches can therefore be biased toward long documents or pages that repeat a term many times. w=280\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=d4a534f4432e4cb59a7425853a9b9133 280w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg? w=560\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=ef084e5fd4d7cf4a6c3fbd0cf40db19d 560w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg? w=840\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=bbb03f9825f21286a8b2b4f3e1da72eb 840w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg? w=1100\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=d11b01940f31e51ce0ef49275b5af2b7 1100w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg? w=1650\u0026fit=max\u0026auto=format\u0026n=fPKCvnMDn6104Co8\u0026q=85\u0026s=ade8de427d368b3536044baf26127804 1650w, https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/length-bias-tfidf-documents-comparison.jpg? Its core ideas:`}),`\n`,\_jsxs(\_components.ul,{children:[`\n`,\_jsxs(\_components.li,{children:[`It counts how often a query term appears in a document (`,\_jsx(\_components.code,{children:`term frequency`}),`), but applies a saturation function so each additional occurrence contributes less.`]}),`\n`,\_jsx(\_components.li,{children:`It normalizes scores by document length so long documents do not automatically win.`}),`\n`,\_jsxs(\_components.li,{children:[`It multiplies by an inverse document frequency (`,\_jsx(\_components.code,{children:`IDF`}),`) term to give more weight to rare terms across the corpus.`]}),`\n`]}),`\n`,\_jsx(Frame,{children:\_jsx(OptimizedImage,{src:`https://mintcdn.com/kodekloud-c4ac6d9a/fPKCvnMDn6104Co8/images/Fundamentals-of-RAG/Keyword-Search-Retrieval/BM25-Algorithm/bm25-text-retrieval-ranking-function.jpg?


## x038: source [5] FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By exploiting the asymmetric GPU memory hierarchy, FlashAttention achieves significant memory saving, changing the memory complexity from quadratic to linear , .

> (experimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not near

> nd high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work part

> hAttention-2 reaches training speed of up to 225 TFLOPs/s per A100 GPU (72\% model FLOPs utilization).
...
(experimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4

> ory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not near
...
chy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning

> chy to bring significant memory saving (linear instead of quadratic) and runtime speedup (2-4$\times$ compared to optimized baselines), with no approximation. However, FlashAttention is still not nearly as fast as optimized matrix-multiply (GEMM) operations, reaching only 25-40\% of the theoretical maximum FLOPs/s. We observe that the inefficiency is due to suboptimal work partitioning between different thread blocks and warps on the GPU, causing either low-occupancy or unnecessary shared memory reads/writes. We propose FlashAttention-2, with better work partitioning to address these issues. In particular, we (1) tweak the algorithm to reduce the number of non-matmul FLOPs (2) parallelize th

> xperimental) Abstract: Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution i

Scaling Transformers to longer sequence lengths has been a major problem in the last several years, promising to improve performance in language modeling and high-resolution image understanding, as well as to unlock new applications in code, audio, and video generation. The attention layer is the main bottleneck in scaling to longer sequences, as its runtime and memory increase quadratically in the sequence length. FlashAttention exploits the asymmetric GPU memory hierarchy to bring significant 


## x039: source [1] SHAP Skills — A Guide to Explaining Machine Learning Models and ...

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

>  theoretical foundations. Frequently Asked Questions What do SHAP values mean? SHAP values represent how much each feature contributes to a model’s prediction, measured as the deviation relative to the model’s baseline expected value. A positive SHAP value indicates that the feature pushes the prediction higher, while a negative value indicates that it pushes the prediction lower. The absolute value reflects the strength of the impact. The SHAP values across all features sum to the difference between the prediction and the baseline, making the explanations additive, intuitive, and trustworthy. How do I choose the right SHAP explainer? Choose based on model type: Tree models (XGBoost, LightGB

> tween the prediction and the baseline, making the explanations additive, intuitive, and trustworthy. How do I choose the right SHAP explainer? Choose based on model type: Tree models (XGBoost, LightGBM, Random Forest) use TreeExplainer (fast and accurate); Deep learning models (TensorFlow, PyTorch) use DeepExplainer or GradientExplainer ; Linear models use LinearExplainer (extremely fast); Other black-box models use KernelExplainer (slower but general). If you’re unsure, use shap.Explainer to automatically select the best algorithm. How do I use SHAP in production? Deploying SHAP in production typically involves these steps: train and save the model, create and save the explainer, build an e

> onitor explanation quality. You can precompute SHAP values for batch predictions, and for API responses compute only the top N most important features to improve performance. It’s recommended to use joblib caching to store explainer objects and avoid repeated initialization overhead. Author @ K-Dense-AI Category Development Tools Install Hot 62 Download and extract to your skills directory Download View Copy command and send to AI Agent for auto-install: https://openskills.cc/api/download?slug=k-dense-ai-skills-shap&locale=en&source=copy

SHAP values represent how much each feature contributes to a model's prediction, measured as the deviation relative to the model's baseline expected value.

> se Cases Model Explanation and Feature Analysis : When you need to understand why a model makes a specific prediction, SHAP can compute each feature’s contribution, generate visualizations (such as waterfall plots, beeswarm plots, and force plots), and help explain individual predictions or the behavior of the entire model. Model Debugging and Validation : Used to identify samples with prediction errors, check for data leakage, validate whether feature relationships align with business logic, and analyze performance differences across different subgroups. Fairness and Bias Analysis : Detect whether a model is biased toward specific groups, analyze how protected attributes (e.g., gender, age)

> d analyze performance differences across different subgroups. Fairness and Bias Analysis : Detect whether a model is biased toward specific groups, analyze how protected attributes (e.g., gender, age) affect predictions, discover potential proxy features, and ensure the model meets fairness requirements. Core Features Multi-Model Support and Dedicated Explainers : The SHAP skill supports all major model types, including tree models (XGBoost, LightGBM, CatBoost, Random Forest), deep learning models (TensorFlow, PyTorch), linear models, and black-box models. It provides dedicated explainers (TreeExplainer, DeepExplainer, LinearExplainer, KernelExplainer) to optimize computation performance and

> ls (TensorFlow, PyTorch), linear models, and black-box models. It provides dedicated explainers (TreeExplainer, DeepExplainer, LinearExplainer, KernelExplainer) to optimize computation performance and accuracy for different models. Rich Visualization Outputs : Supports generating multiple SHAP charts, including waterfall plots (detailed decomposition for a single prediction), beeswarm plots (global feature importance distribution), bar charts (feature importance summaries), scatter plots (feature vs. prediction relationships), force plots (interactive visualizations), and heatmaps (comparisons across multiple samples). These help you understand the model from different angles. End-to-End Wor


## x040: source [10] Self-Reflective Retrieval-Augmented Generation (SELF-RAG)

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** It trains the language model to generate special "reflection tokens" that enable it to "think critically" and evaluate both the retrieved passages and its own generated content .

> gle arbitrary language model to adaptively retrieve passages on-demand. To generate and reflect on retrieved passages and on own generations using special tokens, called reflection tokens. Find me on LinkedIn Reflection Tokens Reflection tokens are categorised into retrieval and critique tokens to indicate the need for retrieval and its generation quality respectively. SELF-RAG uses reflection tokens to decide the need for retrieval and to self-evaluate generation quality. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behaviour to diverse task requirements. The study shows that SELF-RAG significantly outperforms LLMs and also sta

> against which the decision is made to directly infer the question from an LLM, or make use of RAG. And in the case where RAG is used; being able to assess the quality and correctness of the repsonse. Generative AI based applications can also include a wider consideration for triage…where other options apart from direct inference or RAG are available. For instance, human-in-the-loop, web search, multi-LLM orchestration, etc. Find me on LinkedIn More on SELF-RAG The SELF-RAG framework trains a single arbitrary language model to adaptively retrieve passages on-demand. To generate and reflect on retrieved passages and on own generations using special tokens, called reflection tokens. Find me on 

> tokens makes the LM controllable during the inference phase, enabling it to tailor its behaviour to diverse task requirements. The study shows that SELF-RAG significantly outperforms LLMs and also standard RAG approaches. Find me on Twitter Steps in SELF-RAG The LLM generates text informed by retrieved passages. Criticise the output by learning to generate special tokens. These reflection tokens signal the need for retrieval or confirm the output’s relevance, support, or completeness. In contrast, common RAG approaches retrieve passages indiscriminately , without ensuring complete support from cited sources. Source Considering the image below…SELF-RAG learns to retrieve, critique and generat

> ing from LLMs , Chatbots , Voicebots , Development Frameworks , Data-Centric latent spaces & more. Find me on Twitter 1 Share Discussion about this post Comments Restacks Top Latest Discussions Ready for more? Subscribe © 2026 Cobus Greyling · Privacy ∙ Terms ∙ Collection notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.

1. The LLM generates text informed by retrieved passages.
2. Criticise the output by learning to generate special tokens.
3. These reflection tokens signal the need for retrieval or confirm the output’s relevance, support, or completeness.
4. In contrast, common RAG approaches retrieve passages indiscriminately, without

> 
3. These reflection tokens signal the need for retrieval or confirm the output’s relevance, support, or completeness.
4. In contrast, common RAG approaches retrieve passages indiscriminately, without ensuring complete support from cited sources.

Source [...] SELF-RAG uses reflection tokens to decide the need for retrieval and to self-evaluate generation quality.

Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behaviour to diverse task requirements.

The study shows that SELF-RAG significantly outperforms LLMs and also standard RAG approaches.

Find me on Twitter

## Steps in SELF-RAG [...] 3. Complexity and efficiency are being 

> t, common RAG approaches retrieve passages indiscriminately , without ensuring complete support from cited sources. Source Considering the image below…SELF-RAG learns to retrieve, critique and generate text passages to enhance overall generation quality, factuality, and verifiability. Source Find me on Twitter Some Considerations Additional Inference & Cost SELF-RAG will introduce more overhead in terms of inference. Considering the image above, the self-reflective approach to RAG introduces more points of inference. A first step of inference is performed, with three inference steps being performed in parallel. The three results are then compared and a winner is selected for RAG inference. O

> 1. The LLM generates text informed by retrieved passages.
2. Criticise the output by learning to generate special tokens.
3. These reflection tokens signal the need for retrieval or confirm the output’s relevance, support, or completeness.
4. In contrast, common RAG approaches retrieve passages indiscriminately, without ensuring complete support from cited sources.

Source [...] SELF-RAG uses reflection tokens to decide the need for retrieval and to self-evaluate generation quality.

Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behaviour to diverse task requirements.

The study shows that SELF-RAG significantly outperforms LLMs and also standard RAG approaches.

Find me on Twitter

## Steps in SELF-RAG [...] 3. Complexity and efficiency are being introduced to RAG. Retrieval does not take place by default, and a process of triage takes place to determine if the LLM can fulfil the user request.
4. Efficiency and accuracy trade-off. There is always a balance to be found between efficiency and accuracy. Accuracy at the cost of efficiency negatively impacts user experience and practical use-cases. Efficiency at the cost of accuracy leads to a misleading and inaccurate solution.


## x041: source [21] Understanding LLM Quantization: GGUF, GPTQ, AWQ, EXL2 Explained

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Perplexity figures are lower than `Q4_K_M`, with a +0.07 (+1.1%) increase for an 8B model , or +0.0142 ppl @ 7B .

> rplexity means the model better predicts the next token. Here are representative perplexity measurements for Llama 3.2 8B at different quantization levels (measured on the wikitext-2 dataset): Quantization Perplexity Increase vs FP16 Practical Impact FP16 (baseline) 6.14 — Perfect quality (reference) Q8_0 6.15 +0.01 (+0.2%) Indistinguishable from FP16 Q6_K 6.17 +0.03 (+0.5%) Indistinguishable from FP16 Q5_K_M 6.21 +0.07 (+1.1%) No perceptible difference for most tasks Q4_K_M 6.32 +0.18 (+2.9%) Minimal impact. The sweet spot. Q4_K_S 6.36 +0.22 (+3.6%) Slight quality drop vs Q4_K_M. Still very good. Q3_K_M 6.58 +0.44 (+7.2%) Noticeable on complex reasoning. OK for chat. Q3_K_S 6.79 +0.65 (+10.

> : Use GGUF Q4_K_M . It is supported by the widest range of tools, runs on any hardware, and offers excellent quality. You only need to consider other formats if you are optimizing for specific deployment scenarios. What does quantization quality loss actually look like? Understanding the theoretical quality numbers is useful, but what does quantization quality loss actually look like in practice? Perplexity benchmarks Perplexity is the standard metric for measuring quantization quality. Lower perplexity means the model better predicts the next token. Here are representative perplexity measurements for Llama 3.2 8B at different quantization levels (measured on the wikitext-2 dataset): Quantiz

> Understanding LLM Quantization: GGUF, GPTQ, AWQ, EXL2 Explained Quantization is the process of reducing the numerical precision of a model’s weights — from 16-bit floating point down to 8-bit, 4-bit, or even 2-bit integers — to shrink the model’s memory footprint and increase inference speed, with a controlled trade-off in output quality. A 7B parameter model in full precision (FP16) requires approximately 14 GB of memory; the same model quantized to 4-bit (Q4_K_M) needs only about 4.4 GB — a 70% reduction — while retaining roughly 97% of the original quality. Quantization is what makes running large language models on consumer hardware practical. Without quantization, local AI would be impr

> unless you have a specific reason not to. AWQ is the best choice for production GPU serving with vLLM on modern NVIDIA hardware. EXL2 is the performance champion for maximum tokens per second on NVIDIA GPUs via ExLlamaV2. GPTQ is a solid GPU format with broad engine support, slightly eclipsed by AWQ on modern hardware. Stay at Q4 or above for tasks requiring reasoning, accuracy, and coherence. Only go lower when the model size increase justifies the quality trade-off. Pre-quantized models are readily available on Hugging Face. You rarely need to quantize yourself unless you are working with custom fine-tunes or new model releases. Quantization is not a compromise — it is a precision engineer

> tial offloading. Use AWQ if you have a modern NVIDIA GPU with enough VRAM to hold the entire model and want optimized GPU throughput via vLLM or TGI. What does Q4_K_M mean? Q4_K_M is a GGUF quantization level where Q4 indicates approximately 4-bit precision, K means it uses the k-quant method (importance-based mixed precision), and M means medium quality (balancing size and accuracy). The K-quant system assigns more bits to important layers and fewer to less important ones.

| Quantization | Perplexity | Increase vs FP16 | Practical Impact |
 ---  --- |
| FP16 (baseline) | 6.14 | — | Perfect quality (reference) |
| Q8\_0 | 6.15 | +0.01 (+0.2%) | Indistinguishable from FP16 |
| Q6\_K | 6.17 |

> plexity | Increase vs FP16 | Practical Impact |
 ---  --- |
| FP16 (baseline) | 6.14 | — | Perfect quality (reference) |
| Q8\_0 | 6.15 | +0.01 (+0.2%) | Indistinguishable from FP16 |
| Q6\_K | 6.17 | +0.03 (+0.5%) | Indistinguishable from FP16 |
| Q5\_K\_M | 6.21 | +0.07 (+1.1%) | No perceptible difference for most tasks |
| Q4\_K\_M | 6.32 | +0.18 (+2.9%) | Minimal impact. The sweet spot. | [...] ## How do you choose between a smaller model at high quantization vs a larger model at low quantization?

This is one of the most common dilemmas in local AI. For example, with 12 GB of VRAM, you could run:

 Llama 3.2 8B at Q8\_0 (7.7 GB) — maximum quality for this model size
 Llama 3.2 8B at Q4\

> | Quantization | Perplexity | Increase vs FP16 | Practical Impact |
 ---  --- |
| FP16 (baseline) | 6.14 | — | Perfect quality (reference) |
| Q8\_0 | 6.15 | +0.01 (+0.2%) | Indistinguishable from FP16 |
| Q6\_K | 6.17 | +0.03 (+0.5%) | Indistinguishable from FP16 |
| Q5\_K\_M | 6.21 | +0.07 (+1.1%) | No perceptible difference for most tasks |
| Q4\_K\_M | 6.32 | +0.18 (+2.9%) | Minimal impact. The sweet spot. | [...] ## How do you choose between a smaller model at high quantization vs a larger model at low quantization?

This is one of the most common dilemmas in local AI. For example, with 12 GB of VRAM, you could run:

 Llama 3.2 8B at Q8\_0 (7.7 GB) — maximum quality for this model size
 Llama 3.2 8B at Q4\_K\_M (4.4 GB) — standard quality with headroom for context
 Qwen2.5 14B at Q3\_K\_M (6.9 GB) — larger model, lower quantization

### The general rule [...] | Q3\_K\_L | 4.1 | 3.9 GB | Fair | Fast | Better than Q3\_K\_M. Reasonable for chat when VRAM is tight. |
| Q4\_0 | 4.0 | 4.0 GB | Fair | Fast | Legacy uniform 4-bit. Superseded by Q4\_K variants. |
| Q4\_K\_S | 4.5 | 4.2 GB | Good | Fast | Good quality. Slightly worse than Q4\_K\_M. |
| Q4\_K\_M | 4.8 | 4.4 GB | Very good | Fast | The community standard. Best balance of quality, size, and speed. |
| Q5\_0 | 5.0 | 4.7 GB | Good | Moderate | Legacy uniform 5-bit. Superseded by Q5\_K variants. |


## x042: source [14] BM25 ranking - Practice - AI Engineering from Scratch

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** The two critical parameters that control BM25's behavior are `k1` and `b` .

> BM25 ranking - Practice - AI Engineering from Scratch Skip to content Problem BM25 is the standard ranking function for keyword search. It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. Hybrid retrieval pipelines run BM25 next to a dense vector search. Task Write three functions. The documents and the query are lists of tokens that are already tokenized. idf(corpus, term) returns the inverse document frequency of one term. bm25_scores(corpus, query, k1=1.5, b=0.75) returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the hig

> ory, install numpy and run the same checks in a terminal: bash Copy python3 scripts/practice/run.py bm25 my_answer.py python3 scripts/practice/run.py bm25 my_answer.py --examples Start my_answer.py from starter.py . Your code Python loads on the first run Reset Run Submit import math from collections import Counter import numpy as np def idf(corpus, term): raise NotImplementedError def bm25_scores(corpus, query, k1=1.5, b=0.75): raise NotImplementedError def rank(corpus, query, top_k, k1=1.5, b=0.75): raise NotImplementedError Your code is saved in this browser as you type. On a phone you can read and edit the code, but the checks are easier to use on a desktop. Keyboard shortcuts Ctrl Enter

> 0.75): raise NotImplementedError Your code is saved in this browser as you type. On a phone you can read and edit the code, but the checks are easier to use on a desktop. Keyboard shortcuts Ctrl Enter Run the examples Ctrl Shift Enter Submit Tab / Shift Tab Indent or outdent the lines Esc then Tab Move the focus out of the editor Alt H Show the next hint On a Mac, use Cmd in place of Ctrl . Select Run to check the examples, or Submit to run every check.

It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, 

> contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, b=0.75)` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over

> rm. bm25_scores(corpus, query, k1=1.5, b=0.75) returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. Use this idf: \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right) Let f(t, d) be the number of times t occurs in document d . Let |d| be the number of tokens in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \le

> in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \left(1 - b + b \frac{|d|}{\mathrm{avgdl}}\right)} The sum runs over the query list. A term that occurs twice in the query adds its weight twice. A term with f(t, d) = 0 adds nothing. Tie rule: rank sorts the scores from high to low. When two documents have the same score, the document with the lower index comes first. Input and output Name Type Shape Meaning corpus list of lists of str N documents the tokens of each document query list of str any length the query tokens, repeats allowed term str s

> It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, b=0.75)` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is. | `corpus` | list of lists of str | `N` documents | the tokens of each document |.


## x043: source [1] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For Llama-3.1-8B, `llama.cpp` measured generation at 67.23 tokens per second, representing a 6.5% slowdown compared to Q4_K_M .

> ] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7036 divided by 4.8944.

In concrete terms, that is 0.81 GB more for an 8B model, 1.41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M s

> .41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M stayed closer to Q8\_0, picking the same next token 94.078% of the time against 90.039% for Q4\_K\_M, but it generated 38.31 tokens per second against Q4\_K\_M's 50.12, roughly a quarter slower. My pick: Q4\_K\_M by default, Q5\_K\_M when the roughly 17% larger file fits entirely in

> The published numbers point the same way on quality. On Llama-3-8B, the llama.cpp quantize tool lists Q4\_K\_M at +0.1754 perplexity over the full-precision model, Q5\_K\_M at +0.0569, and Q8\_0 at +0.0026, so Q5\_K\_M removes about two thirds of the loss Q4\_K\_M introduces. Speed is where my result differs. On Llama-3.1-8B, llama.cpp lists Q4\_K\_M at 4.8944 bits per weight and 71.93 tokens per second, Q5\_K\_M at 5.7036 bits and 67.23 tokens per second, and Q8\_0 at 8.5008 bits and 50.93 [...] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7

> The published numbers point the same way on quality. On Llama-3-8B, the llama.cpp quantize tool lists Q4\_K\_M at +0.1754 perplexity over the full-precision model, Q5\_K\_M at +0.0569, and Q8\_0 at +0.0026, so Q5\_K\_M removes about two thirds of the loss Q4\_K\_M introduces. Speed is where my result differs. On Llama-3.1-8B, llama.cpp lists Q4\_K\_M at 4.8944 bits per weight and 71.93 tokens per second, Q5\_K\_M at 5.7036 bits and 67.23 tokens per second, and Q8\_0 at 8.5008 bits and 50.93 [...] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7036 divided by 4.8944.

In concrete terms, that is 0.81 GB more for an 8B model, 1.41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M stayed closer to Q8\_0, picking the same next token 94.078% of the time against 90.039% for Q4\_K\_M, but it generated 38.31 tokens per second against Q4\_K\_M's 50.12, roughly a quarter slower. My pick: Q4\_K\_M by default, Q5\_K\_M when the roughly 17% larger file fits entirely in


## x044: source [6] Bridging the Question–Answer Gap in Retrieval-Augmented Generation: Hypothetical Prompt Embeddings

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** It functions as a runtime solution that attempts to improve alignment between user queries and relevant information in document text .

> Retrieval-Augmented Generation (RAG) systems synergize retrieval mechanisms with generative language models to enhance the accuracy and relevance of responses. However, bridging the style gap between user queries and relevant information in document text remains a persistent challenge in retrieval-augmented systems, often addressed by runtime solutions (e.g., Hypothetical Document Embeddings (HyDE)) that attempt to improve alignment but introduce extra computational overhead at query time. To address these challenges, we propose Hypothetical Prompt Embeddings (HyPE), a framework that shifts the generation of hypothetical content from query time to the indexing phase. By precomputing multiple

>  and claim recall by up to 45 percentage points, compared to standard approaches, while remaining compatible with re-ranking, multi-vector retrieval, query decomposition, and other RAG advancements.

Retrieval-Augmented Generation (RAG) systems synergize retrieval mechanisms with generative language models to enhance the accuracy and relevance of responses. However, bridging the style gap between user queries and relevant information in document text remains a persistent challenge in retrieval-augmented systems, often addressed by runtime solutions (e.g., Hypothetical Document Embeddings (HyDE)) that attempt to improve alignment but introduce extra computational overhead at query time. To ad

> queries and relevant context. Our experimental results on six common datasets show that HyPE can improve retrieval context precision by up to 42 percentage points and claim recall by up to 45 percentage points, compared to standard approaches, while remaining compatible with re-ranking, multi-vector retrieval, query decomposition, and other RAG advancements.

Retrieval-Augmented Generation (RAG) systems synergize retrieval mechanisms with generative language models to enhance the accuracy and relevance of responses. However, bridging the style gap between user queries and relevant information in document text remains a persistent challenge in retrieval-augmented systems, often addressed by r

> dress these challenges, we propose Hypothetical Prompt Embeddings (HyPE), a framework that shifts the generation of hypothetical content from query time to the indexing phase. By precomputing multiple hypothetical prompts for each data chunk and embedding the chunk in place of the prompt, HyPE transforms retrieval into a question-question matching task, bypassing the need for runtime synthetic answer generation. This approach does not introduce latency but also strengthens the alignment between queries and relevant context. Our experimental results on six common datasets show that HyPE can improve retrieval context precision by up to 42 percentage points and claim recall by up to 45 percenta


## x045: source [6] Difference in different quantization methods · ggml-org/llama.cpp ...

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Q4\_K\_M is described as "large, very low quality loss - recommended" .

> er using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high quality loss 12 or Q3_K_M : 3.06G, +0.2437 ppl @ 7B - very small, very high quality loss 13 or Q3_K_L : 3.35G, +0.1803 ppl @ 7B - small, substantial quality loss 15 or Q4_K : alias for Q4_K_M 14 or Q4_K_S : 3.56G, +0.1149 ppl @ 7B - small, significant quality loss 15 or Q4_K_M : 3.80G, +0.0535 ppl @ 7B - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - larg

>  - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

> und here: #1684 View full answer Replies: 4 comments · 10 replies Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply edited Uh oh! There was an error while loading. Please reload
...
 - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extre

> G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, s

> ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua

> а информацию из реального времени брала? 1 You must be logged in to vote All reactions 1 reply Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply sussyboiiii Sep 13, 2024 Author I don't think it's possible with llama.cpp at the moment. All reactions Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply ytm369 Oct 27, 2024 Why q8, f16 and f32 are not recommended even if there is low quality loss. 2 You must be logg


## x046: source [1] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** An 8B model in `Q5_K_M` format is about 5.7 GB , and a 7B model around 4.8 GB to 5.5 GB .

> s you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M About 4.8 About 4.8 GB Good for most tasks, with some loss The common default for limited memory Q5_K_M About 5.7 About 5.7 GB Closer to the original A balance when you have a little more room Q8_0 About 8.5 About 8.5 GB Very close to the original When quality matters more than size These bit counts are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses a

> ximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older methods. S, M, and L mean small, medium, and large. They describe a mix of precision across different parts of the model. In a medium mix, some sensitive tensors keep more bits than others. _0 in Q8_0 marks a simpler, older block-based scheme. Q4_K_M vs Q5_K_M vs Q8_0 Compared These three are the names you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M A

> , neural networks, and the ideas shaping modern AI. Explore BeingNeuron → KEEP EXPLORING Artificial Intelligence LLM Inference Explained: How It Works, Bottlenecks, and Optimization Oct 30, 2026 Artificial Intelligence How to Build a Local AI Agent With an Open-Weight LLM Oct 20, 2026 Artificial Intelligence How to Fine-Tune an LLM Locally With LoRA and QLoRA Oct 20, 2026 Scroll to Top

| Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
 ---  --- 
| Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
| Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little

> GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Skip to content Home / Artificial Intelligence / GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Open a model page on Hugging Face and you will often see a long list of files with names like Q4_K_M, Q5_K_M, and Q8_0. They all contain the same model, yet they differ in size, speed, and quality. GGUF quantization is the reason, and understanding it helps you pick the right file without trial and error. This guide explains what quantization does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quali

> olds the quantized weights, plus the tokenizer and metadata the runtime needs, in a single file. That single-file design makes GGUF easy to share. You download one file, point your runtime at it, and run it. The llama.cpp project documents the format and includes a tool called llama-quantize that converts models to GGUF quantization levels. How to Read GGUF Quantization Names The names look like code, but each part has a meaning. Q means the weights are quantized. The number after Q is the approximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older me

> are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses about a quarter of the memory of the 16-bit original. Many people use it as the standard choice because it keeps good quality while fitting large models on modest hardware. It tends to work well for chat, summaries, and general tasks. On tasks that need precision, such as math or exact code, the quality loss is more likely to show. Q5_K_M: A Middle Step Q5_K_M adds roughly one bit per weight. The file is about 18 percent larger than Q4_K_M, and the output stays closer to the original model. If yo

> | Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
 ---  --- 
| Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
| Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little more room |
| Q8\_0 | About 8.5 | About 8.5 GB | Very close to the original | When quality matters more than size | [...] ## Conclusion

GGUF quantization trades a little precision for a lot of memory, which is why it matters so much for home hardware. Q4\_K\_M is the practical default for most people, Q5\_K\_M is a good upgrade when you have spare memory, and Q8\_0 gives results very close to the original at about twice the size of Q4\_K\_M. Lower formats exist for tight spots, and they cost more in quality. [...] Q6\_K sits between Q5\_K\_M and Q8\_0 and gives near-original quality at a smaller size than Q8\_0.
 Q3\_K and Q2\_K variants save even more memory but lose noticeable quality. They are a last resort for fitting a large model into a small space.
 IQ formats, such as IQ4\_XS, use an importance-based approach that tries to keep quality at low bit counts. Their speed on some hardware can differ from K-quants.


## x047: source [6] Difference in different quantization methods · ggml-org/llama.cpp ...

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For a 7B model, Q5\_K\_M has a file size of 4.70G and a perplexity increase of +0.0415 ppl .

> or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 

>  reactions Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply Green-Sky Jul 4, 2023 Collaborator i'm pretty sure the vicuna model is supplied as f16, so upconverting to f32 wont get you anything. besides doubling the intermediary file size :) i think you need to specify the output model path, even if it is marked as optional in the help. might need to fix this. usage: bin/quantize [--help] [--allow-requantize] [--leave-output-tensor] model-f32.bin [model-quant.bin] type [nthreads] --> bin/quantize ~/desktop/vicuna/model-f32.bin ~/desktop/vicuna/model-

> ease reload this page . Quote reply actually-a-cat Jul 4, 2023 quantize --help outputs a helpful table: Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legacy, prefer using Q5_K_M 10 or Q2_K : 2.67G, +0.8698 ppl @ 7B - smallest, extreme quality loss - not recommended 12 or Q3_K : alias for Q3_K_M 11 or Q3_K_S : 2.75G, +0.5505 ppl @ 7B - very small, very high qua

>  - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must 

> 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must be logged in to vote 👍 76 ❤️ 35 All reactions 👍 76 ❤️ 35 7 replies Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply sussyboiiii Jul 4, 2023 Author Thank you, so I would probably want Q5_K_M, but I haven't heard of K_M so what would it be, would it be q5_0 or what would be the type I'd prefer? All reactions Comment options Uh oh! There was an error while

>  a new saved reply 👍 1 reacted with thumbs up emoji 👎 1 reacted with thumbs down emoji 😄 1 reacted with laugh emoji 🎉 1 reacted with hooray emoji 😕 1 reacted with confused emoji ❤️ 1 reacted with heart emoji 🚀 1 reacted with rocket emoji 👀 1 reacted with eyes emoji You can’t perform that action at this time.

Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, substantial quality loss - legacy, prefer using Q3_K_L 8 or Q5_0 : 4.30G, +0.0796 ppl @ 7B - medium, balanced quality - legacy, prefer using Q4_K_M 9 or Q5_1 : 4.70G, +0.0415 ppl @ 7B - medium, low quality loss - legac


## x048: source [6] FlashAttention | LLM Inference Handbook

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By implementing these techniques, FlashAttention achieves substantial speedups (2-4x for FlashAttention-1, up to 3x faster for FlashAttention-2 over previous FlashAttention, and 1.5-2.0x faster for FlashAttention-3 with FP16) .

> architectures that support long context FlashAttention version comparison ​ The main FlashAttention line now has 4 major versions. Below is a side-by-side comparison that explains how the algorithm has evolved across versions. Version Year Key Improvements Performance Notes FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix 2–4× faster attention, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation) FlashAttention-2 2023 Better parallelism and work partitioning across warps; reduced non-matmul FLOPs 2× faster than FA-1, especially on long 

> ractical long-context; exact attention (no approximation) FlashAttention-2 2023 Better parallelism and work partitioning across warps; reduced non-matmul FLOPs 2× faster than FA-1, especially on long sequences Powers many long-context LLMs; widely integrated in inference/training frameworks FlashAttention-3 2024 Tensor core acceleration (FP8/BF16); optimized for Hopper GPUs (e.g., H100) Up to 2× faster than FA-2 and 740 TFLOPS on H100 (75% util); reduced FP8 numerical error by 2.6× Leverages Hopper asynchronous execution and warp specialization. Many frameworks still upgrade from FA-2 first FlashAttention-4 2026 Fully asynchronous MMA, larger tiles, software-emulated exponentials, conditiona

> cuments a separate CuTeDSL package: pip install flash-attn-4 On CUDA 13, the repository recommends: pip install "flash-attn-4[cu13]" The FA4 API is exposed through flash_attn.cute : from flash_attn . cute import flash_attn_func out = flash_attn_func ( q , k , v , causal = True ) Check the current FlashAttention repository before relying on it in production, because the FA4 package and framework integrations are moving quickly. Additional resources ​ FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision FlashAtte

> t Attention with IO-Awareness FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision FlashAttention-4: Algorithm and Kernel Pipelining Co-Design for Asymmetric Hardware Scaling Official FlashAttention repository Edit this page Why attention is slow in the first place How does FlashAttention work? The benefits of FlashAttention FlashAttention version comparison How to use FlashAttention Additional resources

For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to

> ional resources

For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to never materialize the full attention matrix in HBM. Instead, it uses two key
techniques:

Simply put, FlashAttention makes the attention computation more efficient. It
reorganizes the work so the GPU spends less time waiting on memory and more time
doing actual computation. [...] | Version Year Key Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled 

>  Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix 2–4× faster attention, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation)|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  --- [...] FlashAttention is a kernel-level optimization. The gains come from how the
attention computation itself executes on the GPU, including how data moves
between HBM and SRAM, how the work is tiled, and how operations

> For example, 16K tokens require 256× more memory than 1K tokens.

## How does FlashAttention work?​

FlashAttention speeds up attention by reducing memory traffic. The core idea is
to never materialize the full attention matrix in HBM. Instead, it uses two key
techniques:

Simply put, FlashAttention makes the attention computation more efficient. It
reorganizes the work so the GPU spends less time waiting on memory and more time
doing actual computation. [...] | Version Year Key Improvements Performance Notes|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  ---  ---  ---  ---  ---  ---  ---  ---  ---  --- | | FlashAttention-1 2022 Introduced the IO-aware, tiled attention algorithm. Fused softmax + matmul kernels. Avoided materializing the full attention matrix 2–4× faster attention, up to 10× lower memory First version; supports practical long-context; exact attention (no approximation)|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  --- [...] FlashAttention is a kernel-level optimization. The gains come from how the
attention computation itself executes on the GPU, including how data moves
between HBM and SRAM, how the work is tiled, and how operations are fused into
a single kernel. That's why this page lives in the Kernel Optimization chapter.
For techniques at the serving layer, see
Inference Optimization.

## Why attention is slow in the first place​


## x049: source [1] LoRA vs QLoRA: Key Differences for LLM Fine-Tuning

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For a 7B model, LoRA typically requires ~16-24 GB, whereas QLoRA can bring this down to ~4-10 GB, a reduction of 60-75% , , , .

> hatGPT performance on the Vicuna benchmark after just 24 hours of training on a single GPU. LoRA vs QLoRA: Key Differences The LoRA vs QLoRA fine tuning decision comes down to a few measurable tradeoffs: | Dimension | LoRA | QLoRA | |---|---|---| | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | | VRAM (7B model) | ~16-24 GB | ~4-10 GB | | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | Where does the throughput penalty come from? On-

>  the whole thing and inject small, trainable rank-decomposition matrices into each layer. Take a weight matrix W of dimensions d x k. LoRA adds a parallel path through two smaller matrices: a "down-projection" A (r x k) and an "up-projection" B (d x r), where r is the rank, typically 16 to 64. The forward pass becomes: output = W*x + (B*A)*x Only A and B get trained. For a 7B-parameter model, that drops trainable parameters from billions to a few million, roughly 0.1-1% of the original count. What does that buy you? A 7B LoRA fine-tune needs around 16-24 GB of VRAM, compared to 56-120 GB for full fine-tuning. After training, you merge the adapter matrices back into the base weights (W' = W +

> at does that buy you? A 7B LoRA fine-tune needs around 16-24 GB of VRAM, compared to 56-120 GB for full fine-tuning. After training, you merge the adapter matrices back into the base weights (W' = W + B*A). One model, no architectural overhead. That's a concrete advantage over bottleneck adapter methods that bolt on extra sequential layers and slow down inference. LoRA dominates the ecosystem now. According to Hugging Face's analysis , 98.4% of all PEFT -based fine-tuned models on the Hub use LoRA. What QLoRA Adds QLoRA came from the University of Washington NLP group and was presented as an oral at NeurIPS 2023 . It builds directly on LoRA with three memory-focused innovations: 4-bit Normal

>  |---|---|---|---| | Trainable params | 100% | 0.1-1% | 0.1-1% | | VRAM (7B) | 56-120 GB | 16-24 GB | 4-10 GB | | Training cost (7B) | ~$322 (8x A100) | ~$13 (1x A10G) | ~$5-8 (1x T4/RTX) | | Checkpoint size | Full model (GBs) | Adapter only (MBs) | Adapter only (MBs) | | Quality ceiling | Highest | Near-full | Near-full | | Multi-task serving | Separate models | Swap adapters | Swap adapters | Cost figures come from Philipp Schmid's FLAN-T5-XXL benchmarks : a LoRA run on a single A10G cost approximately $13 and produced an 84 MB checkpoint, while full fine-tuning of the same model required 8x A100 40GB GPUs at approximately $322. QLoRA pushes costs lower still by fitting on cheaper GPU inst

> into one of the largest API marketplaces in the world. Thiel Fellow and Forbes 30 Under 30.

| Dimension | LoRA | QLoRA | --- | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | | VRAM (7B model) | ~16-24 GB | ~4-10 GB | | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | [...] When you're picking between LoRA and QLoRA for fine-tuning, the real question is simple: how much GPU memory do you have? LoRA (Low-Rank Adaptation) freezes pre-tr

> A (Low-Rank Adaptation) freezes pre-trained weights and trains small adapter matrices, cutting trainable parameters by up to 10,000x. QLoRA (Quantized LoRA) does the same thing but first compresses the frozen base model to 4-bit precision, slashing VRAM requirements by another 4x. A 65B-parameter model that would normally need a multi-GPU cluster fits on a single 48GB GPU. Both produce adapters that merge into the base model at inference time with zero added latency. In practice, the choice between LoRA and QLoRA boils down to hardware budget versus training throughput. This article covers the mechanics of each method, concrete memory and speed tradeoffs grounded in the original papers ( Hu 

> | Dimension | LoRA | QLoRA | --- | Base model precision | FP16 / BF16 | 4-bit NF4 | | Adapter precision | FP16 / BF16 | BF16 | | VRAM (7B model) | ~16-24 GB | ~4-10 GB | | VRAM (70B model) | ~160 GB | ~48 GB | | Training throughput | Baseline | ~39-50% slower | | Quality vs full FT | Comparable | Within 1-3% | | Inference latency | Zero (after merge) | Zero (after merge) | | Min hardware (7B) | 1x A10G / RTX 4090 | 1x RTX 3090 / T4 | [...] When you're picking between LoRA and QLoRA for fine-tuning, the real question is simple: how much GPU memory do you have? LoRA (Low-Rank Adaptation) freezes pre-trained weights and trains small adapter matrices, cutting trainable parameters by up to 10,000x. QLoRA (Quantized LoRA) does the same thing but first compresses the frozen base model to 4-bit precision, slashing VRAM requirements by another 4x. A 65B-parameter model that would normally need a multi-GPU cluster fits on a single 48GB [...] ## What QLoRA Adds

QLoRA came from the University of Washington NLP group and was presented as an oral at NeurIPS 2023. It builds directly on LoRA with three memory-focused innovations:

4-bit NormalFloat (NF4) quantization. The frozen base model weights get quantized to a new 4-bit data type that's information-theoretically optimal for normally distributed weights. Values are normalized to [-1, 1] using quantile quantization.


## x050: source [9] LoRA vs QLoRA: Efficient Fine-Tuning techniques for LLM

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For a 7B model, LoRA typically requires ~16-24 GB, whereas QLoRA can bring this down to ~4-10 GB, a reduction of 60-75% , , , .

> LoRA with minimal accuracy trade-off from quantization Implementation Difficulty Moderate; well-supported by popular libraries Higher; requires quantization-aware setup and compatible hardware drivers Hardware Requirements Requires mid-to-high-range GPUs (≥16 GB VRAM for 7B models) Runs on consumer GPUs (≥8–10 GB VRAM for 7B models) In practice, LoRA is the better choice when VRAM is not a limiting constraint and you want a simpler, faster training setup. QLoRA trades a small amount of training speed and setup complexity for a major reduction in memory requirements, making it the practical option for teams without access to high-end GPU hardware. 4. When to use LoRA or QLoRA? The decision be

> speed and setup complexity for a major reduction in memory requirements, making it the practical option for teams without access to high-end GPU hardware. 4. When to use LoRA or QLoRA? The decision between LoRA and QLoRA ultimately comes down to two factors: the GPU hardware available to your team and the model size you need to fine-tune. LoRA works well on mid-to-high-range GPUs with sufficient VRAM for the base model in 16-bit precision. QLoRA unlocks fine-tuning on smaller GPUs by compressing the base model to 4-bit, at the cost of a slightly more complex setup. Understanding these hardware boundaries is key to choosing the right approach for your use case. 4.1. When to use LoRA LoRA is t

> LoRA vs QLoRA: Efficient Fine-Tuning techniques for LLM Skip to content NVIDIA RTX PRO 6000 Blackwell is Now Available On-demand. Try Now! AI Insights LoRA vs QLoRA: Efficient Fine-Tuning techniques for LLM by FPT AI Factory Posted on April 15, 2026 Table of Contents - LoRA vs QLoRA are two of the most widely adopted parameter-efficient fine-tuning techniques for large language models today. Understanding their differences helps engineering teams make smarter decisions about training pipelines, hardware allocation, and deployment costs. At FPT AI Factory , we help organizations navigate these choices with flexible infrastructure designed for real-world AI development. 1. What is LoRA? LoRA (

> w-rank matrices into selected layers. During training, only these adapter matrices are updated; the original model weights remain frozen. This approach dramatically reduces the number of trainable parameters, often to less than 1% of the full model size, while still achieving performance comparable to full fine-tuning on many domain-specific tasks. LoRA has become the industry default for adapting models like LLaMA, Mistral, and Falcon to custom use cases across healthcare, finance, and enterprise applications. LoRA is an efficient method for fine-tuning LLMs 2. What is QLoRA? 2.1. Definition QLoRA (Quantized Low-Rank Adaptation) extends LoRA by adding 4-bit quantization to the base model be

> se applications. LoRA is an efficient method for fine-tuning LLMs 2. What is QLoRA? 2.1. Definition QLoRA (Quantized Low-Rank Adaptation) extends LoRA by adding 4-bit quantization to the base model before training begins. Introduced by Dettmers et al. in 2023, QLoRA makes it possible to fine-tune large models, such as a 65-billion-parameter LLaMA, on a single consumer-grade GPU with 48 GB VRAM, a task that would otherwise require multiple high-end data center accelerators. The core idea is simple: compress the base model weights into 4-bit precision to save memory, then apply LoRA adapters on top using full 16-bit precision for gradient computations. Definition of QLoRA is different fron LoR

> e: compress the base model weights into 4-bit precision to save memory, then apply LoRA adapters on top using full 16-bit precision for gradient computations. Definition of QLoRA is different fron LoRA 2.2. Architecture QLoRA introduces three key architectural innovations that work together to enable memory-efficient fine-tuning without significant accuracy loss. The first is 4-bit NormalFloat (NF4) quantization, a data type specifically designed for normally distributed neural network weights that preserves more information than standard 4-bit integer formats. The second is double quantization, which quantizes the quantization constants themselves to further reduce memory overhead. The thir

> During a QLoRA training run, the base model weights are loaded in 4-bit precision and kept frozen throughout. When the forward pass reaches a layer with an adapter, the 4-bit weights are temporarily dequantized to BFloat16 for the computation, then the result is passed through the LoRA adapter matrices. Gradients flow only through the adapter parameters, keeping memory usage low even during backpropagation. [...] |  |  |  |
 --- 
| Criteria | LoRA | QLoRA |
| Model Size | No compression; adapter weights are small (~1–3% of base model) | Quantizes base model to 4-bit; significantly reduces memory footprint |
| Training Time | Faster setup; slightly shorter per-step time | Slightly longer due to dequantization overhead, but enables training on smaller hardware |
| VRAM Usage | Moderate; base model stays in full precision (16/32-bit) | Very low; 4-bit quantization cuts VRAM requirements by up to 65% | [...] QLoRA introduces three key architectural innovations that work together to enable memory-efficient fine-tuning without significant accuracy loss. The first is 4-bit NormalFloat (NF4) quantization, a data type specifically designed for normally distributed neural network weights that preserves more information than standard 4-bit integer formats. The second is double quantization, which quantizes the quantization constants themselves to further reduce memory overhead.


## x051: source [2] llama.cpp/tools/quantize/README.md at master · ggml-org/llama.cpp · GitHub

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Prompt processing for Q8_0 is measured at 865.09 tokens per second (at 512 context) .

> 3.9960 4.2979 4.6672 size (GiB) 2.78 2.95 3.41 3.74 4.02 4.36 prompt processing t/s @ 512 798.91 ±6.40 784.45 ±7.85 752.17 ±7.94 783.44 ±9.92 761.17 ±7.55 818.55 ±9.58 text generation t/s @ 128 90.01 ±0.12 79.85 ±0.20 69.84 ±0.18 71.68 ±0.22 69.38 ±0.49 76.71 ±0.20 Measure Q4_K_S Q4_K_M Q5_K_S Q5_K_M Q6_K Q8_0 bits/weight 4.6672 4.8944 5.5704 5.7036 6.5633 8.5008 size (GiB) 4.36 4.58 5.21 5.33 6.14 7.95 prompt processing t/s @ 512 818.55 ±9.58 821.81 ±21.44 752.52 ±0.99 758.69 ±7.43 812.01 ±10.82 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.

> all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t perform that action at this time.

| Measure | Q4\_K\_S | Q4\_K\_M | Q5\_K\_S | Q5\_K\_M | Q6\_K | Q8\_0 |
 ---  ---  --- 
| bits/weight | 4.6672 | 4.8944 | 5.5704 | 5.7036 | 6.5633 | 8.5008 |
| size (GiB) | 4.36 | 4.58 | 5.21 | 5.33 | 6.14 | 7.95 |
| prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 |
| text generation t/s @ 128 | 76.71 ±0.20 | 71.93 ±1.52 | 69.53 ±0.18 | 67.23 ±1.08 | 58.67 ±3.13 | 50.93 ±0.08 | [...] ```
# n

> 2 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.53 text generation t/s @ 128 29.17 ±0.04 Background information on llama-quantize k-quants k-quants improvements and i-quants #2707 #2807 #4773 - 2-bit i-quants (inference) #4856 - 2-bit i-quants (inference) #4861 - importance matrix #4872 - MoE models #4897 - 2-bit quantization #4930 - imatrix for all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t p

> 32.1 GB 4.9 GB 70B 280.9 GB 43.1 GB 405B 1,625.1 GB 249.1 GB Quantization Several quantization methods are supported. They differ in the resulting model disk size and inference speed. For example, meta-llama/Llama-3.1-8B Measure IQ1_S IQ1_M IQ2_XXS IQ2_XS IQ2_S IQ2_M bits/weight 2.0042 2.1460 2.3824 2.5882 2.7403 2.9294 size (GiB) 1.87 2.01 2.23 2.42 2.56 2.74 prompt processing t/s @ 512 858.88 ±1.22 847.99 ±0.47 852.39 ±0.85 826.99 ±12.51 783.55 ±13.73 787.68 ±7.00 text generation t/s @ 128 79.73 ±0.79 72.92 ±0.14 79.86 ±0.22 78.04 ±0.46 77.30 ±2.47 74.44 ±0.15 Measure IQ3_XXS IQ3_XS IQ3_S IQ3_M IQ4_XS IQ4_NL bits/weight 3.2548 3.4977 3.6606 3.7628 4.4597 4.6818 size (GiB) 3.04 3.27 3.42 3.

> 73 ±0.79 72.92 ±0.14 79.86 ±0.22 78.04 ±0.46 77.30 ±2.47 74.44 ±0.15 Measure IQ3_XXS IQ3_XS IQ3_S IQ3_M IQ4_XS IQ4_NL bits/weight 3.2548 3.4977 3.6606 3.7628 4.4597 4.6818 size (GiB) 3.04 3.27 3.42 3.52 4.17 4.38 prompt processing t/s @ 512 813.88 ±6.53 708.71 ±1.26 798.78 ±8.81 768.70 ±13.73 771.80 ±11.38 806.03 ±7.07 text generation t/s @ 128 73.95 ±0.20 71.67 ±0.54 69.31 ±0.63 70.15 ±0.33 77.51 ±0.20 76.63 ±0.28 Measure Q2_K_S Q2_K Q3_K_S Q3_K_M Q3_K_L Q4_K_S bits/weight 2.9697 3.1593 3.6429 3.9960 4.2979 4.6672 size (GiB) 2.78 2.95 3.41 3.74 4.02 4.36 prompt processing t/s @ 512 798.91 ±6.40 784.45 ±7.85 752.17 ±7.94 783.44 ±9.92 761.17 ±7.55 818.55 ±9.58 text generation t/s @ 128 90.01 

> oc) · 12.1 KB master / README.md Copy path Top File metadata and controls Preview Code Blame 196 lines (146 loc) · 12.1 KB Raw Copy raw file Download raw file Outline Edit and raw actions quantize This tool takes a GGUF input model file, typically in a high-precision format like F32 or BF16, and converts it to a quantized format. Quantization reduces the precision of model weights (e.g., from 32-bit floats to 4-bit integers), which shrinks the model's size and can speed up inference. This process however, may introduce some accuracy loss which is usually measured in Perplexity (ppl) and/or Kullback–Leibler Divergence (kld). This can be minimized by using a suitable imatrix file. You can also

> | Measure | Q4\_K\_S | Q4\_K\_M | Q5\_K\_S | Q5\_K\_M | Q6\_K | Q8\_0 |
 ---  ---  --- 
| bits/weight | 4.6672 | 4.8944 | 5.5704 | 5.7036 | 6.5633 | 8.5008 |
| size (GiB) | 4.36 | 4.58 | 5.21 | 5.33 | 6.14 | 7.95 |
| prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 |
| text generation t/s @ 128 | 76.71 ±0.20 | 71.93 ±1.52 | 69.53 ±0.18 | 67.23 ±1.08 | 58.67 ±3.13 | 50.93 ±0.08 | [...] ```
# naive Q4_K_M quantization using default settings and 8 CPU threads. Output will be "ggml-model-Q4_K_M.gguf" #
```

```
# quantize model enabling re-quantization, leaving the output tensor unquantized and all others quantized at the same level (Q4_K) #
```

```
# quantize model using an importance matrix for specified tensors only (attn_v and ffn_down) #
```

```
# quantize model setting output tensor to Q5_K_M, token embeddings to Q3_K_M, and keeping the input file's shards #
``` [...] When running the larger models, make sure you have enough disk space to store all the intermediate files. As the models are currently fully loaded into memory, you will need adequate disk space to save them and sufficient RAM to load them. At the moment, memory and disk requirements are the same. For example (Llama 3.1):

| Model | Original size | Quantized size (Q4\_K\_M) |
 --- 
| 8B | 32.1 GB | 4.9 GB |
| 70B | 280.9 GB | 43.1 GB |
| 405B | 1,625.1 GB | 249.1 GB |


## x052: source [1] What’s new in Python 3.15 — Python 3.15.2 documentation

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** It is important to note that while Source suggests Python 3.14.x is the "latest stable Python release that includes official installers" in 2026, this statement contradicts the explicit claim in Source that Python 3.15 is the "latest stable release" with a 2026 publication date .

>  release schedule

## Summary – Release highlights¶ [...] 64-bit builds using Visual Studio 2026 (MSVC 18) may now use the new tail-calling interpreter. Results on Visual Studio 18.1.1 report between 15-20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] Python 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, a

> What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hugo van Kemenade This article explains the new features in Python 3.15, compared to 3.14. Python 3.15 was released on 9 October 2026. For full details, see the changelog . See also PEP 790 – Python 3.15 release schedule Summary – Release highlights ¶ Python 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports 

>  store has removed trust. (Contributed by Christian Heimes in gh-160040 for CVE 2026-115557 .) Table of Contents What’s new in Python 3.15 Summary – Release highlights New features PEP 810 : Explicit lazy imports PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 799 : A dedicated profiling package Tachyon: High-frequency statistical sampling profiler PEP 831 : Frame pointers enabled by default PEP 798 : Unpacking in comprehensions PEP 829 : Package startup configuration files PEP 803 : Stable ABI for free-threaded builds PEP 788 : Protecting the C API from interpreter finalization Improved error messages Other language changes Default interactive shell New modul

> 20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] Python 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds.

> hon 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports , frozendict and sentinel builtins, UTF-8 as the default encoding , unpacking in comprehensions , and a stable ABI for free-threaded builds . The library changes include a new profiling package with Tachyon , a high-frequency statistical sampling profiler, more color in command-line output, as well as the usual deprecations and removals, and improvements in user-friendliness and correctness. This article doesn’t attempt to provide a complete specification of all new features, but instead gives a

>  the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> ### Navigation

 index
 modules |
 next |
 previous |
 Python »
 3.15.2 documentation »
 What’s New in Python »
 What’s new in Python 3.15
 |
 |

# What’s new in Python 3.15¶

Editor:
:   Hugo van Kemenade

This article explains the new features in Python 3.15, compared to 3.14. Python 3.15 was released on 9 October 2026. For full details, see the changelog.

See also

PEP 790 – Python 3.15 release schedule

## Summary – Release highlights¶ [...] 64-bit builds using Visual Studio 2026 (MSVC 18) may now use the new tail-calling interpreter. Results on Visual Studio 18.1.1 report between 15-20% speedup on the geometric mean of pyperformance on Windows x86-64 over the switch-case interpreter on an AMD Ryzen 7 5800X. We have observed speedups ranging from 14% for large pure-Python libraries to 40% for long-running small pure-Python scripts on Windows. This was made possible by a new feature introduced in MSVC 18, which the official Windows [...] Python 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds.


## x053: source [4] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision – PyTorch

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By implementing these techniques, FlashAttention achieves substantial speedups (2-4x for FlashAttention-1, up to 3x faster for FlashAttention-2 over previous FlashAttention, and 1.5-2.0x faster for FlashAttention-3 with FP16) .

> FlashAttention is an algorithm that reorders the attention computation and leverages tiling and recomputation to significantly speed it up and reduce memory usage from quadratic to linear in sequence length. We use tiling to load blocks of inputs from HBM (GPU memory) to SRAM (fast cache), perform attention with respect to that block, and update the output in HBM. By not writing the large intermediate attention matrices to HBM, we reduce the amount of memory reads/writes, which brings 2-4x [...] Attention, as a core layer of the ubiquitous Transformer architecture, is a bottleneck for large language models and long-context applications. FlashAttention (and FlashAttention-2) pioneered an approach to speed up attention on GPUs by minimizing memory reads/writes, and is now used by most libraries to accelerate Transformer training and inference. This has contributed to a massive increase in LLM context length in the last two years, from 2-4K (GPT-3, OPT) to 128K (GPT-4), or even 1M (Llama [...] can be done per attention head in O(d log d) instead of O(d^2) time, where d is the head dimension. Since the Hadamard transform is memory-bandwidth bound, it can be fused with previous operations such as rotary embedding (also memory-bandwidth bound) “for free”.


## x054: source [1] Lazy / eager API - Polars documentation

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** Exploratory data analysis: When quickly inspecting intermediate results is helpful, or when the query is uncertain and evolving .

> ntly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call `collect` to inform `Polars` that you want to execute it. In the section on Lazy API we will go into more details on its implementation. In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. In general the lazy API should be preferred unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like.

> intln! ( "{}" , df_agg ); In this example we use the eager API to: Read the iris dataset . Filter the dataset based on sepal length Calculate the mean of the sepal width per species Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. In this case: Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. Projection pushdown: Select only the columns that are nee

> ollect to inform Polars that you want to execute it. In the section on Lazy API we will go into more details on its implementation. Eager API In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. When to use which In general the lazy API should be preferred unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like. Cookie consent We use cookies to recognize your repeated visits and preferences, as well as to measure the effectivene

> csv")  . gt(5.0); let  df_small  =  df. filter(& mask) ?; let  df_agg  =  df_small  . In this example we use the eager API to:. 1. Read the iris dataset. 2. Filter the dataset based on sepal length. Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. * Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. * Projection pushdown: Select only the columns that 

> Lazy / eager API - Polars documentation Skip to content Lazy / eager API Polars supports two modes of operation: lazy and eager. In the eager API the query is executed immediately while in the lazy API the query is only evaluated once it is 'needed'. Deferring the execution to the last minute can have significant performance advantages that is why the Lazy API is preferred in most cases. Let us demonstrate this with an example: Python Rust read_csv df = pl . read_csv ( "docs/data/iris.csv" ) df_small = df . filter ( pl . col ( "sepal_length" ) > 5 ) df_agg = df_small . group_by ( "species" ) . agg ( pl . col ( "sepal_width" ) . mean ()) print ( df_agg ) CsvReader · Available on feature csv l

> f = q . collect () LazyCsvReader · Available on feature csv let q = LazyCsvReader :: new ( "docs/data/iris.csv" ) . has_header ( true ) . finish () ? . filter ( col ( "sepal_length" ). gt ( lit ( 5 ))) . group_by ( vec! [ col ( "species" )]) . agg ([ col ( "sepal_width" ). mean ()]); let df = q . collect () ? ; println! ( "{}" , df ); These will significantly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call collect to inform Polars that you want to execute it. In the section on Lazy API we will go into more details on its implementation. Eager API In many cases the eager API is actually calling the lazy A

> Title: Lazy / eager API - Polars documentation
# Lazy / eager API. `Polars` supports two modes of operation: lazy and eager. In the eager API the query is executed immediately while in the lazy API the query is only evaluated once it is 'needed'. Deferring the execution to the last minute can have significant performance advantages that is why the Lazy API is preferred in most cases. Let us demonstrate this with an example:. read_csv("docs/data/iris.csv") df_small = df. col("sepal_length")> 5) df_agg = df_small. `CsvReader` · Available on feature csv. let  df  =  CsvReader from_path("docs/data/iris.csv")  . gt(5.0); let  df_small  =  df. filter(& mask) ?; let  df_agg  =  df_small  . In this example we use the eager API to:. 1. Read the iris dataset. 2. Filter the dataset based on sepal length. Every step is executed immediately returning the intermediate results. This can be very wasteful as we might do work or load extra data that is not being used. If we instead used the lazy API and waited on execution until all the steps are defined then the query planner could perform various optimizations. * Predicate pushdown: Apply filters as early as possible while reading the dataset, thus only reading rows with sepal length greater than 5. * Projection pushdown: Select only the columns that are needed while reading the dataset, thus removing the need to load additional columns (e.g. petal length & petal width). scan_csv("docs/data/iris.csv"). `LazyCsvReader` · Available on feature csv. let  q  =  LazyCsvReader new("docs/data/iris.csv")  . These will significantly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process faster. Once the query is defined you call `collect` to inform `Polars` that you want to execute it. In the section on Lazy API we will go into more details on its implementation. In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. In general the lazy API should be preferred unless you are either interested in the intermediate results or are doing exploratory work and don't know yet what your query is going to look like.


## x055: source [10] Python 3.14 Removed the GIL. My App Got 8x Faster.

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** Multi-threaded Performance: For CPU-bound applications designed with threading in mind, free-threaded Python can scale near-linearly, leading to substantial speedups and full utilization of multi-core hardware , , , , .

> For over 30 years, the Global Interpreter Lock has been the core reason Python could not fully utilize multiple CPU cores. The GIL is a mutex that permits only one thread to execute Python bytecode at any given moment. It simplified memory management and kept things thread-safe, but the tradeoff was significant. Adding more threads to…

[](

--

[](

--

1

[](

--

[](

Image 5: inprogrammer

Image 6: inprogrammer

## Written by inprogrammer

2.7K followers

·30 following [...] This article covers what actually worked, why it worked, and where it completely falls apart.

Friend link for non members-

## What Python 3.14 Actually Changed [...] Sitemap

Open in app

Sign up

Sign in



I ran the same code on Python 3.14, and my processing time dropped from 43 seconds to under 6. Honestly, I stared at the terminal for a solid minute before I trusted what I was seeing.

However, that speedup did not happen automatically. It required specific conditions to be true, and if you go in without understanding those conditions, you will either see no improvement or, in some cases, end up with slower code than you started with.


## x056: source [14] Accelerating LLM Inference: Understanding and Implementing the KV Cache

**Question (kv-cache):** What is the KV cache in LLM inference, and how does it trade memory for speed?

**Sentence:** Each time a new token is generated, the attention mechanism would need to recompute the K and V tensors for the *entire* input sequence, including all previously generated tokens, from scratch .

> 1. The “Naive” Forward Pass:  
In a standard implementation without caching, the input x has a shape of [Batch, Sequence_Length, Embedding_Dim]. The model computes attention for the entire Sequence_Length.

2. The Cached Forward Pass:  
With caching, the input x usually contains only the last generated token (Sequence Length = 1).  
The function signature changes to accept a past_kv argument.

## The Trade-off: Speed vs. Memory [...] Speed: Generation becomes significantly faster because the matrix multiplications are smaller.
   VRAM: The GPU must keep the Key and Value matrices for the entire context window in active memory. As the context length grows (e.g., 128k tokens), the KV cache can consume gigabytes of VRAM, potentially causing Out-Of-Memory (OOM) errors even if the model weights fit.

## Conclusion [...] The KV Cache solves this by trading memory for compute speed.

## Get Yeonwoo Sung’s stories in your inbox

Join Medium for free to get updates from this writer.

Subscribe

Subscribe

- [x] 

Remember me for faster sign in

 

Instead of recalculating the Key and Value vectors for the entire history at every step, we compute them once and store (cache) them. When generating the next token, we only need to:


## x057: source [3] HyDE: Hypothetical Document Embeddings

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Hallucination Mitigation A key concern with using LLMs for generation is hallucination—generating factually incorrect information .

> hypothetical” document or answer, which is then embedded into a semantic vector space for information retrieval. Rather than relying on direct query embedding or fine-tuned datasets with explicit relevance judgements, HyDE leverages the generative and compositional capabilities of LLMs to bridge the semantic gap between vague or novel queries and structured document corpora. The approach underpins advances in both dense and sparse retrieval, including zero-shot dense retrieval , retrieval-augmented generation ( RAG ), pseudo-relevance feedback (PRF), and domain-adapted pipelines in specialized settings such as medical information retrieval and developer support. 1. Core Principles and Algori

> nals ( Jedidi et al., 24 Nov 2025 , Lei et al., 22 Jul 2025 ). 7. Implementation Details and Practical Considerations HyDE is highly modular and can be instantiated with a range of LLMs, encoder architectures, feedback algorithms, and storage/indexing systems. Key implementation notes include: Prompting: Domain-tailored templates (role conditioning) are critical for meaningful hypothetical generation (e.g., “As a board-certified ophthalmologist, ...” in medicine) ( Lei et al., 22 Jul 2025 , Li et al., 2024 ). Encoder Choice: Both unsupervised models (Contriever, SBERT, BGE-Large-zh) and fine-tuned variants are employed, depending on domain and resource constraints ( Gao et al., 2022 , Li et 

> teboard explanation for this topic yet. Sign Up to Generate Follow Topic Get notified by email when new papers are published related to Hypothetical Document Embeddings (HyDE) . Sign Up to Follow Topic by Email Continue Learning How does HyDE differ from traditional query-document matching methods? What advantages does LLM-generated synthetic document generation offer in information retrieval? How can HyDE be integrated with sparse retrieval techniques like BM25 and PRF? What strategies can be employed to reduce hallucination risks in HyDE-generated responses? Find recent papers about retrieval-augmented generation. Related Topics Hybrid Retrieval Methods Zero-Shot & Prompt-Augmented Retriev

> mployed to reduce hallucination risks in HyDE-generated responses? Find recent papers about retrieval-augmented generation. Related Topics Hybrid Retrieval Methods Zero-Shot & Prompt-Augmented Retrieval Retrieval-Augmented Generation Techniques Hybrid Retrievers: Fusion Models Generative Relevance Feedback Dense–Sparse Hybrid Retrieval Hybrid BM25 Retrieval Zero-Shot Document Retrieval Hybrid Retrieval Architectures Dense Retrievers and Rerankers Overview Content Overview References Topic to Video Whiteboard Follow Topic Continue Learning Related Topics Stay informed about trending AI papers:

HyDE is a retrieval-augmentation technique where LLMs generate pseudo-documents that are embedded t

> s and corpora. It supports zero-shot dense retrieval and self-learning variants, yielding notable performance gains in domains such as medical retrieval and developer support. Hybrid integration with sparse methods and adaptive thresholding makes HyDE versatile, though it requires careful prompt design to mitigate hallucinations and latency. Hypothetical Document Embeddings (HyDE) designate a family of retrieval-augmentation techniques in which a LLM first generates a synthetic, query-specific “hypothetical” document or answer, which is then embedded into a semantic vector space for information retrieval. Rather than relying on direct query embedding or fine-tuned datasets with explicit rele

> ted generation ( RAG ), pseudo-relevance feedback (PRF), and domain-adapted pipelines in specialized settings such as medical information retrieval and developer support. 1. Core Principles and Algorithmic Pipeline At its essence, HyDE operationalizes a shift from direct query-document matching to a process in which queries are converted to “ideal” pseudo-documents, typically via an instruction-following LLM. This pseudo-document is encoded—using unsupervised or pre-trained dense retrievers (e.g., SBERT, Contriever, coCondenser)—as a dense vector. Retrieval proceeds by identifying documents in the corpus whose embeddings are nearest to the hypothetical answer embedding, using similarity meas

> HyDE is a retrieval-augmentation technique where LLMs generate pseudo-documents that are embedded to bridge the semantic gap between queries and corpora.
 It supports zero-shot dense retrieval and self-learning variants, yielding notable performance gains in domains such as medical retrieval and developer support.
 Hybrid integration with sparse methods and adaptive thresholding makes HyDE versatile, though it requires careful prompt design to mitigate hallucinations and latency. [...] At its essence, HyDE operationalizes a shift from direct query-document matching to a process in which queries are converted to “ideal” pseudo-documents, typically via an instruction-following LLM. This pseudo-document is encoded—using unsupervised or pre-trained dense retrievers (e.g., SBERT, Contriever, coCondenser)—as a dense vector. Retrieval proceeds by identifying documents in the corpus whose embeddings are nearest to the hypothetical answer embedding, using similarity measures such as [...] Hypothetical Document Embeddings (HyDE) designate a family of retrieval-augmentation techniques in which a LLM first generates a synthetic, query-specific “hypothetical” document or answer, which is then embedded into a semantic vector space for information retrieval. Rather than relying on direct query embedding or fine-tuned datasets with explicit relevance judgements, HyDE leverages the generative and compositional capabilities of LLMs to bridge the semantic gap between vague or novel


## x058: source [15] ANN Search (HNSW): Explained Visually | LLMs Research

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** The results are "approximate nearest neighbors," meaning they are usually close enough for practical applications like information retrieval or semantic search, where finding roughly correct passages is more important than mathematical optimality .

> pus, the query hops through a graph structure that was built at index time. Long links at the top layers provide coarse jumps across the space. Short links at the bottom layers refine the position. The result is not guaranteed to be the true nearest neighbor, but it is usually close enough for retrieval, where ranking roughly correct passages matters more than finding the mathematically optimal one. [...] Skip to content

LLMs Research

Semantic Search & Retrieval

# ANN Search (HNSW)

Approximate nearest neighbor search trades exact results for speed. HNSW builds a multi-layer graph so queries descend from a sparse top layer to a dense bottom layer, hopping to closer neighbors at each step.

>  to closer neighbors at each step until it reaches the bottom layer and finds an approximate nearest neighbor. [...] The navigation path is the key idea. Instead of scanning the full corpus, the query hops through a graph structure that was built at index time. Long links at the top layers provide coarse jumps across the space. Short links at the bottom layers refine the position. The result is not guaranteed to be the true nearest neighbor, but it is usually close enough for retrieval, where ranking roughly correct passages matters more than finding the mathematically optimal one. [...] Skip to content

LLMs Research

Semantic Search & Retrieval

# ANN Search (HNSW)

Approximate nearest nei

> rby node, then descends layer by layer, moving to closer neighbors at each step until it reaches the bottom layer and finds an approximate nearest neighbor. The navigation path is the key idea. Instead of scanning the full corpus, the query hops through a graph structure that was built at index time. Long links at the top layers provide coarse jumps across the space. Short links at the bottom layers refine the position. The result is not guaranteed to be the true nearest neighbor, but it is usually close enough for retrieval, where ranking roughly correct passages matters more than finding the mathematically optimal one. The complexity comparison at the bottom states the gain plainly. Brute 

> lly close enough for retrieval, where ranking roughly correct passages matters more than finding the mathematically optimal one. The complexity comparison at the bottom states the gain plainly. Brute force search costs O(N) per query, one comparison per stored vector. HNSW typically costs around O(log N), with the exact constant depending on graph parameters like how many neighbors each node links to and how many layers the index has. That difference is what makes billion-vector indexes feasible. The practical takeaway is that your vector database almost certainly uses an ANN algorithm like HNSW under the hood, not exhaustive search. Tune recall versus latency through index parameters, and v

> ANN Search (HNSW): Explained Visually | LLMs Research Skip to content Semantic Search & Retrieval ANN Search (HNSW) Approximate nearest neighbor search trades exact results for speed. HNSW builds a multi-layer graph so queries descend from a sparse top layer to a dense bottom layer, hopping to closer neighbors at each step. One of 211 free visual cards by LLMs Research. A vector database may hold billions of embeddings. Comparing the query against every stored vector on each request is exact but slow, scaling linearly with corpus size. Approximate nearest neighbor search accepts a small accuracy tradeoff in exchange for query times that stay practical at scale. The card shows HNSW, Hierarchi

>  slow, scaling linearly with corpus size. Approximate nearest neighbor search accepts a small accuracy tradeoff in exchange for query times that stay practical at scale. The card shows HNSW, Hierarchical Navigable Small World, one of the most widely used ANN algorithms. Three horizontal layers form a stack. The top layer is sparse, with only a few nodes and long-range links. The bottom layer is dense, with every vector present and many local connections. A query enters at the top, lands on a nearby node, then descends layer by layer, moving to closer neighbors at each step until it reaches the bottom layer and finds an approximate nearest neighbor. The navigation path is the key idea. Instea

> The card shows HNSW, Hierarchical Navigable Small World, one of the most widely used ANN algorithms. Three horizontal layers form a stack. The top layer is sparse, with only a few nodes and long-range links. The bottom layer is dense, with every vector present and many local connections. A query enters at the top, lands on a nearby node, then descends layer by layer, moving to closer neighbors at each step until it reaches the bottom layer and finds an approximate nearest neighbor. [...] The navigation path is the key idea. Instead of scanning the full corpus, the query hops through a graph structure that was built at index time. Long links at the top layers provide coarse jumps across the space. Short links at the bottom layers refine the position. The result is not guaranteed to be the true nearest neighbor, but it is usually close enough for retrieval, where ranking roughly correct passages matters more than finding the mathematically optimal one. [...] Skip to content

LLMs Research

Semantic Search & Retrieval

# ANN Search (HNSW)

Approximate nearest neighbor search trades exact results for speed. HNSW builds a multi-layer graph so queries descend from a sparse top layer to a dense bottom layer, hopping to closer neighbors at each step.


## x059: source [16] [2305.14314] QLoRA: Efficient Finetuning of Quantized LLMs

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** However, many studies report that QLoRA achieves 97-99% of LoRA's quality , is "comparable" to full fine-tuning , and can "preserve full 16-bit finetuning task performance" , , making the quality gap often negligible for most applications.

> [2305.14314] QLoRA: Efficient Finetuning of Quantized LLMs Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Machine Learning arXiv:2305.14314 (cs) [Submitted on 23 May 2023] Title: QLoRA: Efficient Finetuning of Quantized LLMs Authors: Tim Dettmers , Artidoro Pagnoni , Ari Holtzman , Luke Zettlemoyer View a PDF of the paper titled QLoRA: Efficient Finetuning of Quantized LLMs, by Tim Dettmers and 3 other authors View PDF HTML (experimental) Abstract: We present QLoRA, an efficient finetuning approach that reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance. QLoR

> e present QLoRA, an efficient finetuning approach that reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance. QLoRA backpropagates gradients through a frozen, 4-bit quantized pretrained language model into Low Rank Adapters~(LoRA). Our best model family, which we name Guanaco, outperforms all previous openly released models on the Vicuna benchmark, reaching 99.3% of the performance level of ChatGPT while only requiring 24 hours of finetuning on a single GPU. QLoRA introduces a number of innovations to save memory without sacrificing performance: (a) 4-bit NormalFloat (NF4), a new data type that is informati

> le only requiring 24 hours of finetuning on a single GPU. QLoRA introduces a number of innovations to save memory without sacrificing performance: (a) 4-bit NormalFloat (NF4), a new data type that is information theoretically optimal for normally distributed weights (b) double quantization to reduce the average memory footprint by quantizing the quantization constants, and (c) paged optimziers to manage memory spikes. We use QLoRA to finetune more than 1,000 models, [...] > Abstract:We present QLoRA, an efficient finetuning approach that reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance. QLoRA backpropa

> LoRA, an efficient finetuning approach that reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance. QLoRA backpropagates gradients through a frozen, 4-bit quantized pretrained language model into Low Rank Adapters~(LoRA). Our best model family, which we name Guanaco, outperforms all previous openly released models on the Vicuna benchmark, reaching 99.3% of the performance level of ChatGPT [...] based on both human and GPT-4 evaluations showing that GPT-4 evaluations are a cheap and reasonable alternative to human evaluation. Furthermore, we find that current chatbot benchmarks are not trustworthy to accurate

> uction following and chatbot performance across 8 instruction datasets, multiple model types (LLaMA, T5), and model scales that would be infeasible to run with regular finetuning (e.g. 33B and 65B parameter models). Our results show that QLoRA finetuning on a small high-quality dataset leads to state-of-the-art results, even when using smaller models than the previous SoTA. We provide a detailed analysis of chatbot performance based on both human and GPT-4 evaluations showing that GPT-4 evaluations are a cheap and reasonable alternative to human evaluation. Furthermore, we find that current chatbot benchmarks are not trustworthy to accurately evaluate the performance levels of chatbots. A le

> equiring 24 hours of finetuning on a single GPU. QLoRA introduces a number of innovations to save memory without sacrificing performance: (a) 4-bit NormalFloat (NF4), a new data type that is information theoretically optimal for normally distributed weights (b) double quantization to reduce the average memory footprint by quantizing the quantization constants, and (c) paged optimziers to manage memory spikes. We use QLoRA to finetune more than 1,000 models, providing a detailed analysis of instruction following and chatbot performance across 8 instruction datasets, multiple model types (LLaMA, T5), and model scales that would be infeasible to run with regular finetuning (e.g. 33B and 65B par

> level of ChatGPT while only requiring 24 hours of finetuning on a single GPU. QLoRA introduces a number of innovations to save memory without sacrificing performance: (a) 4-bit NormalFloat (NF4), a new data type that is information theoretically optimal for normally distributed weights (b) double quantization to reduce the average memory footprint by quantizing the quantization constants, and (c) paged optimziers to manage memory spikes. We use QLoRA to finetune more than 1,000 models, [...] > Abstract:We present QLoRA, an efficient finetuning approach that reduces memory usage enough to finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance. QLoRA backpropagates gradients through a frozen, 4-bit quantized pretrained language model into Low Rank Adapters~(LoRA). Our best model family, which we name Guanaco, outperforms all previous openly released models on the Vicuna benchmark, reaching 99.3% of the performance level of ChatGPT [...] based on both human and GPT-4 evaluations showing that GPT-4 evaluations are a cheap and reasonable alternative to human evaluation. Furthermore, we find that current chatbot benchmarks are not trustworthy to accurately evaluate the performance levels of chatbots. A lemon-picked analysis demonstrates where Guanaco fails compared to ChatGPT. We release all of our models and code, including CUDA kernels for 4-bit training.


## x060: source [25] GGUF Quantization Guide: Q4_K_M vs Q5_K_M vs Q8_0 - Which Should You Choose? | BSWEN

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** This represents about a 50% size reduction from FP16 , but it's approximately twice the size of a `Q4_K_M` model and about 74% larger for an 8B model .

> gface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf # File size comparison ls -lh qwen2.5-7b-instruct-q4_k_m.gguf # ~4.4GB (vs ~15GB for FP16) I tested Q4_K_M extensively for: Code generation Creative writing Question answering Summarization The quality loss is barely noticeable for most tasks. Occasionally, I’d see slightly less coherent output on complex reasoning, but the speed and memory savings make this trade-off worthwhile. Q5_K_M: Quality Boost Q5_K_M uses approximately 5.5 bits per weight, providing better quality than Q4_K_M at the cost of larger size. download-q5km.sh # Example: Download Qwen 2.5 7B Q5_K_M wget https://huggingface.co/Qwen/Qwen2.5-7B

>  approximately 5.5 bits per weight, providing better quality than Q4_K_M at the cost of larger size. download-q5km.sh # Example: Download Qwen 2.5 7B Q5_K_M wget https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q5_k_m.gguf # File size comparison ls -lh qwen2.5-7b-instruct-q5_k_m.gguf # ~5.4GB (vs ~4.4GB for Q4_K_M) When to choose Q5_K_M: Complex reasoning tasks (math, logic puzzles) Tasks requiring nuanced language understanding When you have 25%+ extra VRAM available When quality degradation is unacceptable Q8_0: Maximum Quality Q8_0 uses a full 8 bits per weight, nearly matching FP16 quality while still halving the model size. download-q8.sh # Example: 

> our Situation | Recommended Quantization -----------------------------------|-------------------------- General use, limited VRAM | Q4_K_M Complex reasoning, extra VRAM | Q5_K_M Maximum quality, plenty of VRAM | Q8_0 Running on CPU only | Q4_K_M Critical accuracy applications | Q8_0 or FP16 Understanding GGUF Quantization Before diving into comparisons, let me explain what quantization actually does. Quantization reduces model size by converting weights from high-precision formats (like FP16, 16 bits per weight) to lower-precision formats (like 4-bit integers). This shrinks the model and speeds up inference, but at the cost of some accuracy. GGUF (GPT-Generated Unified Format) is llama.cpp’s

> ----|-----------|------------|------------ Q4_K_M | ~4.5 | ~30% FP16 | ~4.5GB | ~8GB | ~40GB Q5_K_M | ~5.5 | ~35% FP16 | ~5.5GB | ~10GB | ~48GB Q8_0 | 8.0 | ~50% FP16 | ~8GB | ~14GB | ~70GB FP16 | 16.0 | 100% | ~14GB | ~26GB | ~140GB Q4_K_M: The Sweet Spot Q4_K_M uses approximately 4.5 bits per weight (averaged across all layers). It achieves about 70% size reduction from FP16 while maintaining surprisingly good quality. download-q4km.sh # Example: Download Qwen 2.5 7B Q4_K_M wget https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf # File size comparison ls -lh qwen2.5-7b-instruct-q4_k_m.gguf # ~4.4GB (vs ~15GB for FP16) I tested Q4_K_M extensive

> Systems cpu-optimization.sh # Q4_K_M is still best for CPU # - Smaller memory footprint # - Faster inference # - Quality loss less noticeable at slower speeds ./llama-cli -m model-Q4_K_M.gguf -c 2048 -p " Your prompt " Common Mistakes Mistake 1: Always Choosing Highest Quality I used to think higher quantization always meant better results. But for most tasks, the quality difference between Q4_K_M and Q8_0 is imperceptible, while the speed and memory differences are dramatic. size-comparison.sh # Qwen 2.5 7B example ls -lh * .gguf # Q4_K_M: 4.4GB <- Use this for 95% of tasks # Q5_K_M: 5.4GB <- For complex reasoning # Q8_0: 7.6GB <- Only for benchmarks/critical work # FP16: 15GB <- Research o

> Java Generics Enable Code Reuse?

4K tokens | ~1GB | ~5.5GB

8K tokens | ~2GB | ~6.5GB

16K tokens | ~4GB | ~8.5GB

32K tokens | ~8GB | ~12.5GB

```

With Q8\_0, your base VRAM is higher, leaving less room for context. Plan accordingly.

### Mistake 3: Using Legacy Formats

Q4\_0 and Q5\_0 are older quantization formats. They’re smaller but lower quality than K-quants:

legacy-vs-k-quant.txt

```

| Q4_0 | Q4_K_M

------------------------

Size | Smaller | Slightly larger

Quality | Lower | Higher

Speed | Same | Same [...] echo "Prompt: $prompt"

./llama-cli -m model-Q4_K_M.gguf -ngl 99 -p "$prompt"

done < test_prompts.txt

```

## Summary

The quantization choice comes down to this:

| Qu

> 4K tokens | ~1GB | ~5.5GB

8K tokens | ~2GB | ~6.5GB

16K tokens | ~4GB | ~8.5GB

32K tokens | ~8GB | ~12.5GB

```

With Q8\_0, your base VRAM is higher, leaving less room for context. Plan accordingly.

### Mistake 3: Using Legacy Formats

Q4\_0 and Q5\_0 are older quantization formats. They’re smaller but lower quality than K-quants:

legacy-vs-k-quant.txt

```

| Q4_0 | Q4_K_M

------------------------

Size | Smaller | Slightly larger

Quality | Lower | Higher

Speed | Same | Same [...] echo "Prompt: $prompt"

./llama-cli -m model-Q4_K_M.gguf -ngl 99 -p "$prompt"

done < test_prompts.txt

```

## Summary

The quantization choice comes down to this:

| Quantization | Best For | Trade-off |
 --- 
| Q4\_K\_M | General use, limited VRAM | ~2-3% quality loss, 70% smaller |
| Q5\_K\_M | Quality-focused tasks | ~1-2% quality loss, 65% smaller |
| Q8\_0 | Maximum quality, benchmarks | Near-zero quality loss, 50% smaller | [...] Q4_K_M | ~4.5 | ~30% FP16 | ~4.5GB | ~8GB | ~40GB

Q5_K_M | ~5.5 | ~35% FP16 | ~5.5GB | ~10GB | ~48GB

Q8_0 | 8.0 | ~50% FP16 | ~8GB | ~14GB | ~70GB

FP16 | 16.0 | 100% | ~14GB | ~26GB | ~140GB

```

### Q4\_K\_M: The Sweet Spot

Q4\_K\_M uses approximately 4.5 bits per weight (averaged across all layers). It achieves about 70% size reduction from FP16 while maintaining surprisingly good quality.

download-q4km.sh

```

# Example: Download Qwen 2.5 7B Q4_K_M

wget 

# File size comparison

