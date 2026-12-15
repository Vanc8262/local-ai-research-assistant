# How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

PPO-based RLHF trains a separate reward model from human preferences and then runs reinforcement learning against it, sampling from the model as it trains [1]. DPO skips both steps: it optimizes the policy directly on pairs of preferred and rejected answers with a simple classification-style loss [1]. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase [2]. PPO runs four model copies simultaneously: actor, critic, reference, and reward, while DPO derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely [2]. PPO requires online rollout generation and sampling, whereas DPO does not require sampling from the LM during fine-tuning [5]. The DPO paper reports that it matches or exceeds PPO-based RLHF on sentiment control, summarization, and single-turn dialogue, with simpler training [1]. Fine-tuning with DPO exceeds PPO-based RLHF in ability to control sentiment of generations, and matches or improves response quality in summarization and single-turn dialogue while being substantially simpler to implement and train [5]. A 2024 ICML study found PPO still beats DPO by ~2.5% on math and ~1.2% on general benchmarks when data quality is held fixed [7]. PPO remains the right choice for frontier model alignment where you need a learned, general-purpose reward signal for complex or multi-turn outputs [3]. PPO is the right choice when you need online learning from a reward signal [1]. DPO is the right choice for style, tone, instruction-following, and safety alignment where preference pairs can be collected [2]. DPO holds roughly 112 GB total for a 7B model in full fine-tuning, while Full PPO requires more memory due to its additional model copies [3]. Computational cost drops by approximately 50-70% for comparable quality [4]. DPO centers the learning process around human-labeled data, aligning outputs more naturally with human expectations [6]. DPO eliminates the need for sampling from the LM during fine-tuning or performing significant hyperparameter tuning [5]. PPO involves designing the reward function and tuning hyperparameters like the KL penalty, requiring specialized expertise and significantly more compute power compared to simpler fine-tuning methods [6]. Online and offline RLHF methods such as PPO and DPO have been highly successful in aligning AI with human preferences, despite suffering from fundamental limitations regarding task-dependence and lack of innate self-improvement mechanisms at inference time [9]. Hybrid approaches that combine both methods at different stages of training are becoming common, with teams deciding which preference optimization method handles which stage of their training pipeline [4]. RTO innovatively integrates Direct Preference Optimization (DPO) and PPO, incorporating token-wise characterization of response quality into subsequent PPO training stages [8]. SRPO proposes a self-improving robust preference optimization framework that is completely robust to changes in the task [10]. Modern reasoning RL is shifting from expensive PPO-style pipelines toward cheaper, critic-free, group-relative, and preference-based methods like DPO, GRPO, DAPO, GSPO, ARPO, and VPO [11].

## Sources

[1] DPO vs PPO: RLHF Methods Compared (2026) - aquanode.io  
    https://www.aquanode.io/blog/dpo-vs-ppo
[2] DPO vs PPO: Which RLHF Algorithm to Use for Production LLM Alignment ...  
    https://www.spheron.network/blog/dpo-vs-ppo-rlhf-algorithm-production-llm-alignment/
[3] DPO vs PPO: Which RLHF Algorithm to Use for Production LLM Alignment ...  
    https://www.spheron.network/blog/dpo-vs-ppo-rlhf-algorithm-production-llm-alignment/
[4] RLHF vs DPO in 2026: Production Decision Framework  
    https://datavlab.ai/post/rlhf-vs-dpo-2026-production-decision-framework
[5] [2305.18290] Direct Preference Optimization: Your Language Model is ...  
    https://arxiv.org/abs/2305.18290
[6] Simplifying Alignment: From RLHF to Direct Preference Optimization (DPO)  
    https://huggingface.co/blog/ariG23498/rlhf-to-dpo
[7] RL for LLMs in 2026: From PPO to DPO to GRPO to Multi-Agent RL  
    https://shivu-agr.medium.com/rl-for-llms-in-2026-from-ppo-to-dpo-to-grpo-to-multi-agent-rl-1c00e1dacba7
[8] [2404.18922] DPO Meets PPO: Reinforced Token Optimization for RL…  
    https://arxiv.org/abs/2404.18922
[9] [2406.01660] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660
[10] [2406.01660v2] Self-Improving Robust Preference Optimization  
    https://arxiv.org/abs/2406.01660v2
[11] GRPO, DPO & RLVR Explained: Reasoning RL Methods in 2026  
    https://www.turingpost.com/p/reasoning-rl-in-2026
[12] 2026 LLM RL Landscape: From PPO to Agentic RL - besthub.dev  
    https://www.besthub.dev/articles/2026-llm-rl-landscape-from-ppo-to-agentic-rl-algorithms-trade-offs-selection-guide-4c8b9a735078
