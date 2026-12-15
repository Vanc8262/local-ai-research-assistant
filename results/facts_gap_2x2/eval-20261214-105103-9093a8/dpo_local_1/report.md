# How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Reinforcement Learning from Human Feedback (RLHF) using Proximal Policy Optimization (PPO) is categorized as a reward-based method that first learns a reward model and then applies actor-critic algorithms [3]. In contrast, Direct Preference Optimization (DPO) is categorized as a reward-free method that does not require learning an explicit reward model [3]. Conversely, DPO optimizes preferences directly against a reference policy without utilizing an explicit RL loop [6]. While PPO involves updating the policy based on on-policy rollouts and a learned reward model, DPO provides a token-wise characterization of response quality derived from sparse sentence rewards [4]. DPO is described as simpler and stable for modest budgets, whereas PPO is noted as more flexible but heavier to tune [6]. PPO is characterized by heuristic motivation and ad-hoc handling of KL-divergence constraints, leading to issues like reward oscillations, entropy collapse, value function drift, and sudden policy divergence [5]. SAFE, a proposed improvement over PPO, addresses these stability issues by distinguishing high-entropy exploration from low-entropy mode collapse and adjusting penalties dynamically based on reward velocity [5]. Existing methods like PPO and DPO suffer from the limitation that their optimal solutions are highly task-dependent, making them not robust to out-of-distribution tasks [7]. To address this, Self-Improving Robust Preference Optimization (SRPO) casts the problem as a self-improvement process formulated as a min-max objective that aims at joint optimization of a self-improvement policy and a generative policy in an adversarial fashion [9]. This approach ensures the solution is independent of the training task, thereby making it robust to task changes [9]. Offline DPO methods face challenges regarding strategical exploration of the environment compared to online approaches [2]. Some frameworks propose iterative versions of DPO specifically for online settings while suggesting multi-step rejection sampling strategies for offline scenarios [2]. A hybrid framework integrates DPO and PPO where DPO's token-wise characterization is incorporated into a subsequent PPO training stage to improve performance [4].

## Sources

[1] Highest Voted 'rlhf' Questions  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/tagged/rlhf
[2] Iterative Preference Learning from Human Feedback: Bridging Theory and Practice for RLHF under KL-Constraint  
    http://arxiv.org/abs/2312.11456v4
[3] Is DPO Superior to PPO for LLM Alignment? A Comprehensive Study  
    https://huggingface.co/papers/2404.10719
[4] DPO Meets PPO: Reinforced Token Optimization for RLHF  
    http://arxiv.org/abs/2404.18922v4
[5] SAFE: Stable Alignment Finetuning with Entropy-Aware Predictive Control for RLHF  
    https://huggingface.co/papers/2602.04651
[6] xiuqi-zhu/dpo-ppo-rlhf-reward-modeling  
    https://github.com/xiuqi-zhu/dpo-ppo-rlhf-reward-modeling
[7] [2406.01660v2] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660v2
[8] tsushanth/rlhf-lab  
    https://github.com/tsushanth/rlhf-lab
[9] [2406.01660] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660
