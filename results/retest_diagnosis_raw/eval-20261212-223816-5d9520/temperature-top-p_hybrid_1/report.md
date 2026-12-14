# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

Temperature and top-p (nucleus) sampling are two distinct controls used in the LLM decoding pipeline to change how a model selects its next token from raw scores (logits) [1, 2]. They operate at different stages and perform fundamentally different mathematical functions [1, 2, 6].

### 1. Temperature Sampling
Temperature works by scaling the raw logits before they are converted into probabilities by the softmax function [1, 2, 14].
* **The Mechanism:** Every logit is divided by a temperature value ($T$) [1, 15].
* **When $T < 1$ (Lower Temperature):** Dividing by a fraction magnifies the numerical gaps between logits [4, 14]. This sharpens the probability distribution, causing the top-ranked tokens to capture a much larger share of the probability mass, making the output more deterministic and predictable [1, 4, 7]. As $T$ approaches 0, the distribution collapses entirely onto the single highest-scoring token, resulting in greedy decoding [1, 15].
* **When $T > 1$ (Higher Temperature):** Dividing by a number greater than 1 compresses the gaps between logits and flattens the distribution [1, 4, 14]. Probability spreads outward toward lower-ranked tokens in the long tail, increasing creativity or randomness [5, 17].
* **Key Characteristic:** Temperature never completely eliminates any token; even under low temperatures or in long tails, every token retains a non-zero, albeit minuscule, probability [5, 15].

### 2. Top-P (Nucleus) Sampling
Top-p, or nucleus sampling, is a dynamic truncation method that acts *after* temperature has shaped the distribution [1, 3, 10].
* **The Mechanism:** The model sorts all vocabulary tokens by probability in descending order and calculates their cumulative sum [6, 10, 13]. It retains only the smallest set of tokens—the "nucleus"—whose cumulative probabilities add up to the threshold $p$ (e.g., $p = 0.90$ for 90% of the mass) [14].
* **Dynamic Truncation:** Everything falling outside this cumulative threshold is completely discarded (assigned a probability of zero and made ineligible for selection) [1, 6]. The size of this candidate pool adapts dynamically to the model's confidence: when the model is confident, a few top tokens quickly reach $p$ (making the nucleus tiny), but when the model is uncertain, probability is spread across many tokens, forcing the nucleus to expand automatically [2, 5, 29].

### How They Interact
Because most stacks apply temperature *before* top-p filtering, the two parameters are deeply intertwined [1, 3, 25].
* Temperature reshapes the probability landscape first, and top-p then cuts across whatever distribution it receives [1, 12].
* Raising the temperature flattens the distribution, which means it takes more tokens to reach the cumulative probability threshold $p$, effectively widening the nucleus and allowing the model to consider a larger pool of candidates [1, 3, 8]. Conversely, lowering the temperature sharpens the distribution so aggressively that the top token may single-handedly fulfill the $p$ threshold, rendering top-p largely redundant [20, 25].

## Sources

[1] Temperature vs Top-p in LLMs, Measured | DevToolLab Blog  
    https://devtoollab.com/blog/temperature-vs-top-p
[2] Temperature, Top-P, Top-K Explained | MemX  
    https://memx.app/blog/llm-temperature-top-p-top-k-sampling
[3] What is Top-p (nucleus) sampling? | GenAI & LLMs | CalibreOS  
    https://www.calibreos.com/decoder/top-p-nucleus-sampling
[4] How do temperature, top-k, and top-p sampling control LLM generation? — NLP & LLMs interview question & answer — datarekha  
    https://datarekha.com/interview/nlp-llm/temperature-top-k-top-p-sampling
[5] Temperature vs Top-p vs Top-k: How LLM Sampling Actually Works  
    https://dreaming.press/posts/temperature-vs-top-p-vs-top-k-llm-sampling.html
[6] Temperature vs. Top-P Sampling — Concept Explainer | EngineersUniverse  
    https://engineersuniverse.com/studios/ai/concept-explainers/temperature-vs-top-p-sampling
[7] Temperature and Nucleus Sampling (Top P) | Text Generation (Beam Search, Sampling, Decoding) - System Overflow  
    https://www.systemoverflow.com/learn/ml-nlp-systems/text-generation/temperature-and-nucleus-sampling-top-p
[8] Demystifying LLM Temperature: The Math Behind the Magic of Token Sampling | TechScribr  
    https://techscribr.github.io/posts/llm-temperature
[9] Sampling Parameters in Production: The Tuning Decisions Nobody Explains  
    https://tianpan.co/blog/2026-04-18-sampling-parameters-production-temperature-top-p-tuning
[10] Temperature and Top-P: The Creativity Knobs - Signal & Syntax  
    https://tomarcher.io/posts/temperature-top-p-creativity-knobs
[11] Nucleus Sampling (Top-p) for LLM Decoding | Ultralytics  
    https://www.ultralytics.com/glossary/nucleus-sampling
[12] Top-P (Nucleus Sampling) Explained Visually | How LLMs Choose the Next Token  
    https://www.youtube.com/watch?v=W5IFGN4F88A
[13] LLM Sampling, Demystified: Temperature, Top-k, Top-p, Min-p and Repetition Penalty - DEV Community  
    https://dev.to/shrsv/llm-sampling-demystified-temperature-top-k-top-p-min-p-and-repetition-penalty-4pkh
[14] Temperature and Top-P: AI Sampling & Min-P Guide (2026)  
    https://aiagentskit.com/blog/temperature-top-p-ai
[15] LLM Temperature, Top-p, Top-k and Min-p Explained  
    https://iotdigitaltwinplm.com/llm-sampling-explained-temperature-top-k-top-p-nucleus-min-p-and-repetition-penalties-for-production
[16] Top-p - Nucleus Sampling  
    https://systems-analysis.info/eng/Top-p_sampling
[17] Temperature, Top-K, and Top-P Sampling — LLM Concepts — Brain Drip  
    https://braindrip.blog/courses/llm-concepts/07-inference-and-deployment/sampling-strategies
[18] Top-p vs Top-k Sampling in LLMs, Explained | AI/TLDR  
    https://ai-tldr.dev/learn/llm-fundamentals/sampling-and-hallucination/top-p-vs-top-k
[19] GitHub - akaiserg/inference-parameters-example: Implementation demonstrating how temperature, top-p (nucleus sampling), and top-k sampling parameters transform raw logits into probability distributions for text generation. Includes mathematical explanations and visual examples of each sampling strategy. · GitHub  
    https://github.com/akaiserg/inference-parameters-example
[20] What Is Top-p Sampling | Arize AI  
    https://arize.com/glossary/top-p-sampling
[21] Top-p - Nucleus Sampling  
    https://systems-analysis.ru/eng/Top-p_sampling
[22] Temperature, Top-P, Top-K: LLM Sampling Parameters | AI/TLDR  
    https://ai-tldr.dev/learn/llm-apis/api-basics/sampling-parameters-explained
[23] Temperature vs Top-P vs Top-K (and Models That Ignore Them) | Prompt Architects  
    https://prompt-architects.com/blog/48-temperature-top-p-top-k-explained
[24] Temperature and Top-p (LLM) | AI Engineer Roadmap  
    https://www.algomindset.com/ai-roadmap/llm/temperature-and-top-p
[25] What Is Top-p Sampling | Arize AI  
    https://arize.com/glossary/top-p-sampling
[26] LLM Temperature Top P and Top K: Sampling Explained | SevyDevy  
    https://www.sevydevy.com/learn/llm-temperature-top-p
[27] Temperature, top-k, and top-p sampling  
    https://sebastianraschka.com/faq/docs/temperature-topk-topp-sampling.html
[28] LLM Temperature, Top-P, and Top-K Explained: With Python Simulations - machinelearningplus  
    https://machinelearningplus.com/gen-ai/llm-temperature-top-p-top-k-explained
[29] Temperature, Top-P, Top-K in LLMs: Complete Sampling Guide 2026 | explainx.ai Blog  
    https://www.explainx.ai/blog/what-is-temperature-top-p-top-k-llm-sampling-2026
