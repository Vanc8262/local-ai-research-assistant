# How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Direct Preference Optimization (DPO) and Reinforcement Learning from Human Feedback (RLHF) using Proximal Policy Optimization (PPO) represent two distinct approaches to aligning large language models (LLMs) with human preferences [1, 2].

### 1. Pipeline Complexity and the Reward Model
* **Classic RLHF with PPO:** This is a multi-stage, reward-based pipeline [4]. It typically requires first training a separate reward model (such as a Bradley-Terry reward model) using human preference data [2, 6]. Once the reward model is established, it is used to score on-policy rollouts and supply non-stationary rewards during an actor-critic optimization stage utilizing PPO [2].
* **Direct Preference Optimization (DPO):** DPO is a reward-free (or direct) optimization method [4]. Instead, DPO mathematically reparameterizes the reward function, allowing the model to optimize policy parameters directly from a static dataset of preferred and rejected completions using a cross-entropy-like loss function [8].

### 2. Training Stability and Resource Overhead
* **Classic RLHF with PPO:** PPO pipelines are notoriously touchier and heavier to tune [1, 2]. They are prone to training instabilities, such as reward hacking (where the policy exploits flaws in the reward model) and KL divergence blowups [1]. Because it involves maintaining multiple models simultaneously in memory (e.g., actor, critic, reward model, and reference model), it has a heavy computational and engineering overhead [2, 7].
* **Direct Preference Optimization (DPO):** DPO is generally considered simpler and more stable for modest budgets because it relies on standard supervised classification objectives combined with a reference policy regularization term [2, 8].

### 3. On-Policy vs. Off-Policy (Online vs. Offline) Nature
* **Classic RLHF with PPO:** PPO is an *online* reinforcement learning method [9]. It generates fresh outputs (*on-policy rollouts*) dynamically during training, which are then evaluated by the reward model [2]. This allows the model to explore new trajectories and handle fine-grained token-wise dynamics within a Markov Decision Process (MDP) framework [3].
* **Direct Preference Optimization (DPO):** DPO is traditionally classified as an *offline* preference-tuning method [9].

### Performance and Trade-offs
While DPO offers a much simpler implementation and avoids the instability hurdles of reward hacking and KL blowups [1, 2], recent comprehensive studies indicate that classic RLHF with PPO can still surpass DPO in certain competitive or complex scenarios (such as challenging code generation or complex academic benchmarks) when properly tuned [4, 5]. Consequently, hybrid or advanced frameworks are sometimes explored to bridge the gap, such as integrating DPO's token-wise insights into subsequent PPO training stages [3].

## Sources

[1] tsushanth/rlhf-lab  
    https://github.com/tsushanth/rlhf-lab
[2] xiuqi-zhu/dpo-ppo-rlhf-reward-modeling  
    https://github.com/xiuqi-zhu/dpo-ppo-rlhf-reward-modeling
[3] DPO Meets PPO: Reinforced Token Optimization for RLHF  
    http://arxiv.org/abs/2404.18922v4
[4] Is DPO Superior to PPO for LLM Alignment? A Comprehensive Study  
    https://huggingface.co/papers/2404.10719
[5] Is DPO Superior to PPO for LLM Alignment? A Comprehensive Study  
    http://arxiv.org/abs/2404.10719v3
[6] Subhans1501/neural-alignment-rlhf  
    https://github.com/Subhans1501/neural-alignment-rlhf
[7] Joyce94/LLM-RLHF-Tuning  
    https://github.com/Joyce94/LLM-RLHF-Tuning
[8] raghavc/LLM-RLHF-Tuning-with-PPO-and-DPO  
    https://github.com/raghavc/LLM-RLHF-Tuning-with-PPO-and-DPO
[9] [2406.01660v2] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660v2
[10] [2406.01660] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660
