# Citation check

- Claims: 11
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (11 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0 of 25 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) `GROUP BY` Aggregation: This approach collapses and squashes multiple input rows into a single summary row per group , , . [1][4][8]
  - [1] supported. The source explicitly states that 'GROUP BY collapses rows' while noting that window functions keep them.
  - [4] unsupported. The source explicitly states that window functions do not combine rows into a single row, contradicting the claim.
  - [8] supported. The passage explicitly states that GROUP BY collapses rows to provide a single summary result per group.
