# Citation check

- Claims: 24
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (24 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 6 (decider errors: 0 of 58 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 4 sources) RLHF with PPO: Operates as a multi-stage pipeline . [1][2][7][13]
  - [1] supported. The table explicitly states that RLHF (PPO) operates as a 3-stage pipeline.
  - [2] supported. The passage describes PPO-based RLHF as a multi-stage process involving fitting a reward model followed by reinforcement learning.
  - [7] unsupported. The source explicitly states that traditional RLHF uses PPO while DPO removes the RL training loop, contradicting the claim that 'RLHF with PPO' operates as a multi-stage pipeline.
  - [13] partial. the decider doubts it (p 0.55, confidence 0.01); The passage describes the classical RLHF process involving multiple stages (reward model training followed by PPO optimization), which aligns with the 'multi-stage pipeline' claim.
- **supported** (1 of 4 sources) First, it trains a separate, explicit reward model on human preference data . [1][2][7][13]
  - [1] unsupported. The source explicitly states that DPO does not require training a separate reward model, contradicting the claim.
  - [2] supported. The passage confirms that PPO-based RLHF involves fitting a separate reward model before optimization.
  - [7] unsupported. The source explicitly states that DPO removes the need to train a separate reward model, which contradicts the claim.
  - [13] partial. the decider doubts it (p 0.02, confidence 0.85); The passage explicitly states that DPO avoids fitting a separate reward model, supporting the claim.
- **supported** (1 of 4 sources) Second, it runs a reinforcement learning loop (using PPO) to optimize the language model against that reward model . [1][2][7][13]
  - [1] unsupported. The source states that RLHF involves three pipeline stages including SFT and PPO, while DPO is a single-stage process that does not use a separate reward model or run a reinforcement learning loop.
  - [2] supported. The passage explicitly states that PPO-based RLHF involves running reinforcement learning against a separately learned reward model.
  - [7] unsupported. The source explicitly states that DPO removes the reinforcement learning loop and requires no PPO, whereas the claim asserts that it runs this loop.
  - [13] partial. the decider doubts it (p 0.01, confidence 0.90); The passage explicitly describes the traditional RLHF process involving a reward model and reinforcement learning optimization, which matches the claim.
- **supported** (1 of 3 sources) This requires maintaining and running multiple models simultaneously in memory during training, including the policy, the reward model, a value function/critic, and a reference model . [1][3][10]
  - [1] unsupported. The source states that DPO does not require maintaining separate reward and value models simultaneously in memory like RLHF/PPO.
  - [3] supported. The source explicitly states that RLHF requires maintaining these specific models in memory during training.
  - [10] unsupported. The source states that DPO requires only the policy and a frozen reference model, explicitly noting 'no separate reward model needed', which contradicts the claim that four models must be maintained simultaneously.
- **supported** (2 of 4 sources) Consequently, it reduces training to a single, direct fine-tuning stage using a binary classification-style cross-entropy loss . [1][2][4][12]
  - [1] supported. The table explicitly states that DPO reduces the pipeline to a single fine-tuning stage and utilizes a standard cross-entropy-style loss.
  - [2] supported. The text confirms DPO trains directly on preference pairs using a classification-style loss without an intermediate reward model, matching the claim.
  - [4] unsupported. The passages describe DPO as treating preference as classification but do not mention reducing training to a 'single' stage or specifying the use of 'binary classification-style cross-entropy loss'.
  - [12] partial. the model's quote is not in the source: The source explicitly states that DPO involves two stages (SFT and DPO Fine-tuning) and uses a supervised learning approach with a binary classification-like loss, matching the claim.
- **supported** (3 of 4 sources) During training, the policy dynamically generates fresh responses (rollouts) at each step, which are then scored by the reward model . [1][5][8][13]
  - [1] unsupported. The source states that DPO trains offline on a fixed dataset, whereas the claim describes an online process where the policy dynamically generates fresh responses at each step.
  - [5] supported. The passage explicitly states that PPO generates fresh responses during training, which matches the claim about dynamic generation.
  - [8] supported. The passage explicitly states that during RLHF/PPO training, the system generates fresh rollouts during training and uses a reward model to score them.
  - [13] supported. The passage explicitly states that during training, the policy samples new outputs (fresh rollouts).
