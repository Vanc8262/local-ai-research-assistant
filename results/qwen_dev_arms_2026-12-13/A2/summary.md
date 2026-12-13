# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lora-vs-qlora | local | 1 | ok | 9 | 8 | 100% | 75% | 25% | 2 | 1 | 0 | 1 | 7 | 100% | 100% | 25% | 49.6 s | 16.0 s | 8.2 s | 4123 MB | fail (accuracy_before facts) |
| aws-pillars | local | 1 | ok | 6 | 11 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 67% | 46.2 s | 19.1 s | 0.9 s | 4066 MB | fail (facts) |
| kv-cache | local | 1 | ok | 4 | 14 | 100% | 86% | 100% | 2 | 0 | 1 | 1 | 13 | 100% | 100% | 100% | 46.9 s | 27.8 s | 9.4 s | 4129 MB | pass |

**local:** 3 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 87%), mean facts 64% (before 64%), mean claims removed 7%, 1 pass the gate.
Sources by search layer: offline 0, free APIs 19, SearXNG 0, Tavily 0 (of 19; offline and free APIs together 100%).
Questions that passed on every run: 1 of 3.
Pass rate 1/3, 95% Wilson interval 6% to 79%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**Lowest free RAM:** 4066 MB, during aws-pillars local run 1: research. Samples every 15 s are in ram.csv.
