# Citation check

- Claims: 17
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 82% (14 supported, 3 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 21 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) Every time an object is created, assigned, passed to a function, or added to a container (like a list), its reference count increases. [4] (inherited)
  - [4] partial. the decider doubts it (p 0.15, confidence 0.39); The source states that the reference count changes whenever a reference is added or removed.
- **partial** (0 of 1 sources) Conversely, when a reference goes out of scope, is deleted using `del`, or is reassigned, the reference count decreases . [4]
  - [4] partial. The source states that references being removed changes the count but does not specify that this happens when a reference goes out of scope, is deleted using `del`, or is reassigned.
- **partial** (0 of 1 sources) Limitation: Reference counting alone cannot handle reference cycles (or circular references), which occur when two or more objects point to each other (e.g., Object A points to Object B, and Object B points to Object A) . [1]
  - [1] partial. the model's quote is not in the source: The source explicitly states that reference counting fails to handle circular references and provides the exact example given in the claim.
- **supported** (1 of 2 sources) For every reference found pointing from one object in the isolated group to another, it decrements the target object's trial count , . [1][6]
  - [1] supported. The GC's trial deletion algorithm explicitly traverses internal pointers to perform the decrement.
  - [6] unsupported. The claim specifies 'trial count' while the passage uses the specific technical term 'gc_refs count'.
