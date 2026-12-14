# Citation check

- Claims: 10
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (10 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 22 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) While brand-new object PUTs were generally read-after-write consistent (with minor caveats), overwriting an existing object or deleting it meant that a subsequent read could briefly return stale data or the old version, and list operations might not immediately reflect the changes . [1][5][12]
  - [1] supported. The passage details the pre-2020 consistency model, confirming that new objects were consistent while overwrites and deletes resulted in eventual consistency, which could lead to stale data or delayed list updates.
  - [5] supported. The table explicitly lists the eventual consistency issues for brand-new puts, overwrites, deletes, and list operations before December 1, 2020.
  - [12] unsupported. The source states that S3 now provides strong consistency for reads and list operations after writes, contradicting the claim of stale data or delayed list updates.
