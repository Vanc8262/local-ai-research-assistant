# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-mro | local | 1 | ok | 8 | 6 | 100% | 83% | 75% | 0 | 0 | 0 | 1 | 5 | 100% | 100% | 50% | 101.0 s | 33.7 s | 18.6 s | 7415 MB | fail (few_claims changed_share facts) |
| python-mro | hybrid | 1 | ok | 21 | 16 | 94% | 93% | 75% | 5 | 1 | 0 | 1 | 15 | 100% | 100% | 75% | 20.8 s | 259.3 s | 32.6 s | 7309 MB | pass |
| asyncio-single-thread | local | 1 | ok | 8 | 5 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 75% | 104.4 s | 46.7 s | 0.9 s | 7511 MB | fail (few_claims) |
| asyncio-single-thread | hybrid | 1 | ok | 15 | 19 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 19 | 100% | 100% | 100% | 21.5 s | 337.8 s | 0.9 s | 7781 MB | pass |
| cpython-memory-freeing | local | 1 | ok | 8 | 5 | 100% | 80% | 67% | 0 | 0 | 0 | 1 | 4 | 100% | 100% | 67% | 131.0 s | 42.8 s | 18.9 s | 7802 MB | fail (few_claims changed_share facts) |
| cpython-memory-freeing | hybrid | 1 | ok | 12 | 17 | 100% | 100% | 100% | 3 | 0 | 0 | 0 | 17 | 100% | 100% | 100% | 23.1 s | 457.0 s | 0.9 s | 7781 MB | pass |
| semver-numbers | local | 1 | ok | 8 | 4 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 4 | 100% | 100% | 25% | 102.1 s | 28.9 s | 0.9 s | 7796 MB | fail (few_claims facts) |
| semver-numbers | hybrid | 1 | ok | 15 | 17 | 100% | 100% | 75% | 1 | 0 | 0 | 0 | 17 | 100% | 100% | 75% | 21.1 s | 238.2 s | 0.9 s | 7799 MB | pass |
| solid-l-principle | local | 1 | ok | 8 | 2 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 2 | 100% | 100% | 75% | 102.3 s | 15.1 s | 0.9 s | 7797 MB | fail (few_claims) |
| solid-l-principle | hybrid | 1 | ok | 10 | 6 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 100% | 14.7 s | 129.2 s | 0.9 s | 7755 MB | pass |
| mutation-testing | local | 1 | ok | 8 | 9 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 50% | 106.6 s | 71.0 s | 0.9 s | 7771 MB | fail (facts) |
| mutation-testing | hybrid | 1 | ok | 28 | 14 | 86% | 100% | 100% | 0 | 1 | 0 | 1 | 13 | 100% | 100% | 100% | 20.0 s | 297.1 s | 30.4 s | 7885 MB | pass |
| circuit-breaker | local | 1 | ok | 10 | 10 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 10 | 100% | 100% | 75% | 106.1 s | 91.9 s | 0.9 s | 7797 MB | pass |
| circuit-breaker | hybrid | 1 | ok | 13 | 18 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 18 | 100% | 100% | 100% | 21.6 s | 455.9 s | 0.9 s | 7800 MB | pass |
| s3-read-after-write | local | 1 | ok | 8 | 5 | 100% | 80% | 100% | 0 | 0 | 0 | 1 | 4 | 100% | 100% | 100% | 120.1 s | 40.4 s | 32.3 s | 7798 MB | fail (few_claims changed_share) |
| s3-read-after-write | hybrid | 1 | ok | 10 | 9 | 100% | 89% | 100% | 0 | 0 | 1 | 0 | 9 | 100% | 100% | 100% | 16.7 s | 343.1 s | 97.9 s | 7564 MB | pass |
| twelve-factor-config | local | 1 | ok | 8 | 5 | 100% | 80% | 50% | 2 | 0 | 0 | 1 | 4 | 100% | 100% | 50% | 119.6 s | 78.5 s | 32.1 s | 7806 MB | fail (dangling few_claims changed_share facts) |
| twelve-factor-config | hybrid | 1 | ok | 13 | 10 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 10 | 100% | 100% | 100% | 17.8 s | 175.0 s | 0.9 s | 8168 MB | pass |
| batch-norm-train-vs-infer | local | 1 | ok | 8 | 10 | 100% | 90% | 50% | 0 | 0 | 1 | 0 | 10 | 100% | 100% | 50% | 98.4 s | 92.0 s | 25.2 s | 8122 MB | fail (facts) |
| batch-norm-train-vs-infer | hybrid | 1 | ok | 25 | 12 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 12 | 100% | 100% | 75% | 22.0 s | 241.8 s | 0.9 s | 8123 MB | pass |
| boosting-vs-forest | local | 1 | ok | 8 | 9 | 100% | 89% | 50% | 1 | 0 | 0 | 1 | 8 | 100% | 100% | 50% | 100.1 s | 53.6 s | 27.7 s | 8116 MB | fail (facts) |
| boosting-vs-forest | hybrid | 1 | ok | 10 | 19 | 100% | 94% | 100% | 3 | 0 | 0 | 1 | 18 | 100% | 100% | 100% | 20.9 s | 493.8 s | 204.8 s | 8196 MB | fail (unchecked) |
| imbalanced-accuracy | local | 1 | ok | 8 | 16 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 16 | 100% | 100% | 100% | 111.4 s | 110.5 s | 0.9 s | 8069 MB | pass |
| imbalanced-accuracy | hybrid | 1 | ok | 13 | 20 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 20 | 100% | 100% | 100% | 21.3 s | 352.8 s | 1.0 s | 8153 MB | pass |
| bpe-tokenizer | local | 1 | ok | 8 | 6 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 25% | 101.3 s | 71.6 s | 0.9 s | 8079 MB | fail (facts) |
| bpe-tokenizer | hybrid | 1 | ok | 23 | 15 | 100% | 100% | 100% | 3 | 0 | 0 | 0 | 15 | 100% | 100% | 100% | 20.4 s | 334.3 s | 0.9 s | 7985 MB | pass |
| temperature-top-p | local | 1 | ok | 8 | 11 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 25% | 102.0 s | 103.1 s | 0.9 s | 8018 MB | fail (facts) |
| temperature-top-p | hybrid | 1 | ok | 29 | 19 | 100% | 95% | 100% | 2 | 1 | 0 | 0 | 19 | 100% | 100% | 100% | 20.8 s | 434.0 s | 14.1 s | 8030 MB | pass |
| mcp-protocol | local | 1 | ok | 8 | 9 | 100% | 100% | 20% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 20% | 113.1 s | 120.5 s | 0.9 s | 7999 MB | fail (facts) |
| mcp-protocol | hybrid | 1 | ok | 15 | 18 | 100% | 100% | 40% | 3 | 0 | 0 | 0 | 18 | 100% | 100% | 40% | 20.6 s | 412.9 s | 0.9 s | 8170 MB | fail (facts) |
| reflexion-agents | local | 1 | ok | 8 | 5 | 100% | 60% | 20% | 1 | 2 | 0 | 0 | 5 | 100% | 100% | 20% | 115.1 s | 53.0 s | 16.1 s | 8071 MB | fail (few_claims accuracy_before facts) |
| reflexion-agents | hybrid | 1 | ok | 26 | 9 | 100% | 100% | 80% | 0 | 0 | 0 | 0 | 9 | 100% | 100% | 80% | 19.1 s | 212.5 s | 0.9 s | 8089 MB | pass |
| swe-bench | local | 1 | ok | 8 | 8 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 8 | 100% | 100% | 50% | 100.0 s | 56.0 s | 0.9 s | 8119 MB | fail (facts) |
| swe-bench | hybrid | 1 | ok | 16 | 14 | 100% | 100% | 75% | 1 | 0 | 0 | 0 | 14 | 100% | 100% | 75% | 19.2 s | 311.6 s | 0.9 s | 8117 MB | pass |
| rrf-fusion | local | 1 | ok | 8 | 10 | 100% | 90% | 33% | 0 | 1 | 0 | 0 | 10 | 100% | 100% | 33% | 127.4 s | 108.6 s | 8.4 s | 8116 MB | fail (facts) |
| rrf-fusion | hybrid | 1 | ok | 9 | 19 | 100% | 95% | 67% | 2 | 0 | 0 | 1 | 18 | 100% | 100% | 67% | 20.6 s | 358.3 s | 26.3 s | 8163 MB | fail (facts) |
| ragas-metrics | local | 1 | ok | 8 | 11 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 90.4 s | 133.0 s | 0.9 s | 8143 MB | pass |
| ragas-metrics | hybrid | 1 | ok | 16 | 13 | 100% | 100% | 100% | 4 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 19.5 s | 331.7 s | 0.9 s | 8137 MB | pass |
| lost-in-the-middle | local | 1 | ok | 8 | 6 | 100% | 83% | 75% | 1 | 0 | 0 | 1 | 5 | 100% | 100% | 75% | 109.4 s | 85.1 s | 32.3 s | 8140 MB | fail (few_claims changed_share) |
| lost-in-the-middle | hybrid | 1 | ok | 17 | 6 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 75% | 18.9 s | 195.5 s | 0.9 s | 8110 MB | pass |
| ollama-packaging | local | 1 | ok | 8 | 7 | 100% | 86% | 50% | 0 | 0 | 1 | 0 | 7 | 100% | 100% | 50% | 106.6 s | 65.3 s | 29.1 s | 8130 MB | fail (facts) |
| ollama-packaging | hybrid | 1 | ok | 28 | 15 | 93% | 93% | 100% | 1 | 1 | 0 | 1 | 14 | 100% | 100% | 100% | 20.3 s | 364.0 s | 57.4 s | 8065 MB | pass |
| apple-mlx | local | 1 | ok | 8 | 5 | 100% | 100% | 25% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 25% | 105.2 s | 43.5 s | 0.9 s | 8118 MB | fail (few_claims facts) |
| apple-mlx | hybrid | 1 | ok | 10 | 11 | 100% | 100% | 75% | 1 | 0 | 0 | 0 | 11 | 100% | 100% | 75% | 21.8 s | 382.5 s | 0.9 s | 8127 MB | pass |
| simpsons-paradox | local | 1 | ok | 8 | 6 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 50% | 131.6 s | 50.2 s | 0.9 s | 8129 MB | fail (facts) |
| simpsons-paradox | hybrid | 1 | ok | 10 | 12 | 100% | 83% | 75% | 2 | 1 | 0 | 1 | 11 | 100% | 100% | 75% | 19.7 s | 234.9 s | 42.7 s | 8204 MB | pass |
| sql-window-functions | local | 1 | ok | 8 | 5 | 100% | 100% | 33% | 1 | 0 | 0 | 0 | 5 | 100% | 100% | 33% | 97.0 s | 56.7 s | 1.0 s | 8141 MB | fail (few_claims facts) |
| sql-window-functions | hybrid | 1 | ok | 29 | 22 | 100% | 100% | 67% | 1 | 0 | 0 | 0 | 22 | 100% | 100% | 67% | 19.9 s | 560.2 s | 1.0 s | 8145 MB | fail (facts) |
| parquet-columnar | local | 1 | ok | 8 | 5 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 50% | 110.7 s | 36.6 s | 0.9 s | 8135 MB | fail (few_claims facts) |
| parquet-columnar | hybrid | 1 | ok | 22 | 14 | 93% | 100% | 100% | 1 | 1 | 0 | 0 | 14 | 100% | 100% | 100% | 19.8 s | 307.4 s | 11.3 s | 8158 MB | pass |

**local:** 25 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 93%), mean facts 53% (before 54%), mean claims removed 4%, 3 pass the gate.
Sources by search layer: offline 0, free APIs 202, SearXNG 0, Tavily 0 (of 202; offline and free APIs together 100%).
Questions that passed on every run: 3 of 25.
Pass rate 3/25, 95% Wilson interval 4% to 30%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**hybrid:** 25 reports, mean coverage 100% (before repair 99%), mean accuracy 100% (before 98%), mean facts 87% (before 87%), mean claims removed 2%, 21 pass the gate.
Questions that passed on every run: 21 of 25.
Pass rate 21/25, 95% Wilson interval 65% to 94%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**local vs hybrid, paired by question and run:** 25 pairs; both pass 3, neither 4, only local 0, only hybrid 18. Exact McNemar p = 0.0 (under 0.05 is a real difference).

**Lowest free RAM:** 7309 MB, during python-mro hybrid run 1: research. Samples every 15 s are in ram.csv.
