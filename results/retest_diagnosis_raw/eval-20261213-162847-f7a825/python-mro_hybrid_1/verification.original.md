# Citation check

- Claims: 16
- Citation coverage: 94% (1 uncited)
- Citation accuracy: 93% (14 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 9 (decider errors: 0 of 39 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited, 1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) Additionally, local classes are always visited before their superclasses . [3]
  - [3] partial. the decider doubts it (p 0.05, confidence 0.70); The source explicitly states that super classes must only be visited after the local classes.
- **uncited** $$L[C(B_1, B_2, \dots, B_N)] = [C] + \text{merge}(L[B_1], L[B_2], \dots, L[B_N], [B_1, B_2, \dots, B_N])$$ 
- **supported** (1 of 3 sources) It takes the head (first element) of each parent's MRO list . [8][9][10]
  - [8] supported. Step 1 of the C3 Linearization Algorithm explicitly instructs the process to take the first element (head) of each list.
  - [9] partial. The source describes a complex, iterative merge process that starts by evaluating the heads of the parent lists rather than simply taking the head of each list.
  - [10] unsupported. The MRO algorithm described is a complex conditional selection process, not a simple action of taking the head of every parent's list.
