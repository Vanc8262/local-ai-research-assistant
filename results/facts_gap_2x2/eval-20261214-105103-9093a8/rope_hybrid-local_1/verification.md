# Citation check

- Claims: 9
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (9 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 13 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Specifically, it encodes sequence order by giving every token a new rotation angle determined by frequency components . [1][4]
  - [1] unsupported. The source states that RoPE gives tokens different rotation angles but does not mention frequency components determining these angles.
  - [4] supported. The passage explicitly states that RoPE gives every token a new rotation angle, which supports the claim.
- **supported** (1 of 2 sources) Standardization for Context Scaling: It has become a widely adopted baseline standard for encoding sequence order, making it a foundational building block for modern context scaling in LLMs . [1][5]
  - [1] supported. The source explicitly states that RoPE is a standard for encoding sequence order in LLMs, matching the core of the claim.
  - [5] unsupported. The source discusses RoPE as a key component but does not describe it as a 'widely adopted baseline standard' nor does it mention 'standardization for context scaling'.
- **supported** (0 of 5 (together) sources) Despite its popularity, research shows that standard RoPE has limitations—such as position exhaustion when encountering unseen angles during extrapolation , slow frequency bands causing activation noise or instability , and the discarding of imaginary phase information —which has inspired various modifications (such as CoPE , P-RoPE/HP-RoPE , and DoPE ) to further optimize its performance. [4][6][7][1][5]
  - [4] unsupported. The source mentions position exhaustion but does not cite limitations regarding slow frequency bands, activation noise, or discarding imaginary phase information.
  - [6] partial. The passage confirms RoPE's popularity and its limitation regarding slow frequency bands causing issues with unseen angles, but it does not mention the other claimed limitations like activation noise or discarding imaginary phase information.
  - [7] partial. The source confirms activation noise and stability issues but does not mention position exhaustion or discarding imaginary phase information.
  - [1] partial. The source confirms that standard RoPE discards imaginary phase information, but does not mention the other limitations like position exhaustion or slow frequency bands.
  - [5] partial. The source confirms RoPE limitations regarding unseen positions and the need for better semantic modeling, but does not mention the specific issues of slow frequency bands, activation noise, or discarding imaginary phase information.
  - [4+6+7+1+5] supported. The provided passages collectively confirm RoPE's limitations regarding position exhaustion, instability from slow frequency bands, discarded imaginary phase information, and explicitly name the proposed modifications P-RoPE, HP-RoPE, DaRoPE, DoPE, and CoPE.
