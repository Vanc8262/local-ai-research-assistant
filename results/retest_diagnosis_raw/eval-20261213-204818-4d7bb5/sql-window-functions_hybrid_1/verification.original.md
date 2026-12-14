# Citation check

- Claims: 13
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 85% (11 supported, 2 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 5 (decider errors: 0 of 27 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) `GROUP BY` Aggregation: This approach collapses and squashes multiple input rows into a single summary row per group , , . [1][4][8]
  - [1] supported. The source explicitly states that 'GROUP BY collapses rows' while noting that window functions keep them.
  - [4] unsupported. The source explicitly states that window functions do not combine rows into a single row, contradicting the claim.
  - [8] supported. The passage explicitly states that GROUP BY collapses rows to provide a single summary result per group.
- **partial** (0 of 2 sources) By changing the result grain, it removes underlying detail rows , . [2][6]
  - [2] partial. The source confirms that GROUP BY removes underlying rows, but does not support the specific phrasing 'By changing the result grain'.
  - [6] unsupported. The source states that GROUP BY changes the result grain to one row per group, whereas the claim suggests changing the grain removes underlying detail rows, which is phrased differently and not explicitly supported as a direct cause-effect statement in the text.
  - [2+6] unsupported. The claim contains garbled text ('result grain', 'detail rows , .') that does not match any statement in the provided passages, which correctly discuss changing result grain and removing underlying rows in the context of SQL operations.
- **partial** (0 of 3 sources) Consequently, you can only select grouped columns or aggregate calculations (such as `SUM`, `AVG`, `COUNT`, `MIN`, and `MAX`), and you lose the ability to view individual transactions or non-aggregated data alongside your summaries , , . [2][4][9]
  - [2] partial. the decider doubts it (p 0.23, confidence 0.22); The source explicitly contrasts Group By and Window Functions, stating that Group By collapses rows for summaries while Window Functions allow viewing individual transactions alongside aggregates.
  - [4] unsupported. The source explicitly states that window functions allow working with aggregate and non-aggregate values simultaneously, which directly contradicts the claim that you lose the ability to view individual transactions alongside summaries.
  - [9] partial. The source states that aggregate functions lose detail when grouped, whereas window functions preserve it, but the source does not contain the specific phrasing 'you lose the ability to view individual transactions'.
  - [2+4+9] partial. the decider doubts it (p 0.33, confidence 0.08); The sources collectively confirm that window functions allow viewing individual transactions alongside aggregates while GROUP BY collapses detail, specifically supporting the listed aggregate functions like SUM, AVG, COUNT, MIN, and MAX.
