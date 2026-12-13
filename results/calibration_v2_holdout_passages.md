# Calibration v2 holdout: passages for labelling

160 pairs drawn with `referee calibrate sample --round v2 --exclude ... --distinct` (seed 20261206): 100, then 60 more with `--append` because the first 100 held 18 not_supported (the plan's cap is 160). For each pair: the question, the sentence and the exact passages the referee will see. Labelled by Claude before any referee has seen these pairs.

**Rule (agreed 2026-11-29):** judge only against the passages of this one source, not against what you know is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A sentence whose main point isn't in this source (including remarks about what other sources say) is `not_supported`. Quoted phrases (F7, 2026-12-06): a quoted phrase must appear in the source, allowing case, punctuation and singular or plural. `unclear` only when you can't tell.


## v001: source [8] GGUF Quantization Explained: Q4_K_M vs Q8_0 vs F16 (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It's a high-fidelity option suitable for tasks where even minor errors are unacceptable, such as strict JSON extraction or complex multi-step reasoning .

> ull precision — rarely needed locally
(8B SIZE = Llama 3.1 8B download on Ollama; BITS = llama.cpp's measurement;
 QUALITY = our band for llama.cpp's perplexity figures; USE WHEN = our suggestion) [...] Only once the model size is settled and VRAM is still left over. By perplexity Q8\_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4\_K\_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8\_0 on a smaller model or Q4\_K\_M on

> l precision — rarely needed locally
(8B SIZE = Llama 3.1 8B download on Ollama; BITS = llama.cpp's measurement;
 QUALITY = our band for llama.cpp's perplexity figures; USE WHEN = our suggestion) [...] Only once the model size is settled and VRAM is still left over. By perplexity Q8\_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4\_K\_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8\_0 on a smaller model or Q4\_K\_M on a

> M on 14B (slow) └── 64GB RAM → Q4_K_M on 32B–70B (very slow) THEN: What is your primary use case? (our suggestions, not benchmark results) │ ├── General chat / assistants → Q4_K_M ├── Code generation → Q5_K_M or Q6_K (one wrong token breaks a build) ├── Mathematical reasoning → Q5_K_M or higher (one slip changes the answer) ├── RAG / document Q&A → Q4_K_M (the retrieved text carries the facts) ├── Creative writing → Q4_K_M (many continuations are acceptable) ├── Structured extraction (JSON) → Q6_K or Q8_0 (one wrong token breaks the parse) ├── SQL generation / agent tool calls → Q5_K_M (names and syntax must be exact) ├── Long multi-turn reasoning → Q6_K (an early slip carries through the ch

> ing quality? Probably less than it affects code, maths and structured output, but that is reasoning, not a measurement. Quantization adds small rounding errors to the model’s next-token probabilities. In open-ended prose many continuations are acceptable, so a small shift may only swap one acceptable word for another. Where the output must be exact, the same shift can produce a wrong function name, an arithmetic slip or a broken JSON bracket. llama.cpp’s perplexity list puts Q4_K_M’s loss on Llama 3 8B at +0.175, but a single perplexity score does not test writing or code separately. If you mostly generate code and have spare VRAM, we would spend it on Q5_K_M or higher. Can I run quantized m

> Q4_K_M unless your runtime lacks K-quant support. Is Q8_0 worth the extra VRAM over Q4_K_M? Only once the model size is settled and VRAM is still left over. By perplexity Q8_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4_K_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8_0 on a smaller model or Q4_K_M on a larger one, the larger model is usually the better buy. In llama.cpp’s original K-quant tests, LLaMA 13B at Q4_K_M

> Q4, not between Q4 and Q8. TurboQuant (Google Research, ICLR 2026) compresses the KV cache, not the weights, so it would stack with GGUF quantization. No GGUF runtime ships it. llama.cpp closed its implementation PR unmerged on 2 June 2026, and there are no TurboQuant GGUF files or Ollama tags. The shipping option is a q8_0 KV cache, which roughly halves cache memory. Quick Answer Use Q4_K_M unless you have a reason not to. It is llama.cpp’s medium 4-bit K-quant mix at about 4.9 bits per weight, so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8_0. If VRAM is left over after the model and its KV cache fit, s

> Use Q4\_K\_M unless you have a reason not to. It is llama.cpp’s medium 4-bit K-quant mix at about 4.9 bits per weight, so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8\_0. If VRAM is left over after the model and its KV cache fit, spend it on Q5\_K\_M, Q6\_K or Q8\_0, or on a larger model; each step up costs memory and buys a smaller quality gain than the last. Avoid Q2\_K and the IQ1/IQ2 types unless nothing [...] Q6_K 6.6 6.6 GB Near-lossless Precision-sensitive tasks
Q8_0 8.5 8.5 GB Near-lossless Plenty of VRAM for the model size
F16 16.0 16 GB Reference Full precision — rarely needed locally
(8B SIZE = Llama 3.1 8B download on Ollama; BITS = llama.cpp's measurement;
 QUALITY = our band for llama.cpp's perplexity figures; USE WHEN = our suggestion) [...] Only once the model size is settled and VRAM is still left over. By perplexity Q8\_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4\_K\_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8\_0 on a smaller model or Q4\_K\_M on a


## v002: source [9] What is BM25? The Ranking Formula Behind Search Engines

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** This ensures that a shorter, more focused document can still outrank a longer one that mentions the term many times but is less focused on it .

> ## JavaScript in Plain English. One of the most popular and powerful algorithms used to rank documents based on a query is **BM25 (Best Matching 25)**. BM25 is a **ranking function** that scores how well a document matches a search query. It builds on **TF-IDF** (Term Frequency–Inverse Document Frequency) and improves it by normalizing term frequency and accounting for document length. > _A term is more important if it appears frequently in a document but rarely in the overall corpus. *   **f(q, D)**: frequency of term q in document D. *   **|D|**: length of the document D (number of terms). *   **avgdl:** average document length in the entire collection. *   **IDF(q):** inverse document frequency of the term q. *   Controls how much the **length of the document** affects the score. Length int // Total number of words in the document. // - Compute document frequency (df) for the query term. df := 0 // Number of documents containing the query term.


## v003: source [3] A Critique of the CAP Theorem

**Question (cap-theorem):** What does the CAP theorem say about distributed data stores?

**Sentence:** Although there is some truth in the interpretation that eventually consistent databases have better availability properties than strongly consistent databases, more careful reasoning is required , , [1509.05393].

> ted impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which anal

> The CAP Theorem is a frequently cited impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-

> ibuted databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and amb
...
ted impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool fo

> (or arXiv:1509.05393v2 [cs.DC] for this version) https://doi.org/10.48550/arXiv.1509.05393 Focus to learn more arXiv-issued DOI via DataCite Submission history From: Martin Kleppmann [ view email ] 

The CAP Theorem is a frequently cited impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we 

> ility properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which anal
...
s required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which analyzes the sensitivity of operation latency to network delay, and which may help practitioners reason about the trade-offs between consistency guarantees and tolerance o

> s required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which analyzes the sensitivity of operation latency to network delay, and which may help practitioners reason about the trade-offs between consistency guarantees and tolerance of network faults. Subjects: Distributed, Parallel, and Cluster Computing (cs.DC) ; Databases (cs.DB) Cite as: arXiv:1509.05393 [cs.DC] (or arXiv:1509.05393v2 [cs.DC] for this version) https://doi.org/10.48550/arXiv.1509.05393 Focus to learn more arXiv-issued DOI via DataCite Submission history From: Martin Kleppmann [ view email ] 


## v004: source [4] What is RoPE (Rotary Position Embedding)? The Math Behind It

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** RoPE provides an inherent relative-position structure to the query-key interaction .

> oduces no additional learned parameters, unlike learned positional embeddings. RoPE is the standard in modern LLMs. LLaMA, Mistral, Qwen, DeepSeek, and Gemma all use it. RoPE makes long-context extension possible. Techniques like YaRN and Position Interpolation rely on RoPE's structure. This is how RoPE gives modern Large Language Models a clean, scalable, and elegant way to understand position. Frequently Asked Questions Is RoPE applied to the Value vector too? No. RoPE is applied only to the Query and Key vectors, and the Value vector is left untouched. The relative-position property comes from the Q · K dot product. The Value vector is just the content being weighted by the attention scor

> ), ... as shown above. In real-world implementations like LLaMA and Mistral, the splitting is done as (q_i, q_(i + d/2)) - the first half of the vector paired with the second half. Both schemes are mathematically equivalent. They are just a permutation of dimensions, so the explanation here applies to either. Note: RoPE is applied only to the Query and Key vectors. The Value vector V is left untouched. This is because the relative-position property we want comes from the Q · K dot product. The V vector is just the content being weighted by attention scores, so it does not need any position information. To learn positional encodings, Q/K/V matrices, and the Transformer architecture in depth, 

> elates to "mat". Now, what if we used absolute positions instead? The model would have to separately learn: How (cat at pos 2) relates to (mat at pos 6) How (cat at pos 3) relates to (mat at pos 7) How (cat at pos 100) relates to (mat at pos 104) And so on, for every possible pair That is wasteful. All of these are the same relationship - "two specific words, 4 positions apart". RoPE lets the model learn this once, and reuse it everywhere. Going back to our clock analogy, when we look at two clock hands, we do not need to know what time each one shows individually. We only care about the angle between them. RoPE gives the model the same view of position. Note: This relative-position property

> ck hands, we do not need to know what time each one shows individually. We only care about the angle between them. RoPE gives the model the same view of position. Note: This relative-position property comes out of the math automatically. We did not design the model to learn relative positions. The rotation operation gives it to us for free. Stay updated: Subscribe to our newsletter to get our latest AI and Machine Learning blogs straight to your inbox. A Small Numeric Example Let's put this into perspective with a small example. Suppose we have a 2D Query vector Q = [1, 0] for the token at position m = 1 . Let θ = π / 4 (45 degrees). The rotation matrix at position 1 is: R_1 = | cos(π/4) -si

> s(π/2) -sin(π/2) | | 0 -1 | | | = | | | sin(π/2) cos(π/2) | | 1 0 | The rotated Key is: R_2 * K = | 0 -1 | | 1 | | 0 | | | * | | = | | | 1 0 | | 0 | | 1 | The attention score is the dot product: score = (R_1 * Q) · (R_2 * K) = 0.707 * 0 + 0.707 * 1 = 0.707 So, the score for two tokens at a relative distance of 1 is 0.707 . Now, let's verify the relative-position property. Let's pick a different pair with the same relative distance: m = 2, n = 3 . The rotated Query at position 2 uses the same R_2 matrix from before: R_2 * Q = | 0 -1 | | 1 | | 0 | | | * | | = | | | 1 0 | | 0 | | 1 | The rotated Key at position 3 uses angle 3 * π/4 : R_3 * K = | cos(3π/4) -sin(3π/4) | | 1 | | -0.707 | | | * | |

> ues. Methods like YaRN , Position Interpolation , and NTK-aware scaling all extend RoPE so that a model trained on, say, 4K tokens can be used on 32K or 128K tokens at inference time. None of this would be possible if we were still using learned positional embeddings. Quick Summary Let's recap what we have decoded: A Transformer reads all tokens in parallel. It does not naturally know the order of words, so we must inject position information. Older methods add a position vector to the token embedding. Sinusoidal encoding and learned embeddings lack built-in relative-distance structure and struggle with longer sequences. RoPE rotates the Q and K vectors instead of adding to them. The rotatio

> The high-dimensional vector is split into pairs. Each pair is rotated by its own frequency.
 The dot product of two rotated vectors depends only on relative position. This gives us relative position information for free.
 No learned parameters. RoPE itself introduces no additional learned parameters, unlike learned positional embeddings.
 RoPE is the standard in modern LLMs. LLaMA, Mistral, Qwen, DeepSeek, and Gemma all use it. [...] A Transformer reads all the tokens in a sentence at the same time. It does not know which word came first and which came last. So, we have to give it position information separately. RoPE is a clever way to do that. Instead of adding a position vector, RoPE rotates the Query and Key vectors based on their position. After the rotation, the dot product between any two tokens automatically reflects the relative distance between them.

In simple words: [...] A Transformer reads all tokens in parallel. It does not naturally know the order of words, so we must inject position information.
 Older methods add a position vector to the token embedding. Sinusoidal encoding and learned embeddings lack built-in relative-distance structure and struggle with longer sequences.
 RoPE rotates the Q and K vectors instead of adding to them. The rotation angle depends on the token's position.


## v005: source [19] Python: What's Coming in 2026 - The New Stack

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** This feature, specified in PEP 810 , aims to significantly improve program startup times , , .

> Dec 10th 2025 11:00am, by   Loraine Lawson

2026-01-11 06:00:06

Python: What's Coming in 2026

Python   /   Tech Culture

# Python: What’s Coming in 2026

Transformative shifts for Python might include the official support for free-threading, the introduction of lazy imports and more.

Jan 11th, 2026 6:00am by   David Cassel

Featued image for: Python: What’s Coming in 2026 [...] If 2025 was “the year of type checking and language server protocols” for Python, will 2026 be the year of the type server protocol? “Transformative” developments like free threading were said to be coming to Python in 2026, along with performance-improving “lazy” imports for Python modules. We’ll (hopefully) also be seeing improved Python agent frameworks.

But 2026 could even see a change in change itself — in the ways that Python changes are proposed. [...] 2026 will see a focus on community adoption, said Wouters, “getting third-party packages to update their extension modules for the new APIs” and “supporting free-threading in a good way.” But for Python code, “it turns out there’s very few changes that need to be made for things to work well under free-threading.”


## v006: source [3] What is PEP 703?

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** This means C extensions must be rebuilt to support free-threading, and wheels are published under a separate ABI tag with a `t` suffix , .

> cil acceptance notice on discuss.python.org Acceptance rationale and phased rollout plan Docs The official Python free-threading HOWTO Covers porting C extensions and using threads without the GIL Docs PEP 779: Criteria for supported status for free-threaded Python Defines the bar for promoting free-threaded to supported Get the monthly update Last updated on August 29, 2026 Please submit corrections and feedback... Send

## How PEP 703 removes the GIL, the free-threaded build is not ABI-compatible with the standard build. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a `t` suffix.

The free-threaded build is a separate artifact. A standard CPython 

>  intent to accept in July 2023 and formally accepted the PEP on 24 October 2023 with a phased rollout: experimental in 3.13, officially supported under PEP 779: Criteria for supported status for free-threaded Python in 3.14, with any default-build switch deferred for years. How PEP 703 removes the GIL CPython gains a build flag, --disable-gil , that compiles an interpreter without the GIL. Because removing the lock changes the Python object header (to support biased reference counting), the free-threaded build is not ABI-compatible with the standard build. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a t suffix. The free-threaded build is a separat

> -threaded build is not ABI-compatible with the standard build. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a t suffix. The free-threaded build is a separate artifact. A standard CPython install keeps the GIL. A free-threaded install removes it. Both can coexist on the same machine; uv and other version managers install them side by side. Why remove the GIL The GIL serializes Python bytecode across threads, so threaded CPU-bound Python code does not scale with cores. Existing workarounds, especially multiprocessing and GIL-releasing C extensions, add process overhead or runtime complexity without helping CPU-bound pure-Python code. Removing the GIL

> ble with the standard build. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a `t` suffix.

The free-threaded build is a separate artifact. A standard CPython install keeps the GIL. A free-threaded install removes it. Both can coexist on the same machine; uv and other version managers install them side by side. [...] PEP 703: Making the Global Interpreter Lock Optional in CPython is the proposal that makes a no-GIL CPython build real. It adds a build configuration that removes the Global Interpreter Lock (GIL), the mutex that lets only one thread execute Python bytecode at a time, producing the free-threaded Python interpreter. [...] Single-threaded s

> threaded CPython runs roughly 10-15% slower on single-threaded workloads than the GIL build, because reference counting and other per-object operations need thread-safe variants. C extension coverage. Each C extension has to declare free-threaded support and ship a wheel under the t ABI tag. Coverage across PyPI is uneven. Scientific packages ship free-threaded wheels on recent versions; niche or unmaintained packages often do not, and uv falls back to building from source in their absence. Latent thread-safety bugs. The GIL hid many data races behind implicit bytecode-level atomicity. Pure-Python code that looked correct under the GIL may need explicit locks or atomics to be correct without

> ale with cores. Existing workarounds, especially multiprocessing and GIL-releasing C extensions, add process overhead or runtime complexity without helping CPU-bound pure-Python code. Removing the GIL lets threaded Python code run in parallel on multiple cores without leaving the Python runtime. Use free-threaded Python today Python 3.13 shipped the free-threaded build as experimental. Python 3.14 moved it to officially supported under the criteria set by PEP 779. The default Python build still ships with the GIL on every supported version; the free-threaded build is an opt-in variant. To install and run the free-threaded build with uv, see Try Free-Threaded Python with uv or How to use free

> ## How PEP 703 removes the GIL, the free-threaded build is not ABI-compatible with the standard build. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a `t` suffix.

The free-threaded build is a separate artifact. A standard CPython install keeps the GIL. A free-threaded install removes it. Both can coexist on the same machine; uv and other version managers install them side by side. [...] PEP 703: Making the Global Interpreter Lock Optional in CPython is the proposal that makes a no-GIL CPython build real. It adds a build configuration that removes the Global Interpreter Lock (GIL), the mutex that lets only one thread execute Python bytecode at a time, producing the free-threaded Python interpreter. [...] Single-threaded slowdown. Free-threaded CPython runs roughly 10-15% slower on single-threaded workloads than the GIL build, because reference counting and other per-object operations need thread-safe variants.


## v007: source [23] Direct Preference Optimization (DPO): a lightweight counterpart to RLHF

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** Critically, the quality and potential biases of this reward model directly impact the final policy .

> ecting actions that are expected to lead to higher rewards or preferences according to the RM. The process of collecting feedback, training the reward model, and updating the policy is repeated iteratively. With each iteration, the agent's policy becomes more aligned with human preferences, leading to improved performance and higher cumulative rewards over time. DPO Pipeline When applying DPO, the reward model is no longer required. Before fine-tuning with DPO, the model also goes through the SFT phase. After that, a preference dataset is collected. Tolokа сan help you gather high-quality datasets both for SFT as well as for DPO. If you want to know more, talk to us . DPO treats the policy o

> T phase. After that, a preference dataset is collected. Tolokа сan help you gather high-quality datasets both for SFT as well as for DPO. If you want to know more, talk to us . DPO treats the policy optimization task as a binary classification problem, employing a binary cross-entropy objective. In other words, it chooses the best of two answers based on the preference data, thereby directly updating the model's policy for improving its results. In the fine-tuning process, the frozen version of the LMM compares its responses with the responses given by its updating version. The updating version of the LLM, meanwhile, is guided by preference data to enhance itself. The correlations that are o

>  However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; Efficiency . DPO is computationally efficient compared to RLHF methods. Since it does not require training an RM or sampling from the language model during optimization, DPO can achieve faster convergence and lower computational overhead; Bias mitigation . DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating 

> e studies Research Our expert network Blog Events Partner with us Become a data partner Become an expert Social LinkedIn X YouTube Company About Us Newsroom Security & privacy Responsible AI Contact Careers Brand Guidelines

Stability. The RLHF approach heavily relies on the accuracy of the trained RM. However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according t

>  to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according to the results of several experiments, it can align the LLM just as effectively as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.

## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into

>  as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.

## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into the optimization, DPO ensures that the models learn to prioritize outcomes that are desirable to humans. This approach reduces the risk of unintended biases in the model's behavior by aligning it more closely with human values and preferences.

## DPO Implementation Challenges

> Stability. The RLHF approach heavily relies on the accuracy of the trained RM. However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according to the results of several experiments, it can align the LLM just as effectively as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.

## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into the optimization, DPO ensures that the models learn to prioritize outcomes that are desirable to humans. This approach reduces the risk of unintended biases in the model's behavior by aligning it more closely with human values and preferences.

## DPO Implementation Challenges


## v008: source [3] Self-RAG explained: how self-reflective retrieval boosts AI outputs | Meilisearch

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** It focuses on not moving to final generation unless the context is "deemed healthy" .

> the following problems: Hallucination in LLM outputs: Standard RAG systems still generate answers when retrieved documents are weak or incomplete. Self-RAG addresses this by retriggering retrieval when grounding is insufficient. Irrelevant or low-quality retrievals: Traditional RAG often overlooks quality, not by choice, but because the retrieved context is not enough. Self-RAG doesn’t move to the final generation unless the context is deemed healthy. Lack of self-evaluation: Many RAG systems generate answers without checking accuracy or citation quality. Self-RAG, by contrast, introduces explicit self-critique and self-evaluation mechanisms. Weak handling of complex queries: Long-form or mu

> hen retrieved documents are weak or incomplete. Self-RAG addresses this by retriggering retrieval when grounding is insufficient.
 Irrelevant or low-quality retrievals: Traditional RAG often overlooks quality, not by choice, but because the retrieved context is not enough. Self-RAG doesn’t move to the final generation unless the context is deemed healthy. [...] Keep these limitations in mind when you next want to balance accuracy gains against performance, complexity, and computational cost.

## How is self-RAG different from RAG?

Standard RAG is basically an end-to-end one-pass pipeline. It performs a single retrieval step and generates an answer immediately.

Self-RAG is the opposite. It 

> Irrelevant or low-quality retrievals: Traditional RAG often overlooks quality, not by choice, but because the retrieved context is not enough. Self-RAG doesn’t move to the final generation unless the context is deemed healthy. [...] Keep these limitations in mind when you next want to balance accuracy gains against performance, complexity, and computational cost.

## How is self-RAG different from RAG?

Standard RAG is basically an end-to-end one-pass pipeline. It performs a single retrieval step and generates an answer immediately.

Self-RAG is the opposite. It evaluates its own generations and checks whether the retrieved documents are sufficient. If not, it decides when to retrieve again.

> le retrieval step and generates an answer immediately. Self-RAG is the opposite. It evaluates its own generations and checks whether the retrieved documents are sufficient. If not, it decides when to retrieve again. In standard RAG, retrieval is fixed, and errors in context often lead directly to hallucinations or weak grounding. Self-RAG introduces iterative retrieval, enabling the system to refine context on demand. How is self-RAG different from agentic RAG? Self-RAG focuses on introspection and iterative retrieval. The response is generated only when the system is satisfied with the factual accuracy and relevancy of the retrieved documents. Agentic RAG is completely different. It delegat

> ng @ Meilisearch · @ mayya_shin · LinkedIn March 31, 2026 · 9 min read Share the article Share the article Self-reflective retrieval-augmented generation (self-RAG) introduces self-reflection into large language models (LLMs) so they can evaluate their outputs and decide how to act on them, such as by retrieving additional context or improving factual accuracy. This is your complete guide on self-RAG and what it entails. We will cover: What self-RAG is and how it is a step-up from standard RAG. How the internal workings of self-RAG use special tokens, such as retrieval, reflection, and critique tokens. What specific problems self-RAG solves. The main benefits of self-RAG, especially in quest

> How the internal workings of self-RAG use special tokens, such as retrieval, reflection, and critique tokens. What specific problems self-RAG solves. The main benefits of self-RAG, especially in question-answering, fact verification, and generation quality. Limitations of self-RAG, including but not limited to cost, complexity, optimization, and efficiency. The proper way to implement self-RAG, through embeddings, APIs, and other RAG tools like LangChain and Hugging Face. Where Meilisearch fits as a high-performance retrieval engine in self-RAG systems. Let’s start by defining self-RAG. What is self-RAG? Self-RAG is an evolution of retrieval-augmented generation (RAG) that enables models to 

> In standard RAG, retrieval is fixed, and errors in context often lead directly to hallucinations or weak grounding.

Self-RAG introduces iterative retrieval, enabling the system to refine context on demand.

## How is self-RAG different from agentic RAG?

Self-RAG focuses on introspection and iterative retrieval. The response is generated only when the system is satisfied with the factual accuracy and relevancy of the retrieved documents.

Agentic RAG is completely different. [...] Hallucination in LLM outputs: Standard RAG systems still generate answers when retrieved documents are weak or incomplete. Self-RAG addresses this by retriggering retrieval when grounding is insufficient.
 Irrelevant or low-quality retrievals: Traditional RAG often overlooks quality, not by choice, but because the retrieved context is not enough. Self-RAG doesn’t move to the final generation unless the context is deemed healthy. [...] Keep these limitations in mind when you next want to balance accuracy gains against performance, complexity, and computational cost.

## How is self-RAG different from RAG?

Standard RAG is basically an end-to-end one-pass pipeline. It performs a single retrieval step and generates an answer immediately.

Self-RAG is the opposite. It evaluates its own generations and checks whether the retrieved documents are sufficient. If not, it decides when to retrieve again.


## v009: source [13] polars_lazy - Rust

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** API Subset: The lazy API in Polars supports a subset of the eager API .

> polars_lazy - Rust Skip to main content Crate polars_lazy Crate polars_ lazy Copy item path Source Expand description Lazy API of Polars The lazy API of Polars supports a subset of the eager API. Apart from the distributed compute, it is very similar to Apache Spark . You write queries in a domain specific language. These queries translate to a logical plan, which represent your query steps. Before execution this logical plan is optimized and may change the order of operations if this will increase performance. Or implicit type casts may be added such that execution of the query won’t lead to a type error (if it can be resolved). § Lazy DSL The lazy API of polars replaces the eager DataFrame

> se operations are not executed until we call `collect`. This allows polars to optimize/reorder the query which may lead to faster queries or fewer type errors. [...] The lazy API of Polars supports a subset of the eager API. Apart from the distributed compute, it is very similar to Apache Spark. You write queries in a domain specific language. These queries translate to a logical plan, which represent your query steps. Before execution this logical plan is optimized and may change the order of operations if this will increase performance. Or implicit type casts may be added such that execution of the query won’t lead to a type error (if it can be resolved). [...] In the query below we do a l

> zy() .group_by([col( "b" )]) .agg( vec! [col( "*" ).first()] ) } Modules § dsl Domain specific language for the Lazy API. frame Lazy variant of a DataFrame . prelude Macros § fallible Helper to delay a failing method until the query plan is collected

## §Lazy DSL

The lazy API of polars replaces the eager `DataFrame` with the `LazyFrame`, through which the lazy API is exposed. The `LazyFrame` represents a logical execution plan: a sequence of operations to perform on a concrete data source. These operations are not executed until we call `collect`. This allows polars to optimize/reorder the query which may lead to faster queries or fewer type errors. [...] The lazy API of Polars supports a 

> ase performance. Or implicit type casts may be added such that execution of the query won’t lead to a type error (if it can be resolved). § Lazy DSL The lazy API of polars replaces the eager DataFrame with the LazyFrame , through which the lazy API is exposed. The LazyFrame represents a logical execution plan: a sequence of operations to perform on a concrete data source. These operations are not executed until we call collect . This allows polars to optimize/reorder the query which may lead to faster queries or fewer type errors. In general, a LazyFrame requires a concrete data source — a DataFrame , a file on disk, etc. — which polars-lazy then applies the user-specified sequence of operat

> ), col( "rain" ).quantile(lit( 0.5 ), QuantileMethod::Nearest).alias( "median_rain" ), ]) .sort([ "date" ], Default::default()) .collect() } § Calling any function Below we lazily call a custom closure of type Series => Result<Series> . Because the closure changes the type/variant of the Series we also define the return type. This is important because due to the laziness the types should be known beforehand. Note that by applying these custom functions you have access to the whole eager API of the Series/ChunkedArrays. #[macro_use] extern crate polars_core; use polars_core::prelude:: * ; use polars_lazy::prelude:: * ; let df = df! { "column_a" => & [ 1 , 2 , 3 , 4 , 5 ], "column_b" => & [ "a

> faster queries or fewer type errors. In general, a LazyFrame requires a concrete data source — a DataFrame , a file on disk, etc. — which polars-lazy then applies the user-specified sequence of operations to. To obtain a LazyFrame from an existing DataFrame , we call the lazy method on the DataFrame . A LazyFrame can also be obtained through the lazy versions of file readers, such as LazyCsvReader . The other major component of the polars lazy API is Expr , which represents an operation to be performed on a LazyFrame , such as mapping over a column, filtering, or groupby-aggregation. Expr and the functions that produce them can be found in the dsl module . Most operations on a LazyFrame cons

> ## §Lazy DSL

The lazy API of polars replaces the eager `DataFrame` with the `LazyFrame`, through which the lazy API is exposed. The `LazyFrame` represents a logical execution plan: a sequence of operations to perform on a concrete data source. These operations are not executed until we call `collect`. This allows polars to optimize/reorder the query which may lead to faster queries or fewer type errors. [...] The lazy API of Polars supports a subset of the eager API. Apart from the distributed compute, it is very similar to Apache Spark. You write queries in a domain specific language. These queries translate to a logical plan, which represent your query steps. Before execution this logical plan is optimized and may change the order of operations if this will increase performance. Or implicit type casts may be added such that execution of the query won’t lead to a type error (if it can be resolved). [...] In the query below we do a lazy join and afterwards we filter rows based on the predicate `a < 2`. And last we select the columns `"b"` and `"c_first"`. In an eager API this query would be very suboptimal because we join on DataFrames with more columns and rows than needed. In this case the query optimizer will do the selection of the columns (projection) and the filtering of the rows (selection) before the join, thereby reducing the amount of work done by the query.


## v010: source [1] Python Release Python 3.15.0 | Python.org

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** Package startup configuration files were added .

> 3 commits from 1,012 contributors. Major new features of the 3.15 series, compared to 3.14 Some of the major new features and changes in Python 3.15 are: Interpreter improvements PEP 810 : Explicit lazy imports for faster startup times PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 798 : Unpacking in comprehensions PEP 686 : Python now uses UTF-8 as the default encoding PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error mess

> thon 3.15 . Attention macOS 27.0 IDLE or tkinter users When running IDLE or other GUI appl
...
3 commits from 1,012 contributors. Major new features of the 3.15 series, compared to 3.14 Some of the major new features and changes in Python 3.15 are: Interpreter improvements PEP 810 : Explicit lazy imports for faster startup times PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 798 : Unpacking in comprehensions PEP 686 : Python now uses UTF-8 as the default encoding PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpr

>  PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error mess

Python 3.15.0 is the newest major release of the Python programming language, and it contains many new features and optimisations compared to Python 3.14, in 5,643 commits from 1,012 contributors.
...
Python Release Python 3.15.0 | Python.org Notice: This page displays a fallback because interactive scripts did not run. Possible causes include disabled JavaScript or failure to load scripts or stylesh

> ntly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error messages Significant improvements in the standard library PEP 799 : Tachyon: High frequency statistical sampling profiler PEP 799 : A dedicated profiling package for organizing Python profiling tools More color New typing features PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements PEP 803, 820, 793 : Stable ABI for free-threaded builds and related C API PEP 782 : A new PyBytesWriter C API to create a

> at https://github.com/python/cpython/issues Help fund Python directly (or via GitHub Sponsors ) and support the Python community And now for something completely different To celebrate the new 3.15, Barry Warsaw has a present for us! I had this idea to whip up a little TUI adventure game that takes you through a What’s New in Python 3.15. I present to you “whatsnewt”: From the README: A TUI text adventure through what’s new in Python 3.15. You wake up in the Startup Foyer, somewhere inside the interpreter, and work your way to the Release Gate. Along the way there are eighteen puzzles, and every one of them is a real 3.15 feature you have to actually use. You’re not just answering boring que

> hon 3.14 and 3.15 through the Sovereign Tech Fellowship . Full Changelog macOS Download macOS installer Windows Download Python install manager Source release Download XZ compressed source tarball Version Operating system Description File size Sigstore SBOM SHA-256 checksum Gzipped source tarball Source release 41.7 MB .sigstore SPDX 438596cac081036d 3c1d532ab7e7335e eb35567bc961749a 0d5797176db0db68 XZ compressed source tarball Source release 34.0 MB .sigstore SPDX ba4bed1ba346b916 890b76d9e3204514 20aa69f6408997d3 3c66482eeae3d575 Android embeddable package (aarch64) Android 23.1 MB .sigstore 571e4cf4e0aee3d1 ab54a52ca3d4e684 5b85ec0bb327f7de bfb873172f445dab Android embeddable package (x8

> Python 3.15.0 is the newest major release of the Python programming language, and it contains many new features and optimisations compared to Python 3.14, in 5,643 commits from 1,012 contributors.
...
Python Release Python 3.15.0 | Python.org Notice: This page displays a fallback because interactive scripts did not run. Possible causes include disabled JavaScript or failure to load scripts or stylesheets. Note: Python 3.15.0 has been superseded by Python 3.15.2 . Release date: Oct. 9, 2026 This 


## v011: source [8] CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** It is a key component of context scaling in Large Language Models (LLMs) .

> [2602.05258v1] CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Computation and Language arXiv:2602.05258v1 (cs) [Submitted on 5 Feb 2026] Title: CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs Authors: Haoran Li , Sucheng Ren , Alan Yuille , Feng Wang View a PDF of the paper titled CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs, by Haoran Li and 3 other authors View PDF HTML (experimental) Abstract: Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to

> her authors View PDF HTML (experimental) Abstract: Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to adapt RoPE to longer contexts, their guiding principles generally fall into two categories: (1) out-of-distribution (OOD) mitigation, which scales RoPE frequencies to accommodate unseen positions, and (2) Semantic Modeling, which posits that the attention scores computed with RoPE should always prioritize semantically similar tokens. In this work, we unify these seemingly distinct objectives through a minimalist intervention, namely CoPE: soft clipping lowfrequency components of RoPE. CoPE not 

> e values and only works with partners that adhere to them. Have an idea for a project that will add value for arXiv's community? Learn more about arXivLabs . Which authors of this paper are endorsers? | Disable MathJax ( What is MathJax? )

Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to adapt RoPE to longer contexts, their guiding principles generally fall into two categories: (1) out-of-distribution (OOD) mitigation, which scales RoPE frequencies to accommodate unseen positions, and (2) Semantic Modeling, which posits that the attention scores computed with RoPE should always prioritize se

> h · Advanced search Computer Science > Computation and Language arXiv:2602.05258v1 (cs) [Submitted on 5 Feb 2026] Title: CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs Authors: Haoran Li , Sucheng Ren , Alan Yuille , Feng Wang View a PDF of the paper titled CoPE: Clipped RoPE as A Scalable Free Lunch for Long Context LLMs, by Haoran Li and 3 other authors View PDF HTML (experimental) Abstract: Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to
...
her authors View PDF HTML (experimental) Abstract: Rotary Positional Embedding (RoPE) is a key component of context scaling in Lar

> nguage Models (LLMs). While various methods have been proposed to
...
her authors View PDF HTML (experimental) Abstract: Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to adapt RoPE to longer contexts, their guiding principles generally fall into two categories: (1) out-of-distribution (OOD) mitigation, which scales RoPE frequencies to accommodate unseen positions, and (2) Semantic Modeling, which posits that the attention scores computed with RoPE should always prioritize semantically similar tokens. In this work, we unify these seemingly distinct objectives through a minimalist intervention,

> ers and refines semantic signals, but also prevents spectral leakage caused by hard clipping. Extensive experiments demonstrate that simply applying our soft clipping strategy to RoPE yields significant performance gains that scale up to 256k context length, validating our theoretical analysis and establishing CoPE as a new state-of-the-art for length generalization. Our code, data, and models are available at this https URL . Subjects: Computation and Language (cs.CL) ;

Rotary Positional Embedding (RoPE) is a key component of context scaling in Large Language Models (LLMs). While various methods have been proposed to adapt RoPE to longer contexts, their guiding principles generally fall in


## v012: source [1] What Is HyDE? How to Improve RAG with Hypothetical Documents

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** This generated document, even if not factually correct, is then embedded and used to search for real documents .

> r. It's used only as a bridge between the user’s query and the real documents stored in the knowledge base. This distinction is critical. The generated document may contain incorrect details. That's not necessarily a failure, because the system doesn't present it directly to the user. Its purpose is to produce a richer semantic representation of the information being sought. The original HyDE approach used a language model to generate hypothetical documents and an unsupervised dense retriever to map those documents into an embedding space. The embedding acts as a search instruction for retrieving real documents from the corpus. Why HyDE Works The intuition is geometric. A dense retriever pro

> y if you want to run the HyDE code sample (available at console.anthropic.com ) What is HyDE? HyDE stands for Hypothetical Document Embeddings. The technique is simple. At query time, you prompt an LLM to generate a hypothetical document that would answer the user's question, embed that document instead of the query, and use its vector to search your index. That's the whole idea. Everything else is engineering. Figure 2: The HyDE process The hypothetical document isn't treated as the final answer. It's used only as a bridge between the user’s query and the real documents stored in the knowledge base. This distinction is critical. The generated document may contain incorrect details. That's n

> ike: "AWS Lambda will reclaim execution environments that have been idle for some time. When the function is invoked again, a cold start occurs, which involves setting up the runtime and loading dependencies. This adds additional latency for the first invocation following an idle period." Now you embed that generated passage. Not the original question – the passage. You use that embedding to search your vector store. The hypothetical passage was formatted like a real doc, so now the real AWS docs on cold starts are near each other in the vector space. Next, you take the top k retrieved documents and pass them to the generator, along with the original user question. The generator answers usin

> query, normalize_embeddings=True) scores = collection_embeddings @ query_embedding top_k = np.argsort(scores)[::-1][:k] return [collection[i] for i in top_k] query = "Why does my Lambda function take longer to respond when it hasn't been called in a while?" for passage in retrieve(query): print(passage) On this sample collection, it will likely return the right passage at rank 1. Scale to fifty thousand documents with real query variance, and the correct passage starts sliding down the ranking. The line to notice, for what comes next, is the one inside retrieve where embedder.encode(query, ...) runs. That's where the raw question becomes a vector, and this is the line HyDE changes. In the Hy

> ight also touch on connection saturation, lock contention, storage latency, failed deployment, or resource exhaustion. Some of those details may be wrong, but it doesn't matter. Each of those terms still pulls the embedding toward the same neighborhood as real outage analyses, root cause reports, database metrics, and postmortem documents. When you embed that fabricated passage, the vector lands in the neighborhood where your real postmortem lives. The vector search retrieves the correct postmortem. Only then does the generator read the actual document and produce the true answer. The hypothetical was wrong about the facts, but it was right about the shape. Shape is what the embedding sees. 

>  map those documents into an embedding space. The embedding acts as a search instruction for retrieving real documents from the corpus. Why HyDE Works The intuition is geometric. A dense retriever projects text into a semantic space, and similarity between two pieces of text is the cosine of the angle between their vectors. When you embed a question and compare it to a passage, you're measuring an angle between two shapes of text that were never meant to be close. Your embedding model was trained to place semantically similar text near each other, but it wasn't trained to place a question near its answer. Those are different geometries. HyDE closes that gap by making both sides of the compar

> ## What is HyDE?

HyDE stands for Hypothetical Document Embeddings. The technique is simple. At query time, you prompt an LLM to generate a hypothetical document that would answer the user's question, embed that document instead of the query, and use its vector to search your index. That's the whole idea. Everything else is engineering.

50c5909c-c7fa-4c92-bf11-c7a1b3411142

Figure 2: The HyDE process [...] The query and the document discuss the same problem, but they use different vocabulary, structure, and levels of detail. A direct query embedding may therefore fail to place them close enough in the embedding space.

This is the problem that Hypothetical Document Embeddings, or HyDE, was designed to solve.

## Table of Contents

 Prerequisites
 What is HyDE?
 The Mechanics of HyDE
 Minimal Implementation
 Why Hallucination Doesn't Automatically Break HyDE
 Production Guardrails
 Summary [...] The answer is that HyDE uses the generated document as a retrieval representation, not as trusted knowledge.

Suppose the user asks: What caused the database outage on July 18? The LLM can't know the actual cause from a private incident report. It has to make something up.

So it might say something like,


## v013: source [3] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** FlashAttention-3 utilizes three main techniques to speed up attention on Hopper GPUs: it exploits the asynchrony of the Tensor Cores and TMA to overlap overall computation and data movement via warp-specialization and interleave block-wise matmul and softmax operations .

> develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (2) interleave block-wise matmul and softmax operations , and (3) block quantization and incoherent processing that leverages hardware support for FP8 low-precision. We demonstrate that our method, FlashAttention-3 , achieves speedup on H100 GPUs by 1.5-2.0times with FP16 reaching up to 740 TFLOPs/s (75% utilization), and with FP8 reaching close to 1.2 PFLOPs/s . We validate that FP8 FlashAttention-3 achieves 2.6times lower numerical error than a baseline FP8 attention . View arXiv page View PDF 

> long-context applications. FlashAttention elaborated an approach to speed up attention on GPUs through minimizing memory reads/writes. However, it has yet to take advantage of new capabilities present in recent hardware, with FlashAttention-2 achieving only 35% utilization on the H100 GPU. We develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (2) interleave block-wise matmul and softmax operations, and (3) block quantization and incoherent processing that leverages hardware support for FP8 low-precision. We demonstrate that our method, FlashAtten

> ni , Tri Dao Abstract New techniques to speed up attention on Hopper GPUs utilizing Tensor Cores, TMA, warp-specialization, and FP8 low-precision achieve significant performance improvements over FlashAttention-2. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Attention , as a core layer of the ubiquitous Transformer architecture , is the bottleneck for large language model
...
develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (2) interleave block-wise matmul and softmax operations , and (3) block quantization and incoherent processing that levera

> nce improvements over FlashAttention-2. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Attention , as a core layer of the ubiquitous Transformer architecture , is the bottleneck for large language models and long-context applications. FlashAttention elaborated an approach to speed up attention on GPUs through minimizing memory reads/writes. However, it has yet to take advantage of new capabilities present in recent hardware, with FlashAttention-2 achieving only 35% utilization on the H100 GPU. We develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (

> ntion-2. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Attention , as a core layer of the ubiquitous Transformer architecture , is the bottleneck for large language models and long-context applications. FlashAttention elaborated an approach to speed up attention on GPUs through minimizing memory reads/writes. However, it has yet to take advantage of new capabilities present in recent hardware, with FlashAttention-2 achieving only 35% utilization on the H100 GPU. We develop three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (
...
Paper page - FlashAttentio

> o speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (
...
Paper page - FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision Papers arxiv:2407.08608 Copy markdown FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision Published on Jul 11, 2024 Upvote 2 Authors: Jay Shah , Ganesh Bikshandi , Ying Zhang , Vijay Thakkar , Pradeep Ramani , Tri Dao Abstract New techniques to speed up attention on Hopper GPUs utilizing Tensor Cores, TMA, warp-specialization, and FP8 low-precision achieve significant performance improvements over Flas


## v014: source [11] Q4_K_M vs Q5_K_M vs Q8_0: Which to Pick | Patrick Hughes

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Source explicitly warns against universal quality percentages and hardware speeds without specific measurement records, advocating for comparative testing on the same model and task.

> _M only with KV cache headroom. Then tune GPU layers Use --n-gpu-layers after the quant fits. I start with Q4_K_M when memory is tight, then test Q5_K_M or Q8_0 against the same task if they fit. I keep the smallest candidate that passes my checks. A quant name cannot tell me whether a model will extract a ticket correctly or fix a bug. Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark. Open full-size image (opens in new tab) What do Q4_K_M, Q5_K_M, and Q8_0 mean? They name ways to encode model weights. GGUF holds those weights and

> starting point. The run also needs memory for context state, runtime buffers, and other processes. The GGUF specification describes the file format; it does not guarantee the memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 m

> memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 mean?

They name ways to encode model weights. GGUF holds those weights and metadata. The Hugging Face GGUF viewer lets you inspect a file's tensor types before downloading it.

> u can also write to pat@bmdpat.com . Ask Ada

TL;DR

 ▸Compare quants on the same model and task. There is no universal percentage of baseline quality for Q4\_K\_M, Q5\_K\_M, or Q8\_0.
 ▸Check the actual file size and runtime memory at your required context. GPU capacity alone does not determine which quant will fit.
 ▸Record correctness, elapsed time, and peak memory together. Keep the configuration that passes your acceptance checks.

Check my GPU →

Related guides [...] File size is only the starting point. The run also needs memory for context state, runtime buffers, and other processes. The GGUF specification describes the file format; it does not guarantee the memory needed by an infer

> Q4_K_M vs Q5_K_M vs Q8_0: Which to Pick | Patrick Hughes Skip to content Privacy status choice required Essential cookies keep the site working. Optional analytics are off unless you allow them. Review cookie policy Essential only Allow analytics ← All writing TL;DR ▸ Compare quants on the same model and task. There is no universal percentage of baseline quality for Q4_K_M, Q5_K_M, or Q8_0. ▸ Check the actual file size and runtime memory at your required context. GPU capacity alone does not determine which quant will fit. ▸ Record correctness, elapsed time, and peak memory together. Keep the configuration that passes your acceptance checks. Choose your GPU, system RAM and model. Get a quant 

> part of attn_v and ffn_down to Q6_K. Q5_K_S keeps Q5_K. For Llama 3.1 8B that is 5.33 GiB vs 5.21 GiB, and lower perplexity. Sep 10, 2026 · 5 min Why Your Local Model Fits and Still Fails at Long Context A local model can load and still run out of memory at longer context. Compare two controlled loads, inspect cache logs, and test the real workload. Still stuck? Ask for help by email. Tell me what you tried, what happened, and what you expected. Remove credentials and private project content. You can also write to pat@bmdpat.com . Ask Ada

TL;DR

 ▸Compare quants on the same model and task. There is no universal percentage of baseline quality for Q4\_K\_M, Q5\_K\_M, or Q8\_0.
 ▸Check the act

> TL;DR

 ▸Compare quants on the same model and task. There is no universal percentage of baseline quality for Q4\_K\_M, Q5\_K\_M, or Q8\_0.
 ▸Check the actual file size and runtime memory at your required context. GPU capacity alone does not determine which quant will fit.
 ▸Record correctness, elapsed time, and peak memory together. Keep the configuration that passes your acceptance checks.

Check my GPU →

Related guides [...] File size is only the starting point. The run also needs memory for context state, runtime buffers, and other processes. The GGUF specification describes the file format; it does not guarantee the memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 mean?

They name ways to encode model weights. GGUF holds those weights and metadata. The Hugging Face GGUF viewer lets you inspect a file's tensor types before downloading it.


## v015: source [5] BM25’s other parameter - WTF is k3?

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** The `k1` parameter controls how quickly the term frequency (TF) contribution saturates .

> BM25’s other parameter - WTF is k3? Don't fill this out if you're human: Doug's search blog and newsletter Subscribe Learn more Check your email to confirm your subscription back home BM25’s other parameter - WTF is k3? March 6th, 2026 You may know BM25 lets you tune two parameters: k1: how quickly to saturate document term frequency’s contribution b: how much to bias towards below average length docs What you may NOT know is there is another parameter k3 What does k3 do? It handles repeated query terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So f

> or humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear

> ry terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So for the query, “Best dog toys for rambunctious dog” Lucene engines count dog twice Terrier, with k3=8, would count in 1.8 times: ((8 + 1) * 2) / (8 + 2) = 18 / 10 = 1.8 Which is right? For traditional search queries, we ignore k3. A few keywords usually don’t have repeated terms. In today’s question answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signup

> ne ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

> answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signups available here ​ ​ ​ This is part of Doug’s Daily Search tips - subscribe here Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents Learn the latest AI search skills with the authors of AI-Powered Search . Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parame

> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.


## v016: source [14] Simplifying Alignment: From RLHF to Direct Preference Optimization (DPO)

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** DPO: DPO reframes the preference optimization problem as a supervised learning objective .

> \pi_\theta(y_w \mid x)}{\pi_{\text{ref}}(y_w \mid x)} - \beta \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\text{ref}}(y_l \mid x)}\big) \big]. L DPO ​ ( π θ ​ , π ref ​ ) = − E ( x , y w ​ , y l ​ ) ∼ D ​ [ lo g σ ( β lo g π ref ​ ( y w ​ ∣ x ) π θ ​ ( y w ​ ∣ x ) ​ − β lo g π ref ​ ( y l ​ ∣ x ) π θ ​ ( y l ​ ∣ x ) ​ ) ] . Why Does This Trick Work? No Reinforcement Learning Required : By reframing the problem in terms of pairwise preferences and reweighting the reference policy, DPO eliminates the need for complex reinforcement learning. Simpler Optimization : The partition function Z ( x ) Z(x) Z ( x ) cancels out in pairwise comparisons, reducing computational overhead. Training focuses direc

>  Trick Work?

No Reinforcement Learning Required:  
By reframing the problem in terms of pairwise preferences and reweighting the reference policy, DPO eliminates the need for complex reinforcement learning.

Simpler Optimization:  
The partition function Z(x) Z(x) Z(x) cancels out in pairwise comparisons, reducing computational overhead. Training focuses directly on aligning with human preferences. [...] This formulation enables us to reweight the reference policy by incorporating preferences encoded in the reward model, without requiring direct reinforcement learning.

### Derivation of DPO Loss

The key trick of Direct Preference Optimization (DPO) is focusing on pairwise preferences, whi

> Simplifying Alignment: From RLHF to Direct Preference Optimization (DPO) Back to Articles Simplifying Alignment: From RLHF to Direct Preference Optimization (DPO) Community Article Published January 19, 2025 Upvote 57 +51 Aritra Roy Gosthipaty ariG23498 Follow Large language models (LLMs) are getting smarter every day, but teaching them to do what we want, aligning them with human preferences, is still a tough nut to crack. As deep learning folks, we know that if you want a model to learn something, you give it data, right? So why not gather some examples of what we like and have the model learn those preferences? That’s where Reinforcement Learning with Human Feedback (RLHF) comes in. It’s 

> ing, you give it data, right? So why not gather some examples of what we like and have the model learn those preferences? That’s where Reinforcement Learning with Human Feedback (RLHF) comes in. It’s a clever way to teach LLMs to follow human preferences by using feedback data. But RLHF can be a bit of a headache—it brings reinforcement learning into the mix, and optimization gets tricky fast. Enter Direct Preference Optimization (DPO). DPO skips the RL part while still teaching models to follow preferences. It’s simpler, cleaner, and honestly, who doesn’t love simplicity? In this blog, we’ll go on a journey from RLHF to DPO, break down the math (don’t worry, we’ll keep it chill), and see wh

>  preferences. It’s simpler, cleaner, and honestly, who doesn’t love simplicity? In this blog, we’ll go on a journey from RLHF to DPO, break down the math (don’t worry, we’ll keep it chill), and see why DPO might just be the smarter, easier way forward. Reinforcement Learning with Human Feedback (RLHF) RLHF is a framework for aligning language models with human preferences through a structured, three-phase process. Each phase builds on the previous one, refining the model to better understand and produce responses that align with human expectations. Let’s break it down: 1. Supervised Fine-Tuning (SFT) We start by taking a pre-trained language model and fine-tuning it on high-quality, task-spe

> ⋅ ) : Penalizes predictions that assign low probabilities to actual human preferences. The goal is to minimize the negative log-likelihood , ensuring the reward model aligns its predictions with the collected human feedback. 3. Reinforcement Learning (RL) Optimization The final step involves fine-tuning the policy π ϕ ( y ∣ x ) \pi_\phi(y \mid x) π ϕ ​ ( y ∣ x ) using reinforcement learning to maximize the reward. However, directly maximizing the reward can lead to excessive deviations from the base policy π SFT \pi_{\text{SFT}} π SFT ​ , causing unnatural or overly optimized behavior. To address this, we add a penalty to constrain the policy: The RL Objective The optimization objective is: 

> ### Why Does This Trick Work?

No Reinforcement Learning Required:  
By reframing the problem in terms of pairwise preferences and reweighting the reference policy, DPO eliminates the need for complex reinforcement learning.

Simpler Optimization:  
The partition function Z(x) Z(x) Z(x) cancels out in pairwise comparisons, reducing computational overhead. Training focuses directly on aligning with human preferences. [...] This formulation enables us to reweight the reference policy by incorporating preferences encoded in the reward model, without requiring direct reinforcement learning.

### Derivation of DPO Loss

The key trick of Direct Preference Optimization (DPO) is focusing on pairwise preferences, which simplifies optimization. Let’s break it down:

#### Pairwise Preferences [...] ## Conclusion

Direct Preference Optimization simplifies the alignment of large language models by replacing the RL phase of RLHF with a direct optimization framework. By working with pairwise preferences and avoiding reinforcement learning, DPO achieves alignment with reduced computational and implementation overhead, making it a compelling alternative for aligning large-scale models.


## v017: source [5] Terraform State Lock: How It Works & Best Practices

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** In team environments or CI/CD pipelines, multiple actors—including engineers, CI processes, and drift detection jobs—might attempt to read, compute changes, and write updates to the state file concurrently .

> s on your end. Read the documentation for more information on configuring private workers. If you are interested in learning more about Spacelift, create a free account today or book a demo with one of our engineers . Key takeaways State locking in Terraform is a mechanism that prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file once it is in use, and if a different Terraform operation is started while the lock is in place, it will fail. The main benefit of using state locking in Terraform is that it enables collaboration with others on the same Terraform configuration without complex coordination o

> e since 2025. He holds multiple certifications, including expert level certifications for both Azure and AWS, as well as certifications for Terraform, Vault, and Kubernetes. If you are a fan of what you just read you can find more content by Mattias on his own blog mattias.engineer . Read also Terraform 21 min read What is the Terraform Lock File? .terraform.lock.hcl Explained Terraform 16 min read Terraform Remote State: Setup, Locking & Best Practices [Tutorial] Terraform 14 min read Terraform State Rollback Guide: Step-by-Step Recovery © 2026 Spacelift, Inc. All rights reserved Terraform State at Scale Get the three-stage maturity model and a quick-reference checklist for your platform te

> state file into a safe “single source of truth” for concurrent teams and CI pipelines.
 ### How to fix Terraform state lock error? [...] TL;DR

State locking in Terraform prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file while it is in use, and if a different Terraform operation starts while the lock is held, it will fail.

All current remote state backends (e.g., AWS S3, Microsoft Azure storage, and Google Cloud Storage (GCS)) support state locking. However, not all state backends enable state locking by default (e.g., AWS S3). [...] ## What is state locking in Terraform?

The state locking mecha

> rage backend has state locking enabled by default, and there is no option to disable it. In Azure storage terminology , Terraform acquires a lease on the state file blob when it is in use. It keeps track of the lease using a lease ID. There is no lock file created, as with the S3 backend. The following image illustrates when a state file is in a locked state (i.e., leased) in the Azure portal. Once Terraform has performed the required state file updates the lease state changes to “Available” and a new Terraform operation can acquire the lease. State locking in Google Cloud Storage (GCS) A state backend on Google Cloud consists of a GCS bucket . State files are stored as blobs inside the buck

> he current lock is released before the timeout expires, the operation will acquire a new lock and proceed. Handling stuck locks Sometimes the state unlock process can fail. If this happens, you have to force-unlock the state file. There is a specific terraform force-unlock command for this purpose. This command requires that you know the lock ID . There is no dedicated Terraform command to read the current lock ID, but you can use either of two other approaches: Run a terraform plan or terraform apply command while the state file is locked. This will generate an error message including metadata about the current lock together with the lock ID. Find the lock ID from your backend. For example,

>  apply command while the state file is locked. This will generate an error message including metadata about the current lock together with the lock ID. Find the lock ID from your backend. For example, the Azure storage backend writes details about the current lock as metadata in the state file blob. The following image shows how this appears in the Azure portal: The metadata is base64-encoded. Decoding the value gives you the following details about the current lock: { "ID" : "0071b31e-4d15-17dd-78b2-d24f117a2c35" , "Operation" : "OperationTypeApply" , "Info" : "" , "Who" : "mattias@mac.lan" , "Version" : "1.14.2" , "Created" : "2026-01-22T16:52:33.536104Z" , "Path" : "state/spacelift/blog/t

> State locking matters in Terraform because it prevents two runs from modifying the same state at the same time, which can corrupt state and create inconsistent or duplicate infrastructure. In practice, locking is the guardrail that turns your state file into a safe “single source of truth” for concurrent teams and CI pipelines.
 ### How to fix Terraform state lock error? [...] TL;DR

State locking in Terraform prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file while it is in use, and if a different Terraform operation starts while the lock is held, it will fail.

All current remote state backends (e.g., AWS S3, Microsoft Azure storage, and Google Cloud Storage (GCS)) support state locking. However, not all state backends enable state locking by default (e.g., AWS S3). [...] ## What is state locking in Terraform?

The state locking mechanism in Terraform is used to prohibit two or more Terraform operations from simultaneously modifying the state file.

If you allow multiple Terraform operations to update the same state file at the same time, you end up with a corrupt state file that needs to be recovered using a combination of backups and additional state manipulation operations.


## v018: source [27] The Latest Version of Python | phoenixNAP KB

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** While Python 3.14 (released October 7, 2025) was considered the current stable series for much of 2025 and early 2026 , Python 3.15 has now superseded it.

> nsures better performance, improved compatibility with modern libraries, and ongoing security support. This guide will explain the current Python release, why updating matters, and how to check and upgrade your installed version. What Is the Latest Version of Python? As of February 2026, the latest stable version of Python is Python 3.14.3 , released on February 3, 2026 . It contains about 299 bug fixes, improvements, and documentation changes since the previous version, 3.14.2. Notable features introduced in Python 3.14 include: Free-threaded Python support. Template string literals (t-strings). Deferred evaluation of annotations. Multiple interpreters in the standard library. Built-in supp

> releases provide bug fixes and stability updates. Security support phase that delivers security patches until end-of-life. For example: Python Version Release Date Status Python 3.14 Oct 2025 Current stable series Python 3.13 Oct 2024 Supported with bug fixes Python 3.12 Oct 2023 Security and maintenance support Python versions typically receive about 2 years of regular bugfix releases, followed by about 3 additional years of security-only updates, for a total of roughly 5 years of support. Why Is It Important to Use the Latest Python Version? Running the latest stable Python version improves reliability, performance, and security. Older versions may stop receiving updates and become incompa

> ilds introduced in recent releases.
 Better library compatibility. Many popular frameworks and libraries gradually drop support for older Python versions. Updating ensures compatibility with modern tooling and dependencies. [...] For example:

| Python Version | Release Date | Status |
 --- 
| Python 3.14 | Oct 2025 | Current stable series |
| Python 3.13 | Oct 2024 | Supported with bug fixes |
| Python 3.12 | Oct 2023 | Security and maintenance support |

Python versions typically receive about 2 years of regular bugfix releases, followed by about 3 additional years of security-only updates, for a total of roughly 5 years of support.

## Why Is It Important to Use the Latest Python Version?

> Python SciPy Tutorial - A Guide for Beginners DevOps and Development SysAdmin Introduction to Python Pandas DevOps and Development SysAdmin How to Install NumPy

As of February 2026, the latest stable version of Python is Python 3.14.3, released on February 3, 2026. It contains about 299 bug fixes, improvements, and documentation changes since the previous version, 3.14.2.

Notable features introduced in Python 3.14 include:

 Free-threaded Python support.
 Template string literals (t-strings).
 Deferred evaluation of annotations.
 Multiple interpreters in the standard library.
 Built-in support for Zstandard compression. [...] New language features. Recent versions add improvements, such as

> The Latest Version of Python | phoenixNAP KB Home » KB » DevOps and Development » The Latest Version of Python The Latest Version of Python By Bosko Marijan Published: March 12, 2026 Topics: python Python is one of the most widely used programming languages for web development, automation , data science , and system administration . Because the language evolves quickly, new versions regularly introduce performance improvements, security fixes, and new features. The latest stable Python version ensures better performance, improved compatibility with modern libraries, and ongoing security support. This guide will explain the current Python release, why updating matters, and how to check and up

>  introduced in Python 3.14 include: Free-threaded Python support. Template string literals (t-strings). Deferred evaluation of annotations. Multiple interpreters in the standard library. Built-in support for Zstandard compression. Python follows a regular release cycle where new major versions introduce features and optimizations, while maintenance releases fix bugs and improve stability. A typical Python release lifecycle includes: Feature release that introduces new functionality. Maintenance releases provide bug fixes and stability updates. Security support phase that delivers security patches until end-of-life. For example: Python Version Release Date Status Python 3.14 Oct 2025 Current 

> As of February 2026, the latest stable version of Python is Python 3.14.3, released on February 3, 2026. It contains about 299 bug fixes, improvements, and documentation changes since the previous version, 3.14.2.

Notable features introduced in Python 3.14 include:

 Free-threaded Python support.
 Template string literals (t-strings).
 Deferred evaluation of annotations.
 Multiple interpreters in the standard library.
 Built-in support for Zstandard compression. [...] New language features. Recent versions add improvements, such as enhanced error messages, performance improvements in the interpreter, improvements to the interactive Python REPL, and experimental performance features such as optional JIT and free-threading builds introduced in recent releases.
 Better library compatibility. Many popular frameworks and libraries gradually drop support for older Python versions. Updating ensures compatibility with modern tooling and dependencies. [...] For example:

| Python Version | Release Date | Status |
 --- 
| Python 3.14 | Oct 2025 | Current stable series |
| Python 3.13 | Oct 2024 | Supported with bug fixes |
| Python 3.12 | Oct 2023 | Security and maintenance support |

Python versions typically receive about 2 years of regular bugfix releases, followed by about 3 additional years of security-only updates, for a total of roughly 5 years of support.

## Why Is It Important to Use the Latest Python Version?


## v019: source [8] LoRA and QLoRA Explained: Efficient LLM Fine-Tuning (2026) | DataAspirant

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For instance, a 7B model that might require ~14 GB in BF16 for its base weights can be reduced to ~4 GB with NF4 , .

> like this article: interactive, runnable and searchable. Free, newest first. Explore the blog LoRA QLoRA Frozen base precision bf16 (2 bytes per parameter) NF4 (about half a byte per parameter, plus quantisation constants) Adapter precision bf16, trainable bf16, trainable 7B base weights in VRAM ~14 GB (illustrative) ~4 GB (illustrative) Training speed Faster per step Slower per step: weights dequantise block by block on the fly Quality Reference point Paper reports parity with 16-bit LoRA on its benchmarks; validate on your task Reach for it when The base model already fits comfortably The base model does not fit your GPU at bf16 LoRA versus QLoRA at a glance. Quality figures are deliberate

> efault here. In qlora_sft.py , only two things changed. The model is loaded through a BitsAndBytesConfig that stores weights as NF4 with double quantisation and computes in bf16, exactly the paper's recipe. And the optimizer becomes paged_adamw_8bit , so a transient memory spike swaps optimizer state to CPU RAM instead of killing a run hours in. Everything about the adapter config is identical, which is the point: QLoRA is LoRA with a compressed base, not a different method. In merge_export.py , the adapter is folded into a freshly loaded bf16 base with merge_and_unload , which computes the update product once and returns a plain model with no PEFT machinery left. Merging on CPU is fine and 

> fine-tunes a large model without changing its weights. It freezes the original model and trains two small matrices per layer whose product represents the change you want. You train a fraction of a percent of the parameters, the checkpoint is megabytes instead of gigabytes, and after merging, the model runs exactly as fast as the original. 02 Should I use LoRA or QLoRA? Decide by memory, not quality. If the base model fits on your GPU in bf16 with room for activations, plain LoRA trains faster. If it does not fit, QLoRA stores the frozen base in 4-bit NF4 and makes the run possible at the cost of slower steps. The adapter configuration is identical either way. 03 Does LoRA slow down inference

> f16 (2 bytes per parameter) | NF4 (about half a byte per parameter, plus quantisation constants) |
| Adapter precision | bf16, trainable | bf16, trainable |
| 7B base weights in VRAM | ~14 GB (illustrative) | ~4 GB (illustrative) |
| Training speed | Faster per step | Slower per step: weights dequantise block by block on the fly |
| Quality | Reference point | Paper reports parity with 16-bit LoRA on its benchmarks; validate on your task | [...] Decide by memory, not quality. If the base model fits on your GPU in bf16 with room for activations, plain LoRA trains faster. If it does not fit, QLoRA stores the frozen base in 4-bit NF4 and makes the run possible at the cost of slower steps. The a

> tion constants) |
| Adapter precision | bf16, trainable | bf16, trainable |
| 7B base weights in VRAM | ~14 GB (illustrative) | ~4 GB (illustrative) |
| Training speed | Faster per step | Slower per step: weights dequantise block by block on the fly |
| Quality | Reference point | Paper reports parity with 16-bit LoRA on its benchmarks; validate on your task | [...] Decide by memory, not quality. If the base model fits on your GPU in bf16 with room for activations, plain LoRA trains faster. If it does not fit, QLoRA stores the frozen base in 4-bit NF4 and makes the run possible at the cost of slower steps. The adapter configuration is identical either way.

### Does LoRA slow down inference?

> value. Current LoRA guidance favors adapters on all linear layers and a learning rate roughly ten times higher than full fine-tuning, with rank treated as a capacity budget rather than a quality dial. QLoRA: the trick that put big-model fine-tuning on one GPU # QLoRA stores the frozen base in 4-bit NF4, dequantizes blocks to bf16 during computation, trains LoRA adapters in bf16, and uses double quantization plus paged optimizers to reduce memory further. LoRA removed the optimizer and gradient bill, but the frozen weights still sit in VRAM at half precision : 14 GB for a 7B model, 140 GB for a 70B. QLoRA, published by Dettmers and colleagues in 2023, attacked that last line item: store the f

> QLoRA stores the frozen base in 4-bit NF4, dequantizes blocks to bf16 during computation, trains LoRA adapters in bf16, and uses double quantization plus paged optimizers to reduce memory further.

LoRA removed the optimizer and gradient bill, but the frozen weights still sit in VRAM at half precision: 14 GB for a 7B model, 140 GB for a 70B.

QLoRA, published by Dettmers and colleagues in 2023, attacked that last line item: store the frozen base in 4-bit, train LoRA adapters in bf16 on top. [...] | LoRA | QLoRA |
 --- |
| Frozen base precision | bf16 (2 bytes per parameter) | NF4 (about half a byte per parameter, plus quantisation constants) |
| Adapter precision | bf16, trainable | bf16, trainable |
| 7B base weights in VRAM | ~14 GB (illustrative) | ~4 GB (illustrative) |
| Training speed | Faster per step | Slower per step: weights dequantise block by block on the fly |
| Quality | Reference point | Paper reports parity with 16-bit LoRA on its benchmarks; validate on your task | [...] Decide by memory, not quality. If the base model fits on your GPU in bf16 with room for activations, plain LoRA trains faster. If it does not fit, QLoRA stores the frozen base in 4-bit NF4 and makes the run possible at the cost of slower steps. The adapter configuration is identical either way.

### Does LoRA slow down inference?


## v020: source [13] A Comprehensive Guide to K-Fold Cross Validation | DataCamp

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** By averaging results over multiple train-test splits, it provides a more robust and reliable estimate of the model's performance compared to a single train-test split , , , , , , .

> We can see that K-Fold Cross-Validation provides a more robust and reliable performance estimate because it reduces the impact of data variability. By using multiple training and testing cycles, it minimizes the risk of overfitting to a particular data split. This method also ensures that every data point is used for both training and validation, which results in a more comprehensive evaluation of the model's performance.

## Implementing K-Fold Cross-Validation in Python Using scikit-learn [...] K-Fold Cross-Validation is a robust technique used to evaluate the performance of machine learning models. It helps ensure that the model generalizes well to unseen data by using different portions of the dataset for training and testing in multiple iterations.

## K-Fold Cross-Validation vs. Train-Test Split [...] The cross-validation scores provide an estimate of the model's performance on unseen data. A higher average score across the folds indicates better generalization. However, it's important to also consider the variance of the scores across folds. High variance suggests the model's performance is sensitive to the specific data split, which may indicate overfitting or the need for more data. Aim for a high average score with low variance for a robust and reliable model.


## v021: source [4] stefanprodan/k8s-prom-hpa

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics , .

> y registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics. What follows is a step-by-step guide on configuring HPA v2 for Kubernetes 1.9 or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the

> e Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics. What follows is a step-by-step guide on configuring HPA v2 for Kubernetes 1.9 or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the
...
vide CPU and memory metrics, in HPA v2

> e HPA can operate independently of your IaaS/PaaS provider. The Horizontal Pod Autoscaler feature was first introduced in Kubernetes v1.1 and has evolved a lot since then. Version 1 of the HPA scaled pods based on observed CPU utilization and later on based on memory usage. In Kubernetes 1.6 a new API Custom Metrics API was introduced that enables HPA access to arbitrary metrics. And Kubernetes 1.7 introduced the aggregation layer that allows 3rd party applications to extend the Kubernetes API by registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the H

> and scales up to ten if the CPU average is over 80% or if the memory goes over 200Mi: apiVersion : autoscaling/v2beta2 kind : HorizontalPodAutoscaler metadata : name : podinfo spec : scaleTargetRef : apiVersion : apps/v1 kind : Deployment name : podinfo minReplicas : 2 maxReplicas : 10 metrics : - type : Resource resource : name : cpu target : type : Utilization averageUtilization : 80 - type : Resource resource : name : memory target : type : AverageValue averageValue : 200Mi Create the HPA: kubectl create -f ./podinfo/podinfo-hpa.yaml After a couple of seconds the HPA controller contacts the metrics server and then fetches the CPU and memory usage: kubectl get hpa NAME REFERENCE TARGETS MI

>  README.md README.md namespaces.yaml namespaces.yaml View all files Repository files navigation k8s-prom-hpa Autoscaling is an approach to automatically scale up or down workloads based on the resource usage. Autoscaling in Kubernetes has two dimensions: the Cluster Autoscaler that deals with node scaling operations and the Horizontal Pod Autoscaler that automatically scales the number of pods in a deployment or replica set. The Cluster Autoscaling
...
y registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscale

>  or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the guide you will deploy Prometheus and a custom API server. You will register the custom API server with the aggregator layer and then configure HPA with custom metrics supplied by the demo application. Before you begin you need to install Go 1.8 or later and clone the k8s-prom-hpa repo in your GOPATH : cd $GOPATH git clone https://github.com/stefanprodan/k8s-prom-hpa Setting up the Metrics Server The Kubernetes Metrics Server is a cluster-wide aggregator of resource usage data and is the success

> Kubernetes Horizontal Pod Autoscaler with Prometheus custom metrics
...
files Name Name Last commit message Last commit date custom-metrics-api custom-metrics-api diagrams diagrams ingress ingress metrics-server metrics-server podinfo podinfo prometheus prometheus .gitignore .gitignore LICENSE LICENSE Makefile Makefile README.md README.md namespaces.yaml namespaces.yaml View all files Repository files navigation k8s-prom-hpa Autoscaling is an approach to automatically scale up or down workloads 


## v022: source [6] The best new features in Python 3.15 | InfoWorld

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** The goal is to make Python programs run faster without requiring code changes .

> er than normal. A new profiling module in Python 3.15, profiling.sampling , uses statistical sampling methods to garner useful information about performance at a fraction of the impact on the program’s speed. The existing cProfile profiler is still available—it’s not going away—but has a new alternate name, profiling.tracing . An upgraded JIT CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations. T

> tField Studios / Shutterstock [...] The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT

CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes 

> nts. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT

CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations.

> de, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations. The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more memory-effici

> ne of the most feature-packed Python releases in many a moon, and the general release has just arrived. Here’s a rundown of the biggest, boldest, and most important innovations, changes, and fixes. Lazy imports A long-asked for feature, lazy imports allow imports to be processed only when they’re actually used by the program. For slow-importing modules that impose a large cost on a program’s startup time, you can defer that cost to when the code of that module will actually be executed. You can use lazy imports explicitly using the new lazy import syntax, but you can also force code with conventional imports to behave lazily, either programmatically or by using an environment variable. This 

> use lazy imports explicitly using the new lazy import syntax, but you can also force code with conventional imports to behave lazily, either programmatically or by using an environment variable. This makes it easy to make existing code take advantage of this feature without tons of rewriting. Best of all, there’s no drawback to making imports lazy: they otherwise behave exactly as intended. The frozendict built-in type Only rarely does Python add a new data type, but this is a long-debated and long-desired addition: the frozen dictionary . The frozendict behaves like a regular dictionary, except that it’s immutable (you can’t add, remove, or change elements) and it’s hashable (so you can use

> feature

Oct 9, 20268 mins

## Highlights of Python 3.15 include lazy imports, faster JIT compilation, better error messages, and smarter profiling. The general release is now available.

happy multicultural programmers developers giving high five while working in office together

Credit: LightField Studios / Shutterstock [...] The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT

CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations.


## v023: source [3] State: Locking | Terraform | HashiCorp Developer

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** However, this command should be used with extreme caution, as incorrectly forcing an unlock when another process holds the lock can lead to the very corruption state locking aims to prevent .

> to manually unlock the state if unlocking failed. Be very careful with this command. If you unlock the state when someone else is holding the lock it could cause multiple writers. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed. To protect you, the force-unlock command requires a unique lock ID. Terraform will output this lock ID if unlocking fails. This lock ID acts as a nonce , ensuring that locks and unlocks target the correct lock. Edit this page on GitHub

# State Locking

If supported by your backend, Terraform will lock your state for all operations that could write state. This prevents others from acquiring the lock and poten

> State: Locking | Terraform | HashiCorp Developer HashiConf 2025 Don't miss the live stream of HashiConf Day 2 happening now View live stream Terraform Home State Locking If supported by your backend , Terraform will lock your state for all operations that could write state. This prevents others from acquiring the lock and potentially corrupting your state. State locking happens automatically on all operations that could write state. You do not see any message that it happens. If state locking fails, Terraform does not continue. You can disable state locking for most commands with the -lock=false flag, but we do not recommend it. If acquiring the lock takes longer than expected, Terraform out

> ils, Terraform does not continue. You can disable state locking for most commands with the -lock=false flag, but we do not recommend it. If acquiring the lock takes longer than expected, Terraform outputs a status message. If Terraform does not output a message, state locking is still occurring if your backend supports it. Not all backends support locking. The documentation for each backend includes details on whether it supports locking or not. Force Unlock Terraform has a force-unlock command to manually unlock the state if unlocking failed. Be very careful with this command. If you unlock the state when someone else is holding the lock it could cause multiple writers. Force unlock should 

> dit this page on GitHub

# State Locking

If supported by your backend, Terraform will lock your state for all operations that could write state. This prevents others from acquiring the lock and potentially corrupting your state.

State locking happens automatically on all operations that could write state. You do not see any message that it happens. If state locking fails, Terraform does not continue. You can disable state locking for most commands with the `-lock=false` flag, but we do not recommend it. [...] If acquiring the lock takes longer than expected, Terraform outputs a status message. If Terraform does not output a message, state locking is still occurring if your backend supports

> ommend it. [...] If acquiring the lock takes longer than expected, Terraform outputs a status message. If Terraform does not output a message, state locking is still occurring if your backend supports it.

Not all backends support locking. The documentation for each backend includes details on whether it supports locking or not.

## Force Unlock

Terraform has a force-unlock command to manually unlock the state if unlocking failed. [...] Be very careful with this command. If you unlock the state when someone else is holding the lock it could cause multiple writers. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed.

To protect you, the

> cking. The documentation for each backend includes details on whether it supports locking or not.

## Force Unlock

Terraform has a force-unlock command to manually unlock the state if unlocking failed. [...] Be very careful with this command. If you unlock the state when someone else is holding the lock it could cause multiple writers. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed.

To protect you, the `force-unlock` command requires a unique lock ID. Terraform will output this lock ID if unlocking fails. This lock ID acts as a nonce, ensuring that locks and unlocks target the correct lock.

Edit this page on GitHub

On this page:

> # State Locking

If supported by your backend, Terraform will lock your state for all operations that could write state. This prevents others from acquiring the lock and potentially corrupting your state.

State locking happens automatically on all operations that could write state. You do not see any message that it happens. If state locking fails, Terraform does not continue. You can disable state locking for most commands with the `-lock=false` flag, but we do not recommend it. [...] If acquiring the lock takes longer than expected, Terraform outputs a status message. If Terraform does not output a message, state locking is still occurring if your backend supports it.

Not all backends support locking. The documentation for each backend includes details on whether it supports locking or not.

## Force Unlock

Terraform has a force-unlock command to manually unlock the state if unlocking failed. [...] Be very careful with this command. If you unlock the state when someone else is holding the lock it could cause multiple writers. Force unlock should only be used to unlock your own lock in the situation where automatic unlocking failed.

To protect you, the `force-unlock` command requires a unique lock ID. Terraform will output this lock ID if unlocking fails. This lock ID acts as a nonce, ensuring that locks and unlocks target the correct lock.

Edit this page on GitHub

On this page:


## v024: source [1] HyDE for RAG Explained: How Hypothetical Document Embeddings Boost ...

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** HyDE (Hypothetical Document Embeddings) is an advanced technique in information retrieval (IR) designed for Retrieval-Augmented Generation (RAG) systems .

> cal Document Embeddings) improves RAG systems by creating richer query embeddings for smarter, more accurate AI-driven retrievals. By Abhay Palakkode · May 2025 Hypothetical Document Embeddings (HyDE) is an advanced technique in information retrieval (IR) for RAG systems designed to improve search accuracy when little or relevant documents exist in the dataset yet. It leverages large language models (LLMs) to generate “hypothetical” documents that might answer a query, then uses their embeddings for similarity search . Have you ever asked something to a RAG based chatbot and felt like the response just didn’t get a satisfactory answer? Then, you had to re-ask the question in a different form

> tical Document Embedding (HyDE) – A Smarter RAG method to Search Documents Learn how HyDE (Hypothetical Document Embeddings) improves RAG systems by creating richer query embeddings for smarter, more accurate AI-driven retrievals. By Abhay Palakkode · May 2025 Hypothetical Document Embeddings (HyDE)
...
cal Document Embeddings) improves RAG systems by creating richer query embeddings for smarter, more accurate AI-driven retrievals. By Abhay Palakkode · May 2025 Hypothetical Document Embeddings (HyDE) is an advanced technique in information retrieval (IR) for RAG systems designed to improve search accuracy when little or relevant documents exist in the dataset yet. It leverages large language

> HyDE) is an advanced technique in information retrieval (IR) for RAG systems designed to improve search accuracy when little or relevant documents exist in the dataset yet. It leverages large language models (LLMs) to generate “hypothetical” documents that might answer a query, then uses their embeddings for similarity search . Have you ever asked something to a RAG based chatbot and felt like the response just didn’t get a satisfactory answer? Then, you had to re-ask the question in a different form
...
HyDE for RAG Explained: How Hypothetical Document Embeddings Boost Retrieval Accuracy Skip to content achine learning + Courses, in 8 stages 01 Programming for AI/ML 9 courses 02 Statistics 

> to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM Build a BPE Tokenizer from Scratch in ▸ 6. Statistics and Math 0 / 59 ▸ 7. Other 0 / 17 ▸ 8. Practice Exercises 0 / 11 Stay up-to-date. Subscribe! Chat! Hypothetical Document Embedding (HyDE) – A Smarter RAG method to Search Documents Learn how HyDE (Hypothetical Document Embeddings) improves RAG systems by creating richer query embeddings for smarter, more accurate AI-driven retrievals. By Abhay Palakkode · May 2025 Hypothetical Document Embeddings (HyDE)

> HyDE for RAG Explained: How Hypothetical Document Embeddings Boost Retrieval Accuracy Skip to content achine learning + Courses, in 8 stages 01 Programming for AI/ML 9 courses 02 Statistics and ML Algorithms 11 courses 03 MLOps 12 courses 04 Deep Learning 6 courses 05 Agentic AI 10 courses 06 Time Series Forecasting 9 courses 07 Industry DS Projects 15 courses 08 Special Topics 13 courses Dashboard Tutorials Pricing Testimonials AI and Data Science Career Path Start free Sign in On this page Continue reading ▸ 1. Python 0 / 85 ▸ 2. SQL 0 / 75 ▸ 3. Data Engineering 0 / 47 ▸ 4. Machine Learning 0 / 56 ▸ 5. Generative AI and NLP 0 / 111 ▼ Gen AI Ollama Tutorial Simple RAG Explained Hypothetical

> o a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM Build a BPE Tokenizer from Scratch in ▸ 6. Statistics and Math 0 / 59 ▸ 7. Other 0 / 17 ▸ 8. Practice Exercises 0 / 11 Stay up-to-date. Subscribe! Chat! Hypothetical Document Embedding (HyDE) – A Smarter RAG method to Search Documents Learn how HyDE (Hypothetical Document Embeddings) improves RAG systems by creating richer query embeddings for smarter, more 

> The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM Build a BPE T


## v025: source [13] The 6 Pillars of the AWS Well-Architected Framework

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** It focuses on the resiliency and dynamic elasticity of the workload and how it recovers from incidents .

> The framework is organized around six pillars: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, and Sustainability. These pillars encompass all critical aspects of designing and maintaining cloud architectures. Whether you are deploying a single application or running a complex network of systems, the principles outlined in the framework serve as a blueprint for ensuring that workloads are resilient, secure, performant, and cost-effective. [...] By prioritizing reliability, organizations can ensure that their systems meet business continuity requirements even in the face of unexpected disruptions.

### 4. Performance Efficiency

Performance efficiency focuses on using computing resources effectively to meet demand while maintaining optimal performance levels. This pillar encourages the adoption of the latest technologies and practices to keep systems responsive.

Core principles include: [...] Identity and Access Management: Employ least-privilege access to minimize exposure to unauthorized users. AWS Identity and Access Management (IAM) enables granular control over permissions.
 Data Protection: Encrypt sensitive data at rest and in transit using AWS Key Management Service (KMS). Services like Amazon S3 and RDS offer integrated encryption features.


## v026: source [2] Speculative Decoding - Making Language Models Generate Faster Without Losing Their Minds | Sifal Klioui

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** Speculative decoding is an innovative inference optimization technique designed to significantly accelerate Large Language Model (LLM) text generation without compromising output quality , , , , .

> sifal.social - sifal Resources and Information.

Speculative decoding employs a two-model approach: a small, fast draft model guesses multiple tokens ahead, and a larger, more accurate verifier model evaluates these guesses in parallel. Correct tokens are accepted, while incorrect ones are discarded, and the verifier generates the right token. This method leverages the speed of the smaller model and the precision of the larger one, offering substantial efficiency gains.

## Historical Context [...] Imagine writing a story where you must carefully choose each word one by one. It’s time-consuming! Now, picture having a helper who suggests several words ahead, and you only need to check if they fit. If they do, you move forward quickly; if not, you correct them. This is the essence of speculative decoding, a technique that significantly speeds up LLM inference without sacrificing quality. [...] # Speculative Decoding - Making Language Models Generate Faster Without Losing Their Minds

Speculative decoding speeds up autoregressive text generation by combining a small draft model with a larger verifier model. This two-step dance slashes latency while preserving quality, an essential trick for efficient LLM inference.

Posted   Updated 

Speculative Decoding

Speculative Decoding

By  Sifal Klioui  

8 min read


## v027: source [6] Understanding AWS Well-Architected Framework | HackerNoon

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** This pillar is a key part of all three pillars .

> mphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions around the world so you can run your business anywhere on Earth without worrying about data center location or distance from customers or partners. Performance Efficiency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your re

> iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your requirements for reliability and cost optimization, then you need to ensure that your application can handle high volumes of data in real-time. The same goes for security: If you want your application to be secure from external threats such as hackers or other intruders (for example), then it's important for them not only to look at their own internal security measures but also make sure they're not vulnerable to attacks from outside sources as well. Cost Optimization Pillar of AWS Well-Architecte

> ons themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions around the world so you can run your business anywhere on Earth without worrying about data center location or distance from customers or partners. Performance Efficiency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your re
...
iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part

> ll three pillars. This means that if you want to meet your re
...
iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your requirements for reliability and cost optimization, then you need to ensure that your application can handle high volumes of data in real-time. The same goes for security: If you want your application to be secure from external threats such as hackers or other intruders (for example), then it's important for them not only to look at their own internal security measures but also make sure they're not vulnerable to attacks from outsid

> re & Development Teams (EA&D), Logistics & Supply Chain Management (L&S), Product Engineering & Operations (PE&O), Technology Partnerships & Partnerships Business Units (TP&PBU). Reliability Pillar of the AWS Well-Architected Framework Reliability is a key component of the AWS Well-Architected Framework. Reliability is defined as “the ability to meet service level agreements (SLAs)” in your cloud environment. The AWS Well-Architected Framework has been created with reliability in mind, with an emphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfol

> e applications. What is the AWS Well-Architected Framework The AWS Well-Architected Framework is a set of principles and best practices that help you design, build, and operate applications on AWS. It helps you build applications that are secure, reliable, performant, cost-effective, and easy to operate. The Well-Architected Framework was developed by the AWS Security Team in collaboration with other teams across the company including Data Center Operations (DCOps), DevOps, Enterprise Architecture & Development Teams (EA&D), Logistics & Supply Chain Management (L&S), Product Engineering & Operations (PE&O), Technology Partnerships & Partnerships Business Units (TP&PBU). Reliability Pillar of

> Understanding AWS Well-Architected Framework Too Long; Didn't Read The AWS Well-Architected Framework is a set of best practices for building Amazon Web …
...
mphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions arou


## v028: source [14] Calmcode - polars: Eager vs Lazy

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** When specific intermediate results are needed immediately .

>  df_intermediate = (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .collect()) We now have an intermediate dataframe that's collected. This is not a lazy dataframe anymore. That means that the dataframe no longer represents actions to be run in the future. It actually represents data now which means that we don't need to re-compute everything when we run; df_intermediate.pipe(remove_bots, max_session_hours=10) You can confirm that the two types of dataframes are indeed different. type(df_intermediate) # polars.eager.frame.DataFrame Feedback Copy URL

Title: Calmcode - polars: Eager vs Lazy
Calmcode - polars: eager vs lazy. # Python Polars Eager Mode. We'v

> are indeed different. type(df_intermediate) # polars.eager.frame.DataFrame Feedback Copy URL

Title: Calmcode - polars: Eager vs Lazy
Calmcode - polars: eager vs lazy. # Python Polars Eager Mode. We've turned all the code that we need into pipeline functions. So the code-base looks like this now;. import polars as pl # First, "read" the data. df = pl.read_csv("wowah_data.csv", parse_dates=False) df.columns = [c.replace(" ", "") for c in df.columns] df = df.lazy() def set_types(dataf): return (dataf.with_columns([ pl.col("guild") != -1, pl.col("timestamp").str.strptime(pl.Datetime, fmt="%m/%d/%y %H:%M:%S"), ])) def sessionize(dataf, threshold=20 * 60 * 1000): return (dataf .sort(["char", "tim

> ing the `max_session_hours` at the end. There's a trick that we can do here though; we can collect an intermediate result! df_intermediate = (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .collect()). We now have an intermediate dataframe that's collected. This is not a lazy dataframe anymore. That means that the dataframe no longer represents actions to be run in the future. It actually represents data now which means that we don't need to re-compute everything when we run;. df_intermediate.pipe(remove_bots, max_session_hours=10). You can confirm that the two types of dataframes are indeed different. type(df_intermediate) # polars.eager.frame.DataFrame.

> (pl.col("session_length").max().over("char") < n_rows)) (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .pipe(remove_bots, max_session_hours=10) .collect()) Speedups by Caching The query we have runs in 7 seconds, which is pretty fast. But it's still a bummer if we need to wait for the entire pipeline to run if we're only interested in changing the max_session_hours at the end. There's a trick that we can do here though; we can collect an intermediate result! df_intermediate = (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .collect()) We now have an intermediate dataframe that's collected. This is not a lazy dataframe

> ows)) (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .pipe(remove_bots, max_session_hours=10) .collect()). ## Speedups by Caching. The query we have runs in 7 seconds, which is pretty fast. But it's still a bummer if we need to wait for the entire pipeline to run if we're only interested in changing the `max_session_hours` at the end. There's a trick that we can do here though; we can collect an intermediate result! df_intermediate = (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .collect()). We now have an intermediate dataframe that's collected. This is not a lazy dataframe anymore. That means that the dataframe no

> Calmcode - polars: Eager vs Lazy polars: eager vs lazy Python Polars Eager Mode 1 2 3 4 5 6 7 8 9 Prev Video Next Video 1. Introduction 2. Read CSV 3. with_columns 4. pipe 5. sort-filter 6. Sessionize 7. Over Expresssions 8. Eager vs Lazy 9. calm We've turned all the code that we need into pipeline functions. So the code-base looks like this now; import polars as pl # First, "read" the data. df = pl.read_csv("wowah_data.csv", parse_dates=False) df.columns = [c.replace(" ", "") for c in df.columns] df = df.lazy() def set_types(dataf): return (dataf.with_columns([ pl.col("guild") != -1, pl.col("timestamp").str.strptime(pl.Datetime, fmt="%m/%d/%y %H:%M:%S"), ])) def sessionize(dataf, threshold=

> Title: Calmcode - polars: Eager vs Lazy
Calmcode - polars: eager vs lazy. # Python Polars Eager Mode. We've turned all the code that we need into pipeline functions. So the code-base looks like this now;. import polars as pl # First, "read" the data. df = pl.read_csv("wowah_data.csv", parse_dates=False) df.columns = [c.replace(" ", "") for c in df.columns] df = df.lazy() def set_types(dataf): return (dataf.with_columns([ pl.col("guild") != -1, pl.col("timestamp").str.strptime(pl.Datetime, fmt="%m/%d/%y %H:%M:%S"), ])) def sessionize(dataf, threshold=20 * 60 * 1000): return (dataf .sort(["char", "timestamp"]) .with_columns([ (pl.col("timestamp").diff().cast(pl.Int64) > threshold).fill_null(True).alias("ts_diff"), (pl.col("char").diff() != 0).fill_null(True).alias("char_diff"), ]) .with_columns([ (pl.col("ts_diff") | pl.col("char_diff")).alias("new_session_mark") ]) .drop(["char_diff", "ts_diff", "new_session_mark"])) def add_features(dataf): return (dataf .with_columns([ pl.col("char").count().over("session").alias("session_length"), pl.col("session").n_unique().over("char").alias("n_sessions_per_char") ])) def remove_bots(dataf, max_session_hours=24): # We're using some domain knowledge. The logger of our dataset should log # data every 10 minutes. That's what this line is based on. n_rows = max_session_hours * 6 return (dataf .filter(pl.col("session_length").max().over("char") < n_rows)) (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .pipe(remove_bots, max_session_hours=10) .collect()). ## Speedups by Caching. The query we have runs in 7 seconds, which is pretty fast. But it's still a bummer if we need to wait for the entire pipeline to run if we're only interested in changing the `max_session_hours` at the end. There's a trick that we can do here though; we can collect an intermediate result! df_intermediate = (df .pipe(set_types) .pipe(sessionize, threshold=20 * 60 * 1000) .pipe(add_features) .collect()). We now have an intermediate dataframe that's collected. This is not a lazy dataframe anymore. That means that the dataframe no longer represents actions to be run in the future. It actually represents data now which means that we don't need to re-compute everything when we run;. df_intermediate.pipe(remove_bots, max_session_hours=10). You can confirm that the two types of dataframes are indeed different. type(df_intermediate) # polars.eager.frame.DataFrame.


## v029: source [5] Introduction to Horizontal Pod Autoscaling in Kubernetes

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** HPA primarily uses CPU and memory metrics .

> The formula Kubernetes uses for this is roughly `desiredReplicas = currentReplicas x (currentMetric / desiredMetric)`.

So if each pod is using 70m and the target is 50m, the HPA will increase the number of pods accordingly to bring the average back down. Conversely, if average usage drops below the target, HPA may scale down to conserve resources. [...] The `averageUtilization`in HPA is based on the requested CPU, not the limit. For example, if each pod requests 100m CPU and the target is set to 50%, then HPA will try to maintain an average CPU usage of 50m per pod. If the actual average usage goes above or below that threshold, the HPA calculates how many replicas would be needed to bring it back in line. The limits field does not affect HPA calculations, it merely caps container usage, but isn’t considered when scaling. [...] The HPA operates as a control loop, a recurring process that monitors performance and adjusts replicas accordingly, and one of several types of controllers in a Kubernetes cluster. At regular intervals, it queries metrics for the pods during its watch. These metrics are typically gathered from the Metrics Server, a lightweight cluster-wide component that provides CPU and memory usage data. HPA then compares the current observed values against a target defined in the HPA configuration. Based on


## v030: source [5] MoE Load Balancing: Token Distribution & Expert Collapse

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** Auxiliary balancing losses are added to encourage the router to spread tokens across experts, ensuring all experts receive a roughly equal share of training tokens .

> t hundreds of thousands of dollars and weeks of time. The investment in understanding and implementing proper load balancing is repaid many times over. The next two chapters address load balancing through loss function design. Auxiliary balancing losses add a penalty term that encourages the router to spread tokens across experts. Router z-loss specifically targets the softmax 's tendency to sharpen into collapse-prone distributions. Together with capacity constraints , these mechanisms enable stable training of MoE models with balanced expert utilization . Summary Link Copied Load balancing ensures that all experts in a Mixture of Experts model receive meaningful training signal and contrib

> ode has derailed training runs, caused wasted compute, and motivated research on keeping experts busy. To train MoE models reliably, you need to understand why they break. Load balancing addresses these problems by so all experts receive a roughly equal share of training tokens. Without explicit balancing mechanisms, MoE models consistently converge to pathological states where only a handful of experts process the l
...
t hundreds of thousands of dollars and weeks of time. The investment in understanding and implementing proper load balancing is repaid many times over. The next two chapters address load balancing through loss function design. Auxiliary balancing losses add a penalty term th

> erstanding and implementing proper load balancing is repaid many times over. The next two chapters address load balancing through loss function design. Auxiliary balancing losses add a penalty term that encourages the router to spread tokens across experts. Router z-loss specifically targets the softmax 's tendency to sharpen into collapse-prone distributions. Together with capacity constraints , these mechanisms enable stable training of MoE models with balanced expert utilization . Summary Link Copied Load balancing ensures that all experts in a Mixture of Experts model receive meaningful training signal and contrib
...
n the discussion Selection toolbar Show comment actions when selecting

> l experts receive a roughly equal share of training tokens. Without explicit balancing mechanisms, MoE models consistently converge to pathological states where only a handful of experts process the large majority of tokens. The remaining experts sit idle, consuming memory and adding model parameters that contribute nothing to the output. This is one of the central paradoxes of MoE training: the architecture is designed to provide more capacity, yet without careful attention to routing dynamics, you often end up with less effective capacity than a simpler dense model. Understanding why this happens and how to measure it is needed before exploring solutions like auxiliary losses in subsequent

> e gating network can develop strong preferences for certain experts while ignoring others. This creates an imbalance that wastes model capacity, causes computational inefficiencies during distributed training , and in extreme cases leads to complete model collapse. This failure mode has derailed training runs, caused wasted compute, and motivated research on keeping experts busy. To train MoE models reliably, you need to understand why they break. Load balancing addresses these problems by so all experts receive a roughly equal share of training tokens. Without explicit balancing mechanisms, MoE models consistently converge to pathological states where only a handful of experts process the l

> tion, just as MoE training requires explicit balancing mechanisms. Detecting Collapse Link Copied Collapse can be detected by monitoring expert utilization during training. A healthy MoE layer shows all experts receiving tokens in roughly equal proportions, with natural fluctuations based on the content of each batch . A collapsing layer shows increasing concentration in a small number of experts, with the trend persisting across batches rather than averaging out over time. The warning signs include: Monotonically increasing utilization for a subset of experts across consecutive batches Near-zero routing probabilities for some experts that persist and worsen over time Decreasing entropy in t

> Jan 4, 2026 ... Top-k routing selects the most relevant experts for each token, allowing sparse computation while maintaining model capacity. By activating only ...
...
e gating network can develop strong preferences for certain experts while ignoring others. This creates an imbalance that wastes model capacity, causes computational inefficiencies during distributed training , and in extreme cases leads to complete model collapse. This failure mode has derailed training runs, caused wasted compu


## v031: source [11] Filtered Approximate Nearest Neighbor Search in Vector Databases: System Design and Performance Analysis

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** From the entry point inherited from the layer above, the algorithm explores a specified number of candidate neighbors, controlled by the `ef_search` parameter .

> edily traverses the graph elements in the current layer until a nearest neighbor is reached, at which point it descends to the next layer below. This ”zoom-in” strategy allows the algorithm to ignore the vast majority of distance computations. Upon reaching the base layer, a candidate priority queue is maintained to track the nearest neighbors found. The size of this queue is controlled by the parameter e ​ f s ​ e ​ a ​ r ​ c ​ h ef_{search} , which serves as a tunable trade-off between search latency and recall quality. Recall@k serves as the primary metric for evaluating the accuracy of the approximate search. It measures the proportion of the true nearest neighbors that are successfully 

> f_{search} HNSW: Candidate queue size during search n p ​ r ​ o ​ b ​ e n_{probe} IVFFlat: Number of clusters (centroids) to search 3.3 Indexing and Search Quality The k k -NN problem involves scanning through the entire set of vectors while maintaining a record of the k k -nearest neighbors found thus far. This exhaustive search requires the distance calculation between all N N vectors with the query vector, resulting in a time complexity of O ⁡ ( N ​ d ) O(Nd) for a dataset of N N vectors. Although polynomial, this approach demands substantial computational resources, especially for high-workload systems with large vector collections. To address that, ANNS algorithms have been developed to

> raversal robustness against pruning efficiency. 7.2.2 Impact of k k Figure 14 analyzes the relationship between the number of requested nearest neighbors ( k k ) and system recall. Given that search parameters (such as efSearch or nprobe ) were held constant, the raw size of the candidate pool generated by the index remains static. As k k increases, the system must extract a larger number of valid results from this fixed-size candidate set. This leads to a systematic decrease in recall, as the probability of the fixed set containing k k valid neighbors diminishes. This effect is particularly pronounced in pgvector ’s HNSW implementation using post-filtering, except when recall jumps to 1.0 a

> ness stems from a layered algorithmic strategy within the search engine itself. Figure 13 : QPS–Recall curves for different segment sizes in Milvus. Dual-Pool Graph Traversal. The most critical differentiator is Knowhere’s handling of the candidate queue during graph traversal. Standard FAISS HNSW implementations use a single priority queue where filtered (invalid) nodes compete for slots with valid nodes. At high filter rates (e.g., 90 % 90\% filtered out), the search beam becomes saturated with invalid navigation nodes, causing recall to plummet. Knowhere addresses this by implementing a Dual-Pool strategy ( NeighborSetDoublePopList ). It maintains two separate priority queues during trave

> tor). Systematizes generic filtering (Pre/Post/Runtime) and investigates how architectural choices (algorithmic adaptability, query planning) override raw algorithmic performance. Shi et al. Shi et al. (2025) Unified Benchmark : Focuses on robustness and fairness. Establishes a standardized tuning protocol and classification of strategy families (Filter-then, Search-then, Hybrid) to mitigate implementation bias. Li et al. Li et al. (2025) Component Taxonomy : Focuses on internal index levers. Analyzes performance variability through specific components like pruning heuristics, entry-point selection, and edge-filter costs. Iff et al. Iff et al. (2025) Algorithm Survey : Focuses on specialized

> alyzes performance variability through specific components like pruning heuristics, entry-point selection, and edge-filter costs. Iff et al. Iff et al. (2025) Algorithm Survey : Focuses on specialized/fusion methods. Benchmarks state-of-the-art algorithms (ACORN, Filtered-DiskANN) specifically on Transformer-based embeddings. Dataset Model This Work Relational (IMDb) : Two tables (Movies, Reviews) with 768d text embeddings and several real-world attributes. Has 1-to-many foreign key between tables, can be used for ANNS with JOIN-filtering. Shi et al. Shi et al. (2025) Real-World Curated : Selection of diverse datasets, unified into a single harness to test general robustness across varying d

> ANNS + Post-filtering: In this plan, the vector search on index is executed first. For HNSW, this involves populating a queue of size e​fs​e​a​r​c​hef\_{search}, while for IVFFlat, it involves probing npn\_{p} clusters. Selection predicates are subsequently applied to the tuples returned by the index scan. Below is an illustrative plan for a query with r=9.5r=9.5 and k=20k=20 using the HNSW index: [...] Increasing the HNSW construction parameter MM (and implicitly efConstruction) significantly increases the index building time in pgvector and FAISS, as shown in Figure 9. Although Milvus demonstrates invariance to construction parameters, this also results from its hybrid architecture (Section 7.2.7). HNSW inherently incurs higher construction costs with larger MM values, as internal vector searches for node insertion become computationally expensive. This increase in graph density yields only [...] into one. Below we will discuss the details of some commonly implemented ANNS algorithms: Inverted File Index, which is a partition-based algorithm, and HNSW which is graph-based algorithm.


## v032: source [6] GPTQ vs AWQ for LLM Weight Quantization · Open Inference Review

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** This pre-scaling amplifies their values, effectively preserving their precision and minimizing quantization error where it matters most, without actually keeping them at a higher bit-width .

>  values after quantizing, instead it changes how the weights are expressed in the first place, through the per-channel scaling described above, so that the rounding [...] Keeping those salient weights at higher precision while dropping everything else to 4-bit would work, but it breaks the clean, uniform memory layout that makes 4-bit inference fast on GPUs. So AWQ does something more clever: before quantization even happens, it rescales the salient channels with a per-channel scaling factor, math that's exactly reversible, and folds that scaling back into the stored weights at inference time. Every weight ends up at 4-bit, but the salient ones have been [...] ## The mechanical difference th

>  be. It would be easy to assume the biggest weights matter most, but AWQ's premise is that a channel driving big activations determines salience more than whatever weight magnitude sits on it. Keeping those salient weights at higher precision while dropping everything else to 4-bit would work, but it breaks the clean, uniform memory layout that makes 4-bit inference fast on GPUs. So AWQ does something more clever: before quantization even happens, it rescales the salient channels with a per-channel scaling factor, math that's exactly reversible, and folds that scaling back into the stored weights at inference time. Every weight ends up at 4-bit, but the salient ones have been repositioned in

> , and the gap between the two methods varies depending on model scale and task domain. Throughput benchmarks: why the inference kernel matters more than the format label A JarvisLabs benchmark from January 2026, run on Qwen2.5-32B-Instruct on an H200 GPU, makes a point that's easy to miss if you only look at the quantization method's name. The FP16 baseline set a throughput reference point, with higher Pass@1 on code generation. AWQ without the Marlin kernel managed only 67 tokens per second, slower than FP16, despite using a quarter of the memory. Add the Marlin kernel to that same AWQ model and throughput jumped to 741 tokens per second , a substantial multiple of improvement from the kern

> GPTQ vs AWQ for LLM Weight Quantization · Open Inference Review Skip to content What this covers What GPTQ does: second-order optimization applied layer by layer The mechanical difference that determines everything downstream: Hessian correction vs. activation-aware scaling Throughput benchmarks: why the inference kernel matters more than the format label A 70B parameter model in FP16 needs 140GB of VRAM just to sit in memory, which puts it out of reach for anyone without a rack of A100s. Quantize it to 4-bit and that number drops to roughly 35-40GB, small enough to load on a single RTX 4090 or one A100. That drop, on the order of 75% off the original size, comes at a cost of maybe 1-5% in q

> lunt: most weights in a transformer layer barely matter, and a small slice, something like 1%, accounts for most of the damage when quantization goes wrong. Finding that 1% is harder. AWQ doesn't look at the weights themselves to decide what's important, it looks at activations. During a calibration pass, the algorithm tracks which input channels consistently produce large activation values, and treats those channels as salient regardless of how large or small the corresponding weights happen to be. It would be easy to assume the biggest weights matter most, but AWQ's premise is that a channel driving big activations determines salience more than whatever weight magnitude sits on it. Keeping

> bration data's style of prompt and shakier outside it. AWQ, because it's measuring activation statistics rather than fitting to output values, doesn't carry that same overfitting risk in the same way, since it's describing a general property of the channels rather than matching a specific target. Accuracy benchmarks at 70B scale, and where AWQ leads and GPTQ holds On the Open LLM Leaderboard V2 with Llama-3.1, a paper from Red Hat AI and IST Austria found AWQ scoring an average of 27.40 on Llama-3.1-8B-Instruct against GPTQ's 26.53, with the unquantized base model at 27.62. AWQ scored clearly higher on IFEval (78.25 vs. 76.30) and GPQA (5.21 vs. 4.04), while GPTQ actually came out slightly a

> Past that similarity, the two diverge sharply in when they intervene. GPTQ works after the fact. It quantizes a weight, measures the error that move just introduced, and pushes that error into the weights that haven't been touched yet, a correction applied directly to weight values. AWQ works before the fact. It never corrects weight values after quantizing, instead it changes how the weights are expressed in the first place, through the per-channel scaling described above, so that the rounding [...] Keeping those salient weights at higher precision while dropping everything else to 4-bit would work, but it breaks the clean, uniform memory layout that makes 4-bit inference fast on GPUs. So AWQ does something more clever: before quantization even happens, it rescales the salient channels with a per-channel scaling factor, math that's exactly reversible, and folds that scaling back into the stored weights at inference time. Every weight ends up at 4-bit, but the salient ones have been [...] ## The mechanical difference that determines everything downstream: Hessian correction vs. activation-aware scaling

Both algorithms land in the same broad category, W4A16: weights stored in INT4, activations left in FP16 during inference. That shared design is what makes a head-to-head comparison fair in the first place, and it's why both methods beat naive rounding by a wide margin on speed and memory alike.


## v033: source [4] DPO vs RLHF: Comparison and When to Use Each | Mercor

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** Reward models can also be "exploited" by the policy in ways that are hard to detect .

> red less than 2% of the pretraining compute used for GPT-3 . The real cost is often in the human expertise needed, not the technology. Stability DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. Hugging Face's Transformer Reinforcement Learning library, which now ships a dedicated DPO trainer, openly describes RLHF as a complex and often unstable procedure. While DPO removes a whole category of failure, it i

> pler stack, have offline preference data already, or lack the RL expertise to manage PPO. Plus, it slots cleanly into a standard fine-tuning workflow.

For a closer look, explore how DPO works.

## When to use DPO vs. RLHF [...] ### Stability

DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without tra

> stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without training a separate reward model or running reinforcement learning (RL). It takes pairs of responses, one preferred and one rejected, and adjusts the model directly so the preferred response becomes more likely.

## What is RLHF (Reinforcement Learning From Human Feedback)?

> e wrong requests instead of just predicting the next token. What's the difference between DPO and RLHF? The main difference between DPO vs. RLHF is the presence of a reward model. RLHF trains one as a separate stage and then optimizes the policy against it with RL. DPO consolidates both steps into a single loss based on preference pairs. Everything else flows from that one structural decision. The following table compares RLHF and DPO across several key axes: DPO RLHF Cost One reference model, lower compute, simpler stack Three models in play, more compute, more engineering Stability Closer to standard supervised fine-tuning, easier to stabilize RL tuning is sensitive and can be unstable Dat

>  model training: Humans compare pairs of model responses and choose the better one. The reward model learns those preferences so it can score future responses automatically. Reinforcement learning (usually PPO): The language model generates new responses, the reward model evaluates them, and PPO adjusts future behavior based on those scores. A Kullback–Leibler penalty keeps the policy close to the original SFT model. This approach is useful when you need to generate fresh responses during training, reuse the reward model across experiments, or optimize for more complex objectives than simple preference pairs. The trade-off is added complexity: RLHF requires multiple models and a set of hyper

> ng, reuse the reward model across experiments, or optimize for more complex objectives than simple preference pairs. The trade-off is added complexity: RLHF requires multiple models and a set of hyperparameters that can be difficult to tune. The DPO approach: optimizing preferences directly DPO trains directly on the same chosen and rejected response pairs without first building a separate reward model. During training, it compares how the policy and a frozen reference model score each response, then adjusts the policy so the preferred response becomes more likely and the rejected response becomes less likely. DPO's key insight is that it can learn directly from human preference data without

> DPO still depends on high-quality human preference data and a frozen reference model during training. What it removes is the separate reward model and the RL loop, resulting in a simpler training pipeline.

DPO is therefore a good choice when you want a simpler stack, have offline preference data already, or lack the RL expertise to manage PPO. Plus, it slots cleanly into a standard fine-tuning workflow.

For a closer look, explore how DPO works.

## When to use DPO vs. RLHF [...] ### Stability

DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without training a separate reward model or running reinforcement learning (RL). It takes pairs of responses, one preferred and one rejected, and adjusts the model directly so the preferred response becomes more likely.

## What is RLHF (Reinforcement Learning From Human Feedback)?


## v034: source [1] What’s new in Python 3.15

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** The biggest changes in Python 3.15 include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds .

> hon 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports , frozendict and sentinel builtins, UTF-8 as the default encoding , unpacking in comprehensions , and a stable ABI for free-threaded builds . The library changes include a new profiling package with Tachyon , a high-frequency statistical sampling profiler, more color in command-line output, as well as the usual deprecations and removals, and improvements in user-friendliness and correctness. This article doesn’t attempt to provide a complete specification of all new features, but instead gives a

> ation. Please donate. Last updated on Nov 14, 2026 (09:43 UTC). Found a bug ? Created using Sphinx 9.1.1.

The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling package with Tachyon, ...
...
What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hugo van Kemenade This article explains the new features in Python 3.15, compared to 3.14. Pyth

>  standard library. The biggest changes include lazy imports 
...
hon 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports , frozendict and sentinel builtins, UTF-8 as the default encoding , unpacking in comprehensions , and a stable ABI for free-threaded builds . The library changes include a new profiling package with Tachyon , a high-frequency statistical sampling profiler, more color in command-line output, as well as the usual deprecations and removals, and improvements in user-friendliness and correctness. This article doesn’t attempt to provide 

> he C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling package with Tachyon, ...
...
What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hu

> res: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling packa

>  store has removed trust. (Contributed by Christian Heimes in gh-160040 for CVE 2026-115557 .) Table of Contents What’s new in Python 3.15 Summary – Release highlights New features PEP 810 : Explicit lazy imports PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 799 : A dedicated profiling package Tachyon: High-frequency statistical sampling profiler PEP 831 : Frame pointers enabled by default PEP 798 : Unpacking in comprehensions PEP 829 : Package startup configuration files PEP 803 : Stable ABI for free-threaded builds PEP 788 : Protecting the C API from interpreter finalization Improved error messages Other language changes Default interactive shell New modul


## v035: source [3] AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** AWQ proposes searching for the optimal per-channel scaling by observing the activation, not the weights .

> on . Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optimal per-channel scaling that protects the salient weights by observing the activation, not weights. AWQ does not rely on any backpropagation or reconstruction, so it can well preserve LLMs' generalization ability on different domains and modalities, without overfitting to the calibration set ; it also does not rely on any data layout reordering, maintaining the hardware efficiency. AWQ outperforms existing work on various language modeling, common sense QA, and domain-specific benchmarks. Thanks 

> Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization. Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optimal per-channel scaling that protects the salient weights by observing the activation, not weights. AWQ does not rely on any backpropagation or reconstruction, so it can well preserve LLMs' generalization ability on different domains and modalities, without overfitting to the calibration set; it also does not rely on any data layout reordering, maintaining the hardware efficiency. AWQ out

> domains and modalities and achieves superior performance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization . Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optim

>  the latest CLI? curl -LsSf https://hf.co/cli/install.sh | bash Models citing this paper 66 Browse 66 models citing this paper Datasets citing this paper 2 Spaces citing this paper 21 Browse 21 spaces citing this paper Collections including this paper 17

Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization. Our method is based on the observation that weights are not equally important: protec

> erformance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization . Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optim
...
Paper page - AWQ: Activation-aware Weight

> at weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optim
...
Paper page - AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration Papers arxiv:2306.00978 Copy markdown AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration Published on Jun 1, 2023 Upvote 17 +9 Authors: Ji Lin , Jiaming Tang , Haotian Tang , Shang Yang , Xingyu Dang , Song Han Abstract Activation-aware Weight Quantization (AWQ) is a hardware-friendly method for low-bit quantization of large language models that preserves generalization across domains and modalities and achieves super


## v036: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** If `k1` is set to 0, term frequency has no effect beyond whether the term is present or not.

> three ideas: term frequency with saturation, IDF, and length normalisation Read the full formula and map each part to one of those three ideas Describe why k1 caps a term's contribution and what b=0 and b=1 mean Use the Lucene defaults (k1=1.2, b=0.75) as a starting point, not a superstition Score a small corpus fully by hand, watching IDF, saturation and the length factor interact Explain the inverted index and why the sparse leg of a hybrid stack is effectively free to run Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch Choose BM25, embeddings or hybrid per query type, with honest failure modes for each Fuse BM25 with dense retrieval using RRF instead of

> even scoring every candidate. No model inference, no matrix multiplication, no GPU anywhere on the query path: this is the structural reason the sparse leg of your hybrid stack is effectively free. BM25 in code: Python and Elasticsearch # bm25s_demo.py elasticsearch_settings.json Copy # pip install bm25s import bm25s corpus = [ "pgvector adds vector similarity search to Postgres" , "HNSW is the default index in most vector databases" , "BM25 ranks documents by term frequency and rarity" , "Error E4022 means the index build ran out of memory" , ] # Tokenise and index: stemming folds 'ranks' and 'ranking' together retriever = bm25s.BM25() retriever.index(bm25s.tokenize(corpus, stemmer = None )

> , OpenSearch, Lucene and effectively every full-text search box that just works. And in 2026 it is not legacy. It is one half of every serious hybrid retrieval stack, the half that never needs a GPU, never needs retraining, and never hallucinates a synonym. We explained the dense leg of retrieval in our HNSW deep dive . This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. By the end you will be able to: Read the BM25 formula and say what every symbol is doing there Explain term-frequency saturation and length normalisation from intuition, not memory Say what k1 and b control, what th

> cing classic TF-IDF scoring. Since then, every default full-text search you have shipped has been a BM25 search, whether you knew it or not. The reasons it survived the neural wave are practical, not sentimental. BM25 needs no training data, so it cannot drift when your domain changes. It runs on CPUs at interactive speed over millions of documents. Its scores are explainable term by term, which auditors and debugging sessions both love. And on the query types that dominate real search logs, exact identifiers, names and domain jargon, it remains brutally hard to beat. The intuition in three ideas # Strip the formula away and BM25 is three common-sense claims about relevance, each fixing a fa

> b + b·|D|/avgdl) piece inflates the denominator for documents longer than average, applying the length handicap. Two knobs, k1 and b , and each deserves its own section, because they answer the two questions every search tuner eventually asks: how much should repetition matter, and how much should length matter? The saturation curve: what k1 really does # Set aside length normalisation for a moment (that is b = 0 ) and the frequency part of the formula becomes f·(k1+1) / (f + k1) . Watch what that does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would cont

> 100; BM25 caps the whole curve below k1 + 1 = 2.2. This is term-frequency saturation , and it is the single most important behaviour in the formula. The second occurrence of a term is worth a lot; the tenth adds little; the hundredth adds almost nothing. A document stuffed with a keyword gains essentially nothing over one that mentions it a handful of times, which is why BM25 killed the 1990s trick of invisible keyword walls. k1 is the shape of that curve. Lower it toward zero and the score barely cares whether a term appears once or fifty times, so matching at all is what counts; this suits short fields like titles. Raise it and repetition keeps paying for longer. That can suit long technic

> Your embeddings fumble error codes, SKUs and names, and the algorithm that catches them was published in 1994. How BM25 scores relevance, what k1 and b actually do, and why every serious retrieval stack still runs it next to vectors. That is exactly why they fumble the queries where meaning is not the point: exact codes, product SKUs, function names, rare names. And in 2026 it is not legacy. This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. * Say what `k1` and `b` control, what the defaults are, and when touching them is justified. * Run BM25 in Python with bm25s and tune it in Elasticsearch. * Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation. * Describe why k1 caps a term's contribution and what b=0 and b=1 mean. * Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch.


## v037: source [17] CAP Theorem in Distributed Systems

**Question (cap-theorem):** What does the CAP theorem say about distributed data stores?

**Sentence:** Other examples include MongoDB (with strong consistency settings) and HBase .

> munication breakdowns between nodes. Database Categories Based on CAP Theorem CP (Consistency and Partition Tolerance) Databases CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include: MongoDB (with strong consistency settings): Type: NoSQL (Document-based) CAP Preference: CP Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency. HBase : Type: NoSQL (Column-family based) CAP Preference: CP Rationale: HBase employs a master-slave architecture that favors consistency, even if it means rejecting some requests during partitions

>  between nodes.

## Database Categories Based on CAP Theorem

### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include:

MongoDB (with strong consistency settings):

 Type: NoSQL (Document-based)
 CAP Preference: CP
 Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.

HBase: [...] Skip to content



# Navigating the CAP Theorem: A Guide to Selecting the Right Database

 Prachi Kothiyal

#### Jump to

The CAP theorem, a fundamental concept in distributed systems,

> consistency settings):

 Type: NoSQL (Document-based)
 CAP Preference: CP
 Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.

HBase: [...] Skip to content



# Navigating the CAP Theorem: A Guide to Selecting the Right Database

 Prachi Kothiyal

#### Jump to

The CAP theorem, a fundamental concept in distributed systems, posits that it’s impossible to simultaneously achieve Consistency (C), Availability (A), and Partition Tolerance (P) in a distributed database system. This principle plays a crucial role in guiding developers and architects in selecting the most appropriate database for their specific needs.

> ch as financial services, banking, or e-commerce order processing. CA (Consistency and Availability) Databases CA systems maintain consistency and availability but struggle with partition tolerance. These databases are suitable for environments where partitions are rare or non-existent. Examples include: MySQL (single-node setup): Type: Relational (SQL) CAP Preference: CA Rationale: In single-node configurations, MySQL maintains strong consistency and availability but doesn’t handle partitions due to its non-distributed nature. PostgreSQL (single-node configuration): Type: Relational (SQL) CAP Preference: CA Rationale: Similar to MySQL, PostgreSQL ensures consistency and availability in sing

> tolerance, potentially sacrificing consistency by returning stale or conflicting data. Examples include: Cassandra : Type: NoSQL (Column-family based) CAP Preference: AP Rationale: Cassandra prioritizes high availability and resilience to network issues, allowing for eventual consistency. Amazon DynamoDB : Type: NoSQL (Key-value) CAP Preference: AP Rationale: DynamoDB favors availability and partition tolerance, offering eventual consistency by default with options for strongly consistent reads. Riak : Type: NoSQL (Key-value) CAP Preference: AP Rationale: Riak focuses on maintaining system availability during partitions, allowing temporary data conflicts. AP systems are ideal for application

> ue to its non-distributed nature. PostgreSQL (single-node configuration): Type: Relational (SQL) CAP Preference: CA Rationale: Similar to MySQL, PostgreSQL ensures consistency and availability in single-node setups but lacks partition tolerance. CA systems are well-suited for mission-critical applications like financial systems or enterprise environments where network reliability can be assumed. AP (Availability and Partition Tolerance) Databases AP systems prioritize availability and partition tolerance, potentially sacrificing consistency by returning stale or conflicting data. Examples include: Cassandra : Type: NoSQL (Column-family based) CAP Preference: AP Rationale: Cassandra prioritiz

> 1. Consistency (C): All nodes in the system see the same data simultaneously, ensuring data accuracy.
2. Availability (A): The system remains operational and responsive, even if some nodes fail.
3. Partition Tolerance (P): The system continues to function despite network partitions or communication breakdowns between nodes.

## Database Categories Based on CAP Theorem

### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include:

MongoDB (with strong consistency settings):

 Type: NoSQL (Document-based)
 CAP Preference: CP
 Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.

HBase: [...] Skip to content



# Navigating the CAP Theorem: A Guide to Selecting the Right Database

 Prachi Kothiyal

#### Jump to

The CAP theorem, a fundamental concept in distributed systems, posits that it’s impossible to simultaneously achieve Consistency (C), Availability (A), and Partition Tolerance (P) in a distributed database system. This principle plays a crucial role in guiding developers and architects in selecting the most appropriate database for their specific needs.


## v038: source [5] FlashAttention: Making Attention 7x Faster Without Sacrificing Accuracy

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** The computation proceeds in a double-loop over blocks of K/V and Q/O .

> he introduction of the Transformer. Alas, as the German saying goes, “Besser spät als nie”, better late than never. Let’s see how FlashAttention fixes this mess. FlashAttention Under the hood, FlashAttention uses 3 tricks, (1) Tiling, (2) Recomputation and (3) kernel fusion. Let’s take a look at how these work next. Tiling The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer

> atest Discussions Ready for more? Subscribe © 2026 Samuel Flender · Privacy ∙ Terms ∙ Collection notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.

The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works:

> s is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: FlashAttention, which computes the attention scores O block by block, without requiring to keep the entire attention matrix in memory. Green blocks are stored on HBM and orange blocks on SRAM. At first, it may be a bit surprising that tiling works for softmax, because softmax requires the knowledge of all inputs for its denominator. Luckily, there is a mathematical trick cal

> e block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: [...] where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout.

Importantly, even though the inputs and outputs are of dimension Nxd, the intermediate steps (i.e. the attention matrix) are all of dimension NxN, which introduces a memory footprint that scales quadratically with sequence length. [...] ```
softmax( [A,B] ) = [ a softmax(A) + b softmax(B) ] 
```

where a and b are simply some extra statistics w

> ntion implementation by 7.6x runtime! This was an enormous breakthrough which not only enabled much faster models but also paved the way for even faster attention implementations. FlashAttention was not just an epsilon-improvement, it was a rare paradigm shift, and we’re just beginning to see its implications. Let’s take a look at how it works. Machine Learning Frontiers is a reader-supported publication. To receive new posts and support my work, consider becoming a free or paid subscriber. Subscribe The problem with attention Attention computation steps in standard implementations. From Tri’s presentation . As a very brief reminder, self-attention is a sequence-to-sequence operation that ta

> cribe The problem with attention Attention computation steps in standard implementations. From Tri’s presentation . As a very brief reminder, self-attention is a sequence-to-sequence operation that takes as input three matrices (that are derived from the input token sequence using projections), K, the “key” matrix, Q, the “query” matrix, V, the “value” matrix, all of which have dimension N x d (sequence length x attention dimension). The output is given by O = AV = Dropout(Softmax(Mask(QK^T)))V, where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout. Importantly, even though the inputs and outputs are o

> The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: [...] where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout.

Importantly, even though the inputs and outputs are of dimension Nxd, the intermediate steps (i.e. the attention matrix) are all of dimension NxN, which introduces a memory footprint that scales quadratically with sequence length. [...] ```
softmax( [A,B] ) = [ a softmax(A) + b softmax(B) ] 
```

where a and b are simply some extra statistics we can compute and store as we move through the blocks. This is also known as a “streaming softmax”, contrasting it from a traditional softmax where the entire input is given at once.

(If my math is right, then a and b are


## v039: source [6] xiuqi-zhu/dpo-ppo-rlhf-reward-modeling

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** DPO optimizes preferences directly against a reference policy without an explicit RL loop .

> d_model Use python scripts/<script>.py --help for options (sample counts, skipping baseline, etc.). PPO vs DPO (short) DPO optimizes preferences directly against a reference policy without an explicit RL loop; it is simpler and stable for modest budgets. PPO-based RLHF typically uses a learned reward model to score on-policy rollouts and updates the policy with PPO; it is more flexible but heavier to tune. The reward model you train here is the same kind of scorer that would supply non-stationary rewards during PPO RLHF (with KL penalties and reward normalization as in standard pipelines). License Educational / research use. Third-party models and datasets follow their respective licenses. A

> s You can’t perform that action at this time.
...
d_model Use python scripts/<script>.py --help for options (sample counts, skipping baseline, etc.). PPO vs DPO (short) DPO optimizes preferences directly against a reference policy without an explicit RL loop; it is simpler and stable for modest budgets. PPO-based RLHF typically uses a learned reward model to score on-policy rollouts and updates the policy with PPO; it is more flexible but heavier to tune. The reward model you train here is the same kind of scorer that would supply non-stationary rewards during PPO RLHF (with KL penalties and reward normalization as in standard pipelines). License Educational / research use. Third-party model

> rd model (writes tokenizer + weights under ./outputs/reward_model ): python scripts/train_reward_model.py --output-dir ./outputs/reward_model 2. Run DPO on a separate smaller base model (default Qwen/Qwen2.5-0.5B ), then compare a few eval prompts with the frozen reference model: python scripts/train_dpo.py --reward-model-path ./outputs/reward_model 3. Analyze reward spread across diverse generations and run fixed bias probes: python scripts/analyze_rewards.py --reward-model-path ./outputs/reward_model Use python scripts/<script>.py --help for options (sample counts, skipping baseline, etc.). PPO vs DPO (short) DPO optimizes preferences directly against a reference policy without an explicit

> scorer that would supply non-stationary rewards during PPO RLHF (with KL penalties and reward normalization as in standard pipelines). License Educational / research use. Third-party models and datasets follow their respective licenses. About train a preference reward model, run DPO fine-tuning, and compare direct optimization with classical PPO-style RLHF pipelines. Resources Readme Activity Stars 1 star Watchers 0 watching Forks 0 forks Report repository Releases Packages Contributors Languages You can’t perform that action at this time.
...
d_model Use python scripts/<script>.py --help for options (sample counts, skipping baseline, etc.). PPO vs DPO (short) DPO optimizes preferences direc

>  actions menu Latest commit History 1 Commit 1 Commit Folders and files Name Name Last commit message Last commit date reward_modeling reward_modeling scripts scripts .gitignore .gitignore README.md README.md pyproject.toml pyproject.toml requirements.txt requirements.txt View all files Repository files navigation DPO, PPO, and RLHF — Reward Modeling (simple demo) Small, self-contained project that trains a preference reward model on PKU-SafeRLHF , runs optional RewardBench checks, fine-tunes a policy with DPO ( TRL ), and includes lightweight analysis (response diversity scoring + bias probes). It is meant as a compact codebase for experiments, not a production RLHF stack. Layout Path Role 

> policy with DPO ( TRL ), and includes lightweight analysis (response diversity scoring + bias probes). It is meant as a compact codebase for experiments, not a production RLHF stack. Layout Path Role reward_modeling/config.py Default model names and sample sizes reward_modeling/data.py Preference / DPO dataset loading reward_modeling/reward.py Reward model, training helper, evaluations reward_modeling/generation.py Chat-template generation reward_modeling/analysis.py Novelty-style scoring, plots, bias probes scripts/train_reward_model.py End-to-end reward training + eval scripts/train_dpo.py DPO run + before/after reward scores scripts/analyze_rewards.py Diversity + bias experiments Setup cd

> train a preference reward model, run DPO fine-tuning, and compare direct optimization with classical PPO-style RLHF pipelines.
...
GitHub - xiuqi-zhu/dpo-ppo-rlhf-reward-modeling: train a preference reward model, run DPO fine-tuning, and compare direct optimization with classical PPO-style RLHF pipelines. · GitHub Skip to content You signed in with another tab or window. Reload to refresh your session. You signed out in another tab or window. Reload to refresh your session. You switched accounts


## v040: source [1] What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** Tool Call Loops: A common failure is when the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer .

>  step's output feeds the next. Unlike ReAct, the sequence is determined at design time rather than dynamically at inference time. See prompt chaining for a direct comparison. Failure modes in ReAct agents ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference. Reasoning trace drift is a

> ructure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results

>  it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.

> der_id="8842"). Observation: Order 8842, placed 2026-06-10, status: Shipped, carrier: FedEx, tracking: 794687. Thought: I have the status. The order has shipped. Answer: Order 8842 shipped on June 10th via FedEx with tracking number 794687. Each step is visible in the model's context, creating an interpretable reasoning trail. How the Thought-Action-Observation cycle works The ReAct loop is powered by function calling capabilities in modern LLMs combined with a prompting structure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular too

> xplicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then generates the next Thought based on the updated context. The explicit Thought step is the key differentiator from simpler tool-using patterns. A model that calls tools without generating explicit reasoning may select tools correctly on straightforward tasks but struggles on tasks requiring multi-step logic or error recover

> ol-using patterns. A model that calls tools without generating explicit reasoning may select tools correctly on straightforward tasks but struggles on tasks requiring multi-step logic or error recovery. When the Thought is explicit, the model can recognize inconsistencies in prior observations, decide to retry a failed action with different parameters, or determine that it has reached a dead end and should fall back to a different strategy. ReAct vs other agent architectures ReAct is not the only agent architecture. Understanding when to use it requires contrast with alternatives: Plan-and-Execute: A two-phase approach where the model first generates a complete plan and then executes each st

> The ReAct agent pattern (short for Reasoning and Acting) is an LLM prompting and inference architecture in which the model alternates between generating explicit reasoning traces ("Thought" steps) and executing tool calls ("Action" steps), with the results of those tool calls ("Observation" steps) fed back into the model's context before the next reasoning step. This interleaved loop continues until the model determines it has sufficient information to produce a final answer. First described in [...] The ReAct loop is powered by function calling capabilities in modern LLMs combined with a prompting structure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.


## v041: source [5] Python Free-Threading Guide

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** With the acceptance of PEP 779 ("Criteria for Supported Status for Free-Threaded Python") in June 2025, the free-threaded build transitioned from experimental to officially supported in Python 3.14 , , , , , , .

> ython development environment and getting code working under the free-threaded build. Lysandros Nikolaou and Nathan Goldbaum presented a talk at PyCon 2025 based on content covered by this guide. You can see a recording of the talk on YouTube . Status of Free-Threaded Python # After the acceptance by the Python Steering Council of PEP 703 - Making the Global Interpreter Lock Optional in CPython , CPython 3.13 shipped an experimental free-threaded build. With the acceptance of PEP 779 - Criteria for supported status for free-threaded Python , the free-threaded interpreter is no longer considered experimental starting in Python 3.14, although it is not yet the default interpreter build. Work i

> th CPython from other languages. September 25, 2026 July 10, 2024

After the acceptance by the Python Steering Council of PEP 703 - Making the Global Interpreter Lock Optional in CPython, CPython 3.13 shipped an experimental free-threaded build. With the acceptance of PEP 779 - Criteria for supported status for free-threaded Python, the free-threaded interpreter is no longer considered experimental starting in Python 3.14, although it is not yet the default interpreter build. [...] Work is underway across the ecosystem to update packages to support free-threaded Python alongside improvements to thread safety guarantees, testing, and documentation.

## Install free-threaded Python#

The follo

> for supported status for free-threaded Python , the free-threaded interpreter is no longer considered experimental starting in Python 3.14, although it is not yet the default interpreter build. Work is underway across the ecosystem to update packages to support free-threaded Python alongside improvements to thread safety guarantees, testing, and documentation. Install free-threaded Python # The following sections describe how to install free-threaded Python, run it, and verify the GIL is disabled. Installing Free-Threaded Python Running Python with the GIL Disabled Why is free-threaded Python exciting? # We've put together a few example multithreaded Python applications where free-threaded P

> Python Free-Threading Guide Skip to content Python Free-Threading Guide # Free-threaded CPython is here! Purpose of this site # This website serves as a centralized resource for Python package maintainers, as well as end users, interested in supporting or experimenting with free-threaded Python. It also tracks the compatibility status of packages that include native code here: Free-threading Python Compatibility Status Tracker It offers documentation and guidance for setting up a free-threaded Python development environment and getting code working under the free-threaded build. Lysandros Nikolaou and Nathan Goldbaum presented a talk at PyCon 2025 based on content covered by this guide. You 

> cking issues related to support for free-threaded Python across the ecosystem. About this site # This site is maintained primarily by Quansight Labs, where a team is working together with the Python runtime team at Meta and stakeholders across the ecosystem to jumpstart work on converting the libraries that make up the scientific Python and AI/ML stacks to work with the free-threaded build of CPython 3.13. Additionally, that effort will look at libraries like PyO3 that are needed to interface with CPython from other languages. September 25, 2026 July 10, 2024

After the acceptance by the Python Steering Council of PEP 703 - Making the Global Interpreter Lock Optional in CPython, CPython 3.13

> ct the option that best describes you: I am writing a Python script or application that uses Python libraries I don't maintain You should start experimenting with free-threaded Python once the libraries you depend on advertise support for free-threading. See the tracking table for more details about the status of free-threaded support in Python libraries. If your dependencies advertise free-threaded support, good news! If you do not use the threading module and do not plan to, then you're done and you can safely declare support for running your project on the free-threaded build. If you would like to use the threading module to improve the performance of your project, you should read the doc

> After the acceptance by the Python Steering Council of PEP 703 - Making the Global Interpreter Lock Optional in CPython, CPython 3.13 shipped an experimental free-threaded build. With the acceptance of PEP 779 - Criteria for supported status for free-threaded Python, the free-threaded interpreter is no longer considered experimental starting in Python 3.14, although it is not yet the default interpreter build. [...] Work is underway across the ecosystem to update packages to support free-threaded Python alongside improvements to thread safety guarantees, testing, and documentation.

## Install free-threaded Python#

The following sections describe how to install free-threaded Python, run it, and verify the GIL is disabled.

 Installing Free-Threaded Python
 Running Python with the GIL Disabled

## Why is free-threaded Python exciting?# [...] We've put together a few example multithreaded Python applications where free-threaded Python is substantially faster than the GIL-enabled build.

 Examples for How to Use Free-Threaded Python in an Application

## Run your code on free-threaded Python#

If you are interested in updating your code to work on free-threaded Python, your next steps depend on your needs and goals. To begin, select the option that best describes you:


## v042: source [5] The 6 Pillars of the AWS Well-Architected Framework | AWS Partner Network (APN) Blog

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Learning from all operational failures through blameless post-mortems and continuous improvement cycles is also crucial .

> ry business value. You can find prescriptive guidance on implementation in the Operational Excellence Pillar whitepaper . Design Principles There are five design principles for operational excellence in the cloud: Perform operations as code Make frequent, small, reversible changes Refine operations procedures frequently Anticipate failure Learn from all operational failures Best Practices Operations teams need to understand their business and customer needs so they can support business outcomes. Ops creates and uses procedures to respond to operational events, and validates their effectiveness to support business needs. Ops also collects metrics that are used to measure the achievement of de

> tware offerings
 Use managed services
 Reduce the downstream impact of your cloud workloads

### Best Practices

Choose AWS Regions where you will implement workloads based on your business requirements and sustainability goals. [...] Perform operations as code
 Make frequent, small, reversible changes
 Refine operations procedures frequently
 Anticipate failure
 Learn from all operational failures

### Best Practices [...] There are five design principles for cost optimization in the cloud:

 Implement cloud financial management
 Adopt a consumption model
 Measure overall efficiency
 Stop spending money on undifferentiated heavy lifting
 Analyze and attribute expenditure

### Best Practices

> the foundation is not solid, structural problems can undermine the integrity and function of the building. When building technology solutions on Amazon Web Services (AWS), if you neglect the six pillars of operational excellence, security, reliability, performance efficiency, cost optimization, and sustainability, it can become challenging to build a system that delivers on your expectations and requirements. Incorporating these pillars into your architecture helps produce stable and efficient systems. This allows you to focus on the other aspects of design, such as functional requirements. The AWS Well-Architected Framework helps cloud architects build the most secure, high-performing, resi

> w of the Well-Architected Framework’s six pillars and explore design principles and best practices. You can find more details—including definitions, FAQs, and resources—in each pillar’s whitepaper we link to below. Read the full Well-Architected whitepaper >> 1. Operational Excellence The Operational Excellence pillar includes the ability to support development and run workloads effectively, gain insight into their operation, and continuously improve supporting processes and procedures to delivery business value. You can find prescriptive guidance on implementation in the Operational Excellence Pillar whitepaper . Design Principles There are five design principles for operational excellence 

>  Ops creates and uses procedures to respond to operational events, and validates their effectiveness to support business needs. Ops also collects metrics that are used to measure the achievement of desired business outcomes. Everything continues to change—your business context, business priorities, and customer needs. It’s important to design operations to support evolution over time in response to change, and to incorporate lessons learned through their performance. 2. Security The Security pillar includes the ability to protect data, systems, and assets to take advantage of cloud technologies to improve your security. You can find prescriptive guidance on implementation in the Security Pil

>  The Reliability pillar encompasses the ability of a workload to perform its intended function correctly and consistently when it’s expected to. This includes the ability to operate and test the workload through its total lifecycle. You can find prescriptive guidance on implementation in the Reliability Pillar whitepaper . Design Principles There are five design principles for reliability in the cloud: Automatically recover from failure Test recovery procedures Scale horizontally to increase aggregate workload availability Stop guessing capacity Manage change in automation Best Practices Before building any system, foundational requirements that influence reliability should be in place. For 

> Understand your impact
 Establish sustainability goals
 Maximize utilization
 Anticipate and adopt new, more efficient hardware and software offerings
 Use managed services
 Reduce the downstream impact of your cloud workloads

### Best Practices

Choose AWS Regions where you will implement workloads based on your business requirements and sustainability goals. [...] Perform operations as code
 Make frequent, small, reversible changes
 Refine operations procedures frequently
 Anticipate failure
 Learn from all operational failures

### Best Practices [...] There are five design principles for cost optimization in the cloud:

 Implement cloud financial management
 Adopt a consumption model
 Measure overall efficiency
 Stop spending money on undifferentiated heavy lifting
 Analyze and attribute expenditure

### Best Practices


## v043: source [9] Under the Hood: What Makes Polars So Scalable and Fast?

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** These optimizations can yield orders of magnitude performance improvements automatically without the user changing their code .

> ", "latitude"]) .sort(["country_name"]) ) This composable expression system is a domain specific language (DSL) which provides the foundation for further optimisations we set out below. Lazy Evaluation and Query Optimization One of Polars' most distinctive features is its query optimizer, which draws directly from database technology. When using Polars' lazy execution mode the user is building an expression, operations aren't performed immediately but collected into a query plan. Before execution, Polars analyzes this plan and applies optimizations that can yield orders of magnitude performance improvements, and users get them automatically without changing their code. While Pandas executes 

> n, Polars analyzes this plan and applies optimizations that can yield orders of magnitude performance improvements, and users get them automatically without changing their code. While Pandas executes operations immediately, Polars can defer execution to build and optimize a complete query plan. This is similar to how LINQ Expression Trees work in .NET and in Reactive Queries in Rx & Reaqtor where the execution of the query is deferred until a result is needed, adopting the futures and promises design pattern. How Lazy Evaluation Works When using Polars' lazy API, operations don't execute immediately but instead build a logical query plan: By using pl.scan_csv() in place of pl.read_csv() in t

> en using Polars' lazy execution mode the user is building an expression, operations aren't performed immediately but collected into a query plan. Before execution, Polars analyzes this plan and applies optimizations that can yield orders of magnitude performance improvements, and users get them automatically without changing their code.
...
", "latitude"]) .sort(["country_name"]) ) This composable expression system is a domain specific language (DSL) which provides the foundation for further optimisations we set out below. Lazy Evaluation and Query Optimization One of Polars' most distinctive features is its query optimizer, which draws directly from database technology. When using Polars' l

> imisations we set out below. Lazy Evaluation and Query Optimization One of Polars' most distinctive features is its query optimizer, which draws directly from database technology. When using Polars' lazy execution mode the user is building an expression, operations aren't performed immediately but collected into a query plan. Before execution, Polars analyzes this plan and applies optimizations that can yield orders of magnitude performance improvements, and users get them automatically without changing their code. While Pandas executes 
...
 uses Apache Arrow's memory model for efficient columnar data storage, but Polars implements its own query engine from scratch. This enables Polars to d

> wn (filtering data early), projection pruning (loading only necessary columns), and join optimizations that can deliver 5-10x performance improvements without changing your code. How does Polars handle parallelism compared to Pandas? Unlike Pandas which primarily runs on a single CPU core, Polars automatically parallelizes operations across all available cores using two complementary approaches: parallel-aware query nodes that distribute work efficiently, and a work-stealing thread pool that ensures balanced CPU utilization without the overhead of excessive thread creation. What's the benefit of Polars being written in Rust? Rust gives Polars fine-grained control over memory management, zero

> s for global optimizations like predicate pushdown (filtering data early), projection pruning (loading only necessary columns), and join optimizations that can deliver 5-10x performance improvements without changing your code. How does Polars handl
...
wn (filtering data early), projection pruning (loading only necessary columns), and join optimizations that can deliver 5-10x performance improvements without changing your code. How does Polars handle parallelism compared to Pandas? Unlike Pandas which primarily runs on a single CPU core, Polars automatically parallelizes operations across all available cores using two complementary approaches: parallel-aware query nodes that distribute work 

> performance while maintaining interoperability with other Arrow-compatible tools.    What is lazy evaluation and how does it improve performance?  Lazy evaluation means Polars doesn't execute operations immediately but builds a query plan that can be analyzed and optimized. This allows for global optimizations like predicate pushdown (filtering data early), projection pruning (loading only necessary columns), and join optimizations that can deliver 5-10x performance improvements without [...] Wh


## v044: source [8] GGUF Quantization Explained: Q4_K_M vs Q8_0 vs F16 (2026)

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Benchmarks show a perplexity increase of approximately +0.175 on an 8B model compared to FP16, or about +2.9% relative increase .

> 7.96 GiB +0.0026 Q6_K 6.14 GiB +0.0217 Q5_K_M 5.33 GiB +0.0569 Q5_K_S 5.21 GiB +0.1049 Q4_K_M 4.58 GiB +0.1754 Q4_K_S 4.37 GiB +0.2689 Q4_0 4.34 GiB +0.4685 Q3_K_L 4.03 GiB +0.5562 Q3_K_M 3.74 GiB +0.6569 Q3_K_S 3.41 GiB +1.6321 Q2_K 2.96 GiB +3.5199 This is one model on one test, not a task benchmark. Perplexity measures how well a model predicts held-out text. It does not check whether code compiles or JSON parses, and task benchmarks may rank these formats differently. The bands below are our shorthand for the perplexity figures, not a measurement of what you will notice in use. Format Band (our label) Perplexity increase relative to Q4_K_M’s F16 Reference — Q8_0 Near-lossless about 1/70 

> Q4, not between Q4 and Q8. TurboQuant (Google Research, ICLR 2026) compresses the KV cache, not the weights, so it would stack with GGUF quantization. No GGUF runtime ships it. llama.cpp closed its implementation PR unmerged on 2 June 2026, and there are no TurboQuant GGUF files or Ollama tags. The shipping option is a q8_0 KV cache, which roughly halves cache memory. Quick Answer Use Q4_K_M unless you have a reason not to. It is llama.cpp’s medium 4-bit K-quant mix at about 4.9 bits per weight, so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8_0. If VRAM is left over after the model and its KV cache fit, s

>  so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8_0. If VRAM is left over after the model and its KV cache fit, spend it on Q5_K_M, Q6_K or Q8_0, or on a larger model; each step up costs memory and buys a smaller quality gain than the last. Avoid Q2_K and the IQ1/IQ2 types unless nothing else fits: Q2_K’s increase on the same list is +3.52, and the IQ types need an importance matrix. Perplexity is not a task benchmark, so check your own prompts (recipes below). Quick Overview GGUF vs quantization: GGUF is the single-file container format used by llama.cpp and Ollama. (The name is often expanded as “GPT-Gen

>  for most people: Q4_K_M , llama.cpp’s medium 4-bit K-quant mix, at about 4.9 bits per weight. Ollama’s Q4_K_M builds are 4.9 GB for Llama 3.1 8B, 9.0 GB for Qwen2.5 14B and 43 GB for Llama 3.1 70B. It is the default tag for most models in Ollama’s library, and llama.cpp’s -hf downloader picks it when you do not name a quant. (Hugging Face publishes no download breakdown by quantization format, so no share figure is quoted here.) When to go higher: with spare VRAM, Q6_K or Q8_0 recover most of what Q4_K_M loses in perplexity. The step from Q4_K_M to Q6_K is far larger than the step from Q6_K to Q8_0: llama.cpp lists perplexity increases of +0.175, +0.022 and +0.003 for the three on Llama 3 8

> hat Q4_K_M loses in perplexity. The step from Q4_K_M to Q6_K is far larger than the step from Q6_K to Q8_0: llama.cpp lists perplexity increases of +0.175, +0.022 and +0.003 for the three on Llama 3 8B. We would spend the extra memory on code, maths or structured output, where one wrong token breaks the result. That is a judgement call: perplexity does not score those tasks separately. TurboQuant context: Google Research’s TurboQuant (ICLR 2026) compresses the KV cache, not the model weights. It would stack with GGUF quantization, but no GGUF runtime ships it: llama.cpp closed its implementation PR unmerged in June 2026, and there are no TurboQuant GGUF files. In practice, choosing a quantiz

> idia-smi --query-gpu=memory.used --format=csv,noheader && \ free -h | grep Mem" If VRAM is maxed and system RAM usage climbs during inference, you’ve exceeded VRAM. Drop down one quantization level or reduce context size. Which Quantization Should You Actually Run? GGUF quantization is the single most important lever for making sovereign local AI practical on consumer hardware. The Q4_K_M format sits at the sweet spot of the quality-size curve: a perplexity increase of 0.175 on Llama 3 8B at roughly 30% of the F16 file size. Understanding the full taxonomy, from Q2_K through F16, lets you push models onto hardware they wouldn’t otherwise fit, or push quality up when VRAM permits. TurboQuant 

> Use Q4\_K\_M unless you have a reason not to. It is llama.cpp’s medium 4-bit K-quant mix at about 4.9 bits per weight, so the file is roughly 30% of F16, and on llama.cpp’s own Llama 3 8B list it adds a perplexity increase of +0.175 against +0.003 for Q8\_0. If VRAM is left over after the model and its KV cache fit, spend it on Q5\_K\_M, Q6\_K or Q8\_0, or on a larger model; each step up costs memory and buys a smaller quality gain than the last. Avoid Q2\_K and the IQ1/IQ2 types unless nothing [...] Q6_K 6.6 6.6 GB Near-lossless Precision-sensitive tasks
Q8_0 8.5 8.5 GB Near-lossless Plenty of VRAM for the model size
F16 16.0 16 GB Reference Full precision — rarely needed locally
(8B SIZE = Llama 3.1 8B download on Ollama; BITS = llama.cpp's measurement;
 QUALITY = our band for llama.cpp's perplexity figures; USE WHEN = our suggestion) [...] Only once the model size is settled and VRAM is still left over. By perplexity Q8\_0 is close to lossless, with an increase of 0.0026 on Llama 3 8B in llama.cpp’s table against 0.1754 for Q4\_K\_M, but its file is about 74% larger (7.96 GiB against 4.58 GiB). We would spend that memory where one wrong token breaks the output, such as strict JSON extraction, maths and long multi-step chains; that is our judgement, not a benchmark result. If the choice is Q8\_0 on a smaller model or Q4\_K\_M on a


## v045: source [10] Repeated K-Fold Cross-Validation (RKFCV)

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** It helps in selecting the most suitable approach for a given problem .

> her to further refine the model or deploy it in real-world scenario. Model evaluation provides insight into how well a model generalizes to unseen information and enables comparing between different model, guiding researcher in selecting the most suitable overture for a given trouble. Furthermore, it helps identify potential issue such as overfitting or under fitting, allowing for appropriate adjustment to be made. Ultimately, the grandness of model evaluation lies in its power to ensure robust and reliable machine learning model that can be effectively applied in various domains. Introduction to repeated K-fold cross-validation Repeated K-fold cross-validation is a robust method used in mac

> bust and reliable estimate of the model's performance. Repeated K-Fold cross-validation takes it a stride further by repeating the procedure multiple time with different random split of the data, further reducing the prejudice and variance in the performance forecast. Overall, cross-validation provides a valuable instrument for model valuation, helping [...] how well a model generalizes to unseen information and enables comparing between different model, guiding researcher in selecting the most suitable overture for a given trouble. Furthermore, it helps identify potential issue such as overfitting or under fitting, allowing for appropriate adjustment to be made. Ultimately, the grandness of

> suitable overture for a given trouble. Furthermore, it helps identify potential issue such as overfitting or under fitting, allowing for appropriate adjustment to be made. Ultimately, the grandness of model evaluation lies in its power to ensure robust and reliable machine learning model that can be effectively applied in various domains. [...] an artifact of the specific subset chosen. This prevents overfitting, where the model becomes too specialized to the preparation data and fail to generalize well to new data. Cross-validation provides a more reliable forecast of the model's performance and helps in selecting the best model among different alternative. It serves as a crucial stride in 

> rceptiveness into the constancy and consistence of the model's execution across different information subset. This info is crucial for understanding the model's generality capacity and determining its dependability in real-world scenario. Overall, Repeated K-Fold Cross-Validation enhances the truth and believability of model valuation and aid in selecting the most suitable machine learning algorithm for a given trouble. Improved model evaluation Repeated K-Fold Cross-Validation (RKFCV) is an advanced proficiency that addresses the limitation of traditional cross-validation method in model evaluation. By repeating the procedure multiple time, RKFCV provides a more accurate and reliable foreca

> nformed decision about their suitability for real-world application. Furthermore, model evaluation helps us identify and address any issue such as overfitting or under fitting, enabling us to improve the overall performance and generalizability of our model. It also provides valuable insight into the strength and weakness of different algorithm, guiding us in selecting the most appropriate model for a given trouble. Ultimately, through rigorous model evaluation, we can achieve robust and dependable machine learning solution that drive invention and progression in various fields. Summary of repeated K-fold cross-validation and its benefits Repeated K-fold cross-validation is a powerful profic

> ocedure is repeated multiple time to ensure that the model's performance is not an artifact of the specific subset chosen. This prevents overfitting, where the model becomes too specialized to the preparation data and fail to generalize well to new data. Cross-validation provides a more reliable forecast of the model's performance and helps in selecting the best model among different alternative. It serves as a crucial stride in model developing and valuation, enabling researcher to make informed decision about the predictive force of their model. Types of cross-validation techniques There are several types of cross-validation technique that can be employed in machine learninging modeling de

> 'folds' . The model is trained and evaluated K time, each clock using a different fold as the validation set. This allows for a more robust and reliable estimate of the model's performance. Repeated K-Fold cross-validation takes it a stride further by repeating the procedure multiple time with different random split of the data, further reducing the prejudice and variance in the performance forecast. Overall, cross-validation provides a valuable instrument for model valuation, helping [...] how well a model generalizes to unseen information and enables comparing between different model, guiding researcher in selecting the most suitable overture for a given trouble. Furthermore, it helps identify potential issue such as overfitting or under fitting, allowing for appropriate adjustment to be made. Ultimately, the grandness of model evaluation lies in its power to ensure robust and reliable machine learning model that can be effectively applied in various domains. [...] an artifact of the specific subset chosen. This prevents overfitting, where the model becomes too specialized to the preparation data and fail to generalize well to new data. Cross-validation provides a more reliable forecast of the model's performance and helps in selecting the best model among different alternative. It serves as a crucial stride in model developing and valuation, enabling researcher to make informed decision about the predictive force of their model.


## v046: source [8] Cross-Encoder Reranking and Two-Stage Retrieval | Mixpeek

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** Signals for when to add a reranker include: users reporting irrelevant results in the top 5 despite relevant ones existing deeper in the initial retrieval, long documents where queries target specific details, or when precision is more critical than recall .

> o Add a Reranker Not every retrieval pipeline needs a reranker. Here are the signals: Add a reranker when: Users report irrelevant results in the top 5 even though relevant results exist in the top 50 Your documents are long and queries target specific details within them You're doing cross-modal retrieval (text query, visual/audio results) Your bi-encoder produces many results with similar scores (flat score distribution) Precision matters more than recall for your use case Skip the reranker when: Your bi-encoder already achieves >90% nDCG@10 on your evaluation set Latency budget is under 50ms total Documents are short and queries are simple keyword-like inputs Your pipeline serves millions

> ColQwen, late interaction scoring, and production architecture for page-as-image retrieval. Read guide → Agent Perception Object Decomposition and Layered Indexing for AI Agent Perception A practical architecture guide for turning video, audio, images, and documents into searchable evidence that agents can inspect, cite, filter, and reason over. Read guide →

Not every retrieval pipeline needs a reranker. Here are the signals:  
  
Add a reranker when:- Users report irrelevant results in the top 5 even though relevant results exist in the top 50
- Your documents are long and queries target specific details within them
- You're doing cross-modal retrieval (text query, visual/audio results)
- 

>  5 even though relevant results exist in the top 50
- Your documents are long and queries target specific details within them
- You're doing cross-modal retrieval (text query, visual/audio results)
- Your bi-encoder produces many results with similar scores (flat score distribution)
- Precision matters more than recall for your use case [...] The standard pipeline design:  
  
1. First stage (bi-encoder): Retrieve top-K candidates (K = 100-1000) in <20ms using ANN search 2. Second stage (cross-encoder): Rerank top-K to top-N (N = 10-20) in <200ms 3. Optional third stage: Apply business rules, diversity filtering, or a larger reranker to top-N [...] The key property: the document embedding is

> ank top-K to top-N (N = 10-20) in < 200ms 3. Optional third stage: Apply business rules, diversity filtering, or a larger reranker to top-N If your latency budget allows it, you can use a smaller reranker on more candidates (1B model on top 100) or a larger reranker on fewer candidates (7B model on top 20). The choice depends on whether your quality bottleneck is recall (missed relevant results -- use more candidates) or precision (irrelevant results ranked high -- use a better reranker). When to Add a Reranker Not every retrieval pipeline needs a reranker. Here are the signals: Add a reranker when: Users report irrelevant results in the top 5 even though relevant results exist in the top 50

> en: Your bi-encoder already achieves >90% nDCG@10 on your evaluation set Latency budget is under 50ms total Documents are short and queries are simple keyword-like inputs Your pipeline serves millions of queries per second and GPU cost is a concern Signs your reranker isn't helping: nDCG@10 improves by < 1% after adding the reranker (your bi-encoder is already good enough) The reranker frequently promotes results that users don't find relevant (calibration problem) Reranked results are nearly identical to first-stage results (bi-encoder and reranker agree, adding cost without value) Training a Reranker: Hard Negatives Cross-encoders need hard negatives -- documents that are topically related

> ng, score calibration, latency budgets, multimodal reranking, and when to add a reranker to your pipeline. By Ethan Steininger , Founder & CEO, Mixpeek Retrieval Reranking Cross-Encoder Agent Perception Search Run this on your own data . Try it as you read. Search your own archive → One-click templates Start from a template Each template deploys a working search app on your own files. Browse templates How reranking works: a fast bi-encoder recalls ~1,000 candidates from the full corpus, then a cross-encoder jointly scores each (query, document) pair to reorder the top results, fast recall, then precise scoring. See the full diagram → The Precision Problem The candidate set a reranker consume

> Not every retrieval pipeline needs a reranker. Here are the signals:  
  
Add a reranker when:- Users report irrelevant results in the top 5 even though relevant results exist in the top 50
- Your documents are long and queries target specific details within them
- You're doing cross-modal retrieval (text query, visual/audio results)
- Your bi-encoder produces many results with similar scores (flat score distribution)
- Precision matters more than recall for your use case [...] The standard pipeline design:  
  
1. First stage (bi-encoder): Retrieve top-K candidates (K = 100-1000) in <20ms using ANN search 2. Second stage (cross-encoder): Rerank top-K to top-N (N = 10-20) in <200ms 3. Optional third stage: Apply business rules, diversity filtering, or a larger reranker to top-N [...] The key property: the document embedding is computed once at index time and stored. At query time, only the query needs to be encoded. Then a fast nearest-neighbor search (HNSW, IVF) finds the top-K closest document vectors.  
  
Latency: O(1) per query encoding + O(log N) for ANN search over N documents.  
  

### Cross-Encoder (Reranker)

  
  
A cross-encoder processes query and document jointly as a single concatenated input:


## v047: source [18] Rerankers and Two-Stage Retrieval | Pinecone

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** The primary purpose of a cross-encoder reranker is to reorder an initial set of retrieved candidates based on their true relevance to the query .

>  of Rerankers A reranking model — also known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents by relevance to our query. A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model. Search engineers have used rerankers in two-stage retrieval systems for a long time . In these two-stage systems, a first-stage model (an embedding model/retriever) retrieves a set of relevant documents from a larger dataset. Then, a second-stage model (the reranker) is used to rerank those documents retrieved by the first-stage model. We use two stages becaus

> text stuffing is a bad idea. We can increase the number of documents returned by our vector DB to increase retrieval recall, but we cannot pass these to our LLM without damaging LLM recall. The solution to this issue is to maximize retrieval recall by retrieving plenty of documents and then maximize LLM recall by minimizing the number of documents that make it to the LLM. To do that, we reorder retrieved documents and keep just the most relevant for our LLM — to do that, we use reranking . Power of Rerankers A reranking model — also known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents b

> in, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, P. Liang, Lost in the Middle: How Language Models Use Long Contexts (2023), [3] N. Reimers, I. Gurevych, Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks (2019), UKP-TUDA Share: Was this article helpful? Yes No Retrieval Augmented Generation Chapters Rerankers for RAG Recall vs. Context Windows Power of Rerankers Implementing Two-Stage Retrieval with Reranking References Embedding Models Agent Evaluation

A reranking model — also known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents by relevance to our query.

A two-st

> lso known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents by relevance to our query.

A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model.

A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model. [...] On the other hand, a reranker can receive the raw information directly into the large transformer computation, meaning less information loss. Because we are running the reranker at user query time, we have the added benefit of analyzing our document's meaning specific to the u

> r) retrieves a set of relevant documents from a larger dataset. Then, a second-stage model (the reranker) is used to rerank those documents retrieved by the first-stage model. We use two stages because retrieving a small set of documents from a large dataset is much faster than reranking a large set of documents — we'll discuss why this is the case soon — but TL;DR, rerankers are slow, and retrievers are fast . Why Rerankers? If a reranker is so much slower, why bother using them? The answer is that rerankers are much more accurate than embedding models . The intuition behind a bi-encoder's inferior accuracy is that bi-encoders must compress all of the possible meanings of a document into a 

> putation, meaning less information loss. Because we are running the reranker at user query time, we have the added benefit of analyzing our document's meaning specific to the user query — rather than trying to produce a generic, averaged meaning. Rerankers avoid the information loss of bi-encoders — but they come with a different penalty — time . A bi-encoder model compresses the document or query meaning into a single vector. Note that the bi-encoder processes our query in the same way as it does documents, but at user query time. When using bi-encoder models with vector search, we frontload all of the heavy transformer computation to when we are creating the initial vectors — that means th

> A reranking model — also known as a cross-encoder — is a type of model that, given a query and document pair, will output a similarity score. We use this score to reorder the documents by relevance to our query.

A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model.

A two-stage retrieval system. The vector DB step will typically include a bi-encoder or sparse embedding model. [...] On the other hand, a reranker can receive the raw information directly into the large transformer computation, meaning less information loss. Because we are running the reranker at user query time, we have the added benefit of analyzing our document's meaning specific to the user query — rather than trying to produce a generic, averaged meaning.

Rerankers avoid the information loss of bi-encoders — but they come with a different penalty — time. [...] A reranker considers query and document to produce a single similarity score over a full transformer inference step. Note that document A here is equivalent to our query.

Given 40M records, if we use a small reranking model like BERT on a V100 GPU — we'd be waiting more than 50 hours to return a single query result . We can do the same in <100ms with encoder models and vector search.

## Implementing Two-Stage Retrieval with Reranking


## v048: source [18] Boosting LLM Inference Speed Using Speculative Decoding

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** Traditional autoregressive LLM inference is inherently slow because it generates text one token at a time, requiring a full forward pass through the large model for each new token , , .

> GPUs, by design, can process things in parallel, but the transformer architecture is auto-regressive. In order for the next token to get generated it has to look at all of the previous tokens that came before it. Transformers don’t allow you to predict the next `n` tokens in parallel. Ultimately, this makes the generation phase of LLMs quite slow as each new token must be produced sequentially. Speculative decoding is a novel optimization technique that aims to solve this issue. [...] Press enter or click to view image in full size

Image 5

Each forward pass produces a new token generated by the LLM

> There are a few different methods for speculative decoding. The technique described in this article uses the two model approach.

### Speculative Decoding

Speculative decoding works by having two models, a large main model and a…

## Create an account to read the full story. [...] ### Intro

Large language models are extremely power-hungry and require a significant amount of GPU resources to perform well. However, the transformer architecture does not take full advantage of the GPU.


## v049: source [1] Python Release Python 3.15.0 | Python.org

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** A dedicated profiling package, Tachyon, was added for organizing Python profiling tools .

> ntly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error messages Significant improvements in the standard library PEP 799 : Tachyon: High frequency statistical sampling profiler PEP 799 : A dedicated profiling package for organizing Python profiling tools More color New typing features PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements PEP 803, 820, 793 : Stable ABI for free-threaded builds and related C API PEP 782 : A new PyBytesWriter C API to create a

> 3 commits from 1,012 contributors. Major new features of the 3.15 series, compared to 3.14 Some of the major new features and changes in Python 3.15 are: Interpreter improvements PEP 810 : Explicit lazy imports for faster startup times PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 798 : Unpacking in comprehensions PEP 686 : Python now uses UTF-8 as the default encoding PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error mess

> hon 3.14 and 3.15 through the Sovereign Tech Fellowship . Full Changelog macOS Download macOS installer Windows Download Python install manager Source release Download XZ compressed source tarball Version Operating system Description File size Sigstore SBOM SHA-256 checksum Gzipped source tarball Source release 41.7 MB .sigstore SPDX 438596cac081036d 3c1d532ab7e7335e eb35567bc961749a 0d5797176db0db68 XZ compressed source tarball Source release 34.0 MB .sigstore SPDX ba4bed1ba346b916 890b76d9e3204514 20aa69f6408997d3 3c66482eeae3d575 Android embeddable package (aarch64) Android 23.1 MB .sigstore 571e4cf4e0aee3d1 ab54a52ca3d4e684 5b85ec0bb327f7de bfb873172f445dab Android embeddable package (x8

> 9bcbcbe56f93 7159ef79c2630260 eca99f65f7860bc5 cd20430324079a44 Windows embeddable package (32-bit) Windows 11.4 MB .sigstore SPDX da1ca8f1a491444b 2a227b898caa9c44 537ac27dcf27cff5 8347f3b4119f79ad Windows embeddable package (ARM64) Windows 12.4 MB .sigstore SPDX abedaa8460572f9b ade5e332db5ee0dc 95c2dbf6c8dec687 a1f03c3e6cd7f7d4 Windows release manifest Windows Install with 'py install 3.15' 15.0 KB .sigstore ebbd6a12b77ee2cb ba5bf9fbb034c609 c8336877823f7989 126be10a237c11df

Python 3.15.0 is the newest major release of the Python programming language, and it contains many new features and optimisations compared to Python 3.14, in 5,643 commits from 1,012 contributors.
...
Python Release 

> thon 3.15 . Attention macOS 27.0 IDLE or tkinter users When running IDLE or other GUI appl
...
3 commits from 1,012 contributors. Major new features of the 3.15 series, compared to 3.14 Some of the major new features and changes in Python 3.15 are: Interpreter improvements PEP 810 : Explicit lazy imports for faster startup times PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 798 : Unpacking in comprehensions PEP 686 : Python now uses UTF-8 as the default encoding PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpr

>  PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded, with 7-8% geometric mean performance improvement on x86-64 Linux over the standard interpreter, and 11-12% speedup on AArch64 macOS over the tail-calling interpreter Improved error mess

Python 3.15.0 is the newest major release of the Python programming language, and it contains many new features and optimisations compared to Python 3.14, in 5,643 commits from 1,012 contributors.
...
Python Release Python 3.15.0 | Python.org Notice: This page displays a fallback because interactive scripts did not run. Possible causes include disabled JavaScript or failure to load scripts or stylesh

> Python 3.15.0 is the newest major release of the Python programming language, and it contains many new features and optimisations compared to Python 3.14, in 5,643 commits from 1,012 contributors.
...
Python Release Python 3.15.0 | Python.org Notice: This page displays a fallback because interactive scripts did not run. Possible causes include disabled JavaScript or failure to load scripts or stylesheets. Note: Python 3.15.0 has been superseded by Python 3.15.2 . Release date: Oct. 9, 2026 This 


## v050: source [5] BM25’s other parameter - WTF is k3?

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** It's worth noting that while a `k3` parameter exists for handling repeated query terms, it is typically ignored by popular search engines like Lucene as repeated terms are rare in most search queries .

> or humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear

> BM25’s other parameter - WTF is k3? Don't fill this out if you're human: Doug's search blog and newsletter Subscribe Learn more Check your email to confirm your subscription back home BM25’s other parameter - WTF is k3? March 6th, 2026 You may know BM25 lets you tune two parameters: k1: how quickly to saturate document term frequency’s contribution b: how much to bias towards below average length docs What you may NOT know is there is another parameter k3 What does k3 do? It handles repeated query terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So f

> ry terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So for the query, “Best dog toys for rambunctious dog” Lucene engines count dog twice Terrier, with k3=8, would count in 1.8 times: ((8 + 1) * 2) / (8 + 2) = 18 / 10 = 1.8 Which is right? For traditional search queries, we ignore k3. A few keywords usually don’t have repeated terms. In today’s question answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signup

> ne ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

> answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signups available here ​ ​ ​ This is part of Doug’s Daily Search tips - subscribe here Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents Learn the latest AI search skills with the authors of AI-Powered Search . Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parame

> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.


## v051: source [3] ReAct Prompting: A Strategic Look at Next-Gen LLM Interactions

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** ReAct represents an evolution of prompting, combining reasoning with action in a structured cycle .

> onsistency checks. My Thoughts Overall takeaway LLM prompting has evolved from simple input/output to chain-of-thought reasoning. Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work. Subscribe ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle. ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle. This prompt strategy helps combine the problem-solving step of figuring out what to do and then doing it. Rather than the human asking for the reasoning and then doing the solving themselves, this weaves the two together. General Prompt Patt

> of-Thought or prompt like “reason about the current situation”
 Actions - a set of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting s

> et of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle.

>  while maintaining context throughout the process. For example, in a customer service context: Primary instruction: ‘Help resolve customer issues’ ReAct steps: Break down complex queries Reasoning: Analyze customer intent Actions: Search knowledge base, check account status, escalate to human” Strategic Implications For technical leaders, ReAct prompting offers several advantages: Reduced Hallucination : By grounding responses in external data Better Complex Task Handling : Through structured reasoning steps Faster Time-to-Market : By standardizing complex reasoning patterns into reusable components Improved Accuracy : Via self-consistency checks Greater Flexibility : Through dynamic API int

> asoning steps Faster Time-to-Market : By standardizing complex reasoning patterns into reusable components Improved Accuracy : Via self-consistency checks Greater Flexibility : Through dynamic API integration Where It’s Heading The convergence of ReAct prompting with tools like OpenAI’s function calling suggests the move towards more structured and reliable AI interactions that solve problems for us. Teams building AI applications should prepare for: More sophisticated prompt engineering practices Deeper integration with external data sources Greater emphasis on reasoning transparency Increased focus on validation and verification Implementation Framework Teams implementing ReAct should: Sta

> efine retry strategies Plan for graceful degradation Include observability tooling Track reasoning paths Monitor external calls Key Takeaways for AI Agent Development ReAct prompting isn’t just another prompt engineering technique because it allows for greater agency from the LLM itself. By structuring the interaction as a reasoning and action cycle, we’re moving closer to having AI Agents behave like humans to solve problems. The rise of ReAct prompting with tools like OpenAI’s function calling and Claude Model Context Protocol (MCP) point to a 2024 shift towards AI systems and AI Agents that can autonomously solve complex problems. Thanks for reading AI Agents, AI Engineering, & LLM System

> 1. Thought (reasoning about the situation)
2. Action (deciding what to do)
3. Observation (processing results)
4. Repeat

This pattern mirrors a human’s decision-making process more closely than the traditional prompting approach.

### ReAct Technical Implementation

The ReAct prompt requires four core components: [...] Primary prompt instruction - main instruction for the LLM
 ReAct steps - reasoning and action planning
 Reasoning - enabled through Chain-of-Thought or prompt like “reason about the current situation”
 Actions - a set of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle.


## v052: source [15] [2310.11511] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Self-RAG's core innovation focuses on the *process* of retrieval and generation using self-reflection tokens, rather than the construction of a knowledge graph itself , , .

> fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse tas

> trieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verificati

> nd Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new f

> its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving factuality and citation accuracy for long-form generations relative to these models. Comments: 30 pages, 2 figures, 12 tables Subjects: Comput

> tted to these values and only works with partners that adhere to them. Have an idea for a project that will add value for arXiv's community? Learn more about arXivLabs . Which authors of this paper are endorsers? | Disable MathJax ( What is MathJax? )

or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using spe

> f-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, reg

> or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are


## v053: source [9] QLoRA: Efficient Fine-Tuning of Quantized Language Models - Interactive

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** While this might seem like a minor optimization, it saves an additional 0.37 bits per parameter , or approximately 0.5 GB for a 7B model , contributing meaningfully to memory reduction on consumer GPUs where every megabyte counts , .

> states during these spikes, preventing out-of-memory errors while maintaining training efficiency. This technique was particularly important for fine-tuning large models on GPUs with limited memory. The combination of these techniques enabled QLoRA to fine-tune large models on consumer hardware . A 7-billion-parameter model that previously required over 50 gigabytes of memory for fine-tuning could now be fine-tuned on a single consumer GPU with 24 gigabytes of VRAM. The quantized base model weights consumed approximately 4 gigabytes of memory at 4-bit precision, and the LoRA adapter matrices added only a few hundred megabytes. This dramatic reduction in memory requirements opened up fine-tun

> vation was demonstrating that these techniques could be combined effectively without sacrificing fine-tuning quality, enabling researchers to fine-tune quantized models [...] The combination of these techniques enabled QLoRA to fine-tune large models on consumer hardware. A 7-billion-parameter model that previously required over 50 gigabytes of memory for fine-tuning could now be fine-tuned on a single consumer GPU with 24 gigabytes of VRAM. The quantized base model weights consumed approximately 4 gigabytes of memory at 4-bit precision, and the LoRA adapter matrices added only a few hundred megabytes. This dramatic reduction in memory requirements opened up [...] QLoRA further reduced memor

> eights consumed approximately 4 gigabytes of memory at 4-bit precision, and the LoRA adapter matrices added only a few hundred megabytes. This dramatic reduction in memory requirements opened up [...] QLoRA further reduced memory usage through double quantization, which quantized both the model weights and the quantization constants. Quantization schemes typically require storing scaling factors or constants that define how to map between quantized values and full-precision values. These constants themselves consumed memory, particularly for large models. Double quantization applied quantization to these constants as well, further reducing memory overhead. This optimization seemed small, but

> le and organizations with limited computational resources to fine-tune large language models on consumer GPUs. The Problem Link Copied Fine-tuning large language models faced fundamental computational barriers in 2023. Full-parameter fine-tuning required loading entire models into GPU memory at full precision, which meant that fine-tuning a 13-billion-parameter model could require over 50 gigabytes of VRAM just to store the model weights. Gradients and optimizer states added additional memory overhead, making fine-tuning even a 7-billion-parameter model impractical on consumer hardware . Researchers who wanted to adapt models for specific tasks, domains, or applications often had no viable p

> ls. Their paper, " QLoRA : Efficient Finetuning of Quantized LLMs," introduced a method that combined 4-bit quantization with Low-Rank Adaptation ( LoRA ) to enable efficient fine-tuning of models with billions of parameters on consumer hardware . This breakthrough demonstrated that researchers could fine-tune large language models on single consumer GPUs, dramatically reducing the computational and financial barriers to adapting language models for specific tasks or domains. QLoRA enabled a democratization of language model fine-tuning , making advanced AI capabilities accessible to individuals and organizations that previously could not afford the substantial computational resources requir

> aviors remained computationally expensive. Traditional fine-tuning required loading full-precision model weights into GPU memory, which meant that fine-tuning a 7-billion-parameter model could require multiple high-end GPUs with dozens of gigabytes of VRAM each. For researchers with limited resources or individuals working on personal projects, fine-tuning large models was simply not feasible. The cost barriers prevented many from adapting these powerful models to their specific needs. At the same time, the field had developed promising parameter-efficient fine-tuning techniques like LoRA , which froze the base model weights and only trained small adapter matrices . LoRA dramatically reduced

> QLoRA solved the memory and computational barriers by combining two complementary techniques: 4-bit quantization and Low-Rank Adaptation. Quantization reduced memory requirements by storing model weights at lower precision, while LoRA enabled parameter-efficient fine-tuning by only training small adapter matrices. The key innovation was demonstrating that these techniques could be combined effectively without sacrificing fine-tuning quality, enabling researchers to fine-tune quantized models [...] The combination of these techniques enabled QLoRA to fine-tune large models on consumer hardware. A 7-billion-parameter model that previously required over 50 gigabytes of memory for fine-tuning could now be fine-tuned on a single consumer GPU with 24 gigabytes of VRAM. The quantized base model weights consumed approximately 4 gigabytes of memory at 4-bit precision, and the LoRA adapter matrices added only a few hundred megabytes. This dramatic reduction in memory requirements opened up [...] QLoRA further reduced memory usage through double quantization, which quantized both the model weights and the quantization constants. Quantization schemes typically require storing scaling factors or constants that define how to map between quantized values and full-precision values. These constants themselves consumed memory, particularly for large models. Double quantization applied quantization to these constants as well, further reducing memory overhead. This optimization seemed small, but


## v054: source [10] GGUF Quantization Explained: Q4_K_M vs Q8_0 and When Each Matters

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Perplexity increases are minimal, around +0.003 for an 8B model , or +0.01 (+0.2%) for a Llama 3 8B , making it effectively lossless for most benchmarks .

> marks (MMLU, HellaSwag, TruthfulQA), Q4_K_M loses 1 - 3% relative to F16 for 7B/13B models and 0.5 - 1.5% for 70B models. The larger the model, the more quantization-resistant it is - a Q4_K_M Llama 70B often outperforms an F16 Llama 13B despite using similar RAM. Q8_0 is effectively lossless for most benchmarks - quality within 0.1 - 0.5% of F16 at half the memory. GGUF vs GPTQ vs AWQ Format Ecosystem GPU support CPU support GGUF llama.cpp, Ollama, LM Studio Yes (partial offload) Yes GPTQ AutoGPTQ, vLLM GPU only No AWQ vLLM, AutoAWQ GPU only No GGUF is unique in supporting CPU inference and partial GPU offloading - run a 70B model on a 16 GB GPU + CPU RAM combined. How to Pick the Right Qua

> y matters
3. 24 GB VRAM (RTX 3090, A5000): Q4\_K\_M for 34B, or Q8\_0 for 13B
4. Apple M2/M3 36 GB unified: Q4\_K\_M for 70B or Q8\_0 for 34B
5. 2x A100 80 GB: F16 70B

Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke.

#gguf#quantization#llama.cpp#memory#quality [...] On standard benchmarks (MMLU, HellaSwag, TruthfulQA), Q4\_K\_M loses 1 - 3% relative to F16 for 7B/13B models and 0.5 - 1.5% for 70B models. The larger the model, the more quantization-resistant it is - a Q4\_K\_M Llama 70B often outperforms an F16 Llama 13B despite using similar RAM.

Q8\_0 is effectively lossless for most benchmarks - quality within 0.1 - 0.5% of F16

> 4\_K\_M for 34B, or Q8\_0 for 13B
4. Apple M2/M3 36 GB unified: Q4\_K\_M for 70B or Q8\_0 for 34B
5. 2x A100 80 GB: F16 70B

Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke.

#gguf#quantization#llama.cpp#memory#quality [...] On standard benchmarks (MMLU, HellaSwag, TruthfulQA), Q4\_K\_M loses 1 - 3% relative to F16 for 7B/13B models and 0.5 - 1.5% for 70B models. The larger the model, the more quantization-resistant it is - a Q4\_K\_M Llama 70B often outperforms an F16 Llama 13B despite using similar RAM.

Q8\_0 is effectively lossless for most benchmarks - quality within 0.1 - 0.5% of F16 at half the memory.

## GGUF vs GPTQ vs AWQ

> F16 70B Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke. # gguf # quantization # llama.cpp # memory # quality One AI engineering post, weekly LLM benchmarks, prompt techniques, and token-cost breakdowns, delivered to your inbox. Subscribe weekly Comments Upvote · Have a question or something to add? Sign in to join the discussion. Mahmudul Haque Qudrati CEO & ML Engineer Visionary technologist, software engineer, and machine learning specialist. Founder and CEO of Pristren, directing engineering teams that ship production-grade AI/ML pipelines, mission-critical full-stack applications, and developer tooling. Creator of Zlyqor, the u

> GGUF Quantization Explained: Q4_K_M vs Q8_0 and When Each Matters · · Back to blog Machine Learning GGUF Quantization Explained: Q4_K_M vs Q8_0 and When Each Matters Quantization shrinks LLM weights from float32 to int4 or int8 - here is exactly what each GGUF level means, how memory usage scales, and the quality tradeoffs. Mahmudul Haque Qudrati CEO & ML Engineer April 22, 2026 7 min read Sponsorship Reach our readers Share your product with engineers and technical founders who read Pristren. Sponsor the blog What Quantization Does A Llama 3.1 70B model in float32 takes 280 GB of RAM - impractical on any consumer hardware. Quantization reduces the precision of model weights from 32-bit or 1

> ponsor the blog What Quantization Does A Llama 3.1 70B model in float32 takes 280 GB of RAM - impractical on any consumer hardware. Quantization reduces the precision of model weights from 32-bit or 16-bit floats to 8-bit or 4-bit integers. The result: dramatically lower memory requirements with a small, usually acceptable quality loss. GGUF (GPT-Generated Unified Format) is the file format used by llama.cpp and tools like Ollama and LM Studio. It stores quantized weights with metadata about the quantization scheme. Quantization Levels Explained Level Bits Method Quality Notes Q4_0 4 Simple block quant Moderate Fastest, lowest quality Q4_K_M 4 K-quant, medium Good Best 4-bit for most use cas

> | Level | Bits | Method | Quality | Notes |
 ---  --- 
| Q4\_0 | 4 | Simple block quant | Moderate | Fastest, lowest quality |
| Q4\_K\_M | 4 | K-quant, medium | Good | Best 4-bit for most use cases |
| Q4\_K\_S | 4 | K-quant, small | Moderate | Smaller than Q4\_K\_M |
| Q5\_K\_M | 5 | K-quant, medium | Very good | ~20% more RAM than Q4\_K\_M |
| Q6\_K | 6 | K-quant | Near-lossless | Excellent for 13B and smaller | [...] 1. Consumer GPU with 8 GB VRAM (RTX 4070, 3070): Q4\_K\_M for 7B or 8B models
2. 16 GB VRAM (A4000, RTX 3090): Q4\_K\_M for 13B, or Q5\_K\_M for 7B if quality matters
3. 24 GB VRAM (RTX 3090, A5000): Q4\_K\_M for 34B, or Q8\_0 for 13B
4. Apple M2/M3 36 GB unified: Q4\_K\_M for 70B or Q8\_0 for 34B
5. 2x A100 80 GB: F16 70B

Find GGUF models at HuggingFace - filter by model family and look for publishers like Bartowski or TheBloke.

#gguf#quantization#llama.cpp#memory#quality [...] On standard benchmarks (MMLU, HellaSwag, TruthfulQA), Q4\_K\_M loses 1 - 3% relative to F16 for 7B/13B models and 0.5 - 1.5% for 70B models. The larger the model, the more quantization-resistant it is - a Q4\_K\_M Llama 70B often outperforms an F16 Llama 13B despite using similar RAM.

Q8\_0 is effectively lossless for most benchmarks - quality within 0.1 - 0.5% of F16 at half the memory.

## GGUF vs GPTQ vs AWQ


## v055: source [2] Polars inside Intel SGX2 Enclaves: An Empirical Study of Confidential Analytical Query Processing

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** In one study, lazy execution was 2.25-2.27$\times$ faster overall compared to eager execution .

> form across queries: for the len130 configuration, the median per-query SGX slowdown is 1.45$\times$ with a maximum of 2.57$\times$, and a small set of queries exhibits pronounced run-to-run spikes consistent with stateful EPC pressure. Finally, we compare Polars' lazy and eager APIs under the same TEE setting. Lazy execution is 2.25-2.27$\times$ faster overall, while eager execution fails with out-of-memory errors at 41 GB and above. Relative to the recent DuckDB-SGX2 study, our results suggest that SGX2 can support Arrow-native analytical processing with a similar order of security overhead, but that load-path amplification and API-level optimization are first-order determinants of end-to-

>  1.51-1.52$\times$ to 1.43-1.44$\times$, whereas table-loading overhead rises from 2.27$\times$ to 4.07$\times$. We further show that overhead is not uniform across queries: for the len130 configuration, the median per-query SGX slowdown is 1.45$\times$ with a maximum of 2.57$\times$, and a small set of queries exhibits pronounced run-to-run spikes consistent with stateful EPC pressure. Finally, we compare Polars' lazy and eager APIs under the same TEE setting. Lazy execution is 2.25-2.27$\times$ faster overall, while eager execution fails with out-of-memory errors at 41 GB and above. Relative to the recent DuckDB-SGX2 study, our results suggest that SGX2 can support Arrow-native analytical 

> imes$, and a small set of queries exhibits pronounced run-to-run spikes consistent with stateful EPC pressure. Finally, we compare Polars' lazy and eager APIs under the same TEE setting. Lazy execution is 2.25-2.27$\times$ faster overall, while eager execution fails with out-of-memory errors at 41 GB and above. Relative to the recent DuckDB-SGX2 study, our results suggest that SGX2 can support Arrow-native analytical processing with a similar order of security overhead, but that load-path amplification and API-level optimization are first-order determinants of end-to-
...
 that SGX2 can support Arrow-native analytical processing with a similar order of security overhead, but that load-path a

> $ faster overall, while eager execution fails with out-of-memory errors at 41 GB and above. Relative to the recent DuckDB-SGX2 study, our results suggest that SGX2 can support Arrow-native analytical processing with a similar order of security overhead, but that load-path amplification and API-level optimization are first-order determinants of end-to-end performance.
...
form across queries: for the len130 configuration, the median per-query SGX slowdown is 1.45$\times$ with a maximum of 2.57$\times$, and a small set of queries exhibits pronounced run-to-run spikes consistent with stateful EPC pressure. Finally, we compare Polars' lazy and eager APIs under the same TEE setting. Lazy executio

> [2605.21797] Polars inside Intel SGX2 Enclaves: An Empirical Study of Confidential Analytical Query Processing Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Cryptography and Security arXiv:2605.21797 (cs) [Submitted on 20 May 2026] Title: Polars inside Intel SGX2 Enclaves: An Empirical Study of Confidential Analytical Query Processing Authors: Wei Wang , Burns Smith , Kenny Leftin View a PDF of the paper titled Polars inside Intel SGX2 Enclaves: An Empirical Study of Confidential Analytical Query Processing, by Wei Wang and 2 other authors View PDF HTML (experimental) Abstract: Trusted Execution Environments (TEEs) have renewed interest in confi

> Empirical Study of Confidential Analytical Query Processing, by Wei Wang and 2 other authors View PDF HTML (experimental) Abstract: Trusted Execution Environments (TEEs) have renewed interest in confidential analytics, but most prior evaluations focus on SQL database engines or earlier SGX generations. This paper studies an Arrow-native DataFrame engine, Polars, running inside Intel SGX2 enclaves via Gramine on TPC-H SF30 with Azure Blob Storage. We report both the standard TPC-H power score and a query-only variant that removes table-loading time in order to separate compute overhead from data-ingestion overhead. Across four dataset-width configurations (approximately 22-73 GB), end-to-end 


## v056: source [14] The 6 Pillars of the AWS Well-Architected Framework (Tutorial)

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Examples & Practices: Deploying infrastructure with tools like AWS CloudFormation or CI/CD pipelines, monitoring metrics with Amazon CloudWatch, and managing system changes through automated pipelines , .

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


## v057: source [23] Explaining ML predictions with SHAP - SciPy Proceedings

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** Negative SHAP values indicate that the feature's value reduces the prediction or pushes it towards the negative class .

> alue distribution rather than the specific category value. The X-axis of the beeswarm plot represents SHAP values, which quantify the impact each feature has on the model’s predictions. A positive SHAP value indicates that the feature pushes the model’s prediction higher i.e. towards the positive class (yes), while a negative SHAP value implies the feature reduces the model’s predicted value, i.e. towards the negative class (no). The distance from the center (zero) indicates the magnitude of this impact. The further away a point is from zero, the stronger the feature’s influence on that specific prediction. Thus, features with wide distributions across the X-axis have substantial variation i

> epresents the categories of the feature, while the y-axis represents the SHAP values. Similar to the beeswarm plot, the positive SHAP values indicate that the feature pushes the model’s prediction higher (towards the positive/yes class), while the negative SHAP values imply the feature reduces the model’s predicted value (towards the negative/no class). Figure 3 shows that the contact feature has a considerable impact on the model’s predictions. Customers who were contacted via cellular ( cellular ) are more likely to subscribe to a term deposit than those who were contacted via telephone ( telephone ). Figure 4 : SHAP dependency plot for some of the other categorical features. Figure 4 show

>  For the beeswarm plots below, the positive SHAP values indicate that the feature pushes the model’s prediction towards the positive class (the class in question), while the negative SHAP values imply the feature reduces the model’s predicted value towards the negative class (other classes). 4.3.1.1 Walking ¶ Figure 5 : Global SHAP values for the CNN model for the Walking class. From Figure 5 , we can see that the top feature for the Walking class is angle(tBodyGyroMean, gravityMean) . The vectors gravityMean and tBodyGyroMean are obtained by averaging the signals in a signal window sample. The angle() function measures the angle between these two vectors. In the context of the Walking class

> e SHAP values and the model output. The x-axis represents the feature values and the y-axis represents the SHAP values. As before, positive SHAP values indicate that the feature pushes the model’s prediction towards the positive class (the class in question), while the negative SHAP values imply the feature reduces the model’s predicted value towards the negative class (other classes). For example in Figure 11 for the Walking class, we see that the SHAP values for the feature angle(tBodyGyroMean, gravityMean) are positive for low values of the feature, meaning that when the angle between the mean gyroscope signal and the mean gravity signal is smaller, the model is more likely to predict the

> ey, W. (2010). Data Structures for Statistical Computing in Python. In Stéfan van der Walt & Jarrod Millman (Eds.), Proceedings of the 9th Python in Science Conference (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a Show all 21 references Next SHAP Analysis for CNN

The X-axis of the categorical dependency plot represents the categories of the feature, while the y-axis represents the SHAP values. Similar to the beeswarm plot, the positive SHAP values indicate that the feature pushes the model’s prediction higher (towards the positive/yes class), while the negative SHAP values imply the feature reduces the model’s predicted value (towards the negative/no class). [...] The X-axis of 

> e model’s prediction higher (towards the positive/yes class), while the negative SHAP values imply the feature reduces the model’s predicted value (towards the negative/no class). [...] The X-axis of the beeswarm plot represents SHAP values, which quantify the impact each feature has on the model’s predictions. A positive SHAP value indicates that the feature pushes the model’s prediction higher i.e. towards the positive class (yes), while a negative SHAP value implies the feature reduces the model’s predicted value, i.e. towards the negative class (no). The distance from the center (zero) indicates the magnitude of this impact. The further away a point is from zero, the [...] The dependency

> The X-axis of the categorical dependency plot represents the categories of the feature, while the y-axis represents the SHAP values. Similar to the beeswarm plot, the positive SHAP values indicate that the feature pushes the model’s prediction higher (towards the positive/yes class), while the negative SHAP values imply the feature reduces the model’s predicted value (towards the negative/no class). [...] The X-axis of the beeswarm plot represents SHAP values, which quantify the impact each feature has on the model’s predictions. A positive SHAP value indicates that the feature pushes the model’s prediction higher i.e. towards the positive class (yes), while a negative SHAP value implies the feature reduces the model’s predicted value, i.e. towards the negative class (no). The distance from the center (zero) indicates the magnitude of this impact. The further away a point is from zero, the [...] The dependency plots focus on the relationship between the feature values, the SHAP values and the model output. The x-axis represents the feature values and the y-axis represents the SHAP values. As before, positive SHAP values indicate that the feature pushes the model’s prediction towards the positive class (the class in question), while the negative SHAP values imply the feature reduces the model’s predicted value towards the negative class (other classes).


## v058: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** This means that longer documents are not penalized for their length, and all else being equal, a longer document with more term occurrences would likely score higher, irrespective of its density .

>  instead of comparing against everything. Second, scoring needs no model: every quantity in the formula (term counts, IDF, document lengths) is precomputed at indexing time, so scoring a candidate is a handful of multiplications. Engines like Lucene add block-max WAND on top, skipping whole blocks of documents whose best possible score cannot reach the current top-k. There is no model inference, matrix multiplication or GPU anywhere on the query path. 05 What do the k1 and b parameters do? k1 controls term-frequency saturation: how long repeated occurrences of a term keep adding score before the curve flattens near its k1+1 ceiling. Lower values mean matching at all is what counts; higher va

> k1 and b are the only knobs. Dissect it left to right. The sum says a document earns score independently from each query term it contains; there is no notion of word order or meaning, which is both BM25's speed and its blindness. The IDF factor is idea two: each term's contribution is scaled by its rarity. The big fraction is ideas one and three fused: the numerator grows with term frequency f(q_i, D) , while the denominator grows too, which is what bends the curve into saturation, and the (1 - b + b·|D|/avgdl) piece inflates the denominator for documents longer than average, applying the length handicap. Two knobs, k1 and b , and each deserves its own section, because they answer the two qu

> 5 inverted index mapping query terms to document postings before scoring only matching documents The formula explains BM25's ranking; the inverted index explains its speed, and the two were made for each other. At indexing time the engine builds a map from each term to its postings list: the documents that contain it, with the term count in each. Document lengths and avgdl are stored alongside. At query time the engine looks up only the query's terms and scores only the union of their postings lists. For a two-term query against millions of documents, that is typically a few thousand candidates, not the corpus. Everything the formula needs, counts, IDF, lengths, was precomputed, so scoring a

> ntrols term-frequency saturation: how long repeated occurrences of a term keep adding score before the curve flattens near its k1+1 ceiling. Lower values mean matching at all is what counts; higher values keep rewarding repetition. b controls length normalisation, from 0 (document length ignored) to 1 (score fully discounted by relative length). The Lucene defaults, k1=1.2 and b=0.75, are near-optimal for most prose corpora; tune them only against a measured evaluation set, and look at your analyzer first. 06 Should I use BM25 or embeddings for my search? For most real systems: both, fused. Their failure modes are complementary: BM25 scores zero when no words overlap (the vocabulary mismatch

> cing classic TF-IDF scoring. Since then, every default full-text search you have shipped has been a BM25 search, whether you knew it or not. The reasons it survived the neural wave are practical, not sentimental. BM25 needs no training data, so it cannot drift when your domain changes. It runs on CPUs at interactive speed over millions of documents. Its scores are explainable term by term, which auditors and debugging sessions both love. And on the query types that dominate real search logs, exact identifiers, names and domain jargon, it remains brutally hard to beat. The intuition in three ideas # Strip the formula away and BM25 is three common-sense claims about relevance, each fixing a fa

> b + b·|D|/avgdl) piece inflates the denominator for documents longer than average, applying the length handicap. Two knobs, k1 and b , and each deserves its own section, because they answer the two questions every search tuner eventually asks: how much should repetition matter, and how much should length matter? The saturation curve: what k1 really does # Set aside length normalisation for a moment (that is b = 0 ) and the frequency part of the formula becomes f·(k1+1) / (f + k1) . Watch what that does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would cont

> Your embeddings fumble error codes, SKUs and names, and the algorithm that catches them was published in 1994. How BM25 scores relevance, what k1 and b actually do, and why every serious retrieval stack still runs it next to vectors. That is exactly why they fumble the queries where meaning is not the point: exact codes, product SKUs, function names, rare names. And in 2026 it is not legacy. This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. * Say what `k1` and `b` control, what the defaults are, and when touching them is justified. * Run BM25 in Python with bm25s and tune it in Elasticsearch. * Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation. * Describe why k1 caps a term's contribution and what b=0 and b=1 mean. * Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch.


## v059: source [12] DPO vs PPO: Which RLHF Algorithm to Use for Production LLM Alignment (2026 Decision Guide) | Spheron

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** This can reduce VRAM usage by 40-60% compared to PPO .

> ntirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a learned, general-purpose reward signal for complex or multi-turn outputs. DPO is the right choice for style, tone, instruction-following, and safety alignment where preference pairs can be collected. 02 How much GPU memory does PPO need compared to DPO for a 7B model? For a 7B model, DPO holds two BF16 model copies plus AdamW optimizer state: roughly 14 GB (policy weights) + 14 GB (reference weights) + 84 GB (optimizer states) = ~112 GB total, fitting on 2x H100 80GB GPUs with FSDP. Full PPO holds four model copies: actor (~98 GB wi

> eron spot instances for DPO and for the rollout workers in PPO. FAQ / 05 Frequently Asked Questions 01 What is the difference between DPO and PPO for LLM alignment? PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a learned, general-purpose reward signal

>  minute after a 20-minute minimum runtime, with no contracts. Pick one and you are live in under two minutes. Rent a GPU View Pricing → Or talk to our team →

PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that c

> y. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that closes this gap. The input is a preference signal: humans (or a proxy reward model) label which of two model outputs is better. The goal is to shift the policy toward the preferred outputs without completely breaking what SFT built. DPO and PPO are two different implementations of that shift. [...] Both use a reference model (the frozen SFT checkpoint) as a KL anchor to prevent the policy from diverging too far. The difference is what they do between the preference labels and the gradient update.

> signment Policy (training) 14 GB weights + 84 GB AdamW = 98 GB On-demand or spot Reference (inference) ~14 GB (BF16 only) Shared GPU or spot Total ~112 GB 2x H100 80GB DPO halves the GPU requirement of PPO at 7B scale and removes the reward model training phase entirely. GPU Memory Footprint: PPO vs DPO The formulas for computing total VRAM, unsharded: DPO: text VRAM = ((params * 2 bytes) # policy weights in BF16 + (params * 2 bytes) # reference weights in BF16 + (params * 12 bytes)) # AdamW: FP32 master + first moment + second moment * 1.15-1.20 # activation headroom PPO: text VRAM = ((params * 14 bytes) # actor: BF16 weights + AdamW + (params * 14 bytes) # critic: BF16 weights + AdamW + (p

> 32 master + first moment + second moment * 1.15-1.20 # activation headroom PPO: text VRAM = ((params * 14 bytes) # actor: BF16 weights + AdamW + (params * 14 bytes) # critic: BF16 weights + AdamW + (params * 2 bytes) # reference: BF16 inference only + (params * 2 bytes)) # reward model: BF16 inference only * 1.15-1.20 # activation headroom + rollout buffers Divide by GPU count after applying FSDP or ZeRO-3 sharding. Scaling across model sizes: Model DPO VRAM DPO GPU Count (H100 80GB) PPO VRAM PPO GPU Count (H100 80GB) 7B ~112 GB 2x ~224 GB+ 4x 13B ~208 GB 3x ~415 GB+ 6x 32B ~512 GB 7x ~1,024 GB+ 13x 70B ~1,120 GB 14x ~2,240 GB+ 28x At 70B, DPO already needs 14x H100 80GB GPUs for full-parame

> PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that closes this gap. The input is a preference signal: humans (or a proxy reward model) label which of two model outputs is better. The goal is to shift the policy toward the preferred outputs without completely breaking what SFT built. DPO and PPO are two different implementations of that shift. [...] Both use a reference model (the frozen SFT checkpoint) as a KL anchor to prevent the policy from diverging too far. The difference is what they do between the preference labels and the gradient update.

## PPO Mechanics

PPO requires four model copies running simultaneously.


## v060: source [14] Rotary Embeddings: A Relative Revolution | EleutherAI Blog

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** Despite being applied at every layer of the Transformer, RoPE introduces negligible computational overhead (typically 1-3%) when implemented with fusion techniques .

> er, rotary embeddings must be applied at every layer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overhead remains negligible. With fusion, we find that rotary embeddings impose a 1-3% overhead across a range of transformer sizes. Conclusion Rotary embeddings make it possible to implement relative attention in a straightforward and efficient manner, and we look forward to the work it inspires. Simple improvements to the transformer architecture that carry over robustly between different types of self-attention are few and far between [6]. Citation Information To cite the RoPE methodology, please use: @article {rope-paper, title = {RoForm

> like standard positional embeddings, however, rotary embeddings must be applied at every layer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overhead remains negligible. With fusion, we find that rotary embeddings impose a 1-3% overhead across a range of transformer sizes.

## Conclusion# [...] A principled, easy to implement, and generally-applicable method for relative position encoding---one that works for both vanilla and “efficient” attention---is of great interest. Rotary Positional Embedding (RoPE) is designed to address this need.

## What's the Solution?#

In this section we introduce and derive the rotary positional embedding. W

> find that applying the rotary embeddings is naively about 4-5x the cost of applying additive positional embeddings. With the addition of a fusing optimizer like Torchscript, the runtime can be reduced to about 2-2.5x the runtime of additive positional embeddings. Concretely, for query and key tensors of shape \([2048, 16, 12, 64]\), applying rotary embeddings takes 5.3 milliseconds, while applying additive positional embeddings takes 2.1 milliseconds. Unlike standard positional embeddings, however, rotary embeddings must be applied at every layer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overhead remains negligible. With fusion, we fi

> yer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overhead remains negligible. With fusion, we find that rotary embeddings impose a 1-3% overhead across a range of transformer sizes.

## Conclusion# [...] A principled, easy to implement, and generally-applicable method for relative position encoding---one that works for both vanilla and “efficient” attention---is of great interest. Rotary Positional Embedding (RoPE) is designed to address this need.

## What's the Solution?#

In this section we introduce and derive the rotary positional embedding. We begin with discussing the intuition, before presenting a full derivation.

### Intuition#

> 

In plain English, the dot product between two vectors is a function of the magnitude of individual vectors and the angle between them. With this in mind, the intuition behind RoPE is that we can represent the token embeddings as complex numbers and their positions as pure rotations that we apply to them. If we shift both the query and key by the same amount, changing absolute position but not relative position, this will lead both representations to be additionally rotated in the same [...] Unlike standard positional embeddings, however, rotary embeddings must be applied at every layer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overh

> ndous number of papers that have come out claiming to improve the transformer architecture, very few approaches generalize well across codebases and tasks. However, we have found that rotary positional embeddings perform as well or better than other positional techniques in every architecture we have tried. Implementation A naive implementation of rotary positional embeddings would use the block diagonal matrix form shown earlier. In practice, implementing rotary positional embeddings this way is highly inefficient, and more optimized forms are readily available. The original implementations of RoPE are available in roformer and bert4keras . Additionally, we have implemented rotary positiona

> In plain English, the dot product between two vectors is a function of the magnitude of individual vectors and the angle between them. With this in mind, the intuition behind RoPE is that we can represent the token embeddings as complex numbers and their positions as pure rotations that we apply to them. If we shift both the query and key by the same amount, changing absolute position but not relative position, this will lead both representations to be additionally rotated in the same [...] Unlike standard positional embeddings, however, rotary embeddings must be applied at every layer. As large transformer models are typically dominated by matrix multiplies, we find that the overall overhead remains negligible. With fusion, we find that rotary embeddings impose a 1-3% overhead across a range of transformer sizes.

## Conclusion# [...] A principled, easy to implement, and generally-applicable method for relative position encoding---one that works for both vanilla and “efficient” attention---is of great interest. Rotary Positional Embedding (RoPE) is designed to address this need.

## What's the Solution?#

In this section we introduce and derive the rotary positional embedding. We begin with discussing the intuition, before presenting a full derivation.

### Intuition#


## v061: source [5] Terraform State Lock: How It Works & Best Practices

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** State locking acts as a "gatekeeper" or "guardrail" that turns the state file into a safe "single source of truth" for concurrent operations .

> u are struggling with Terraform automation and management, check out Spacelift. It helps you manage Terraform state, build more complex workflows, and adds several must-have capabilities for end-to-end infrastructure management. Learn more Frequently asked questions Why state locking matters in Terraform? State locking matters in Terraform because it prevents two runs from modifying the same state at the same time, which can corrupt state and create inconsistent or duplicate infrastructure. In practice, locking is the guardrail that turns your state file into a safe “single source of truth” for concurrent teams and CI pipelines. How to fix Terraform state lock error? A Terraform state lock e

> ractice, locking is the guardrail that turns your state file into a safe “single source of truth” for concurrent teams and CI pipelines. How to fix Terraform state lock error? A Terraform state lock error happens when Terraform thinks another run is using the same remote state, so you need to either wait for the active operation to finish or safely clear the stale lock. Most fixes involve finding the process that holds the lock, confirming it is not still running, then removing the lock in the backend. How do you force-unlock a state lock in Terraform? Use terraform force-unlock <LOCK_ID> from the same backend configuration as the stuck state, where LOCK_ID is the identifier Terraform printe

>  State Rollback Guide: Step-by-Step Recovery © 2026 Spacelift, Inc. All rights reserved Terraform State at Scale Get the three-stage maturity model and a quick-reference checklist for your platform team. Download now Share your data and download the guide

State locking matters in Terraform because it prevents two runs from modifying the same state at the same time, which can corrupt state and create inconsistent or duplicate infrastructure. In practice, locking is the guardrail that turns your state file into a safe “single source of truth” for concurrent teams and CI pipelines.
 ### How to fix Terraform state lock error? [...] TL;DR

State locking in Terraform prevents the state file from 

> state file into a safe “single source of truth” for concurrent teams and CI pipelines.
 ### How to fix Terraform state lock error? [...] TL;DR

State locking in Terraform prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file while it is in use, and if a different Terraform operation starts while the lock is held, it will fail.

All current remote state backends (e.g., AWS S3, Microsoft Azure storage, and Google Cloud Storage (GCS)) support state locking. However, not all state backends enable state locking by default (e.g., AWS S3). [...] ## What is state locking in Terraform?

The state locking mecha

> lock the state file after it has successfully acquired the lock and applied a change. This can happen when network issues prevent Terraform from interacting with the state backend. If this happens, you can use the terraform force-unlock command to force Terraform to unlock the file. Note that this command does not know if the state file is locked due to a previous failed attempt to unlock it, or if it is currently being used by another Terraform operation. If you follow the single writer per state (see the previous best practice), it should be easy to verify if another operation currently holds the state lock or not. 5. State locking is a safety feature, not a security feature Remember that 

> oration without chaos is state locking . This blog post will explore the concept of state locking in Terraform: what it is, why it’s important, how to enable it with common remote backends, and best practices for state locking. What we’ll cover: What is state locking in Terraform? State locking for common Terraform backends Managing state locking in Terraform Best practices for state locking TL;DR State locking in Terraform prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file while it is in use, and if a different Terraform operation starts while the lock is held, it will fail. All current remote sta

> State locking matters in Terraform because it prevents two runs from modifying the same state at the same time, which can corrupt state and create inconsistent or duplicate infrastructure. In practice, locking is the guardrail that turns your state file into a safe “single source of truth” for concurrent teams and CI pipelines.
 ### How to fix Terraform state lock error? [...] TL;DR

State locking in Terraform prevents the state file from being updated simultaneously by multiple Terraform operations. With state locking in place, Terraform locks the file while it is in use, and if a different Terraform operation starts while the lock is held, it will fail.

All current remote state backends (e.g., AWS S3, Microsoft Azure storage, and Google Cloud Storage (GCS)) support state locking. However, not all state backends enable state locking by default (e.g., AWS S3). [...] ## What is state locking in Terraform?

The state locking mechanism in Terraform is used to prohibit two or more Terraform operations from simultaneously modifying the state file.

If you allow multiple Terraform operations to update the same state file at the same time, you end up with a corrupt state file that needs to be recovered using a combination of backups and additional state manipulation operations.


## v062: source [15] Reranking using Cross Encoder — Boost Your RAG Pipeline Accuracy

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** This "deep joint attention" enables a more comprehensive and accurate understanding of their relationship .

> A retriever retrieves quickly by encoding queries and documents separately into vectors, then calculating cosine similarity.

A cross-encoder is used only on the top-k results to re rank them more accurately.

[Query]  
 ↓  
[Bi-Encoder → Top 50 documents]  
 ↓  
[Cross-Encoder → Rerank → Top 5 results]
### Final Code: Retrieval + Reranking [...] ## Benefits of Reranking

1.   More accurate search and responses
2.   Reduced hallucination in LLMs
3.   Cleaner grounding in RAG systems
4.   Better product or job recommendations
5.   More helpful chatbots

## Limitations

1.   Slower than pure retrieval
2.   Requires more compute per query
3.   Can’t scale to millions of docs _alone_ — needs retrieval first

## Combine Retrievers + Cross-Encoders for Best Results [...] Sitemap

Open in app

Sign up

Sign in

.

4. The model scores how relevant the document is to the query.

Output: a single number - the relevance score (e.g., 0.93)
5. Repeat for all retrieved documents and sort them based on these scores.

Why this works better:

1.   Unlike traditional retrieval, the model sees the full context of both the query and document.

2. It learns nuanced relationships: causality, tone, exactness.

3. So it can say: _“This one sounds right — this other one doesn’t.”_


## v063: source [14] How Speculative Decoding Accelerates LLM Token Generation

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** Instead of the target model generating one token per forward pass, it receives a sequence of *K* candidate tokens from the draft model , , .

> l language model.

However, because the draft model is much smaller, its sequential forward passes may be significantly cheaper.

### Step 2: Parallel target-model verification

The target model processes the prompt and candidate sequence using causal attention.

It evaluates the probability distributions associated with the candidate positions in one forward pass. [...] Instead of generating one token through the target model in each iteration, the system attempts to accept multiple candidate tokens after a single target-model verification pass.

SPECULATIVE DECODING ARCHITECTURE

The draft model generates tokens sequentially, while the target model verifies the proposed positions together.

> okens and then validates those candidates using the original target model. The most common implementation uses two language models. Draft model: A smaller and faster language model that proposes several tokens. Target model: A larger language model responsible for verifying candidates and determining the final output. Instead of generating one token through the target model in each iteration, the system attempts to accept multiple candidate tokens after a single target-model verification pass. SPECULATIVE DECODING ARCHITECTURE The draft model generates tokens sequentially, while the target model verifies the proposed positions together. The essential insight is that verifying a sequence of p

> _k) \] where k k k is the speculation length. For example: \[ Y=(y_1,y_2,y_3,y_4) \] The draft model generates these tokens autoregressively, just like a conventional language model. However, because the draft model is much smaller, its sequential forward passes may be significantly cheaper. Step 2: Parallel target-model verification The target model processes the prompt and candidate sequence using causal attention. It evaluates the probability distributions associated with the candidate positions in one forward pass. These distributions can be represented as: \[ p_i(x)=P_{\text{target}}(x\mid C,y_1,\ldots,y_{i-1}) \] where C C C represents the previously confirmed context. The draft model 

> alls exceed the additional costs introduced by drafting and verification. Several conditions can lead to disappointing results. Low token acceptance If the draft model frequently proposes incorrect continuations, the target model rejects candidates early. The draft model may have spent time generating tokens that never become part of the final output. Expensive verification Target-model verification is not free. Processing several speculative positions in one pass requires additional attention and computation. Although batched position processing can be more efficient than repeated decoding steps, the performance difference depends on hardware and sequence length. Large draft models A draft 

> kens.

## 5. The Mathematics Behind Exact Speculative Sampling

One of the most important properties of classical speculative decoding is that it can preserve the target model's sampling distribution. [...] For example:

\[ Y=(y\_1,y\_2,y\_3,y\_4) \]

The draft model generates these tokens autoregressively, just like a conventional language model.

However, because the draft model is much smaller, its sequential forward passes may be significantly cheaper.

### Step 2: Parallel target-model verification

The target model processes the prompt and candidate sequence using causal attention.

It evaluates the probability distributions associated with the candidate positions in one forward pass. 

> cally be organized more efficiently. This is where speculative decoding becomes interesting. Instead of asking the large language model to independently generate every token, speculative decoding introduces a smaller, faster model that predicts several candidate tokens in advance. The larger model then verifies those predictions in a single forward pass. When implemented correctly, this approach can significantly reduce generation latency while preserving the target model's output distribution. The technique was formalized in the paper Fast Inference from Transformers via Speculative Decoding by Yaniv Leviathan, Matan Kalman, and Yossi Matias, published at ICML 2023. The researchers demonstr

> If the entire draft sequence is accepted, the target model can also provide an additional next token from the same verification pass, subject to the generation stopping conditions.

This is why a single speculative iteration can sometimes advance generation by k+1k+1k+1 tokens.

## 5. The Mathematics Behind Exact Speculative Sampling

One of the most important properties of classical speculative decoding is that it can preserve the target model's sampling distribution. [...] For example:

\[ Y=(y\_1,y\_2,y\_3,y\_4) \]

The draft model generates these tokens autoregressively, just like a conventional language model.

However, because the draft model is much smaller, its sequential forward passes may be significantly cheaper.

### Step 2: Parallel target-model verification

The target model processes the prompt and candidate sequence using causal attention.

It evaluates the probability distributions associated with the candidate positions in one forward pass. [...] Instead of generating one token through the target model in each iteration, the system attempts to accept multiple candidate tokens after a single target-model verification pass.

SPECULATIVE DECODING ARCHITECTURE

The draft model generates tokens sequentially, while the target model verifies the proposed positions together.


## v064: source [7] Relation between prognostics predictor evaluation metrics and local interpretability SHAP values

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** SHAP values can be used to analyze the outcome of increasingly complex algorithms , and the results indicate that SHAP values track closely with prognostics metrics .

> r, we use the SHAP model (SHapley Additive exPlanations) from the field of eXplainable Artificial Intelligence (XAI) to analyze the outcome of three increasingly complex algorithms: Linear Regression, Multi-Layer Perceptron, and Echo State Network. Our goal is to test the hypothesis that the prognostics metrics correlate with the SHAP model's explanations, i.e., the SHAP values. We use baseline data from a standard data set that contains several hundred run-to-failure trajectories for jet engines. The results indicate that SHAP values track very closely with these metrics with differences observed between the models that support the assertion that model complexity is a significant factor to 

> s. The results indicate that SHAP values track very closely with these metrics with differences observed between the models that support the assertion that model complexity is a significant factor to consider when explainability is a consideration in prognostics.
...
Redirecting

Maintenance decisions in domains such as aeronautics are becoming increasingly dependent on being able to predict the failure of components and systems. When data-driven techniques are used for this prognostic task, they often face headwinds due to their perceived lack of interpretability. To address this issue, this paper examines how features used in a data-driven prognostic approach correlate with established met

> Redirecting

Maintenance decisions in domains such as aeronautics are becoming increasingly dependent on being able to predict the failure of components and systems. When data-driven techniques are used for this prognostic task, they often face headwinds due to their perceived lack of interpretability. To address this issue, this paper examines how features used in a data-driven prognostic approach correlate with established metrics of monotonicity, trendability, and prognosability. In particular, we use the SHAP model (SHapley Additive exPlanations) from the field of eXplainable Artificial Intelligence (XAI) to analyze the outcome of three increasingly complex algorithms: Linear Regression,

> th differences observed between the models that support the assertion that model complexity is a significant factor to consider when explainability is a consideration in prognostics.
...
Redirecting

Maintenance decisions in domains such as aeronautics are becoming increasingly dependent on being able to predict the failure of components and systems. When data-driven techniques are used for this prognostic task, they often face headwinds due to their perceived lack of interpretability. To address this issue, this paper examines how features used in a data-driven prognostic approach correlate with established metrics of monotonicity, trendability, and prognosability. In particular, we use the


## v065: source [2] llama.cpp/tools/quantize/README.md at master · ggml-org/llama.cpp · GitHub

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For an 8B model, it's about 5.0 GB .

> 2 865.09 ±8.30 text generation t/s @ 128 76.71 ±0.20 71.93 ±1.52 69.53 ±0.18 67.23 ±1.08 58.67 ±3.13 50.93 ±0.08 Measure F16 bits/weight 16.0005 size (GiB) 14.96 prompt processing t/s @ 512 923.49 ±0.53 text generation t/s @ 128 29.17 ±0.04 Background information on llama-quantize k-quants k-quants improvements and i-quants #2707 #2807 #4773 - 2-bit i-quants (inference) #4856 - 2-bit i-quants (inference) #4861 - importance matrix #4872 - MoE models #4897 - 2-bit quantization #4930 - imatrix for all k-quants #4951 - imatrix on the GPU #4969 - imatrix for legacy quants #4996 - k-quants tuning #5060 - Q3_K_XS #5196 - 3-bit i-quants quantization tuning , another one , and another one You can’t p

> 81 ±21.44 | 752.52 ±0.99 | 758.69 ±7.43 | 812.01 ±10.82 | 865.09 ±8.30 |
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
``` [...] When runni

> oc) · 12.1 KB master / README.md Copy path Top File metadata and controls Preview Code Blame 196 lines (146 loc) · 12.1 KB Raw Copy raw file Download raw file Outline Edit and raw actions quantize This tool takes a GGUF input model file, typically in a high-precision format like F32 or BF16, and converts it to a quantized format. Quantization reduces the precision of model weights (e.g., from 32-bit floats to 4-bit integers), which shrinks the model's size and can speed up inference. This process however, may introduce some accuracy loss which is usually measured in Perplexity (ppl) and/or Kullback–Leibler Divergence (kld). This can be minimized by using a suitable imatrix file. You can also

> s however, may introduce some accuracy loss which is usually measured in Perplexity (ppl) and/or Kullback–Leibler Divergence (kld). This can be minimized by using a suitable imatrix file. You can also use the GGUF-my-repo space on Hugging Face to build your own quants without any setup. It syncs from llama.cpp main every 6 hours. Overview Quantization is done in two phases: Convert the original model to GGUF format. Quantize the converted GGUF file. If the model supports multimodal inputs (images or audio), you also need to convert and quantize the multimodal encoders and projectors. To perform these tasks, you need to install the Python requirements: python3 -m pip install -r requirements.t

> s or audio), you also need to convert and quantize the multimodal encoders and projectors. To perform these tasks, you need to install the Python requirements: python3 -m pip install -r requirements.txt Or if you use uv : uv pip install -r requirements.txt --index-strategy unsafe-best-match Prepare the input GGUF file To convert a model from a Hugging Face repo, you can use a command like the following: python convert_hf_to_gguf.py --outfile gemma-4-E2B-it-bf16.gguf --outtype bf16 --remote google/gemma-4-E2B-it Notes: In the usual case where the model is distributed in 16-bit format, --outtype auto (or omitting --outtype entirely) also works well. If you have previously downloaded the model 

> e/gemma-4-E2B-it Notes: In the usual case where the model is distributed in 16-bit format, --outtype auto (or omitting --outtype entirely) also works well. If you have previously downloaded the model locally, specify the directory and remove the --remote flag. For compatibility reasons, the Python requirements install transformers 4, but more and more models (like Gemma 4) require transformers 5. You can safely pip install -U transformers to get the latest version. Quantize the GGUF After you have created a high-quality GGUF version of the model, you use llama-quantize to apply quantization. For example, quantize to Q4_K_M using a command like the following: ./build/bin/llama-quantize gemma-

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


## v066: source [1] What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** This is particularly prevalent when a tool returns unexpected data formats or empty results .

>  step's output feeds the next. Unlike ReAct, the sequence is determined at design time rather than dynamically at inference time. See prompt chaining for a direct comparison. Failure modes in ReAct agents ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference. Reasoning trace drift is a

> ructure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results

>  it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.

> What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon Introducing Voice 3, our most advanced voice agent yet. Hear it for yourself. Sign in Get a demo Glossary ReAct (agent pattern) The ReAct agent pattern (short for Reasoning and Acting) is an LLM prompting and inference architecture in which the model alternates between generating explicit reasoning traces ("Thought" steps) and executing tool calls ("Action" steps), with the results of those tool calls ("Observation" steps) fed back into the model's context before the next reasoning step. This interleaved loop continues until the model determines it has sufficient information to produce a final answer. First described in 

> are suppressed from the user-facing output (they are internal reasoning) and Observation injection is handled by the framework rather than manually formatted in the prompt. AI observability tooling that captures the full Thought-Action-Observation trace for each run is essential for debugging — errors often lie in a specific Observation that produced an unexpected model response. Integrating human-in-the-loop review for agent actions where incorrect tool calls have irreversible consequences is standard in regulated deployments. Learn more A2A protocol Agent assist vs AI agent Agent harness Agentic AI Agentic commerce Agentic RAG Agentic search Agentic workflow Agent skills Agent sprawl Agent

> -loop vs human-on-the-loop Hybrid search Inference time Intelligent Virtual Agent (IVAs) Intent detection Intent recognition ISO 27001 ISO 42001 Knowledge graph KV cache LangGraph Latency LLM as a judge LLM benchmark LLM router LLM token usage MCP context bloat MCP gateway MCP tool poisoning Mixture of experts Model card Deliver the concierge experiences your customers deserve Get a demo

The ReAct agent pattern (short for Reasoning and Acting) is an LLM prompting and inference architecture in which the model alternates between generating explicit reasoning traces ("Thought" steps) and executing tool calls ("Action" steps), with the results of those tool calls ("Observation" steps) fed back 

> The ReAct agent pattern (short for Reasoning and Acting) is an LLM prompting and inference architecture in which the model alternates between generating explicit reasoning traces ("Thought" steps) and executing tool calls ("Action" steps), with the results of those tool calls ("Observation" steps) fed back into the model's context before the next reasoning step. This interleaved loop continues until the model determines it has sufficient information to produce a final answer. First described in [...] The ReAct loop is powered by function calling capabilities in modern LLMs combined with a prompting structure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.


## v067: source [26] GGUF Quantization Levels: Q4_K_M, Q5_K_M, Q8_0 | QuantizeLab

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It's described as "closer to the original" , "very good" , or "near-lossless for most tasks" .

> | Q4\_0 | 4.25 bpw | ~45% | Minimal perplexity increase on most models (~0.1-0.3 PPL). No importance grouping. | Maximum speed on CPU (no grouping overhead). Good when raw throughput matters over quality. |
| Q4\_K\_Mrecommended | 4.5 bpw | ~48% | Industry-standard balance. ~0.05-0.15 PPL increase over FP16. Uses importance grouping for sensitive layers. | Default choice for most deployments. Best speed/quality trade-off across all model sizes. | [...] → Q8\_0 is useful as a reference point for testing but overpriced in storage for daily use.

## Which level should you pick?

### For CPU inference (llama.cpp)

Q4\_K\_M is the default for a reason — it offers the best speed/quality ratio on nearly every model. RAM-constrained systems (8-16 GB) should stick to Q4\_K\_M on 7B models. Systems with 32 GB+ can comfortably run Q5\_K\_M on 7B or Q4\_K\_M on 13B.

### For GPU inference [...] | Q5\_0 | 5.15 bpw | ~54% | Near-negligible quality loss (~0.02-0.08 PPL). No importance grouping. | When you want higher quality than Q4 but can accept the file size increase. |
| Q5\_K\_Mrecommended | 5.4 bpw | ~57% | Near-lossless for most tasks. ~0.01-0.05 PPL increase. Importance grouping on key layers. | Production deployments where quality is critical but storage is not the bottleneck. |


## v068: source [17] CAP Theorem in Distributed Systems

**Question (cap-theorem):** What does the CAP theorem say about distributed data stores?

**Sentence:** The system remains operational and responsive, even if some nodes fail .

> specific needs. Understanding the CAP Theorem The CAP theorem, introduced by computer scientist Eric Brewer, states that a distributed database system can only guarantee two out of three properties at any given time: Consistency (C) : All nodes in the system see the same data simultaneously, ensuring data accuracy. Availability (A) : The system remains operational and responsive, even if some nodes fail. Partition Tolerance (P) : The system continues to function despite network partitions or communication breakdowns between nodes. Database Categories Based on CAP Theorem CP (Consistency and Partition Tolerance) Databases CP systems prioritize data consistency and can handle network partition

> uides DevOps Java Developer Guides Trends Virtual Reality Websites Uncategorized Recent Posts Interested in working with Backend ? These roles are hiring now. Loading jobs... Scroll to Top

1. Consistency (C): All nodes in the system see the same data simultaneously, ensuring data accuracy.
2. Availability (A): The system remains operational and responsive, even if some nodes fail.
3. Partition Tolerance (P): The system continues to function despite network partitions or communication breakdowns between nodes.

## Database Categories Based on CAP Theorem

### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, pot

> munication breakdowns between nodes. Database Categories Based on CAP Theorem CP (Consistency and Partition Tolerance) Databases CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include: MongoDB (with strong consistency settings): Type: NoSQL (Document-based) CAP Preference: CP Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency. HBase : Type: NoSQL (Column-family based) CAP Preference: CP Rationale: HBase employs a master-slave architecture that favors consistency, even if it means rejecting some requests during partitions

> y. HBase : Type: NoSQL (Column-family based) CAP Preference: CP Rationale: HBase employs a master-slave architecture that favors consistency, even if it means rejecting some requests during partitions. CockroachDB : Type: NewSQL (Relational) CAP Preference: CP Rationale: Designed to provide SQL consistency in a distributed environment, CockroachDB may sacrifice availability during partitions to maintain consistency. CP systems are ideal for applications that demand data accuracy at all times, such as financial services, banking, or e-commerce order processing. CA (Consistency and Availability) Databases CA systems maintain consistency and availability but struggle with partition tolerance. T

> tolerance, potentially sacrificing consistency by returning stale or conflicting data. Examples include: Cassandra : Type: NoSQL (Column-family based) CAP Preference: AP Rationale: Cassandra prioritizes high availability and resilience to network issues, allowing for eventual consistency. Amazon DynamoDB : Type: NoSQL (Key-value) CAP Preference: AP Rationale: DynamoDB favors availability and partition tolerance, offering eventual consistency by default with options for strongly consistent reads. Riak : Type: NoSQL (Key-value) CAP Preference: AP Rationale: Riak focuses on maintaining system availability during partitions, allowing temporary data conflicts. AP systems are ideal for application

>  Riak : Type: NoSQL (Key-value) CAP Preference: AP Rationale: Riak focuses on maintaining system availability during partitions, allowing temporary data conflicts. AP systems are ideal for applications that require high availability and can tolerate eventual consistency, such as social media platforms, real-time messaging systems, and logging services. Choosing the Right Database Selecting the appropriate database involves careful consideration of your application’s specific requirements: CP systems : Choose when data consistency is paramount, as in financial services or critical transaction processing. CA systems : Opt for these when partitions are rare, and both consistency and availabilit

> 1. Consistency (C): All nodes in the system see the same data simultaneously, ensuring data accuracy.
2. Availability (A): The system remains operational and responsive, even if some nodes fail.
3. Partition Tolerance (P): The system continues to function despite network partitions or communication breakdowns between nodes.

## Database Categories Based on CAP Theorem

### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include:

MongoDB (with strong consistency settings):

 Type: NoSQL (Document-based)
 CAP Preference: CP
 Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.

HBase: [...] Skip to content



# Navigating the CAP Theorem: A Guide to Selecting the Right Database

 Prachi Kothiyal

#### Jump to

The CAP theorem, a fundamental concept in distributed systems, posits that it’s impossible to simultaneously achieve Consistency (C), Availability (A), and Partition Tolerance (P) in a distributed database system. This principle plays a crucial role in guiding developers and architects in selecting the most appropriate database for their specific needs.


## v069: source [5] Rotary Position Embedding (RoPE) — Knowledge Base

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** It has "won across the open-weights frontier," displacing every competing positional encoding method, including sinusoidal addition, learned absolute, T5 relative, and ALiBi .

> d into the geometry of Q and K rather than added to the residual stream. By mid-2026 it has won across the open-weights frontier: Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek-V2/V3, Gemma 2/3, Phi-3/4, Yi, and most other decoder-only [...] RoPE has displaced every competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it.
 Context extension to 128k+ tokens works by adjusting the base θ (Llama 3.1 uses 500,000 vs the original 10,000) or by re-scaling the position index (NTK-aware, Linear PI, YaRN, LongRoPE), often with a brief continued-pretraining phase. [...] 

> Rotary Position Embedding (RoPE) — Knowledge Base Skip to main content TL;DR RoPE (Su et al. 2021, RoFormer, arXiv:2104.09864) injects position by rotating pairs of dimensions in Q and K by an angle m · θ_i, where m is the token index and θ_i is a per-dimension frequency. The dot product between a rotated query at position m and a rotated key at position n depends only on (m − n), so attention scores naturally capture relative position with no learned positional parameters. RoPE has displaced every competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it. Co

> ery competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it. Context extension to 128k+ tokens works by adjusting the base θ (Llama 3.1 uses 500,000 vs the original 10,000) or by re-scaling the position index (NTK-aware, Linear PI, YaRN, LongRoPE), often with a brief continued-pretraining phase. Implementation is a few dozen lines, the kernel is fused into Flash Attention 3 with zero extra HBM traffic, and it composes cleanly with GQA, MLA, FP8 and chunked prefill. Overview Self-attention as defined by Vaswani et al. is permutation-equivariant: shuffling th

> e. The original Transformer added sinusoidal positional encodings to token embeddings at the input. BERT and GPT-2 learned an absolute position embedding per slot up to a fixed maximum. T5 added a learned relative-position bias to attention scores. All three work, but each has structural drawbacks: input-added encodings interact unpredictably with later layers; learned absolute encodings cannot extrapolate past the maximum training length; explicit relative biases need an extra term in every attention layer. RoPE (Rotary Position Embedding), proposed by Su et al. in 2021, takes a different approach: encode position by rotating the Q and K vectors so that the dot product between query at posi

> m and 2D RoPE on the vision stream. The handful of exceptions matter for completeness: BLOOM and MPT use ALiBi (Press et al. 2021) for train-free length extrapolation; some older encoder models (BERT, RoBERTa, T5) use learned absolute or relative-bias encodings; some research baselines (Mamba) skip positional encoding entirely because the state-space recurrence inherently encodes order. None has matched RoPE's combination of zero learned parameters, frontier-quality short-context performance and clean extension to long context. Inference engine support is universal: vLLM, TensorRT-LLM, SGLang, Hugging Face TGI and llama.cpp all ship fused RoPE kernels that apply the rotation in the same kern

> attention sinks (Xiao et al. 2023). The 'sink token' phenomenon — softmax concentrating on the first few tokens — interacts with RoPE because the leading tokens have small rotation angles. Some long-context recipes (StreamingLLM, attention-sink-aware caches) modify RoPE to keep the first few tokens always available with their original positional rotations. Bidirectional models. RoPE was designed for causal decoder attention. In bidirectional encoders (BERT-style), the relative-position property still works but the model has less to gain because input-added or learned-absolute encodings are already cheap. Most encoder models stay with learned absolute or T5-style relative biases. Competing ap

> RoPE (Rotary Position Embedding), proposed by Su et al. in 2021, takes a different approach: encode position by rotating the Q and K vectors so that the dot product between query at position m and key at position n depends only on (m − n). Position information is baked into the geometry of Q and K rather than added to the residual stream. By mid-2026 it has won across the open-weights frontier: Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek-V2/V3, Gemma 2/3, Phi-3/4, Yi, and most other decoder-only [...] RoPE has displaced every competing positional encoding (sinusoidal addition, learned absolute, T5 relative, ALiBi) in modern decoder-only LLMs — Llama 1/2/3, Qwen 1/2/3, Mistral, DeepSeek, Gemma 2/3 and Phi all use it.
 Context extension to 128k+ tokens works by adjusting the base θ (Llama 3.1 uses 500,000 vs the original 10,000) or by re-scaling the position index (NTK-aware, Linear PI, YaRN, LongRoPE), often with a brief continued-pretraining phase. [...] Native long-context training: instead of post-hoc scaling, train at long context from scratch with a large base θ. Llama 3.1's rope\_theta = 500,000 (vs the original 10,000) makes the low-frequency dimensions rotate more slowly, naturally supporting 128k context. DeepSeek-V3 follows the same pattern. The downside is more expensive pretraining; the upside is the cleanest quality at the target length.


## v070: source [1] pandas - Python Data Analysis Library

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** It also provides broader support for data types such as `decimal`, `date`, and nested types .

> s within the ExtensionArray interface Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types. As of pandas 2.0, one can feasibly utilize PyArrow as an alternative data representation to NumPy with advantages such as: Consistent NA support for all data types; Broader support of data types such as decimal , date and nested types; Better interoperability with other dataframe libraries based on Arrow. Motivation # While all the functionality described in the previous paragraph is currently optional, PyArrow has significant integra

> 2023: Changed proposal to make pyarrow required in pandas 3.0 instead of 2.1 [^1] https://pandas.pydata.org/docs/development/roadmap.html#apache-arrow-interoperability [^2] https://arrow.apache.org/powered_by/

Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types. [...] As of pandas 2.0, one can feasibly utilize PyArrow as an alternative data representation to NumPy with advantages such as:

1. Consistent `NA` support for all data types;
2. Broader support of data types such as `decimal`, `date` and nested types;
3. Better i

> ternative data representation to NumPy with advantages such as:

1. Consistent `NA` support for all data types;
2. Broader support of data types such as `decimal`, `date` and nested types;
3. Better interoperability with other dataframe libraries based on Arrow.

## Motivation # [...] Avoiding runtime checking if PyArrow is available to perform PyArrow object inference during constructor or indexing operations
 NumPy object dtype will be avoided as much as possible. This means that every dtype that has a PyArrow equivalent is inferred automatically as such. This includes:
 decimal
 binary
 nested types (list or dict data)
 strings
 time
 date

#### Developer benefits #
...
pandas - Python Da

> within the ExtensionArray interface Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyAr

Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types. [...] As of pandas 2.0, one can feasibly utilize PyArrow as an alternative data representation to NumPy with advantages such as:

1. Consistent `NA` support for all data types;
2. Broader support of data types such as `decimal`, `date` and nested types;
3. Better interoperabi

> ect inference during constructor or indexing operations NumPy object dtype will be avoided as much as possible. This means that every dtype that has a PyArrow equivalent is inferred automatically as such. This includes: decimal binary nested types (list or dict data) strings time date Developer benefits # First, this would simplify development of pyarrow-backed datatypes, as it would avoid optional dependency checks. Second, it could potentially remove redundant functionality: - fastparquet engine in read_parquet ; - potentially simplifying the read_csv logic (needs more investigation); - factorization; - datetime/timezone ops. Drawbacks # Including PyArrow would naturally increase the insta

> hat has a PyArrow equivalent is inferred automatically as such. This includes:
 decimal
 binary
 nested types (list or dict data)
 strings
 time
 date

#### Developer benefits #
...
pandas - Python Data Analysis Library PDEP-10: PyArrow as a required dependency for default string inference implementation # Created: 17 April 2023 Status: Accepted Discussion: #52711 #52509 Author: Matthew Roeschke Patrick Hoefler Revision: 1 Table of Contents Abstract Background Motivation Immediate User Benefit 1: pyarrow strings Immediate User Benefit 2: Nested Datatypes Immediate User Benefit 3: Interoperability Future User Benefits: Drawbacks F.A.Q. PDEP-10 History Note While this PDEP mentions adding pyar


## v071: source [4] The pillars of the Well-Architected Framework - Migration Lens

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** This pillar includes the ability to run, monitor, and gain insights into workloads .

> The pillars of the Well-Architected Framework - Migration Lens View a markdown version of this page The pillars of the Well-Architected Framework - Migration Lens Documentation AWS Well-Architected AWS Well-Architected Framework The pillars of the Well-Architected Framework The AWS Well-Architected Framework provides architectural best practices for designing and operating workloads in the cloud. The Framework consists of six pillars: Operational excellence : Includes the ability to run, monitor, and gain insights into workloads. It enables delivering business value and improves supporting processes and procedures. Best practice focus areas include organization, prepare, operate, and evolve.

> ns View a markdown version of this page The pillars of the Well-Architected Framework - Migration Lens Documentation AWS Well-Architected AWS Well-Architected Framework The pillars of the Well-Architected Framework The AWS Well-Architected Framework provides architectural best practices for designing and operating workloads in the cloud. The Framework consists of six pillars: Operational excellence : Includes the ability to run, monitor, and gain insights into workloads. It enables delivering business value and improves supporting processes and procedures. Best practice focus areas include organization, prepare, operate, and evolve.
...
 focus areas include Region selection, alignment to dem

> , and gain insights into workloads. It enables delivering business value and improves supporting processes and procedures. Best practice focus areas include organization, prepare, operate, and evolve. Security : Includes the ability to protect information, systems, and assets. It enables delivering business value through risk assessments and mitigation strategies. Best practice focus areas include security foundations, identity and access management, detection, infrastructure protection, data protection, incident response, and application security. Reliability : Includes the ability of a workload to recover from infrastructure or service disruptions. Ensures a workload performs its intended 

> cted Framework whitepaper . Pillars Operational excellence Security Reliability Performance efficiency Cost optimization Sustainability Document Conventions Migration lifecycle Operational excellence Did this page help you? - Yes Thanks for letting us know we're doing a good job! If you've got a moment, please tell us what we did right so we can do more of it. Did this page help you? - No Thanks for letting us know this page needs work. We're sorry we let you down. If you've got a moment, please tell us how we can make the documentation better.

The AWS Well-Architected Framework provides architectural best practices for designing and operating workloads in the cloud. The Framework consists 

> otection, incident response, and application security. Reliability : Includes the ability of a workload to recover from infrastructure or service disruptions. Ensures a workload performs its intended function correctly and consistently when it's expected to. It enables dynamically acquiring computing resources to meet demand, and mitigating disruptions such as misconfigurations and transient network issues. Best practice focus areas include foundations, workload architecture, change management, and failure management. Performance efficiency : Focuses on the efficient use of computing resources to meet requirements. It enables maintaining efficiency as demand changes and technologies evolve. 

> operating cost-aware systems that minimize costs, maximize return on investment, and achieve business outcomes. Best practice focus areas include Cloud Financial Management, expenditure and usage awareness, resource cost-effectiveness, resource demand and supply management, and optimization. Sustainability : Focuses on environmental impacts, especially energy consumption and efficiency, since they are important levers for architects to inform direct action to reduce resource usage. Best practice focus areas include Region selection, alignment to demand, software and architecture, data, hardware and services, and process and culture. For more information on the Framework and its pillars, see 

> The AWS Well-Architected Framework provides architectural best practices for designing and operating workloads in the cloud. The Framework consists of six pillars:
...
The pillars of the Well-Architected Framework - Migration Lens View a markdown version of this page The pillars of the Well-Architected Framework - Migration Lens Documentation AWS Well-Architected AWS Well-Architected Framework The pillars of the Well-Architected Framework The AWS Well-Architected Framework provides architectural


## v072: source [10] Mixture of Experts in Large Language Models: Intuition, Methods, and System Design

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** Expert Processing: The selected experts then process the token .

> The model contains multiple experts (often implemented as independent MLPs).
   A router (or gate) decides which expert(s) should process each token.
   Only a small subset of experts (top-1 or top-2) are used per token.

This allows the overall parameter count to grow into the trillions while maintaining compute cost comparable to a much smaller dense model.

## 3. Core MoE Architecture [...] At its core, an MoE layer is a replacement for the standard feed-forward network (FFN) inside a Transformer block.

## Structure:

1.   Input token embedding is passed into the router.
2.   The router computes a probability distribution over experts.
3.   A top-k selection is performed (commonly top-1 or top-2).
4.   The selected expert MLP(s) process the token.
5.   Their outputs are combined (often via weighted sum using gate probabilities).

Formally: [...] A linear projection maps token embeddings into expert scores.
   Softmax converts scores into probabilities.
   Top-k probabilities are chosen.

Press enter or click to view image in full size

Image 5

4.2 Top-k Routing

   Most MoE models use top-1 or top-2 selection.
   Top-1 (Switch Transformer): Simplifies training, reduces comms, but may reduce model robustness.
   Top-2 (GShard, DeepSpeed-MoE): Improves expressivity at the cost of more compute.

## 4.3 Load Balancing


## v073: source [7] Free-Threaded Python — What It Actually Means for Your Code

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** This design choice, made in 1991, simplified CPython's memory management, made C extensions easier to write, and facilitated reasoning about thread safety , .

> That sentence is no longer unconditionally true.

Python 3.13 introduced a free-threaded build — an experimental opt-in where the GIL is disabled. Python 3.14, released in October 2025, graduated that build from experimental to officially supported via PEP 779. It’s not the default yet. It may not be the default for another two or three years. But it’s real, it’s stable enough to…

## Create an account to read the full story. [...] The Global Interpreter Lock — the GIL — was a design decision made in 1991 to simplify CPython’s memory management. It worked. It made Python easier to write C extensions for, easier to reason about thread safety, and easier to integrate with the C libraries that power most of the scientific computing world. It also meant that multi-threaded Python programs, no matter how many cores you threw at them, were effectively single-threaded for CPU-bound work. [...] [](

Listen

Share

_Python 3.14 officially supports running without the GIL. After three decades of “Python can’t do real parallelism,” that’s now technically wrong. Here’s what changed, what it actually means for your code today, what it still doesn’t fix, and the honest timeline for when it matters in production._

Press enter or click to view image in full size

Image 3


## v074: source [2] State | Terraform | HashiCorp Developer

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** Critically, this file should not be directly edited by users; instead, Terraform provides CLI commands (`terraform state`) for basic modifications .

>  storing state in HCP Terraform or a remote backend to securely store state and collaborate with team members. Avoid storing your state in a version control system or other storage solution that does not support Terraform state locking and secure access control, because doing so can result in data loss or exposure of secrets stored in the state file. Inspection and Modification Terraform stores your workspaces state as a JSON text file. Do not directly edit this file. Terraform provides the terraform state command to perform basic modifications of the state using the CLI. The CLI usage and output of the state commands is structured to be friendly for Unix tools such as grep, awk, etc. Additi

> em or other storage solution that does not support Terraform state locking and secure access control, because doing so can result in data loss or exposure of secrets stored in the state file.

## Inspection and Modification

Terraform stores your workspaces state as a JSON text file. Do not directly edit this file. Terraform provides the terraform state command to perform basic modifications of the state using the CLI. [...] Terraform expects a one-to-one mapping between configured resource instances and remote objects. Normally that is guaranteed by Terraform being the one to create each object and record its identity in the state, or to destroy an object and then remove the binding for it.

> aform state command to perform basic modifications of the state using the CLI. The CLI usage and output of the state commands is structured to be friendly for Unix tools such as grep, awk, etc. Additionally, the CLI insulates users from any format changes within the state itself. The Terraform project will keep the CLI working while the state format underneath it may shift. Terraform expects a one-to-one mapping between configured resource instances and remote objects. Normally that is guaranteed by Terraform being the one to create each object and record its identity in the state, or to destroy an object and then remove the binding for it. If you add or remove bindings in the state by other

> For more information on why Terraform requires state and why Terraform cannot function without state, please see the page state purpose . Storing State By default, Terraform stores each workspace's state in a local file named terraform.tfstate , and a backup of the previous state in terraform.tfstate.backup . Storing state locally requires no additional configuration, but limits the ability to collaborate with others, and risks losing workspace state if the local state file is lost. We recommend storing state in HCP Terraform or a remote backend to securely store state and collaborate with team members. Avoid storing your state in a version control system or other storage solution that does 

> configuration. Terraform uses your workspace's state to map real world resources to your configuration, keep track of metadata, and to improve performance for large infrastructures.

Terraform uses state to determine which changes to make to your infrastructure. Prior to any operation, Terraform does a refresh to update the state with the real infrastructure. [...] Avoid storing your state in a version control system or other storage solution that does not support Terraform state locking and secure access control, because doing so can result in data loss or exposure of secrets stored in the state file.

## Inspection and Modification

Terraform stores your workspaces state as a JSON text fil

>  any operation, Terraform does a refresh to update the state with the real infrastructure. The primary purpose of Terraform state is to store bindings between objects in a remote system and resource instances declared in your configuration. When Terraform creates a remote object in response to a change of configuration, it records the identity of that remote object against a particular resource instance, and potentially updates or deletes that object in response to future configuration changes. For more information on why Terraform requires state and why Terraform cannot function without state, please see the page state purpose . Storing State By default, Terraform stores each workspace's st

> # State

Terraform must store state about your workspace's managed infrastructure and configuration. Terraform uses your workspace's state to map real world resources to your configuration, keep track of metadata, and to improve performance for large infrastructures.

Terraform uses state to determine which changes to make to your infrastructure. Prior to any operation, Terraform does a refresh to update the state with the real infrastructure. [...] Avoid storing your state in a version control system or other storage solution that does not support Terraform state locking and secure access control, because doing so can result in data loss or exposure of secrets stored in the state file.

## Inspection and Modification

Terraform stores your workspaces state as a JSON text file. Do not directly edit this file. Terraform provides the terraform state command to perform basic modifications of the state using the CLI. [...] Terraform expects a one-to-one mapping between configured resource instances and remote objects. Normally that is guaranteed by Terraform being the one to create each object and record its identity in the state, or to destroy an object and then remove the binding for it.


## v075: source [7] Mixture of experts: How an ensemble of AI models act as one | Deepgram

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** Expert-Choice (EC) Routing: In this alternative approach, experts, instead of tokens, choose their top-k most relevant tokens .

> read Announcements Deepgram Deepgram is acquiring Daily, makers of Pipecat, to offer the first complete, production-ready, open stack for conversational voice AI Announcements

To decide which tokens should be assigned to which experts, the EC method uses a “token-to-expert score matrix.” This matrix scores the compatibility between each token and each expert, ranking which experts would best fit each token. Based on these scores, the most relevant tokens for each expert are selected via a “top-k function”. The k here refers to the number of tokens chosen for each expert. [...] Unlike traditional MoE models, the EC routing method is founded on a different approach to assigning “experts” to “

> too many examples being routed to a single or a particular subset of experts. Additionally, Google Research proposed “Expert Choice Routing” in November 2022, aiming to improve upon the potential flaw and explicitly targeting language models. Unlike traditional MoE models, the EC routing method is founded on a different approach to assigning “experts” to “tokens” within a Mixture-of-Experts (MoE) model. Instead of assigning tokens to experts as traditional MoE models do, EC reverses this process, assigning experts to tokens based on their importance or difficulty. EC routing sets an “expert capacity” value to regulate how many tokens an expert can handle simultaneously. It’s calculated as th

> k function”. The k here refers to the number of tokens chosen for each expert. [...] Unlike traditional MoE models, the EC routing method is founded on a different approach to assigning “experts” to “tokens” within a Mixture-of-Experts (MoE) model. Instead of assigning tokens to experts as traditional MoE models do, EC reverses this process, assigning experts to tokens based on their importance or difficulty. [...] EC routing sets an “expert capacity” value to regulate how many tokens an expert can handle simultaneously. It’s calculated as the average number of tokens per expert in a batch of input sequences, which is then multiplied by a “capacity factor”. The capacity factor is a variable 

> rts work on each token, providing flexibility in allocating computation resources. To decide which tokens should be assigned to which experts, the EC method uses a “token-to-expert score matrix.” This matrix scores the compatibility between each token and each expert, ranking which experts would best fit each token. Based on these scores, the most relevant tokens for each expert are selected via a “top-k function”. The k here refers to the number of tokens chosen for each expert. Once the most relevant tokens have been identified for each expert, a permutation function is applied to arrange the data. This means reshuffling the data so that each expert gets its assigned tokens, allowing for e

>  within a Mixture-of-Experts (MoE) model. Instead of assigning tokens to experts as traditional MoE models do, EC reverses this process, assigning experts to tokens based on their importance or difficulty. [...] EC routing sets an “expert capacity” value to regulate how many tokens an expert can handle simultaneously. It’s calculated as the average number of tokens per expert in a batch of input sequences, which is then multiplied by a “capacity factor”. The capacity factor is a variable that determines the average number of experts each token can be assigned to. By adjusting the capacity factor, researchers can control how many experts work on each token, providing flexibility in allocating

> ince inactive parts of the network are not processed. The MoE layer can be stacked hierarchically, where the primary MoE selects a sparsely weighted combination of "experts." Each combination utilizes a MoE layer. Moreover, the authors also introduced an innovative technique called Noisy Top-K Gating. This mechanism adds a tunable Gaussian noise to the gating function, retains only the top K values, and assigns the rest to negative infinity, translating to a zero gating value. Such an approach ensures the sparsity of the gating network while maintaining robustness against potential discontinuities in the gating function output. Interestingly, it also aids in load balancing across the expert 

> To decide which tokens should be assigned to which experts, the EC method uses a “token-to-expert score matrix.” This matrix scores the compatibility between each token and each expert, ranking which experts would best fit each token. Based on these scores, the most relevant tokens for each expert are selected via a “top-k function”. The k here refers to the number of tokens chosen for each expert. [...] Unlike traditional MoE models, the EC routing method is founded on a different approach to assigning “experts” to “tokens” within a Mixture-of-Experts (MoE) model. Instead of assigning tokens to experts as traditional MoE models do, EC reverses this process, assigning experts to tokens based on their importance or difficulty. [...] EC routing sets an “expert capacity” value to regulate how many tokens an expert can handle simultaneously. It’s calculated as the average number of tokens per expert in a batch of input sequences, which is then multiplied by a “capacity factor”. The capacity factor is a variable that determines the average number of experts each token can be assigned to. By adjusting the capacity factor, researchers can control how many experts work on each token, providing flexibility in allocating


## v076: source [2] Advanced HPA in Kubernetes

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** For example, `ceil(9.33)` is `10` .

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
     


> ics like thread-count. Although those fundamental functions serve most use-cases, if we are aware of what can be done more with HPA, we can find better solutions for our problems. Let’s start with internals HPA has an algorithm that looks like this: desiredReplicas = ceil[currentReplicas * ( currentMetricValue / desiredMetricValue )] What does this mean? Let’s break it down! desiredReplicas: Replica count that will be sent to the controller after calculations. ceil(): This is a function that rounds a fractional number upwards. For example ceil(12.18) is 13. currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. currentMetricValue: Current

> nds a fractional number upwards. For example ceil(12.18) is 13. currentReplicas: Current number of pods for a given deployment or any other superset of “scale” object type. currentMetricValue: Current value of metric for a given scaling factor metric. Can be 800m or 1.5Gi, for custom metrics it can be 500 events per second etc. desiredMetricValue: Metric that has been set to comply by HPA. Eventually with all mechanisms HPA provides, your app runs at this metric value. This value should not be too low or too high. Let’s go over an example first. I know it is simple math but we will dive into the philosophy of the formula and we need an example first. Let’s say we have an HPA configuration wi

> value for scaling down operations, 0% for the scaling up operations. Pod metrics are skipped after the pod starts. This period can be set by the “--horizontal-pod-autoscaler-cpu-initialization-period” flag (with a default value of 300 seconds). Example Let’s say we have an HPA configuration with a target CPU usage of 60%, a minimum pod count of 12 and a maximum pod count of 16. Current deployment status is : There are 14 total pods. 10 pods averaging %85 usage. 2 pods are failing. 2 pods are ready but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.

> dy but not sending metrics for a while. This is how calculations are different from the first example calculations: Formula is applied on all normal pods. desiredReplicas = ceil[10*(85/60)] = ceil(14.16) = 15 > 14 It seems like a scaling up operation, so we can continue. If this calculation shows that no scaling is necessary, then we would stop here before calculating remaining pods in. Failed pods and not ready pods are always 0% of the desired value. Now average is [(10*85)+(2*0)]/12 . Pods that have been ready but missing metrics are considered at desired usage for scaling up operations (Note that this is also 0% for scaling down operations). Now average is [(10*85)+(2*0)+(2*60)]/14 = 69.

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


## v077: source [5] GPTQ vs AWQ vs GGUF: Speed, Accuracy & Cost Compared (2026) | Spheron

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** It quantizes everything in a single pass after scaling .

> for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper , Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that "AWQ does not rely on any backpropagation or reconstruction, so it generalizes to different domains and modalities without overfitting the calibration set." That last property is why AWQ has a reputation for holding up better on data it wasn't calibrated on: there's no reconstruction loop to o

> s are the ones you can rent here: H100s, H200s, B200s, and more, billed per minute after a 20-minute minimum runtime, with no contracts. Pick one and you are live in under two minutes. Rent a GPU View Pricing → Or talk to our team →

AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper, Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that

> wing. Verdict: pick GPTQ or AWQ by whichever's Marlin path your vLLM version favors. Compare H200 GPU rental pricing . GPTQ vs AWQ vs GGUF: What Actually Got Benchmarked, and on What GPU Two independent, reproducible benchmarks anchor this comparison, and this post converts both into a cost-per-token view that neither original write-up covered. The first is a 2026 vLLM quantization benchmark run on a single NVIDIA H200 serving Qwen2.5-32B-Instruct. It compares GPTQ and AWQ across two kernel paths each, vLLM's non-Marlin default and the Marlin-accelerated path, and it also quantizes the same model to GGUF Q4 _ K _ M and reports perplexity and HumanEval scores against an FP16 baseline, all on 

> meters in approximately four GPU hours, reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation relative to the uncompressed baseline." The same paper reports end-to-end inference speedups of roughly 3.25x on an A100 and 4.5x on the cheaper A6000 versus FP16. It's a one-shot, calibration-set-driven method: no retraining, but the reconstruction step is sensitive to which calibration data you feed it. AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own 

> GPTQ vs AWQ vs GGUF: Speed, Accuracy & Cost Compared (2026) | Spheron X Discord LinkedIn Share Every "GPTQ vs AWQ" post you'll find describes the Hessian math behind one and the activation-aware scaling behind the other, then declares a winner without ever touching a GPU. That's backwards. The two benchmarks behind this post, run independently on an H200 and an RTX 5090 through vLLM, show something neither format's paper mentions: swapping the serving kernel underneath the same GPTQ or AWQ weights moves throughput by up to 10.9x, while the algorithm choice accounts for a fraction of that. If you're deciding between GPTQ, AWQ, and GGUF for a production deployment, the kernel your inference en

> over the default kernel's 68 tokens/sec. GPTQ's kernel gap is smaller: Marlin-GPTQ hit 712 tokens/sec against the default kernel's 277, a 2.6x jump that converges near AWQ's Marlin speed. Quality: same 2026 benchmark, GGUF Q4 _ K _ M scored 6.74 WikiText-2 perplexity and 51.8% HumanEval Pass@1, best of the three quantized formats versus FP16's 6.56 / 56.1%. Cost: at Spheron's H200 on-demand rate of $5.52/hr (as of 15 Nov 2026), the 10.9x AWQ kernel gap is roughly a 10.9x cost-per-million-token swing. Verdict: pick GPTQ or AWQ by whichever's Marlin path your vLLM version favors. Compare H200 GPU rental pricing . GPTQ vs AWQ vs GGUF: What Actually Got Benchmarked, and on What GPU Two independe

> AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper, Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that "AWQ does not rely on any [...] vLLM's own quantization documentation explains why: the Marlin kernel accelerates GPTQ, AWQ, FP8, and FP4 formats by fusing dequantization into the matrix multiply itself, and it supports GPU architectures from Turing through Hopper. Without that fusion, the default path pays for unpacking INT4 weights back toward full precision as a separate, memory-bound step before the matmul can even start. That's the step Marlin removes, and it's why AWQ's 10.9x jump is larger than GPTQ's 2.6x: AWQ's [...] Every "GPTQ vs AWQ" post you'll find describes the Hessian math behind one and the activation-aware scaling behind the other, then declares a winner without ever touching a GPU. That's backwards. The two benchmarks behind this post, run independently on an H200 and an RTX 5090 through vLLM, show something neither format's paper mentions: swapping the serving kernel underneath the same GPTQ or AWQ weights moves throughput by up to 10.9x, while the algorithm choice accounts for a fraction of


## v078: source [2] LoRA and QLoRA — The Math That Made Fine-Tuning Accessible

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** It achieves this by placing more of its 16 quantization levels near zero (where most weights cluster) and fewer at the extremes, thereby minimizing quantization error for the actual weight distribution , .

>  rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights.

The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory.

### Double quantization

> RA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error.

The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. Thi

> LoRA QLoRA Base model precision FP16/BF16 4-bit NF4 Memory reduction Reduces adapter training cost Reduces base model memory Quality Higher (no quantization error) Slightly lower (quantization introduces small error) Speed Faster training Slightly slower (dequantization overhead) Hardware requirement Still needs significant VRAM for large models Dramatically lower VRAM requirement Best for When you have the GPU memory, want best quality When GPU memory is the constraint

Rule of thumb: [...] QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces 

> LoRA QLoRA Base model precision FP16/BF16 4-bit NF4 Memory reduction Reduces adapter training cost Reduces base model memory Quality Higher (no quantization error) Slightly lower (quantization introduces small error) Speed Faster training Slightly slower (dequantization overhead) Hardware requirement Still needs significant VRAM for large models Dramatically lower VRAM requirement Best for When you have the GPU memory, want best quality When GPU memory is the constraint

Rule of thumb: [...] QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error.

The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights.

The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory.

### Double quantization


## v079: source [9] GGUF Quantization Guide (2026): Q4_K_M Saves 72% VRAM — Q4 vs Q5 vs Q8 | Will It Run AI Blog

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** This makes it roughly 72% smaller than an F16 model .

> Q4_K_M vs Q4_K_S vs Q5_K_M: Choosing a GGUF Quant | Will It Run AI Blog Q4_K_M is a common small-weight starting point; Q5_K_M keeps more precision at a larger size. Q4_K_S is usually smaller than Q4_K_M. Choose among them using the complete memory budget and tests on your task, not a universal claim that one quant is always best. The most useful distinction is weight size versus total memory . A claim such as “72% smaller than F16” can describe an illustrative weight calculation; it does not mean that the entire running workload uses 72% less VRAM . Quick answer: which quant should you compare? Situation A useful comparison What decides it You are trying a model for the first time Q4_K_M ag

> M | 0.44 | 3.1 GB | 6.2 GB | 30.8 GB | Noticeable loss | [...] Quality is good — slightly more loss than Q6\_K but still strong for most tasks. Q5\_K\_M is the sweet spot for users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

### Q4\_K\_M (4-bit K-quant, medium)

The most popular quant level. At ~0.56 bytes per parameter, Q4\_K\_M is 72% smaller than F16. A 7B model fits in ~3.9GB, a 70B model in ~39GB. [...] K\_S (small): More aggressive compression across the board. Smallest file size, lowest quality within the bit depth.
 K\_M (medium): Balanced approach. The most commonly recommended variant. Usuall

> or users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

### Q4\_K\_M (4-bit K-quant, medium)

The most popular quant level. At ~0.56 bytes per parameter, Q4\_K\_M is 72% smaller than F16. A 7B model fits in ~3.9GB, a 70B model in ~39GB. [...] K\_S (small): More aggressive compression across the board. Smallest file size, lowest quality within the bit depth.
 K\_M (medium): Balanced approach. The most commonly recommended variant. Usually the best quality-to-size ratio.
 K\_L (large): Less aggressive compression. Larger file, better quality — but the gap from K\_M is smaller than the gap from K\_M to K\_S.

> an that the entire running workload uses 72% less VRAM . Quick answer: which quant should you compare? Situation A useful comparison What decides it You are trying a model for the first time Q4_K_M against Q5_K_M Can both fit with your context and runtime? Q4_K_M almost fits Q4_K_S, a smaller model or a shorter context Which component actually exceeds the budget? You have spare memory Q5_K_M, Q6_K or Q8_0 Does the quality gain matter on your prompts? The task needs long context A smaller weight file with enough cache headroom Complete workload fit, not weight quality alone You need exact reproducibility Record the exact artifact and settings The quant name alone does not identify the file Fo

> file with enough cache headroom Complete workload fit, not weight quality alone You need exact reproducibility Record the exact artifact and settings The quant name alone does not identify the file For the short concept explanation, start with LLM quantization . For a full memory budget, use how much VRAM an LLM needs . What quantization changes A model contains numerical weights. Quantization stores those weights using a lower-precision representation, often with block scales and mixed tensor types. The downloaded artifact becomes smaller; the reconstructed values are approximate. That approximation can change output. The size of the effect depends on the model, quantization method, calibra

> ypes. The downloaded artifact becomes smaller; the reconstructed values are approximate. That approximation can change output. The size of the effect depends on the model, quantization method, calibration and workload. It is possible for two quants to answer a simple prompt similarly while differing on a task with exact correctness requirements. A higher quant is not a better underlying model. It cannot add knowledge that was absent, fix an unsuitable instruction tune or guarantee correct code. Read the GGUF name correctly Take model-Q4_K_M.gguf : Model name: identifies a model family or checkpoint, but you should also record its exact revision. Q4: names a quantization family; it does not p

> | Quant | Bytes/Param | 7B Model | 14B Model | 70B Model | Quality |
 ---  ---  --- |
| F16 | 2.00 | 14.0 GB | 28.0 GB | 140 GB | Baseline |
| Q8\_0 | 1.06 | 7.4 GB | 14.8 GB | 74.2 GB | Excellent |
| Q6\_K | 0.81 | 5.7 GB | 11.3 GB | 56.7 GB | Very good |
| Q5\_K\_M | 0.69 | 4.8 GB | 9.7 GB | 48.3 GB | Good |
| Q4\_K\_M | 0.56 | 3.9 GB | 7.8 GB | 39.2 GB | Acceptable |
| Q3\_K\_M | 0.44 | 3.1 GB | 6.2 GB | 30.8 GB | Noticeable loss | [...] Quality is good — slightly more loss than Q6\_K but still strong for most tasks. Q5\_K\_M is the sweet spot for users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

### Q4\_K\_M (4-bit K-quant, medium)

The most popular quant level. At ~0.56 bytes per parameter, Q4\_K\_M is 72% smaller than F16. A 7B model fits in ~3.9GB, a 70B model in ~39GB. [...] K\_S (small): More aggressive compression across the board. Smallest file size, lowest quality within the bit depth.
 K\_M (medium): Balanced approach. The most commonly recommended variant. Usually the best quality-to-size ratio.
 K\_L (large): Less aggressive compression. Larger file, better quality — but the gap from K\_M is smaller than the gap from K\_M to K\_S.


## v080: source [7] Advanced RAG: Improving Retrieval-Augmented Generation with Hypothetical Document Embeddings (HyDE)

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Bridging the Semantic Gap It effectively addresses the mismatch in vocabulary, structure, and detail between queries and documents, thereby improving the ability to find relevant information for vague, short, or novel queries .

> dings based on the search query and uses them to retrieve relevant documents from the knowledge base. By creating these hypothetical embeddings, HyDE can guide the retrieval process towards documents that are more likely to contain the relevant information, improving the overall performance of the RAG system.

## How does HyDE work?

The process of HyDE is quite simple: [...] HyDE presents an interesting approach to enhancing RAG models, particularly in out-of-domain scenarios where traditional retrieval methods may face challenges. By attempting to bridge the gap between queries and relevant documents, HyDE aims to enable RAG models to access and utilize external knowledge more effectively.

> It becomes a real problem in out-of-domain scenarios, for example with highly technical topics, mainly because the embedding model can't encode the specifics of out-of-domain semantic meaning. HyDE addresses this gap. It generates hypothetical documents from the search query, embeds them, and uses those embeddings to retrieve relevant documents from the knowledge base. The hypothetical embeddings steer retrieval towards documents that are more likely to contain the information you need, which improves the overall performance of the RAG system. How does HyDE work? The HyDE process is quite simple: Use a large language model like GPT-3.5 to generate fake documents based on the search query. GP

>  GPT, which writes a generated document, and the Contriever retriever uses that document to find real documents. HyDE process from the paper 'Precise Zero-Shot Dense Retrieval without Relevance Labels' NOTE: The fake documents are only used to find document chunks in your knowledge base. They are not sent to the answer LLM and not used to generate the final response. Example: using HyDE with LlamaIndex In this example, we use the LlamaIndex library to implement HyDE. LlamaIndex is an open-source Python library for building RAG systems over unstructured or semi-structured data. You build an index over your data and then retrieve relevant information with natural language queries, using GPT-st

> n (RAG). Instead of searching your knowledge base with the embedding of the user's question, HyDE first asks a language model to write a fake document that answers the question. It then searches with the embedding of that fake document. Because the fake answer looks more like the real documents than a short question does, the vector search tends to find more relevant chunks. This post explains why plain query-to-document similarity often falls short, how HyDE works, and how to use it in your own RAG system with LlamaIndex's HyDEQueryTransform , including how to customize the prompt that generates the fake documents. If you are new to RAG, start with our introduction to Retrieval-Augmented Ge

>  RAG system with LlamaIndex's HyDEQueryTransform , including how to customize the prompt that generates the fake documents. If you are new to RAG, start with our introduction to Retrieval-Augmented Generation . What are Hypothetical Document Embeddings (HyDE)? In a traditional RAG setup, retrieval is based on the similarity between the user's query and the source document chunks. That similarity is mostly calculated with embeddings, which are vector representations of text. To a good approximation, embeddings capture the semantic meaning of both the documents and the search query. Long story short, traditional RAG looks for document chunks whose meaning is similar to the meaning of the searc

> on, embeddings capture the semantic meaning of both the documents and the search query. Long story short, traditional RAG looks for document chunks whose meaning is similar to the meaning of the search query. One problem with this approach is that the semantic meaning of the search query is not always well represented in the document embeddings. A simple example makes this obvious. If you search for "What is the capital of France?", you expect the retrieval system to return chunks that are semantically similar to "capital of France". But document chunks are usually longer than the query and contain much more information, e.g. about the country France, the city of Paris, its population and so

> HyDE is an innovative technique that aims to improve document retrieval in RAG by generating hypothetical document embeddings that represent the ideal documents to answer a given query. By leveraging these hypothetical embeddings, HyDE guides the retrieval process towards documents that are more likely to contain the relevant information, ultimately improving the performance of RAG models. [...] HyDE generates hypothetical document embeddings based on the search query and uses them to retrieve relevant documents from the knowledge base. By creating these hypothetical embeddings, HyDE can guide the retrieval process towards documents that are more likely to contain the relevant information, improving the overall performance of the RAG system.

## How does HyDE work?

The process of HyDE is quite simple: [...] HyDE presents an interesting approach to enhancing RAG models, particularly in out-of-domain scenarios where traditional retrieval methods may face challenges. By attempting to bridge the gap between queries and relevant documents, HyDE aims to enable RAG models to access and utilize external knowledge more effectively.


## v081: source [1] Understanding Mixture of Experts (MoE): The Architecture Powering Next-Generation Language Models | by Sharan Harsoor | Medium

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** The routing mechanism is not static; it is learned during training through backpropagation .

> 1. For each token, the router produces a score for each expert
2. These scores are converted to probabilities (typically using softmax)
3. The top-k experts with the highest probabilities are selected
4. Weights from the router determine how to combine the experts’ outputs

This is why MoE models are often described in terms of their “sparsity” — the number of experts actually used per token. For example, in a model with 8 experts and sparsity 2, only 2 experts process each token. [...] 1. Initially, all experts are similar (randomly initialised)
2. As training progresses, the router learns to send similar tokens to the same experts
3. These experts become better at processing that type of token
4. This creates a feedback loop that leads to specialization

This specialisation happens organically through backpropagation. For each training example: [...] Even during inference, expert routing is still active — the model dynamically selects which parts of its neural network to activate for each token at each layer.

## Common Misconceptions About MoE

Misconception 1: “Since only the final layer affects the output, only final experts matter.”

This is incorrect. Each layer builds upon the transformations of previous layers. If experts in early layers perform poorly, they negatively impact all subsequent processing.


## v082: source [8] Free-threaded Python - nanobind documentation

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** It replaces the GIL with a more fine-grained locking scheme and implements deep structural changes, such as "biased reference counting" and modified C APIs, to ensure thread safety at a lower level , , .

> aks Packaging Typing Utilities Advanced Split mode Free-threaded Python Object ownership, continued Low-level interface Customizing type creation API Reference C++ API Reference (Core) C++ API Reference (Extras) CMake API Reference Back to top View this page Free-threaded Python ¶ Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so

> ing Miscellaneous notes API API stability Wrappers Container bindings GIL scope guards Immortalization Internal data structures Thread sanitizers

Skip to content

nanobind documentation

Back to top 

View this page

# Free-threaded Python¶

Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, wh

> to acquire/release the GIL and enable parallel regions. These remain useful and should not be removed from existing code: while no longer blocking operations, they set and unset the current Python thread context and inform the garbage collector. The gil_scoped_release RAII scope guard class plays a special role in free-threaded builds, since it releases all argument locks held by the current thread. Attaching a thread context can fail while the interpreter is shutting down , which code running on threads that Python did not create must handle. Immortalization ¶ Python relies on a technique called reference counting to determine when an object is no longer needed. This approach can become a b

> cted by the GIL. They will likewise require supplemental locking. The next section explains a Python-specific locking primitive that can be used in binding code besides the solutions mentioned above. Multi-threaded code that concurrently returns the same C++ instance via the nb::rv_policy::reference policy may observe situations, where multiple Python objects are created that all wrap the same C++ instance (however, this is harmless aside from the duplication). Python locks ¶ Nanobind provides convenience functionality encapsulating the mutex implementation that is part of Python (” PyMutex ”). It is slightly more efficient than OS/language-provided synchronization primitives and generally p

> ts unnamed (i.e., nb::arg().lock() instead of nb::arg("name").lock() ) if the function will never be called with keyword arguments. Processing named arguments causes small binding overheads that may be undesirable if a function that does very little is called at a very high rate. Note Python API and locking : When the lock-protected function performs Python API calls (e.g., using wrappers like nb::dict ), Python may temporarily release locks to avoid deadlocks. Here, even basic reference counting such as a nb::object variable expiring at the end of a scope counts as an API call. These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Pyt

>  . This safety guarantee also extends to list iterators and item/value/key views of maps. Map iterators raise a RuntimeError when they detect concurrent modification. This detection is best-effort and can miss modifications that preserve both the size and the last visited key. Such a miss affects which elements the iteration visits but never memory safety. GIL scope guards ¶ Prior to free-threaded Python, the nanobind scope guards gil_scoped_acquire and gil_scoped_release would normally be used to acquire/release the GIL and enable parallel regions. These remain useful and should not be removed from existing code: while no longer blocking operations, they set and unset the current Python thr

> Skip to content

nanobind documentation

Back to top 

View this page

# Free-threaded Python¶

Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, where operations like Py\_DECREF() can cause cause arbitrary Python code to execute. The semantics of this kind of relaxed critical section are described in the Python documentation.

## Miscellaneous notes¶

## API¶

The following API specific to free-threading has been added: [...] Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so and discusses a few caveats. Besides this page, make sure to review py-free-threading.github.io for a more comprehensive discussion of free-threaded Python. PEP 703 explains the nitty gritty details.

## Opting in¶


## v083: source [16] FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision – PyTorch

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** While the initial focus was on overcoming the memory bandwidth bottleneck, subsequent versions (FlashAttention-2 and FlashAttention-3) illustrate an evolution towards maximizing GPU compute utilization and leveraging specific hardware features to achieve even higher performance closer to theoretical peaks .

>  and softmax rescaling, we operate by blocks and avoid having to read/write from HBM, while obtaining the correct output with no approximation. While FlashAttention-2 can achieve up to 70% theoretical max FLOPS on Ampere (A100) GPUs, it does not yet take advantage of new features on Hopper GPUs to maximize performance. By rewriting FlashAttention to use these new features, we can already significantly speed it up (e.g., from 350 TFLOPS in FlashAttention-2 FP16 forward pass to around 540-570 TFLOPS). We show some results with FlashAttention-3, and compare it to FlashAttention-2, as well as the implementation in Triton and cuDNN (both of which already use new hardware features of Hopper GPUs).

> Title: FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision – PyTorch
# FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision. Attention, as a core layer of the ubiquitous Transformer architecture, is a bottleneck for large language models and long-context applications. FlashAttention (and FlashAttention-2) pioneered an approach to speed up attention on GPUs by minimizing memory reads/writes, and is now used by most libraries to accelerate Transformer training and inference. However, despite its success, FlashAttention has yet to take advantage of new capabilities in modern hardware, with FlashAttention-2 achieving only 35% utilization of 

> tmax operations, and (3) incoherent processing that leverages hardware support for FP8 low-precision. It’s 1.5-2.0x faster than FlashAttention-2 with FP16, up to 740 TFLOPS, i.e., 75% utilization of H100 theoretical max FLOPS. With FP8, FlashAttention-3 reaches close to 1.2 PFLOPS, with 2.6x smaller error than baseline FP8 attention. FlashAttention is an algorithm that reorders the attention computation and leverages tiling and recomputation to significantly speed it up and reduce memory usage from quadratic to linear in sequence length. We use tiling to load blocks of inputs from HBM (GPU memory) to SRAM (fast cache), perform attention with respect to that block, and update the output in HB

> rom quadratic to linear in sequence length. We use tiling to load blocks of inputs from HBM (GPU memory) to SRAM (fast cache), perform attention with respect to that block, and update the output in HBM. Here we show a diagram of FlashAttention forward pass: with tiling and softmax rescaling, we operate by blocks and avoid having to read/write from HBM, while obtaining the correct output with no approximation. While FlashAttention-2 can achieve up to 70% theoretical max FLOPS on Ampere (A100) GPUs, it does not yet take advantage of new features on Hopper GPUs to maximize performance. By rewriting FlashAttention to use these new features, we can already significantly speed it up (e.g., from 35

> nsformer training and inference. However, despite its success, FlashAttention has yet to take advantage of new capabilities in modern hardware, with FlashAttention-2 achieving only 35% utilization of theoretical max FLOPs on the H100 GPU. In this blogpost, we describe three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (2) interleave block-wise matmul and softmax operations, and (3) incoherent processing that leverages hardware support for FP8 low-precision. It’s 1.5-2.0x faster than FlashAttention-2 with FP16, up to 740 TFLOPS, i.e., 75% utilization of H

> Title: FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision – PyTorch
# FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision. Attention, as a core layer of the ubiquitous Transformer architecture, is a bottleneck for large language models and long-context applications. FlashAttention (and FlashAttention-2) pioneered an approach to speed up attention on GPUs by minimizing memory reads/writes, and is now used by most libraries to accelerate Transformer training and inference. However, despite its success, FlashAttention has yet to take advantage of new capabilities in modern hardware, with FlashAttention-2 achieving only 35% utilization of theoretical max FLOPs on the H100 GPU. In this blogpost, we describe three main techniques to speed up attention on Hopper GPUs: exploiting asynchrony of the Tensor Cores and TMA to (1) overlap overall computation and data movement via warp-specialization and (2) interleave block-wise matmul and softmax operations, and (3) incoherent processing that leverages hardware support for FP8 low-precision. It’s 1.5-2.0x faster than FlashAttention-2 with FP16, up to 740 TFLOPS, i.e., 75% utilization of H100 theoretical max FLOPS. With FP8, FlashAttention-3 reaches close to 1.2 PFLOPS, with 2.6x smaller error than baseline FP8 attention. FlashAttention is an algorithm that reorders the attention computation and leverages tiling and recomputation to significantly speed it up and reduce memory usage from quadratic to linear in sequence length. We use tiling to load blocks of inputs from HBM (GPU memory) to SRAM (fast cache), perform attention with respect to that block, and update the output in HBM. Here we show a diagram of FlashAttention forward pass: with tiling and softmax rescaling, we operate by blocks and avoid having to read/write from HBM, while obtaining the correct output with no approximation. While FlashAttention-2 can achieve up to 70% theoretical max FLOPS on Ampere (A100) GPUs, it does not yet take advantage of new features on Hopper GPUs to maximize performance. By rewriting FlashAttention to use these new features, we can already significantly speed it up (e.g., from 350 TFLOPS in FlashAttention-2 FP16 forward pass to around 540-570 TFLOPS). We show some results with FlashAttention-3, and compare it to FlashAttention-2, as well as the implementation in Triton and cuDNN (both of which already use new hardware features of Hopper GPUs).


## v084: source [16] Utilizing PyArrow to improve pandas and Dask workflows | Towards Data Science

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Optional and Evolving: PyArrow support is an *optional backend* and its integration is still evolving .

> PyArrow dtypes were initially introduced in pandas 1.5. The implementation was experimental and I wouldn't recommend using it on pandas 1.5.x. Support for them is still relatively new. pandas 2.0 provides a huge improvement, including making opting into PyArrow backed DataFrames easy. We are still working on supporting them properly everywhere, and thus they should be used with caution until at least pandas 2.1 is released. Both projects work continuously to improve support throughout Dask and [...] We have seen how we can leverage PyArrow in pandas in Dask right now. PyArrow backed string columns have the potential to impact most workflows in a positive way and provide a smooth user experie

> ...] We have seen how we can leverage PyArrow in pandas in Dask right now. PyArrow backed string columns have the potential to impact most workflows in a positive way and provide a smooth user experience with pandas 2.0. Dask has a convenient option to globally avoid NumPy object dtype when possible, which makes opting into PyArrow backed strings even easier. PyArrow also provides huge speedups in other areas where available. The PyArrow `dtype_backend` is still pretty new and has the potential to [...] a copy while casting to NumPy (string, integers with missing values, ...), which brings an unnecessary slowdown. This is where the PyArrow `dtype_backend` comes in. It is implemented as an `A

> h pandas 2.0. Dask has a convenient option to globally avoid NumPy object dtype when possible, which makes opting into PyArrow backed strings even easier. PyArrow also provides huge speedups in other areas where available. The PyArrow `dtype_backend` is still pretty new and has the potential to [...] a copy while casting to NumPy (string, integers with missing values, ...), which brings an unnecessary slowdown. This is where the PyArrow `dtype_backend` comes in. It is implemented as an `ArrowExtensionArray` class in pandas, which is backed by a PyArrow ChunkedArray. As a direct consequence, the conversion from a PyArrow Table to pandas is extremely cheap since it does not require any copies.

> PyArrow dtypes were initially introduced in pandas 1.5. The implementation was experimental and I wouldn't recommend using it on pandas 1.5.x. Support for them is still relatively new. pandas 2.0 provides a huge improvement, including making opting into PyArrow backed DataFrames easy. We are still working on supporting them properly everywhere, and thus they should be used with caution until at least pandas 2.1 is released. Both projects work continuously to improve support throughout Dask and [...] We have seen how we can leverage PyArrow in pandas in Dask right now. PyArrow backed string columns have the potential to impact most workflows in a positive way and provide a smooth user experience with pandas 2.0. Dask has a convenient option to globally avoid NumPy object dtype when possible, which makes opting into PyArrow backed strings even easier. PyArrow also provides huge speedups in other areas where available. The PyArrow `dtype_backend` is still pretty new and has the potential to [...] a copy while casting to NumPy (string, integers with missing values, ...), which brings an unnecessary slowdown. This is where the PyArrow `dtype_backend` comes in. It is implemented as an `ArrowExtensionArray` class in pandas, which is backed by a PyArrow ChunkedArray. As a direct consequence, the conversion from a PyArrow Table to pandas is extremely cheap since it does not require any copies.


## v085: source [1] What’s new in Python 3.15

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** Frame pointers are enabled by default for improved system-level observability .

> r messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing features: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

>  the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> res: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling packa

> he C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling package with Tachyon, ...
...
What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hu

> on-level profiling ( --opcodes ). Shows which bytecode instructions are executing, including specializations from the adaptive interpreter. See profiling.sampling for the complete documentation, including all available output formats, profiling modes, and configuration options. (Contributed by Pablo Galindo and László Kiss Kollár in gh-135953 and gh-138122 .) PEP 831 : Frame pointers enabled by default ¶ CPython is now built with frame pointers by default on platforms that support them. This uses the compiler flags -fno-omit-frame-pointer and -mno-omit-leaf-frame-pointer , making native stack unwinding faster and more reliable for system profilers, debuggers, crash analysis tools, and eBPF-b

> s the compiler flags -fno-omit-frame-pointer and -mno-omit-leaf-frame-pointer , making native stack unwinding faster and more reliable for system profilers, debuggers, crash analysis tools, and eBPF-based observability tools. The flags are exposed through sysconfig , so extension modules built by tools that consume Python’s build configuration inherit frame pointers by default. This propagation is intentional: mixed Python/native profiling needs an unbroken frame-pointer chain through the interpreter, extension modules, embedding applications, and native libraries. Important Third-party build backends and native build systems should preserve these flags when they consume Python’s sysconfig v


## v086: source [15] LLM Quantization: GGUF vs AWQ vs GPTQ Compared 2026 — TeqVolt

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** GPTQ takes a "quantize and compensate" approach .

>  case Q2_K ~2.6 Last resort on tiny hardware Q4_K_M ~4.5 The default for most people Q5_K_M ~5.5 A bit more quality, a bit more RAM Q8_0 ~8.5 Near-original, when you have the memory If you only remember one thing: Q4_K_M is the sensible default. It keeps the large majority of full-precision quality and runs on hardware as humble as a laptop. GPTQ: GPU-first, layer-by-layer GPTQ takes a more surgical approach. Instead of mapping weights with a fixed scheme, it uses a small set of calibration data and quantizes the model one layer at a time, adjusting the remaining weights to compensate for the error introduced so far. The goal is to minimize the difference between the quantized layer's output

> bit inference, and historically it was the go-to for serving quantized models on a single GPU. The trade-off: it is GPU-bound by design, so it does not give you the CPU and Apple Silicon flexibility that GGUF does, and quality at 4-bit tends to trail the activation-aware methods on instruction-tuned models.

## AWQ: protect the weights that matter [...] GPTQ takes a more surgical approach. Instead of mapping weights with a fixed scheme, it uses a small set of calibration data and quantizes the model one layer at a time, adjusting the remaining weights to compensate for the error introduced so far. The goal is to minimize the difference between the quantized layer's output and the original's.

>  and quantizes the model one layer at a time, adjusting the remaining weights to compensate for the error introduced so far. The goal is to minimize the difference between the quantized layer's output and the original's. GPTQ is built for NVIDIA GPUs . It leans on CUDA and tensor cores for fast group-wise 4-bit inference, and historically it was the go-to for serving quantized models on a single GPU. The trade-off: it is GPU-bound by design, so it does not give you the CPU and Apple Silicon flexibility that GGUF does, and quality at 4-bit tends to trail the activation-aware methods on instruction-tuned models. AWQ: protect the weights that matter AWQ (Activation-aware Weight Quantization) is

> y drives the model's predictions, AWQ generally delivers the best quality at 4-bit, especially for chat and instruction-tuned models, and it does so with fast GPU inference. That combination is why so much 2026 production serving [...] GPTQ is built for NVIDIA GPUs. It leans on CUDA and tensor cores for fast group-wise 4-bit inference, and historically it was the go-to for serving quantized models on a single GPU. The trade-off: it is GPU-bound by design, so it does not give you the CPU and Apple Silicon flexibility that GGUF does, and quality at 4-bit tends to trail the activation-aware methods on instruction-tuned models.

## AWQ: protect the weights that matter [...] GPTQ takes a more sur

> etly fumble a complex multi-step task it would have nailed at full precision. The practical rule: test the quantized model on your actual workload, not someone else's benchmark. If you are doing lightweight chat or drafting, 4-bit is almost certainly fine. If you are pushing a model to its reasoning limits, step up to Q5_K_M , Q8_0 , or full precision and measure the difference yourself. The Bottom Line Quantization is the reason 2026 is the year local AI got real. GGUF is the universal runner — Q4_K_M should be your default unless you have a reason to deviate. AWQ is the production GPU-serving champion, winning on 4-bit quality through activation-aware precision. GPTQ remains a capable NVID

> LLM Quantization: GGUF vs AWQ vs GPTQ Compared 2026 — TeqVolt Skip to content TeqVolt . × About Newsletter In this article Share X LinkedIn In this article 7 If you have ever tried to run a large language model on your own hardware, you have hit the same wall everyone hits: the model is too big for your GPU. A 70-billion-parameter model in full 16-bit precision wants roughly 140 GB just for its weights. No consumer card comes close. Quantization is the trick that makes the impossible routine — and in 2026 it is the single most important technique standing between you and a frontier-class model running on a machine you already own. But "quantization" is not one thing. It is a family of method

> During a calibration pass, AWQ identifies the small fraction of salient weights that have an outsized effect on the output. It protects those — keeping them at higher effective precision — while quantizing the rest aggressively. Because it optimizes for what actually drives the model's predictions, AWQ generally delivers the best quality at 4-bit, especially for chat and instruction-tuned models, and it does so with fast GPU inference. That combination is why so much 2026 production serving [...] GPTQ is built for NVIDIA GPUs. It leans on CUDA and tensor cores for fast group-wise 4-bit inference, and historically it was the go-to for serving quantized models on a single GPU. The trade-off: it is GPU-bound by design, so it does not give you the CPU and Apple Silicon flexibility that GGUF does, and quality at 4-bit tends to trail the activation-aware methods on instruction-tuned models.

## AWQ: protect the weights that matter [...] GPTQ takes a more surgical approach. Instead of mapping weights with a fixed scheme, it uses a small set of calibration data and quantizes the model one layer at a time, adjusting the remaining weights to compensate for the error introduced so far. The goal is to minimize the difference between the quantized layer's output and the original's.


## v087: source [23] No Database Is Perfect: Applying CAP Theorem to Database Choice - Dataversity

**Question (cap-theorem):** What does the CAP theorem say about distributed data stores?

**Sentence:** All requests from the user reliably receive a response, and any reachable replica is available for reads and writes , .

> Availability refers to the ability of all nodes in a system to consistently be read or written. In an available system, all requests from the user reliably receive a response. Even if some nodes malfunction, an available system will continue to respond to user requests. However, systems that prioritize availability are often unable to guarantee that the data returned is fully up to date. [...] Distributed systems are spread across multiple computers and servers, offering a solution for dealing with massive amounts of data. Consistency in a distributed system refers to the degree to which data appears correctly and identically across nodes. It can be achieved by way of locks that prevent multiple users from making changes at once. Systems that prioritize consistency are reliable and robust. In a consistent system, each server delivers a response appropriate to the specified request. [...] Partitioning a distributed system into segments allows systems to prioritize the elements of CAP that are most important for certain data or operations. Some architectures incorporate multiple separate databases for different use cases. For example, the online marketplace Etsy uses a MySQL database for strong consistency; high-availability Redis for in-memory caching; and Apache Kafka, which prioritizes partition tolerance, for streaming data.


## v088: source [1] BM25 Explained: How Keyword Relevance Scoring Works (2026) | DataAspirant

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** In essence, it dictates the point at which additional occurrences of a term in a document provide diminishing returns to the document's relevance score .

> est Matching 25) is a ranking function that scores how relevant a document is to a query using only term statistics: how often each query term appears in the document (with diminishing returns), how rare the term is across the corpus (IDF), and how long the document is relative to average. Developed in the probabilistic retrieval tradition and battle-tested since the 1990s, it is the default relevance algorithm in Lucene, Elasticsearch and OpenSearch, and the standard sparse leg of hybrid RAG retrieval. 02 What is the difference between BM25 and TF-IDF? They share the same ingredients, term frequency and inverse document frequency, but BM25 fixes classic TF-IDF's two worst behaviours. First,

> l stack we have built across this series is now complete end to end: embeddings and BM25 as the two candidate generators, HNSW making the dense leg fast, hybrid fusion merging the legs, and reranking polishing the shortlist. The next step takes an hour: add a BM25 leg beside your existing vector search with bm25s or your engine's native support, fuse with RRF, and run your eval set. For most RAG systems that hour buys more recall than a month of embedding-model shopping. 01 What is BM25? BM25 (Best Matching 25) is a ranking function that scores how relevant a document is to a query using only term statistics: how often each query term appears in the document (with diminishing returns), how r

> cing classic TF-IDF scoring. Since then, every default full-text search you have shipped has been a BM25 search, whether you knew it or not. The reasons it survived the neural wave are practical, not sentimental. BM25 needs no training data, so it cannot drift when your domain changes. It runs on CPUs at interactive speed over millions of documents. Its scores are explainable term by term, which auditors and debugging sessions both love. And on the query types that dominate real search logs, exact identifiers, names and domain jargon, it remains brutally hard to beat. The intuition in three ideas # Strip the formula away and BM25 is three common-sense claims about relevance, each fixing a fa

> by document length relative to the corpus average, so a short focused answer can outrank an encyclopedia chapter. Everything in the formula is one of these three ideas wearing mathematical clothes. Here is the IDF piece first, in the form Lucene uses. BM25 combines three ideas: repeated terms help but saturate, rare terms carry more relevance through IDF, and long documents receive a length penalty. IDF ( q i ​ ) = ln ( 1 + n ( q i ​ ) + 0.5 N − n ( q i ​ ) + 0.5 ​ ) N is the number of documents in the corpus; n(q_i) is how many contain the term q_i. A term in every document scores near zero; a term in one document in a million scores highest. The 0.5s smooth the edge cases. Read it as a rar

> at does as a term appears more and more often, with the default k1 = 1.2 . The arithmetic below is illustrative and yours to check with a calculator. Term occurrences in the document Raw TF would contribute BM25 contribution: f(k1+1)/(f+k1) 1 1 1.00 2 2 1.38 5 5 1.77 10 10 1.96 100 100 2.17 (approaching the 2.2 ceiling) Illustrative arithmetic with k1 = 1.2 and length normalisation switched off: the contribution of one term as its count in a document grows. Raw counting would score the last row 100; BM25 caps the whole curve below k1 + 1 = 2.2. This is term-frequency saturation , and it is the single most important behaviour in the formula. The second occurrence of a term is worth a lot; the

> red entirely: a tweet and a textbook are judged purely on term counts. At b = 1 the denominator scales fully with relative length: a document twice the average length needs roughly twice the term occurrences to earn the same score. The default b = 0.75 says length mostly matters. That is the right instinct for prose corpora, where long documents really do accumulate incidental mentions. It is the wrong instinct for corpora of uniformly tiny documents, like product titles, where length variation is noise; those do better with b turned down. One subtlety worth knowing for RAG specifically: if you have followed our chunking guide and split documents into similar-sized chunks, avgdl is nearly co

> Your embeddings fumble error codes, SKUs and names, and the algorithm that catches them was published in 1994. How BM25 scores relevance, what k1 and b actually do, and why every serious retrieval stack still runs it next to vectors. That is exactly why they fumble the queries where meaning is not the point: exact codes, product SKUs, function names, rare names. And in 2026 it is not legacy. This article is the sparse leg: the last piece of the retrieval stack we have been assembling, and the one most engineers use daily without being able to explain. * Say what `k1` and `b` control, what the defaults are, and when touching them is justified. * Run BM25 in Python with bm25s and tune it in Elasticsearch. * Explain BM25 as three ideas: term frequency with saturation, IDF, and length normalisation. * Describe why k1 caps a term's contribution and what b=0 and b=1 mean. * Index and query a corpus in Python with bm25s, and set custom k1/b in Elasticsearch.


## v089: source [15] Choosing a GGUF Model: K-Quants, I-Quants, and Legacy Formats

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It is the most popular and commonly recommended choice for most users due to its excellent balance of quality, speed, and memory usage .

> ring when fitting the model into less memory is important.  
Q5\_K\_M: use when you can afford more memory and want to preserve more quality.  
Q8\_0: near-lossless option when memory consumption is less important.

For local LLM inference, the GGUF format, introduced by llama.cpp and popularized by frontends like Ollama, is by far the most common choice. [...] IQ4\_XS and Q4\_K\_M are both “4-bit class” GGUF quantizations, but they trade off size, speed, and robustness differently: Q4\_K\_M is the reliable default (slightly larger, generally predictable quality/perf), while IQ4\_XS is compresses more aggressively (lower effective bits/weight), which can help you fit larger models/contexts a

> mewhat different speed and quality characteristics. This guide compares Q4_K_M, IQ4_XS, IQ4_NL, Q5_K_M and the other common GGUF formats so you can choose the right model for your memory and hardware. Q4_K_M: best general-purpose default. IQ4_XS: worth considering when fitting the model into less memory is important. Q5_K_M: use when you can afford more memory and want to preserve more quality. Q8_0: near-lossless option when memory consumption is less important. For local LLM inference, the GGUF format, introduced by llama.cpp and popularized by frontends like Ollama, is by far the most common choice. Each major LLM release is quickly followed by a wave of community GGUF conversions on the 

> F format, introduced by llama.cpp and popularized by frontends like Ollama, is by far the most common choice. Each major LLM release is quickly followed by a wave of community GGUF conversions on the Hugging Face Hub. Prominent curators include Unsloth and Bartowski (also: TheBloke remains widely used), among many others. Repos often provide dozens of variants per model tuned for different memory/quality trade-offs. Subscribe For instance, Unsloth released 25 GGUF versions of Qwen3 8B and 26 versions for DeepSeek-V3.1-Terminus. Unsloth’s 25 GGUF versions of Qwen3-8B ! That’s a lot of choice, but beyond filename and size, there’s rarely a clear guide to accuracy, speed, or trade-offs for each

> the reliable default (slightly larger, generally predictable quality/perf), while IQ4\_XS is compresses more aggressively (lower effective bits/weight), which can help you fit larger models/contexts and sometimes improve token generation speed, at the cost of being more sensitive to how the quant was produced (imatrix quality; see below) and to your [...] Which GGUF quantization should you choose? For most users, Q4\_K\_M is the safest 4-bit default, while IQ4\_XS trades a smaller model size for somewhat different speed and quality characteristics. This guide compares Q4\_K\_M, IQ4\_XS, IQ4\_NL, Q5\_K\_M and the other common GGUF formats so you can choose the right model for your memory and 

> ble default (slightly larger, generally predictable quality/perf), while IQ4\_XS is compresses more aggressively (lower effective bits/weight), which can help you fit larger models/contexts and sometimes improve token generation speed, at the cost of being more sensitive to how the quant was produced (imatrix quality; see below) and to your [...] Which GGUF quantization should you choose? For most users, Q4\_K\_M is the safest 4-bit default, while IQ4\_XS trades a smaller model size for somewhat different speed and quality characteristics. This guide compares Q4\_K\_M, IQ4\_XS, IQ4\_NL, Q5\_K\_M and the other common GGUF formats so you can choose the right model for your memory and hardware.

> Choosing a GGUF Model: K-Quants, I-Quants, and Legacy Formats The Kaitchup – AI on a Budget Subscribe Sign in GGUF Quantization Compared: Q4_K_M vs IQ4_XS vs IQ4_NL Which GGUF should you download? A practical guide to K-quants, I-quants, accuracy, model size, throughput and memory. Benjamin Marie Oct 13, 2025 ∙ Paid 21 2 Share Image generated with ChatGPT Which GGUF quantization should you choose? For most users, Q4_K_M is the safest 4-bit default, while IQ4_XS trades a smaller model size for somewhat different speed and quality characteristics. This guide compares Q4_K_M, IQ4_XS, IQ4_NL, Q5_K_M and the other common GGUF formats so you can choose the right model for your memory and hardware.

> Q4\_K\_M: best general-purpose default.  
IQ4\_XS: worth considering when fitting the model into less memory is important.  
Q5\_K\_M: use when you can afford more memory and want to preserve more quality.  
Q8\_0: near-lossless option when memory consumption is less important.

For local LLM inference, the GGUF format, introduced by llama.cpp and popularized by frontends like Ollama, is by far the most common choice. [...] IQ4\_XS and Q4\_K\_M are both “4-bit class” GGUF quantizations, but they trade off size, speed, and robustness differently: Q4\_K\_M is the reliable default (slightly larger, generally predictable quality/perf), while IQ4\_XS is compresses more aggressively (lower effective bits/weight), which can help you fit larger models/contexts and sometimes improve token generation speed, at the cost of being more sensitive to how the quant was produced (imatrix quality; see below) and to your [...] Which GGUF quantization should you choose? For most users, Q4\_K\_M is the safest 4-bit default, while IQ4\_XS trades a smaller model size for somewhat different speed and quality characteristics. This guide compares Q4\_K\_M, IQ4\_XS, IQ4\_NL, Q5\_K\_M and the other common GGUF formats so you can choose the right model for your memory and hardware.


## v090: source [3] Optimizing Cross-Encoder Reranking in RAG Pipelines | Tarun Adhikary posted on the topic | LinkedIn

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** Cross-encoders are computationally expensive, slow, and cannot pre-compute document embeddings .

> stent knowledge accumulation 2. One-time answers → Compounding intelligence Think of it as: Obsidian = IDE | LLM = Programmer | Wiki = Codebase You focus on inputs and exploration — the AI maintains and evolves the system. This paradigm moves AI from being a “query tool” to a continuously learning knowledge engine. 🔗 Link: https://lnkd.in/gJkqDb8a #AI #MachineLearning #LLM #DeepLearning #Transformers #GenerativeAI #Python #SoftwareEngineering #AIEngineering 6 1 Comment Like Comment Share Copy LinkedIn Facebook X To view or add a comment, sign in Shiba kumar singh deo 3mo Report this post 🚨 Most RAG systems don't fail because of embeddings or the LLM. They fail because of how documents are sp

> nkedIn Facebook X To view or add a comment, sign in Shiba kumar singh deo 3mo Report this post 🚨 Most RAG systems don't fail because of embeddings or the LLM. They fail because of how documents are split before they're even embedded. This process is called chunking, and it has a huge impact on retrieval quality. Here's why. Imagine a 20-page financial report. You ask: "What caused revenue to decline in Q3?" If your chunk size is 2,000 tokens, the relevant answer might be buried inside a massive block of unrelated information. If your chunk size is 50 tokens, the explanation may be split across multiple chunks, causing the retriever to lose important context. Both approaches can reduce answer

> #generativeai #rag #aiengineering #llm #machinelearning #nlp #vectorsearch #informationretrieval #genai | Tarun Adhikary Agree & Join LinkedIn By clicking Continue to join or sign in, you agree to LinkedIn’s User Agreement , Privacy Policy , and Cookie Policy . Skip to main content Tarun Adhikary’s Post Tarun Adhikary 3mo Report this post 🚀 Cross-Encoder Reranking is powerful… but slow. How do you optimize it in a RAG pipeline? A Cross-Encoder is more accurate than a Bi-Encoder for reranking because it processes the query + document together. But there’s a catch: 👉 More candidate documents = more inference = more latency. So, instead of sending hundreds or thousands of documents directly to 

> ore reranking. 🔹 2. Use a lightweight Cross-Encoder Smaller models can significantly reduce latency while maintaining good ranking quality. 🔹 3. Batch inference Instead of scoring documents one by one, process multiple query-document pairs together. 🔹 4. Use GPU inference Cross-Encoder inference can benefit significantly from GPU acceleration. 🔹 5. Limit sequence length Avoid sending unnecessarily large chunks to the reranker. Better chunking and controlled token length can reduce inference cost. The key principle: Don't make the Cross-Encoder search the entire corpus. Let the Bi-Encoder / Hybrid Retriever find the candidates and let the Cross-Encoder decide which candidates are actually rel

> igation It mimics how we read—checking the index, identifying the right section, and then diving deep for the answer. The Impact on the Ecosystem: 1️⃣ For LLMs: Higher accuracy on structured data (like SEC filings or legal docs) where "close enough" isn't good enough. 2️⃣ For Vector DBs: They aren't dead, but they’re losing their "default" status. We are moving toward a hybrid world where we use vectors for broad discovery and structural reasoning for precision. Accuracy matters more than "vibes." Are you still relying solely on embeddings, or are you looking at structural retrieval? Let’s discuss in the comments. 👇 #AI #LLM #RAG #VectorDatabase #MachineLearning #Vectorless #GenerativeAI #Da

> ." Are you still relying solely on embeddings, or are you looking at structural retrieval? Let’s discuss in the comments. 👇 #AI #LLM #RAG #VectorDatabase #MachineLearning #Vectorless #GenerativeAI #DataEngineering 6 Like Comment Share Copy LinkedIn Facebook X To view or add a comment, sign in Ayan Chattopadhyay 4mo Report this post 🚨 Why most candidates get the KV Cache question wrong in interviews. When asked, "What is KV Cache and why do we use it?", the most common answer is: 👉 "It makes generation faster." That's true, but it completely misses the why. To truly understand KV Cache, there are two key realizations: 1️⃣ During autoregressive generation, the model only needs the last token's

> 🚀 Cross-Encoder Reranking is powerful… but slow. How do you optimize it in a RAG pipeline? A Cross-Encoder is more accurate than a Bi-Encoder for reranking because it processes the query + document together. But there’s a catch: 👉 More candidate documents = more inference = more latency. So, instead of sending hundreds or thousands of documents directly to the Cross-Encoder, use a multi-stage retrieval approach: User Query ↓ Vector / Hybrid Search ↓ Top 50–100 candidates ↓ Cross-Encoder [...] can benefit significantly from GPU acceleration. 🔹 5. Limit sequence length Avoid sending unnecessarily large chunks to the reranker. Better chunking and controlled token length can reduce inference cost. The key principle: Don't make the Cross-Encoder search the entire corpus. Let the Bi-Encoder / Hybrid Retriever find the candidates and let the Cross-Encoder decide which candidates are actually relevant. 👉 Bi-Encoder = Fast Retrieval 👉 Cross-Encoder = Accurate Reranking This two-stage [...] knowledge once and continuously refines it over time. 🔍 How It Works 1. Add a source (articles, papers, notes, transcripts) 2. The AI reads, summarizes, and updates a structured knowledge base 3. Relevant entity and concept pages are automatically revised 4. Cross-references are created and maintained 5. Contradictions across sources are identified and flagged 6. New insights from queries can be stored back into the system Each input doesn’t just answer a question — it strengthens the entire


## v091: source [1] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Size: Being a higher-precision format, `Q5_K_M` models are larger than their `Q4_K_M` counterparts .

> are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses about a quarter of the memory of the 16-bit original. Many people use it as the standard choice because it keeps good quality while fitting large models on modest hardware. It tends to work well for chat, summaries, and general tasks. On tasks that need precision, such as math or exact code, the quality loss is more likely to show. Q5_K_M: A Middle Step Q5_K_M adds roughly one bit per weight. The file is about 18 percent larger than Q4_K_M, and the output stays closer to the original model. If yo

> GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Skip to content Home / Artificial Intelligence / GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Open a model page on Hugging Face and you will often see a long list of files with names like Q4_K_M, Q5_K_M, and Q8_0. They all contain the same model, yet they differ in size, speed, and quality. GGUF quantization is the reason, and understanding it helps you pick the right file without trial and error. This guide explains what quantization does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quali

> ximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older methods. S, M, and L mean small, medium, and large. They describe a mix of precision across different parts of the model. In a medium mix, some sensitive tensors keep more bits than others. _0 in Q8_0 marks a simpler, older block-based scheme. Q4_K_M vs Q5_K_M vs Q8_0 Compared These three are the names you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M A

> s you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M About 4.8 About 4.8 GB Good for most tasks, with some loss The common default for limited memory Q5_K_M About 5.7 About 5.7 GB Closer to the original A balance when you have a little more room Q8_0 About 8.5 About 8.5 GB Very close to the original When quality matters more than size These bit counts are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses a

> ity loss is more likely to show. Q5_K_M: A Middle Step Q5_K_M adds roughly one bit per weight. The file is about 18 percent larger than Q4_K_M, and the output stays closer to the original model. If you have a few spare gigabytes of memory, this is a sensible upgrade for coding and careful writing. Q8_0: Near-Original Quality Q8_0 stores about 8 bits per weight. Most people cannot tell its output from the full-precision model in everyday use. It needs about twice the memory of Q4_K_M, so it suits smaller models where the extra memory is affordable. For a 70B model, Q8_0 is out of reach for most home computers. Other Quantization Levels You May See You will find more options in a typical repos

>  smaller models where the extra memory is affordable. For a 70B model, Q8_0 is out of reach for most home computers. Other Quantization Levels You May See You will find more options in a typical repository. A few are worth knowing. Q6_K sits between Q5_K_M and Q8_0 and gives near-original quality at a smaller size than Q8_0. Q3_K and Q2_K variants save even more memory but lose noticeable quality. They are a last resort for fitting a large model into a small space. IQ formats , such as IQ4_XS, use an importance-based approach that tries to keep quality at low bit counts. Their speed on some hardware can differ from K-quants. F16 and BF16 are the unquantized 16-bit formats. They are the quali

> | Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
 ---  --- 
| Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
| Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little more room |
| Q8\_0 | About 8.5 | About 8.5 GB | Very close to the original | When quality matters more than size | [...] ## Conclusion

GGUF quantization trades a little precision for a lot of memory, which is why it matters so much for home hardware. Q4\_K\_M is the practical default for most people, Q5\_K\_M is a good upgrade when you have spare memory, and Q8\_0 gives results very close to the original at about twice the size of Q4\_K\_M. Lower formats exist for tight spots, and they cost more in quality. [...] Q6\_K sits between Q5\_K\_M and Q8\_0 and gives near-original quality at a smaller size than Q8\_0.
 Q3\_K and Q2\_K variants save even more memory but lose noticeable quality. They are a last resort for fitting a large model into a small space.
 IQ formats, such as IQ4\_XS, use an importance-based approach that tries to keep quality at low bit counts. Their speed on some hardware can differ from K-quants.


## v092: source [9] What is BM25? The Ranking Formula Behind Search Engines

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** General Effect: A higher `b` value means that documents are more heavily penalized for being longer than the average document length, reducing the likelihood that long documents will rank highly just by virtue of having many term occurrences .

> ## JavaScript in Plain English. One of the most popular and powerful algorithms used to rank documents based on a query is **BM25 (Best Matching 25)**. BM25 is a **ranking function** that scores how well a document matches a search query. It builds on **TF-IDF** (Term Frequency–Inverse Document Frequency) and improves it by normalizing term frequency and accounting for document length. > _A term is more important if it appears frequently in a document but rarely in the overall corpus. *   **f(q, D)**: frequency of term q in document D. *   **|D|**: length of the document D (number of terms). *   **avgdl:** average document length in the entire collection. *   **IDF(q):** inverse document frequency of the term q. *   Controls how much the **length of the document** affects the score. Length int // Total number of words in the document. // - Compute document frequency (df) for the query term. df := 0 // Number of documents containing the query term.


## v093: source [1] AWS Well-Architected Framework: 6 Pillars Explained

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** While all six pillars are interconnected, Security and Reliability are often considered starting points for many teams, and Security and Operational Excellence are generally non-negotiable , .

> le checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How many pillars are in the AWS Well-Architected Framework? Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability. Which pillar was added last? Sustainability, added in 2021. Is the Well-Architected Tool free? Yes. You pay only for the AWS resources you run, not for the review tool. Which pillar matters most? All six work together, but most teams start with Security and Reliability. Facebook Twitter LinkedIn Pinterest Muhammad Haris Muhamma

> s it keep working when something breaks? |
| Performance Efficiency | Right-size, scale, cache, edge | Is it fast at any load? |
| Cost Optimization | Pay only for what you use | Are we wasting money? | [...] Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability.

### Which pillar was added last?

Sustainability, added in 2021.

### Is the Well-Architected Tool free?

Yes. You pay only for the AWS resources you run, not for the review tool.

### Which pillar matters most?

All six work together, but most teams start with Security and Reliability.

Facebook

Twitter

LinkedIn

Pinterest

Picture of Muhammad Haris 

#### Muhammad Haris

> h least privilege, MFA on all accounts, and KMS encryption.

### 3. Reliability [...] | Pillar | Core idea | Question it answers |
 --- 
| Operational Excellence | Run and monitor, automate, improve | Can we run and change it safely? |
| Security | Least privilege, encryption, MFA | Is the data and access protected? |
| Reliability | Recover from failure, Multi-AZ, backups | Does it keep working when something breaks? |
| Performance Efficiency | Right-size, scale, cache, edge | Is it fast at any load? |
| Cost Optimization | Pay only for what you use | Are we wasting money? | [...] Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainabili

> AWS Well-Architected Framework: 6 Pillars Explained Skip to content What is the AWS Well-Architected Framework? Muhammad Haris Posted on October 25, 2026 The AWS Well-Architected Framework is a set of best practices for building cloud systems that are secure, reliable, fast and cost-effective. It is organized into 6 pillars . Each pillar is one question to ask about your setup. The 6 pillars at a glance Pillar Core idea Question it answers Operational Excellence Run and monitor, automate, improve Can we run and change it safely? Security Least privilege, encryption, MFA Is the data and access protected? Reliability Recover from failure, Multi-AZ, backups Does it keep working when something b

> urces you run, not for the review tool. Which pillar matters most? All six work together, but most teams start with Security and Reliability. Facebook Twitter LinkedIn Pinterest Muhammad Haris Muhammad Haris is a DevOps and Cloud Engineer with a strong foundation in software engineering, specializing in architecting and automating the full lifecycle of modern, data-intensive applications. From AI/ML model experimentation to production-grade cloud deployment, He designs resilient infrastructures that transform innovation into scalable, reliable systems. View All Posts > Prev Previous Which Website Design Software Is Best? Next AWS Shared Responsibility Model: Who Secures What in the Cloud Nex

> e Can we run and change it safely? Security Least privilege, encryption, MFA Is the data and access protected? Reliability Recover from failure, Multi-AZ, backups Does it keep working when something breaks? Performance Efficiency Right-size, scale, cache, edge Is it fast at any load? Cost Optimization Pay only for what you use Are we wasting money? Sustainability Minimize environmental impact Are we using only the resources we need? Each pillar in simple words 1. Operational Excellence Automate deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch. 2. Security Give every user and service only th

> ## Each pillar in simple words

### 1. Operational Excellence

Automate deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch.

### 2. Security

Give every user and service only the access it needs, and encrypt your data. Example: IAM roles with least privilege, MFA on all accounts, and KMS encryption.

### 3. Reliability [...] | Pillar | Core idea | Question it answers |
 --- 
| Operational Excellence | Run and monitor, automate, improve | Can we run and change it safely? |
| Security | Least privilege, encryption, MFA | Is the data and access protected? |
| Reliability | Recover from failure, Multi-AZ, backups | Does it keep working when something breaks? |
| Performance Efficiency | Right-size, scale, cache, edge | Is it fast at any load? |
| Cost Optimization | Pay only for what you use | Are we wasting money? | [...] Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability.

### Which pillar was added last?

Sustainability, added in 2021.

### Is the Well-Architected Tool free?

Yes. You pay only for the AWS resources you run, not for the review tool.

### Which pillar matters most?

All six work together, but most teams start with Security and Reliability.

Facebook

Twitter

LinkedIn

Pinterest

Picture of Muhammad Haris 

#### Muhammad Haris


## v094: source [20] CAP theorem - Availability and Partition Tolerance

**Question (cap-theorem):** What does the CAP theorem say about distributed data stores?

**Sentence:** In an AP system, if a node becomes isolated due to a network partition, it will continue to serve requests, even if the data it provides might be temporarily outdated or inconsistent compared to other nodes , , .

> CA database: A CA database delivers consistency and availability across all nodes. It can’t do this if there is a partition between any two nodes in the system, however, and therefore can’t deliver fault tolerance. In a distributed system, partitions can’t be avoided. So, while we can discuss a CA distributed database in theory, for all practical purposes, a CA distributed database can exist but should not exist. [...] AP database: An AP database delivers availability and partition tolerance at the expense of consistency. When a partition occurs, all nodes remain available but those at the wrong end of a partition might return an older version of data than others. (When the partition is resolved, the AP databases typically resync the nodes to repair all inconsistencies in the system.) [...] CA - data is consistent between all nodes - as long as all nodes are online - and you can read/write from any node and be sure that the data is the same, but if you ever develop a partition between nodes, the data will be out of sync (and won't re-sync once the partition is resolved).
   CP - data is consistent between all nodes, and maintains partition tolerance (preventing data desync) by becoming unavailable when a node goes down.


## v095: source [16] Issue #117 - Scaling Vector Search: HNSW and Approximate Search

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** The core of HNSW is its hierarchical graph architecture, which can be thought of as a stack of graphs .

> hing HNSW stands for Hierarchical Navigable Small World . That name sounds intimidating, but the idea is straightforward: HNSW builds a network of shortcuts so you can reach the right area quickly, then do a small local search to find the best match. Think of it like searching a city: You do not walk every street in the country. You take motorways to get near the city, then main roads, then local streets. HNSW does the same thing, but in vector space. Step A: it turns your vectors into a “neighbour network” Imagine every vector is a dot. HNSW connects each dot to a handful of its closest dots. This creates a graph you can navigate: from any dot, you can hop to nearby dots and gradually move 

> scriber? Sign in Previous Next © 2026 MLPills · Privacy ∙ Terms ∙ Collection notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.

HNSW stands for Hierarchical Navigable Small World. That name sounds intimidating, but the idea is straightforward: HNSW builds a network of shortcuts so you can reach the right area quickly, then do a small local search to find the best match.

Think of it like searching a city: You do not walk every street in the country. You take motorways to get near the city, then main roads, then local streets.

HNSW does the same thing, but in vector space. [...] HNSW is a layered graph where the top layers act like motor

> our network” Imagine every vector is a dot. HNSW connects each dot to a handful of its closest dots. This creates a graph you can navigate: from any dot, you can hop to nearby dots and gradually move closer to your target. This is the “navigable” part : the graph is designed so you can traverse it efficiently. Step B: it builds several layers of that network (the “hierarchy”) Here’s the key to making it fast. HNSW does not use only one graph. It builds multiple layers : Bottom layer (Layer 0): contains all vectors, with lots of connections. This layer is detailed, but too big to search blindly. Higher layers: contain fewer vectors. These are like “landmarks” or “major junctions”. Fewer nodes

> etworks, you can get from one place to another in surprisingly few hops if the network has the right mix of local connections and a few long-range shortcuts. HNSW intentionally creates that effect by having sparse upper layers that act as long-range shortcuts across the space. HNSW is a layered graph where the top layers act like motorways to get you close fast, and the bottom layer acts like local streets to find the exact address. ‍🎓Full Stack AI / LLM Engineering* Claim the Holiday Bundle *Sponsored: by purchasing any of their courses you would also be supporting MLPills. The ANN ecosystem: alternatives to HNSW HNSW is a strong all-rounder, but different constraints call for different app

> country. You take motorways to get near the city, then main roads, then local streets.

HNSW does the same thing, but in vector space. [...] HNSW is a layered graph where the top layers act like motorways to get you close fast, and the bottom layer acts like local streets to find the exact address.

# ‍🎓Full Stack AI / LLM Engineering\

Claim the Holiday Bundle

\Sponsored: by purchasing any of their courses you would also be supporting MLPills.

## The ANN ecosystem: alternatives to HNSW

HNSW is a strong all-rounder, but different constraints call for different approaches. [...] > With a million vectors, brute-force search (checking every single one) is like trying to find a specific perso

>  search (checking every single one) is like trying to find a specific person in a packed stadium by tapping every shoulder. It works, but it’s far too slow for real-time AI. To build practical systems, we need a shortcut. Today, we explore Approximate Nearest Neighbour (ANN) search, and one of the most common index structures behind modern vector databases: HNSW . You can first review Vector Search if you wish: Issue #116 - Introduction to Vector Search David Andrés · December 21, 2025 Read full story Let’s begin! The core idea: why “approximate” beats “exact” In traditional computing, we’re taught that “exact” is best. In high-dimensional vector search, exactness is often the enemy of speed

> HNSW stands for Hierarchical Navigable Small World. That name sounds intimidating, but the idea is straightforward: HNSW builds a network of shortcuts so you can reach the right area quickly, then do a small local search to find the best match.

Think of it like searching a city: You do not walk every street in the country. You take motorways to get near the city, then main roads, then local streets.

HNSW does the same thing, but in vector space. [...] HNSW is a layered graph where the top layers act like motorways to get you close fast, and the bottom layer acts like local streets to find the exact address.

# ‍🎓Full Stack AI / LLM Engineering\

Claim the Holiday Bundle

\Sponsored: by purchasing any of their courses you would also be supporting MLPills.

## The ANN ecosystem: alternatives to HNSW

HNSW is a strong all-rounder, but different constraints call for different approaches. [...] > With a million vectors, brute-force search (checking every single one) is like trying to find a specific person in a packed stadium by tapping every shoulder. It works, but it’s far too slow for real-time AI. To build practical systems, we need a shortcut.

Today, we explore Approximate Nearest Neighbour (ANN) search, and one of the most common index structures behind modern vector databases: HNSW.

You can first review Vector Search if you wish:


## v096: source [10] What's New in Pandas 2.0 ? - GeeksforGeeks

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Faster I/O and Operations: PyArrow integration leads to significant speedups in operations such as reading, writing, and in-memory data manipulation .

> y, and usability compared to previous versions. Here are some of the key features and improvements in Pandas 2.0: Key Features of Pandas 2.0 Arrow-Based Backend Integration Introduction to Apache Arrow : Pandas 2.0 introduces support for Apache Arrow as a backend, which brings significant improvements in data processing performance. Arrow is an in-memory columnar format that enhances the efficiency of data handling and interoperability between different data processing systems. Performance Boost : By leveraging Arrow, Pandas 2.0 significantly speeds up operations such as reading, writing, and in-memory data manipulation. This leads to faster data processing, especially when dealing with larg

> raging Arrow, Pandas 2.0 significantly speeds up operations such as reading, writing, and in-memory data manipulation. This leads to faster data processing, especially when dealing with large datasets.
 Enhanced Performance and Speed [...] Arrow-Based Backend Integration
  + Introduction to Apache Arrow: Pandas 2.0 introduces support for Apache Arrow as a backend, which brings significant improvements in data processing performance. Arrow is an in-memory columnar format that enhances the efficiency of data handling and interoperability between different data processing systems. [...] + Enhanced Data Type Handling: Pandas 2.0 expands support for nullable data types, providing a more consisten

>  : By leveraging Arrow, Pandas 2.0 significantly speeds up operations such as reading, writing, and in-memory data manipulation. This leads to faster data processing, especially when dealing with large datasets. Enhanced Performance and Speed Optimized Operations : Pandas 2.0 comes with various under-the-hood optimizations that improve the performance of common data operations like filtering, grouping, and aggregating. These optimizations reduce the time taken to perform complex data manipulations. Memory Usage Reduction : The new version includes improvements in memory management, allowing for more efficient use of resources, especially when working with large datasets. New DataFrame Method

> d Box plot visualization with Pandas and Seaborn 3 min read Applications and Projects How to do a vLookup in Python using Pandas 3 min read Convert CSV to HTML Table in Python 2 min read KDE Plot Visualization with Pandas and Seaborn 4 min read Analyzing Selling Price of used Cars using Python 4 min read Add CSS to the Jupyter Notebook using Pandas 2 min read Pandas Interview Questions 15+ min read Courses Data Science 360 Course 2 min read AI Engg Course 2 min read

+ Performance Boost: By leveraging Arrow, Pandas 2.0 significantly speeds up operations such as reading, writing, and in-memory data manipulation. This leads to faster data processing, especially when dealing with large datasets

> ovements aimed at making the data processing more efficient and user-friendly. Pandas 2.0 This article will explore these updates showcasing the most significant changes and how they can be utilized in the real-world applications. What is Panda 2.0? Pandas 2.0 is the latest major version of the Pandas library, a popular open-source tool for data manipulation and analysis in Python. Released in 2024, Pandas 2.0 introduces significant updates and enhancements that improve performance, functionality, and usability compared to previous versions. Here are some of the key features and improvements in Pandas 2.0: Key Features of Pandas 2.0 Arrow-Based Backend Integration Introduction to Apache Arro

> ], "B" : [ "one" , "one" , "two" , "two" ], "C" : [ 1 , 2 , 3 , 4 ], "D" : [ 10 , 20 , 30 , 40 ] }) # GroupBy with the flexible aggregation result = df . groupby ( "A" ) . agg ({ "C" : "sum" , "D" : "mean" }) print ( result ) output : A C D bar 6 30.0 foo 4 20.0 Conclusion The Pandas 2.0 brings a host of new features enhancements and performance improvements that make it an even more powerful tool for the data manipulation and analysis. From enhanced data types and better time zone handling to the significant speed-ups and improved the I/O operations this release is poised to the make working with the data in Python more efficient and enjoyable. Whether we're dealing with the large-scale dat

> + Performance Boost: By leveraging Arrow, Pandas 2.0 significantly speeds up operations such as reading, writing, and in-memory data manipulation. This leads to faster data processing, especially when dealing with large datasets.
 Enhanced Performance and Speed [...] Arrow-Based Backend Integration
  + Introduction to Apache Arrow: Pandas 2.0 introduces support for Apache Arrow as a backend, which brings significant improvements in data processing performance. Arrow is an in-memory columnar format that enhances the efficiency of data handling and interoperability between different data processing systems. [...] + Enhanced Data Type Handling: Pandas 2.0 expands support for nullable data types, providing a more consistent and flexible approach to handling missing data. This includes nullable versions of integer, boolean, and string types.
  + Improved Data Integrity: Nullable data types help maintain data integrity and ensure that operations on missing data are handled in a predictable and reliable manner.
 Improved Type Hinting and Annotations


## v097: source [5] Python 3.15 Hits Feature Freeze and Other News for June 2026 – Real Python

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** One source cites an 8–9 percent geometric-mean improvement on x86-64 Linux for the faster JIT .

> Explicit lazy imports (PEP 810) for faster startup
 A `frozendict` built-in (PEP 814) for immutable mappings
 A `sentinel` built-in (PEP 661), which you’ll dig into below
 Unpacking in comprehensions (PEP 798)
 UTF-8 as the default encoding (PEP 686)
 A stable ABI for free-threaded builds (PEP 803), plus C-API modernization (PEPs 820 and 793) that should make it easier to write C extensions that work across Python versions [...] PEP 829 – Package Startup Configuration Files starts the deprecation of the code-execution path and introduces a new `.start` file format that names explicit entry points using the `pkg.module:callable` form. The directory-extending behavior of `.pth` files stays, but the import behavior will gradually move to separate `.start` files.

Remove ads

### Other PEP Activity

A few more decisions and one release worth a quick mention: [...] The JIT compiler also gets faster, with the beta announcement citing an 8–9 percent geometric-mean improvement on x86-64 Linux. If you’ve been putting off testing your code against 3.15, then now is the time to get started! The API surface won’t shift under you anymore, and your feedback will help catch regressions before the release candidate phase.


## v098: source [1] Terraform remote state and state locking - Site Reliability Engi…

**Question (terraform-state):** What is Terraform state, and why does it need locking?

**Sentence:** State locking is important for team collaboration .

> Terraform remote state and state locking is important part in team collaboration. What are challenges when working on Terraform in a team: 1. how to syn…

Terraform remote state and state locking is important part in team collaboration. What are challenges when working on Terraform in a team: 1. how to syn…


## v099: source [6] Comparison between SHAP (Shapley Additive Explanation) and LIME (Local Interpretable Model-Agnostic Explanations)

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** The core function of SHAP values is to "decompose" a final prediction into the contribution of each attribute , .

> alue and SHAP and their relationships very well. – Linmei Shang Mar 03 '20 at 15:14 1 Answers 1 21 LIME creates a surrogate model locally around the unit whose prediction you wish to understand. Thus it is inherently local. Shapley values 'decompose' the final prediction into the contribution of each attribute - this is what some mean by 'consistent' (the values add up to the actual prediction of the true model, and this is not something you get with LIME). But to actually get the shapley values, some decision must be made about what to do/how to handle the values of the attributes 'left out', which is how the values are arrived at. In this decision, there is some choice which could change t

> ence between the prediction and the average prediction is fairly distributed among the features values of the instance - the
...
alue and SHAP and their relationships very well. – Linmei Shang Mar 03 '20 at 15:14 1 Answers 1 21 LIME creates a surrogate model locally around the unit whose prediction you wish to understand. Thus it is inherently local. Shapley values 'decompose' the final prediction into the contribution of each attribute - this is what some mean by 'consistent' (the values add up to the actual prediction of the true model, and this is not something you get with LIME). But to actually get the shapley values, some decision must be made about what to do/how to handle the values 

> cott Lundberg , the brains behind SHAP: SHAP values come with the black box local estimation advantages of LIME, but also come with theoretical guarantees about consistency and local accuracy from game theory (attributes from other methods we unified) I am having some trouble understanding what this ' theoretical guarantees about consistency and local accuracy from game theory ' is. Since SHAP was developed after LIME, I assume it fills on some gaps which LIME fails to address. What are those? Christoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the

> , some decision must be made about what to do/how to handle the values of the attributes 'left out', which is how the values are arrived at. In this decision, there is some choice which could change the interpretation. If I 'leave out' an attribute, do I average all the possibilities? Do choose some 'baseline'? in a nutshell: Shapley values actually tell you, in an additive way, how you got your score, but there is some choice about the 'starting point' (i.e. the decision about omitted attributes). LIME simply tells you, in a local sense, what is the most important attribute around the data point of interest. edited Oct 11 '21 at 14:10 Marjolein Fokkema 3,371 14 33 answered Feb 28 '19 at 18:

> s). LIME simply tells you, in a local sense, what is the most important attribute around the data point of interest. edited Oct 11 '21 at 14:10 Marjolein Fokkema 3,371 14 33 answered Feb 28 '19 at 18:24 Jeremiah 211 Can you also add how each model make their score (e.g. shap score) - I found these scores quite annoying as they are not normalize and I don't understand what they mean ! – Areza Nov 28 '19 at 08:45

...
...
cott Lundberg , the brains behind SHAP: SHAP values come with the black box local estimation advantages of LIME, but also come with theoretical guarantees about consistency and local accuracy from game theory (attributes from other methods we unified) I am having some trouble

> local estimation advantages of LIME, but also come with theoretical guarantees about consistency and local accuracy from game theory (attributes from other methods we unified) I am having some trouble understanding what this ' theoretical guarantees about consistency and local accuracy from game theory ' is. Since SHAP was developed after LIME, I assume it fills on some gaps which LIME fails to address. What are those? Christoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the
...
alue and SHAP and their relationships very well. – Linmei Shang Mar 03 


## v100: source [15] [2310.11511] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** While both aim to enhance Large Language Model (LLM) outputs with external knowledge, Self-RAG allows for dynamic decision-making during the generation process, making it more robust and flexible , .

> f-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, reg

>  set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are

> nd Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new f

> [2310.11511] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection Skip to main content Search arXiv Press Enter to search · Advanced search Computer Science > Computation and Language arXiv:2310.11511 (cs) [Submitted on 17 Oct 2023] Title: Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection Authors: Akari Asai , Zeqiu Wu , Yizhong Wang , Avirup Sil , Hannaneh Hajishirzi View a PDF of the paper titled Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language models (LLMs) often produce response

> its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving factuality and citation accuracy for long-form generations relative to these models. Comments: 30 pages, 2 figures, 12 tables Subjects: Comput

> trieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verificati

> or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are


## v101: source [2] Mixture-of-Experts (MoE) LLMs - by Cameron R. Wolfe, Ph.D.

**Question (moe-routing):** How do mixture-of-experts language models decide which experts process each token?

**Sentence:** Token Transformation and Scoring: For each incoming token, its embedding passes through a linear transformation, often a fully connected layer within the router .

> r every token in its vocabulary. We can lookup the vector for each token in this layer, forming an input matrix. If each token embedding is d -dimensional and there are C total tokens in our input, then the total size of this input matrix is C by d ; see below. Input matrix of token vectors Each layer of the transformer— and each sub-layer within every transformer block —maintains the size of this input. As a result, the input (and output) for any feed-forward or attention module in the transformer is a matrix of this same size! What are “experts”? In the decoder-only transformer architecture, the main modification made by an MoE is within the feed-forward component of the transformer block.

> mer is a matrix of this same size! What are “experts”? In the decoder-only transformer architecture, the main modification made by an MoE is within the feed-forward component of the transformer block. In the standard architecture, we have a single feed-forward neural network— usually made up of two feed-forward layers with a non-linear activation in between —through which every token is passed individually; see below. An MoE slightly modifies this block structure. Instead of having a single feed-forward network within the feed-forward component of the block, we create several feed-forward networks, each with their own independent weights . We refer to each of these networks as an “expert”. F

> puting the output of the MoE layer for a single token. The output for this token is just a weighted average of the outputs from each of its K active experts. Shared experts are an idea that has been more recently introduced in the MoE literature [14, 15]. The idea is simple: We have two groups of experts— shared experts and routed experts . All tokens are always passed through the shared experts. Tokens are passed through the routed experts according to a normal MoE routing mechanism. This idea of shared experts is depicted below, where we see that routing is only applied to a subset of the experts within an MoE layer. Usually, the number of shared experts must be lower than the number of ro

> MoE, we modify the block structure of the standard decoder-only transformer by replacing the feed-forward network with an expert layer. Put simply, this expert layer contains several independent copies of the original feed-forward network. Notably, all of these components within the MoE layer— the normal layer(s), the experts, and the routing mechanism —are trained jointly via gradient descent. For each token, we can choose which experts to be used via a routing mechanism, which is usually implemented via a simple linear transformation of the token vector. Putting this together, the modified block structure for an MoE contains: A self-attention layer. A residual connection and a normalizatio

> nference cost 5 ; see below. Because we use SWA, the model can use tricks like rolling buffer / circular caches to make the KV cache more memory efficient or chunked prefill to increase inference speed. Mixtral 8×7B adopts the same architecture conventions. (from [6]) More details. As mentioned previously, Mixtral converts every layer of the LLM to an expert layer. Within each expert layer, a simple routing mechanism is adopted that takes a softmax over the Top- K logits of a linear layer for every token— this matches the routing mechanism discussed at the start of this overview ; see below. (from [5]) Authors mention in [5] that Mixtral is also pretrained over a multilingual corpus, allowin

> n notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.

The simplest possible routing algorithm would apply a linear transformation to the token vector, forming a vector of size `N` (i.e., the number of experts). Then, we can apply a softmax function to form a probability distribution over the set of experts for our token. We can use this distribution to choose experts to which our token should be routed by simply selecting the top-`K` experts in the distribution.

Computing output of routing mechanism [...] (from )

More details. As mentioned previously, Mixtral converts every layer of the LLM to an expert layer. Within each expert layer, 

> The simplest possible routing algorithm would apply a linear transformation to the token vector, forming a vector of size `N` (i.e., the number of experts). Then, we can apply a softmax function to form a probability distribution over the set of experts for our token. We can use this distribution to choose experts to which our token should be routed by simply selecting the top-`K` experts in the distribution.

Computing output of routing mechanism [...] (from )

More details. As mentioned previously, Mixtral converts every layer of the LLM to an expert layer. Within each expert layer, a simple routing mechanism is adopted that takes a softmax over the Top-`K` logits of a linear layer for every token—this matches the routing mechanism discussed at the start of this overview; see below.

(from ) [...] A self-attention layer.
 A residual connection and a normalization operation.
 A routing mechanism that determines the routing of tokens to experts.
 An expert layer with multiple independent feed-forward networks.
 A final add and normalize operation that is applied to the final output of the expert layer for each token.


## v102: source [3] Self-Rag: A Guide With LangGraph Implementation

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** The model learns to make key decisions at each step, such as whether to retrieve, whether retrieved documents are relevant, and whether passages support the generation , , .

> In self-RAG, edge functions control the flow of execution by making key decisions at each step of the retrieval and generation process. Unlike traditional RAG, which follows a fixed pipeline, self-RAG adapts dynamically based on the quality of retrieved documents and generated responses. These conditional edges are as follows:

#### Decide to retrieve again or generate (`decide_to_generate`) [...] The Self-RAG process involves four key decisions:

1.   Should retrieval happen?

       The system first decides whether to retrieve documents based on the question alone or based on an initial answer attempt. This avoids unnecessary retrieval and enables dynamic adaptation.

2.   Are the retrieved documents relevant?

       Each retrieved document is independently evaluated for relevance. If a document is not useful for answering the query, it is discarded before generation. [...] ## Multi-Agent Systems with LangGraph

Build powerful multi-agent systems by applying emerging agentic design patterns in the LangGraph framework.

Explore Course

## What Is Self-RAG?

Self-RAG introduces iterative reasoning and self-evaluation, allowing the system to dynamically adjust retrieval and generation until a high-quality response is achieved. Instead of treating RAG as a one-shot process, self-RAG incorporates feedback loops to make smarter decisions at every step.


## v103: source [17] Eager vs Lazy Evaluation | pola-rs/r-polars | DeepWiki

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** This plan is not executed until a `collect()` method is called .

> rst, producing a materialized DataFrame, then `$select()` executes on that result. Sources: R/dataframe-frame.R200-210 R/dataframe-frame.R626-629 tests/testthat/test-dataframe-frame.R1-834. ### Lazy Execution Model. The `polars_lazy_frame` class defers execution until `$collect()` is called:. Each method call modifies the internal query plan without executing. Sources: R/lazyframe-frame.R26-28 R/lazyframe-frame.R293-331 tests/testthat/test-lazyframe-frame.R48-94. **DataFrame to LazyFrame**: The `$lazy()` method creates a lazy representation without copying data:. **LazyFrame to DataFrame**: The `$collect()` method executes the query plan and materializes results:. R/lazyframe-frame.R293-331 

> d guidance on when to use each approach. For information about the core data structures themselves, see DataFrame and LazyFrame. For details on query optimization mechanisms, see Query Optimization. R-Polars provides two distinct execution models that differ fundamentally in when operations are executed:. **Eager Evaluation (`polars_data_frame`)**: Operations execute immediately upon invocation. Each method call processes data and returns a materialized result. This model is similar to base R's `data.frame` and `dplyr`'s approach. **Lazy Evaluation (`polars_lazy_frame`)**: Operations build a query plan without executing. The plan is only executed when explicitly materialized via `$collect()`

> `data.frame` and `dplyr`'s approach. **Lazy Evaluation (`polars_lazy_frame`)**: Operations build a query plan without executing. The plan is only executed when explicitly materialized via `$collect()`. This allows the query optimizer to analyze the entire computation graph and apply optimizations before execution. ### Eager Execution Model. The `polars_data_frame` class executes operations immediately:. Each operation in the chain materializes data immediately. The `$filter()` method executes first, producing a materialized DataFrame, then `$select()` executes on that result. Sources: R/dataframe-frame.R200-210 R/dataframe-frame.R626-629 tests/testthat/test-dataframe-frame.R1-834. ### Lazy E

> `$lazy()` method creates a lazy representation without copying data:. **LazyFrame to DataFrame**: The `$collect()` method executes the query plan and materializes results:. R/lazyframe-frame.R293-331 The method accepts optimization flags and engine selection parameters. **pl$DataFrame()**: Creates an eager DataFrame directly:. **pl$LazyFrame()**: Creates a lazy DataFrame:. R/lazyframe-frame.R26-28. Note that `pl$LazyFrame()` first creates a DataFrame, then converts to lazy mode. Many DataFrame methods internally delegate to LazyFrame for execution. This allows DataFrame to benefit from query optimization while maintaining the eager interface:. R/dataframe-frame.R371-374. The pattern is consi

> Title: Eager vs Lazy Evaluation | pola-rs/r-polars | DeepWiki
* Data Type Classes and Hierarchy. # Eager vs Lazy Evaluation. * tests/testthat/\_snaps/dataframe-frame.md. * tests/testthat/test-dataframe-frame.R. * tests/testthat/test-lazyframe-frame.R. This document explains the two execution models in R-Polars: eager evaluation with `polars_data_frame` and lazy evaluation with `polars_lazy_frame`. It covers the differences between these models, conversion methods, query optimization benefits, and guidance on when to use each approach. For information about the core data structures themselves, see DataFrame and LazyFrame. For details on query optimization mechanisms, see Query Optimization. R

> ethods internally delegate to LazyFrame for execution. This allows DataFrame to benefit from query optimization while maintaining the eager interface:. R/dataframe-frame.R371-374. The pattern is consistent: convert to lazy, apply operation, collect with optimizations. When DataFrame delegates to LazyFrame, it uses `DEFAULT_EAGER_OPT_FLAGS` to ensure reasonable optimizations are applied while maintaining eager semantics. This constant represents a preset optimization configuration suitable for single-operation execution. tests/testthat/test-lazyframe-frame.R759-780. R/lazyframe-frame.R293-331. Sources: R/lazyframe-frame.R237-242 tests/testthat/\_snaps/lazyframe-frame.md620-639. ### Use DataFr

> Title: Eager vs Lazy Evaluation | pola-rs/r-polars | DeepWiki
* Data Type Classes and Hierarchy. # Eager vs Lazy Evaluation. * tests/testthat/\_snaps/dataframe-frame.md. * tests/testthat/test-dataframe-frame.R. * tests/testthat/test-lazyframe-frame.R. This document explains the two execution models in R-Polars: eager evaluation with `polars_data_frame` and lazy evaluation with `polars_lazy_frame`. It covers the differences between these models, conversion methods, query optimization benefits, and guidance on when to use each approach. For information about the core data structures themselves, see DataFrame and LazyFrame. For details on query optimization mechanisms, see Query Optimization. R-Polars provides two distinct execution models that differ fundamentally in when operations are executed:. **Eager Evaluation (`polars_data_frame`)**: Operations execute immediately upon invocation. Each method call processes data and returns a materialized result. This model is similar to base R's `data.frame` and `dplyr`'s approach. **Lazy Evaluation (`polars_lazy_frame`)**: Operations build a query plan without executing. The plan is only executed when explicitly materialized via `$collect()`. This allows the query optimizer to analyze the entire computation graph and apply optimizations before execution. ### Eager Execution Model. The `polars_data_frame` class executes operations immediately:. Each operation in the chain materializes data immediately. The `$filter()` method executes first, producing a materialized DataFrame, then `$select()` executes on that result. Sources: R/dataframe-frame.R200-210 R/dataframe-frame.R626-629 tests/testthat/test-dataframe-frame.R1-834. ### Lazy Execution Model. The `polars_lazy_frame` class defers execution until `$collect()` is called:. Each method call modifies the internal query plan without executing. Sources: R/lazyframe-frame.R26-28 R/lazyframe-frame.R293-331 tests/testthat/test-lazyframe-frame.R48-94. **DataFrame to LazyFrame**: The `$lazy()` method creates a lazy representation without copying data:. **LazyFrame to DataFrame**: The `$collect()` method executes the query plan and materializes results:. R/lazyframe-frame.R293-331 The method accepts optimization flags and engine selection parameters. **pl$DataFrame()**: Creates an eager DataFrame directly:. **pl$LazyFrame()**: Creates a lazy DataFrame:. R/lazyframe-frame.R26-28. Note that `pl$LazyFrame()` first creates a DataFrame, then converts to lazy mode. Many DataFrame methods internally delegate to LazyFrame for execution. This allows DataFrame to benefit from query optimization while maintaining the eager interface:. R/dataframe-frame.R371-374. The pattern is consistent: convert to lazy, apply operation, collect with optimizations. When DataFrame delegates to LazyFrame, it uses `DEFAULT_EAGER_OPT_FLAGS` to ensure reasonable optimizations are applied while maintaining eager semantics. This constant represents a preset optimization configuration suitable for single-operation execution. tests/testthat/test-lazyframe-frame.R759-780. R/lazyframe-frame.R293-331. Sources: R/lazyframe-frame.R237-242 tests/testthat/\_snaps/lazyframe-frame.md620-639. ### Use DataFrame (Eager) When:. ### Use LazyFrame (Lazy) When:. Sources: tests/testthat/test-lazyframe-frame.R146-215 tests/testthat/\_snaps/lazyframe-frame.md391-486. tests/testthat/test-lazyframe-frame.R48-94.


## v104: source [5] QLoRA and LoRA Explained — Fine-Tune LLMs Efficiently | 123ofAI

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** For instance, a 7B model's base weights might go from ~14 GB to ~3.5-4 GB , , .

> QLoRA (Dettmers et al., arXiv:2305.14314, NeurIPS 2023) builds on LoRA by adding 4-bit quantization to the frozen base model. The adapter matrices (A, B) are still trained in FP16/BF16, but the frozen weights W are stored in 4-bit precision, reducing memory by ~4x.

### What Is 4-Bit Quantization?

Python   3 lines [...] | Component | Full FT (FP16) | LoRA (FP16) | QLoRA (NF4 + FP16 adapters) |
 ---  --- |
| Base model weights | 14 GB | 14 GB | 3.5 GB |
| Adapter params | N/A | ~50 MB | ~50 MB |
| Optimizer states | 28 GB | ~200 MB | ~200 MB |
| Gradients | 14 GB | ~50 MB | ~50 MB |
| Total (7B model) | ~56 GB | ~14.3 GB | ~4 GB |

> QLoRA allows fine-tuning a 65B parameter model on a single 48GB GPU (Dettmers et al., 2023) — something that required a full GPU cluster with standard fine-tuning. [...] 2. Double Quantization: The quantization constants themselves (one per 64 weights) are also quantized, from FP32 down to FP8. This saves an additional ~0.5 GB on a 7B model — small in absolute terms, but meaningful on consumer GPUs where every MB counts.


## v105: source [1] LoRA and QLoRA — The Math That Made Fine-Tuning Accessible

**Question (lora-vs-qlora):** How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

**Sentence:** QLoRA introduces "double quantization," which takes this a step further by quantizing these quantization constants themselves , , , , .

> gers uniformly. But neural network weights aren't uniform — they follow a roughly Gaussian (normal) distribution. Most weights cluster near zero. NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights. The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory. Double quantization QLoRA goes one step further: it also quantizes the quantization constants themselves. When you quantize a tensor, you 

>  performance of the 16-bit model, while using 4× less memory. Double quantization QLoRA goes one step further: it also quantizes the quantization constants themselves. When you quantize a tensor, you need to store scaling factors that tell you how to interpret the quantized values. These scaling constants take memory too. QLoRA compresses them with a second round of quantization — "double quantization" — saving another 0.37 bits per parameter. Paged optimizers Training requires not just model weights but optimizer states — for Adam, that's typically 2 float32 values per parameter (first and second moment estimates). For large models, these optimizer states can require more GPU memory than th

>  DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights.

The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory.

### Double quantization [...] QLoRA goes one step further: it also quantizes the quantization constants themselves. When you quantize a tensor, you need 

> levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights.

The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory.

### Double quantization [...] QLoRA goes one step further: it also quantizes the quantization constants themselves. When you quantize a tensor, you need to store scaling factors that tell you how to interpret the quantized values. These scaling constants take memory too. QLoRA compresses them with a second round of quantization — "double quantization" — saving another 0.37 bits per parameter.

### Paged optimizers

> l model copies and dramatically more memory-efficient. Design your fine-tuning strategy around adapters from day one. TL;DR LoRA freezes the pretrained weights and learns a low-rank decomposition of the weight update: ΔW = B·A, where rank r ≪ model dimension. Trains 0.1–1% of parameters. Zero inference overhead after merging. Works because fine-tuning adaptations are intrinsically low-dimensional. QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error. The rule: fine-tune for style, domain behavior, and instruction follow

>  Business Strategy Change Management Organizational Culture Design Innovation Event Planning Training & Development Show more Show less

QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error.

The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for n

> QLoRA = LoRA + 4-bit NF4 quantization of the base model + double quantization + paged optimizers. Dramatically reduces GPU memory requirements. Enables fine-tuning 70B models on a single GPU. Introduces small quantization error.

The rule: fine-tune for style, domain behavior, and instruction following. Not for knowledge — that's RAG. Not for alignment — that's DPO and RLHF.

LoRA and QLoRA didn't just make fine-tuning cheaper. They made it possible for everyone.

### 📬 Next issue [...] NF4 uses an information-theoretically optimal quantization scheme for normally distributed data: it places more of the 16 quantization levels near zero (where most weights cluster) and fewer at the extremes. This minimizes quantization error for the actual distribution of neural network weights.

The result: the 4-bit quantized model retains most of the performance of the 16-bit model, while using 4× less memory.

### Double quantization [...] QLoRA goes one step further: it also quantizes the quantization constants themselves. When you quantize a tensor, you need to store scaling factors that tell you how to interpret the quantized values. These scaling constants take memory too. QLoRA compresses them with a second round of quantization — "double quantization" — saving another 0.37 bits per parameter.

### Paged optimizers


## v106: source [8] Free-threaded Python - nanobind documentation

**Question (free-threaded-python):** What is free-threaded Python, and what does PEP 703 change?

**Sentence:** Developers writing C extensions or complex multi-threaded Python code must now explicitly manage thread safety, as global state and certain iterators are no longer automatically protected , , .

> ing Miscellaneous notes API API stability Wrappers Container bindings GIL scope guards Immortalization Internal data structures Thread sanitizers

Skip to content

nanobind documentation

Back to top 

View this page

# Free-threaded Python¶

Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, wh

> aks Packaging Typing Utilities Advanced Split mode Free-threaded Python Object ownership, continued Low-level interface Customizing type creation API Reference C++ API Reference (Core) C++ API Reference (Extras) CMake API Reference Back to top View this page Free-threaded Python ¶ Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so

>  protects its value member from concurrent modification, for example using an atomic number type (e.g., std::atomic<int> ) or a critical section (e.g., based on std::mutex ). The race condition in the above example is relatively benign. However, in more complex projects, combinations of concurrency and unsafe memory accesses could introduce non-deterministic data corruption and crashes. Another common source of problems are global variables undergoing concurrent modification when no longer protected by the GIL. They will likewise require supplemental locking. The next section explains a Python-specific locking primitive that can be used in binding code besides the solutions mentioned above. 

> free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so and discusses a few caveats. Besides this page, make sure to review py-free-threading.github.io for a more comprehensive discussion of free-threaded Python. PEP 703 explains the nitty gritty details. Opting in ¶ To opt into free-threaded Python, pass the FREE_THREADED parameter to the nanobind_add_module() CMake target command. For other build systems, refer to their respective documentation pages. nanobind_add_module( my_ext # Target name FREE_THREADED # Opt into free-threading my_ext.h # Sour

> sion builds. It is valid to combine the STABLE_ABI and FREE_THREADED arguments: the build system will choose between the two depending on the detected Python version. Split mode extensions can target the provisional abi3t stable ABI of free-threaded Python 3.15+ ( PEP 803 ). Warning Loading an Python extension that does not support free-threading disables free-threading globally. In larger binding projects with multiple extensions, all of them must be adapted. If free-threading was requested and is available, the build system will set the NB_FREE_THREADED preprocessor flag. This can be helpful to specialize binding code with #ifdef blocks, e.g.: #if !defined(NB_FREE_THREADED) ... // simple G

>  is available, the build system will set the NB_FREE_THREADED preprocessor flag. This can be helpful to specialize binding code with #ifdef blocks, e.g.: #if !defined(NB_FREE_THREADED) ... // simple GIL-protected code #else ... // more complex thread-aware code #endif Caveats ¶ Free-threading can violate implicit assumptions made by extension developers when previously serial operations suddenly run concurrently, producing undefined behavior (race conditions, crashes, etc.). Let’s consider a concrete example: the binding code below defines a Counter class with an increment operation. struct Counter { int value = 0 ; void inc () { value ++ ; } }; nb :: class_ < Counter > ( m , "Counter" ) . d

> Skip to content

nanobind documentation

Back to top 

View this page

# Free-threaded Python¶

Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, where operations like Py\_DECREF() can cause cause arbitrary Python code to execute. The semantics of this kind of relaxed critical section are described in the Python documentation.

## Miscellaneous notes¶

## API¶

The following API specific to free-threading has been added: [...] Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so and discusses a few caveats. Besides this page, make sure to review py-free-threading.github.io for a more comprehensive discussion of free-threaded Python. PEP 703 explains the nitty gritty details.

## Opting in¶


## v107: source [9] Polars vs Pandas: The DataFrame Showdown You Need to Know About

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** Syntax Similarity: Despite their fundamental differences in execution, the syntax for eager and lazy operations in Polars can appear quite similar, making the transition between modes relatively intuitive .

> Polars has something Pandas doesn’t: a lazy execution engine.

Instead of running operations immediately, the lazy API builds a query plan and optimizes it before executing — similar to how SQL databases work.

import polars as pl  
  
result = (  
 pl.scan_csv("big_file.csv") # doesn't load yet  
 .filter(pl.col("age") > 25)  
 .group_by("country")  
 .agg(pl.col("salary").mean())  
 .collect() # executes here  
)
Benefits: [...] Sitemap

Open in app

Sign up

Sign in

 getting in the way.

In most benchmarks, Polars is 5x to 50x faster than Pandas on common operations like groupby, joins, and filtering — especially on large datasets (1M+ rows).

# Pandas  
df.groupby("city")["revenue"].sum()  
  
# Polars (eager)  
df.group_by("city").agg(pl.col("revenue").sum())
Both look similar syntactically, but the Polars version may run 10× faster on a multi-core machine.

### The Lazy API: Polars’ Hidden Superpower [...] Use Polars for heavy data processing, ingestion, and transformation
   Convert to Pandas only when ML libraries or visualization tools require it
   Use Polars’ lazy API for pipeline orchestration, and Pandas for final analysis

# Best of both worlds  
polars_df = pl.read_csv("data.csv").filter(pl.col("value") > 0)  
pandas_df = polars_df.to_pandas() # hand off to sklearn or seaborn
## Verdict


## v108: source [3] AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** Activation-aware Weight Quantization (AWQ) is a hardware-friendly approach for low-bit weight-only quantization of large language models , .

> domains and modalities and achieves superior performance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization . Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optim

>  the latest CLI? curl -LsSf https://hf.co/cli/install.sh | bash Models citing this paper 66 Browse 66 models citing this paper Datasets citing this paper 2 Spaces citing this paper 21 Browse 21 spaces citing this paper Collections including this paper 17

Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization. Our method is based on the observation that weights are not equally important: protec

> erformance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization . Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quantization error. We then propose to search for the optim
...
Paper page - AWQ: Activation-aware Weight

> mains and modalities and achieves superior performance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent perfo

Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight-only quantization. Our method is based on the observation that weights are not equally important: protecting only 1% of salient weights can greatly reduce quant

> ctivation-aware Weight Quantization (AWQ) is a hardware-friendly method for low-bit quantization of large language models that preserves generalization across domains and modalities and achieves superior performance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent perfo

Large language models (LLMs) have shown excellent performance on various tasks, but the astronomical model size raises the hardware barrier for serving (memory size) and slows down token generation (memory bandwidth). In this paper, we propose Activation-aware Weight Quantization (AWQ), a hardware-friendly approach for LLM low-bit weight

> Paper page - AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration Papers arxiv:2306.00978 Copy markdown AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration Published on Jun 1, 2023 Upvote 17 +9 Authors: Ji Lin , Jiaming Tang , Haotian Tang , Shang Yang , Xingyu Dang , Song Han Abstract Activation-aware Weight Quantization (AWQ) is a hardware-friendly method for low-bit quantization of large language models that preserves generalization across domains and modalities and achieves superior performance and speed compared to existing techniques. Generated by Qwen/Qwen2.5-Coder-32B-Instruct Large language models (LLMs) have shown excellent perfo


## v109: source [9] A Comprehensive Guide into SHAP Values

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** This is known as the efficiency property and ensures that the explanation locally and faithfully represents the model's output .

> Efficiency: The sum of all SHAP values, for instance, shows the combined effect of its features on the model’s prediction. By quantifying how each feature moves the prediction away from the average, SHAP values help explain the model’s output. For instance, if the average prediction is 50 and the model’s prediction is 60, the difference is 10. The sum of all SHAP values for the features should equal 10, representing each feature’s contribution to the difference. By adding up all SHAP values, [...] SHAP is a technique that aids in understanding how individual features affect a model’s output. In short, SHAP values estimate the significance of each feature within a model. These values provide a consistent and interpretable method for comprehending the predictions made by any ML model. The core concept behind SHAP values is to allocate a specific value to each input feature, representing its contribution to a particular prediction. [...] high. This aids in determining the features with the greatest impact on model predictions. Each dot signifies the SHAP value of a particular feature for a given data point, allowing for the identification of the most critical features, the nature of their influence on model outputs (positive or negative), and the extent of their contribution. This can be implemented as follows:


## v110: source [8] Ultimate K-Fold Cross-Validation Explained

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** Overfitting occurs when a model learns the training data too well, including its noise, and consequently performs poorly on new data .

> tegy designed to reduce overfitting and to improve model reliability. We will explore the concept, understand its underlying mathematics, provide implementation tips in Python using scikit-learn , and examine its advantages, pitfalls, and various extensions. Overfitting vs Generalization Overfitting: When the Model Learns Too Much Overfitting occurs when a model learns not only the underlying patterns in the training data but also the noise. An overfitted model shows high accuracy on training data but performs poorly on new, unseen data. This misalignment is due to the model's excessive complexity, which often leads it to capture random fluctuations as valid patterns. Key points: High Varian

> ta but performs poorly on new, unseen data. This misalignment is due to the model's excessive complexity, which often leads it to capture random fluctuations as valid patterns. Key points: High Variance: The model's predictions vary excessively with changes in the training data. Low Bias: The model fits the training data almost perfectly but fails to generalize. Indicators: Increased error on validation or test sets, even if training error is near zero. Generalization: The Ultimate Goal Generalization measures a model's ability to provide accurate predictions on new and unseen data. The goal of cross-validation is to ensure a model that is both robust and reliable—capable of generalizing wel

> Ultimate K-Fold Cross-Validation Explained Ultimate K-Fold Cross-Validation Explained A Comprehensive Introduction to K-Fold Techniques Sarah Lee AI generated o3-mini 10 min read · May 14, 2025 531 views Photo by Diana Vargas on Unsplash Table of Contents Introduction Overfitting vs Generalization What is K-Fold Cross-Validation? Choosing the Right K Value Implementing K-Fold in Python Interpreting Results Best Practices and Pitfalls Extensions and Variations References Introduction Cross-validation is a robust statistical technique used to assess how well a model generalizes to an independent data set. In essence, it splits the available dataset into complementary subsets, systematically te

> tion is a robust statistical technique used to assess how well a model generalizes to an independent data set. In essence, it splits the available dataset into complementary subsets, systematically testing the model's performance across these segments. This process is pivotal in statistics and machine learning because it offers insight into how well a model will perform on unseen data—thus ensuring the model's reliability. In this article, we focus on k-fold cross-validation , a widely used strategy designed to reduce overfitting and to improve model reliability. We will explore the concept, understand its underlying mathematics, provide implementation tips in Python using scikit-learn , and

> zation measures a model's ability to provide accurate predictions on new and unseen data. The goal of cross-validation is to ensure a model that is both robust and reliable—capable of generalizing well from the training data with minimal overfitting. How to prevent high variance (overfitting): Simplifying the model Using regularization techniques Employing cross-validation methods such as k-fold cross-validation These strategies help strike a balance by minimizing both bias and variance, thus achieving better generalization. What is K-Fold Cross-Validation? Concept and Workflow K-fold cross-validation divides the dataset into k equal (or approximately equal) segments, or "folds". The model i

> r Repeated k-fold"] F -- No --> H["Stick with standard k-fold"] This diagram illustrates the decision-making process when selecting a cross-validation strategy based on data characteristics and computational feasibility. Conclusion K-fold cross-validation is a fundamental technique in the toolkit of data scientists and statisticians. It robustly addresses the challenge of estimating a model’s performance by leveraging multiple train-test splits. By understanding the balance between overfitting and generalization, adopting the appropriate k value, and carefully interpreting the aggregated results, practitioners can significantly improve model reliability and performance. Equally important is 

> The model is then trained and validated k times, each time using a different fold as the validation set while the remaining folds form the training set. This comprehensive evaluation ensures that every data point is used for both training and validation, providing a robust estimate of model performance.


## v111: source [8] ReAct Agent: The Ultimate Guide to the Reason and Act Framework for LLMs

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** Tools allow the agent to interact with external environments, such as performing a web search, running calculations, or querying a database .

>  what it has already done. Short-term Context Window: The agent keeps a running log of the current thought-action-observation history. This allows it to "remember" that it already checked a specific database and doesn't need to do it again. External Memory (Long-term): In complex enterprise settings, agents may access long-term memory. This includes past successful plans or domain-specific knowledge stored in a vector database, allowing the agent to learn from previous experiences. An agent is only as powerful as the tools at its disposal. These tools allow the agent to step outside the confines of its training data and interact with live systems. Common tools include data retrieval services

> ata. A ReAct agent takes this further by adding "Action" and "Observation" steps. While CoT is purely mental, ReAct allows the agent to interact with external tools and update its reasoning based on real-world feedback. What kind of tasks are ReAct agents best suited for in a business environment? ReAct agents are ideal for "multi-hop" tasks that require real-time data or interaction with multiple systems. Examples include complex research projects, customer support triage involving database lookups, and financial analysis that requires fetching the latest market figures. Any task that requires a series of logical steps and external verification is a good candidate for the ReAct framework. H

> nly as powerful as the tools at its disposal. These tools allow the agent to step outside the confines of its training data and interact with live systems. Common tools include data retrieval services, code execution environments, and internal workflow automation triggers. The following table highlights how ReAct differs from standard function calling: Attribute ReAct Agents Function Calling Agents Primary Focus Reasoning and dynamic planning Execution of predefined tasks Transparency High (Visible thought process) Human supervision and oversight are crucial, especially for highly impactful actions. Regularly audit and validate agent decisions. Technical complexities Building and integrating

>  look at how agent building works in our library. Watch demos Get expert guidance. Launch Agentforce with speed, confidence, and ROI you can measure. See how Talk to a rep. Tell us about your business needs, and we’ll help you find answers. Contact us What is the main difference between a ReAct agent and a simple Chain-of-Thought (CoT) prompt? A Chain-of-Thought prompt focuses solely on internal reasoning—it helps the LLM "think" through a problem to reach a better answer based on its training data. A ReAct agent takes this further by adding "Action" and "Observation" steps. While CoT is purely mental, ReAct allows the agent to interact with external tools and update its reasoning based on r

> r is it limited to one action at a time? While the classic ReAct loop involves one thought, one action, and one observation at a time, advanced implementations can support parallel actions. In these cases, the agent might decide in its "Thought" phase to trigger three different API calls at once and then process all three observations before moving to the next reasoning step.

A Chain-of-Thought prompt focuses solely on internal reasoning—it helps the LLM "think" through a problem to reach a better answer based on its training data. A ReAct agent takes this further by adding "Action" and "Observation" steps. While CoT is purely mental, ReAct allows the agent to interact with external tools a

> ter answer based on its training data. A ReAct agent takes this further by adding "Action" and "Observation" steps. While CoT is purely mental, ReAct allows the agent to interact with external tools and update its reasoning based on real-world feedback.

### What kind of tasks are ReAct agents best suited for in a business environment? [...] ReAct is a general architectural pattern or technique, not a specific piece of software. It is a way of structuring prompts and managing the loop between the LLM and external APIs. You can implement the ReAct framework using various LLMs and programming libraries.

### What are the technical challenges or drawbacks when implementing a ReAct agent? [...] 

> A Chain-of-Thought prompt focuses solely on internal reasoning—it helps the LLM "think" through a problem to reach a better answer based on its training data. A ReAct agent takes this further by adding "Action" and "Observation" steps. While CoT is purely mental, ReAct allows the agent to interact with external tools and update its reasoning based on real-world feedback.

### What kind of tasks are ReAct agents best suited for in a business environment? [...] ReAct is a general architectural pattern or technique, not a specific piece of software. It is a way of structuring prompts and managing the loop between the LLM and external APIs. You can implement the ReAct framework using various LLMs and programming libraries.

### What are the technical challenges or drawbacks when implementing a ReAct agent? [...] Hallucinations often occur when an LLM tries to fill in gaps in its knowledge with plausible-sounding but incorrect information. ReAct mitigates this by grounding the agent in facts. By forcing the agent to perform an "Action" (like a search or database query) and wait for an "Observation," the model relies on external truth rather than its internal probability.

### Is the ReAct framework a specific tool or a general architectural pattern?


## v112: source [22] Python 3.15.0（The stable release of the Python language released in 2026.）_Baiduwiki

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** It offers zero-overhead profiling, requires no code modification, and can attach to running processes by PID .

>  12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.

1

Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions

> ] 1

This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% on x86-64 Linux and by 11% to 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.

1

Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling,

> The main new features of Python 3.15.0 include: PEP 686 changes the default encoding to UTF-8; PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy\_imports command-line option and the PYTHON\_LAZY\_IMPORTS environment variable, supports functions such as sys.set\_lazy\_imports(), and allows lazy imports only at module scope; PEP 814 adds the built-in type frozendict , which is immutable, is not a subclass of dict, and preserves [...] 1

This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% 

> The main new features of Python 3.15.0 include: PEP 686 changes the default encoding to UTF-8; PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy\_imports command-line option and the PYTHON\_LAZY\_IMPORTS environment variable, supports functions such as sys.set\_lazy\_imports(), and allows lazy imports only at module scope; PEP 814 adds the built-in type frozendict , which is immutable, is not a subclass of dict, and preserves [...] 1

This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% on x86-64 Linux and by 11% to 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.

1

Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions


## v113: source [1] Complete LLM Quantization Comparison — GPTQ vs AWQ vs GGUF — TT Lab Blog

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** Calibration Data: GPTQ requires a calibration dataset, typically 128-256 samples, to compute the Hessian and minimize errors .

> aset . select ( range ( 128 ) ) ] # GPTQ quantization quantizer = GPTQQuantizer ( bits = 4 , group_size = 128 , desc_act = True , # Quantize in activation order damp_percent = 0.01 , dataset = calibration_data , ) quantized_model = quantizer . quantize_model ( model , tokenizer ) # Save quantized_model . save_pretrained ( "./llama-3.1-8b-gptq-4bit" ) tokenizer . save_pretrained ( "./llama-3.1-8b-gptq-4bit" ) GPTQ Characteristics GPU-optimized kernels (ExLlama, Marlin) Requires calibration data (typically 128-256 samples) Smaller group_size means higher accuracy but slower speed 3. AWQ (Activation-aware Weight Quantization) AWQ is a method that analyzes activation distributions to protect imp

> ly expensive. AWQ only analyzes activation distributions to identify important channels and applies scaling, enabling fast quantization without complex optimization processes.

 Q2: What do the K and M in GGUF Q4\_K\_M stand for? [...] ### GPTQ Characteristics

 GPU-optimized kernels (ExLlama, Marlin)
 Requires calibration data (typically 128-256 samples)
 Smaller group\_size means higher accuracy but slower speed

## 3. AWQ (Activation-aware Weight Quantization)

AWQ is a method that analyzes activation distributions to protect important weight channels. Instead of quantizing all weights equally, it scales weights of channels with large activation magnitudes to preserve precision.

### Runn

> ly analyzes activation distributions to identify important channels and applies scaling, enabling fast quantization without complex optimization processes.

 Q2: What do the K and M in GGUF Q4\_K\_M stand for? [...] ### GPTQ Characteristics

 GPU-optimized kernels (ExLlama, Marlin)
 Requires calibration data (typically 128-256 samples)
 Smaller group\_size means higher accuracy but slower speed

## 3. AWQ (Activation-aware Weight Quantization)

AWQ is a method that analyzes activation distributions to protect important weight channels. Instead of quantizing all weights equally, it scales weights of channels with large activation magnitudes to preserve precision.

### Running AWQ Quantization

> AWQ |
 --- 
| Approach | Layer-wise error minimization | Activation-based channel protection |
| Calibration | 128+ samples required | Possible with fewer samples |
| Quantization Speed | Slow (several hours) | Fast (tens of minutes) |
| Inference Speed | Fast with ExLlama kernel | Fast with GEMM kernel |
| Accuracy | High | Similar or slightly better |

## 4. GGUF (llama.cpp Format) [...] GPTQ computes the Hessian inverse for each layer and quantizes weights sequentially, which is computationally expensive. AWQ only analyzes activation distributions to identify important channels and applies scaling, enabling fast quantization without complex optimization processes.

 Q2: What do the K and 

> Quantization after training. GPTQ, AWQ, and GGUF all use PTQ QAT (Quantization-Aware Training) : Simulates quantization during training Memory by Bit Width Precision 7B Model Memory 70B Model Memory FP32 28 GB 280 GB FP16 14 GB 140 GB INT8 7 GB 70 GB INT4 3.5 GB 35 GB 2. GPTQ (GPU-Optimized Quantization) GPTQ performs layer-wise quantization based on Optimal Brain Quantization (OBQ) . It uses calibration data to minimize quantization error. Running GPTQ Quantization from transformers import AutoModelForCausalLM , AutoTokenizer from optimum . gptq import GPTQQuantizer # Load model model_id = "meta-llama/Llama-3.1-8B-Instruct" tokenizer = AutoTokenizer . from_pretrained ( model_id ) model = Au

> ModelForCausalLM , AutoTokenizer from optimum . gptq import GPTQQuantizer # Load model model_id = "meta-llama/Llama-3.1-8B-Instruct" tokenizer = AutoTokenizer . from_pretrained ( model_id ) model = AutoModelForCausalLM . from_pretrained ( model_id , torch_dtype = "auto" , device_map = "auto" ) # Prepare calibration data from datasets import load_dataset dataset = load_dataset ( "wikitext" , "wikitext-2-raw-v1" , split = "train" ) calibration_data = [ tokenizer ( text [ "text" ] ) for text in dataset . select ( range ( 128 ) ) ] # GPTQ quantization quantizer = GPTQQuantizer ( bits = 4 , group_size = 128 , desc_act = True , # Quantize in activation order damp_percent = 0.01 , dataset = calibra

> ### Key Differences Between AWQ and GPTQ

| Item | GPTQ | AWQ |
 --- 
| Approach | Layer-wise error minimization | Activation-based channel protection |
| Calibration | 128+ samples required | Possible with fewer samples |
| Quantization Speed | Slow (several hours) | Fast (tens of minutes) |
| Inference Speed | Fast with ExLlama kernel | Fast with GEMM kernel |
| Accuracy | High | Similar or slightly better |

## 4. GGUF (llama.cpp Format) [...] GPTQ computes the Hessian inverse for each layer and quantizes weights sequentially, which is computationally expensive. AWQ only analyzes activation distributions to identify important channels and applies scaling, enabling fast quantization without complex optimization processes.

 Q2: What do the K and M in GGUF Q4\_K\_M stand for? [...] ### GPTQ Characteristics

 GPU-optimized kernels (ExLlama, Marlin)
 Requires calibration data (typically 128-256 samples)
 Smaller group\_size means higher accuracy but slower speed

## 3. AWQ (Activation-aware Weight Quantization)

AWQ is a method that analyzes activation distributions to protect important weight channels. Instead of quantizing all weights equally, it scales weights of channels with large activation magnitudes to preserve precision.

### Running AWQ Quantization


## v114: source [10] Understanding 6 Pillars of AWS Well-Architected Framework

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** It involves understanding, analyzing, and attributing expenditures .

> Adopting a consumption model: Paying only for resources consumed. Measuring overall efficiency: Using AWS Cost Explorer and AWS Budgets can help track spending and set cost thresholds. This allows managing the cloud budget effectively. Avoiding undifferentiated heavy lifting spending: Using AWS managed services to reduce operational burden. Analyzing and attributing expenditure: Understanding where costs are coming from and allocating them appropriately. AWS Cost Optimization – An Updated Guide to Optimize Costs on AWS Cloud Know More Pillar 6: Sustainability The 6th pillar, Sustainability, was introduced by AWS in December 2021, aligning with their goal of achieving 100% renewable power by 

> cost optimization, and sustainability. Complementing this, the AWS Cloud Adoption Framework (CAF) guides organizations in aligning cloud adoption with business objectives, assessing cloud readiness, and prioritizing transformation efforts for effective migration and [...] Reliability focuses on ensuring a system can recover from infrastructure or service disruptions, dynamically acquire computing resources to meet demand, and mitigate disruptions such as misconfigurations or transient network issues. Key aspects include: [...] Avoiding undifferentiated heavy lifting spending: Using AWS managed services to reduce operational burden.
 Analyzing and attributing expenditure: Understanding where 

> s, the AWS Cloud Adoption Framework (CAF) guides organizations in aligning cloud adoption with business objectives, assessing cloud readiness, and prioritizing transformation efforts for effective migration and [...] Reliability focuses on ensuring a system can recover from infrastructure or service disruptions, dynamically acquire computing resources to meet demand, and mitigate disruptions such as misconfigurations or transient network issues. Key aspects include: [...] Avoiding undifferentiated heavy lifting spending: Using AWS managed services to reduce operational burden.
 Analyzing and attributing expenditure: Understanding where costs are coming from and allocating them appropriately.

> Understanding 6 Pillars of AWS Well-Architected Framework Understanding the 6 Pillars of AWS Well-Architected Framework: A Blueprint for Cloud Excellence By Team Cloud4C 02 Aug, 2024 Table of Contents: What is the AWS Well-Architected Framework? 6 Pillar of AWS Well-Architected Framework Pillar 1: Operational Excellence Pillar 2: Security Pillar 3: Reliability Pillar 4: Performance Efficiency Pillar 5: Cost Optimization Pillar 6: Sustainability AWS Well-Architected Review Process AWS WAR (Well-Architected Review) Tools Leveraging AWS Well-Architected Framework with Cloud4C Frequently Asked Questions (FAQs) As businesses increasingly operate on the cloud, the difference between thriving and m

> ptimize resource utilization. Say, a media streaming service might use Amazon CloudFront to distribute content globally, reducing latency for users worldwide and improving overall performance efficiency. Pillar 5: Cost Optimization Cost Optimization involves avoiding unnecessary costs. Key areas of focus include: Implementing Cloud Financial Management: Establishing processes to monitor and optimize cloud spending. AWS Trusted Advisor helps find resources that are costing more than they should. Adopting a consumption model: Paying only for resources consumed. Measuring overall efficiency: Using AWS Cost Explorer and AWS Budgets can help track spending and set cost thresholds. This allows man

> to Optimize Costs on AWS Cloud Know More Pillar 6: Sustainability The 6th pillar, Sustainability, was introduced by AWS in December 2021, aligning with their goal of achieving 100% renewable power by 2025. The Sustainability pillar focuses on minimizing the environmental impact of cloud workloads. Key aspects include: Understanding impact: Measuring the environmental impact of the cloud workloads Establishing sustainability goals: Setting and working towards specific environmental targets Maximizing utilization: Ensuring efficient use of cloud resources to reduce waste Adopting more efficient hardware and software: Leveraging energy-efficient technologies Using managed services: Relying on s

> The AWS Well-Architected Framework provides best practices for building secure, efficient, and resilient cloud architectures, focusing on six pillars: operational excellence, security, reliability, performance efficiency, cost optimization, and sustainability. Complementing this, the AWS Cloud Adoption Framework (CAF) guides organizations in aligning cloud adoption with business objectives, assessing cloud readiness, and prioritizing transformation efforts for effective migration and [...] Reliability focuses on ensuring a system can recover from infrastructure or service disruptions, dynamically acquire computing resources to meet demand, and mitigate disruptions such as misconfigurations or transient network issues. Key aspects include: [...] Avoiding undifferentiated heavy lifting spending: Using AWS managed services to reduce operational burden.
 Analyzing and attributing expenditure: Understanding where costs are coming from and allocating them appropriately.


## v115: source [13] [Review] Catch up on Speculative Decoding in 5 minutes: a survey for researchers as of December 2023

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** Other approaches, like self-speculative decoding, prune layers of the target model itself for drafting .

> oder heads. This non-autoregressive drafting scheme, inspired by Blockwise Parallel Decoding [7] proposed in 2018, combines the draft stage and the verify stage. Medusa [4] trains such decoder heads for a Vicuna. Pruned models are "pruned" versions of the target model for drafting. In Self-Speculative Decoding, 40 layers in the Llama-2-13B model are skipped for fast drafting. They use Bayesian Optimization to select layers to skip, explicitly optimizing the inference speed per token. Cool. But how good are they and on what tasks are they evaluated? Let's take a closer look at the experimental results from the papers. Experimental Results from Papers Table 1 summarizes recent speculative deco

> rage, leading to a 2-3x speed-up. One solution is to build better draft models. Optimal Transport  has been used to formulate how well the draft approximates the target and online learning  has been applied to adjust the draft model on-the-fly. [...] Pruned models are "pruned" versions of the target model for drafting. In Self-Speculative Decoding, 40 layers in the Llama-2-13B model are skipped for fast drafting. They use Bayesian Optimization to select layers to skip, explicitly optimizing the inference speed per token.

Cool. But how good are they and on what tasks are they evaluated? Let's take a closer look at the experimental results from the papers.

## Experimental Results from Papers

> Google's work [1], a T5-SMALL (77M) drafts for a T5-XXL (11B). In DeepMind's work [2], a 4B Chinchilla drafts for a 70B Chinchilla. Stand-alone draft models are trained on a target corpus (e.g., WMT En->De) or on the target model's generated text (sequence-level distillation). Decoder heads are extensions of the target model to generate drafts. The \(K^{\text{th}}\) decoder head uses the target model's activation to predict the \({K+1}^{\text{th}}\) token into the future in parallel to other decoder heads. This non-autoregressive drafting scheme, inspired by Blockwise Parallel Decoding [7] proposed in 2018, combines the draft stage and the verify stage. Medusa [4] trains such decoder heads f

> nce and the draft model sees challenging inputs beyond its capabilities much more frequently. DeepMind [2] trains a 4B Chinchilla using the same hardware and datasets as Chinchilla. Google's SpecTr [3] uses a 10B PALM to draft for a 1T PALM. Both reported 2-2.5x speed-up, which can serve as a performance baseline for speculative decoding approaches. Replication is out of the question though. I think Medusa [4] gives the most instructive results. The MTBench is challenging, and training decoder heads on ShareGPT with open-sourced Vicuna only takes one day on an A100-80G. Self-Speculative [5] does not require any training, but the results are not as promising as others. To summarize, current w

> amma\) tokens are accepted in a cycle, the target model is only invoked once in the verify step, whereas in regular decoding \(\gamma\) forward passes are needed. This is the source of speed-up. [...] Pushing for longer accepted draft per cycle. The analysis in  shows that the speed-up from speculative decoding is dominated by the accepted draft length per cycle. Currently, only 2-3 draft tokens are accepted per cycle on average, leading to a 2-3x speed-up. One solution is to build better draft models. Optimal Transport  has been used to formulate how well the draft approximates the target and online learning  has been applied to adjust the draft model on-the-fly. [...] Pruned models are "pr

> pers. References at bottom. The Basis: Speculative Sampling In this survey, "speculative decoding" is a family of lossless LLM inference methods based on the following procedure known as speculative sampling : Draft: a small model ( draft model, \(p(\cdot|\text{context})\)) quickly generates a K-token draft. Verify: the big LLM ( target model , \(q(\cdot|\text{context}+\text{draft})\)) evaluates the draft with one forward pass. Accept/Resample: Decide the longest prefix in the draft to accept and sample a token from an adjusted distribution, \(\text{normalize}(\max(0, q(x)-p(x)))\), to replace the first rejected token. Repeat . Generating from the draft model (usually 10x smaller) has neglig

> Generating from the draft model (usually 10x smaller) has negligible cost compared to running the target model. Suppose \(\gamma\) tokens are accepted in a cycle, the target model is only invoked once in the verify step, whereas in regular decoding \(\gamma\) forward passes are needed. This is the source of speed-up. [...] Pushing for longer accepted draft per cycle. The analysis in  shows that the speed-up from speculative decoding is dominated by the accepted draft length per cycle. Currently, only 2-3 draft tokens are accepted per cycle on average, leading to a 2-3x speed-up. One solution is to build better draft models. Optimal Transport  has been used to formulate how well the draft approximates the target and online learning  has been applied to adjust the draft model on-the-fly. [...] Pruned models are "pruned" versions of the target model for drafting. In Self-Speculative Decoding, 40 layers in the Llama-2-13B model are skipped for fast drafting. They use Bayesian Optimization to select layers to skip, explicitly optimizing the inference speed per token.

Cool. But how good are they and on what tasks are they evaluated? Let's take a closer look at the experimental results from the papers.

## Experimental Results from Papers


## v116: source [15] 🚀 Speed Up LLM Inference with Speculative Decoding

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** The typical process unfolds as follows , :

> 2️⃣Verification:

   The main LLM validates the tokens. Tokens that align with the LLM’s predictions are retained.

3️⃣Fallback to LLM:

   If the draft model’s predictions deviate from the LLM’s output, the LLM resumes full control.

## Why Does It Work?

Speculative Decoding leverages the efficiency of smaller, faster draft models for initial token generation while relying on the larger, more accurate LLM for verification.

## Get Generative AI’s stories in your inbox [...] 2️⃣ Main LLM:

   Verifies the tokens generated by the draft model and corrects them as needed.

If there’s a mismatch between the models, the LLM takes over, generating the correct continuation and resetting the draft model with updated input.

## How It Works (Step-by-Step)

1️⃣ Draft Model Prediction:

   The draft model generates multiple tokens in parallel, speeding up the initial process.

2️⃣Verification: [...] 2 min read

·

Dec 4, 2024

 are powerful, but they often face the challenge of slow inference speeds, especially when generating long sequences of text. Enter Speculative Decoding — a groundbreaking technique to supercharge LLM efficiency without sacrificing quality.

## What is Speculative Decoding?

Speculative Decoding involves the collaboration between two models:

1️⃣ Draft Model (SLM):

   Quickly predicts the next K tokens in a sequence.

2️⃣ Main LLM:


## v117: source [3] A $k$-additive Choquet integral-based approach to approximate the SHAP values for local interpretability in machine learning

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** Because calculating SHAP values requires previous computations on all possible coalitions of attributes, its computational cost can be very high .

> y even in challenging applications, it is difficult to interpret them. Aiming at providing some interpretability for such models, one of the most famous methods, called SHAP, borrows the Shapley value concept from game theory in order to locally explain the predicted outcome of an instance of interest. As the SHAP values calculation needs previous computations on all possible coalitions of attributes, its computational cost can be very high. Therefore, a SHAP-based method called Kernel SHAP adopts an efficient strategy that approximate such values with less computational effort. In this paper, we also address local interpretability in machine learning based on Shapley values. Firstly, we pro

> hine learning models are able to provide very good results in terms of accuracy even in challenging applications, it is difficult to interpret them. Aiming at providing some interpretability for such models, one of the most famous methods, called SHAP, borrows the Shapley value concept from game theory in order to locally explain the predicted outcome of an instance of interest. As the SHAP values calculation needs previous computations on all possible coalitions of attributes, its computational cost can be very high. Therefore, a SHAP-based method called Kernel SHAP adopts an efficient strategy that approximate such values with less computational effort. In this paper, we also address local

> t is difficult to interpret them. Aiming at providing some interpretability for such models, one of the most famous methods, called SHAP, borrows the Shapley value concept from game theory in order to locally explain the predicted outcome of an instance of interest. As the SHAP values calculation needs previous computations on all possible coalitions of attributes, its computational cost can be very high. Therefore, a SHAP-based method called Kernel SHAP adopts an efficient strategy that approximate such values with less computational effort. In this paper, we also address local interpretability in machine learning based on Shapley values. Firstly, we pro
...
[2211.02166v1] A $k$-additive Ch

>  cost can be very high. Therefore, a SHAP-based method called Kernel SHAP adopts an efficient strategy that approximate such values with less computational effort. In this paper, we also address local interpretability in machine learning based on Shapley values. Firstly, we provide a straightforward formulation of a SHAP-based method for local interpretability by using the Choquet integral, which leads to both Shapley values and Shapley interaction indices. Moreover, we also adopt the concept of $k$-additive games from game theory, which contributes to reduce the computational effort when estimating the SHAP values. The obtained results attest that our proposal needs less computations on coa

> ts an efficient strategy that approximate such values with less computational effort. In this paper, we also address local interpretability in machine learning based on Shapley values. Firstly, we provide a straightforward formulation of a SHAP-based method for local interpretability by using the Choquet integral, which leads to both Shapley values and Shapley interaction indices. Moreover, we also adopt the concept of $k$-additive games from game theory, which contributes to reduce the computational effort when estimating the SHAP values. The obtained results attest that our proposal needs less computations on coalitions of attributes to approximate the SHAP values. Subjects: Machine Learni

>  $k$-additive games from game theory, which contributes to reduce the computational effort when estimating the SHAP values. The obtained results attest that our proposal needs less computations on coalitions of attributes to approximate the SHAP values.
...
l Grabisch View a PDF of the paper titled A $k$-additive Choquet integral-based approach to approximate the SHAP values for local interpretability in machine learning, by Guilherme Dean Pelegrina and 2 other authors View PDF HTML (experimental) Abstract: Besides accuracy, recent studies on machine learning models have been addressing the question on how the obtained results can be interpreted. Indeed, while complex machine learning models

> Besides accuracy, recent studies on machine learning models have been addressing the question on how the obtained results can be interpreted. Indeed, while complex machine learning models are able to provide very good results in terms of accuracy even in challenging applications, it is difficult to interpret them. Aiming at providing some interpretability for such models, one of the most famous methods, called SHAP, borrows the Shapley value concept from game theory in order to locally explain t


## v118: source [13] What is a Hierarchical Navigable Small World | MongoDB

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** Dynamic Adaptability: HNSW is capable of handling insertions and deletions, which are crucial for dynamic datasets .

> h, combined with careful parameter tuning, significantly boosts search efficiency, especially in high-dimensional data. Each of the trajectories traversed from the top level entry point to the closest vector at the bottom level represents one candidate exploration. The search parameter efSearch, called numCandidates in the $vectorSearch interface, controls the number of entry points/trajectories that are explored. Increasing this increases the likelihood that the top k vectors closest to the query vectors are discovered. Insertions and deletions in the HNSW graph ensure its dynamic adaptability and robustness in handling high-dimensional datasets based on entry points and distance metrics. W

> ry vectors are discovered. Insertions and deletions in the HNSW graph ensure its dynamic adaptability and robustness in handling high-dimensional datasets based on entry points and distance metrics. When a new node is added for the graph construction, the algorithm first determines its position in the hierarchical structure depending on where the node appears and the maximum number of nodes. This process involves identifying the pre-defined entry point for the node based on the probabilistic tiering governed by the parameter mL. The process of removing a node from vector databases involves the careful updating of connections or deleted elements, particularly in its neighbors, across multiple

> ient even in large datasets. In HNSW, each point is connected to others within its level and to higher levels, creating a hierarchical structure. This graph stores connections and metadata like nearest neighbors and distances, aiding in pattern analysis. Additional data structures, such as priority queues or hash tables, help streamline tasks like insertion and deletion. Insertions and deletions play pivotal roles in maintaining the dynamic adaptability and robustness of the graph, particularly when dealing with high-dimensional datasets, given their memory consumption. Leveraging cosine similarity as a metric for measuring distances between nodes, the HNSW creates efficient insertions and d

> ms to efficiently search large datasets. It addresses the challenge of finding the nearest neighbors of a given data point in a high-dimensional space by organizing the data in a vector database.

Before diving into HNSW, it's important to understand the foundational concept of a navigable small world graph, since it is the building block of HNSW.

Table of contents [...] Insertions and deletions play pivotal roles in maintaining the dynamic adaptability and robustness of the graph, particularly when dealing with high-dimensional datasets, given their memory consumption. Leveraging cosine similarity as a metric for measuring distances between nodes, the HNSW creates efficient insertions and 

> in a vector database.

Before diving into HNSW, it's important to understand the foundational concept of a navigable small world graph, since it is the building block of HNSW.

Table of contents [...] Insertions and deletions play pivotal roles in maintaining the dynamic adaptability and robustness of the graph, particularly when dealing with high-dimensional datasets, given their memory consumption. Leveraging cosine similarity as a metric for measuring distances between nodes, the HNSW creates efficient insertions and deletions among top layer and next layer to find the optimal value, reinforcing its capability for dynamic and accurate nearest neighbor searches in high-dimensional datasets

> when dealing with high-dimensional datasets, given their memory consumption. Leveraging cosine similarity as a metric for measuring distances between nodes, the HNSW creates efficient insertions and deletions among top layer and next layer to find the optimal value, reinforcing its capability for dynamic and accurate nearest neighbor searches in high-dimensional datasets as well as considering memory usage or memory footprint. Insertions Upon introducing a new node to the graph, the algorithm orchestrates its placement within the hierarchical structure. This involves identifying the entry layer for the node through a probabilistic tiering mechanism governed by the parameter mL. Commencing fr

> HNSW graphs enable efficient approximate nearest neighbor (ANN) search through a multi-layered graph structure. This approach leverages the power of graph theory to navigate large datasets quickly and accurately by creating a hierarchical system where each level acts as a simplified overview of the one below it.

Building an HNSW involves three major steps: constructing the HNSW index, querying vectors, and performing vector searches.

### HNSW index [...] Hierarchical navigable small world (HNSW) is a powerful algorithm used in computer science and information retrieval systems to efficiently search large datasets. It addresses the challenge of finding the nearest neighbors of a given data point in a high-dimensional space by organizing the data in a vector database.

Before diving into HNSW, it's important to understand the foundational concept of a navigable small world graph, since it is the building block of HNSW.

Table of contents [...] Insertions and deletions play pivotal roles in maintaining the dynamic adaptability and robustness of the graph, particularly when dealing with high-dimensional datasets, given their memory consumption. Leveraging cosine similarity as a metric for measuring distances between nodes, the HNSW creates efficient insertions and deletions among top layer and next layer to find the optimal value, reinforcing its capability for dynamic and accurate nearest neighbor searches in high-dimensional datasets


## v119: source [2] Self-RAG — Grokipedia

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** It prepends retrieved documents to the input prompt without evaluating their relevance .

> G and Other Variants Self-RAG distinguishes itself from standard Retrieval-Augmented Generation (RAG) by incorporating adaptive retrieval mechanisms and self-reflection processes, allowing the model to dynamically decide whether to retrieve additional documents or critique generated content based on task needs, rather than always fetching a fixed number of passages indiscriminately. [1] In contrast, standard RAG prepends retrieved documents to the input prompt without evaluating their relevance or the generation's factual support, which can lead to inclusion of irrelevant information and higher hallucination rates. [1] Self-RAG's use of reflection tokens enables the model to flag unsupported

> incorporating adaptive retrieval mechanisms and self-reflection processes, allowing the model to dynamically decide whether to retrieve additional documents or critique generated content based on task needs, rather than always fetching a fixed number of passages indiscriminately.(#ref-1)](#ref-1) In contrast, standard RAG prepends retrieved documents to the input prompt without evaluating their relevance or the [...] and quality of retrieved documents before incorporating them into the response.(#ref-1)](#ref-1) Unlike standard RAG, which relies on static retrieval without ongoing evaluation, Self-RAG's adaptive nature makes it particularly effective for complex, open-ended queries where ini

> and its own generations without external models at inference time, focusing on factual accuracy by checking if claims are supported and coherence by ensuring relevance to the query. In practice, the LLM inserts these tokens offline during training preparation but predicts them dynamically during generation to guide improvements. [10] Self-RAG employs four main types of reflection prompts, each corresponding to a specialized token that prompts the LLM to evaluate distinct criteria. The "Retrieve" prompt determines if additional retrieval is needed, outputting "yes," "no," or "continue" based on the input and prior context. The "IS REL" prompt assesses relevance of retrieved passages with outp

>  include reflection tokens, resulting in significant improvements in factuality and verifiability across benchmarks like TriviaQA and Natural Questions. [1] [2] Key innovations in Self-RAG include the use of specialized tokens like Retrieve , Critique , and Generate to guide the model's behavior during inference, as well as a self-reflective process that allows the LLM to assess the relevance and quality of retrieved documents before incorporating them into the response. [1] Unlike standard RAG, which relies on static retrieval without ongoing evaluation, Self-RAG's adaptive nature makes it particularly effective for complex, open-ended queries where initial retrievals may be incomplete or i

>  used to augment prompts for more reliable outputs in applications requiring up-to-date or domain-specific knowledge. [6] Despite these advances, standard RAG suffers from key limitations, including static retrieval mechanisms that do not evaluate or adapt to the relevance of fetched documents, often resulting in hallucinations where the model generates plausible but factually incorrect information. [7] Additionally, irrelevant or noisy retrieved outputs can propagate errors into the generation step, reducing overall response quality in complex queries. [8] These issues highlight the need for more dynamic evaluation processes in retrieval-augmented systems. Prior to 2023, RAG found prominent

>  prompt determines if additional retrieval is needed, outputting "yes," "no," or "continue" based on the input and prior context. The "IS REL" prompt assesses relevance of retrieved passages with outputs like "relevant" or "irrelevant." The "IS SUP" prompt evaluates evidential support for generated claims, yielding "fully supported," "partially supported," or "no support." Finally, the "IS USE" prompt rates overall utility on a 1-5 scale. Examples include prompting "Is this retrieval relevant?" for IS REL or "Does this support the claim?" for IS SUP, as demonstrated in experiments where the model critiques a passage on US state names as "[IS REL = relevant]" and a book genre description as "

> Self-RAG distinguishes itself from standard Retrieval-Augmented Generation (RAG) by incorporating adaptive retrieval mechanisms and self-reflection processes, allowing the model to dynamically decide whether to retrieve additional documents or critique generated content based on task needs, rather than always fetching a fixed number of passages indiscriminately.(#ref-1)](#ref-1) In contrast, standard RAG prepends retrieved documents to the input prompt without evaluating their relevance or the [...] and quality of retrieved documents before incorporating them into the response.(#ref-1)](#ref-1) Unlike standard RAG, which relies on static retrieval without ongoing evaluation, Self-RAG's adaptive nature makes it particularly effective for complex, open-ended queries where initial retrievals may be incomplete or inaccurate.(#ref-1)](#ref-1)(#ref-2)](#ref-2) Experimental results from the original paper demonstrate that Self-RAG outperforms baselines in generating faithful and informative [...] its offline critic training allows parallel processing of passages during inference, minimizing latency while maintaining high adaptability for tasks requiring precise fact-checking.(#ref-1)](#ref-1) These differences position Self-RAG as particularly effective for reducing hallucinations in long-form generation, where standard RAG and variants like CRAG may still propagate retrieval errors without integrated reflection.(#ref-18)](#ref-18)


## v120: source [8] LLM Quantization Explained: GPTQ, AWQ, GGUF, and INT4/INT8 | Become a x10 Machine Learning Engineer

**Question (gptq-awq):** How do the GPTQ and AWQ quantization methods for LLM weights differ?

**Sentence:** Hessian-Guided Compensation: For each layer, GPTQ quantizes weights sequentially, often column by column .

> ally important. The ones multiplied by large activations matter most. AWQ scales those salient channels before quantizing so they keep more precision. It tends to match or beat GPTQ on instruction-tuned models and is friendlier to hardware because it avoids reordering tricks.

 Bits: 4
 Best for: chat and instruction models served on GPUs; often the best quality-per-bit on modern stacks

### GGUF (llama.cpp) [...] ### GPTQ

GPTQ quantizes weights one column at a time, using approximate second-order (Hessian) information to compensate the remaining weights for the error introduced so far. The result: strong 4-bit accuracy with a one-time calibration pass. It's the default for many GPU-served 

> ization during training so the model learns weights that survive it. More accurate at very low bit-widths, but you need the training pipeline and compute. Reserved for teams shipping a model to millions of devices where every accuracy point matters. The Methods That Actually Matter GPTQ GPTQ quantizes weights one column at a time, using approximate second-order (Hessian) information to compensate the remaining weights for the error introduced so far. The result: strong 4-bit accuracy with a one-time calibration pass. It's the default for many GPU-served open models and is well supported across serving stacks. Bits : usually 4 (3-bit possible, accuracy drops) Best for : GPU inference where yo

> ore bits to the parts of the network that need them. GPTQ vs AWQ: which is better? Both are 4-bit post-training methods for GPU inference. GPTQ quantizes column by column using second-order information to compensate errors. AWQ protects the weights multiplied by large activations. AWQ tends to match or beat GPTQ on instruction-tuned and chat models; GPTQ has very broad tooling support. Measure both on your own task. Which INT4 quantization method preserves the most model accuracy? Among common post-training methods, AWQ and GPTQ with group-wise quantization (group size 32–128) preserve accuracy best at 4-bit, typically within 0–2% of FP16 on benchmarks. Quantization-aware training preserves 

> rately — plan for both at long context. Next, pair this with How Much GPU Memory Do You Need to Serve an LLM? and our LLM Inference Cost Optimization playbook . Frequently Asked Questions What is the difference between Q4, Q5 and Q8 in GGUF? The number is roughly the bits per weight. Q8_0 is close to the original FP16 quality at about half the size. Q5_K_M is a middle ground. Q4_K_M is the most popular quality and size sweet spot for local inference. The _K variants use mixed precision, giving more bits to the parts of the network that need them. GPTQ vs AWQ: which is better? Both are 4-bit post-training methods for GPU inference. GPTQ quantizes column by column using second-order informatio

> LLM Quantization Explained: GPTQ vs AWQ vs GGUF, Q4 vs Q8, INT4 vs INT8 | Machine Learning at Scale Why Quantization Matters A 70B-parameter model in FP16 needs about 140 GB just to hold its weights — more than a single 80 GB GPU can fit. Quantization shrinks those weights from 16 bits to 8, 4, or even fewer bits per parameter, so the same model fits on smaller, cheaper hardware and streams fewer bytes from memory on every token. Because LLM decoding is memory-bandwidth bound (see our post on KV cache optimization ), reading half or a quarter as many bytes per weight directly speeds up generation. Quantization is the single highest-leverage lever for cutting inference cost after batching. Th

> erves accuracy at the cost of a little more metadata. Almost all modern 4-bit methods use group-wise quantization with group sizes of 32–128. The Two Families Post-Training Quantization (PTQ) You take an already-trained model and quantize it directly, using a small calibration set (a few hundred samples) to pick good scales. No gradient updates, minutes to hours of work. GPTQ, AWQ, and GGUF all live here. This is what 95% of practitioners use. Quantization-Aware Training (QAT) You simulate quantization during training so the model learns weights that survive it. More accurate at very low bit-widths, but you need the training pipeline and compute. Reserved for teams shipping a model to millio

> AWQ's insight: not all weights are equally important. The ones multiplied by large activations matter most. AWQ scales those salient channels before quantizing so they keep more precision. It tends to match or beat GPTQ on instruction-tuned models and is friendlier to hardware because it avoids reordering tricks.

 Bits: 4
 Best for: chat and instruction models served on GPUs; often the best quality-per-bit on modern stacks

### GGUF (llama.cpp) [...] ### GPTQ

GPTQ quantizes weights one column at a time, using approximate second-order (Hessian) information to compensate the remaining weights for the error introduced so far. The result: strong 4-bit accuracy with a one-time calibration pass. It's the default for many GPU-served open models and is well supported across serving stacks. [...] ## Key Takeaways

1. Quantization is the biggest single win for inference cost after batching.
2. GPTQ and AWQ dominate GPU serving; GGUF owns local/CPU; bitsandbytes owns fine-tuning.
3. 4-bit is the practical default; INT8 when you can't afford any quality risk.
4. Bigger-model-lower-bits usually beats smaller-model-higher-bits at the same memory budget.
5. Weights and KV cache are quantized separately — plan for both at long context.


## v121: source [26] Grasp

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** Performance Aggregation: A performance metric (e.g., accuracy, precision, recall, mean squared error) is computed for each of the K iterations , , , .

>  it preserves class proportions in each fold. K-fold CV is a tool for hyperparameter tuning and model selection performed on the training set, not a replacement for a final, held-out test set. We now have a robust method for estimating how well our models perform. However, an estimate is only as good as the metric used. So far, we've vaguely referred to "performance," but what does that actually mean for a classification problem? Is accuracy always the right metric? What if false positives are more costly than false negatives? In our next lesson, we will begin to answer these questions by diving into the confusion matrix and deriving the fundamental metrics of accuracy, precision, and recall

> ore costly than false negatives? In our next lesson, we will begin to answer these questions by diving into the confusion matrix and deriving the fundamental metrics of accuracy, precision, and recall from it.

Show more

By averaging the results over _k_ folds, we obtain an estimate of the model's performance that is less sensitive to the specific composition of any single validation set. This results in a performance estimate with lower variance than what you would get from a single train/validation split. [...] Skip to main content

 solves the problems of data inefficiency and high-variance estimates by systematically using every part of the data for both training and validation. The pro

> trained in each fold leads to the average of their performances having a high variance. Computational Cost: Extremely high, as the model must be trained N times. A small k (e.g., k = 2 or 3): Bias of the estimate: Higher. The model is trained on a smaller fraction of the data (e.g., 50% for k=2), resulting in a more pessimistically biased estimate of generalization performance. Variance of the estimate: Lower. The training sets are less overlapping, meaning the trained models are more independent, and their averaged performance is more stable. Computational Cost: Low. The common practice of choosing k=5 or k=10 is an empirical sweet spot that has been found to provide a good balance in this 

> uch more robust and data-efficient method for estimating a model's generalization performance. We will delve into the mechanics of this procedure, analyze its properties through the lens of the bias-variance tradeoff, and understand how to integrate it into a rigorous model selection workflow. The Instability of a Single Split The core weakness of the simple train/validation split is that the resulting performance metric can be unreliable. If we happen to get an "easy" or "hard" validation set by chance, our estimate of the model's performance will be overly optimistic or pessimistic. Furthermore, by holding out a chunk of data, we are training our model on a smaller dataset than we have ava

> he entire training dataset is randomly shuffled and partitioned into k equal-sized subsets, called "folds". Common choices for k are 5 or 10. Iterate: The process iterates k times. In each iteration i : Fold i is held out as the validation set. The remaining k-1 folds are combined and used as the training set. The model is trained on this training set and evaluated on the validation set (fold i ). The performance score for that fold is recorded. Aggregate: After k iterations, we have k performance scores. The final cross-validation performance is the average of these k scores. This process ensures that every single data point is used in a validation set exactly once, and is used for training

> ce scores. The final cross-validation performance is the average of these k scores. This process ensures that every single data point is used in a validation set exactly once, and is used for training k-1 times. This diagram illustrates the 5-fold cross-validation process. The training data is split into 5 folds. In each of the 5 splits (iterations), a different fold is used for validation (blue) while the remaining four are used for training (grey). The final performance is an average of the results from these 5 evaluations. Let's ground this visual intuition with a more formal description. The following lecture notes from Sebastian Raschka provide a concise and clear explanation of the cor

> Show more

By averaging the results over _k_ folds, we obtain an estimate of the model's performance that is less sensitive to the specific composition of any single validation set. This results in a performance estimate with lower variance than what you would get from a single train/validation split. [...] Skip to main content

 solves the problems of data inefficiency and high-variance estimates by systematically using every part of the data for both training and validation. The procedure is as follows:

1.   Partition: The entire training dataset is randomly shuffled and partitioned into _k_ equal-sized subsets, called "folds". Common choices for _k_ are 5 or 10.
2.   Iterate: The process iterates _k_ times. In each iteration _i_: 
       Fold _i_ is held out as the validation set. [...] The remaining _k-1_ folds are combined and used as the training set.

       The model is trained on this training set and evaluated on the validation set (fold _i_). The performance score for that fold is recorded.

3.   Aggregate: After _k_ iterations, we have _k_ performance scores. The final cross-validation performance is the average of these _k_ scores.


## v122: source [1] pandas - Python Data Analysis Library

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Furthermore, it allows for better interoperability with other dataframe libraries that are based on Arrow .

> tter interoperability with other dataframe libraries based on Arrow. Motivation # While all the functionality described in the previous paragraph is currently optional, PyArrow has significant integration into many areas of pandas. With our roadmap noting that pandas strives for better Apache Arrow interoperability [^1] and many projects [^2], within or beyond the Python ecosystem, adopting or interacting with the Arrow format, making PyArrow a required dependency provides an additional signal of confidence in the Arrow ecosystem (as well as improving interoperability with it). Immediate User Benefit 1: pyarrow strings # Currently, when users pass string data into pandas constructors without

> s within the ExtensionArray interface Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types. As of pandas 2.0, one can feasibly utilize PyArrow as an alternative data representation to NumPy with advantages such as: Consistent NA support for all data types; Broader support of data types such as decimal , date and nested types; Better interoperability with other dataframe libraries based on Arrow. Motivation # While all the functionality described in the previous paragraph is currently optional, PyArrow has significant integra

> ternative data representation to NumPy with advantages such as:

1. Consistent `NA` support for all data types;
2. Broader support of data types such as `decimal`, `date` and nested types;
3. Better interoperability with other dataframe libraries based on Arrow.

## Motivation # [...] Avoiding runtime checking if PyArrow is available to perform PyArrow object inference during constructor or indexing operations
 NumPy object dtype will be avoided as much as possible. This means that every dtype that has a PyArrow equivalent is inferred automatically as such. This includes:
 decimal
 binary
 nested types (list or dict data)
 strings
 time
 date

#### Developer benefits #
...
pandas - Python Da

> : 0 { 'a' : 1 , 'b' : 2 } 1 { 'a' : 2 , 'b' : 99 } dtype : object If pyarrow were required, this could have been auto-inferred to be pyarrow.struct , which again would come with memory and performance improvements. Immediate User Benefit 3: Interoperability # Other Arrow-backed dataframe libraries are growing in popularity. Having the same memory representation would improve interoperability with them, as operations such as: import pandas as pd import polars as pl df = pd . DataFrame ( { "a" : [ "one" , "two" ], "b" : [{ "name" : "Billy" , "age" : 3 }, { "name" : "Bob" , "age" : 4 }], } ) pl . from_pandas ( df ) could be zero-copy. Users making use of multiple dataframe libraries would more 

> r example when supporting a newly released Python version, pandas will also need to be mindful of PyArrow's wheel support for that Python version before releasing a new pandas version. F.A.Q. # Q: Why can't pandas just use numpy string and numpy void datatypes instead of pyarrow string and pyarrow struct? A : NumPy strings aren't yet available, whereas pyarrow strings are. NumPy void datatype would be different to pyarrow struct, not bringing the same interoperabitlity benefit with other arrow-based dataframe libraries. Q: Are all pyarrow dtypes ready? Isn't it too soon to make them the default? A : They will likely be ready by 3.0 - however, we're not making them the default (yet). For exam

> ased dataframe libraries. Q: Are all pyarrow dtypes ready? Isn't it too soon to make them the default? A : They will likely be ready by 3.0 - however, we're not making them the default (yet). For example, pd.Series([1, 2, 3]) will continue to be auto-inferred to be np.int64 . We will only change the default for dtypes which currently have no numpy -backed equivalent and which are stored as object dtype, such as strings and nested datatypes. PDEP-10 History # 17 April 2023: Initial version 8 May 2023: Changed proposal to make pyarrow required in pandas 3.0 instead of 2.1 [^1] https://pandas.pydata.org/docs/development/roadmap.html#apache-arrow-interoperability [^2] https://arrow.apache.org/po

> Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types. [...] As of pandas 2.0, one can feasibly utilize PyArrow as an alternative data representation to NumPy with advantages such as:

1. Consistent `NA` support for all data types;
2. Broader support of data types such as `decimal`, `date` and nested types;
3. Better interoperabi


## v123: source [7] Python Data Processing 2026: Deep Dive into Pandas, Polars, and DuckDB - DEV Community

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Pandas 2.0 introduced a foundational change in the library's architecture through its deeper integration with Apache Arrow .

> byte-scale datasets. Historically, Pandas, built on NumPy, has been a workhorse, but its architecture had inherent limitations when it came to memory representation and multi-threaded operations. This is precisely where recent developments have converged, offering us new avenues for optimization and speed. Pandas 2.x and Beyond: Performance-Centric CSV Ingestion Pandas 2.0, released in April 2023, marked a pivotal shift in the library's architecture, primarily through its deeper integration with Apache Arrow. This isn't just an incremental update; it's a foundational change that impacts how we ingest and manage data, especially from CSVs. The key here is leveraging Apache Arrow's columnar me

> ew avenues for optimization and speed. Pandas 2.x and Beyond: Performance-Centric CSV Ingestion Pandas 2.0, released in April 2023, marked a pivotal shift in the library's architecture, primarily through its deeper integration with Apache Arrow. This isn't just an incremental update; it's a foundational change that impacts how we ingest and manage data, especially from CSVs. The key here is leveraging Apache Arrow's columnar me

4. Early Adoption of `dtype_backend='pyarrow'`: While powerful, the Pandas team initially recommended caution when globally opting into `dtype_backend='pyarrow'` until Pandas 2.1+, as not all APIs were fully optimized. By early 2026, this integration is significantly

>  Apache Arrow. This isn't just an incremental update; it's a foundational change that impacts how we ingest and manage data, especially from CSVs. The key here is leveraging Apache Arrow's columnar memory format. When you're dealing with large CSVs, the bottleneck often isn't just parsing the text, but how that parsed data is then stored in memory and subsequently converted to Pandas' internal NumPy-backed arrays. Arrow-backed DataFrames significantly reduce this overhead. Let me walk you through how to harness these improvements. The pd.read_csv function now exposes two critical parameters for Arrow integration: engine and dtype_backend . Deep Dive: engine='pyarrow' and dtype_backend='pyarr

> ver, the real game-changer is dtype_backend='pyarrow' . This parameter ensures that the DataFrame's internal data representation uses Apache Arrow's native types directly, bypassing the conversion to NumPy types. This not only offers further performance gains but dramatically reduces memory consumption, especially for string columns and columns with missing values, where Arrow's bit-packed booleans and variable-length strings are far more efficient. Expert Insight: Copy-on-Write for Efficiency Beyond I/O, Pandas 2.0
...
ts While openpyxl can modify, xlsxwriter truly shines when you're generating new, complex reports with extensive formatting and charts. Its API is geared towards writing effi

> ption. As an expert, it's vital to acknowledge what works flawlessly and where you might hit a snag. read_excel Performance for Gigabytes: While Pandas 2.x and PyArrow improve read_csv , read_excel performance for truly massiv
...
byte-scale datasets. Historically, Pandas, built on NumPy, has been a workhorse, but its architecture had inherent limitations when it came to memory representation and multi-threaded operations. This is precisely where recent developments have converged, offering us new avenues for optimization and speed. Pandas 2.x and Beyond: Performance-Centric CSV Ingestion Pandas 2.0, released in April 2023, marked a pivotal shift in the library's architecture, primarily thro

> pache Arrow. This isn't just an incremental update; it's a foundational change that impacts how we ingest and manage data, especially from CSVs. The key here is leveraging Apache Arrow's columnar me

4. Early Adoption of `dtype_backend='pyarrow'`: While powerful, the Pandas team initially recommended caution when globally opting into `dtype_backend='pyarrow'` until Pandas 2.1+, as not all APIs were fully optimized. By early 2026, this integration is significantly more mature, but it's still wise to test your specific workflows. [...] You'll observe that `engine='pyarrow'` alone provides a speed boost for parsing. However, the real game-changer is `dtype_backend='pyarrow'`. This parameter ens


## v124: source [1] What’s new in Python 3.15

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** PEP 799 introduces a dedicated profiling package for organizing Python profiling tools .

> e a feature has been fully implemented. See Porting to Python 3.15 for guidance on upgrading from earlier versions of Python. Interpreter improvements: PEP 661 : Add sentinel built-in type PEP 686 : Python now uses UTF-8 as the default encoding PEP 798 : Unpacking in comprehensions PEP 810 : Explicit lazy imports for faster startup times PEP 814 : Add frozendict built-in type PEP 829 : Package startup configuration files The experimental JIT compiler has been significantly upgraded Improved error messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profil

> r messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing features: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

> al sampling profiler, more color in command-line output, as well as the usual deprecations and removals, and improvements in user-friendliness and correctness. This article doesn’t attempt to provide a complete specification of all new features, but instead gives a
...
r messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing features: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to cre

> ns module for creating unique sentinel values with a concise representation. Sentinel objects preserve identity when copied, support use in type expressions with the | operator, and can be pickled when they are importable by module and name. (Contributed by Jelle Zijlstra in gh-148829 ; PEP 661 written by Tal Einat.) See also PEP 661 for further details. PEP 799 : A dedicated profiling package ¶ A new profiling module has been added to organize Python’s built-in profiling tools under a single, coherent namespace. This module contains: profiling.tracing : deterministic function-call tracing (relocated from cProfile ). profiling.sampling : a new statistical sampling profiler (named Tachyon). T

>  store has removed trust. (Contributed by Christian Heimes in gh-160040 for CVE 2026-115557 .) Table of Contents What’s new in Python 3.15 Summary – Release highlights New features PEP 810 : Explicit lazy imports PEP 814 : Add frozendict built-in type PEP 661 : Add sentinel built-in type PEP 799 : A dedicated profiling package Tachyon: High-frequency statistical sampling profiler PEP 831 : Frame pointers enabled by default PEP 798 : Unpacking in comprehensions PEP 829 : Package startup configuration files PEP 803 : Stable ABI for free-threaded builds PEP 788 : Protecting the C API from interpreter finalization Improved error messages Other language changes Default interactive shell New modul

> oherent namespace. This module contains: profiling.tracing : deterministic function-call tracing (relocated from cProfile ). profiling.sampling : a new statistical sampling profiler (named Tachyon). The cProfile module remains as an alias for backwards compatibility. The profile module is deprecated and will be removed in Python 3.17. (Contributed by Pablo Galindo and László Kiss Kollár in gh-138122 .) See also PEP 799 for further details. Tachyon: High-frequency statistical sampling profiler ¶ A new statistical sampling profiler (Tachyon) has been added as profiling.sampling . This profiler enables low-overhead performance analysis of running Python processes without requiring code modifica

> The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling package with Tachyon, ...
...
What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hu


## v125: source [10] Do we need RL for RLHF? - by Nathan Lambert

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** PPO is known to be sensitive to hyperparameter tuning .

> line preference dataset. In contrast, online RL methods like PPO sample new responses using the current language model, score the new responses with the trained reward model, and update the language model with the reward information on the new responses. Despite the challenges in hyperparameter optimization for PPO, we found that, with optimal hyperparameter settings, the online RL methods yielded comparably strong results. We ultimately selected a checkpoint from an APA run. Our preliminary experiment on DPO showed no significant improvements over the initial model Openchat 3.5. This is likely due to that Openchat 3.5 has already done Conditioned RL Fine-Tuning (C-RLFT) , a different format

> s that broke through are with DPO (combined with facts/lick of the UltraFeedback dataset and DPO’s implementation simplicity). One year out from ChatGPT, open models have just about caught up and DPO is part of it (without lying to yourself, like everyone did from about March through July when deluded posts about open-source ChatGPT flooded every media channel). While PPO has solid models, the true limits are not known due to how tricky it is to work with, although the dark corners of RLHF work like TRLX Megatron integrations , which have tons of details, may have hidden answers. To the extent that Tulu and Zephyr were breakthroughs, it was not due to tweaking the optimizer, it was due to da

>  create a strong initial model, and further improve the helpfulness and harmlessness with reward training and online RL. This paragraph is again a ton of interesting information, but it is not conclusive. We now know that DPO at least needs weird hyperparameters (e.g. low learning rates like 5e-7) and may need special data like UltraFeedback to work. I suspect the authors will continue these comparisons until the community feels strongly about them. Nvidia's work is another recent one that "shows" DPO is less performant than PPO. For the model SteerLM , they released the dataset HelpSteer which has some ablations (though the learning rate of 9e-6 is considered high compared to more successfu

> test Discussions Ready for more? Subscribe © 2026 Interconnects AI, LLC · Privacy ∙ Terms ∙ Collection notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.

> DPO is simpler in implementation, which directly updates the language model on the pre-collected offline preference dataset. In contrast, online RL methods like PPO sample new responses using the current language model, score the new responses with the trained reward model, and update the language model with the reward information on the new responses. Despite the challenges in hyperparameter optimization for PPO, we found that, with optimal hyperparameter settings, the online RL meth

>  language model with the reward information on the new responses. Despite the challenges in hyperparameter optimization for PPO, we found that, with optimal hyperparameter settings, the online RL methods [...] Evolving the methods for direct preference optimization instead of RL is very important, but the minor changes people are making right now are less important than data and experiments. In the future, they could be more important, of course.

Finally, when people complain about DPO not being RLHF, remind them that RLHF is further from traditional RL than DPO is from what we were doing in RLHF to begin with.

## The DPO debate in real-time [...] 3. Do direct optimization algorithms have 

> l and correct method for integrating human preferences into large language models (LLMs) has only burned brighter. It took the open community of academics and hackers longer than expected to get into the space of reinforcement learning from human feedback (RLHF) methods, but now the pace of adoption is just as fast as the instruction-tuning takeoff from earlier this summer. Broadly, the argument boils down to one question: Do we need the inner workings of reinforcement learning, with value functions, policy gradients, and all, to align language models with RLHF? There are many related questions that I avoid in this post, such as online vs. offline RL, on-policy vs. not, and other RL nuances 

> > DPO is simpler in implementation, which directly updates the language model on the pre-collected offline preference dataset. In contrast, online RL methods like PPO sample new responses using the current language model, score the new responses with the trained reward model, and update the language model with the reward information on the new responses. Despite the challenges in hyperparameter optimization for PPO, we found that, with optimal hyperparameter settings, the online RL methods [...] Evolving the methods for direct preference optimization instead of RL is very important, but the minor changes people are making right now are less important than data and experiments. In the future, they could be more important, of course.

Finally, when people complain about DPO not being RLHF, remind them that RLHF is further from traditional RL than DPO is from what we were doing in RLHF to begin with.

## The DPO debate in real-time [...] 3. Do direct optimization algorithms have an advantage in the synthetic preference data regime (where GPT4 labels the score/choice)? Humans, in most general chat and reasoning tasks) have ~70% agreement/accuracy whereas GPT4 has 80%. Is this lower accuracy a signal that the prompt is hard? Regardless, if DPO or RL methods perform better with synthetic data, that’ll be a huge advantage!


## v126: source [3] How to Set Up Kubernetes Horizontal Pod Autoscaler Based on CPU and Memory

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** It operates as a control loop, typically checking metrics every 15 seconds by default, to adjust the replica count of Deployments, StatefulSets, or other scalable workloads .

> on observed resource utilization. Instead of manually scaling workloads up or down, HPA watches CPU and memory metrics and reacts accordingly. This post walks through setting up HPA for both CPU and memory targets. How HPA Works HPA runs as a control loop that periodically queries the metrics API. It compares current utilization against the target you define, then calculates the desired replica count. flowchart LR A[Metrics Server] -->|Reports CPU/Memory| B[HPA Controller] B -->|Calculates desired replicas| C[Deployment] C -->|Scales pods| D[Pod 1] C -->|Scales pods| E[Pod 2] C -->|Scales pods| F[Pod N] B -->|Checks every 15s| A The formula HPA uses is: desiredReplicas = ceil(currentReplicas

>  HPA can read CPU and memory metrics, you need the Metrics Server installed in your cluster. [...] ## How HPA Works

HPA runs as a control loop that periodically queries the metrics API. It compares current utilization against the target you define, then calculates the desired replica count.

```
flowchart LR A[Metrics Server] -->|Reports CPU/Memory| B[HPA Controller] B -->|Calculates desired replicas| C[Deployment] C -->|Scales pods| D[Pod 1] C -->|Scales pods| E[Pod 2] C -->|Scales pods| F[Pod N] B -->|Checks every 15s| A
```

The formula HPA uses is: [...] You can specify multiple metrics. HPA evaluates each metric independently and picks the one that results in the highest replica count.

> icies: - type: Percent value: 25 # Scale down by at most 25% at a time periodSeconds: 120 # Apply the HPA kubectl apply -f hpa-cpu-memory.yaml # Watch HPA status and current metrics kubectl get hpa web-app-hpa --watch How Scaling Decisions Flow flowchart TD A[HPA Controller Loop] --> B{Check CPU metric} B --> C[CPU says: need 4 replicas] A --> D{Check Memory metric} D --> E[Memory says: need 6 replicas] C --> F{Pick maximum} E --> F F --> G[Desired replicas = 6] G --> H{Apply behavior policies} H --> I[Scale to 6 replicas] Step 4: Test the Autoscaler Generate request traffic and watch how the HPA reports current metrics. A static nginx deployment might not consume enough CPU or memory to tri

> licas = ceil(currentReplicas  (currentMetricValue / desiredMetricValue))
```

If you have 2 replicas running at 80% CPU and your target is 50%, HPA calculates `ceil(2  (80/50))` = 4 replicas.

## Prerequisites

Before HPA can read CPU and memory metrics, you need the Metrics Server installed in your cluster. [...] ## How HPA Works

HPA runs as a control loop that periodically queries the metrics API. It compares current utilization against the target you define, then calculates the desired replica count.

```
flowchart LR A[Metrics Server] -->|Reports CPU/Memory| B[HPA Controller] B -->|Calculates desired replicas| C[Deployment] C -->|Scales pods| D[Pod 1] C -->|Scales pods| E[Pod 2] C -->|S

> How to Set Up Kubernetes Horizontal Pod Autoscaler Based on CPU and Memory Skip to main content How to Set Up Kubernetes Horizontal Pod Autoscaler Based on CPU and Memory Step-by-step guide to configuring Kubernetes HPA for automatic scaling based on CPU and memory utilization metrics. By @nawazdhandala • Feb 20, 2026 • Reading time Kubernetes HPA Autoscaling CPU Memory On this page Kubernetes Horizontal Pod Autoscaler (HPA) automatically adjusts the number of pod replicas in a deployment based on observed resource utilization. Instead of manually scaling workloads up or down, HPA watches CPU and memory metrics and reacts accordingly. This post walks through setting up HPA for both CPU and m

> ed replicas| C[Deployment] C -->|Scales pods| D[Pod 1] C -->|Scales pods| E[Pod 2] C -->|Scales pods| F[Pod N] B -->|Checks every 15s| A The formula HPA uses is: desiredReplicas = ceil(currentReplicas * (currentMetricValue / desiredMetricValue)) If you have 2 replicas running at 80% CPU and your target is 50%, HPA calculates ceil(2 * (80/50)) = 4 replicas. Prerequisites Before HPA can read CPU and memory metrics, you need the Metrics Server installed in your cluster. # Install Metrics Server in your cluster kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml # Verify it is running kubectl get deployment metrics-server -n kube-system # C

> ```
desiredReplicas = ceil(currentReplicas  (currentMetricValue / desiredMetricValue))
```

If you have 2 replicas running at 80% CPU and your target is 50%, HPA calculates `ceil(2  (80/50))` = 4 replicas.

## Prerequisites

Before HPA can read CPU and memory metrics, you need the Metrics Server installed in your cluster. [...] ## How HPA Works

HPA runs as a control loop that periodically queries the metrics API. It compares current utilization against the target you define, then calculates the desired replica count.

```
flowchart LR A[Metrics Server] -->|Reports CPU/Memory| B[HPA Controller] B -->|Calculates desired replicas| C[Deployment] C -->|Scales pods| D[Pod 1] C -->|Scales pods| E[Pod 2] C -->|Scales pods| F[Pod N] B -->|Checks every 15s| A
```

The formula HPA uses is: [...] You can specify multiple metrics. HPA evaluates each metric independently and picks the one that results in the highest replica count.


## v127: source [1] AWS Well-Architected Framework: 6 Pillars Explained

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Covers: The Sustainability pillar focuses on using fewer resources to accomplish the same work, minimizing the environmental impact of cloud workloads .

> zation

Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. [...] | Sustainability | Minimize environmental impact | Are we using only the resources we need? | [...] ### 6. Sustainability

Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data.

## Conclusion

The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review.

## FAQ

### How many pillars are in the

> tually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. [...] | Sustainability | Minimize environmental impact | Are we using only the resources we need? | [...] ### 6. Sustainability

Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data.

## Conclusion

The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review.

## FAQ

### How many pillars are in the AWS Well-Architected Framework?

> e Can we run and change it safely? Security Least privilege, encryption, MFA Is the data and access protected? Reliability Recover from failure, Multi-AZ, backups Does it keep working when something breaks? Performance Efficiency Right-size, scale, cache, edge Is it fast at any load? Cost Optimization Pay only for what you use Are we wasting money? Sustainability Minimize environmental impact Are we using only the resources we need? Each pillar in simple words 1. Operational Excellence Automate deployments, monitor everything, and learn from every failure. Example: deploy with CloudFormation or a CI/CD pipeline, and watch metrics in CloudWatch. 2. Security Give every user and service only th

> Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users. 5. Cost Optimization Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. 6. Sustainability Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data. Conclusion The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How

> le checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review. FAQ How many pillars are in the AWS Well-Architected Framework? Six: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability. Which pillar was added last? Sustainability, added in 2021. Is the Well-Architected Tool free? Yes. You pay only for the AWS resources you run, not for the review tool. Which pillar matters most? All six work together, but most teams start with Security and Reliability. Facebook Twitter LinkedIn Pinterest Muhammad Haris Muhamma

> AWS Well-Architected Framework: 6 Pillars Explained Skip to content What is the AWS Well-Architected Framework? Muhammad Haris Posted on October 25, 2026 The AWS Well-Architected Framework is a set of best practices for building cloud systems that are secure, reliable, fast and cost-effective. It is organized into 6 pillars . Each pillar is one question to ask about your setup. The 6 pillars at a glance Pillar Core idea Question it answers Operational Excellence Run and monitor, automate, improve Can we run and change it safely? Security Least privilege, encryption, MFA Is the data and access protected? Reliability Recover from failure, Multi-AZ, backups Does it keep working when something b

> ### 3. Reliability

Design so one failure does not take the whole system down. Example: run across multiple Availability Zones and take automatic backups.

### 4. Performance Efficiency

Use the right resource size and scale with demand. Example: Auto Scaling for EC2, ElastiCache for caching, CloudFront for global users.

### 5. Cost Optimization

Pay only for what you actually use, and turn off what you don’t. Example: right-size instances, use Savings Plans, and track spend in Cost Explorer. [...] | Sustainability | Minimize environmental impact | Are we using only the resources we need? | [...] ### 6. Sustainability

Use fewer resources to do the same work. Example: choose efficient Graviton instances, use serverless where it fits, and delete unused data.

## Conclusion

The 6 pillars are a simple checklist for any AWS workload. Review your setup against each one, fix the weakest pillar first, and repeat. AWS also offers a free Well-Architected Tool in the console to run this review.

## FAQ

### How many pillars are in the AWS Well-Architected Framework?


## v128: source [8] Comparison between SHAP (Shapley Additive Explanation) and LIME (Local Interpretable Model-Agnostic Explanations)

**Question (shap):** How do SHAP values explain a machine learning model's predictions?

**Sentence:** The shapley efficiency property states that the difference between the prediction and the average prediction is fairly distributed among the features values of the instance .

> hristoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the shapley efficiency property. This property sets the Shapley value apart from other methods like LIME. LIME does not guarantee to perfectly distribute the effects. It might make the Shapley value the only method to deliver a full explanation Reading this, I get a sense that SHAP is not a local but a glocal explanation of the data point. I could be wrong here and need some insight into what this above quote means. To summarize my ask: LIME produces Local explanations. How are SHAP's explanations 

> e theory ' is. Since SHAP was developed after LIME, I assume it fills on some gaps which LIME fails to address. What are those? Christoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the
...
hristoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the shapley efficiency property. This property sets the Shapley value apart from other methods like LIME. LIME does not guarantee to perfectly distribute the effects. It

> cott Lundberg , the brains behind SHAP: SHAP values come with the black box local estimation advantages of LIME, but also come with theoretical guarantees about consistency and local accuracy from game theory (attributes from other methods we unified) I am having some trouble understanding what this ' theoretical guarantees about consistency and local accuracy from game theory ' is. Since SHAP was developed after LIME, I assume it fills on some gaps which LIME fails to address. What are those? Christoph Molnar's book in a chapter on Shapley Estimation states: The difference between the prediction and the average prediction is fairly distributed among the features values of the instance - the

> tures values of the instance - the shapley efficiency property. This property sets the Shapley value apart from other methods like LIME. LIME does not guarantee to perfectly distribute the effects. It might make the Shapley value the only method to deliver a full explanation Reading this, I get a sense that SHAP is not a local but a glocal explanation of the data point. I could be wrong here and need some insight into what this above quote means. To summarize my ask: LIME produces Local explanations. How are SHAP's explanations 

...
...
alue and SHAP and their relationships very well. – Linmei Shang Mar 03 '20 at 15:14 1 Answers 1 21 LIME creates a surrogate model locally around the unit wh

> Comparison between SHAP (Shapley Additive Explanation) and LIME (Local Interpretable Model-Agnostic Explanations) - Cross Validated Comparison between SHAP (Shapley Additive Explanation) and LIME (Local Interpretable Model-Agnostic Explanations) Asked Dec 01 '18 at 09:20 Active Oct 11 '21 at 14:10 Viewed 1.5k times 40 I am reading up about two popular post hoc model interpretability techniques: LIME and SHAP I am having trouble understanding the key difference in these two techniques. To quote Scott Lundberg , the brains behind SHAP: SHAP values come with the black box local estimation advantages of LIME, but also come with theoretical guarantees about consistency and local accuracy from gam

> alue and SHAP and their relationships very well. – Linmei Shang Mar 03 '20 at 15:14 1 Answers 1 21 LIME creates a surrogate model locally around the unit whose prediction you wish to understand. Thus it is inherently local. Shapley values 'decompose' the final prediction into the contribution of each attribute - this is what some mean by 'consistent' (the values add up to the actual prediction of the true model, and this is not something you get with LIME). But to actually get the shapley values, some decision must be made about what to do/how to handle the values of the attributes 'left out', which is how the values are arrived at. In this decision, there is some choice which could change t


## v129: source [3] Python Documentation contents

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** Python 3.10 introduced parenthesized context managers, better error messages, and syntax errors, indentation errors, attribute errors, and name errors .

> r? About CPython bytecode changes New opcodes Replaced opcodes Changed/removed opcodes Deprecated Language/Builtins Modules Standard Library Pending Removal in Python 3.12 Removed Porting to Python 3.11 Build Changes C API Changes New Features Porting to Python 3.11 Deprecated Pending Removal in Python 3.12 Removed Notable changes in 3.11.4 tarfile Notable changes in 3.11.5 OpenSSL What’s New In Python 3.10 Summary – Release highlights New Features Parenthesized context managers Better error messages SyntaxErrors IndentationErrors AttributeErrors NameErrors PEP 626: Precise line numbers for debugging and other tools PEP 634: Structural Pattern Matching Syntax and operations Declarative appro

> ng Removal in Python 3.12 Removed Porting to Python 3.11 Build Changes C API Changes New Features Porting to Python 3.11 Deprecated Pending Removal in Python 3.12 Removed Notable changes in 3.11.4 tarfile Notable changes in 3.11.5 OpenSSL What’s New In Python 3.10 Summary – Release highlights New Features Parenthesized context managers Better error messages SyntaxErrors IndentationErrors AttributeErrors NameErrors PEP 626: Precise line numbers for debugging and other tools PEP 634: Structural Pattern Matching Syntax and operations Declarative appro


...
s os.path pathlib platform pprint py_compile pyclbr shelve statistics site socket ssl sqlite3 sys _thread threading traceback types typing 

> ges SyntaxErrors IndentationErrors AttributeErrors NameErrors PEP 626: Precise line numbers for debugging and other tools PEP 634: Structural Pattern Matching Syntax and operations Declarative appro


...
s os.path pathlib platform pprint py_compile pyclbr shelve statistics site socket ssl sqlite3 sys _thread threading traceback types typing unittest urllib.parse xml zipimport Optimizations Deprecated Removed Porting to Python 3.10 Changes in the Python syntax Changes in the Python API Changes in the C API CPython bytecode changes Build Changes C API Changes PEP 652: Maintaining the Stable ABI New Features Porting to Python 3.10 Deprecated Removed Notable security feature in 3.10.7 Notable s

> sages SyntaxErrors IndentationErrors AttributeErrors NameErrors PEP 626: Precise line numbers for debugging and other tools PEP 634: Structural Pattern Matching Syntax and operations Declarative approach Simple pattern: match to a literal Behavior without the wildcard Patterns with a literal and variable Patterns and classes Patterns with positional parameters Nested patterns Complex patterns and the wildcard Guard Other Key Features Optional EncodingWarning and encoding="locale" option New Features Related to Type Hints PEP 604: New Type Union Operator PEP 612: Parameter Specification Variables PEP 613: TypeAlias PEP 647: User-Defined Type Guards Other Language Changes New Modules Improved 

>  7.1. Fancier output formatting 7.1.1. Formatted string literals 7.1.2. The string format() method 7.1.3. Manual string formatting 7.1.4. Old string formatting 7.2. Reading and writing files 7.2.1. Methods of file objects 7.2.2. Saving structured data with json 8. Errors and Exceptions 8.1. Syntax Errors 8.2. Exceptions 8.3. Handling Exceptions 8.4. Raising Exceptions 8.5. Exception Chaining 8.6. User-defined Exceptions 8.7. Defining Clean-up Actions 8.8. Predefined Clean-up Actions 8.9. Raising and Handling Multiple Unrelated Exceptions 8.10. Enriching Exceptions with Notes 9. Classes 9.1. A Word About Names and Objects 9.2. Python Scopes and Namespaces 9.2.1. Scopes and Namespaces Example 

>  for annotated code Implications for readers of __annotations__ Related changes from __future__ import annotations Changes in the C API Notable changes in 3.14.5 gc What’s New In Python 3.13 Summary – Release Highlights New Features A better interactive interpreter Improved error messages Free-threaded CPython An experimental just-in-time (JIT) compiler Defined mutation semantics for locals() Support for mobile platforms Other Language Changes New Modules Improved Modules argparse array ast asyncio base64 compileall concurrent.futures configparser copy ctypes dbm dis doctest email enum fractions glob importlib io ipaddress itertools marshal math mimetypes mmap multiprocessing os os.path path


## v130: source [9] GGUF Quantization Guide (2026): Q4_K_M Saves 72% VRAM — Q4 vs Q5 vs Q8 | Will It Run AI Blog

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It provides a strong balance of quality and size, making it a "sweet spot" for those who want near-`Q6_K` quality with better memory efficiency .

> M | 0.44 | 3.1 GB | 6.2 GB | 30.8 GB | Noticeable loss | [...] The right quant level is primarily a function of VRAM budget:

 Q8\_0 / Q6\_K: Use when you have the VRAM. Near-lossless quality.
 Q5\_K\_M: The sweet spot. Recommended default for constrained hardware.
 Q4\_K\_M: The mainstream choice. Good for most tasks, acceptable quality.
 Q3\_K\_M: Last resort. Noticeable degradation.
 Q2\_K: Emergency only. Significant quality loss. [...] Quality is good — slightly more loss than Q6\_K but still strong for most tasks. Q5\_K\_M is the sweet spot for users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

##

> sless quality.
 Q5\_K\_M: The sweet spot. Recommended default for constrained hardware.
 Q4\_K\_M: The mainstream choice. Good for most tasks, acceptable quality.
 Q3\_K\_M: Last resort. Noticeable degradation.
 Q2\_K: Emergency only. Significant quality loss. [...] Quality is good — slightly more loss than Q6\_K but still strong for most tasks. Q5\_K\_M is the sweet spot for users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

### Q4\_K\_M (4-bit K-quant, medium)

The most popular quant level. At ~0.56 bytes per parameter, Q4\_K\_M is 72% smaller than F16. A 7B model fits in ~3.9GB, a 70B model in ~39GB.

> s; otherwise a change in model, template or sampling can be mistaken for a quantization effect. Q6_K versus Q8_0 Both are useful candidates when there is more memory headroom. Q8_0 has a larger artifact and can stay closer to the reference weights, but it is still quantized. “Effectively lossless” is not a guarantee of identical output. Consider the extra memory's alternative uses: longer context, another concurrent request or leaving room for other applications. A quant that consumes nearly all available memory can be less practical even if its weight approximation is better. How to compare quality on your own task Keep the model revision, chat template, prompt, context and sampling setting

> an that the entire running workload uses 72% less VRAM . Quick answer: which quant should you compare? Situation A useful comparison What decides it You are trying a model for the first time Q4_K_M against Q5_K_M Can both fit with your context and runtime? Q4_K_M almost fits Q4_K_S, a smaller model or a shorter context Which component actually exceeds the budget? You have spare memory Q5_K_M, Q6_K or Q8_0 Does the quality gain matter on your prompts? The task needs long context A smaller weight file with enough cache headroom Complete workload fit, not weight quality alone You need exact reproducibility Record the exact artifact and settings The quant name alone does not identify the file Fo

> file with enough cache headroom Complete workload fit, not weight quality alone You need exact reproducibility Record the exact artifact and settings The quant name alone does not identify the file For the short concept explanation, start with LLM quantization . For a full memory budget, use how much VRAM an LLM needs . What quantization changes A model contains numerical weights. Quantization stores those weights using a lower-precision representation, often with block scales and mixed tensor types. The downloaded artifact becomes smaller; the reconstructed values are approximate. That approximation can change output. The size of the effect depends on the model, quantization method, calibra

> g precision on selected tensors than Q4_K_S. This can improve quality, but the exact affected tensors and size difference are implementation- and model-dependent. Use Q4_K_M as the first comparison when both fit. If the M artifact crosses your memory boundary, inspect whether S actually saves enough for the intended context. Saving a few hundred megabytes is not useful if the missing cache budget is several gigabytes. Do not claim that the medium preset always makes attention high-precision and feed-forward layers low-precision: a preset's tensor choices are more specific than that summary. Q4_K_M versus Q5_K_M Q5_K_M generally retains more weight precision at a larger size. In the illustrat

> | Quant | Bytes/Param | 7B Model | 14B Model | 70B Model | Quality |
 ---  ---  --- |
| F16 | 2.00 | 14.0 GB | 28.0 GB | 140 GB | Baseline |
| Q8\_0 | 1.06 | 7.4 GB | 14.8 GB | 74.2 GB | Excellent |
| Q6\_K | 0.81 | 5.7 GB | 11.3 GB | 56.7 GB | Very good |
| Q5\_K\_M | 0.69 | 4.8 GB | 9.7 GB | 48.3 GB | Good |
| Q4\_K\_M | 0.56 | 3.9 GB | 7.8 GB | 39.2 GB | Acceptable |
| Q3\_K\_M | 0.44 | 3.1 GB | 6.2 GB | 30.8 GB | Noticeable loss | [...] The right quant level is primarily a function of VRAM budget:

 Q8\_0 / Q6\_K: Use when you have the VRAM. Near-lossless quality.
 Q5\_K\_M: The sweet spot. Recommended default for constrained hardware.
 Q4\_K\_M: The mainstream choice. Good for most tasks, acceptable quality.
 Q3\_K\_M: Last resort. Noticeable degradation.
 Q2\_K: Emergency only. Significant quality loss. [...] Quality is good — slightly more loss than Q6\_K but still strong for most tasks. Q5\_K\_M is the sweet spot for users who want near-Q6 quality with meaningfully better memory efficiency. It's the recommended default when your GPU has limited headroom.

### Q4\_K\_M (4-bit K-quant, medium)

The most popular quant level. At ~0.56 bytes per parameter, Q4\_K\_M is 72% smaller than F16. A 7B model fits in ~3.9GB, a 70B model in ~39GB.


## v131: source [3] Self-Rag: A Guide With LangGraph Implementation

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Irrelevant documents can be discarded .

> In self-RAG, edge functions control the flow of execution by making key decisions at each step of the retrieval and generation process. Unlike traditional RAG, which follows a fixed pipeline, self-RAG adapts dynamically based on the quality of retrieved documents and generated responses. These conditional edges are as follows:

#### Decide to retrieve again or generate (`decide_to_generate`) [...] The Self-RAG process involves four key decisions:

1.   Should retrieval happen?

       The system first decides whether to retrieve documents based on the question alone or based on an initial answer attempt. This avoids unnecessary retrieval and enables dynamic adaptation.

2.   Are the retrieved documents relevant?

       Each retrieved document is independently evaluated for relevance. If a document is not useful for answering the query, it is discarded before generation. [...] ## Multi-Agent Systems with LangGraph

Build powerful multi-agent systems by applying emerging agentic design patterns in the LangGraph framework.

Explore Course

## What Is Self-RAG?

Self-RAG introduces iterative reasoning and self-evaluation, allowing the system to dynamically adjust retrieval and generation until a high-quality response is achieved. Instead of treating RAG as a one-shot process, self-RAG incorporates feedback loops to make smarter decisions at every step.


## v132: source [1] What’s new in Python 3.15 — Python 3.15.2 documentation

**Question (python-315):** What are the main new features in the latest stable Python release?

**Sentence:** Explicit Lazy Imports: Python 3.15 introduces lazy imports, allowing modules to be imported only when they are first accessed , , , .

> approaches work but make code harder to read and maintain, scatter import statements throughout the codebase, and require discipline to apply consistently. Python now provides a cleaner solution through explicit lazy imports using the new lazy soft keyword. When you mark an import as lazy, Python defers the actual module loading until the imported name is first used. This gives you the organizational benefits of declaring all imports at the top of the file while only paying the loading cost for modules you actually use. The lazy keyword works with both import and from ... import statements. When you write lazy import heavy_module , Python does not immediately load the module. Instead, it cre

> What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hugo van Kemenade This article explains the new features in Python 3.15, compared to 3.14. Python 3.15 was released on 9 October 2026. For full details, see the changelog . See also PEP 790 – Python 3.15 release schedule Summary – Release highlights ¶ Python 3.15 is the latest stable release of the Python programming language, with a mix of changes to the language, the implementation, and the standard library. The biggest changes include lazy imports 

>  the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> modules you actually use. The lazy keyword works with both import and from ... import statements. When you write lazy import heavy_module , Python does not immediately load the module. Instead, it creates a lightweight proxy object. The actual module loading happens transparently when you first access the name: lazy import json lazy from pathlib import Path print ( "Starting up..." ) # json and pathlib are not fully imported yet data = json . loads ( '{"key": "value"}' ) # json gets fully imported here p = Path ( "." ) # pathlib gets fully imported here This mechanism is particularly useful for applications that import many modules at the top level but may only use a subset of them in any gi

> ed here p = Path ( "." ) # pathlib gets fully imported here This mechanism is particularly useful for applications that import many modules at the top level but may only use a subset of them in any given run. The deferred loading reduces startup latency without requiring code restructuring or conditional imports scattered throughout the codebase. In the case where loading a lazily imported module fails (for example, if the module does not exist), Python raises the exception at the point of first use rather than at import time. The associated traceback includes both the location where the name was accessed and the original import statement, making it straightforward to diagnose and debug the 

> hat needs to detect lazy imports programmatically. There are some restrictions on where the lazy keyword can be used. Lazy imports are only permitted at module scope; using lazy inside a function, class body, or try / except / finally block raises a SyntaxError . Neither star imports nor future imports can be lazy ( lazy from module import * and lazy from __future__ import ... both raise SyntaxError ). For code that cannot use the lazy keyword directly (for example, when supporting Python versions older than 3.15 while still using lazy imports on 3.15+), a module can define __lazy_modules__ as a container of fully qualified module name strings. Regular import statements for those modules are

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


## v133: source [1] How FlashAttention Eliminates Transformer Memory Bottlenecks | Galileo

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** When gradients are needed, FlashAttention efficiently recomputes the necessary attention values on-demand within the fast SRAM, using these stored normalization factors and streamed input blocks .

>  Legal Privacy Sitemap Cookies / Do not sell or share my personal data Website Terms of Use Modern Slavery © 2026 Cisco Systems, Inc. and its affiliates. All rights reserved. ×

Tiling strategy: FlashAttention breaks your attention computation into small blocks that fit in fast SRAM memory. Instead of processing the entire sequence at once, it loads Query, Key, and Value chunks from slow HBM to fast SRAM, computes attention for that block, then updates the output. This reduces memory transfers while maintaining exact results. [...] Strategic recomputation: Rather than storing large intermediate matrices during backward propagation, FlashAttention recalculates attention values on demand. By s

> s the output. This reduces memory transfers while maintaining exact results. [...] Strategic recomputation: Rather than storing large intermediate matrices during backward propagation, FlashAttention recalculates attention values on demand. By saving only the softmax normalization factors from the forward pass, it can efficiently recompute gradients on-chip, trading minimal compute for massive memory savings. [...] When you push a transformer past a few thousand tokens, the quadratic memory cost of standard attention usually forces you to dial things back. Stanford's FlashAttention algorithm breaks that bottleneck entirely by treating attention as an IO problem rather than a compute problem.

> x Model content data Get started with Splunk Build digital resilience for the agentic AI era. Request a demo Explore free trials COMPANY COMPANY About Splunk Careers How Splunk Compares Newsroom Partners Splunk Policy Positions Splunk Protects SURGe Why Splunk? What's New PRODUCTS PRODUCTS Free Trials & Downloads All Product Tours Pricing View All Products SPLUNK SITES SPLUNK SITES .conf Documentation Training & Certification Splunk Store Videos View All Resources LEARN LEARN What Is SIEM? Splunk Universal Forwarder LLMs vs SLMs: What’s The Difference? Data Normalization Explained Vulnerability vs. Threats vs. Risks Metrics for The SOC IT Systems Monitoring Explained Data Encryption Methods 

> k Universal Forwarder LLMs vs SLMs: What’s The Difference? Data Normalization Explained Vulnerability vs. Threats vs. Risks Metrics for The SOC IT Systems Monitoring Explained Data Encryption Methods and Types An Introduction to Telemetry View All Articles CONTACT SPLUNK CONTACT SPLUNK Contact Sales Contact Us USER REVIEWS USER REVIEWS Gartner Peer Insights™ PeerSpot TrustRadius LANGUAGES LANGUAGES Deutsch Français 日本語 한국어 简体中文 繁體中文 Splunk Global Footer Logo X Facebook LinkedIn YouTube Instagram Legal Privacy Sitemap Cookies / Do not sell or share my personal data Website Terms of Use Modern Slavery © 2026 Cisco Systems, Inc. and its affiliates. All rights reserved. ×

Tiling strategy: Flash

> , and the rest of your AI stack. Evaluate and guard every interaction, affordably Purpose-built Eval-G1 evaluation models score and protect 100% of traffic at a fraction of the cost of a frontier judge. Evaluation and guardrails run on every interaction in production, not a sampled slice. Ensure AI performs as intended and at the right cost Explore the documentation Tokenomics View and manage token cost Evaluation Know your agents are accurate Visibility Trace failures to their root cause Guardrails Stop risky action before execution Tokenomics View and manage token cost Track token usage and cost by request, model, agent, and workflow in Splunk Agent Observability. Read cost alongside quali

> ails Stop risky action before execution Tokenomics View and manage token cost Track token usage and cost by request, model, agent, and workflow in Splunk Agent Observability. Read cost alongside quality so you can route each task to the right-sized model and catch runaway spend before the bill arrives. Evaluation Know your agents are accurate Score performance, expression and readability, safety and compliance, and response, multimodal, RAG, and text-to-SQL quality with out-of-the-box and custom evaluators. Visibility Trace failures to their root cause See the tool calls, models, and retrieval steps of a workflow from request to response to diagnose failures and get the root cause. Guardrail

> Tiling strategy: FlashAttention breaks your attention computation into small blocks that fit in fast SRAM memory. Instead of processing the entire sequence at once, it loads Query, Key, and Value chunks from slow HBM to fast SRAM, computes attention for that block, then updates the output. This reduces memory transfers while maintaining exact results. [...] Strategic recomputation: Rather than storing large intermediate matrices during backward propagation, FlashAttention recalculates attention values on demand. By saving only the softmax normalization factors from the forward pass, it can efficiently recompute gradients on-chip, trading minimal compute for massive memory savings. [...] When you push a transformer past a few thousand tokens, the quadratic memory cost of standard attention usually forces you to dial things back. Stanford's FlashAttention algorithm breaks that bottleneck entirely by treating attention as an IO problem rather than a compute problem.


## v134: source [1] How to show full column width of a Polars dataframe?

**Question (polars-lazy):** How does Polars' lazy API differ from its eager API?

**Sentence:** Lazy evaluation means that an expression is not immediately evaluated .

> I'm trying to display the full width of column in polars dataframe. Given the following polars dataframe: import polars as pl df = pl.DataFrame({ 'column_1': ['TF-IDF embeddings are done on the initial corpus, with no additional N-Gram representations or further preprocessing', 'In the eager API, the expression is evaluated immediately. The eager API produces results immediately after execution, similar to pandas. The lazy API is similar to Spark, where a plan is formed upon execution of a query, but the plan does not actually access the data until the collect method is called to execute the query in parallel across all CPU cores. In simple terms: Lazy execution means that an expression is n

> , but the plan does not actually access the data until the collect method is called to execute the query in parallel across all CPU cores. In simple terms: Lazy execution means that an expression is not immediately evaluated.'], 'column_2': ['Document clusterings may misrepresent the visualization of document clusterings due to dimensionality reduction (visualization is pleasing for its own sake - rather than for prediction/inference)', 'Polars has two APIs, eager and lazy. In the eager API, the expression is evaluated immediately. The eager API produces results immediately after execution, similar to pandas. The lazy API is similar to Spark, where a plan is formed upon execution of a query,

>  expression is evaluated immediately. The eager API produces results immediately after execution, similar to pandas. The lazy API is similar to Spark, where a plan is formed upon execution of a query, but the plan does not actually access the data until the collect method is called to execute the query in parallel across all CPU cores. In simple terms: Lazy execution means that an expression is not immediately evaluated.'] }) I tried the following: pl.Config.set_fmt_str_lengths = 200 pl.Config.s

I'm trying to display the full width of column in polars dataframe. Given the following polars dataframe: import polars as pl df = pl.DataFrame({ 'column_1': ['TF-IDF embeddings are done on the init

> y in parallel across all CPU cores. In simple terms: Lazy execution means that an expression is not immediately evaluated.'] }) I tried the following: pl.Config.set_fmt_str_lengths = 200 pl.Config.s

I'm trying to display the full width of column in polars dataframe. Given the following polars dataframe: import polars as pl df = pl.DataFrame({ 'column_1': ['TF-IDF embeddings are done on the initial corpus, with no additional N-Gram representations or further preprocessing', 'In the eager API, the expression is evaluated immediately. The eager API produces results immediately after execution, similar to pandas. The lazy API is similar to Spark, where a plan is formed upon execution of a query


## v135: source [2] An In-depth exploration of Rotary Position Embedding (RoPE)

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** This broad adoption attests to its practical effectiveness and robustness .

> ad_dim) # Calculate RoPE xq, xk = apply_rotary_emb(xq, xk, freqs_cis=freqs_cis) ... ... Conclusion It is worth mentioning that RoPE was proposed in 2021 when its application was not as widespread. For example, Transformer used sinusoidal position encoding[6], and later the representative model BERT used learnable position embedding[7]. When RoPE-based large models like Llama became widely used that it was discovered that RoPE could extrapolate position encoding beyond the pre-training length by using rotation matrices . This improves the model’s generalization ability and robustness, which is not possible with previous position encoding methods. As a result, RoPE has been widely applied. Ove

> An In-depth exploration of Rotary Position Embedding (RoPE) AI Exploration Journey Subscribe Sign in An In-depth exploration of Rotary Position Embedding (RoPE) Including principles, visual illustrations, and code Florian Dec 22, 2023 10 2 Share Rotary Position Embedding (RoPE)[1] is a widely used positional encoding technique, which is utilized by many large language models such as Llama[2], Llama2[3], PaLM[4], CodeGen[5], and more. Recently, I have carefully studied the paper[1] on RoPE and derived its formulas. I would like to share them here in the hope of helping readers understand this clever idea. This article mainly consists of three parts, including an introduction to the underlying

> rived its formulas. I would like to share them here in the hope of helping readers understand this clever idea. This article mainly consists of three parts, including an introduction to the underlying principles, visual illustrations, and an analysis of the RoPE code in the Llama model. Florian’s Substack is a reader-supported publication. To receive new posts and support my work, consider becoming a free or paid subscriber. Subscribe Why do we need a positional encoding technique? The Transformer model owes its remarkable performance to the essential Attention mechanism, which calculates the attention weights between each token in the input sequence. Let’s assume a sequence has N tokens. Th

> er model owes its remarkable performance to the essential Attention mechanism, which calculates the attention weights between each token in the input sequence. Let’s assume a sequence has N tokens. The embeddings of the m-th token is xm , and the embeddings of the n-th token is xn . Without adding position information to the word embeddings, we can transform them into queries qm , keys kn , and values vn as shown in equation (1): The queries and keys are then used to compute the attention weights, while the output is computed as the weighted sum over the values, as shown in equation (2): We discovered that when positional information is not included, the attention weight a(m, n) between toke

> ance, we expect the attention weight between them to be larger. Conversely, when the distance is greater, the attention weight should be smaller. To resolve this issue, we can introduce positional encoding to the model. This allows each word embedding to incorporate information about its position in the input sequence. We define a function f to incorporate positional information m into word embedding xm , resulting in qm . Similarly, we incorporate positional information n into word embedding xn , resulting in kn and vn , as shown in equation (3): After incorporating the position information, we can substitute equation (3) into equation (2) to introduce the position information in the attent

> tion The function is to apply RoPE to input tensors. It first reshapes xq into two components per group, and then converts it into complex form as xq_ . xq_ is then multiplied with freqs_cis using multiplication of complex numbers. def apply_rotary_emb( xq: torch.Tensor, xk: torch.Tensor, freqs_cis: torch.Tensor, ) -> Tuple[torch.Tensor, torch.Tensor]: """ Apply rotary embeddings to input tensors using the given frequency tensor. This function applies rotary embeddings to the given query 'xq' and key 'xk' tensors using the provided frequency tensor 'freqs_cis'. The input tensors are reshaped as complex numbers, and the frequency tensor is reshaped for broadcasting compatibility. The resultin

> When RoPE-based large models like Llama became widely used that it was discovered that RoPE could extrapolate position encoding beyond the pre-training length by using rotation matrices. This improves the model’s generalization ability and robustness, which is not possible with previous position encoding methods. As a result, RoPE has been widely applied. [...] After incorporating the position information, we can substitute equation (3) into equation (2) to introduce the position information in the attention mechanism. This is particularly important for tasks that are sensitive to position, such as NER (Named Entity Recognition).

### Core Idea of Rotary Position Embedding (RoPE)

RoPE aims to incorporate relative position information `(m — n)` into the inner product of `qm` and `kn` in equation(3). [...] In the attention mechanism, the interaction between tokens is implied in the dot product operation between query and key. If we define the dot product of `qm` and `kn` as a function of `m-n`, we can assign position information to each token by implementing absolute positional encoding using function `f`.

### How does RoPE find a function f that satisfies the conditions

Currently, the only known information is equation (3) and (4), and nothing else is known.


## v136: source [18] Reverse-engineering GGUF | Post-Training Quantization

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** Description: `Q8_0` is an 8-bit quantization format .

> Reverse-engineering GGUF | Post-Training Quantization - YouTube About Press Copyright Contact us Creators Advertise Developers Terms Privacy Policy & Safety How YouTube works Test new features NFL Sunday Ticket © 2026 Google LLC

[5:47] Legacy quants usually end in zero or one while K-quants and I-quants include their letter in the name.
[5:55] The Q part tells us the bit width. For example, Q4 means the weights are stored as four bit integer.
[6:04] So let's start with a legacy quants, even though they're deprecated as a standalone quantization method.
[6:11] They're still relevant because later versions build on top of them rather than replace them. [...] [24:11] Indeed, some weights are t

> ugh they're deprecated as a standalone quantization method.
[6:11] They're still relevant because later versions build on top of them rather than replace them. [...] [24:11] Indeed, some weights are truly in four bits, but some are in full precision, like the layer norm ones, and some are somewhere in between.
[24:20] The small version uses Q5 and the median version uses Q6.
[24:25] These in-between weights were manually flagged by the GGUF authors to be allocated more precision.
[24:32] The size modifiers in the file name loosely indicate how much precision. [...] [23:16] I-quants switch to vector quantization, which improve the compression rate even further.
[23:22] And finally, the import

> all version uses Q5 and the median version uses Q6.
[24:25] These in-between weights were manually flagged by the GGUF authors to be allocated more precision.
[24:32] The size modifiers in the file name loosely indicate how much precision. [...] [23:16] I-quants switch to vector quantization, which improve the compression rate even further.
[23:22] And finally, the importance matrix is a quality improvement that can be applied to any of these versions and which comes for free.
[23:31] It's simply a way to select better scales. There's one more aspect that I wanted to touch on.
[23:38] Some of the K-quants variants have a size modifier, be it S for small, M for medium, L for large, and so on.

> [5:47] Legacy quants usually end in zero or one while K-quants and I-quants include their letter in the name.
[5:55] The Q part tells us the bit width. For example, Q4 means the weights are stored as four bit integer.
[6:04] So let's start with a legacy quants, even though they're deprecated as a standalone quantization method.
[6:11] They're still relevant because later versions build on top of them rather than replace them. [...] [24:11] Indeed, some weights are truly in four bits, but some are in full precision, like the layer norm ones, and some are somewhere in between.
[24:20] The small version uses Q5 and the median version uses Q6.
[24:25] These in-between weights were manually flagged by the GGUF authors to be allocated more precision.
[24:32] The size modifiers in the file name loosely indicate how much precision. [...] [23:16] I-quants switch to vector quantization, which improve the compression rate even further.
[23:22] And finally, the importance matrix is a quality improvement that can be applied to any of these versions and which comes for free.
[23:31] It's simply a way to select better scales. There's one more aspect that I wanted to touch on.
[23:38] Some of the K-quants variants have a size modifier, be it S for small, M for medium, L for large, and so on.


## v137: source [7] Newline

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Standard RAG: Typically follows a rigid "retrieve-then-generate" pipeline, retrieving a fixed number of documents (or only once) at the beginning of the process, regardless of their immediate relevance or the specific needs of the query , , , , , , .

> Newline - Basic RAG follows a rigid sequence: retrieve...

Self-RAG changes that. It makes retrieval part of generation. The model learns to emit reflection tokens that identify whether a passage is relevant, whether an answer is supported by the evidence, and whether the response appears useful. Retrieval becomes a decision the model can make while generating. [...] Log In

Log In

Forgot Account?

## Newline's Post

  

[](

### Newline

AI content

 · 

Tuesday, October 27, 2026 at 1:01 PM

October 27 at 1:01 PM · 

Basic RAG follows a rigid sequence: retrieve passages, insert them, generate an answer. The weakness often sits in that fixed sequence, not in the retriever. [...] On 1,399 long-tail queries from PopQA, covering entities with fewer than 100 monthly Wikipedia page views, Self-RAG 7B and 13B models outperformed ChatGPT and retrieval-augmented Llama2-chat on open-domain question answering, reasoning, and fact verification.

Adaptive retrieval can reduce search calls, but the accuracy result varies by task. Fixed retrieval may still be the better choice for predictable, closed-set workloads.


## v138: source [1] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** For a 7 billion parameter (7B) model, it typically occupies around 3.9 GB to 4.5 GB , and about 4.8 GB for an 8B model .

> n does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quality scores and speeds, because they depend on the model, the hardware, and the test. What Is Quantization? A language model stores billions of numbers called weights. In the original training format, each weight usually takes 16 bits of space. Quantization stores each weight with fewer bits, so the model file gets smaller and uses less memory. A Simple Analogy Think of a photo. A high-quality image keeps every shade of color, and a compressed copy keeps fewer shades but looks nearly the same to m

> olds the quantized weights, plus the tokenizer and metadata the runtime needs, in a single file. That single-file design makes GGUF easy to share. You download one file, point your runtime at it, and run it. The llama.cpp project documents the format and includes a tool called llama-quantize that converts models to GGUF quantization levels. How to Read GGUF Quantization Names The names look like code, but each part has a meaning. Q means the weights are quantized. The number after Q is the approximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older me

> ximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older methods. S, M, and L mean small, medium, and large. They describe a mix of precision across different parts of the model. In a medium mix, some sensitive tensors keep more bits than others. _0 in Q8_0 marks a simpler, older block-based scheme. Q4_K_M vs Q5_K_M vs Q8_0 Compared These three are the names you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M A

> s you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M About 4.8 About 4.8 GB Good for most tasks, with some loss The common default for limited memory Q5_K_M About 5.7 About 5.7 GB Closer to the original A balance when you have a little more room Q8_0 About 8.5 About 8.5 GB Very close to the original When quality matters more than size These bit counts are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses a

> , neural networks, and the ideas shaping modern AI. Explore BeingNeuron → KEEP EXPLORING Artificial Intelligence LLM Inference Explained: How It Works, Bottlenecks, and Optimization Oct 30, 2026 Artificial Intelligence How to Build a Local AI Agent With an Open-Weight LLM Oct 20, 2026 Artificial Intelligence How to Fine-Tune an LLM Locally With LoRA and QLoRA Oct 20, 2026 Scroll to Top

| Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
 ---  --- 
| Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
| Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little

> GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Skip to content Home / Artificial Intelligence / GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Open a model page on Hugging Face and you will often see a long list of files with names like Q4_K_M, Q5_K_M, and Q8_0. They all contain the same model, yet they differ in size, speed, and quality. GGUF quantization is the reason, and understanding it helps you pick the right file without trial and error. This guide explains what quantization does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quali

> | Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
 ---  --- 
| Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
| Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little more room |
| Q8\_0 | About 8.5 | About 8.5 GB | Very close to the original | When quality matters more than size | [...] ## Conclusion

GGUF quantization trades a little precision for a lot of memory, which is why it matters so much for home hardware. Q4\_K\_M is the practical default for most people, Q5\_K\_M is a good upgrade when you have spare memory, and Q8\_0 gives results very close to the original at about twice the size of Q4\_K\_M. Lower formats exist for tight spots, and they cost more in quality. [...] Q6\_K sits between Q5\_K\_M and Q8\_0 and gives near-original quality at a smaller size than Q8\_0.
 Q3\_K and Q2\_K variants save even more memory but lose noticeable quality. They are a last resort for fitting a large model into a small space.
 IQ formats, such as IQ4\_XS, use an importance-based approach that tries to keep quality at low bit counts. Their speed on some hardware can differ from K-quants.


## v139: source [15] What is direct preference optimization (DPO)?

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** In conclusion, DPO offers a more direct, simpler, and often more stable path to aligning LLMs with human preferences by reformulating the problem into a supervised-like objective, eliminating the explicit reward model and complex online reinforcement learning stages .

> What is direct preference optimization (DPO)? Skip to content Large language models (LLMs) have large general knowledge. However, controlling them according to human preferences is difficult because of their unsupervised training. Traditionally, methods like reinforcement learning from human feedback (RLHF) have been used to guide these models by adjusting their outputs to align with human expectations. However, this process can be complex and unstable. A new method called direct preference optimization (DPO) simplifies this process from the beginning. DPO changes the reward model in RLHF, making the fine-tuning process more stable and straightforward. It does away with the need for repeated

> its potential to make LLM fine-tuning faster, cheaper, and more stable. By eliminating the need for a separate reward model and sidestepping the complexities of traditional reinforcement learning, DPO offers a cleaner and more direct way to refine language models using real human feedback. This method is not only simple and effective but also a valuable asset for developers looking to quickly upgrade their language models. Whether the goal is to create more engaging chatbots, enhance customer service interfaces, or build AI-driven applications that respond more intuitively, DPO provides a practical approach. It significantly improves the interaction and responsiveness of these technologies i

> age in more relevant and appropriate dialogues, but it comes with downsides. It's inherently unstable and costly and requires maintaining a reward model that mimics human judgment—a process prone to errors like reward hacking, where RLHF also requires additional computational resources for maintaining and training separate reward models. Direct Preference Optimization (DPO) addresses several critical issues inherent in traditional Reinforcement Learning from Human Feedback (RLHF) systems: How does DPO work? Your language model is secretly a reward model. This is the main motto of DPO. DPO challenges the status quo by eliminating the need for a separate reward model and complex reinforcement 

> es DPO work? Your language model is secretly a reward model. This is the main motto of DPO. DPO challenges the status quo by eliminating the need for a separate reward model and complex reinforcement learning algorithms. Instead, DPO fine-tunes language models directly using human feedback with a simpler mechanism. Here’s how it works: Response generation: Just like with RLHF, the model generates pairs of responses. The process begins with the language model generating pairs of responses to given prompts. These responses are designed to cover a spectrum of possible outputs that the model might produce based on its pre-training. Human feedback: Humans review these pairs and label the more des

> mization (DPO) simplifies this process from the beginning. DPO changes the reward model in RLHF, making the fine-tuning process more stable and straightforward. It does away with the need for repeated sampling and constant adjustments during training. Tests show that DPO not only matches but often exceeds traditional methods in making LLMs align with human preferences. It's especially good at controlling the tone of outputs and improving the quality of summaries and dialogues while also being much easier to set up and train. In this article, we’ll learn about DPO, how it works, and when it outperforms traditional methods like RLHF . What is direct preference optimization (DPO)? Direct prefer

>  that can engage in more relevant and appropriate dialogues, but it comes with downsides. It's inherently unstable and costly and requires maintaining a reward model that mimics human judgment—a process prone to errors like reward hacking, where RLHF also requires additional computational resources for maintaining and training separate reward models. [...] Direct preference optimization (DPO) is a new method that helps large, unsupervised language models better match human preferences using a simple classification approach. DPO tackles a common problem in AI: training models to generate responses that are aligned to human preferences without getting bogged down by complex methods. Normally, 

> The core innovation in DPO lies in its reparameterization of the loss function used in RLHF. By changing the variables in the loss equation, DPO directly influences the model’s policy—essentially, a model's strategy to decide its outputs based on input data. This direct manipulation of the policy through a simple classification loss makes DPO not only easier to implement but also more robust and less prone to the common pitfalls of RLHF, such as reward hacking or drifting too far from the [...] ### The problem with RLHF

RLHF helps produce models that can engage in more relevant and appropriate dialogues, but it comes with downsides. It's inherently unstable and costly and requires maintaining a reward model that mimics human judgment—a process prone to errors like reward hacking, where RLHF also requires additional computational resources for maintaining and training separate reward models. [...] Direct preference optimization (DPO) is a new method that helps large, unsupervised language models better match human preferences using a simple classification approach. DPO tackles a common problem in AI: training models to generate responses that are aligned to human preferences without getting bogged down by complex methods. Normally, this training would involve RLHF, where you’d need to set up a reward model based on what people like and constantly adjust it—a process that can be tedious


## v140: source [5] The 6 Pillars of the AWS Well-Architected Framework | AWS Partner Network (APN) Blog

**Question (aws-pillars):** What are the pillars of the AWS Well-Architected Framework and what does each one cover?

**Sentence:** Key Practices/Concepts: Core principles include implementing cloud financial management, adopting a consumption model, measuring overall efficiency, and stopping expenditure on undifferentiated heavy lifting .

> ultiple solutions and enable different features to improve performance 5. Cost Optimization The Cost Optimization pillar includes the ability to run systems to deliver business value at the lowest price point. You can find prescriptive guidance on implementation in the Cost Optimization Pillar whitepaper . Design Principles There are five design principles for cost optimization in the cloud: Implement cloud financial management Adopt a consumption model Measure overall efficiency Stop spending money on undifferentiated heavy lifting Analyze and attribute expenditure Best Practices As with the other pillars, there are trade-offs to consider. For example, do you want to optimize for speed to m

> tware offerings
 Use managed services
 Reduce the downstream impact of your cloud workloads

### Best Practices

Choose AWS Regions where you will implement workloads based on your business requirements and sustainability goals. [...] Perform operations as code
 Make frequent, small, reversible changes
 Refine operations procedures frequently
 Anticipate failure
 Learn from all operational failures

### Best Practices [...] There are five design principles for cost optimization in the cloud:

 Implement cloud financial management
 Adopt a consumption model
 Measure overall efficiency
 Stop spending money on undifferentiated heavy lifting
 Analyze and attribute expenditure

### Best Practices

> oney on undifferentiated heavy lifting Analyze and attribute expenditure Best Practices As with the other pillars, there are trade-offs to consider. For example, do you want to optimize for speed to market or for cost? In some cases, it’s best to optimize for speed—going to market quickly, shipping new features, or simply meeting a deadline—rather than investing in up-front cost optimization. Design decisions are sometimes directed by haste rather than data, and as the temptation always exists to overcompensate rather than spend time benchmarking for the most cost-optimal deployment. This might lead to over-provisioned and under-optimized deployments. Using the appropriate services, resource

> lar includes the ability to protect data, systems, and assets to take advantage of cloud technologies to improve your security. You can find prescriptive guidance on implementation in the Security Pillar whitepaper . Design Principles There are seven design principles for security in the cloud: Implement a strong identity foundation Enable traceability Apply security at all layers Automate security best practices Protect data in transit and at rest Keep people away from data Prepare for security events Best Practices Before you architect any workload, you need to put in place practices that influence security. You’ll want to control who can do what. In addition, you want to be able to identi

>  events Best Practices Before you architect any workload, you need to put in place practices that influence security. You’ll want to control who can do what. In addition, you want to be able to identify security incidents, protect your systems and services, and maintain the confidentiality and integrity of data through data protection. You should have a well-defined and practiced process for responding to security incidents. These tools and techniques are important because they support objectives such as preventing financial loss or complying with regulatory obligations. The AWS Shared Responsibility Model enables organizations that adopt the cloud to achieve their security and compliance go

> s such as preventing financial loss or complying with regulatory obligations. The AWS Shared Responsibility Model enables organizations that adopt the cloud to achieve their security and compliance goals. Because AWS physically secures the infrastructure that supports our cloud services, as an AWS customer you can focus on using services to accomplish your goals. The AWS Cloud also provides greater access to security data and an automated approach to responding to security events. 3. Reliability The Reliability pillar encompasses the ability of a workload to perform its intended function correctly and consistently when it’s expected to. This includes the ability to operate and test the workl

> Understand your impact
 Establish sustainability goals
 Maximize utilization
 Anticipate and adopt new, more efficient hardware and software offerings
 Use managed services
 Reduce the downstream impact of your cloud workloads

### Best Practices

Choose AWS Regions where you will implement workloads based on your business requirements and sustainability goals. [...] Perform operations as code
 Make frequent, small, reversible changes
 Refine operations procedures frequently
 Anticipate failure
 Learn from all operational failures

### Best Practices [...] There are five design principles for cost optimization in the cloud:

 Implement cloud financial management
 Adopt a consumption model
 Measure overall efficiency
 Stop spending money on undifferentiated heavy lifting
 Analyze and attribute expenditure

### Best Practices


## v141: source [17] Moving to PyArrow dtypes by default · Issue #61618 · pandas-dev/pandas · GitHub

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Standardized `pd.NA`: The Arrow-backed types standardize on `pd.NA` semantics for missing values, reducing ambiguities and improving data integrity .

> ., allow only `pd.NA` for missing values in this mode). [...] Phased Transition: Allow current users to keep the legacy behavior while providing a controlled pathway for future migrations.
     Global Configuration: Introduce a global flag (e.g., via `pandas.options`) that lets users toggle the “default” type system between the legacy (NumPy with NaN) and the new PyArrow‑backed system.
     Unified Semantics: Eliminate ambiguities by standardizing on NA semantics (using `pd.NA`) for the new Arrow‑backed types. [...] ambiguities by standardizing on NA semantics (using pd.NA) for the new Arrow‑backed types. - \Interoperability and Extensibility:\ Maintain strict boundaries between the new Arro

> 're coming from here, but I think @jorisvandenbossche is going to push for all-nullable dtypes until the end of time. Also 2 independent type systems is at least 1 more than the median user is going to understand. because I would not be fond of defining the interoperability rules between an Arrow backed type system with NA and the existing numpy type system with np.nan/pd.NaT as the missing values. Need to give this some thought. To the extent that we can reasonably say we're doing it because they have different semantics I'd be fine with that. mroeschke commented on Jul 1, 2025 mroeschke on Jul 1, 2025 Last edited by mroeschke Member More actions Also 2 independent type systems is at least 

> should move to using PyArrow? I don't think there have been strong opinions against this (maybe I misunderstood). If we can agree on this, that's a huge step in my opinion. Do we consider pd.NA based missing values the ideal, and NaN something we consider good for backward compatibility? Feels like this is what most people believe (again, maybe I just misunderstood). Should we have a global flag to enable the typing system that we consider unstable but closer to the "final" one we'd like to have? I think everybody agrees on this. Should we use funds so we have progress in making the PyArrow types more stable and feature complete? I assume there is agreement. Should we start by numeric types,

> iscussion from this GitHub thread into a coherent future direction for pandas. This draft aims to provide a roadmap for unifying pandas’ type system around a PyArrow-backed framework while offering an opt‑in transition path via a global configuration API. PDEP‑XX: Unified Pandas Type System—Transitioning to PyArrow‑Backed Dtypes as Default 1. Abstract This proposal outlines a phased roadmap to move pandas toward a unified type system that uses the PyArrow engine as its default backend. The primary goal is to modernize pandas by aligning column storage with a modern, cross‑language Arrow type system, thereby addressing longstanding challenges with missing value semantics and interoperability.

>  2. Motivation The current pandas architecture is rooted in NumPy‑centric types, which present several challenges: Inconsistent missing value semantics: There is confusion between np.nan (legacy NumPy behavior) and pd.NA (pandas’ native missing value indicator). Interoperability: With the rise of Apache Arrow as a cross‑language in‑memory format, it is natural to consider a backend that supports modern I/O and Arrow’s robust type system. Long‑term vision: If pandas were designed from scratch, a PyArrow‑backed system would be the natural choice. Significant work on experimental ArrowDtypes (e.g., for strings, numerics, and categories) has already set the stage for this evolution. This proposa

> ns. Global Configuration: Introduce a global flag (e.g., via pandas.options ) that lets users toggle the “default” type system between the legacy (NumPy with NaN) and the new PyArrow‑backed system. Unified Semantics: Eliminate ambiguities by standardizing on NA semantics (using pd.NA ) for the new Arrow‑backed types. Interoperability and Extensibility: Maintain strict boundaries between the new Arrow‑based types and the legacy types so that they are not inadvertently mixed in operations. Backward Compatibility: Ensure that users who are not ready for the change can continue to use the legacy system by pinning to older pandas releases or explicitly setting the global option. 4. Proposal Detai

> Implementation:
         + Implement the new Arrow‑backed dtypes with complete adherence to the ExtensionArray/ExtensionDtype interface.
         + Integrate PyArrow as an optional backend for core dtypes (e.g., numeric, string, categorical, interval, period).
        Deprecation Warnings:
         + Begin deprecating legacy handling of missing values in the context of Arrow‑backed types (i.e., allow only `pd.NA` for missing values in this mode). [...] Phased Transition: Allow current users to keep the legacy behavior while providing a controlled pathway for future migrations.
     Global Configuration: Introduce a global flag (e.g., via `pandas.options`) that lets users toggle the “default” type system between the legacy (NumPy with NaN) and the new PyArrow‑backed system.
     Unified Semantics: Eliminate ambiguities by standardizing on NA semantics (using `pd.NA`) for the new Arrow‑backed types. [...] ambiguities by standardizing on NA semantics (using pd.NA) for the new Arrow‑backed types. - \Interoperability and Extensibility:\ Maintain strict boundaries between the new Arrow‑based types and the legacy types so that they are not inadvertently mixed in operations. - \Backward Compatibility:\ Ensure that users who are not ready for the change can continue to use the legacy system by pinning to older pandas releases or explicitly setting the global option. 4. Proposal Details 4.1 Global


## v142: source [1] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

**Question (self-rag):** How does Self-RAG differ from standard retrieval-augmented generation?

**Sentence:** Self-Reflective Retrieval-Augmented Generation (Self-RAG) is a new framework that enhances an LM's quality and factuality through retrieval and self-reflection , .

> g a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse

> ted Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations usi

> y retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a n
...
g a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates a

>  (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse

Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augme

>  its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving factuality and citation accuracy for long-form generations relative to these models. Comments: 30 pages, 2 figures, 12 tables Subjects: Co
...
e, and Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language mod

> ugh retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it sh

> Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, di


## v143: source [16] Kubernetes - Design HorizontalPodAutoscaler using Memory & CPU - dbi services | Blog

**Question (k8s-hpa):** How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

**Sentence:** When multiple metrics (e.g., CPU and memory) are specified in an HPA configuration, the controller evaluates each metric independently .

> e command above. We have a deployment named nginx-ingress that is piloted by an HPA called nginx-ingress. Both objects (deployment and HPA) are configured in the namespace called nginx. HPA is then used here to dynamically scale out and in this deployment with a minimum of 2 pods and a maximum of 10. Currently there are 2 pods (called replicas) in this deployment doing the job of an NGINX Ingress Controller. Questions about your own setup? A dbi services consultant can look at your case. Talk to an expert (opens in a new tab) Targets in this cluster configuration mean HPA uses the memory metrics (4%/50%) where the current calculated average memory is 4% and the target used for scaling is set

>  an expert (opens in a new tab) Targets in this cluster configuration mean HPA uses the memory metrics (4%/50%) where the current calculated average memory is 4% and the target used for scaling is set to 50%. The second metric is the CPU (6%/50%) using the same logic. Criteria for calculation in depth Now that we have refreshed our memory on the basics of HPA we can go further. To design and fine tune the autoscaling of an application (here the deployment of NGINX Ingress Controller) you will need to better understand how this calculation is done. Here we use 2 metrics: memory and CPU. According to the Kubernetes documentation, “the HPA will calculate proposed replica counts for each metric,

> me, email, and website in this browser for the next time I comment. Δ

```
desiredReplicas = ceil[3  1.03] = 4 
```

For at least 5 minutes now we will have 4 replicas and if the calculation of memory and CPU metrics stays below 50% then it will go down to 3. If for 5 more minutes the calculation still stay below 50% then we will go down to 2 replicas which is the minimum number of pods in our configuration.

## HPA tuning and autoscaling design [...] Now that we have refreshed our memory on the basics of HPA we can go further. To design and fine tune the autoscaling of an application (here the deployment of NGINX Ingress Controller) you will need to better understand how this calculation is

> Kubernetes - Design HorizontalPodAutoscaler using Memory & CPU - dbi services | Blog Skip to content Kubernetes – Design HorizontalPodAutoscaler using Memory & CPU DevOps 7 August 2023 11 min read 5,634 reads So, you are interested to implement autoscaling in your Kubernetes cluster. I wrote a blog on that topic last year to help you see clearly what you can configure depending on the API version of HorizontalPodAutoscaler (HPA). With version 2 of HPA, you can use CPU and memory metrics as criteria for dynamically scaling up or down your application. Now you get what it is and how to configure it but you need to understand in more detail the calculation done by HPA to design it for your appl

> scaling in my cluster. In my previous blog I’ve showed some testing I did with minikube but today buckle up as we will jump into a live vanilla Kubernetes cluster! Below is an example of what we see when using API version 2 of HPA with memory and CPU metrics used as criteria for autoscaling: $ kubectl get hpa -n nginx NAMESPACE NAME REFERENCE TARGETS MINPODS MAXPODS REPLICAS AGE nginx nginx-ingress Deployment/nginx-ingress 4%/50%, 6%/50% 2 10 2 198d First, let’s understand fully the output of the command above. We have a deployment named nginx-ingress that is piloted by an HPA called nginx-ingress. Both objects (deployment and HPA) are configured in the namespace called nginx. HPA is then us

> 1. As HPA is configured to have 2 pods minimum, then the current replicas for this deployment will be 2 as in the current state. If the result for the memory or CPU showed a higher desiredReplicas than 2 then this value would be used as the current replicas and this deployment would dynamically scales out. Autoscaling in action With this understanding of how the metrics and the number of replicas are calculated we can now look at an example of autoscaling in action. So we have our deployment with 2 pods but at some point we had a peak of traffic that required more processing from the NGINX Ingress pods and the average CPU calculated went up to 104%. Our configured HPA average utilization tar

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


## v144: source [14] BM25 ranking - Practice - AI Engineering from Scratch

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** The IDF formula used in BM25 is typically $\ln(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5})$, where N is the total number of documents and n(t) is the number of documents containing term t .

> rm. bm25_scores(corpus, query, k1=1.5, b=0.75) returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. Use this idf: \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right) Let f(t, d) be the number of times t occurs in document d . Let |d| be the number of tokens in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \le

> contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, b=0.75)` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over

> se document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, b=0.75)` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is. | `corpus` | list of lists of str | `N` documents | the tokens of each document |.

> ndex comes first. Input and output Name Type Shape Meaning corpus list of lists of str N documents the tokens of each document query list of str any length the query tokens, repeats allowed term str scalar one token k1 float scalar the term frequency saturation, default 1.5 b float scalar the length normalization weight from 0 to 1, default 0.75 top_k int scalar the number of indices to return idf returns a Python float . bm25_scores returns a float array of shape (N,) . Entry i is the score of document i . rank returns a list of top_k int document indices, best first. Constraints 1 <= N <= 200 and each document has at most 200 tokens. A document can be empty, but at least one document has a

> BM25 ranking - Practice - AI Engineering from Scratch Skip to content Problem BM25 is the standard ranking function for keyword search. It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. Hybrid retrieval pipelines run BM25 next to a dense vector search. Task Write three functions. The documents and the query are lists of tokens that are already tokenized. idf(corpus, term) returns the inverse document frequency of one term. bm25_scores(corpus, query, k1=1.5, b=0.75) returns the BM25 score of each document for the query. rank(corpus, query, top_k, k1=1.5, b=0.75) returns the indices of the top_k documents with the hig

> in d , and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is \mathrm{score}(d) = \sum_{t \in \text{query}} \mathrm{idf}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \left(1 - b + b \frac{|d|}{\mathrm{avgdl}}\right)} The sum runs over the query list. A term that occurs twice in the query adds its weight twice. A term with f(t, d) = 0 adds nothing. Tie rule: rank sorts the scores from high to low. When two documents have the same score, the document with the lower index comes first. Input and output Name Type Shape Meaning corpus list of lists of str N documents the tokens of each document query list of str any length the query tokens, repeats allowed term str s

> It gives a high score to a document that contains rare query terms many times, and it corrects for the length of the document. 1. `idf(corpus, term)` returns the inverse document frequency of one term. 2. `bm25_scores(corpus, query, k1=1.5, b=0.75)` returns the BM25 score of each document for the query. 3. `rank(corpus, query, top_k, k1=1.5, b=0.75)` returns the indices of the `top_k` documents with the highest scores. Let N be the number of documents. Let n(t) be the number of documents that contain the term t at least once. \mathrm{idf}(t) = \ln\left(1 + \frac{N - n(t) + 0.5}{n(t) + 0.5}\right). Let f(t, d) be the number of times t occurs in document d. Let |d| be the number of tokens in d, and \mathrm{avgdl} the mean of |d| over all documents. The score of document d is. | `corpus` | list of lists of str | `N` documents | the tokens of each document |.


## v145: source [11] Q4_K_M vs Q5_K_M vs Q8_0: Which to Pick | Patrick Hughes

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** It is crucial to note that reported perplexity numbers and tokens-per-second (t/s) figures can vary significantly depending on the specific model, hardware, context window length, and benchmark methodology .

> starting point. The run also needs memory for context state, runtime buffers, and other processes. The GGUF specification describes the file format; it does not guarantee the memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 m

> memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 mean?

They name ways to encode model weights. GGUF holds those weights and metadata. The Hugging Face GGUF viewer lets you inspect a file's tensor types before downloading it.

> _M only with KV cache headroom. Then tune GPU layers Use --n-gpu-layers after the quant fits. I start with Q4_K_M when memory is tight, then test Q5_K_M or Q8_0 against the same task if they fit. I keep the smallest candidate that passes my checks. A quant name cannot tell me whether a model will extract a ticket correctly or fix a bug. Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark. Open full-size image (opens in new tab) What do Q4_K_M, Q5_K_M, and Q8_0 mean? They name ways to encode model weights. GGUF holds those weights and

> . Check actual file size, leave room for runtime memory and context, and keep the candidate that passes your acceptance checks. Why can a smaller GGUF quant run better? A smaller file can leave more memory for context or GPU offload. Measure elapsed time and correctness on your own configuration instead of inferring speed from the quant name. Running local models as coding agents? BMD checks each agent's work, so cheaper agents and local models can do more of it. Free during the beta. See BMD Hardware path Price the RTX 4090 path before you tune layers. If you are sizing local inference, compare buying the card against renting a cloud GPU for the first benchmark run. Buy RTX 4090 Used RTX 40

> le below is a test design, not a reported benchmark. Open full-size image (opens in new tab) What do Q4_K_M, Q5_K_M, and Q8_0 mean? They name ways to encode model weights. GGUF holds those weights and metadata. The Hugging Face GGUF viewer lets you inspect a file's tensor types before downloading it. A Q4_K_M filename does not mean every tensor uses exactly four bits. llama.cpp supports mixed quantization and per-tensor choices. Its quantizer documentation lists the supported formats and options. Keep the model repository and revision fixed. Changing the base model while changing the quant leaves you unable to tell which change affected the answer. Candidate When I would try it Check before 

> candidate. A GPU capacity or an unexplained quality percentage is not enough to select a file. Accompanying prompt What the prompt does: Builds a quant comparison plan from actual model files and explicit acceptance checks. Copy/paste this prompt: Copy-ready prompt Paste the exact block into your coding agent. No article chrome, no footnotes, no formatting drift. Copy prompt Select text Role: Help me plan a local GGUF comparison. Context: - Model repository and revision: [fill in] - Candidate files and their listed sizes: [fill in] - GPU, available VRAM, and host RAM: [fill in] - Context setting and expected longest input: [fill in] - Task and acceptance checks: [fill in] Task: Compare which

> TL;DR

 ▸Compare quants on the same model and task. There is no universal percentage of baseline quality for Q4\_K\_M, Q5\_K\_M, or Q8\_0.
 ▸Check the actual file size and runtime memory at your required context. GPU capacity alone does not determine which quant will fit.
 ▸Record correctness, elapsed time, and peak memory together. Keep the configuration that passes your acceptance checks.

Check my GPU →

Related guides [...] File size is only the starting point. The run also needs memory for context state, runtime buffers, and other processes. The GGUF specification describes the file format; it does not guarantee the memory needed by an inference run.

For the ticket example, I test the longest message I intend to accept. I record the context setting, peak memory, elapsed time, and whether each check passed. A short successful prompt does not prove that the long input fits. [...] Correction, September 5, 2026: This guide previously gave quality percentages and hardware speeds without measurement records. I removed those figures. The example below is a test design, not a reported benchmark.

## What do Q4\_K\_M, Q5\_K\_M, and Q8\_0 mean?

They name ways to encode model weights. GGUF holds those weights and metadata. The Hugging Face GGUF viewer lets you inspect a file's tensor types before downloading it.


## v146: source [4] SC-HyDE: Mitigating Hallucinations in Chinese Legal Question Answering via Self-Corrected Hypothetical Document Embeddings

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Furthermore, HyDE can produce hallucinating legal reference points within its latent space .

> s, this paper proposes SC-HyDE, a novel, training-free system that blends generative expansion with self-reflective filtering. First, the domain based Hypothetical Document Embeddings (HyDE) system is applied to generate an imaginative legal analysis, effectively filling out the semantic gap and restoring retrieval accuracy. Second, since HyDE can produce hallucinating legal reference points within its latent space, there is a simple module incorporated for Self-Correction Critic. This module compares the relevance of retrieved documents to the original query by using a zero-shot prompting strategy while excluding noise before the second generation stage. The proposed framework is evaluated 

> arge semantic gap between informal user queries and professional legal terminology, and the risk of retrieval noise and false information generation. To address these concerns, this paper proposes SC-HyDE, a novel, training-free system that blends generative expansion with self-reflective filtering. First, the domain based Hypothetical Document Embeddings (HyDE) system is applied to generate an imaginative legal analysis, effectively filling out the semantic gap and restoring retrieval accuracy. Second, since HyDE can produce hallucinating legal reference points within its latent space, there is a simple module incorporated for Self-Correction Critic. This module compares the relevance of re

>  Second, since HyDE can produce hallucinating legal reference points within its latent space, there is a simple module incorporated for Self-Correction Critic. This module compares the relevance of retrieved documents to the original query by using a zero-shot prompting strategy while excluding noise before the second generation stage. The proposed framework is evaluated against a sample of 588 cases from official legal datasets. The experimental results show that SC-HyDE performs well above standard RAG and vanilla HyDE levels. In particular, the method drops the Noise Rate from 88.33% to 25.06% and the Hallucination Rate from 25.68% to 13.61%, offering an effective approach for those high 

> lucination Mitigation, Hypothetical Document Embeddings, Self-Correction. Abstract Retrieval-Augmented Generation (RAG) has been cited as a potential technique for reducing halluc
...
s, this paper proposes SC-HyDE, a novel, training-free system that blends generative expansion with self-reflective filtering. First, the domain based Hypothetical Document Embeddings (HyDE) system is applied to generate an imaginative legal analysis, effectively filling out the semantic gap and restoring retrieval accuracy. Second, since HyDE can produce hallucinating legal reference points within its latent space, there is a simple module incorporated for Self-Correction Critic. This module compares the relev

>  accuracy. Second, since HyDE can produce hallucinating legal reference points within its latent space, there is a simple module incorporated for Self-Correction Critic. This module compares the relevance of retrieved documents to the original query by using a zero-shot prompting strategy while excluding noise before the second generation stage. The proposed framework is evaluated 

Retrieval-Augmented Generation (RAG) has been cited as a potential technique for reducing hallucinations in Large Language Models (LLM). However, applying RAG in the Chinese legal landscape remains a challenge due to the large semantic gap between informal user queries and professional legal terminology, and the 

> mpares the relevance of retrieved documents to the original query by using a zero-shot prompting strategy while excluding noise before the second generation stage. The proposed framework is evaluated against a sample of 588 cases from official legal datasets. The experimental results show that SC-HyDE performs well above standard RAG and vanilla HyDE levels. In particular, the method drops the Noise Rate from 88.33% to 25.06% and the Hallucination Rate from 25.68% to 13.61%, offering an effective approach for those high stakes legal consultancies where factual accuracy is a major concern. References [1] P. Lewis et al., “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in A

> Retrieval-Augmented Generation (RAG) has been cited as a potential technique for reducing hallucinations in Large Language Models (LLM). However, applying RAG in the Chinese legal landscape remains a challenge due to the large semantic gap between informal user queries and professional legal terminology, and the risk of retrieval noise and false information generation. To address these concerns, this paper proposes SC-HyDE, a novel, training-free system that blends generative expansion with self


## v147: source [8] An Introduction to Speculative Decoding for Reducing Latency in AI Inference

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** This parallel processing of draft tokens is the primary source of efficiency gain , .

> ibution. The target model’s output usually serves as the ground truth for the draft model’s training. Parallel verification The target model processes the input sequence and all draft tokens simultaneously in a single forward pass, computing probability distributions for each position. This parallel processing is the key efficiency gain, as it leverages the target model’s full computational capacity rather than leaving it underutilized during sequential generation. Thanks to the KV Cache, where the values for the original prefix have already been calculated and stored, only the new, speculated tokens incur a computational cost during this verification pass. The verified tokens are then selec

> h rejection sampling. [...] The target model processes the input sequence and all draft tokens simultaneously in a single forward pass, computing probability distributions for each position. This parallel processing is the key efficiency gain, as it leverages the target model’s full computational capacity rather than leaving it underutilized during sequential generation. Thanks to the KV Cache, where the values for the original prefix have already been calculated and stored, only the new, speculated tokens incur a [...] _\_Figure 2. The acceptance logic is the key aspect of rejection sampling during parallel verification\__

Only when a draft token matches what the target model would have ge

> is the key efficiency gain, as it leverages the target model’s full computational capacity rather than leaving it underutilized during sequential generation. Thanks to the KV Cache, where the values for the original prefix have already been calculated and stored, only the new, speculated tokens incur a [...] _\_Figure 2. The acceptance logic is the key aspect of rejection sampling during parallel verification\__

Only when a draft token matches what the target model would have generated, is it accepted. This rigorous, token-by-token validation ensures that the final output is identical to what the target model would have produced, guaranteeing that the speedups come with no loss in accuracy.

> An Introduction to Speculative Decoding for Reducing Latency in AI Inference | NVIDIA Technical Blog Technical Blog Subscribe Related Resources Data Center / Cloud English 한국어 中文 An Introduction to Speculative Decoding for Reducing Latency in AI Inference Sep 17, 2025 By Jamie Li , Chenhan Yu and Hao Guo Like Discuss (0) L T F R E AI-Generated Summary Speculative decoding pairs a large target model with a lightweight draft mechanism to propose and verify multiple tokens per forward pass, cutting latency and boosting throughput while preserving output quality. The draft-target approach uses a separate smaller model to generate candidate tokens that the target model verifies in parallel, accep

> this logic compares the proposed probability of the draft model, P(Draft), against the actual probability of the target model, P(Target). For the first two tokens, “Brown” and “Fox,” P(Target) is higher than P(Draft), so they are accepted. However, for “Hopped,” P(Target) is significantly lower than P(Draft), indicating an unreliable prediction. When a token such as “Hopped” is rejected by the acceptance logic, it and all subsequent tokens in the draft are discarded. The process then reverts to standard autoregressive generation from the last accepted token, “Fox,” to produce a corrected token. Figure 2. The acceptance logic is the key aspect of rejection sampling during parallel verificatio

>  latency and boosting throughput while preserving output quality. The draft-target approach uses a separate smaller model to generate candidate tokens that the target model verifies in parallel, accepting the longest matching prefix through rejection sampling. EAGLE-3 eliminates the separate draft model by attaching a lightweight drafting head to the target model's internal layers, using multi-layer fused features and a dynamic draft tree to improve acceptance rates. Multi-Token Prediction in DeepSeek models employs specialized prediction heads to forecast several future tokens simultaneously, offering a similar verification-based speedup without a separate drafter. The NVIDIA TensorRT-Model

> Speculative decoding pairs a large target model with a lightweight draft mechanism to propose and verify multiple tokens per forward pass, cutting latency and boosting throughput while preserving output quality.
   The draft-target approach uses a separate smaller model to generate candidate tokens that the target model verifies in parallel, accepting the longest matching prefix through rejection sampling. [...] The target model processes the input sequence and all draft tokens simultaneously in a single forward pass, computing probability distributions for each position. This parallel processing is the key efficiency gain, as it leverages the target model’s full computational capacity rather than leaving it underutilized during sequential generation. Thanks to the KV Cache, where the values for the original prefix have already been calculated and stored, only the new, speculated tokens incur a [...] _\_Figure 2. The acceptance logic is the key aspect of rejection sampling during parallel verification\__

Only when a draft token matches what the target model would have generated, is it accepted. This rigorous, token-by-token validation ensures that the final output is identical to what the target model would have produced, guaranteeing that the speedups come with no loss in accuracy.


## v148: source [7] How to Create HNSW Index - OneUptime

**Question (hnsw):** How does the HNSW index find approximate nearest neighbours in a vector database?

**Sentence:** Specifically, at layer 0, the search explores $ef\_search$ candidates to find the best matches .

> y search: find closest node] G2 --> |Found: Node D| L1[Descend to Layer 1] L1 --> G1[Greedy search from D] G1 --> |Found: Node F| L0[Descend to Layer 0] L0 --> G0[Greedy search from F] G0 --> |Explore ef neighbors| R[Return top-k results] style Q fill:#e1f5fe style R fill:#c8e6c9 Search Algorithm Steps Enter at top layer : Start from a fixed entry point node Greedy traversal : At each layer, move to the neighbor closest to query Descend : When no closer neighbor exists, move down one layer Final search : At layer 0, explore ef_search candidates to find best matches Return results : Output the k nearest neighbors found 3. Key Parameters: M and ef HNSW has three critical parameters that contro

>  search : At layer 0, explore ef_search candidates to find best matches Return results : Output the k nearest neighbors found 3. Key Parameters: M and ef HNSW has three critical parameters that control the trade-off between build time, search speed, memory, and accuracy: Parameter Overview Parameter Phase Description Typical Range M Build Max connections per node per layer 8-64 ef_construction Build Candidate list size during index building 64-512 ef_search Search Candidate list size during query 16-512 M (Maximum Connections) M controls how many edges each node maintains in the graph. graph LR subgraph "M = 4 (Sparse)" A4((A)) --- B4((B)) A4 --- C4((C)) A4 --- D4((D)) A4 --- E4((E)) end sub

> h Trade-offs Parameter Tuning Guide Memory Estimation When to Use HNSW Common Pitfalls Benchmarking Your Index Summary 1. What is HNSW? HNSW stands for Hierarchical Navigable Small World . It is a graph-based algorithm for approximate nearest neighbor search that builds a multi-layer graph structure where: Higher layers contain fewer nodes with long-range connections (for fast global navigation) Lower layers contain more nodes with short-range connections (for preci
...
 search : At layer 0, explore ef_search candidates to find best matches Return results : Output the k nearest neighbors found 3. Key Parameters: M and ef HNSW has three critical parameters that control the trade-off between b

> lore ef_search candidates to find best matches Return results : Output the k nearest neighbors found 3. Key Parameters: M and ef HNSW has three critical parameters that control the trade-off between build time, search speed, memory, and accuracy: Parameter Overview Parameter Phase Description Typical Range M Build Max connections per node per layer 8-64 ef_construction Build Candidate list size during index building 64-512 ef_search Search Candidate list size during query 16-512 M (Maximum Connections) M controls how many edges each node maintains in the graph. graph LR subgraph "M = 4 (Sparse)" A4((A)) --- B4((B)) A4 --- C4((C)) A4 --- D4((D)) A4 --- E4((E)) end sub

Jan 30, 2026 ... HNSW s

>  (Sparse - Entry Point)" A2((A)) D2((D)) A2 --- D2 end subgraph "Layer 1 (Medium Density)" A1((A)) B1((B)) D1((D)) F1((F)) A1 --- B1 A1 --- D1 B1 --- F1 D1 --- F1 end subgraph "Layer 0 (All Vectors)" A0((A)) B0((B)) C0((C)) D0((D)) E0((E)) F0((F)) G0((G)) A0 --- B0 A0 --- C0 B0 --- C0 B0 --- D0 C0 --- E0 D0 --- E0 D0 --- F0 E0 --- G0 F0 --- G0 end A2 -.-> A1 D2 -.-> D1 A1 -.-> A0 B1 -.-> B0 D1 -.-> D0 F1 -.-> F0 Search Process flowchart TD Q[Query Vector] --> L2[Enter at Layer 2] L2 --> G2[Greedy search: find closest node] G2 --> |Found: Node D| L1[Descend to Layer 1] L1 --> G1[Greedy search from D] G1 --> |Found: Node F| L0[Descend to Layer 0] L0 --> G0[Greedy search from F] G0 --> |Explore

> wer Faster Higher Rule of thumb : Start with M=16 for most use cases. Increase for higher recall requirements. ef_construction (Build-time Candidate List) ef_construction determines how many candidates are considered when inserting each vector. ef_construction = 64: Consider 64 potential neighbors per insertion ef_construction = 200: Consider 200 potential neighbors per insertion (better quality, slower build) ef_construction Build Time Index Quality 64 Fast Good 128 Medium Better 256+ Slow Best Rule of thumb : Set ef_construction &gt;= 2 * M . Higher values improve recall but increase build time. ef_search (Query-time Candidate List) ef_search controls how many candidates to explore during 

> Jan 30, 2026 ... HNSW stands for Hierarchical Navigable Small World. It is a graph-based algorithm for approximate nearest neighbor search that builds a multi- ...
...
 is fundamental to modern AI applications: semantic search, recommendation engines, image retrieval, and RAG (Retrieval Augmented Generation) pipelines. Brute force comparison scales linearly with dataset size, making it impractical for production workloads. Enter HNSW (Hierarchical Navigable Small World), the gold standard algori


## v149: source [3] ReAct Prompting: A Strategic Look at Next-Gen LLM Interactions

**Question (react-pattern):** What is the ReAct prompting pattern for LLM agents?

**Sentence:** This explicit, step-by-step reasoning is essentially Chain-of-Thought (CoT) prompting surfaced within the agent loop, enabling the model to decompose complex goals into smaller sub-tasks and track progress .

> efine retry strategies Plan for graceful degradation Include observability tooling Track reasoning paths Monitor external calls Key Takeaways for AI Agent Development ReAct prompting isn’t just another prompt engineering technique because it allows for greater agency from the LLM itself. By structuring the interaction as a reasoning and action cycle, we’re moving closer to having AI Agents behave like humans to solve problems. The rise of ReAct prompting with tools like OpenAI’s function calling and Claude Model Context Protocol (MCP) point to a 2024 shift towards AI systems and AI Agents that can autonomously solve complex problems. Thanks for reading AI Agents, AI Engineering, & LLM System

> of-Thought or prompt like “reason about the current situation”
 Actions - a set of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting s

> et of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle.

> tion What the article covers In this article, we look at another prompting technique called ReAct prompting that helps your LLMs really understand how to reach our goal state output and further the understanding of the prompting instructions. The paper that introduced ReAct showed it to be better than chain-of-thought prompting. Unlike the latter, ReAct does not hallucinate facts as much. However, for the best results, the paper suggests combining ReAct and chain-of-thought prompting with self-consistency checks. My Thoughts Overall takeaway LLM prompting has evolved from simple input/output to chain-of-thought reasoning. Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe

> onsistency checks. My Thoughts Overall takeaway LLM prompting has evolved from simple input/output to chain-of-thought reasoning. Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work. Subscribe ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle. ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle. This prompt strategy helps combine the problem-solving step of figuring out what to do and then doing it. Rather than the human asking for the reasoning and then doing the solving themselves, this weaves the two together. General Prompt Patt

> ore closely than the traditional prompting approach. ReAct Technical Implementation The ReAct prompt requires four core components: Primary prompt instruction - main instruction for the LLM ReAct steps - reasoning and action planning Reasoning - enabled through Chain-of-Thought or prompt like “reason about the current situation” Actions - a set of action commands from which the LLM can pick This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process. For example, in a customer service context: Primary instruction: ‘Help resolve customer issues’ ReAct steps: Break down complex queries Reasoning: An

> 1. Thought (reasoning about the situation)
2. Action (deciding what to do)
3. Observation (processing results)
4. Repeat

This pattern mirrors a human’s decision-making process more closely than the traditional prompting approach.

### ReAct Technical Implementation

The ReAct prompt requires four core components: [...] Primary prompt instruction - main instruction for the LLM
 ReAct steps - reasoning and action planning
 Reasoning - enabled through Chain-of-Thought or prompt like “reason about the current situation”
 Actions - a set of action commands from which the LLM can pick

This allows the LLM to handle complex queries more effectively by breaking them down into manageable steps while maintaining context throughout the process.

For example, in a customer service context: [...] ## My Thoughts

### Overall takeaway

LLM prompting has evolved from simple input/output to chain-of-thought reasoning.

Thanks for reading AI Agents, AI Engineering, & LLM Systems! Subscribe for free to receive new posts and support my work.

ReAct prompting represents the next evolution: combining reasoning with action in a structured cycle.

ReAct prompting structures the interaction as a Reasoning (the Re) and Action (the Act) cycle.


## v150: source [1] HyDE for RAG Explained: How Hypothetical Document Embeddings Boost ...

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** This process expands a short question into a hypothetical detailed answer .

> marily carbon dioxide from fossil fuel combustion, deforestation, and industrial processes…” (detailed paragraph) The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer , then searching for documents similar to that expanded answer. 2. How HyDE Works – The Magic Behind It Let me break down HyDE’s three-step process: Query Expansion : Take your question and use an AI model to generate a detailed hypothetical document that would answer your question Embedding : Convert this hypothetical document into a vector (numerical representation) Retrieval : Search for real documen

> s page Continue reading ▸ 1. Python 0 / 85 ▸ 2. SQL 0 / 75 ▸ 3. Data Engineering 0 / 47 ▸ 4. Machine Learning 0 / 56 ▸ 5. Generative AI and NLP 0 / 111 ▼ Gen AI Ollama Tutorial Simple RAG Explained Hypothetical

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM B

> nue reading ▸ 1. Python 0 / 85 ▸ 2. SQL 0 / 75 ▸ 3. Data Engineering 0 / 47 ▸ 4. Machine Learning 0 / 56 ▸ 5. Generative AI and NLP 0 / 111 ▼ Gen AI Ollama Tutorial Simple RAG Explained Hypothetical

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with Rasa and spaCy Natural Language Processing Text Summarization Approaches for NLP – What is Tokenization in Natural Language Evaluate an LLM Build a BPE T

> blem We’re Solving Let me paint you a picture. You have a collection of documents and you ask: “What causes climate change?” Traditional search systems take your short question and try to match it against long, detailed documents. It’s like trying to find a needle in a haystack when you’re not even sure what the needle looks like. Here’s what usually happens: Your query: “What causes climate change?” (5 words) Document content: “Climate change results from increased greenhouse gas emissions, primarily carbon dioxide from fossil fuel combustion, deforestation, and industrial processes…” (detailed paragraph) The semantic gap between your short question and the detailed answer creates mismatche

>  prompt styles alternative_prompt = PromptTemplate( input_variables = [ "question" ], template = """You are an expert researcher. A student asks: ' {question} ' Write a comprehensive paragraph that fully answers this question, including: - The main answer - Supporting details - Context and background - Relevant examples Answer:""" ) Continue Reading

The semantic gap between your short question and the detailed answer creates mismatches. HyDE bridges this gap by first expanding your question into a hypothetical detailed answer, then searching for documents similar to that expanded answer.
...
to spaCy Tutorial – Complete Writeup SpaCy Text Classification – How to Train Building chatbot with 

> to generate a detailed hypothetical document that would answer your question Embedding : Convert this hypothetical document into a vector (numerical representation) Retrieval : Search for real documents that are most similar to this hypothetical document The beauty is that now you’re comparing document-to-document rather than question-to-document. Much better matches! 3. Setting Up Your Environment Before we dive into the code, let’s get everything set up. I’ll assume you have Python and VS Code ready to go. Before we start coding, let’s get all our tools ready. First, let’s install the packages we need: conda create -n rag2 python == 3 .12 conda activate rag2 pip install ipykernel pip insta


## v151: source [17] Cross-validation (statistics) - Wikipedia

**Question (k-fold-cv):** What is k-fold cross-validation, and why is it used?

**Sentence:** When K is equal to the number of observations (N) in the dataset, it becomes a specific form known as Leave-One-Out Cross-Validation (LOOCV) , .

> )]

 is that all observations are used for both training and validation, and each observation is used for validation exactly once. 10-fold cross-validation is commonly used, but in general k remains an unfixed parameter. [...] For example, setting k = 2 results in 2-fold cross-validation. In 2-fold cross-validation, the dataset is randomly shuffled into two sets d0 and d1, so that both sets are equal size (this is usually implemented by shuffling the data array and then splitting it in two). We then train on d0 and validate on d1, followed by training on d1 and validating on d0.

When k = n (the number of observations), k-fold cross-validation is equivalent to leave-one-out cross-validation.

> -exhaustive cross validation methods do not compute all ways of splitting the original sample. These methods are approximations of leave-p-out cross-validation.

#### k-fold cross-validation

[edit&action=edit&section=9 "Edit section: k-fold cross-validation")]

 is that all observations are used for both training and validation, and each observation is used for validation exactly once. 10-fold cross-validation is commonly used, but in general k remains an unfixed parameter. [...] For example, setting k = 2 results in 2-fold cross-validation. In 2-fold cross-validation, the dataset is randomly shuffled into two sets d0 and d1, so that both sets are equal size (this is usually implemented by 

> This is a type of k\l-fold cross-validation when l = k - 1. A single k-fold cross-validation is used with both a validation and test set. The total data set is split into k sets. One by one, a set is selected as test set. Then, one by one, one of the remaining sets is used as a validation set and the other k - 2 sets are used as training sets until all possible combinations have been evaluated. Similar to the k\l-fold cross validation, the training set is used for model fitting and the [...] Non-exhaustive cross validation methods do not compute all ways of splitting the original sample. These methods are approximations of leave-p-out cross-validation.

#### k-fold cross-validation

[edit&ac

> This is a type of k\l-fold cross-validation when l = k - 1. A single k-fold cross-validation is used with both a validation and test set. The total data set is split into k sets. One by one, a set is selected as test set. Then, one by one, one of the remaining sets is used as a validation set and the other k - 2 sets are used as training sets until all possible combinations have been evaluated. Similar to the k\l-fold cross validation, the training set is used for model fitting and the [...] Non-exhaustive cross validation methods do not compute all ways of splitting the original sample. These methods are approximations of leave-p-out cross-validation.

#### k-fold cross-validation

[edit&action=edit&section=9 "Edit section: k-fold cross-validation")]

 is that all observations are used for both training and validation, and each observation is used for validation exactly once. 10-fold cross-validation is commonly used, but in general k remains an unfixed parameter. [...] For example, setting k = 2 results in 2-fold cross-validation. In 2-fold cross-validation, the dataset is randomly shuffled into two sets d0 and d1, so that both sets are equal size (this is usually implemented by shuffling the data array and then splitting it in two). We then train on d0 and validate on d1, followed by training on d1 and validating on d0.

When k = n (the number of observations), k-fold cross-validation is equivalent to leave-one-out cross-validation.


## v152: source [1] How is RLHF different from DPO at a high level?

**Question (dpo):** How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

**Sentence:** Both methods can utilize the same type of human preference record, which includes a prompt (x), a chosen response ($\text{y}_w$), and a rejected response ($\text{y}_l$) .

> How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that c

> ages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that c
...
eady received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that comparison becomes a policy update. Property Classic RLHF DPO Preference data Rankings or chosen-rejected responses Chosen-rejected responses Separate reward model

> eady received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that comparison becomes a policy update. Property Classic RLHF DPO Preference data Rankings or chosen-rejected responses Chosen-rejected responses Separate reward model Yes No Policy training data Responses sampled as the policy is optimized Usually a fixed offline preference dataset Update Reinforcement-learning objective, often PPO Pairwise classification-style loss Reference policy Usually used through a KL penalty Used directly in the preference loss Main systems challenge Coordinating rollout, re

> s relative odds of the chosen response compared with the rejected response, measured against the same odds under the reference policy. This is more specific than increasing the chosen response likelihood alone. The parameter (\beta) sets the scale of this preference logit and comes from the KL-regularized derivation. It needs to be tuned together with the learning rate, data, and number of training steps. The frozen reference policy anchors the update. Some later preference methods remove or alter this reference term, but standard DPO includes it. Standard DPO is an offline method. The preference pairs are fixed before training, so the policy does not have to generate fresh responses inside 

> olicy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages....
...
How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use 

> to a loss over response pairs. For policy (\pi_\theta), frozen reference policy (\pi_{\text{ref}}), and scale (\beta), the standard DPO loss is [ \mathcal{L} {\text{DPO}} = -\log \sigma \left( \beta \left[ \log \frac{\pi \theta(y_w \mid x)} {\pi_{\text{ref}}(y_w \mid x)} - \log \frac{\pi_\theta(y_l \mid x)} {\pi_{\text{ref}}(y_l \mid x)} \right] \right). ] The response probabilities are sequence probabilities, usually represented as sums of token log probabilities. Training increases the policy’s relative odds of the chosen response compared with the rejected response, measured against the same odds under the reference policy. This is more specific than increasing the chosen response likelih

> Classic reinforcement learning ... generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages....
...
How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes th


## v153: source [7] Get 3× Faster LLM Inference with Speculative Decoding Using the Right Draft Model

**Question (speculative-decoding):** How does speculative decoding speed up LLM text generation?

**Sentence:** Speculative decoding addresses this bottleneck by employing a "draft-then-verify" paradigm, inspired by speculative execution in computing , , .

>  through: How speculative decoding works and when it helps Why acceptance rate is the performance bottleneck Our benchmarks with vLLM, SGLang, and EAGLE 3 Why training a custom draft model is helpful for real-world speedups What is speculative decoding # Speculative decoding is an inference-time optimization technique that speeds up LLM token generation without sacrificing output quality. It’s inspired by the concept of speculative execution, where operations are computed in parallel ahead of time and discarded if unneeded. This technique builds on two key observations about LLM inference : LLM inference is memory-bound . Hardware like GPUs can perform hundreds of trillions of operations per

> ier to predict than others. Many next tokens are obvious from context and can be easily handled by a small model. To take advantage of these facts, speculative decoding uses a draft-then-verify paradigm: Draft model: A smaller, faster model proposes a draft sequence of tokens. Target model: The original larger model verifies the draft’s tokens at once and decides which to accept. Note: This draft-then-verify idea was first introduced by Stern et al. (2018) , and later extended into a statistically grounded technique called speculative sampling by DeepMind . Speculative decoding is the application of speculative sampling to inference from autoregressive models, like transformers. Here is how 

> Stern et al. (2018), and later extended into a statistically grounded technique called speculative sampling by DeepMind. Speculative decoding is the application of speculative sampling to inference from autoregressive models, like transformers.

Here is how it works in more details:

1. The draft model proposes the next `k` tokens based on the current context.
2. The target model then verifies these tokens in parallel. [...] To take advantage of these facts, speculative decoding uses a draft-then-verify paradigm:

 Draft model: A smaller, faster model proposes a draft sequence of tokens.
 Target model: The original larger model verifies the draft’s tokens at once and decides which to accept.

> fers a solution. By having a small draft model predict several tokens in advance, and letting a larger target model verify them in parallel, you can accelerate the token generation process. In practice, however, we found speculative decoding only delivers the expected speedup if the draft model’s distribution matches closely with the target model. The key is using the right draft model for your workload, which in many real-world cases means training one on your own data. In this post, we’ll walk through: How speculative decoding works and when it helps Why acceptance rate is the performance bottleneck Our benchmarks with vLLM, SGLang, and EAGLE 3 Why training a custom draft model is helpful 

> me and discarded if unneeded. This technique builds on two key observations about LLM inference : LLM inference is memory-bound . Hardware like GPUs can perform hundreds of trillions of operations per second, but their memory bandwidth is much lower. That means these chips often have unused compute capacity while waiting on memory. For transformer-based LLMs, they can only perform a few operations per byte of memory read during inference, which means compute is underutilized. Some tokens are easier to predict than others. Many next tokens are obvious from context and can be easily handled by a small model. To take advantage of these facts, speculative decoding uses a draft-then-verify paradi

> edIn X Join our community GitHub Discord Forum

Speculative decoding offers a solution. By having a small draft model predict several tokens in advance, and letting a larger target model verify them in parallel, you can accelerate the token generation process. [...] > Note: This draft-then-verify idea was first introduced by Stern et al. (2018), and later extended into a statistically grounded technique called speculative sampling by DeepMind. Speculative decoding is the application of speculative sampling to inference from autoregressive models, like transformers.

Here is how it works in more details:

1. The draft model proposes the next `k` tokens based on the current context.
2. The tar

> Speculative decoding offers a solution. By having a small draft model predict several tokens in advance, and letting a larger target model verify them in parallel, you can accelerate the token generation process. [...] > Note: This draft-then-verify idea was first introduced by Stern et al. (2018), and later extended into a statistically grounded technique called speculative sampling by DeepMind. Speculative decoding is the application of speculative sampling to inference from autoregressive models, like transformers.

Here is how it works in more details:

1. The draft model proposes the next `k` tokens based on the current context.
2. The target model then verifies these tokens in parallel. [...] To take advantage of these facts, speculative decoding uses a draft-then-verify paradigm:

 Draft model: A smaller, faster model proposes a draft sequence of tokens.
 Target model: The original larger model verifies the draft’s tokens at once and decides which to accept.


## v154: source [10] Better RAG with HyDE - Hypothetical Document Embeddings - Zilliz Learn

**Question (hyde):** What is HyDE (Hypothetical Document Embeddings) in retrieval?

**Sentence:** Zero-Shot Performance HyDE is particularly impactful in zero-shot dense retrieval settings where no relevance labels, explicit relevance judgments, or in-domain tuning data are available .

> y enabling retrieval systems that can generalize across tasks and domains without relying on explicit relevance supervision. Performing document retrieval without prior training on task-specific data can minimize the training overhead and lower the cost of dataset creation. This blog will cover the details of a zero-shot retrieval method, Hypothetical Document Embeddings (HyDE) , which outperforms unsupervised and fine-tuned dense retrievers. Later, the blog will also implement the HyDE method using OpenAI and the Milvus vector database . What are Hypothetical Document Embeddings (HyDE)? HyDE, or Hypothetical Document Embeddings, is a retrieval method that uses "fake" (hypothetical) document

> es to feed the brain: Paper: Precise Zero-Shot Dense Retrieval without Relevance Labels Paper: Zero-Shot Retrieval with Search Agents and Hybrid Environments Blog: Five Most Efficient Approaches to Enhancing Your RAG Pipeline Paper: BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models Haziqa Sajid | Freelance Technical Writer Digital Storytelling for Data, AI, B2B & SaaS Copy as Markdown Ask ChatGPT Ask Claude On this page What are Hypothetical Document Embeddings (HyDE)? How the HyDE Approach Works Step-by-Step Guide for Implementing HyDE in Python with Milvus How HyDE Improves Retrieval Augmented Generation (RAG) Applications Challenges and Limitations of

> rnative to traditional sparse methods based on term frequency in information retrieval . These models have obtained state-of-the-art results on datasets and tasks where large training sets are available. However, extensive labeled datasets are not always available or suitable due to restrictions on use. Moreover, these datasets often do not encompass the full spectrum of real-world search scenarios, limiting their effectiveness. Zero-shot methods , therefore, aim to transcend these limitations by enabling retrieval systems that can generalize across tasks and domains without relying on explicit relevance supervision. Performing document retrieval without prior training on task-specific data 

> ch for something, the system finds real documents that best match this hypothetical answer, even if they don't match the exact words in your search. HyDE aims to capture the intent behind your query, ensuring that the retrieved documents are contextually relevant. The HyDE retrieval offers several benefits: Zero-Shot Retrieval : It effectively retrieves relevant documents without needing relevant labels or prior training on specific datasets. Generative Approach : Generating hypothetical documents captures relevance patterns even if the details are inaccurate. Versatility : It performs well across various tasks, such as web search, question answering, and fact verification, and supports mult

> gnificance is also important for natural language processing (NLP) as it finds relevant documents without prior training or labels. It uses hypothetical documents to capture relevance and excels in tasks like web search and question answering across multiple languages. This article also presents a simple step-by-step implementation of HyDE in Python using OpenAI and Milvus. To learn more details about HyDE, read this academic paper . Additional Resources Here are some further exploration resources to feed the brain: Paper: Precise Zero-Shot Dense Retrieval without Relevance Labels Paper: Zero-Shot Retrieval with Search Agents and Hybrid Environments Blog: Five Most Efficient Approaches to En

> ts captures relevance patterns even if the details are inaccurate. Versatility : It performs well across various tasks, such as web search, question answering, and fact verification, and supports multiple languages. The upcoming section will detail the in-depth workings of HyDE. How the HyDE Approach Works Before jumping to the working of HyDE, let’s see what problem it solves: Problem: In traditional dense retrieval methods, we typically encode queries and documents into single-vector representations— embeddings . Then, we conduct data retrieval by searching for the approximate nearest neighbors (ANN) in this high-dimensional vector space. Dense retrieval models, generally based on neural n

> Solution: The HyDE solution combines the strengths of generative large language models (LLMs) and contrastive encoders. At the core of HyDE is generating hypothetical answers to queries using a large language model; these answers are then embedded into a vector space. This approach allows for effective retrieval of actual documents based on their similarity to the generated hypothetical documents, bypassing the need for task-specific training data. Let’s see the architecture and understand it [...] HyDE enables zero-shot retrieval by generating hypothetical documents.
 HyDE combines generative LLMs and contrastive encoders for effective retrieval.
 HyDE outperforms traditional and some fine-tuned models across various tasks.
 HyDE improves RAG pipelines by optimizing document queries and handling vague questions. [...] The vector embedding of the hypothetical document is used to search against pre-encoded real document embeddings in the corpus.
 Documents are retrieved based on their similarity to the hypothetical document’s vector.

Following the process, the most similar real documents are returned as the retrieval results.

Next, let’s implement HyDE in Python.

## Step-by-Step Guide for Implementing HyDE in Python with Milvus

I break down this guide into the following steps:

### 1. Setup and Imports


## v155: source [1] RoPE vs. absolute positional embeddings

**Question (rope):** What is rotary position embedding (RoPE), and why do many LLMs use it?

**Sentence:** Rotary Position Embedding (RoPE) is a sophisticated positional encoding technique widely adopted in modern Large Language Models (LLMs) to inject sequence order information into the attention mechanism .

> RoPE vs. absolute positional embeddings Skip to main content Index RoPE , short for rotary position embeddings , encodes position by rotating query and key vectors inside self-attention. Learned absolute positional embeddings take a more direct approach. They learn one vector for every position and add it to the token embedding before the first transformer block. RoPE became common in modern LLMs because it gives the query-key interaction a useful relative-position structure and avoids a fixed learned position table. It can evaluate position indices beyond those used during training, although this alone does not guarantee that the model will work well at longer lengths. The learned absolute 

>  to new context lengths. Actual extrapolation still depends on the frequencies, training lengths, scaling method, and evaluation task. For the broader motivation, see Why do transformers need positional information? . The FAQ What architectural changes turned GPT-style models into Llama-style models? places RoPE alongside the other GPT-to-Llama component changes. The original method was introduced in the RoFormer paper .

RoPE became common in modern LLMs because it gives the query-key interaction a useful relative-position structure and avoids a fixed learned position table. It can evaluate position indices beyond those used during training, although this alone does not guarantee that the m

> -aware scaling, and YaRN adjust the RoPE frequencies for a longer target context. Continued training on longer sequences can help the model adapt as well. The exact scaling recipe is part of the model configuration, and the same label “RoPE” can therefore describe models with different long-context behavior. RoPE does not change the quadratic cost of full attention. It adds inexpensive elementwise rotations, while the query-key matrix and the attention probabilities still grow with sequence length. It also does not reduce KV-cache size. During autoregressive generation, implementations usually rotate a key using its position ID before storing it in the cache. Incorrect position IDs, especial

> . The position table has shape maximum context length by embedding dimension . GPT-2 small, for example, has 1,024 position vectors of width 768, which adds 786,432 parameters. The table is easy to understand and cheap to use. It also creates a hard architectural boundary. Position 1,024 has no row in a table that ends at position 1,023. Increasing the table size solves the tensor-shape problem but leaves the new rows untrained. An implementation has to initialize, interpolate, or learn them through additional training. The model may also have learned behavior tied to the absolute indices it observed during pretraining. RoPE moves the position operation from the model input into attention. W

> osition \(t\) and a pair-specific frequency: \[q'_t = R_t q_t, \qquad k'_t = R_t k_t.\] The values are usually left unchanged. Attention then uses the dot product between a rotated query at position \(m\) and a rotated key at position \(n\): \[(R_m q_m)^\mathsf{T}(R_n k_n) = q_m^\mathsf{T} R_{n-m} k_n.\] The second form follows from the rotation matrices. It shows why RoPE is associated with relative position. The positional term in the attention score depends on the offset \(n-m\), including its direction, rather than requiring a separately learned vector for every absolute slot. The rotated query and key still have position-specific phases, so describing RoPE as purely relative would be sl

> s direction, rather than requiring a separately learned vector for every absolute slot. The rotated query and key still have position-specific phases, so describing RoPE as purely relative would be slightly misleading. Property Learned absolute embeddings RoPE Applied to Token embeddings before the first block Queries and keys in attention Position parameters One learned vector per supported position Usually none Relative offset in the query-key score Must be learned from the added vectors Built into the rotation identity Positions beyond the configured table Undefined until the table is extended Angles can be computed, but quality is not guaranteed Attention complexity Unchanged Unchanged R

> RoPE became common in modern LLMs because it gives the query-key interaction a useful relative-position structure and avoids a fixed learned position table. It can evaluate position indices beyond those used during training, although this alone does not guarantee that the model will work well at longer lengths.

The learned absolute approach used by GPT-2 can be written as

\[h\_t = E\_{\text{token}}(x\_t) + P\_t.\] [...] The move from GPT-2-style absolute embeddings to RoPE is therefore a change in how attention represents position. RoPE supplies relative-offset structure without a learned position table and is easier to adapt to new context lengths. Actual extrapolation still depends on the frequencies, training lengths, scaling method, and evaluation task. [...] RoPE moves the position operation from the model input into every attention layer. Within each attention head, adjacent query and key features are treated as two-dimensional pairs. A rotation matrix \(R\_t\) turns each pair by an angle determined by position \(t\) and a channel-specific frequency:

\[q'\_t = R\_t q\_t, \qquad k'\_t = R\_t k\_t.\]


## v156: source [5] BM25’s other parameter - WTF is k3?

**Question (bm25):** What is BM25, and what do its k1 and b parameters control?

**Sentence:** A higher `k1` means term frequency saturates more slowly, giving more weight to documents with many occurrences of a term .

> BM25’s other parameter - WTF is k3? Don't fill this out if you're human: Doug's search blog and newsletter Subscribe Learn more Check your email to confirm your subscription back home BM25’s other parameter - WTF is k3? March 6th, 2026 You may know BM25 lets you tune two parameters: k1: how quickly to saturate document term frequency’s contribution b: how much to bias towards below average length docs What you may NOT know is there is another parameter k3 What does k3 do? It handles repeated query terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So f

> ry terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So for the query, “Best dog toys for rambunctious dog” Lucene engines count dog twice Terrier, with k3=8, would count in 1.8 times: ((8 + 1) * 2) / (8 + 2) = 18 / 10 = 1.8 Which is right? For traditional search queries, we ignore k3. A few keywords usually don’t have repeated terms. In today’s question answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signup

> or humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear

> ne ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

> answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signups available here ​ ​ ​ This is part of Doug’s Daily Search tips - subscribe here Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents Learn the latest AI search skills with the authors of AI-Powered Search . Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky

# BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parame

> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! *This is part of Doug’s Daily Search tips - subscribe here*. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of *AI-Powered Search*. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.


## v157: source [7] In RAG on a single document, use only reranker?

**Question (cross-encoder-rerank):** What does a cross-encoder reranker add to a retrieval pipeline?

**Sentence:** Rerankers are utilized after the initial embedding search and BM25 retrieval as a more expensive stage .

> tokens each) from the manual, followed by a reranking model and the actual chat model. The PDF isn't particularly big (400 pages), and the speed by which the textpieces are processed by the reranker made me think whether I could omit the embedding vector search (and skip the
...
0 Johannes Schaub - litb 175 5 1 Answers 1 3 In many RAG setups, the initial embedding search often combined with Okapi BM25 retrieval and ranking is used as a TF-IDF based fast filtering stage to quickly narrow down the top-K candidate set from a large corpus, which not only saves computational time but also helps remove obviously irrelevant chunks before the more expensive reranking stage often employing a cross-en

> chat model. The PDF isn't particularly big (400 pages), and the speed by which the textpieces are processed by the reranker made me think whether I could omit the embedding vector search (and skip the BM25 step that I was planning to add), but instead let the reranker visit all the split text pieces each time a query occurs. I've never seen that mentioned anywhere and I'm not sure whether it's a good idea at all. large-language-models word-embedding information-retrieval asked Mar 22 '25 at 21:40 Johannes Schaub - litb 175 5 1 Answers 1 3 In many RAG setups, the initial embedding search often combined with Okapi BM25 retrieval and ranking is used as a TF-IDF based fast filtering stage to qui

> 0 Johannes Schaub - litb 175 5 1 Answers 1 3 In many RAG setups, the initial embedding search often combined with Okapi BM25 retrieval and ranking is used as a TF-IDF based fast filtering stage to quickly narrow down the top-K candidate set from a large corpus, which not only saves computational time but also helps remove obviously irrelevant chunks before the more expensive reranking stage often employing a cross-encoder transformer such as fine-tuned BERT or RoBERTa. Even in a small corpus like yours, the BM25 ranking stage can serve as an extra filter with low false-negatives high recall performance to boost accuracy by discarding clearly irrelevant chunks before the more expensive rerank

> yours, the BM25 ranking stage can serve as an extra filter with low false-negatives high recall performance to boost accuracy by discarding clearly irrelevant chunks before the more expensive rerank

...to
...
chat model. The PDF isn't particularly big (400 pages), and the speed by which the textpieces are processed by the reranker made me think whether I could omit the embedding vector search (and skip the BM25 step that I was planning to add), but instead let the reranker visit all the split text pieces each time a query occurs. I've never seen that mentioned anywhere and I'm not sure whether it's a good idea at all. large-language-models word-embedding information-retrieval asked Mar 22 '

>  efficiency and quality as your data grows and business morphs. Reranking all 400 or so chunks for every query is computationally expensive and slow compared to first retrieving a subset such as top-50 via BM25 and reranking those. Most rerankers like Cohere and BGE are designed to process 10–100 candidates. answered Mar 23 '25 at 07:35 cinch 11,420 3 9 19

...to
...
chat model. The PDF isn't particularly big (400 pages), and the speed by which the textpieces are processed by the reranker made me think whether I could omit the embedding vector search (and skip the BM25 step that I was planning to add), but instead let the reranker visit all the split text pieces each time a query occurs. I'v

> e think whether I could omit the embedding vector search (and skip the BM25 step that I was planning to add), but instead let the reranker visit all the split text pieces each time a query occurs. I've never seen that mentioned anywhere and I'm not sure whether it's a good idea at all. large-language-models word-embedding information-retrieval asked Mar 22 '25 at 21:40 Johannes Schaub - litb 175 5 1 Answers 1 3 In many RAG setups, the initial embedding search often combined with Okapi BM25 retrieval and ranking is used as a TF-IDF based fast filtering stage to qui
...
In RAG on a single document, use only reranker? - Artificial Intelligence Stack Exchange In RAG on a single document, use onl


## v158: source [5] Pandas 2.0 is going live, and Apache Arrow will replace Numpy, and ...

**Question (pandas-arrow):** What does pandas 2.0 add with its PyArrow-backed data types?

**Sentence:** Dates and Times: It provides superior support for dates and times, including types for date-only or time-only data, and various precisions (e.g., seconds, milliseconds) and sizes (32 bits, 64 bits) .

> Reddit

It has better support for dates and time, including types for date-only or time-only data, different precision (e.g. seconds, milliseconds, etc.)


## v159: source [6] Transformer (deep learning)

**Question (flash-attention):** How does FlashAttention speed up attention in transformers?

**Sentence:** It achieved around a 2-fold speedup compared to the original FlashAttention , , .

> mechanism to feedforward networks , which are easy to parallelize, and achieved SOTA result in textual entailment with an order of magnitude fewer parameters than LSTMs. [ 33 ] One of its authors, Jakob Uszkoreit, suspected that attention without recurrence would be sufficient for language translation, thus the title "attention is all you need". [ 34 ] That hypothesis was against conventional wisdom at the time, and even his father Hans Uszkoreit , a well-known computational linguist, was skeptical. [ 34 ] In the same year, self-attention (called intra-attention or intra-sentence attention ) was proposed for LSTMs. [ 35 ] On 2017-06-12, the original (100M-parameter) encoder–decoder transform

> rning rate should linearly scale up from 0 to maximal value for the first part of the training (usually recommended to be 2% of the total number of training steps), before decaying again. A 2020 paper found that using layer normalization before (instead of after) multihead attention and feedforward layers stabilizes training, not requiring learning rate warmup. [ 53 ] This is the "pre-LN Transformer" and is more commonly used, compared to the original "post-LN Transformer". Pretrain-finetune Transformers typically are first pretrained by self-supervised learning on a large generic dataset, followed by supervised fine-tuning on a small task-specific dataset. The pretrain dataset is typically 

> e cache of a GPU, and by careful management of the blocks it minimizes data copying between GPU caches (as data movement is slow). See the page on softmax for details. An improved version, FlashAttention-2, [ 83 ] [ 84 ] [ 85 ] was developed to cater to the rising demand for language models capable of handling longer context lengths. It offers enhancements in work partitioning and parallelism, enabling it to achieve up to 230 TFLOPs/s on A100 GPUs ( FP16 / BF16 ), a 2x speed increase over the original FlashAttention. Key advancements in FlashAttention-2 include the reduction of non-matmul FLOPs, improved parallelism over the sequence length dimension, better work partitioning between GPU war

> g, Heyang; Xu, Liangliang; Chen, Xusheng; Xu, Jiang; Chen, Shuang; Feng, Hao; Wang, Chenxi; Wang, Sa (2024-01-20), Inference without Interference: Disaggregate LLM Inference for Mixed Downstream Workloads , arXiv : 2401.11181 ^ Dao, Tri; Ermon, Stefano; Fu, Dan; Ré, Christopher; Rudra, Atri (2022). "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness". Advances in Neural Information Processing Systems 35 . pp. 16344– 16359. doi : 10.52202/068431-1189 . ISBN 978-1-7138-7108-8 . ^ "Stanford CRFM" . crfm.stanford.edu . Archived from the original on 2023-07-18 . Retrieved 2023-07-18 . ^ "FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning" . P

> 8-8 . ^ "Stanford CRFM" . crfm.stanford.edu . Archived from the original on 2023-07-18 . Retrieved 2023-07-18 . ^ "FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning" . Princeton NLP . 2023-06-17. Archived from the original on 2023-07-18 . Retrieved 2023-07-18 . ^ "Introducing Together AI Chief Scientist Tri Dao, as he releases FlashAttention-2 to speed up model training and inference" . TOGETHER . Archived from the original on 2023-07-17 . Retrieved 2023-07-18 . ^ Ainslie, Joshua; Lee-Thorp, James; de Jong, Michiel; Zemlyanskiy, Yury; Lebrón, Federico; Sanghai, Sumit (2023-12-23). "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpo

> ll tokens in a sequence. Modern transformers overcome this problem, but unlike RNNs, they require computation time that is quadratic in the size of the context
...
e cache of a GPU, and by careful management of the blocks it minimizes data copying between GPU caches (as data movement is slow). See the page on softmax for details. An improved version, FlashAttention-2, [ 83 ] [ 84 ] [ 85 ] was developed to cater to the rising demand for language models capable of handling longer context lengths. It offers enhancements in work partitioning and parallelism, enabling it to achieve up to 230 TFLOPs/s on A100 GPUs ( FP16 / BF16 ), a 2x speed increase over the original FlashAttention. Key advanceme

> ...scale
...
its are conceptually distinct from the additive attention mechanism later introduced for sequence-to-sequence models. [ 16 ] Neural networks using multiplicative units were later called sigma-pi networks [ 17 ] or higher-order networks . [ 18 ] LSTM became the standard architecture for long sequence modelling until the 2017 publication of transformers. However, LSTM still used sequential processing, like most other RNNs. [ note 2 ] Specifically, RNNs operate one token at a time from


## v160: source [19] GGUF Quantization Explained: Q4_K_M vs Q8 | Acta

**Question (gguf-quants):** What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

**Sentence:** This process, while decreasing file size and often speeding up inference by reducing data movement, generally introduces some loss in model quality .

> at 2B, 9B, 27B and 500B+ Mean LLM model size in plain terms: what 2B, 9B, 27B and 500B+ parameters mean, how much RAM each needs, active parameters, and how to pick one. Ollama vs LM Studio vs llama.cpp vs vLLM: Which Local Runner Fits? Ollama vs LM Studio, plus llama.cpp, vLLM, Jan and MLX: who each local LLM runner is for, GUI vs CLI, platforms, APIs, and a simple decision list.

Quick answer: GGUF is a single-file format for running open models with llama.cpp and the apps built on it. GGUF quantization shrinks a model by storing each weight in fewer bits: Q8\_0 uses about 8, Q5\_K\_M about 5, Q4\_K\_M about 4 to 5. Fewer bits mean a smaller, faster file with some quality loss. For most la

> antization shrinks a model by storing each weight in fewer bits: Q8\_0 uses about 8, Q5\_K\_M about 5, Q4\_K\_M about 4 to 5. Fewer bits mean a smaller, faster file with some quality loss. For most laptops, Q4\_K\_M is the sensible first pick. [...] Q and a number is the base bit width. Q4 is about 4 bits, Q8 about 8.
 K means a "k-quant", the newer block scheme. The Hugging Face docs describe Q4\_K as super-blocks of 8 blocks, each holding 32 weights, which works out to 4.5 bits per weight.
 S, M or L at the end is the recipe size: small, medium or large. A Q4\_K\_M file isn't all 4-bit. It keeps some of the more sensitive parts of the model at higher precision, so it's a little bigger and 

> GGUF Quantization Explained: Q4_K_M vs Q8 | Acta Skip to content Quick answer: GGUF is a single-file format for running open models with llama.cpp and the apps built on it. GGUF quantization shrinks a model by storing each weight in fewer bits: Q8_0 uses about 8, Q5_K_M about 5, Q4_K_M about 4 to 5. Fewer bits mean a smaller, faster file with some quality loss. For most laptops, Q4_K_M is the sensible first pick. The first time you open the "Files and versions" tab of a GGUF repo on Hugging Face, it looks like someone sneezed on a keyboard. Q2_K, Q3_K_S, IQ3_XXS, Q4_K_M, Q5_K_S, Q6_K, Q8_0, sometimes twenty files for one model, ranging from a couple of gigabytes to something that won't fit o

> hat does GGUF quantization actually do? A model is billions of numbers, called weights. In the original release each weight is usually stored in 16 bits. Quantization stores them in fewer bits by rounding them to a smaller set of values. The trick that makes this work is grouping. Instead of rounding each weight on its own, the quantizer splits weights into small blocks and stores one scale per block, plus a short code for each weight. When the model runs, the runner multiplies the codes back up by their scale. You lose some precision, but neighbouring weights tend to be similar, so the loss is smaller than you'd guess. The payoff is size. Rough arithmetic: file size is about parameters time

>  by their scale. You lose some precision, but neighbouring weights tend to be similar, so the loss is smaller than you'd guess. The payoff is size. Rough arithmetic: file size is about parameters times bits per weight, divided by 8. An 8B model at 16 bits is around 16 GB. At about 4.5 bits per weight it's closer to 4.5 GB, before overhead. That's the difference between "won't load" and "runs fine" on a 16 GB laptop. What do Q4_K_M, Q5 and Q8 mean? Read the name left to right: Q and a number is the base bit width. Q4 is about 4 bits, Q8 about 8. K means a "k-quant", the newer block scheme. The Hugging Face docs describe Q4_K as super-blocks of 8 blocks, each holding 32 weights, which works ou

> al. Use it if you have the memory and want to rule quantization out as a cause of problems. Q6_K and Q5_K_M: hard to tell apart from Q8 in normal use. A good choice when you have some headroom. Q4_K_M: the usual sweet spot. Noticeably smaller, and for summarizing, rewriting and Q&A over your own text, most people can't spot the difference. Q3 and below: the model gets sloppier. Details drop, instructions get ignored more often, and in my experience long documents suffer first. One rule of thumb I trust: a bigger model at Q4 usually beats a smaller model at Q8 when both files are about the same size. If a 14B Q4_K_M fits, try it before settling for an 8B Q8_0. For more on what parameter count

> Quick answer: GGUF is a single-file format for running open models with llama.cpp and the apps built on it. GGUF quantization shrinks a model by storing each weight in fewer bits: Q8\_0 uses about 8, Q5\_K\_M about 5, Q4\_K\_M about 4 to 5. Fewer bits mean a smaller, faster file with some quality loss. For most laptops, Q4\_K\_M is the sensible first pick. [...] Q and a number is the base bit width. Q4 is about 4 bits, Q8 about 8.
 K means a "k-quant", the newer block scheme. The Hugging Face docs describe Q4\_K as super-blocks of 8 blocks, each holding 32 weights, which works out to 4.5 bits per weight.
 S, M or L at the end is the recipe size: small, medium or large. A Q4\_K\_M file isn't all 4-bit. It keeps some of the more sensitive parts of the model at higher precision, so it's a little bigger and a little better than Q4\_K\_S. [...] The payoff is size. Rough arithmetic: file size is about parameters times bits per weight, divided by 8. An 8B model at 16 bits is around 16 GB. At about 4.5 bits per weight it's closer to 4.5 GB, before overhead. That's the difference between "won't load" and "runs fine" on a 16 GB laptop.

## What do Q4\_K\_M, Q5 and Q8 mean?

Read the name left to right:

