# Report repair

- Claims: 16 before, 13 after
- Citation coverage: 94% before, 100% after
- Citation accuracy: 93% before, 100% after
- Changes: 0 cited, 1 rewritten, 1 removed

## Changes

- **rewritten** Additionally, local classes are always visited before their superclasses .
  - now: local classes are always visited before their superclasses [3]
  - why: the decider doubts it (p 0.05, confidence 0.70); The source explicitly states that super classes must only be visited after the local classes.
- **removed** $$L[C(B_1, B_2, \dots, B_N)] = [C] + \text{merge}(L[B_1], L[B_2], \dots, L[B_N], [B_1, B_2, \dots, B_N])$$
  - why: no likely source supports it
