# Citation check

- Claims: 16
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (16 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 20 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Because it involves maintaining multiple models simultaneously in memory (e.g., actor, critic, reward model, and reference model), it has a heavy computational and engineering overhead . [2][7]
  - [2] unsupported. The provided text describes PPO as 'heavier to tune' but does not mention maintaining multiple models simultaneously in memory or specific computational/engineering overhead regarding those models.
  - [7] supported. The source explicitly states that the framework simultaneously loads four models (RM, SFT, Actor, Critic), which constitutes maintaining multiple models in memory.
- **supported** (1 of 2 sources) Direct Preference Optimization (DPO): DPO is generally considered simpler and more stable for modest budgets because it relies on standard supervised classification objectives combined with a reference policy regularization term . [2][8]
  - [2] supported. The source explicitly states that DPO is simpler and stable for modest budgets.
  - [8] unsupported. The provided passages define the mathematical loss function and list available tools but do not contain text stating that DPO is simpler or more stable.
- **supported** (2 of 4 sources) While DPO offers a much simpler implementation and avoids the instability hurdles of reward hacking and KL blowups , recent comprehensive studies indicate that classic RLHF with PPO can still surpass DPO in certain competitive or complex scenarios (such as challenging code generation or complex academic benchmarks) when properly tuned . [1][2][4][5]
  - [1] unsupported. The provided text describes the project setup and stability differences but does not contain specific study results showing that PPO surpasses DPO in competitive or complex scenarios.
  - [2] unsupported. The provided text describes the repository's purpose and structure but does not contain specific findings or statements confirming that PPO surpasses DPO in complex scenarios.
  - [4] supported. The passage explicitly states that PPO can outperform DPO in specific challenging scenarios like code competitions, matching the claim.
  - [5] supported. The passage explicitly states that PPO can outperform DPO in challenging code competitions, supporting the claim about complex scenarios.
