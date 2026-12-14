# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-mro | local | 1 | ok | 8 | 5 | 100% | 80% | 50% | 0 | 0 | 0 | 1 | 4 | 100% | 100% | 50% | 110.3 s | 52.9 s | 37.1 s | 4982 MB | fail (few_claims changed_share facts) |
| python-mro | hybrid | 1 | ok | 20 | 16 | 94% | 93% | 75% | 9 | 0 | 1 | 1 | 13 | 100% | 100% | 75% | 23.9 s | 359.3 s | 90.1 s | 4946 MB | pass |
| asyncio-single-thread | local | 1 | ok | 8 | 4 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 4 | 100% | 100% | 50% | 101.1 s | 33.4 s | 0.9 s | 4871 MB | fail (few_claims facts) |
| asyncio-single-thread | hybrid | 1 | ok | 20 | 13 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 18.4 s | 384.1 s | 1.0 s | 4835 MB | pass |
| cpython-memory-freeing | local | 1 | ok | 10 | 6 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 67% | 96.5 s | 44.1 s | 0.9 s | 4690 MB | fail (facts) |
| cpython-memory-freeing | hybrid | 1 | ok | 10 | 17 | 100% | 82% | 100% | 1 | 3 | 0 | 0 | 17 | 100% | 100% | 100% | 20.8 s | 258.3 s | 27.2 s | 4732 MB | pass |
| semver-numbers | local | 1 | ok | 8 | 4 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 4 | 100% | 100% | 25% | 84.8 s | 26.0 s | 0.9 s | 4730 MB | fail (few_claims facts) |
| semver-numbers | hybrid | 1 | ok | 30 | 14 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 14 | 100% | 100% | 75% | 21.0 s | 336.7 s | 1.0 s | 4703 MB | pass |
| solid-l-principle | local | 1 | ok | 8 | 3 | 67% | 50% | 0% | 1 | 2 | 0 | 0 | 3 | 100% | 100% | 0% | 100.8 s | 14.8 s | 22.7 s | 4642 MB | fail (few_claims accuracy_before facts) |
| solid-l-principle | hybrid | 1 | ok | 10 | 7 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 75% | 17.3 s | 192.5 s | 1.0 s | 4615 MB | pass |
| mutation-testing | local | 1 | ok | 8 | 8 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 8 | 100% | 100% | 75% | 102.3 s | 76.1 s | 0.9 s | 4635 MB | pass |
| mutation-testing | hybrid | 1 | ok | 30 | 17 | 94% | 100% | 100% | 2 | 0 | 0 | 1 | 16 | 100% | 100% | 100% | 18.5 s | 362.8 s | 41.6 s | 4621 MB | pass |
| circuit-breaker | local | 1 | ok | 9 | 9 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 25% | 91.0 s | 131.2 s | 0.9 s | 4591 MB | fail (facts) |
| circuit-breaker | hybrid | 1 | ok | 30 | 16 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 16 | 100% | 100% | 100% | 24.8 s | 435.8 s | 1.0 s | 5199 MB | pass |
| s3-read-after-write | local | 1 | ok | 8 | 4 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 4 | 100% | 100% | 100% | 84.8 s | 24.9 s | 0.9 s | 5046 MB | fail (few_claims) |
| s3-read-after-write | hybrid | 1 | ok | 15 | 10 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 10 | 100% | 100% | 100% | 17.4 s | 362.4 s | 1.0 s | 5021 MB | pass |
| twelve-factor-config | local | 1 | ok | 8 | 4 | 75% | 100% | 25% | 0 | 0 | 0 | 1 | 3 | 100% | 100% | 25% | 86.7 s | 22.2 s | 21.3 s | 5058 MB | fail (few_claims changed_share facts) |
| twelve-factor-config | hybrid | 1 | ok | 10 | 5 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 5 | 100% | 100% | 100% | 16.4 s | 133.6 s | 1.0 s | 5058 MB | fail (few_claims) |
| batch-norm-train-vs-infer | local | 1 | ok | 8 | 6 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 75% | 88.7 s | 55.8 s | 84.0 s | 5016 MB | fail (unchecked) |
| batch-norm-train-vs-infer | hybrid | 1 | ok | 10 | 13 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 12 | 100% | 100% | 75% | 23.2 s | 205.1 s | 80.8 s | 5146 MB | pass |
| boosting-vs-forest | local | 1 | ok | 8 | 14 | 100% | 93% | 50% | 0 | 1 | 0 | 0 | 14 | 100% | 100% | 50% | 97.7 s | 112.0 s | 9.9 s | 5068 MB | fail (facts) |
| boosting-vs-forest | hybrid | 1 | ok | 21 | 18 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 18 | 100% | 100% | 100% | 25.9 s | 486.8 s | 1.0 s | 5061 MB | pass |
| imbalanced-accuracy | local | 1 | ok | 9 | 14 | 100% | 86% | 100% | 0 | 1 | 1 | 0 | 14 | 100% | 100% | 100% | 103.7 s | 190.1 s | 41.8 s | 4133 MB | pass |
| imbalanced-accuracy | hybrid | 1 | ok | 15 | 22 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 22 | 100% | 100% | 100% | 22.3 s | 476.2 s | 1.0 s | 4604 MB | pass |
| bpe-tokenizer | local | 1 | ok | 8 | 5 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 75% | 98.4 s | 47.9 s | 0.9 s | 4549 MB | fail (few_claims) |
| bpe-tokenizer | hybrid | 1 | ok | 18 | 12 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 12 | 100% | 100% | 100% | 19.2 s | 335.8 s | 78.7 s | 4491 MB | pass |
| temperature-top-p | local | 1 | ok | 8 | 10 | 100% | 80% | 0% | 0 | 1 | 1 | 0 | 10 | 100% | 100% | 0% | 113.1 s | 110.7 s | 47.6 s | 4502 MB | fail (facts) |
| temperature-top-p | hybrid | 1 | ok | 29 | 26 | 100% | 100% | 100% | 4 | 0 | 0 | 0 | 26 | 100% | 100% | 100% | 25.2 s | 611.9 s | 22.5 s | 4536 MB | pass |
| mcp-protocol | local | 1 | ok | 8 | 11 | 100% | 91% | 20% | 0 | 1 | 0 | 0 | 11 | 100% | 100% | 20% | 91.5 s | 138.2 s | 12.8 s | 4473 MB | fail (facts) |
| mcp-protocol | hybrid | 1 | ok | 11 | 13 | 100% | 100% | 80% | 2 | 0 | 0 | 0 | 13 | 100% | 100% | 80% | 20.0 s | 304.1 s | 1.0 s | 4476 MB | pass |
| reflexion-agents | local | 1 | ok | 8 | 7 | 100% | 100% | 60% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 60% | 84.1 s | 66.1 s | 0.9 s | 4514 MB | fail (facts) |
| reflexion-agents | hybrid | 1 | ok | 28 | 9 | 100% | 100% | 80% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 80% | 19.2 s | 198.2 s | 1.1 s | 4567 MB | pass |
| swe-bench | local | 1 | ok | 5 | 3 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 3 | 100% | 100% | 50% | 88.8 s | 19.3 s | 0.9 s | 4432 MB | fail (few_claims facts) |
| swe-bench | hybrid | 1 | ok | 12 | 14 | 100% | 100% | 75% | 2 | 0 | 0 | 0 | 14 | 100% | 100% | 75% | 23.2 s | 358.1 s | 1.0 s | 4487 MB | pass |
| rrf-fusion | local | 1 | ok | 8 | 8 | 100% | 88% | 33% | 0 | 0 | 1 | 0 | 8 | 100% | 100% | 33% | 113.8 s | 115.8 s | 50.4 s | 4957 MB | fail (facts) |
| rrf-fusion | hybrid | 1 | ok | 15 | 11 | 100% | 100% | 100% | 3 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 22.3 s | 371.3 s | 57.0 s | 4974 MB | pass |
| ragas-metrics | local | 1 | ok | 8 | 17 | 100% | 71% | 100% | 0 | 5 | 0 | 0 | 17 | 100% | 100% | 100% | 91.3 s | 168.5 s | 45.6 s | 4907 MB | fail (accuracy_before) |
| ragas-metrics | hybrid | 1 | ok | 11 | 11 | 100% | 91% | 100% | 4 | 1 | 0 | 0 | 11 | 100% | 100% | 100% | 19.8 s | 317.5 s | 15.2 s | 5069 MB | pass |
| lost-in-the-middle | local | 1 | ok | 8 | 7 | 100% | 71% | 75% | 1 | 0 | 1 | 1 | 6 | 100% | 100% | 75% | 97.2 s | 75.4 s | 71.4 s | 4880 MB | fail (accuracy_before changed_share) |
| lost-in-the-middle | hybrid | 1 | ok | 24 | 5 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 75% | 19.3 s | 117.8 s | 1.0 s | 4819 MB | fail (few_claims) |
| ollama-packaging | local | 1 | ok | 8 | 6 | 83% | 80% | 50% | 1 | 0 | 0 | 2 | 4 | 100% | 100% | 50% | 117.2 s | 44.8 s | 41.2 s | 4911 MB | fail (few_claims changed_share facts) |
| ollama-packaging | hybrid | 1 | ok | 16 | 13 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 22.7 s | 332.0 s | 1.0 s | 4886 MB | pass |
| apple-mlx | local | 1 | ok | 8 | 9 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 50% | 100.2 s | 54.7 s | 1.0 s | 4860 MB | fail (facts) |
| apple-mlx | hybrid | 1 | ok | 10 | 11 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 17.6 s | 450.2 s | 1.0 s | 4844 MB | pass |
| simpsons-paradox | local | 1 | ok | 8 | 7 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 50% | 108.1 s | 67.8 s | 0.9 s | 4880 MB | fail (facts) |
| simpsons-paradox | hybrid | 1 | ok | 14 | 11 | 100% | 82% | 75% | 6 | 1 | 1 | 0 | 11 | 100% | 100% | 75% | 20.2 s | 352.5 s | 107.1 s | 4882 MB | pass |
| sql-window-functions | local | 1 | ok | 8 | 7 | 100% | 100% | 33% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 33% | 89.5 s | 58.5 s | 1.0 s | 4875 MB | fail (facts) |
| sql-window-functions | hybrid | 1 | ok | 28 | 10 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 10 | 100% | 100% | 67% | 20.7 s | 249.4 s | 1.0 s | 4905 MB | fail (facts) |
| parquet-columnar | local | 1 | ok | 8 | 5 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 25% | 114.1 s | 55.7 s | 0.9 s | 4784 MB | fail (few_claims facts) |
| parquet-columnar | hybrid | 1 | ok | 15 | 10 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 10 | 100% | 100% | 100% | 20.7 s | 252.1 s | 1.0 s | 4847 MB | pass |

**local:** 25 reports, mean coverage 100% (before repair 97%), mean accuracy 100% (before 92%), mean facts 51% (before 51%), mean claims removed 4%, 2 pass the gate.
Check errors: 2 of 183 claims (1.1%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Sources by search layer: offline 53, free APIs 135, SearXNG 13, Tavily 0 (of 201; offline and free APIs together 94%).
Questions that passed on every run: 2 of 25.
Pass rate 2/25, 95% Wilson interval 2% to 25%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**hybrid:** 25 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 98%), mean facts 90% (before 90%), mean claims removed 0%, 22 pass the gate.
Check errors: 0 of 324 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Questions that passed on every run: 22 of 25.
Pass rate 22/25, 95% Wilson interval 70% to 96%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**local vs hybrid, paired by question and run:** 25 pairs; both pass 2, neither 3, only local 0, only hybrid 20. Exact McNemar p = 0.0 (under 0.05 is a real difference).

**Lowest free RAM:** 4133 MB, during imbalanced-accuracy local run 1: research. Samples every 15 s are in ram.csv.
