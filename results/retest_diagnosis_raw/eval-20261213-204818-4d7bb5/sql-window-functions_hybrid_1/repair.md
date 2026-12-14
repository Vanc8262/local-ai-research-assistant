# Report repair

- Claims: 13 before, 11 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 85% before, 100% after
- Changes: 0 cited, 0 rewritten, 2 removed

## Changes

- **removed** By changing the result grain, it removes underlying detail rows , .
  - why: The source confirms that GROUP BY removes underlying rows, but does not support the specific phrasing 'By changing the result grain'.; The source states that GROUP BY changes the result grain to one row per group, whereas the claim suggests changing the grain removes underlying detail rows, which is phrased differently and not explicitly supported as a direct cause-effect statement in the text.; The claim contains garbled text ('result grain', 'detail rows , .') that does not match any statement in the provided passages, which correctly discuss changing result grain and removing underlying rows in the context of SQL operations.
- **removed** Consequently, you can only select grouped columns or aggregate calculations (such as `SUM`, `AVG`, `COUNT`, `MIN`, and `MAX`), and you lose the ability to view individual transactions or non-aggregated data alongside your summaries , , .
  - why: its rewrite failed too: The source states that GROUP BY is best for collapsed summaries like totals and averages, while window functions are needed when row-level detail is required alongside those aggregates, partially supporting the idea that you 'select' aggregated calculations via grouping or window functions depending on the need.; The source does not state that you can only select grouped columns or aggregate calculations; instead, it states that window functions allow working with aggregate and non-aggregate values simultaneously.; The source explicitly states that aggregate functions like SUM and AVG can be used with window functions, contradicting the claim that you can 'only' select grouped columns or aggregate calculations.; a quote is not in its source; The sources confirm that standard aggregate functions like SUM, AVG, COUNT, MIN, and MAX are available for use within window functions.
