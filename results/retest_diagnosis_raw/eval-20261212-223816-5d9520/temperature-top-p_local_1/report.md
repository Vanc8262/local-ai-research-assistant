# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

Large Language Models (LLMs) generate text by sampling the next token from a probability distribution over the vocabulary at each decoding step [2], [3], [4].

**Temperature Sampling**
Temperature is a crucial hyperparameter that controls the trade-off between exploration and exploitation during text generation [1]. Sampling temperature directly controls the exploration–exploitation trade-off by modulating policy entropy [7]. High temperatures encourage diverse but noisy outputs [1]. Conversely, low temperatures produce focused outputs but may cause premature convergence [1]. Scaling logits by a large temperature can increase the entropy of scores [8].

**Top-p (Nucleus) Sampling**
Popular sampling methods, such as top-p (nucleus sampling), often struggle to balance quality and diversity [2], [3]. Specifically, these methods struggle to balance coherence and creativity when using higher temperatures [4]. High temperatures can lead to incoherent or repetitive outputs [2], [3], [4].

**Adaptive Strategies**
Some frameworks propose methods to adapt temperature control, such as Temperature Adaptive Meta Policy Optimization (TAMPO), which recasts temperature control as a learnable meta-policy [1]. Another approach, Introspective LLM, is a hierarchical reinforcement learning framework that learns to control sampling temperature during generation [7].

## Sources

[1] Temperature as a Meta-Policy: Adaptive Temperature in LLM Reinforcement Learning  
    http://arxiv.org/abs/2602.11779v1
[2] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    http://arxiv.org/abs/2407.01082v8
[3] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    https://proceedings.iclr.cc/paper_files/paper/2025/hash/afa5f124e36bed5cc2125067005d43f5-Abstract-Conference.html
[4] Min P Sampling: Balancing Creativity and Coherence at High Temperature  
    https://huggingface.co/papers/2407.01082
[5] Beyond the Hivemind: Escaping LLM Homogeneity via Meta-Persona Anchoring and Sequential Temperature Scaling  
    http://arxiv.org/abs/2608.02618v1
[6] Evaluating Financial LLM Architectures on Consumer GPUs: Model Comparison and Temperature-Based Hyperparameter Tuning  
    https://norma.ncirl.ie/9760/1/bugrakavdir.pdf
[7] Look Inward to Explore Outward: Learning Temperature Policy from LLM Internal States via Hierarchical RL  
    http://arxiv.org/abs/2602.13035v1
[8] Unused information in token probability distribution of generative LLM: improving LLM reading comprehension through calculation of expected values  
    http://arxiv.org/abs/2406.10267v2
