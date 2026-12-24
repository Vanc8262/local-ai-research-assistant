# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (14 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 5 (decider errors: 0 of 36 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) In the vast majority of production MoE systems (such as Mixtral, DeepSeek, and Qwen), token-choice routing is utilized . [1][4][16]
  - [1] unsupported. The text lists Mixtral, DeepSeek, and Qwen as examples of production MoE models but does not explicitly state that they all utilize token-choice routing, nor does it mention 'vast majority'.
  - [4] supported. The passage explicitly confirms that these specific production MoE models utilize top-k selection routing where only a subset of experts is activated per token.
  - [16] supported. The source explicitly states that top-k token-choice routing is the dominant approach in all major MoE LLMs, listing Mixtral, DeepSeek, and Qwen as examples.
- **supported** (1 of 2 sources) To naturally resolve load-balancing issues without requiring auxiliary loss functions, Zhou et al . [1][3]
  - [1] supported. The passage explicitly states that Zhou et al.'s Expert Choice routing achieves natural load balancing without needing auxiliary losses.
  - [3] unsupported. The source states that Zhou et al. use expert-choice routing to enforce load balancing without an auxiliary loss, but it does not mention 'naturally resolve' as the specific phrasing used in the claim.
