# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-vs-qlora | local | 1 | ok | 7 | 9 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 50% | 279.6 s | 270.9 s | 619.7 s | 4159 MB | fail (unchecked facts) |
| aws-pillars | local | 1 | ok | 6 | 11 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 50% | 227.8 s | 377.5 s | 995.0 s | 4206 MB | fail (unchecked facts) |

**local:** 2 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 100%), mean facts 50% (before 50%), mean claims removed 0%, 0 pass the gate.
Sources by search layer: offline 0, free APIs 13, SearXNG 0, Tavily 0 (of 13; offline and free APIs together 100%).
Questions that passed on every run: 0 of 2.
Pass rate 0/2, 95% Wilson interval 0% to 66%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**Lowest free RAM:** 4159 MB, during lora-vs-qlora local run 1: research. Samples every 15 s are in ram.csv.
