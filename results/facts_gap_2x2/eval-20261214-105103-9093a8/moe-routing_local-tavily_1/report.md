# How do mixture-of-experts language models decide which experts process each token?

An MoE layer replaces a single feed-forward network with many parallel expert networks and a lightweight router that decides which experts process each token [1]. The router takes a token's hidden-state vector and multiplies it by a learned weight matrix to produce one score per expert [2]. These scores pass through a softmax function to become a probability distribution over all experts [3]. The router then keeps only the top K experts by score and discards the rest [2]. Most production systems use k=1 or k=2, meaning either the single highest-scoring expert or the two highest-scoring experts are activated [3]. The final output is a weighted sum of the selected experts' outputs, where the weights are the softmax probabilities of the chosen experts [17].

In this approach, every expert is guaranteed to select exactly a fixed number of tokens, enforcing perfect load balance by construction [2]. Recent architectures also utilize shared experts that run on every token while the router selects additional routed experts based on the token's content [23]. DeepSeek-V3 specifically uses per-expert sigmoid gating where each expert's score is computed independently, allowing a token to select multiple relevant experts without forced competition [24].

The router scores all experts using the token's full surrounding context rather than just the token identity itself [10]. This decision is made fresh at every layer and for every token, so the same word can go to different pairs of experts in different layers [4]. Load balancing mechanisms like Router Z-Loss are used to penalize extreme logit values and prevent the router from consistently sending most tokens to only a few experts [15].

## Sources

[1] Mixture-of-Experts — Nlp Large Language Models · Fermi  
    https://fermi.ai/wiki/cs-nlp-mixture-of-experts
[2] Mixture of Experts Routing: How MoE Models Decide Which Experts Fire  
    https://scihub101.com/ai/mixture-of-experts-moe-explained
[3] Inside Mixture-of-Experts: How Modern LLMs Actually Work  
    https://thegenacademy.substack.com/p/inside-mixture-of-experts-how-modern
[4] What is mixture of experts (MoE)? How it works | sakuttoAI  
    https://sakutto.ai/en/articles/mixture-of-experts
[5] Understanding Mixture of Experts in Deep Learning | VE3 Blog  
    https://ve3.global/blog/understanding-mixture-of-experts-in-deep-learning
[6] Mixture-of-Experts (MoE) in NLP: Scaling Without Exploding Costs – Spot Intelligence  
    https://spotintelligence.com/2026/04/09/mixture-of-experts-moe
[7] What is a mixture of experts model? - Vercel  
    http://vercel.com/i/mixture-of-experts
[8] Mixture of Experts Models Explained  
    https://www.youtube.com/watch?v=sp20kFqd4ac
[9] Mixture of Experts: The Architecture Behind Modern Large Language Models | Dr. Vinayaka Jyothi  
    https://vinayakajyothi.com/blog/2026-01-29-mixture-of-experts-architecture
[10] Mixture-of-Experts Architecture: The Secret Behind Modern Frontier AI Models in 2026  
    https://www.fourfoldai.com/post/mixture-of-experts-architecture-the-secret-behind-modern-frontier-ai-models-in-2026
[11] Inside Mixture of Experts - by Rubab Atwal  
    https://deeplearningdispatch.substack.com/p/inside-mixture-of-experts
[12] Mixture of Experts (MoE): Architectures, Applications, and Implications for Scalable AI  
    https://www.linkedin.com/pulse/mixture-experts-moe-architectures-applications-scalable-sidd-tumkur-7pbbe
[13] Designing MoE Gating Networks  
    https://apxml.com/courses/mixture-of-experts/chapter-2-advanced-moe-architectures/designing-gating-networks
[14] Sparse Mixture-of-Experts Routing | AI Tutorial | Next Electronics  
    https://next.gr/ai/deep-learning-theory/sparse-mixture-of-experts-routing
[15] Mixture of Experts LLM: Advanced Techniques Explained in 2026 | Label Your Data  
    https://labelyourdata.com/articles/llm-fine-tuning/mixture-of-experts-llm
[16] What Is Mixture of Experts (MoE)? How Modern LLMs Get Efficient | AI Weekly  
    https://aiweekly.co/learning-ai/generative-ai/what-mixture-experts-moe-how-modern-llms-get-efficient
[17] Mixture of experts - Learn AI  
    https://ai.miraheze.org/wiki/Mixture_of_experts
[18] Day 17: 21 Days of Building a Small Language Model: Mixture of Experts  
    https://www.linkedin.com/pulse/day-17-21-days-building-small-language-model-mixture-experts-lakhera-3lqdc
[19] https://deepgram.com/blog/mixture-of-experts-ml-model-guide.md  
    https://deepgram.com/blog/mixture-of-experts-ml-model-guide.md
[20] What is Mixture of Experts (MoE)? | AI Glossary | Inference Systems  
    https://inferensys.com/glossary/sovereign-artificial-intelligence-infrastructure/self-hosted-large-language-models/mixture-of-experts-moe
[21] Mixture of Experts: How Sparse Routing Scales Language Models — Brink Data Science  
    https://www.brinkdatascience.com/blog/mixture-of-experts-sparse-routing
[22] What is Mixture of Experts (MoE) in Large Language Models?  
    https://www.machinoai.in/concepts/large-language-models/what-is-mixture-of-experts-moe-in-large-language-models
[23] What Is Mixture of Experts (MoE)? How Modern LLMs Get Efficient | AI Weekly  
    https://aiweekly.co/learning-ai/generative-ai/what-mixture-experts-moe-how-modern-llms-get-efficient
[24] What Is Mixture of Experts (MoE)? How Modern LLMs Get Efficient | AI Weekly  
    https://aiweekly.co/learning-ai/generative-ai/mixture-of-experts
[25] Explaining the Mixture-of-Experts (MoE) Architecture in Simple Terms | by Gregory Zem | Medium  
    https://medium.com/@mne/explaining-the-mixture-of-experts-moe-architecture-in-simple-terms-85de9d19ea73
[26] How Mixture of Experts (MoE) Scales Model Parameters  
    https://huggingface.co/blog/zhangchitc/how-mixture-of-experts-scales-model-parameters
[27] What is Mixture of Experts (MoE) and How Does It Work?  
    https://outcomeschool.com/blog/mixture-of-experts
[28] Mixture of Experts (MoE): Meaning in LLMs  
    https://www.buildfastwithai.com/ai-glossary/mixture-of-experts
