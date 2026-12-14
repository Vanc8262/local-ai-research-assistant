# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

Temperature and top-p (nucleus) sampling change which tokens an LLM picks by altering the probability distribution and truncating the eligible token pool in two distinct, sequential stages [1], [2].

### How Temperature Changes Token Selection
Temperature modifies the model's raw output scores (logits) *before* the softmax function converts them into probabilities [1], [5]. It does this by dividing each logit by the temperature value ($T$) [11], [16]:
* **Low Temperature ($T < 1$):** A low temperature stretches the numerical gaps between scores, sharpening the distribution into a high peak [2], [9]. This concentrates probability heavily on the top-ranking tokens, starving alternatives [16]. At $T = 0$ (or near-zero), the math collapses into greedy decoding, where the model deterministically selects the single highest-probability token every time [2], [6].
* **High Temperature ($T > 1$):** A high temperature compresses the gaps between scores, flattening the distribution toward a more uniform shape [2]. This lowers the odds of the favorite and gives "long-tail," unlikely tokens a real chance of being selected, increasing diversity at the risk of incoherence [2], [6].

Temperature changes the *shape* and relative odds of the draw, but it never changes the model's underlying knowledge or vocabulary ranking (the favorite remains the favorite) [2], [9].

### How Top-p (Nucleus Sampling) Changes Token Selection
Top-p sampling acts on the probability distribution *after* temperature has already reshaped it [1], [3]. Instead of rescaling scores, top-p truncates the list of eligible candidates [2].
* **The Mechanism:** The model sorts all available vocabulary tokens by probability in descending order and walks down the list, accumulating their probabilities until the cumulative sum reaches the threshold $p$ (e.g., $p = 0.9$ for 90%) [1], [6], [7].
* **The Nucleus:** The smallest set of tokens that meets this threshold forms the "nucleus," and the model is only allowed to sample from this curated group [1], [7]. All other low-probability tokens in the tail are completely discarded and cannot be chosen [1], [10].
* **Dynamic Adaptation:** Top-p adapts dynamically to the model's confidence [5], [7]. If the model is highly confident (e.g., a single top token holds 95% of the probability), the nucleus shrinks to just that single token [6], [12]. If the model is uncertain and probability is spread across many flat choices, the nucleus automatically expands to include all of them [11], [12].
* **Limits:** A top-p of $1.0$ imposes no restriction, allowing sampling from the full distribution (though still shaped by temperature) [3, 12]. Conversely, very small values of top-p collapse sampling toward the most probable tokens [3].

### How They Interact Together
Because temperature runs first and top-p runs on its output, the two parameters are tightly coupled [1], [3]. The size of the nucleus directly depends on the temperature setting [1], [14]. For example, raising the temperature flattens the distribution, which spreads out the probability mass and widens the nucleus—allowing significantly more tokens into the pool for the same $p$ value [1], [14]. A low temperature, by contrast, can concentrate so much probability onto the top token that a generous top-p filter becomes nearly irrelevant [3].

## Sources

[1] Temperature vs Top-p in LLMs, Measured | DevToolLab Blog  
    https://devtoollab.com/blog/temperature-vs-top-p
[2] How temperature, top-k, and top-p shape an LLM's output | KbWen Blog  
    https://www.kbwen.com/llm-temperature-top-k-top-p
[3] What Is Top-p Sampling | Arize AI  
    https://arize.com/glossary/top-p-sampling
[4] Temperature vs Top-P vs Top-K (and Models That Ignore Them) | Prompt Architects  
    https://www.prompt-architects.com/blog/48-temperature-top-p-top-k-explained
[5] LLM Temperature and Top-P: What the Sampling Settings Do  
    https://www.theagentecosystem.com/blog/llm-temperature-top-p-explained
[6] Temperature, Top-P, Top-K: LLM Sampling Parameters | AI/TLDR  
    https://ai-tldr.dev/learn/llm-apis/api-basics/sampling-parameters-explained
[7] Master LLM Sampling: Temperature, Top-P Explained – Daily Bits By AI  
    https://dailybitsbyai.com/models-tech/master-llm-sampling-temperature-top-p-explained
[8] What is top-p sampling? How nucleus sampling affects LLM responses - Articles - Braintrust  
    https://www.braintrust.dev/articles/what-is-top-p-sampling
[9] LLM Temperature Top P and Top K: Sampling Explained | SevyDevy  
    https://www.sevydevy.com/learn/llm-temperature-top-p
[10] Temperature vs Top-P vs Top-K (and Models That Ignore Them) | Prompt Architects  
    https://prompt-architects.com/blog/48-temperature-top-p-top-k-explained
[11] LLM Sampling, Demystified: Temperature, Top-k, Top-p, Min-p and Repetition Penalty - DEV Community  
    https://dev.to/shrsv/llm-sampling-demystified-temperature-top-k-top-p-min-p-and-repetition-penalty-4pkh
[12] Temperature, Top-p, and Sampling Settings Explained | McTaba Labs  
    https://mctaba.com/kb/llm-temperature-top-p
[13] What is Temperature in AI? | LumiChats  
    https://lumichats.com/glossary/temperature-and-sampling
[14] Nucleus Sampling (Top-p) for LLM Decoding | Ultralytics  
    https://www.ultralytics.com/glossary/nucleus-sampling
[16] Temperature and Top-P: AI Sampling & Min-P Guide (2026)  
    https://aiagentskit.com/blog/temperature-top-p-ai
