# Citation check

- Claims: 18
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 89% (16 supported, 2 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 29 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) The foundational way CPython manages memory is through reference counting. [2] (inherited)
  - [2] partial. the model's quote is not in the source: The text explicitly states that 'maintaining reference counters' is the primary mechanism for memory management in CPython.
- **partial** (0 of 1 sources) Every object in Python maintains a count of how many references point to it . [2]
  - [2] partial. the model's quote is not in the source: The source explicitly states that CPython maintains a reference counter for every object.
- **supported** (1 of 2 sources) Even if the entire group of objects becomes completely unreachable from the user's program, their internal reference counts remain at least `1` because they point to each other. [1][2] (inherited)
  - [1] supported. The source explicitly states that objects in a cycle retain at least one internal reference, preventing their counts from reaching zero.
  - [2] unsupported. The source states that unreachable objects have their reference counts changed to GC_TENTATIVELY_UNREACHABLE, implying they are treated as having zero external references, whereas the claim asserts they remain at least 1.
