# Referee calibration spot check (bench v1)

Label each sentence against the source passages below, then put the label in the `label` column of `calibration_v1_spot.csv` (and your name in `labeller`).

Labels: `supported` (the source states everything the sentence says, figures and versions included), `not_supported` (the source contradicts it, says nothing about it, or the sentence overstates it), `unclear` (you can't tell). Judge only against this source, even when the sentence cites others too.

The passages are the best-matching windows of the stored source text. If they don't settle it, the full stored text is in the run folder named in the CSV (`runs/<run_id>/pages/<index>.txt` or `sources.json`).


## p054: source [8] Understanding Approximate Nearest Neighbor Algorithms

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** Top Layers: These layers are sparse, containing fewer nodes and characterized by long-range connections or "links" .

> ding vectors. The top layers, with fewer nodes, act as convenient entry points, facilitating navigation through the graph of nearest neighbours in vector space, thus speeding up the search process. 🔴 Continuous to Discrete How does HNSW convert these continuous vectors into discrete nodes layered in a hierarchical graph? Firstly, it employs the K-nearest neighbour algorithm to calculate the distance between vectors and identify the closest ‘K’ neighbours. Each vector becomes a node with an edge connecting it to its nearest neighbours. If you set ‘K’ to ‘three’, then each node will add links to its three closest neighbours. In some ways, ‘K’ sets the discrete boundary. Collectively, all these

> rs to speed up traversal of the nearest neighbor graph. - Top layers contain only long-range connections - Bottom layer contains ALL vectors with dense local connections - Each layer down includes [...] We have seen recently a surge in vector databases in this era of generative AI. The idea behind vector databases is to index the data with vectors that relate to that data. Hierarchical Navigable Small World (HNSW) is one of the most efficient ways to build indexes for vector databases. The idea is to build a similarity graph and traverse that graph to find the nodes that are the closest to a query vector. Navigable Small World (NSW) is a process to build efficient graphs for search. We build

> h one is a point in high-dimensional space. When you query, you're asking: "find me the closest points to this." The naive way? Compare against every single vector. That's O(n). At a million vectors, that's seconds per query. Not viable. 𝗧𝗵𝗲 𝘁𝗿𝗮𝗱𝗲𝗼𝗳𝗳 So vector databases use approximate nearest neighbour (ANN) algorithms. The most common one: HNSW (Hierarchical Navigable Small World). It doesn't check everything. It navigates a graph, hopping between nodes, narrowing down layer by layer. Fast? Yes. Exact? No. 𝗛𝗼𝘄 𝗛𝗡𝗦𝗪 𝗮𝗰𝘁𝘂𝗮𝗹𝗹𝘆 𝘄𝗼𝗿𝗸𝘀 HNSW builds a multi-layer graph of your vectors. ↳ Each vector is a node ↳ Nodes connect to their nearest neighbours ↳ Top layers have fewer nodes, longer jumps ↳


## p055: source [16] LLM Quantization: Quantize Model with GPTQ, AWQ, and Bitsandbytes

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** Fast Quantization: By focusing on activation analysis and pre-scaling rather than complex optimization like Hessian computation, AWQ enables faster quantization (tens of minutes) .

> In other words, a small fraction of weights will be skipped during quantization, which helps with the quantization loss. As a result, their paper mentions a significant speed-up compared to GPTQ whilst keeping similar, and sometimes even better, performance. ### Quantize Model to AWQ AWQ performs zero point quantization down to a precision of 4-bit integers. ### AutoAWQ integration with Transformers Note: [...] ### GPTQ Much Faster as compared to Bitandbytes New model architectures are promptly supported in AutoGPTQ Challenges Need to quantise the model weights to GPTQ weights beforehand to use it in production. High computation to quantise the model Around ~ _16GB_GPU memory required to quantise 7B parameter model ### AWQ Paper mentions a significant speed-up compared to GPTQ whilst keeping similar, and sometimes even better, performance Limitations [...] AWQ (Activation-aware Weight Quantization) which is a quantization method similar to GPTQ. There are several differences between AWQ and GPTQ as methods but the most important one is that AWQ assumes that not all weights are equally important for an LLM’s performance. ## Get Luv Bansal’s stories in your inbox Join Medium for free to get updates from this writer. Subscribe Subscribe - [x] Remember me for faster sign in


## p104: source [2] What is a ReAct Agent? How It Thinks and Acts, Explained

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** Production ReAct agents critically require explicit loop detection and maximum-step limits to prevent runaway inference and ensure efficiency .

> sible at every turn. That explicit step-by-step reasoning is Chain-of-Thought (CoT) Prompting surfaced inside the agent loop. So when we say "ReAct Agent," we mean an AI Agent built with the ReAct pattern. Other patterns like Plan-and-Execute , Reflection , and Agentic RAG also build AI Agents - they just shape the loop differently. In simple words: ReAct is a way to build an AI Agent. Not all AI Agents are built this way, but most are. Let me tabulate the differences between an AI Agent and a ReAct Agent for your better understanding. Property AI Agent (the category) ReAct Agent (built with the ReAct pattern) Definition Any LLM in a loop with tools LLM that loops through Thought, Action, Ob

> eAct Agent for your better understanding. Property AI Agent (the category) ReAct Agent (built with the ReAct pattern) Definition Any LLM in a loop with tools LLM that loops through Thought, Action, Observation Reasoning May or may not be visible Surfaced as an explicit Thought step (in the classic form) Loop pattern Not specified Thought -> Action -> Observation -> repeat Examples ReAct, Plan-and-Execute, Reflection, Agentic RAG Just the ReAct pattern When to use the term When speaking generally about agents When you mean the Thought - Action - Observation loop specifically A computer-use agent is another type of AI Agent that runs this same think-act loop, but it operates a computer the way

> ated tool calls, context explosion, premature stopping, and errors after tool failures. Handling these is the real work of building a production agent. ReAct or a ReAct-style loop is the most common pattern under the hood of modern AI agents - from coding assistants to customer support bots to research assistants. Frequently Asked Questions Can a ReAct Agent call more than one tool in a single step? Yes, with modern APIs. The classic ReAct form runs one tool per Thought. But modern APIs like Claude, GPT, and Gemini can return multiple independent tool calls from a single Thought, and the loop runs them in parallel before the next Thought. The shape of the loop stays the same. Should we copy


## p087: source [8] dbrushchenko/llm-embed-go

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** In one study, Q8_0 was noted as lossless when compared to F32 , .

> pure Go if unavailable) FROM scratch compatible — minimal Docker images Supported Models Nomic-embed-text-v1.5 (GGUF quantized) Architecture: BERT encoder (12 layers, 768-dim, 12 heads) Vocab: 30522 (WordPiece) Output: 768-dim normalized embeddings (Matryoshka: truncatable to 64-768) Model Size Quality (cosine vs F32) Q8_0 139MB 1.0000 (lossless) Q6_K 108MB 0.9822 Q5_K_M 95MB 0.9762 Q4_K_M 80MB 0.9336 Download from HuggingFace . Architecture text → WordPiece tokenize → [CLS] + tokens + [SEP] → Token embedding + position embedding + segment embedding → 12× BERT encoder layers: LayerNorm → MultiHeadAttention (12 heads, 64-dim each) → residual → LayerNorm → FFN (768→3072→768, GeLU) → residual

> pendency pure Go text embedding engine that matches or exceeds ONNX Runtime p ... pure Go if unavailable) FROM scratch compatible — minimal Docker images Supported Models Nomic-embed-text-v1.5 (GGUF quantized) Architecture: BERT encoder (12 layers, 768-dim, 12 heads) Vocab: 30522 (WordPiece) Output: 768-dim normalized embeddings (Matryoshka: truncatable to 64-768) Model Size Quality (cosine vs F32) Q8_0 139MB 1.0000 (lossless) Q6_K 108MB 0.9822 Q5_K_M 95MB 0.9762 Q4_K_M 80MB 0.9336 Download from HuggingFace . Architecture text → WordPiece tokenize → [CLS] + tokens + [SEP] → Token embedding + position embedding + segment embedding → 12× BERT encoder layers: LayerNorm → MultiHeadAttention (12

> M (95MB) 35ms ~15ms 0.9762 Q4_K_M (80MB) 38ms ~15ms 0.9336 Pure Go (zero dependencies) Model Laptop (AVX2) Xeon Gold 6442Y Cosine vs Q8_0 Q8_0 (139MB) 44ms ~140ms 1.0000 Q6_K (108MB) 34ms ~140ms 0.9822 Q5_K_M (95MB) 35ms ~140ms 0.9762 Q4_K_M (80MB) 38ms ~140ms 0.9336 Comparison Runtime Latency (server) Dependencies Binary llm-embed + MKL 15ms libmkl_rt.so (optional) Static Go llm-embed (pure Go) 140ms None Static Go ONNX Runtime 210-280ms CGO + libonnxruntime (522MB) Dynamic Key Files internal/ embed/ embedder.go — Public API: Embed(text) → []float32 bert.go — BERT encoder forward pass (12 layers) attention.go — Multi-head self-attention (batched Q·K^T·V) tokenizer.go — WordPiece tokenizer (


## p130: source [2] LoRA and QLoRA — The Math That Made Fine-Tuning Accessible

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** This enables the fine-tuning of models as large as 65B or 70B parameters on a single GPU with 48 GB of VRAM, which would be impossible with LoRA alone , , , , , .

> LoRA QLoRA Base model precision FP16/BF16 4-bit NF4 Memory reduction Reduces adapter training cost Reduces base model memory Quality Higher (no quantization error) Slightly lower (quantization introduces small error) Speed Faster training Slightly slower (dequantization overhead) Hardware requirement Still needs significant VRAM for large models Dramatically lower VRAM requirement Best for When you have the GPU memory, want best quality When GPU memory is the constraint Rule of thumb: [...] QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces

> RA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error. The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF. LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone. ### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. Thi

> rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF. LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone. ### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights. The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory. ### Double quantization


## p083: source [14] 14 types of RAG (Retrieval-Augmented Generation) | Meilisearch

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Furthermore, the claim in one source that Self-RAG "requires significant work to build the knowledge graph" or that it's "only as good as the connections you have taught it to recognize" seems to conflate Self-RAG with other advanced RAG patterns like Graph RAG, which explicitly deal with structured knowledge , .

> n connections, or business intelligence, which requires understanding market relationships. Pros: Great for complex questions requiring connecting multiple concepts Helps prevent scattered answers Can provide unexpected but relevant responses Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as good as the connections you have taught it to recognize 5. Self-RAG Self-RAG is a type of RAG that improves its search by rewriting your question before looking for answers. It behaves like a researcher who constantly questions their work. Self-RAG works by first providing an answer based on the retrieved data, then using specialized evaluation modules to

> ns are incomplete or there is insufficient detail to retrieve the proper documents. Pros: [...] Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as good as the connections you have taught it to recognize ## 5. Self-RAG Self-RAG is a type of RAG that improves its search by rewriting your question before looking for answers. It behaves like a researcher who constantly questions their work. [...] For example, simple RAG can handle quick and straightforward queries. But if you are working on complex research or handling messy data, you might consider something smarter, such as agentic or self-RAG. Now, let’s see the importance of RAG. ## Wh

> nd how to build production-grade search tools for your AI agents with @meilisearch/ai-sdk and the Vercel AI SDK. Laurent Cazanove September 9, 2026 Self-RAG works by first providing an answer based on the retrieved data, then using specialized evaluation modules to check whether the answer is accurate and supported by the source material. It uses a language model to rewrite the original query, adding missing context and inferred intent from previous conversations. Self-RAG is used when questions are incomplete or there is insufficient detail to retrieve the proper documents. Pros: [...] Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as


## p004: source [22] Python 3.15.0（The stable release of the Python language released in 2026.）_Baiduwiki

**Question (python-315):** What are the main new features in Python 3.15?

**Sentence:** New Built-in Types: Python 3.15 adds two new built-in types: `frozendict` and `sentinel` .

> The main new features of Python 3.15.0 include: PEP 686 changes the default encoding to UTF-8; PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy\_imports command-line option and the PYTHON\_LAZY\_IMPORTS environment variable, supports functions such as sys.set\_lazy\_imports(), and allows lazy imports only at module scope; PEP 814 adds the built-in type frozendict , which is immutable, is not a subclass of dict, and preserves [...] 1 This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8%

> ] 1 This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% on x86-64 Linux and by 11% to 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support. 1 Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling,

> 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support. 1 Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions


## p146: source [14] Accelerating LLM Inference: Understanding and Implementing the KV Cache

**Question (kv-cache):** What is the KV cache in LLM inference, and how does it trade memory for speed?

**Sentence:** When generating a new token, the model only needs to compute the K and V tensors for *that single new token* and then append them to the existing cache .

> 1. The “Naive” Forward Pass: In a standard implementation without caching, the input x has a shape of [Batch, Sequence_Length, Embedding_Dim]. The model computes attention for the entire Sequence_Length. 2. The Cached Forward Pass: With caching, the input x usually contains only the last generated token (Sequence Length = 1). The function signature changes to accept a past_kv argument. ## The Trade-off: Speed vs. Memory [...] Speed: Generation becomes significantly faster because the matrix multiplications are smaller. VRAM: The GPU must keep the Key and Value matrices for the entire context window in active memory. As the context length grows (e.g., 128k tokens), the KV cache can consume gigabytes of VRAM, potentially causing Out-Of-Memory (OOM) errors even if the model weights fit. ## Conclusion [...] The KV Cache solves this by trading memory for compute speed. ## Get Yeonwoo Sung’s stories in your inbox Join Medium for free to get updates from this writer. Subscribe Subscribe - [x] Remember me for faster sign in Instead of recalculating the Key and Value vectors for the entire history at every step, we compute them once and store (cache) them. When generating the next token, we only need to:


## p049: source [24] Direct Preference Optimization (DPO) vs. RLHF — Klu

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** DPO: DPO is primarily an *offline* method .

> training used iterative rounds of SFT, rejection sampling, and DPO at frontier scale, and AI2's Tulu 3 recipe, one of the most complete public post-training playbooks, runs SFT, then DPO, then a final RL stage. HuggingFace's TRL library ships maintained trainers for DPO, KTO, ORPO, and GRPO, which is a reasonable proxy for which methods survived the 2024-2025 variant explosion. For reasoning capability, online RL came back. DeepSeek's GRPO (Group Relative Policy Optimization, introduced in DeepSeekMath and used to train DeepSeek-R1 ) replaces PPO's learned value network with group-relative advantage: sample several responses per prompt, score them with a verifiable reward such as a math answ

> eekMath and used to train DeepSeek-R1 ) replaces PPO's learned value network with group-relative advantage: sample several responses per prompt, score them with a verifiable reward such as a math answer check or passing unit tests, and normalize each response's reward against the group mean. This variant of reinforcement learning with verifiable rewards (RLVR) is how current reasoning models, including the DeepSeek-R1 line and Qwen3's reasoning modes, are trained. GRPO needs no reward model when rewards are checkable, but it does need online sampling, which DPO avoids. The practical rule: offline preference data and a subjective quality target favor DPO or a variant; a verifiable reward and

> rewards are checkable, but it does need online sampling, which DPO avoids. The practical rule: offline preference data and a subjective quality target favor DPO or a variant; a verifiable reward and a reasoning target favor GRPO-style RLVR. Frontier labs run both, in sequence. Known Limitations & Failure Modes of DPO DPO has real limitations that enterprise AI teams should account for during implementation. 1. Length Bias DPO has a strong tendency to prefer longer responses. Because the loss function pushes up the likelihood of the chosen response, and longer responses contain more tokens, the model can hack the objective by generating more tokens. If the preference dataset contains a bias


## p002: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** As `k1` increases, the model becomes more sensitive to higher term frequencies, allowing terms that appear many times to contribute more to the overall score .

> and cosine similarity's fixed range. Many engines now do this internally as a hybrid query type, and our hybrid search guide walks through the full pipeline including the code. 1 A document mentions your query term 100 times; another mentions it 5 times. Roughly how does BM25 (k1=1.2) treat the difference? A The first scores about 20 times higher on that term B Both contribute nearly the same, because term frequency saturates below the k1+1 ceiling C The first is penalised as spam D BM25 only counts the first occurrence 2 Your corpus is product titles, all under ten words. What should you consider doing with b? A Raise it to 1.0 to punish long titles B Lower it toward 0, because length vari

> relevant. Idea two: rare words carry the signal. In a corpus about programming, the word "the" matches everything and tells you nothing, while "pgvector" matches little and tells you everything. Inverse document frequency (IDF) weights each term by how rare it is across the corpus, so scarce terms dominate the score. Idea three: long documents get a handicap. A 10,000-word document mentions everything a few times by sheer bulk. Without correction, long documents win every query. BM25 normalises by document length relative to the corpus average, so a short focused answer can outrank an encyclopedia chapter. Everything in the formula is one of these three ideas wearing mathematical clothes. He

> at does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would contribute BM25 contribution: f(k1+1)/(f+k1) 1 1 1.00 2 2 1.38 5 5 1.77 10 10 1.96 100 100 2.17 (approaching the 2.2 ceiling) Illustrative arithmetic with k1 = 1.2 and length normalisation switched off: the contribution of one term as its count in a document grows. Raw counting would score the last row 100; BM25 caps the whole curve below k1 + 1 = 2.2. This is term-frequency saturation , and it is the single most important behaviour in the formula. The second occurrence of a term is worth a lot; the


## p134: source [12] 14 types of RAG (Retrieval-Augmented Generation) | Meilisearch

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Knowledge Graph Requirement: Although listed as a con for Self-RAG in one source, the "significant work to build the knowledge graph" is generally a prerequisite for any advanced RAG system, not an exclusive drawback of Self-RAG itself.

> nd how to build production-grade search tools for your AI agents with @meilisearch/ai-sdk and the Vercel AI SDK. Laurent Cazanove September 9, 2026 Self-RAG works by first providing an answer based on the retrieved data, then using specialized evaluation modules to check whether the answer is accurate and supported by the source material. It uses a language model to rewrite the original query, adding missing context and inferred intent from previous conversations. Self-RAG is used when questions are incomplete or there is insufficient detail to retrieve the proper documents. Pros: [...] Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as

> n connections, or business intelligence, which requires understanding market relationships. Pros: Great for complex questions requiring connecting multiple concepts Helps prevent scattered answers Can provide unexpected but relevant responses Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as good as the connections you have taught it to recognize 5. Self-RAG Self-RAG is a type of RAG that improves its search by rewriting your question before looking for answers. It behaves like a researcher who constantly questions their work. Self-RAG works by first providing an answer based on the retrieved data, then using specialized evaluation modules to

> ns are incomplete or there is insufficient detail to retrieve the proper documents. Pros: [...] Cons: Requires significant work to build the knowledge graph Slower than basic RAG systems Only as good as the connections you have taught it to recognize ## 5. Self-RAG Self-RAG is a type of RAG that improves its search by rewriting your question before looking for answers. It behaves like a researcher who constantly questions their work. [...] For example, simple RAG can handle quick and straightforward queries. But if you are working on complex research or handling messy data, you might consider something smarter, such as agentic or self-RAG. Now, let’s see the importance of RAG. ## Wh


## p129: source [10] Optimizations - Polars user guide

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** Simplify expressions: Includes constant folding and replacing expensive operations with faster alternatives .

> olumns that are needed at the scan level. 1 time Slice pushdown Only load the required slice from the scan level. Don't materialize sliced outputs (e.g. join.head(10)). 1 time Common subplan elimination Cache subtrees/file scans that are used by multiple subtrees in the query plan. 1 time Simplify expressions Various optimizations, such as constant folding and replacing expensive operations with faster alternatives. until fixed point Join ordering Estimates the branches of joins that should be executed first in order to reduce memory pressure. 1 time Type coercion Coerce types such that operations succeed and run on minimal required memory. until fixed point Cardinality estimation Estimates

> ata comes in. Here is a non-complete overview of optimizations done by polars, what they do and how often they run. [...] | Simplify expressions | Various optimizations, such as constant folding and replacing expensive operations with faster alternatives. | until fixed point | | Join ordering | Estimates the branches of joins that should be executed first in order to reduce memory pressure. | 1 time | | Type coercion | Coerce types such that operations succeed and run on minimal required memory. | until fixed point | [...] | Optimization | Explanation | runs | --- | Predicate pushdown | Applies filters as early as possible/ at scan level. | 1 time | | Projection pushdown | Select only the

> elect only the columns that are needed at the scan level. 1 time Slice pushdown Only load the required slice from the scan level. Don't materialize sliced outputs (e.g. join.head(10)). 1 time Common subplan elimination Cache subtrees/file scans that are used by multiple subtrees in the query plan. 1 time Simplify expressions Various optimizations, such as constant folding and replacing expensive operations with faster alternatives. until fixed point Join ordering Estimates the branches of joins that should be executed first in order to reduce memory pressure. 1 time Type coercion Coerce types such that operations succeed and run on minimal required memory. until fixed point Cardinality estim


## p094: source [1] LoRA and QLoRA — The Math That Made Fine-Tuning Accessible

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** While QLoRA introduces small quantization error and can be slightly slower per training step due to the dequantization process , , it typically achieves 97-99% of LoRA's quality , , , making it a highly effective and accessible method for fine-tuning large language models on limited hardware , , .

> d as democratizing fine-tuning — it moved the capability from compute clusters costing $50K+/month to hardware that a serious individual researcher can own. LoRA vs QLoRA — when to use which LoRA QLoRA Base model precision FP16/BF16 4-bit NF4 Memory reduction Reduces adapter training cost Reduces base model memory Quality Higher (no quantization error) Slightly lower (quantization introduces small error) Speed Faster training Slightly slower (dequantization overhead) Hardware requirement Still needs significant VRAM for large models Dramatically lower VRAM requirement Best for When you have the GPU memory, want best quality When GPU memory is the constraint Rule of thumb: If you have an A100

> Fine-tuning on examples of your product documentation doesn't reliably inject factual knowledge — it's more likely to produce confident-sounding hallucinations in your brand voice. For knowledge, use RAG. For style and behavior, use LoRA. QLoRA trades quality for accessibility. The quantization error is small but real. For production systems where accuracy is critical, you should validate QLoRA quality carefully against your specific task before shipping. The gap is usually small but occasionally significant. Neither replaces alignment training. LoRA and QLoRA are for task and domain adaptation. Making a model genuinely safe, calibrated, and helpful requires preference-based training methods

> ramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error. The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF. LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone. 📬 Next issue Issue #9 — The Fine-Tuning Decision Now that you understand the mechanics, we make the decision. Fine-tune vs RAG vs prompting — when each wins. SFT, DPO, RLHF, ORPO — the alignment methods. And the complete fine-tuning stack most teams actually use in production. Subscribe so you don't miss it. 💬 Your turn Have you fi


## p139: source [8] LLM Quantization Explained: GPTQ, AWQ, GGUF, and INT4/INT8 | Become a x10 Machine Learning Engineer

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** Hardware Friendliness: AWQ is noted for being "friendlier to hardware" because it avoids reordering tricks and produces a uniform memory layout (all 4-bit weights) which is efficient for GPU inference .

> time calibration pass. It's the default for many GPU-served open models and is well supported across serving stacks. Bits : usually 4 (3-bit possible, accuracy drops) Best for : GPU inference where you want maximum compression with minimal quality loss Watch out : calibration data should resemble your real traffic AWQ (Activation-aware Weight Quantization) AWQ's insight: not all weights are equally important. The ones multiplied by large activations matter most. AWQ scales those salient channels before quantizing so they keep more precision. It tends to match or beat GPTQ on instruction-tuned models and is friendlier to hardware because it avoids reordering tricks. Bits : 4 Best for : chat a

> ally important. The ones multiplied by large activations matter most. AWQ scales those salient channels before quantizing so they keep more precision. It tends to match or beat GPTQ on instruction-tuned models and is friendlier to hardware because it avoids reordering tricks. Bits: 4 Best for: chat and instruction models served on GPUs; often the best quality-per-bit on modern stacks ### GGUF (llama.cpp) [...] ### GPTQ GPTQ quantizes weights one column at a time, using approximate second-order (Hessian) information to compensate the remaining weights for the error introduced so far. The result: strong 4-bit accuracy with a one-time calibration pass. It's the default for many GPU-served

> before quantizing so they keep more precision. It tends to match or beat GPTQ on instruction-tuned models and is friendlier to hardware because it avoids reordering tricks. Bits : 4 Best for : chat and instruction models served on GPUs; often the best quality-per-bit on modern stacks GGUF (llama.cpp) GGUF is a file format plus a family of quantization schemes (Q4_K_M, Q5_K_M, Q8_0, and so on) designed for CPU and Apple Silicon inference via llama.cpp. The _K schemes use mixed precision — more bits for the parts of the network that need them. This is what powers most local, laptop, and edge LLM usage. Bits : 2–8, mix-and-match Best for : running models locally, on CPUs, or on Macs; Q4_K_M is


## p063: source [3] Lazy API - Polars user guide

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** While the lazy API is generally preferred due to its performance and memory advantages , both modes have their ideal use cases:

> Lazy API - Polars user guide Skip to content Lazy API Polars supports two modes of operation: lazy and eager. The examples so far have used the eager API, in which the query is executed immediately. In the lazy API, the query is only evaluated once it is collected . Deferring the execution to the last minute can have significant performance advantages and is why the lazy API is preferred in most cases. Let us demonstrate this with an example: Python read_csv df = pl . read_csv ( "docs/assets/data/iris.csv" ) df_small = df . filter ( pl . col ( "sepal_length" ) > 5 ) df_agg = df_small . group_by ( "species" ) . agg ( pl . col ( "sepal_width" ) . mean ()) print ( df_agg ) In this example we us

> mples so far have used the eager API, in which the query is executed immediately. In the lazy API, the query is only evaluated once it is collected. Deferring the execution to the last minute can have significant performance advantages and is why the lazy API is preferred in most cases. Let us demonstrate this with an example: `read_csv` [...] Eager API In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. ## When to use which In general, the lazy API should be preferred unless you are either interested in the inter

> ect () ? ; println! ( "{df}" ); These will significantly lower the load on memory & CPU thus allowing you to fit bigger datasets in memory and process them faster. Once the query is defined you call collect to inform Polars that you want to execute it. You can learn more about the lazy API in its dedicated chapter . Eager API In many cases the eager API is actually calling the lazy API under the hood and immediately collecting the result. This has the benefit that within the query itself optimization(s) made by the query planner can still take place. When to use which In general, the lazy API should be preferred unless you are either interested in the intermediate results or are doing explor


## p140: source [13] GGUF Quantization Explained: Q4_K_M vs Q8 | Acta

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Trade-off & Use: `Q5_K_M` is recommended when users have a little more memory available beyond what's comfortable for `Q4_K_M` .

> memory. RAM on a Mac with Apple Silicon, or VRAM on a PC with a graphics card. Leave room. The file should take up clearly less than your available memory. The conversation itself (the context) needs memory too, and long transcripts need more. Pick Q4_K_M first. If it runs comfortably and you have headroom, try Q5_K_M or Q6_K. If it doesn't fit, drop to Q3_K_M or a smaller model. Load it. In LM Studio, search and download. In Ollama, the Hugging Face guide for Ollama shows the pattern ollama run hf.co/user/repo followed by a colon and the quant name, such as :Q4_K_M. To size things up, one community model card lists a 14B model's Q4_K_M file at 9.1 GB. On a 16 GB machine that's tight but wo

> simpler schemes. IQ , as in IQ3_XXS, are newer formats aimed at very low bit counts. For reference, the Hugging Face table lists the base k-quant types at these bits per weight, as of November 2026: Q2_K 2.625, Q3_K 3.4375, Q4_K 4.5, Q5_K 5.5 and Q6_K 6.5625. Q8_0 is roughly 8. How much quality do you lose at each level? I'm not going to give you percentages, because they depend on the model, the task and how you measure. The general pattern is consistent, though: Q8_0: very close to the original. Use it if you have the memory and want to rule quantization out as a cause of problems. Q6_K and Q5_K_M: hard to tell apart from Q8 in normal use. A good choice when you have some headroom. Q4_K_M

> al. Use it if you have the memory and want to rule quantization out as a cause of problems. Q6_K and Q5_K_M: hard to tell apart from Q8 in normal use. A good choice when you have some headroom. Q4_K_M: the usual sweet spot. Noticeably smaller, and for summarizing, rewriting and Q&A over your own text, most people can't spot the difference. Q3 and below: the model gets sloppier. Details drop, instructions get ignored more often, and in my experience long documents suffer first. One rule of thumb I trust: a bigger model at Q4 usually beats a smaller model at Q8 when both files are about the same size. If a 14B Q4_K_M fits, try it before settling for an 8B Q8_0. For more on what parameter count


## p112: source [13] GGUF Quantization Explained: Q4_K_M vs Q8_0 and When Each Matters

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For an 8B model, it's about 7.7 GB .

> quality K-quant methods (K_M, K_S, K_L) use a smarter quantization scheme than naive Q4_0: they group weights into blocks and allocate higher precision to weights that matter more (typically attention layers). Q4_K_M is the community default for 4-bit inference. Memory Requirements by Model Size and Quant Model Q4_K_M Q5_K_M Q8_0 F16 7B 4.1 GB 5.0 GB 7.7 GB 14 GB 13B 7.4 GB 9.0 GB 14 GB 26 GB 34B 19 GB 23 GB 36 GB 68 GB 70B 40 GB 48 GB 75 GB 140 GB Quality Impact on Benchmarks On standard benchmarks (MMLU, HellaSwag, TruthfulQA), Q4_K_M loses 1 - 3% relative to F16 for 7B/13B models and 0.5 - 1.5% for 70B models. The larger the model, the more quantization-resistant it is - a Q4_K_M Llama 7

> 6 GB VRAM (A4000, RTX 3090): Q4\_K\_M for 13B, or Q5\_K\_M for 7B if quality matters 3. 24 GB VRAM (RTX 3090, A5000): Q4\_K\_M for 34B, or Q8\_0 for 13B 4. Apple M2/M3 36 GB unified: Q4\_K\_M for 70B or Q8\_0 for 34B 5. 2x A100 80 GB: F16 70B Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke. #gguf#quantization#llama.cpp#memory#quality [...] | Model | Q4\_K\_M | Q5\_K\_M | Q8\_0 | F16 | --- --- | 7B | 4.1 GB | 5.0 GB | 7.7 GB | 14 GB | | 13B | 7.4 GB | 9.0 GB | 14 GB | 26 GB | | 34B | 19 GB | 23 GB | 36 GB | 68 GB | | 70B | 40 GB | 48 GB | 75 GB | 140 GB | ## Quality Impact on Benchmarks [...] | Q8\_0 | 8 | 8-bit block quant | N

> \_M for 34B, or Q8\_0 for 13B 4. Apple M2/M3 36 GB unified: Q4\_K\_M for 70B or Q8\_0 for 34B 5. 2x A100 80 GB: F16 70B Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke. #gguf#quantization#llama.cpp#memory#quality [...] | Model | Q4\_K\_M | Q5\_K\_M | Q8\_0 | F16 | --- --- | 7B | 4.1 GB | 5.0 GB | 7.7 GB | 14 GB | | 13B | 7.4 GB | 9.0 GB | 14 GB | 26 GB | | 34B | 19 GB | 23 GB | 36 GB | 68 GB | | 70B | 40 GB | 48 GB | 75 GB | 140 GB | ## Quality Impact on Benchmarks [...] | Q8\_0 | 8 | 8-bit block quant | Near-perfect | 2x size of Q4, minimal quality loss | | F16 | 16 | Half precision | Reference | ~2x Q8\_0, baseline quality |


## p092: source [13] An introduction to explainable AI with Shapley values — SHAP latest documentation

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** (It is worth noting that one source states the sum equals `E[f(x)] - f(x)`, which would be the negative of the difference, but the overwhelming consensus from other sources aligns with the sum being `prediction - baseline`).

> e across a whole dataset we will exactly trace out a mean centered version of the partial dependence plot for that feature: [5]: shap . plots . scatter ( shap_values [:, "MedInc" ]) The additive nature of Shapley values  One of the fundamental properties of Shapley values is that they always sum up to the difference between the game outcome when all players are present and the game outcome when no players are present. For machine learning models this means that SHAP values of all the input features will always sum up to the difference between baseline (expected) model output and the current model output for the prediction being explained. The easiest way to see this is through a waterfall p

> ures will always sum up to the difference between baseline (expected) model output and the current model output for the prediction being explained. The easiest way to see this is through a waterfall plot that starts at our background prior expectation for a home price \(E[f(X)]\) , and then adds features one at a time until we reach the current model output \(f(x)\) : [6]: # the waterfall_plot shows how we get from shap_values.base_values to model.predict(X)[sample_ind] shap . plots . waterfall ( shap_values [ sample_ind ], max_display = 14 ) Explaining an additive regression model  The reason the partial dependence plots of linear models have such a close connection to SHAP values is becau

> ference between the game outcome when all players are present and the game outcome when no players are present. For machine learning models this means that SHAP values of all the input features will always sum up to the difference between baseline (expected) model output and the current model output for the prediction being explained. The easiest way to see this is through a waterfall plot that starts at [...] The core idea behind Shapley value based explanations of machine learning models is to use fair allocation results from cooperative game theory to allocate credit for a model’s output \(f(x)\) among its input features. In order to connect game theory with machine learning models, it is


## p066: source [7] How Do I Fine-Tune LLMs on a Budget with LoRA and QLoRA?

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For a 7B model, LoRA typically requires ~16-24 GB, whereas QLoRA can bring this down to ~4-10 GB, a reduction of 60-75% , , , .

> al terms, QLoRA can reduce memory usage by up to 75–80% compared to even LoRA alone. For example, where LoRA might need ~20 GB for a 7B model, QLoRA could bring it down to ~8–10 GB . This means even consumer-grade GPUs (like a single RTX 4090 with 24 GB VRAM) can fine-tune models as large as 13B or more , which was previously thought to be impossible without multi-GPU setups. The beauty is that QLoRA typically has minimal impact on final model quality . The QLoRA research found they could achieve near state-of-the-art results on several tasks using 4-bit fine-tuning. The quantization is primarily on the forward pass for memory savings, and since gradients are accumulated in higher precision,

> antized model + LoRA adapters. At inference time, you can keep the model in 4-bit mode to save memory and compute, and apply the LoRA adjustments to get the adapted behavior. The impact on resource requirements is enormous. Let’s consider a real example: The creators of QLoRA demonstrated fine-tuning a 65B parameter model on a single 48 GB GPU . Normally, 65B in FP16 would be impossible on that GPU (would require hundreds of GB). But QLoRA made it feasible by slashing memory needs. In more general terms, QLoRA can reduce memory usage by up to 75–80% compared to even LoRA alone. For example, where LoRA might need ~20 GB for a 7B model, QLoRA could bring it down to ~8–10 GB . This means even c

> ample: The creators of QLoRA demonstrated fine-tuning a 65B parameter model on a single 48 GB GPU . Normally, 65B in FP16 would be impossible on that GPU (would require hundreds of GB). But QLoRA made it feasible by slashing memory needs. In more general terms, QLoRA can reduce memory usage by up to 75–80% compared to even LoRA alone. For example, where LoRA might need ~20 GB for a 7B model, QLoRA could bring it down to [...] This isn’t an exaggeration: by cutting memory requirements by 5-10x or more, LoRA and QLoRA let you use commodity GPUs and short training times to get results that were once reserved for well-funded labs. Many community fine-tunes of popular models (like various chatbot


## p010: source [14] GGUF Optimization: A Technical Deep Dive (Part 1 of 2)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It strikes a balance between quality and size, offering very high quality that is often indistinguishable from FP16 on many tasks, making it a "sweet spot" for many users .

> ## Quick Selection Guide Lost in the options? Here’s the decision tree: “I have plenty of VRAM/RAM” → Q8_0 or Q6_K (near-lossless) “Best balance of quality and size” → Q4_K_M (the safe default) “Need to fit a larger model than my VRAM allows” → Q4_K_S or IQ4_XS “CPU inference, maximum speed” → Q4_0 (legacy, but fastest) “Extreme compression for edge deployment” → IQ3_M or IQ2_M (with importance matrix!) “Quality is paramount, size secondary” → Q5_K_M or Q6_K [...] Type-1 (Scale + Minimum):`weight = scale × q + minimum` Handles asymmetric distributions better. Used by Q4_1, Q5_1, and K-Quants. ## The Three Quantization Families GGUF organizes quantization types into three distinct families, each with different trade-offs: ### Legacy Quants (Q4_0, Q4_1, Q5_0, Q5_1, Q8_0) The original llama.cpp quantization methods. Simple structure: one scale (and optionally one minimum) per 32-weight block. [...] For most users, the progression is: Q4_K_M → Q5_K_M → Q8_0 as you get more memory. ## What’s Next The quantization landscape continues evolving. Active areas of development include:


## p058: source [15] [2310.11511] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** This fixed approach can lead to the inclusion of irrelevant or misleading information, or conversely, a lack of necessary information when initial retrieval is insufficient , .

> nd Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new f

> fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse tas

> set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are


## p135: source [12] The 6 Pillars of the AWS Well-Architected Framework

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** What it Covers: Selecting the right resource types and sizes, scaling with demand, caching data, and optimizing for edge locations.

> The framework is organized around six pillars: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, and Sustainability. These pillars encompass all critical aspects of designing and maintaining cloud architectures. Whether you are deploying a single application or running a complex network of systems, the principles outlined in the framework serve as a blueprint for ensuring that workloads are resilient, secure, performant, and cost-effective. [...] Engineering Hospitality & Tourism Business Strategy Change Management Organizational Culture Design Innovation Event Planning Training & Development [...] By prioritizing reliability, organizations can ensure that their systems meet business continuity requirements even in the face of unexpected disruptions. ### 4. Performance Efficiency Performance efficiency focuses on using computing resources effectively to meet demand while maintaining optimal performance levels. This pillar encourages the adoption of the latest technologies and practices to keep systems responsive. Core principles include:


## p148: source [24] Lazy execution with Polars - Advanced Python: Top Tools for Data Science and Engineering Video Tutorial | LinkedIn Learning, formerly Lynda.com

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** By avoiding immediate materialization of intermediate results, it can process datasets that are larger than available RAM, a crucial benefit for large-scale data .

> fers defers execution of the query until a collection operation happens. And we'll learn about that in a few moments. There are several benefits of using the lazy API. First, the lazy API allows Polars to apply optimizations to the entire query before it executes. And this allows you to work on datasets that are much larger than the available memory you have on your machine, since the entire dataset doesn't need to be loaded and processed. In addition, Polars can check the schema for the query and catch any potential problems before the query executes. So, when should you use each approach? In general, the… Download courses and learn on the go Watch courses on your mobile device without an i

> r] One of the key features that sets Polars apart from other libraries is the ability to work in what's called lazy mode. So Polars has two modes of operation: eager and lazy. Up until now, we've been using the eager mode, which processes the dataframe immediately as each line of code is executed. And that's the same way that Pandas works. The lazy mode that Polars offers defers execution of the query until a collection operation happens. And we'll learn about that in a few moments. [...] in a few moments. There are several benefits of using the lazy API. First, the lazy API allows Polars to apply optimizations to the entire query before it executes. And this allows you to work on datasets t

> s works. The lazy mode that Polars offers defers execution of the query until a collection operation happens. And we'll learn about that in a few moments. [...] in a few moments. There are several benefits of using the lazy API. First, the lazy API allows Polars to apply optimizations to the entire query before it executes. And this allows you to work on datasets that are much larger than the available memory you have on your machine, since the entire dataset doesn't need to be loaded and processed. In addition, Polars can check the schema for the query and catch any potential problems before the query executes. So, when should you use each approach? [...] use each approach? In general, the…


## p059: source [8] Practical guide to SHAP analysis: Explaining supervised machine learning model predictions in drug development

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** Interpretability in Prediction Units: A practical advantage is that SHAP values are expressed in the same units as the model's predictions, making them more intuitive to understand, especially for regression problems .

> e observations, but rather how the features contribute to the models' predictions for the observations. Especially in the presence of model bias or in case of overfitting, this difference is important and should always be considered when interpreting [...] An advantage of this measurement for determining feature importance is that the SHAP values are expressed in the same units as the model predictions making them more intuitive. For example, in our regression example, the average impact of the variable age on the predictions of the model is 5.86 mm Hg. To illustrate this point, we refer to Formula 2, where we see that if the prediction is a blood pressure (e.g., mm Hg), all SHAP values will

> e to the models' predictions for the observations. Especially in the presence of model bias or in case of overfitting, this difference is important and should always be considered when interpreting [...] An advantage of this measurement for determining feature importance is that the SHAP values are expressed in the same units as the model predictions making them more intuitive. For example, in our regression example, the average impact of the variable age on the predictions of the model is 5.86 mm Hg. To illustrate this point, we refer to Formula 2, where we see that if the prediction is a blood pressure (e.g., mm Hg), all SHAP values will also have the same units, mm Hg. This contrasts with

> all plot for an example subject. Bar plot The bar plot, a global explanation method, displays the mean absolute SHAP value for each feature across all predictions, serving as a measure of feature importance. It quantifies, on average, the magnitude of each feature's contribution to the model prediction; thus, it provides a ranking of features. An advantage of this measurement for determining feature importance is that the SHAP values are expressed in the same units as the model predictions making them more intuitive. For example, in our regression example, the average impact of the variable age on the predictions of the model is 5.86 mm Hg. To illustrate this point, we refer to Formula 2 , w


## p145: source [23] PEP 779: Criteria for supported status for free-threaded Python - PEPs - Discussions on Python.org

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** Major libraries like NumPy are supported, but extensive work is ongoing across the ecosystem to update packages, improve thread safety, and provide documentation , , .

> ks: Python: Python experimental support for free threading — Python 3.13.2 documentation C API: C API Extension Support for Free Threading — Python 3.13.2 documentation 4 Likes jamestwebber (James Webber) March 13, 2025, 3:27pm 6 That documentation isn’t very confidence-inducing, though. The free-threaded build “ aims to provide similar thread-safety” (emphasis mine) and this is “not a guarantee of current or future behavior”. I don’t know if it’s possible to authoritatively state “pure Python packages should always work in free-threaded Python” but making such a statement is one way to entice counter-examples to make themselves known. And I think that statement should be true to achieve sup

> iting tests that really hammer the free-threading aspect. And they don’t all have Sam-level experts in finding and fixing such bugs. Oh yes, that’s definitely the bulk of the work in extension modules. It’s not always easy, especially if you have complicated shared state. But for most of it, the fixes are relatively easy. It doesn’t require a Sam-level expert. I know, because I fixed some myself – but also, we have documentation, and a bunch of people fixing things in a whole bunch of projects, all the way to producing free-threaded wheels in some pretty complicated packages, like numpy. It’s definitely some work, but it’s at least somewhat of a paved path now. Also, the existence of free-th

> ee-threading status tracking. Large and complex things like numpy, scipy and cython are pretty much working today. [...] It’s the “serious use” part that we are not quite there yet today on. It’s only in the last couple months that some popular 3rd party libraries got free-threaded support. It’s kind of similar to the 2-to-3 transition in that you can’t actually benefit from free-threading until all the modules you import support it. So that takes some time. It will take longer if extension authors think we are not serious about supporting the free-threaded build. [...] I believe this is very premature. Aside from a handful of hand-curated packages where highly capable people contributed tha
