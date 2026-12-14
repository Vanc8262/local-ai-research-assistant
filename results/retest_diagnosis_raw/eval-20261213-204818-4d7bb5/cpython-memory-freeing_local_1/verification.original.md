# Citation check

- Claims: 17
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 82% (14 supported, 3 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0 of 17 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) Two versions of an algorithm designed to efficiently combine both approaches have been implemented to collect cycles in partially reference counted heaps . [1]
  - [1] partial. the decider doubts it (p 0.44, confidence 0.01); The passage explicitly states that two versions of the algorithm were implemented, matching the claim.
- **partial** (0 of 1 sources) Removing the lock can revoke a borrowed object, storage pointer, traversal state, or lease between acquisition and use while its owner remains alive, causing native memory errors and runtime-state corruption . [6]
  - [6] partial. the decider doubts it (p 0.21, confidence 0.26); The passage explicitly states that mutation or re-entry (which occurs when removing the GIL) causes the specific revocations and errors listed in the claim.
- **partial** (0 of 1 sources) To address concurrency issues in multi-threaded environments, a cyclic garbage collector has been designed and implemented for regions in the Pyrona project . [8]
  - [8] partial. the decider doubts it (p 0.14, confidence 0.42); The text explicitly states that a cyclic garbage collector was designed and implemented for regions within the Pyrona project.
