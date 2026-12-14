# Citation check

- Claims: 5
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (5 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0)
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 2 (together) sources) In contrast, `GROUP BY` aggregation is used for standard aggregation, such as calculating `sum(actlabcost)` or `count(id)` . [3][6]
  - [3] partial. the decider doubts it (p 0.73, confidence 0.16); The passages provide a code example showing GROUP BY used to calculate sums of fields like sum(actlabcost).
  - [6] unsupported. The passages provide examples of using GROUP BY for aggregation but do not make the general claim about standard aggregation like sum(actlabcost).
  - [3+6] supported. The passages demonstrate the use of GROUP BY with aggregate functions like SUM and COUNT.
