# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-mro | local | 1 | ok | 5 | 1 | 100% | - | 25% | 0 | 0 | 0 | 0 | 1 | 100% | - | 25% | 282.9 s | 37.3 s | 107.3 s | 4990 MB | fail (accuracy unchecked few_claims accuracy_before facts) |
| asyncio-single-thread | local | 1 | ok | 8 | 7 | 100% | - | 50% | 0 | 0 | 0 | 0 | 7 | 100% | - | 50% | 277.2 s | 287.5 s | 865.2 s | 4949 MB | fail (accuracy unchecked accuracy_before facts) |
| cpython-memory-freeing | local | 1 | no_report | 5 | - | - | - | - | - | - | - | - | - | - | - | - | 312.0 s | - s | - s | 5011 MB | - |
| semver-numbers | local | 1 | no_report | 3 | - | - | - | - | - | - | - | - | - | - | - | - | 284.7 s | - s | - s | 4946 MB | - |
| solid-l-principle | local | 1 | no_report | 7 | - | - | - | - | - | - | - | - | - | - | - | - | 311.9 s | - s | - s | 4943 MB | - |
| mutation-testing | local | 1 | ok | 8 | 9 | 100% | - | 50% | 0 | 0 | 0 | 0 | 9 | 100% | - | 50% | 312.7 s | 317.4 s | 956.7 s | 4953 MB | fail (accuracy unchecked accuracy_before facts) |
| circuit-breaker | local | 1 | ok | 6 | 10 | 100% | - | 75% | 0 | 0 | 0 | 0 | 10 | 100% | - | 75% | 299.4 s | 359.9 s | 1078.1 s | 4744 MB | fail (accuracy unchecked accuracy_before) |
| s3-read-after-write | local | 1 | no_report | 3 | - | - | - | - | - | - | - | - | - | - | - | - | 294.9 s | - s | - s | 4752 MB | - |
| twelve-factor-config | local | 1 | no_report | 4 | - | - | - | - | - | - | - | - | - | - | - | - | 310.6 s | - s | - s | 4818 MB | - |
| batch-norm-train-vs-infer | local | 1 | no_report | 8 | - | - | - | - | - | - | - | - | - | - | - | - | 278.5 s | - s | - s | 4793 MB | - |
| boosting-vs-forest | local | 1 | no_report | 8 | - | - | - | - | - | - | - | - | - | - | - | - | 300.5 s | - s | - s | 3497 MB | - |
| imbalanced-accuracy | local | 1 | no_report | 3 | - | - | - | - | - | - | - | - | - | - | - | - | 308.2 s | - s | - s | 3899 MB | - |
| bpe-tokenizer | local | 1 | ok | 8 | 8 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 8 | 100% | 100% | 25% | 295.9 s | 205.6 s | 525.6 s | 3913 MB | fail (unchecked facts) |
| temperature-top-p | local | 1 | ok | 7 | 5 | 100% | 100% | 0% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 0% | 295.0 s | 112.2 s | 210.4 s | 4085 MB | fail (unchecked few_claims facts) |
| mcp-protocol | local | 1 | no_report | 6 | - | - | - | - | - | - | - | - | - | - | - | - | 289.3 s | - s | - s | 4094 MB | - |
| reflexion-agents | local | 1 | no_report | 4 | - | - | - | - | - | - | - | - | - | - | - | - | 304.5 s | - s | - s | 4097 MB | - |
| swe-bench | local | 1 | ok | 3 | 5 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 50% | 234.8 s | 131.9 s | 308.7 s | 4029 MB | fail (unchecked few_claims facts) |

**local:** 7 reports, mean coverage 100% (before repair 100%), mean accuracy 43% (before 43%), mean facts 39% (before 39%), mean claims removed 0%, 0 pass the gate.
Sources by search layer: offline 0, free APIs 45, SearXNG 0, Tavily 0 (of 45; offline and free APIs together 100%).
Questions that passed on every run: 0 of 7.
Pass rate 0/7, 95% Wilson interval 0% to 35%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**Lowest free RAM:** 3497 MB, during boosting-vs-forest local run 1: research. Samples every 15 s are in ram.csv.
