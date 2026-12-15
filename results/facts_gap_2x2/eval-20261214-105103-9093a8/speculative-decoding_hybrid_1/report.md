# How does speculative decoding speed up LLM text generation?

Speculative decoding accelerates Large Language Model (LLM) text generation by replacing the slow, sequential, one-token-at-a-time autoregressive generation process with a collaborative "draft-and-verify" loop [1, 11, 14]. This optimization typically yields a 2 to 4 times speedup in inference time without altering the final output distribution or sacrificing text quality [4, 12, 26].

### 1. The Core Architecture: Draft and Verify
Speculative decoding uses two models [1]:
* **The Draft Model:** A much smaller, faster, and cheaper model that quickly generates a short sequence of candidate tokens (typically 3 to $K$ tokens, where $K$ is around 3 to 8) autoregressively [1, 2, 9, 16].
* **The Target Model:** The large, high-accuracy model whose answers are actually desired [1]. Instead of generating tokens sequentially, the target model processes the original context alongside all of the draft model's candidate tokens simultaneously in a **single parallel forward pass** (often utilizing causal masking) [1, 6, 11].

### 2. Why It Speeds Up Generation (Overcoming Memory Bandwidth Bottlenecks)
Standard LLM text generation is typically limited by memory bandwidth rather than raw compute [11, 26]. During standard decoding, the hardware spends most of its time moving massive model weights through memory to generate just a single token, leaving the accelerator partly idle [11, 17].

Speculative decoding exploits this idle compute capacity [1, 24]. Because checking a batch of multiple drafted tokens in a single target model pass takes roughly the same amount of time and hardware cost as generating a single token normally, every correct guess by the draft model is essentially "free" [2, 5, 10, 17]. Consequently, a single expensive forward pass of the target model can yield multiple accepted tokens instead of just one [24].

### 3. Verification and Rejection Sampling
Once the target model evaluates the candidate positions in parallel, a verification rule (typically based on rejection sampling) checks the proposed tokens from left to right against the target model's probability distributions ($p_{\text{target}}$ versus $p_{\text{draft}}$) [2, 3, 9, 17]:
* **Acceptance:** If the draft model's predictions align with what the target model would have produced, the tokens are accepted in bulk [1, 13]. Specifically, a token is accepted if the target model assigns it a sufficient probability relative to the draft model [9, 28].
* **Correction and Fallback:** At the first point of disagreement or rejection, the system halts further accepted candidate tokens [3, 17]. The target model's own prediction for that first rejected position is then used to generate a guaranteed-correct token [10, 17].

Even in the worst-case scenario—where the draft model's very first guess is completely wrong—the target model still produces one valid token for that round [5, 10]. Thus, speculative decoding is never slower than standard decoding (aside from a negligible overhead for running the draft model) [17].

### 4. Factors Influencing the Speedup
The actual performance boost depends heavily on the **acceptance rate** (the proportion of drafted tokens that the target model ultimately approves) [5, 30]:
* **High Predictability / High Acceptance:** When text is highly predictable (such as boilerplate, structured code, repetitive patterns, or factual continuations), the draft model achieves a high acceptance rate, resulting in long runs of text per cycle and maximum speedups [5, 6].
* **Low Predictability / Low Acceptance:** In open-ended reasoning or complex creative writing, the draft model's guesses are frequently rejected, causing the system to pay the overhead of drafting without receiving many tokens in return, which minimizes the performance benefit [4, 5].

## Sources

[1] What Is Speculative Decoding? Faster LLM Output | LLMs Blog  
    https://www.llms.blog/posts/what-is-speculative-decoding-faster-llm-inference
[2] What is speculative decoding? How it speeds up LLMs — Parasail  
    https://www.parasail.io/blog/what-is-speculative-decoding
[3] How Speculative Decoding Accelerates LLM Token Generation  
    https://huggingface.co/blog/prismberry-technologies/decoding-accelerates-llm-token-generation
[4] Speculative Decoding - Interactive  
    https://mbrenndoerfer.com/writing/speculative-decoding-accelerating-llm-inference
[5] What is speculative decoding? Faster LLM token generation | Decagon  
    https://decagon.ai/glossary/what-is-speculative-decoding
[6] Speculative Decoding - Making Language Models Generate Faster Without Losing Their Minds | Sifal Klioui  
    https://mosthumble.github.io/posts/Speculative-Decoding-Making-Language-Models-Generate-Faster-Without-Losing-Their-Minds
[7] What Is Speculative Decoding? | TrueFoundry  
    https://www.truefoundry.com/glossary/speculative-decoding
[8] What Is Speculative Decoding? A Practical Guide for 2026  
    https://sivaro.in/articles/what-is-speculative-decoding-a-practical-guide-for-2026
[9] Speculative Decoding: Accelerate LLM Inference with Draft Models  
    https://www.coddykit.com/blog/speculative-decoding-accelerate-llm-inference-with-draft-models-512816
[10] General Compute — What Is Speculative Decoding? How It Makes LLMs 3x Faster  
    https://www.generalcompute.com/blog/what-is-speculative-decoding-how-it-makes-llms-3x-faster
[11] Speculative Decoding Explained 2026 — ByteLedger  
    https://byteledger.vizleo.com/blog/speculative-decoding-explained-2026
[12] How Speculative Decoding Makes AI 4× Faster  
    https://www.mayhemcode.com/2025/11/how-speculative-decoding-makes-ai-4.html
[13] Medium  
    https://kargarisaac.medium.com/speculative-decoding-and-self-speculative-decoding-faster-approaches-to-large-language-model-3b84ee92d025
[14] Speculative-Decoding/README.md · theayos/0331-srp-save-ovla at 5887afe  
    https://huggingface.co/theayos/0331-srp-save-ovla/blob/5887afece36aab5be52cb2cbac339a1ea2737b05/Speculative-Decoding/README.md
[15] Speculative decoding for large language models  
    https://research.mental-momentum.ai/r/speculative-decoding-large-language-i7avlz
[16] Speculative Decoding for Faster LLM Token Generation - ML Journey  
    https://mljourney.com/speculative-decoding-for-faster-llm-token-generation
[17] Speculative Decoding Explained: Faster LLMs | Coderhouse  
    https://www.coderhouse.com/articles/what-is-speculative-decoding-why-llms-generate-faster
[18] Speculative Decoding Explained | Prompt Bites  
    https://www.promptquorum.com/prompt-bites/speculative-decoding-explained
[19] What is Speculative Decoding? — Definition & Guide | SkillVeris  
    https://skillveris.com/glossary/speculative-decoding
[20] How speculative decoding makes LLMs faster without losing accuracy | Pooja Palod posted on the topic | LinkedIn  
    https://www.linkedin.com/posts/poojapalod_speculativedecoding-inference-llm-activity-7328838861403422720-kb31
[21] Speculative Decoding - Learn AI  
    https://ai.miraheze.org/wiki/Speculative_Decoding
[22] GitHub - shanayghag/speculative-decoding: Speculative Decoding implementation based on "Accelerating Large Language Model Decoding with Speculative Sampling" paper by DeepMind, 2023 · GitHub  
    https://github.com/shanayghag/speculative-decoding
[23] What Is Speculative Decoding? | TrueFoundry  
    https://www.truefoundry.com/glossary/speculative-decoding
[24] Speculative decoding: faster LLM generation, same output  
    https://artifipedia.com/blog/what-is-speculative-decoding
[25] Speculative Decoding: A Guide With Implementation Examples  
    https://www.datacamp.com/tutorial/speculative-decoding
[26] Speculative Decoding: How It Works & vLLM Guide | Inference.net  
    https://inference.net/content/speculative-decoding
[27] How Speculative Decoding Makes AI 4× Faster  
    https://www.mayhemcode.com/2025/11/how-speculative-decoding-makes-ai-4.html
[28] Speculative Decoding for Faster LLM Token Generation - ML Journey  
    https://mljourney.com/speculative-decoding-for-faster-llm-token-generation
[29] Faster LLMs: Accelerate Inference with Speculative Decoding  
    https://www.youtube.com/watch?v=VkWlLSTdHs8
[30] Speculative Decoding: how LLMs Generate Text 2 3x Faster  
    https://www.youtube.com/watch?v=-rAMooWHQgo&vl=en
