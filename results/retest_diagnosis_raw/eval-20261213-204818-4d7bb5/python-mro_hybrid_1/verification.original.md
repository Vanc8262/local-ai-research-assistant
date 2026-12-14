# Citation check

- Claims: 15
- Citation coverage: 93% (1 uncited)
- Citation accuracy: 93% (13 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 23 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited, 1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **uncited** Python decides which parent class to search first (and the subsequent search path) by adhering to a specific set of rules and constraints defined by the C3 algorithm: 
- **partial** (0 of 1 sources) A child class is always checked before any of its parent classes . [14]
  - [14] partial. the decider doubts it (p 0.78, confidence 0.25); The passage explicitly states this rule as part of the Method Resolution Order.
- **supported** (1 of 2 sources) It ensures that base classes are extended consistently across the hierarchy without conflicting instructions . [16][18]
  - [16] unsupported. The passages describe the C3 algorithm's rules and an example but do not contain the specific sentence claiming that it 'ensures that base classes are extended consistently across the hierarchy without conflicting instructions'.
  - [18] supported. The passage explicitly states that the C3 algorithm merges parent MROs to ensure consistent order and avoid conflicts.
- **supported** (2 of 3 sources) If multiple parent classes share a common ancestor (forming a "diamond" shape), the C3 algorithm ensures that the shared ancestor is visited only *after* all of its subclasses have been checked, and it appears only once at the end of the MRO list (just before `object`) . [6][7][10]
  - [6] supported. The passage explicitly states that the shared ancestor moves to the end of the MRO list to solve the diamond inheritance problem.
  - [7] supported. The passage explicitly confirms that the shared ancestor appears only once at the end of the MRO list in a diamond inheritance scenario using the C3 algorithm.
  - [10] unsupported. The provided text explains that the C3 algorithm avoids repeating classes and ensures consistency, but it never states that a shared ancestor is visited after all its subclasses.
- **supported** (2 of 3 sources) You can inspect this final search path at any time by calling `ClassName.__mro__` or `ClassName.mro()` . [1][13][14]
  - [1] unsupported. The provided text explains what __mro__ is but does not mention the ClassName.mro() method or the ability to inspect it at any time.
  - [13] supported. The passage explicitly states that the MRO can be inspected using both the __mro__ attribute and the mro() method, matching the claim exactly.
  - [14] supported. The source explicitly states that both ClassName.mro() and ClassName.__mro__ can be used to inspect the MRO.
