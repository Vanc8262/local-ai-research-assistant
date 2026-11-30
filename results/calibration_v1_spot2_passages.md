# Referee calibration spot check 2 (bench v1, middle rule)

A fresh 25 pairs, none from the first spot check. Put `supported`, `not_supported` or `unclear` in the `label` column of `calibration_v1_spot2.csv` (one of those three words only) and your name in `labeller`.

**Rule (agreed 2026-11-29):** judge only against the passages of this one source, not against what you know is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A sentence whose main point isn't in this source (including remarks about what other sources say) is `not_supported`. `unclear` only when you can't tell.


## p005: source [16] Understanding LLM Quantization: GGUF, GPTQ, AWQ, EXL2 Explained

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Another benchmark shows a +0.01 (+0.2%) perplexity increase versus FP16 .

> rplexity means the model better predicts the next token. Here are representative perplexity measurements for Llama 3.2 8B at different quantization levels (measured on the wikitext-2 dataset): Quantization Perplexity Increase vs FP16 Practical Impact FP16 (baseline) 6.14 — Perfect quality (reference) Q8_0 6.15 +0.01 (+0.2%) Indistinguishable from FP16 Q6_K 6.17 +0.03 (+0.5%) Indistinguishable from FP16 Q5_K_M 6.21 +0.07 (+1.1%) No perceptible difference for most tasks Q4_K_M 6.32 +0.18 (+2.9%) Minimal impact. The sweet spot. Q4_K_S 6.36 +0.22 (+3.6%) Slight quality drop vs Q4_K_M. Still very good. Q3_K_M 6.58 +0.44 (+7.2%) Noticeable on complex reasoning. OK for chat. Q3_K_S 6.79 +0.65 (+10.

> tial offloading. Use AWQ if you have a modern NVIDIA GPU with enough VRAM to hold the entire model and want optimized GPU throughput via vLLM or TGI. What does Q4_K_M mean? Q4_K_M is a GGUF quantization level where Q4 indicates approximately 4-bit precision, K means it uses the k-quant method (importance-based mixed precision), and M means medium quality (balancing size and accuracy). The K-quant system assigns more bits to important layers and fewer to less important ones. | Quantization | Perplexity | Increase vs FP16 | Practical Impact | --- --- | | FP16 (baseline) | 6.14 | — | Perfect quality (reference) | | Q8\_0 | 6.15 | +0.01 (+0.2%) | Indistinguishable from FP16 | | Q6\_K | 6.17 |

> plexity | Increase vs FP16 | Practical Impact | --- --- | | FP16 (baseline) | 6.14 | — | Perfect quality (reference) | | Q8\_0 | 6.15 | +0.01 (+0.2%) | Indistinguishable from FP16 | | Q6\_K | 6.17 | +0.03 (+0.5%) | Indistinguishable from FP16 | | Q5\_K\_M | 6.21 | +0.07 (+1.1%) | No perceptible difference for most tasks | | Q4\_K\_M | 6.32 | +0.18 (+2.9%) | Minimal impact. The sweet spot. | [...] ## How do you choose between a smaller model at high quantization vs a larger model at low quantization? This is one of the most common dilemmas in local AI. For example, with 12 GB of VRAM, you could run: Llama 3.2 8B at Q8\_0 (7.7 GB) — maximum quality for this model size Llama 3.2 8B at Q4\


## p006: source [3] Understanding the Performance of Hierarchical Navigable Small World (HNSW) in the Facebook FAISS Library for Indexing Large Databases

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** It constructs a hierarchical graph structure to enable efficient ANN search through a multi-layered graph , , , , .

> rarchical Navigable Small World (HNSW) in the Facebook FAISS Library for Indexing Large Databases Autoři: RAZA, Bilal Typ dokumentu: Diplomové práce Rok: 2024 Jazyk: eng Abstrakt: This thesis explores the performance of the Hierarchical Navigable Small Worlds (HNSW) algorithm within the FAISS library for indexing large databases. As data volumes grow exponentially, Approximate Nearest Neighbor (ANN) algorithms, like HNSW, offer efficient solutions. HNSW constructs a hierarchical graph structure, demonstrating superiority over other ANN algorithms. However, its performance within FAISS, specifically for large databases like Wikipedia, remains underexplored. The research aims to assess HNSW's

> the Hierarchical Navigable Small Worlds (HNSW) algorithm within the FAISS library for indexing large databases. As data volumes grow exponentially, Approximate Nearest Neighbor (ANN) algorithms, like HNSW, offer efficient solutions. HNSW constructs a hierarchical graph structure, demonstrating superiority over other ANN algorithms. However, its performance within FAISS, specifically for large databases like Wikipedia, remains underexplored. The research aims to assess HNSW's efficiency in FAISS, focusing on parameters influencing its performance. The results will provide valuable insights into how well the algorithm copes with large datasets and identify potential areas for optimization. ..

> ary for indexing large databases. As data volumes grow exponentially, Approximate Nearest Neighbor (ANN) algorithms, like HNSW, offer efficient solutions. HNSW constructs a hierarchical graph structure, demonstrating superiority over other ANN algorithms. However, its performance within FAISS, specifically for large databases like Wikipedia, remains underexplored. The research aims to assess HNSW's ... demonstrating superiority over other ANN algorithms. However, its performance within FAISS, specifically for large databases like Wikipedia, remains underexplored. The research aims to assess HNSW's efficiency in FAISS, focusing on parameters influencing its performance. The results will pro


## p008: source [1] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** On Llama-3-8B, `llama.cpp` reports a perplexity increase of only +0.0026 over the full-precision model .

> The published numbers point the same way on quality. On Llama-3-8B, the llama.cpp quantize tool lists Q4\_K\_M at +0.1754 perplexity over the full-precision model, Q5\_K\_M at +0.0569, and Q8\_0 at +0.0026, so Q5\_K\_M removes about two thirds of the loss Q4\_K\_M introduces. Speed is where my result differs. On Llama-3.1-8B, llama.cpp lists Q4\_K\_M at 4.8944 bits per weight and 71.93 tokens per second, Q5\_K\_M at 5.7036 bits and 67.23 tokens per second, and Q8\_0 at 8.5008 bits and 50.93 [...] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7

> ] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7036 divided by 4.8944. In concrete terms, that is 0.81 GB more for an 8B model, 1.41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M s

> .41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M stayed closer to Q8\_0, picking the same next token 94.078% of the time against 90.039% for Q4\_K\_M, but it generated 38.31 tokens per second against Q4\_K\_M's 50.12, roughly a quarter slower. My pick: Q4\_K\_M by default, Q5\_K\_M when the roughly 17% larger file fits entirely in


## p009: source [5] LoRA vs QLoRA: A Practical Comparison for LLM Fine-Tuning | Brahim Bouine

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** However, many studies report that QLoRA achieves 97-99% of LoRA's quality , is "comparable" to full fine-tuning , and can "preserve full 16-bit finetuning task performance" , , making the quality gap often negligible for most applications.

> eezes the pretrained model and injects trainable low-rank matrices into transformer layers at full precision. QLoRA extends this by first quantizing the base model to 4-bit (NF4) precision, then applying LoRA adapters on top. QLoRA uses 60% less GPU memory (7.2 GB vs 18 GB for a 7B model) while achieving 97-99% of LoRA's quality. ### When should I use LoRA vs full fine-tuning? [...] Use QLoRA when memory-constrained. It achieves 97-99% of LoRA quality at 60% less memory, making 7B fine-tuning possible on 24GB GPUs. Use LoRA when you need maximum quality. The 1-3% quality gap matters for precision-critical tasks like medical or legal applications. Start with r=32 and adjust. Lower ranks ri

> GPUs and costs $320 vs $24 for LoRA on 50K training examples. LoRA is the default choice unless you need absolute maximum quality for precision-critical applications. How much VRAM does QLoRA require? QLoRA requires 7.2 GB for Llama-2-7B, 7.5 GB for Mistral-7B, 12.8 GB for Llama-2-13B, and 48 GB for Llama-2-70B. This makes 7B model fine-tuning possible on a single consumer GPU like the RTX 4090 (24 GB), and 70B fine-tuning feasible on a single A100-80GB. Is QLoRA quality comparable to full fine-tuning? QLoRA achieves 95-98% of full fine-tuning performance across benchmarks. On legal Q&A tasks, QLoRA scored 71.1% exact match vs 74.2% for full fine-tuning. On instruction following (MT-Bench),

> (low overfitting risk). Use r=64 for complex task specialization. Use r=128 only for major behavior modifications and watch for overfitting. Higher ranks increase trainable parameters, training time, and memory usage proportionally. Key Takeaways Use QLoRA when memory-constrained. It achieves 97-99% of LoRA quality at 60% less memory, making 7B fine-tuning possible on 24GB GPUs. Use LoRA when you need maximum quality. The 1-3% quality gap matters for precision-critical tasks like medical or legal applications. Start with r=32 and adjust. Lower ranks risk underfitting; higher ranks increase overfitting risk and training time. Always target all linear layers. Including gate, up, and down proj


## p014: source [2] AWS Well-Architected Framework: 6 Pillars Explained

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Examples & Practices: Deploying applications across multiple AWS Availability Zones, taking automatic backups, scaling horizontally to increase availability using services like Auto Scaling, Route 53 for DNS-level failover, and Elastic Load Balancing , , .

> deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch. 2. Security Give every user and service only the access it needs, and encrypt your data. Example: IAM roles with least privilege, MFA on all accounts, and KMS encryption. 3. Reliability Design so one failure does not take the whole system down. Example: run across multiple Availability Zones and take automatic backups. 4. Performance Efficiency Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and tur

> human: Get a Free Website Audit Full Name (Required) Email Address (Required) Contact Number (Required) Website Message CAPTCHA Get Your Free Quote Today × ### 3. Reliability Design so one failure does not take the whole system down. Example: run across multiple Availability Zones and take automatic backups. ### 4. Performance Efficiency Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. ### 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. [...] | Sustainability | Minimize environme

> Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. 6. Sustainability Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data. Conclusion The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How


## p015: source [5] What is the Long-Term Vision for a Parallel Python Programming M…

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** It is associated with the long-term vision for a parallel Python programming model .

> What is the Long-Term Vision for a Parallel Python Programming Model? - Ideas - Discussions on Python.org What is the Long-Term Vision for a Parallel Python Programming Model? Ideas smarr (Stefan Marr) November 20, 2023, 4:00pm 1 With PEP 703 and various ongoing projects to bring just-in-time compilation to CPython, I would like to ask what the long-term vision for a parallel Python programming model is. For context, I am asking this is an academic programming language implementation researcher, who has been working on enabling efficient implementations for dynamic languages that support shared-memory parallelism and concurrency. Having very recently looked at the precise details around the

> d1 and thread2 only need some minimal check that the dictionary is “consistent”, but thread3 and thread4 need to synchronize somehow before accessing the dictionary. Back to My Original Question So, with these examples in mind, let me restate my original question: Where do you see Python going or want it to go with respect to its programming model and the guarantees it should provide in the presence of optimizing JIT compilers and free threading? 5 Likes next page → With PEP 703 and various ongoing projects to bring just-in-time compilation to CPython, I would like to ask what the long-term vision for a parallel Pyth… ... not cause the VM to crash. Very much “don’t corrupt the Python VM st

> en living with as we evolve the project for a very long time is that existing code must be assumed to depend on all existing behaviors, documented or not. ( Hyrum’s Law ) smarr (Stefan Marr) November 20, 2023, 6:05pm 4 All the race conditions that a free-threaded python (not called no-GIL) has are also present in GIL versions of ... What is the Long-Term Vision for a Parallel Python Programming Model? - Ideas - Discussions on Python.org What is the Long-Term Vision for a Parallel Python Programming Model? Ideas smarr (Stefan Marr) November 20, 2023, 4:00pm 1 With PEP 703 and various ongoing projects to bring just-in-time compilation to CPython, I would like to ask what the long-term vision


## p022: source [1] AWS Well-Architected Framework: 6 Pillars Explained

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Covers: This pillar focuses on using computing resources efficiently to meet demands and maintaining that efficiency as requirements evolve and technology changes .

> e Can we run and change it safely? Security Least privilege, encryption, MFA Is the data and access protected? Reliability Recover from failure, Multi-AZ, backups Does it keep working when something breaks? Performance Efficiency Right-size, scale, cache, edge Is it fast at any load? Cost Optimization Pay only for what you use Are we wasting money? Sustainability Minimize environmental impact Are we using only the resources we need? Each pillar in simple words 1. Operational Excellence Automate deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch. 2. Security Give every user and service only th

> le checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How many pillars are in the AWS Well-Architected Framework? Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability. Which pillar was added last? Sustainability, added in 2021. Is the Well-Architected Tool free? Yes. You pay only for the AWS resources you run, not for the review tool. Which pillar matters most? All six work together, but most teams start with Security and Reliability. Facebook Twitter LinkedIn Pinterest Muhammad Haris Muhamma

> Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. 6. Sustainability Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data. Conclusion The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How


## p024: source [7] What " binary selection" exists in BM25?

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** BM25 (Best Matching 25) is a ranking function or algorithm used in information retrieval systems to estimate the relevance of documents to a given search query , , .

> terms in the query (plus idf). Where is the binary selection? What 2 things are choosing from? Wouldn't k=0 not give us 1 for the weighted tf ? Why does he say plus idf while the nlp information-retrieval similar-documents scoring asked Nov 28 '24 at 17:52 heretoinfinity 165 6 1 Answers 1 5 $\texttt{BM25}$ (Best Matching 25), is a (probabilistic) ranking function widely used in information retrieval. It assigns scores to documents based on their relevance to a query, considering factors such as term frequency (TF), inverse document frequency (IDF), and document length normalisation. Here I will discuss the concept of binary selection within $\texttt{BM25}$ , its implications, and its relati

> 2 things are choosing from? Wouldn't k=0 not give us 1 for the weighted tf ? Why does he say plus idf while the nlp information-retr ... terms in the query (plus idf). Where is the binary selection? What 2 things are choosing from? Wouldn't k=0 not give us 1 for the weighted tf ? Why does he say plus idf while the nlp information-retrieval similar-documents scoring asked Nov 28 '24 at 17:52 heretoinfinity 165 6 1 Answers 1 5 $\texttt{BM25}$ (Best Matching 25), is a (probabilistic) ranking function widely used in information retrieval. It assigns scores to documents based on their relevance to a query, considering factors such as term frequency (TF), inverse document frequency (IDF), and doc

> ion widely used in information retrieval. It assigns scores to documents based on their relevance to a query, considering factors such as term frequency (TF), inverse document frequency (IDF), and document length normalisation. Here I will discuss the concept of binary selection within $\texttt{BM25}$ , its implications, and its relati ... ith scores below a certain threshold may be excluded. Threshold values should align with the retrieval task and corpus properties. For instance, in a large corpus, a score threshold of 10 might filter low-relevance documents effectively. While not part of $\texttt{BM25}$ itself, this thresholding step introduces a binary decision layer in the retrieval pip


## p028: source [4] Understanding the Six AWS Well-Architected Pillars of Successful Architectures

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Covers: This pillar focuses on the ability to run and monitor systems to deliver business value and continually improve supporting processes and procedures .

> securely and efficiently to help teams make better-informed decisions when building applications. Designing and developing systems is similar to constructing a physical building. If the foundation is not solid, it may cause structural problems that undermine the integrity and function of the building. Over the past six episodes, we have discussed each of the six pillars. Let’s recap what we have looked at. Dave, Mark, and Mike pick their favourite AWS Well-Architected Pillars Well-architected framework pillars The first one is operational excellence . It’s the ability to run and monitor systems to deliver business value and continually improve support, processes, and procedures. Security: p

> ramework pillars The first one is operational excellence . It’s the ability to run and monitor systems to deliver business value and continually improve support, processes, and procedures. Security: protecting information systems and assets while delivering business value through risk assessments and mitigation strategies. Reliability: the ability for systems to recover infrastructure or service failures, acquire computing resources to meet demand, and mitigate disruptions such as misconfigurations or transit network issues. Performance efficiency: the ability to use compute resources effectively to meet system requirements and maintain efficiency. Cost optimization : the ability to avoid or

> a Comment... Email Name Website Dave, Mark, and Mike pick their favourite AWS Well-Architected Pillars ## Well-architected framework pillars The first one is operational excellence. It’s the ability to run and monitor systems to deliver business value and continually improve support, processes, and procedures. Security: protecting information systems and assets while delivering business value through risk assessments and mitigation strategies. [...] They’re all strong pillars. But my favourite well-architected pillar is the sustainability pillar. If you have all other things in place, the sustainability pillar will drive you to that next level. If you’re trying to deliver a sustainab


## p034: source [2] What is a ReAct Agent? How It Thinks and Acts, Explained

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** At its core, ReAct operates through an iterative loop of three distinct stages: Thought, Action, and Observation .

> eAct Agent for your better understanding. Property AI Agent (the category) ReAct Agent (built with the ReAct pattern) Definition Any LLM in a loop with tools LLM that loops through Thought, Action, Observation Reasoning May or may not be visible Surfaced as an explicit Thought step (in the classic form) Loop pattern Not specified Thought -> Action -> Observation -> repeat Examples ReAct, Plan-and-Execute, Reflection, Agentic RAG Just the ReAct pattern When to use the term When speaking generally about agents When you mean the Thought - Action - Observation loop specifically A computer-use agent is another type of AI Agent that runs this same think-act loop, but it operates a computer the way

> gain or use a different query."), and let the LLM reason its way out. Stay updated: Subscribe to our newsletter to get our latest AI and Machine Learning blogs straight to your inbox. Now, we have understood what a ReAct Agent is and how to handle the common failure modes. Let's wrap up with a quick recap. Quick Summary Let's recap what we have learned: A ReAct Agent is an AI Agent that loops through Thought, Action, and Observation until the task is done. It is an LLM wrapped in a loop with tools and memory. The anatomy has five parts: the LLM, the System Prompt, the Tools, the Memory, and the Loop Controller. Remove any one, and it is no longer a ReAct Agent. The system prompt is what make

> gory - any system where an LLM is wrapped in a loop with tools and memory. It does not say how the loop is structured, how the LLM picks the next action, or whether the reasoning is visible. ReAct is a pattern for building that loop, where the LLM follows a Thought - Action - Observation cycle. At every step, the LLM first writes its reasoning (the Thought), then picks a tool (the Action), then reads the result (the Observation), then thinks again. The reasoning is explicit, step by step, and visible at every turn. That explicit step-by-step reasoning is Chain-of-Thought (CoT) Prompting surfaced inside the agent loop. So when we say "ReAct Agent," we mean an AI Agent built with the ReAct pat


## p041: source [1] Q4_K_M vs Q5_K_M vs Q8_0: GGUF Quant Size and Quality (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** When tested on Qwen2.5-1.5B-Instruct, Q4_K_M picked the same next token as Q8_0 90.039% of the time .

> .41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M stayed closer to Q8\_0, picking the same next token 94.078% of the time against 90.039% for Q4\_K\_M, but it generated 38.31 tokens per second against Q4\_K\_M's 50.12, roughly a quarter slower. My pick: Q4\_K\_M by default, Q5\_K\_M when the roughly 17% larger file fits entirely in

> The published numbers point the same way on quality. On Llama-3-8B, the llama.cpp quantize tool lists Q4\_K\_M at +0.1754 perplexity over the full-precision model, Q5\_K\_M at +0.0569, and Q8\_0 at +0.0026, so Q5\_K\_M removes about two thirds of the loss Q4\_K\_M introduces. Speed is where my result differs. On Llama-3.1-8B, llama.cpp lists Q4\_K\_M at 4.8944 bits per weight and 71.93 tokens per second, Q5\_K\_M at 5.7036 bits and 67.23 tokens per second, and Q8\_0 at 8.5008 bits and 50.93 [...] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7

> ] Q5\_K\_M pays off when it fits entirely on the GPU with room left for your context window. Its file is 16.5% larger than Q4\_K\_M at every model size, because the bits-per-weight ratio is fixed: 5.7036 divided by 4.8944. In concrete terms, that is 0.81 GB more for an 8B model, 1.41 GB more for a 14B model, and 3.23 GB more for a 32B model. On Llama-3.1-8B, llama.cpp measured generation at 67.23 tokens per second for Q5\_K\_M against 71.93 for Q4\_K\_M, a 6.5% slowdown. [...] Q4\_K\_M vs Q5\_K\_M is a trade between a little quality and a noticeable amount of speed. In my llama.cpp run of the official Qwen2.5-1.5B-Instruct GGUF files at Q4\_K\_M, Q5\_K\_M and Q8\_0 on an 8 GB M1, Q5\_K\_M s


## p043: source [18] Rerankers and Two-Stage Retrieval | Pinecone

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** Unlike initial retrieval methods (often bi-encoders or vector search) that encode queries and documents separately and match based on approximate semantic similarity, a cross-encoder reranker processes the query and each candidate document *together* as a single concatenated input .

> putation, meaning less information loss. Because we are running the reranker at user query time, we have the added benefit of analyzing our document's meaning specific to the user query — rather than trying to produce a generic, averaged meaning. Rerankers avoid the information loss of bi-encoders — but they come with a different penalty — time . A bi-encoder model compresses the document or query meaning into a single vector. Note that the bi-encoder processes our query in the same way as it does documents, but at user query time. When using bi-encoder models with vector search, we frontload all of the heavy transformer computation to when we are creating the initial vectors — that means th

> es documents, but at user query time. When using bi-encoder models with vector search, we frontload all of the heavy transformer computation to when we are creating the initial vectors — that means that when a user queries our system, we have already created the vectors, so all we need to do is: Run a single transformer computation to create the query vector. Compare the query vector to document vectors with cosine similarity (or another lightweight metric). With rerankers, we are not pre-computing anything. Instead, we're feeding our query and a single other document into the transformer, running a whole transformer inference step, and outputting a single similarity score. A reranker consid

> of Rerankers A reranking model — also known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents by relevance to our query. A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model. Search engineers have used rerankers in two-stage retrieval systems for a long time . In these two-stage systems, a first-stage model (an embedding model/retriever) retrieves a set of relevant documents from a larger dataset. Then, a second-stage model (the reranker) is used to rerank those documents retrieved by the first-stage model. We use two stages becaus


## p053: source [6] Terraform State Locking Explained | Stop Infrastructure Corruption in 2026

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** For example, one process reads state N, makes changes, and writes back.

> Terraform State Locking Explained | Stop Infrastructure Corruption in 2026 - YouTube About Press Copyright Contact us Creators Advertise Developers Terms Privacy Policy & Safety How YouTube works Test new features NFL Sunday Ticket © 2026 Google LLC [1:50] file, make changes, and try to write back. one of those rights will be lost. [1:55] This is the definition of a race condition. And in infrastructure as code, the result is almost always a corrupted state file that requires [2:04] manual intervention. What is state locking really? It is a gatekeeper. [2:10] When a command starts, Terraform checks with the back end to see if a lock exists. If it is clear, it places a [...] ### Description

> rvention. What is state locking really? It is a gatekeeper. [2:10] When a command starts, Terraform checks with the back end to see if a lock exists. If it is clear, it places a [...] ### Description 294 views Posted: 2026-10-13 Stop corrupting your infrastructure state. Learn how Terraform state locking prevents concurrent modifications, how backends like S3 and DynamoDB handle locking, and how to troubleshoot stale lock errors in production environments. After this video, you will be able to configure robust state management for your team and avoid the common pitfalls that lead to unrecoverable JSON state file errors. [...] [6:44] Just be mindful that you are the only one accessing that fi

> like S3 and DynamoDB handle locking, and how to troubleshoot stale lock errors in production environments. After this video, you will be able to configure robust state management for your team and avoid the common pitfalls that lead to unrecoverable JSON state file errors. [...] [6:44] Just be mindful that you are the only one accessing that file. Use these criteria to decide if this tool is right [6:51] for your situation. To recap our session, remember that state locking is your primary defense against infrastructure drift. [7:01] You now know that locking uses atomic operations to ensure exclusive access. [7:07] Always remember to configure your Dynamo DB table correctly for S3 backends.


## p057: source [2] llama.cpp/tools/quantize/README.md at master · ggml-org/llama.cpp · GitHub

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Prompt processing is measured at 758.69 tokens per second (at 512 context) .

> all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t perform that action at this time. | Measure | Q4\_K\_S | Q4\_K\_M | Q5\_K\_S | Q5\_K\_M | Q6\_K | Q8\_0 | --- --- --- | bits/weight | 4.6672 | 4.8944 | 5.5704 | 5.7036 | 6.5633 | 8.5008 | | size (GiB) | 4.36 | 4.58 | 5.21 | 5.33 | 6.14 | 7.95 | | prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 | | text generation t/s @ 128 | 76.71 ±0.20 | 71.93 ±1.52 | 69.53 ±0.18 | 67.23 ±1.08 | 58.67 ±3.13 | 50.93 ±0.08 | [...] ``` # n

> 3.9960 4.2979 4.6672 size (GiB) 2.78 2.95 3.41 3.74 4.02 4.36 prompt processing t/s @ 512 798.91 ±6.40 784.45 ±7.85 752.17 ±7.94 783.44 ±9.92 761.17 ±7.55 818.55 ±9.58 text generation t/s @ 128 90.01 ±0.12 79.85 ±0.20 69.84 ±0.18 71.68 ±0.22 69.38 ±0.49 76.71 ±0.20 Measure Q4_K_S Q4_K_M Q5_K_S Q5_K_M Q6_K Q8_0 bits/weight 4.6672 4.8944 5.5704 5.7036 6.5633 8.5008 size (GiB) 4.36 4.58 5.21 5.33 6.14 7.95 prompt processing t/s @ 512 818.55 ±9.58 821.81 ±21.44 752.52 ±0.99 758.69 ±7.43 812.01 ±10.82 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.

> 32.1 GB 4.9 GB 70B 280.9 GB 43.1 GB 405B 1,625.1 GB 249.1 GB Quantization Several quantization methods are supported. They differ in the resulting model disk size and inference speed. For example, meta-llama/Llama-3.1-8B Measure IQ1_S IQ1_M IQ2_XXS IQ2_XS IQ2_S IQ2_M bits/weight 2.0042 2.1460 2.3824 2.5882 2.7403 2.9294 size (GiB) 1.87 2.01 2.23 2.42 2.56 2.74 prompt processing t/s @ 512 858.88 ±1.22 847.99 ±0.47 852.39 ±0.85 826.99 ±12.51 783.55 ±13.73 787.68 ±7.00 text generation t/s @ 128 79.73 ±0.79 72.92 ±0.14 79.86 ±0.22 78.04 ±0.46 77.30 ±2.47 74.44 ±0.15 Measure IQ3_XXS IQ3_XS IQ3_S IQ3_M IQ4_XS IQ4_NL bits/weight 3.2548 3.4977 3.6606 3.7628 4.4597 4.6818 size (GiB) 3.04 3.27 3.42 3.


## p064: source [6] Difference in different quantization methods · ggml-org/llama.cpp ...

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For a 7B model, Q4\_K\_M has a file size of 4.45G and a perplexity increase of +0.0142 ppl .

> - medium, balanced quality - *recommended* 17 or Q5_K : alias for Q5_K_M 16 or Q5_K_S : 4.33G, +0.0353 ppl @ 7B - large, low quality loss - *recommended* 17 or Q5_K_M : 4.45G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must

> reactions Comment options Uh oh! There was an error while loading. Please reload this page . {{title}} Something went wrong. Uh oh! There was an error while loading. Please reload this page . Quote reply Green-Sky Jul 4, 2023 Collaborator i'm pretty sure the vicuna model is supplied as f16, so upconverting to f32 wont get you anything. besides doubling the intermediary file size :) i think you need to specify the output model path, even if it is marked as optional in the help. might need to fix this. usage: bin/quantize [--help] [--allow-requantize] [--leave-output-tensor] model-f32.bin [model-quant.bin] type [nthreads] --> bin/quantize ~/desktop/vicuna/model-f32.bin ~/desktop/vicuna/model-

> G, +0.0142 ppl @ 7B - large, very low quality loss - *recommended* 18 or Q6_K : 5.15G, +0.0044 ppl @ 7B - very large, extremely low quality loss 7 or Q8_0 : 6.70G, +0.0004 ppl @ 7B - very large, extremely low quality loss - not recommended 1 or F16 : 13.00G @ 7B - extremely large, virtually no quality loss - not recommended 0 or F32 : 26.00G @ 7B - absolutely huge, lossless - not recommended The ppl column is perplexity increase relative to unquantized. Q4_K_M, Q5_K_S and Q5_K_M are considered "recommended". 33 You must Allowed quantization types: 2 or Q4_0 : 3.50G, +0.2499 ppl @ 7B - small, very high quality loss - legacy, prefer using Q3_K_M 3 or Q4_1 : 3.90G, +0.1846 ppl @ 7B - small, s


## p072: source [27] What Is LLM Quantization? Q4, Q8, and Picking a Local Model | InnerZero

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** The `K` in quantization types like `Q4_K_M` and `Q5_K_M` signifies "K-quants," which are `llama.cpp`'s modern, mixed-precision quantization schemes .

> ll of the original quality and is worth it if you have spare memory; Q2 and Q3 save the most space but degrade output noticeably. The K_M style suffix (as in Q4_K_M) marks llama.cpp's "K-quant" method at Medium size, which gives better quality per bit than older quant types. Pick the largest quant of the largest model that fits your VRAM (GPU) or RAM (CPU) with a few GB to spare for context. What is LLM quantization in plain terms? Quantization reduces the numerical precision used to store a model's weights. A model is billions of numbers; in its original form each number is typically a 16-bit value. Quantization rounds those numbers to fewer bits, so a 4-bit quant stores each weight in a qu

> -quant, medium variant". The llama.cpp project's quantize tool documentation lists the full set of available types. Here is how the common labels line up: Label Bits per weight (approx) Relative size Typical use Q2_K ~2.6 Smallest Last resort on very tight memory; quality drops noticeably Q3_K_M ~3.9 Very small Squeezing a bigger model onto limited hardware Q4_K_M ~4.8 Small The common default; best balance for most machines Q5_K_M ~5.7 Medium A step up in quality when you have spare memory Q6_K ~6.6 Larger Near-original quality, larger footprint Q8_0 ~8.5 Large Almost lossless; use when memory is not the constraint The older _0 and _1 quants (like Q4_0 or Q8_0) are simpler, legacy methods.

> ted hardware | | Q4\_K\_M | ~4.8 | Small | The common default; best balance for most machines | | Q5\_K\_M | ~5.7 | Medium | A step up in quality when you have spare memory | | Q6\_K | ~6.6 | Larger | Near-original quality, larger footprint | [...] > The `K_M` style suffix (as in Q4\_K\_M) marks llama.cpp's "K-quant" method at Medium size, which gives better quality per bit than older quant types. > Pick the largest quant of the largest model that fits your VRAM (GPU) or RAM (CPU) with a few GB to spare for context. [...] In the GGUF format used by llama.cpp (the engine under Ollama, LM Studio, and many local apps), the modern quants use a "K-quant" scheme. That is the `K` in `Q4_K_M`. The


## p076: source [19] The first year of free-threaded Python | Quansight Labs

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** In summary, PEP 703 fundamentally alters CPython's execution model by making the GIL optional, enabling true multi-threaded parallelism at the cost of some single-threaded overhead and requiring significant adaptation from the Python ecosystem and developers concerning thread safety and ABI compatibility , , , .

> Disabling the GIL required deep structural changes to the CPython interpreter. Fully supporting the free-threaded build in existing packages similarly requires fixing structural issues that until now were not big problems. Things like use of global state in the implementation of a C extension for convenience or for performance are no longer safe, since the GIL does not protect simultaneous access from Python to the global state, allowing undefined [...] Support for free-threaded Python unlocks the full compute power of modern hardware with multicore CPUs and GPUs now commonplace. In the GIL-enabled build, making full use of parallel algorithms that exploit all available compute resources in Python requires workarounds and careful tuning. The Python `threading` module is often not used because the GIL prevents useful parallel scaling. Instead, many reach for `multiprocessing`, but spawning processes is [...] behavior via data races. While it is possible to trigger thread safety issues like this using the `threading` module even with the GIL, most of the time the GIL prevented these issues from surfacing. The free-threaded build makes fixing these issues much more pressing.


## p078: source [13] FlashAttention: Memory-Efficient Attention

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** By implementing these techniques, FlashAttention achieves substantial speedups (2-4x for FlashAttention-1, up to 3x faster for FlashAttention-2 over previous FlashAttention, and 1.5-2.0x faster for FlashAttention-3 with FP16) .

> et al., 8 Oct 2025 ). 6. Extensions and Algorithmic Flexibility Sparse FlashAttention generalizes the tiling and streaming paradigm to dynamic sparse attention patterns, including key/query dropping, bucketed attention, and hash-based masking. These variants retain the quadratic arithmetic cost but reduce real runtime and memory traffic proportional to the degree of block skipping, yielding 1.8×–3.3× speedups in practical training at no loss in perplexity or model accuracy ( Pagliardini et al., 2023 ). FlashAttention has further evolved in FlashAttention-2 and FlashAttention-3 : FlashAttention-2 improves parallelism and intra-block work partitioning to reach 50–73% of theoretical FLOP utili

> lashAttention with Hidden Softmax Division (2025) 6. SystolicAttention: Fusing FlashAttention within a Single Systolic Array (2025) 7. Vectorized FlashAttention with Low-cost Exponential Computation in RISC-V Vector Processors (2025) 8. Faster Causal Attention Over Large Sequences Through Sparse Flash Attention (2023) 9. FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning (2023) 10. FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision (2024) Topic to Video (Beta) No one has generated a video about this topic yet. Sign Up to Generate All Videos Subscribe on YouTube Whiteboard No one has generated a whiteboard explanation for this topic y

> It employs tiling of Q, K, and V into blocks that fit in on-chip SRAM, minimizing I/O between fast cache and slower high-bandwidth memory. The algorithm achieves robust cross-platform efficiency with up to 3–4× speedups and maintains numerical stability crucial for modern deep learning. The FlashAttention algorithm is a memory-hierarchy-aware implementation for exact softmax-based attention in Transformer architectures . Its fundamental contribution is the fusion of compute and memory-access optimizations—specifically, its use of tiling across the GPU’s fast on-chip memory (SRAM) to minimize I/O between the GPU’s large but bandwidth-limited high-bandwidth memory ( HBM ) and its small but fas


## p095: source [1] AWS Well-Architected Framework: 6 Pillars Explained

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** It's about selecting the right resource sizes and scaling with demand .

> deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch. 2. Security Give every user and service only the access it needs, and encrypt your data. Example: IAM roles with least privilege, MFA on all accounts, and KMS encryption. 3. Reliability Design so one failure does not take the whole system down. Example: run across multiple Availability Zones and take automatic backups. 4. Performance Efficiency Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and tur

> Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. 6. Sustainability Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data. Conclusion The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How

> human: Get a Free Website Audit Full Name (Required) Email Address (Required) Contact Number (Required) Website Message CAPTCHA Get Your Free Quote Today × ### 3. Reliability Design so one failure does not take the whole system down. Example: run across multiple Availability Zones and take automatic backups. ### 4. Performance Efficiency Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. ### 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. [...] | Sustainability | Minimize environme


## p101: source [1] What’s new in Python 3.15 — Python 3.15.2 documentation

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** Free Threading and Stable ABI: Python 3.15 provides a stable ABI for free-threaded builds (PEP 803), along with C-API modernization (PEPs 820 and 793) , , .

> the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> r messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing features: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

> 803 : Stable ABI for free-threaded builds ¶ C extensions that target the Stable ABI can now be compiled for the new Stable ABI for Free-Threaded Builds (also known as abi3t ), which makes them compatible with free-threaded builds of CPython. This usually requires some non-trivial changes to the source code; specifically: Switching to API introduced in PEP 697 (Python 3.12), such as negative basicsize and PyObject_GetTypeData() , rather than making PyObject part of the instance struct; and Switching from a PyInit_ function to a new export hook, PyModExport_* , introduced for this purpose in PEP 793 , with a new PySlot structure introduced in PEP 820 . Note that Stable ABI does not offer all


## p108: source [5] Python 3.15 Hits Feature Freeze and Other News for June 2026 – Real Python

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** UTF-8 as Default Encoding: UTF-8 is now the default text encoding (PEP 686) , , , .

> Explicit lazy imports (PEP 810) for faster startup A `frozendict` built-in (PEP 814) for immutable mappings A `sentinel` built-in (PEP 661), which you’ll dig into below Unpacking in comprehensions (PEP 798) UTF-8 as the default encoding (PEP 686) A stable ABI for free-threaded builds (PEP 803), plus C-API modernization (PEPs 820 and 793) that should make it easier to write C extensions that work across Python versions [...] PEP 829 – Package Startup Configuration Files starts the deprecation of the code-execution path and introduces a new `.start` file format that names explicit entry points using the `pkg.module:callable` form. The directory-extending behavior of `.pth` files stays, but the import behavior will gradually move to separate `.start` files. Remove ads ### Other PEP Activity A few more decisions and one release worth a quick mention: [...] The JIT compiler also gets faster, with the beta announcement citing an 8–9 percent geometric-mean improvement on x86-64 Linux. If you’ve been putting off testing your code against 3.15, then now is the time to get started! The API surface won’t shift under you anymore, and your feedback will help catch regressions before the release candidate phase.


## p115: source [6] Speculative Decoding: Accelerating LLM Inference Without Quality Degradation

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** It can sometimes even provide an additional token, leading to *K+1* tokens from one pass if all *K* are accepted , .

> By exploiting the asymmetry between sequential generation and parallel verification, the technique allows a small draft model to “propose” multiple token candidates that a larger target model can verify simultaneously. This elegant approach sidesteps the fundamental memory bandwidth bottleneck without requiring architectural changes, quantization, or quality trade-offs that characterize traditional optimization methods. [...] The best case is when all K tokens get accepted, plus we get a bonus token from the verification pass — that’s K+1 tokens for roughly the cost of 1 large model forward pass. Press enter or click to view image in full size Image 3: A draft model generates a sequence of K tokens, and the main model accepts the longest subsequence that it agrees with. A draft model generates a sequence of K tokens, and the main model accepts the longest subsequence that it agrees with. [...] Phase 2 Verify: The large model checks all K candidates in a single forward pass. This is the key insight — verification is almost as cheap as generating just one token. Phase 3 Accept/Reject: We compare the probabilities. If the large model agrees with a draft token (or is even more confident), we accept it. If it disagrees, we reject that token and all following ones, then sample a correction from the large model.


## p123: source [11] Terraform State, Explained

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** For example, one process reads state N, makes changes, and writes back.

> 5.0 that matters? Three things: * How the provider registers resource providers * Breaking changes The Ultimate Guide to Agentic AI Everyone keeps saying agentic AI, but not a lot of people can tell you what actually makes an AI agentic. In this post I want to walk through four things that separate a real agent from a glorified chatbot: the loop, the building blocks, how you actually drive them, and Idea three: remote state locking. When you run an operation against remote state, whether that is a plan or an apply, Terraform puts a lock on the state file. If your co-worker tries to run anything against the same state while you hold the lock, they get an error telling them the state is locke

> aform block, alongside the providers, there is a backend block pointed at azurerm for example. That tells Terraform we are using Azure as our remote backend. You could just as easily point it at Google, AWS, or HashiCorp's Terraform Cloud. The block names a resource group, a storage account, a container (could be called tfstate ), and a key. When you run init , Terraform picks this up and knows to use Azure remote state. One note from experience. When I am working with a team we often use a Terraform wrapper, a small CLI application that wraps certain Terraform operations. That is a bit much to cover here and it is not really about state, but it is a good option and maybe a topic for a futur

> aform wrapper, a small CLI application that wraps certain Terraform operations. That is a bit much to cover here and it is not really about state, but it is a good option and maybe a topic for a future post. When we do that we will usually have defined an empty backend config: backend = {} and the backend config gets passed inline by the wrapper. Example of an empty backend config where we pass different .hcl files to seperate DEV and PROD Practice 2: Enable strong encryption for state Once you are on remote state, make sure your provider encrypts it. Because I use Azure, I know Azure Storage is encrypted at rest by default. One thing I would add from the real world. If you are using Azure S


## p126: source [1] Using LLM in low memory (CPU) local environnements

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Quantization is a technique that compresses the memory requirements of the weights of a model .

> ited Dec 27 '23 at 08:45 Lucas Morin asked Dec 15 '23 at 12:17 Lucas Morin 3,383 5 27 53 1 Quantization may help. – noe Dec 15 '23 at 12:46 2 Answers 2 3 There are some model optimisation techniques out there which help in running the model on low end hardware. Implementing some or all of them will for sure help in your case. Quantization : Basically this technique compresses the memory requirements of the weights. So if your weights are fp32 , you can compress them into fp16 , fp8 or even int8 . This reduces the memory footprint of your LLM which can help you in loading the model in your CPU RAM. Here is an article explaining the theory behind it. Here is a github repo for the Mixtral model

> s 2 3 There are some model optimisation techniques out there which help in running the model on low end hardware. Implementing some or all of them will for sure help in your case. Quantization : Basically this technique compresses the memory requirements of the weights. So if your weights are fp32 , you can compress them into fp16 , fp8 or even int8 . This reduces the memory footprint of your LLM which can help you in loading the model in your CPU RAM. Here is an article explaining the theory behind it. Here is a github repo for the Mixtral model ...of conventional pruning! This comprehensive huggingface article also lists a couple other optimisation techniques that can be used. Let me know

> Using LLM in low memory (CPU) local environnements - Data Science Stack Exchange Using LLM in low memory (CPU) local environnements Asked Dec 15 '23 at 12:17 Active Jan 02 '24 at 09:20 Viewed 1,550 times 4 Kind of a generic question, but I wonder if there is any solution on using LLM in low-memory environments, that is CPU environments that can't fit the whole model in memory. I am mostly thinking about Mistral Instruct and its MoE version, Mixtral. I am generally interested in demo code. llm edited Dec 27 '23 at 08:45 Lucas Morin asked Dec 15 '23 at 12:17 Lucas Morin 3,383 5 27 53 1 Quantization may help. – noe Dec 15 '23 at 12:46 2 Answers 2 3 There are some model optimisation techniques o


## p143: source [4] 18  SHAP – Interpretable Machine Learning

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** It considers how adding a feature to every subset of other features changes the prediction and averages these effects .

> nstance. The position on the y-axis is determined by the feature and on the x-axis by the Shapley value. The color represents the value of the feature from low to high. Overlapping points are jittered in the y-axis direction, so we get a sense of the distribution of the Shapley values per feature. The features are ordered according to their importance. In the summary plot, Figure 18.5 , we see first indications of the relationship between the value of a feature and the impact on the prediction. A higher body mass contributes negatively to P(female). The summary plot also shows that body mass has the widest range of effects for the different penguins. Figure 18.5: SHAP summary plot. But to se

> theory is defined as: \[\phi_{i,j}=\sum_{S\subseteq\backslash\{i,j\}}\frac{|S|!(M-|S|-2)!}{2(M-1)!}\delta_{ij}(S)\] when \(i\neq{}j\) and \(\delta_{ij}(S)=\hat{f}_{\mathbf{x}}(S\cup\{i,j\})-\hat{f}_{\mathbf{x}}(S\cup\{i\})-\hat{f}_{\mathbf{x}}(S\cup\{j\})+\hat{f}_{\mathbf{x}}(S)\) . This formula subtracts the main effect of the features so that we get the pure interaction effect after accounting for the individual effects. We average the values over all possible feature coalitions \(S\) , as in the Shapley value computation. When we compute SHAP interaction values for all features, we get one matrix per instance with dimensions \(M \times M\) , where \(M\) is the number of features. How can

> lot of instances. KernelSHAP ignores feature dependence . Most other permutation-based interpretation methods have this problem. By replacing feature values with values from random instances, it is usually easier to randomly sample from the marginal distribution. However, if features are dependent, e.g., correlated, this leads to putting too much weight on unlikely data points. Path-dependent TreeSHAP can produce unintuitive feature attributions . While TreeSHAP solves the problem of extrapolating to unlikely data points, it does so by changing the value function and therefore slightly changes the game. TreeSHAP changes the value function by relying on the conditional expected prediction. W
