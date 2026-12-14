# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

Temperature and top-p (nucleus) sampling are two primary controls used in sequence to determine which next token an LLM selects during text generation [2, 3]. While they work together in the sampling pipeline, they function through fundamentally different mechanisms: temperature rescales probabilities globally [1, 29], whereas top-p performs a dynamic, adaptive truncation [8, 24].

### 1. Temperature Sampling
* **Mechanism:** Temperature ($T$) is applied to the model's raw output scores (logits) *before* the softmax function is computed [6, 12]. Mathematically, every logit is divided by $T$ ($z' = z / T$) [7, 14]. It does not remove or truncate any tokens from the vocabulary; instead, it reshapes the entire probability distribution [1, 19].
* **Effect of Low Temperature ($T < 1$):** Dividing by a small number amplifies the differences between logits, creating a "sharper" or more "peaky" distribution [6, 21]. High-probability tokens receive an even greater share of the probability mass, while low-probability tokens are pushed close to zero [21]. At $T \to 0$ (greedy decoding), the model reliably picks the single most probable token, making outputs deterministic and repetitive [16, 25, 29].
* **Effect of High Temperature ($T > 1$):** Dividing by a large number dampens the gaps between logits, flattening the distribution [20, 21]. Probability mass spreads more uniformly across the vocabulary, giving weaker, less-likely candidates a significantly higher chance of selection [6, 12, 17]. This introduces creativity and variety, though excessively high temperatures risk generating incoherent text or word salad [13, 25, 26].

### 2. Top-p (Nucleus) Sampling
* **Mechanism:** Top-p sampling operates *after* temperature scaling and the softmax function have converted logits into probabilities [2, 10]. It sorts all candidate tokens in descending order of probability and walks down the list, accumulating a running total [9, 12, 26]. It keeps the minimal subset of tokens—the "nucleus"—whose cumulative probability reaches the threshold $P$ (e.g., $P = 0.9$ or $90\%$) [1, 9, 26].
* **Truncation and Renormalization:** All tokens falling outside this cumulative threshold are completely discarded and assigned a probability of zero [7, 19]. The probabilities of the surviving tokens within the nucleus are then renormalized so they sum back up to 1.0, and the final token is sampled from this reduced set [2, 10, 26].
* **Adaptability:** Unlike static methods like top-k, top-p dynamically adjusts its candidate pool based on model confidence [24, 27]:
  * *High confidence:* If a single top token holds 95% of the probability, a threshold of $P = 0.9$ requires only that single token (or very few) to satisfy the condition, tightening the selection [20, 23, 26].
  * *Low confidence:* If the probability mass is widely distributed across many plausible continuations, top-p automatically expands the nucleus to include dozens of tokens, preserving necessary creative diversity [8, 20, 26].
  * *Disabled state:* Setting $P = 1.0$ turns off top-p restriction, allowing the model to consider the full distribution (still shaped by temperature) [5, 23, 26].

### 3. How Temperature and Top-p Interact
In standard inference stacks (such as Hugging Face Transformers or vLLM), **order matters**: temperature is applied first, and top-p filtering is applied second [3, 5, 11].

Because temperature changes the shape of the probability distribution before top-p cuts it, **adjusting the temperature inadvertently affects the behavior of top-p** [3, 8, 15]:
* Raising the temperature flattens the distribution, causing the top tokens to lose individual dominance [8]. As a result, the model requires a larger number of lower-probability candidate tokens to accumulate to the $P$ threshold, automatically expanding the size of the nucleus even if the $P$ setting remains untouched [3, 8].
* Lowering the temperature sharpens the distribution so aggressively that the top token easily dominates, rendering generous top-p thresholds (like $P = 0.95$) nearly irrelevant because the nucleus collapses down to just one or two top choices [5, 14].

Because of this direct interaction, API guidance and best practices typically recommend tuning temperature first to control overall randomness, leaving top-p at a stable default (such as $0.9$ or $0.95$) to trim only the erratic long tail of unlikely tokens, and changing one parameter at a time [1, 3, 28].

## Sources

[1] Temperature vs Top-P vs Top-K (and Models That Ignore Them) | Prompt Architects  
    https://www.prompt-architects.com/blog/48-temperature-top-p-top-k-explained
[2] Top-p (Nucleus) Sampling: LLM Decoding Explained | Inference Systems  
    https://inferensys.com/glossary/large-language-model-operations/prompt-engineering-management/top-p-nucleus-sampling
[3] What is Top-p (nucleus) sampling? | GenAI & LLMs | CalibreOS  
    https://www.calibreos.com/decoder/top-p-nucleus-sampling
[4] What is top-p sampling? How nucleus sampling affects LLM responses - Articles - Braintrust  
    https://www.braintrust.dev/articles/what-is-top-p-sampling
[5] What Is Top-p Sampling | Arize AI  
    https://arize.com/glossary/top-p-sampling
[6] Temperature, top-k, and top-p sampling  
    https://sebastianraschka.com/faq/docs/temperature-topk-topp-sampling.html
[7] Rohan Paul on X: "🧠🚀 Temperature, top P, and top K sampling in language models (LLMs) when working with HuggingFace.🧠🚀

👉 **Temperature Sampling**:

Temperature sampling affects the probability distribution over the vocabulary when generating the next token. Specifically, it adjusts the https://t.co/a93c1GrQo6" / X  
    https://x.com/rohanpaul_ai/status/1745500178725941299
[8] Sampling Parameters in Production: The Tuning Decisions Nobody Explains  
    https://tianpan.co/blog/2026-04-18-sampling-parameters-production-temperature-top-p-tuning
[9] Temperature and Top-P: AI Sampling & Min-P Guide (2026)  
    https://aiagentskit.com/blog/temperature-top-p-ai
[10] Understanding Temperature and Top P in Large Language Models a Technical Deep Dive · Andreas Lundgren  
    https://lundgren.io/posts/understanding-temperature-and-top-p-in-large-language-models-a-technical-deep-dive
[11] Nucleus Sampling (Top-p) for LLM Decoding | Ultralytics  
    https://www.ultralytics.com/glossary/nucleus-sampling
[12] Temperature, top-p sampling & output quality — How LLMs Work  
    https://www.kunalganglani.com/learning-paths/ai-software-developer/aidev-llm-concepts-sampling
[13] Temperature and Nucleus Sampling (Top P) | Text Generation (Beam Search, Sampling, Decoding) - System Overflow  
    https://www.systemoverflow.com/learn/ml-nlp-systems/text-generation/temperature-and-nucleus-sampling-top-p
[14] What Is Top-p Sampling | Arize AI  
    https://arize.com/glossary/top-p-sampling
[15] LLM Sampling Parameters Explained: Intuition to Math | LDS  
    https://www.letsdatascience.com/blog/llm-sampling-temperature-top-k-top-p-and-min-p-explained
[16] LLM Sampling: Temperature, Top-p and Top-k | Vibe Engines  
    https://vibeengines.com/tools/llm-sampling-simulator
[17] Token selection strategies: Top-K, Top-P, and Temperature  
    https://peterchng.com/blog/2023/05/02/token-selection-strategies-top-k-top-p-and-temperature
[18] Top-p sampling | AI Wiki  
    https://aiwiki.ai/wiki/top_p
[19] Top-p - Nucleus Sampling  
    https://systems-analysis.ru/eng/Top-p_sampling
[20] Mastering Temperature and Top_p in Python Language Models | xbe.at  
    https://xbe.at/nlp-and-transformers/mastering-temperature-and-top-p-in-python-language-models
[21] AI Temperature & Top-P Explained: The Complete 2026 Guide  
    https://aibuzz.blog/ai-temperature-top-p-explained
[22] Text Generation - How AI Works  
    https://howaiworks.ai/glossary/text-generation
[23] Temperature, Top-p, and Sampling Settings Explained | McTaba Labs  
    https://mctaba.com/kb/llm-temperature-top-p
[24] LLM Temperature and Top-P: What the Sampling Settings Do  
    https://www.theagentecosystem.com/blog/llm-temperature-top-p-explained
[25] Temperature, Top-P, Top-K: LLM Sampling Parameters | AI/TLDR  
    https://ai-tldr.dev/learn/llm-apis/api-basics/sampling-parameters-explained
[26] Medium  
    https://medium.com@medium.com/@sisooriyakumar/llm-sampling-parameters-explained-temperature-top-k-and-top-p-a07550e3f6b3
[27] LLM Token Sampling Explained: Temperature, Top-p, Top-k | Crosscheck - Visual Bug Reporting Tool  
    https://crosscheck.cloud/blogs/how-llms-pick-words-token-sampling-explained
[28] Akshay 🚀 on X: "Temperature, top-k and top-p, clearly explained! (how an LLM picks its next token) An LLM never pick…"  
    https://x.com/akshay_pachaar/status/2118343700376101264
[29] What is Temperature in AI? | LumiChats  
    https://lumichats.com/glossary/temperature-and-sampling
