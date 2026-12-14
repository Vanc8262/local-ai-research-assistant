# Report repair

- Claims: 17 before, 17 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 82% before, 100% after
- Changes: 3 cited, 0 rewritten, 0 removed

## Changes

- **cited** Every time an object is created, assigned, passed to a function, or added to a container (like a list), its reference count increases.
  - now: Every time an object is created, assigned, passed to a function, or added to a container (like a list), its reference count increases [2].
  - why: The passage explicitly states that the count starts at 1 upon creation and increments upon assignment of a new reference.
- **cited** Conversely, when a reference goes out of scope, is deleted using `del`, or is reassigned, the reference count decreases .
  - now: Conversely, when a reference goes out of scope, is deleted using `del`, or is reassigned, the reference count decreases [10].
  - why: The source explicitly states that when references are deleted or go out of scope, the reference count decreases.
- **cited** Limitation: Reference counting alone cannot handle reference cycles (or circular references), which occur when two or more objects point to each other (e.g., Object A points to Object B, and Object B points to Object A) .
  - now: **Limitation:** Reference counting alone cannot handle **reference cycles** (or circular references), which occur when two or more objects point to each other (e.g., Object A points to Object B, and Object B points to Object A) [10].
  - why: The passage directly states that reference counting cannot handle circular references.
