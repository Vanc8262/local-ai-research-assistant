# How do mixture-of-experts language models decide which experts process each token?

Mixture-of-Experts (MoE) language models use a routing mechanism (often called a gating network) to decide which experts process each token [3, 5, 12]. Depending on the routing paradigm implemented, this decision is made through one of two primary approaches: **Token-Choice Routing** or **Expert Choice Routing** [1, 3, 15].

### 1. Token-Choice Routing (The Default Approach)
In the vast majority of production MoE systems (such as Mixtral, DeepSeek, and Qwen), **token-choice routing** is utilized [1, 4, 16]. This strategy works dynamically for each token via the following steps:
* **Scoring:** The router (typically a small linear layer followed by a softmax function) takes a token’s hidden-state representation and multiplies it by a learned weight matrix to produce a score or probability distribution across all available experts [1, 3, 5, 6].
* **Selection:** The model selects the top-$k$ experts with the highest scores or probabilities for that specific token [1, 5, 7]. In most systems, $k$ is set to 1 or 2 (though some modern architectures may activate up to 8) [1, 3, 4, 5].
* **Execution & Mixing:** Only the selected $k$ experts process the token independently, while all other experts remain idle [3, 4, 8]. The outputs of the chosen experts are then combined into a weighted sum using the router's normalized scores as mixing weights [3, 4, 7].

While intuitive, token-choice routing has a notable vulnerability known as "expert collapse" or load-imbalancing, where all tokens might disproportionately route to a small subset of "favorite" experts, leaving others underutilized [8, 16].

### 2. Expert Choice Routing (An Alternative Paradigm)
To naturally resolve load-balancing issues without requiring auxiliary loss functions, Zhou et al [1][3]. (2022) proposed **Expert Choice routing** [1, 3].
* **Flipping the Direction:** Instead of tokens choosing which experts they want to visit, **each expert selects the top-$k$ tokens** it wants to process from a given batch based on a token-to-expert score matrix [1, 2, 3, 11].
* **Consequences:** This guarantees that every expert receives an even, predetermined capacity of tokens by construction, eliminating dropped-token buffer overflows and load-balancing tuning [1, 3, 19]. However, the trade-off is that per-token compute becomes variable, as individual tokens might be processed by zero, one, or multiple experts depending on how many experts happen to select them [2, 19].

## Sources

[1] Inside Mixture-of-Experts: How Modern LLMs Actually Work  
    https://thegenacademy.substack.com/p/inside-mixture-of-experts-how-modern
[2] Inside Mixture-of-Experts: How Modern LLMs Actually Work  
    https://thegenacademy.substack.com/p/inside-mixture-of-experts-how-modern
[3] Mixture of Experts Routing: How MoE Models Decide Which Experts Fire  
    https://scihub101.com/ai/mixture-of-experts-moe-explained
[4] What is a mixture of experts model? - Vercel  
    http://vercel.com/i/mixture-of-experts
[5] What is Mixture of Experts (MoE) and How Does It Work?  
    https://outcomeschool.com/blog/mixture-of-experts
[6] Mixture of Experts: How Trillion-Parameter AI Models Run Efficiently - Meshkat Shariat Bagheri  
    https://meshkatshb.github.io/posts/2026/08/mixture-of-experts-moe
[7] What Is Mixture of Experts (MoE)? How Modern LLMs Get Efficient | AI Weekly  
    https://aiweekly.co/learning-ai/generative-ai/what-mixture-experts-moe-how-modern-llms-get-efficient
[8] Mixture-of-Experts — Nlp Large Language Models · Fermi  
    https://fermi.ai/wiki/cs-nlp-mixture-of-experts
[9] Mixture of Experts: The Architecture Behind Modern Large Language Models | Dr. Vinayaka Jyothi  
    https://vinayakajyothi.com/blog/2026-01-29-mixture-of-experts-architecture
[10] Mixture of Experts (MoE): Meaning in LLMs  
    https://www.buildfastwithai.com/ai-glossary/mixture-of-experts
[11] https://deepgram.com/blog/mixture-of-experts-ml-model-guide.md  
    https://deepgram.com/blog/mixture-of-experts-ml-model-guide.md
[12] Day 17: 21 Days of Building a Small Language Model: Mixture of Experts  
    https://www.linkedin.com/pulse/day-17-21-days-building-small-language-model-mixture-experts-lakhera-3lqdc
[13] Understanding Mixture of Experts in Deep Learning | VE3 Blog  
    https://ve3.global/blog/understanding-mixture-of-experts-in-deep-learning
[14] What is mixture of experts (MoE)? How it works | sakuttoAI  
    https://sakutto.ai/en/articles/mixture-of-experts
[15] Mixture of Experts: Sparse Activation Architecture for Large Language Models | Faculty of Information Technology  
    https://fit.neu.edu.vn/en/post/mixture-of-experts-sparse-activation-architecture-for-large-language-models
[16] Mixture of Experts  
    https://cs.cmu.edu/~aditirag/teaching/15780S26_files/Lecture19.pdf
[17] Medium  
    https://generativeai.pub/mixture-of-experts-60504e24b055
[18] Router chooses experts per token | Mixture Of Experts Beginner Course | The Neural Base  
    https://theneuralbase.com/mixture-of-experts/learn/beginner/router-chooses-experts-per-token
[19] Mixture-of-Experts with Expert Choice Routing  
    https://research.google/blog/mixture-of-experts-with-expert-choice-routing
