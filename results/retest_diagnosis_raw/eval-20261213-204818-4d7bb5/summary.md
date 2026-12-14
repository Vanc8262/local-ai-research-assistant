# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-mro | local | 1 | ok | 8 | 4 | 75% | 33% | 25% | 1 | 0 | 1 | 2 | 2 | 100% | 100% | 25% | 60.1 s | 21.8 s | 12.4 s | 2163 MB | fail (few_claims accuracy_before changed_share facts) |
| python-mro | hybrid | 1 | ok | 23 | 15 | 93% | 93% | 75% | 2 | 1 | 0 | 1 | 14 | 100% | 100% | 75% | 19.5 s | 77.2 s | 12.1 s | 2121 MB | pass |
| asyncio-single-thread | local | 1 | ok | 8 | 8 | 100% | 75% | 100% | 1 | 0 | 2 | 0 | 8 | 100% | 100% | 100% | 55.6 s | 16.3 s | 13.7 s | 2162 MB | fail (accuracy_before changed_share) |
| asyncio-single-thread | hybrid | 1 | ok | 15 | 17 | 94% | 100% | 100% | 6 | 1 | 0 | 0 | 17 | 100% | 100% | 100% | 20.8 s | 84.0 s | 8.1 s | 2134 MB | pass |
| cpython-memory-freeing | local | 1 | ok | 8 | 17 | 100% | 82% | 67% | 3 | 0 | 1 | 2 | 15 | 100% | 100% | 67% | 70.0 s | 33.0 s | 15.4 s | 2173 MB | fail (changed_share facts) |
| cpython-memory-freeing | hybrid | 1 | ok | 10 | 18 | 100% | 89% | 100% | 2 | 2 | 0 | 0 | 18 | 100% | 100% | 100% | 21.2 s | 115.2 s | 5.6 s | 2225 MB | pass |
| semver-numbers | local | 1 | ok | 4 | 5 | 80% | 25% | 0% | 2 | 0 | 1 | 3 | 2 | 100% | 100% | 0% | 65.5 s | 12.9 s | 22.5 s | 2213 MB | fail (few_claims accuracy_before changed_share facts) |
| semver-numbers | hybrid | 1 | ok | 15 | 18 | 100% | 89% | 50% | 1 | 0 | 1 | 1 | 16 | 100% | 100% | 50% | 17.0 s | 93.9 s | 14.6 s | 2139 MB | fail (facts) |
| solid-l-principle | local | 1 | ok | 9 | 5 | 80% | 25% | 50% | 0 | 1 | 0 | 3 | 2 | 100% | 100% | 50% | 47.4 s | 24.0 s | 16.2 s | 2176 MB | fail (few_claims accuracy_before changed_share facts) |
| solid-l-principle | hybrid | 1 | ok | 9 | 9 | 100% | 100% | 75% | 1 | 0 | 0 | 0 | 9 | 100% | 100% | 75% | 21.5 s | 48.8 s | 1.0 s | 2133 MB | pass |
| mutation-testing | local | 1 | ok | 8 | 12 | 100% | 92% | 75% | 0 | 0 | 1 | 0 | 12 | 100% | 100% | 75% | 67.2 s | 21.9 s | 6.2 s | 2168 MB | pass |
| mutation-testing | hybrid | 1 | ok | 30 | 17 | 94% | 94% | 100% | 1 | 1 | 1 | 0 | 17 | 100% | 100% | 100% | 23.6 s | 66.8 s | 21.8 s | 2136 MB | pass |
| circuit-breaker | local | 1 | ok | 8 | 12 | 100% | 92% | 100% | 0 | 1 | 0 | 0 | 12 | 100% | 100% | 100% | 43.3 s | 25.2 s | 4.2 s | 2304 MB | pass |
| circuit-breaker | hybrid | 1 | ok | 30 | 15 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 15 | 100% | 100% | 100% | 20.3 s | 92.0 s | 1.0 s | 2150 MB | pass |
| s3-read-after-write | local | 1 | ok | 8 | 7 | 100% | 100% | 33% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 33% | 39.9 s | 12.8 s | 1.0 s | 2171 MB | fail (facts) |
| s3-read-after-write | hybrid | 1 | ok | 12 | 9 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 9 | 100% | 100% | 100% | 18.9 s | 54.4 s | 1.0 s | 2126 MB | pass |
| twelve-factor-config | local | 1 | ok | 8 | 8 | 100% | 88% | 50% | 3 | 0 | 0 | 1 | 7 | 100% | 100% | 50% | 50.8 s | 18.3 s | 7.5 s | 2167 MB | fail (facts) |
| twelve-factor-config | hybrid | 1 | ok | 10 | 6 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 6 | 100% | 100% | 100% | 17.7 s | 33.5 s | 0.9 s | 2142 MB | pass |
| batch-norm-train-vs-infer | local | 1 | ok | 11 | 10 | 100% | 90% | 50% | 1 | 0 | 0 | 1 | 9 | 100% | 100% | 50% | 84.2 s | 19.2 s | 5.5 s | 2138 MB | fail (facts) |
| batch-norm-train-vs-infer | hybrid | 1 | ok | 10 | 10 | 100% | 100% | 75% | 1 | 0 | 0 | 0 | 10 | 100% | 100% | 75% | 22.7 s | 47.9 s | 1.0 s | 2092 MB | pass |
| boosting-vs-forest | local | 1 | ok | 12 | 14 | 100% | 79% | 75% | 0 | 0 | 0 | 3 | 11 | 100% | 100% | 75% | 40.6 s | 30.7 s | 16.1 s | 2139 MB | fail (accuracy_before changed_share) |
| boosting-vs-forest | hybrid | 1 | ok | 10 | 21 | 100% | 95% | 100% | 4 | 1 | 0 | 0 | 21 | 100% | 100% | 100% | 22.4 s | 92.7 s | 3.3 s | 2113 MB | pass |
| imbalanced-accuracy | local | 1 | ok | 8 | 27 | 100% | 82% | 100% | 3 | 1 | 2 | 2 | 25 | 100% | 100% | 100% | 58.3 s | 48.5 s | 20.4 s | 2235 MB | pass |
| imbalanced-accuracy | hybrid | 1 | ok | 18 | 19 | 100% | 90% | 100% | 2 | 0 | 0 | 2 | 17 | 100% | 100% | 75% | 34.0 s | 106.3 s | 13.1 s | 2107 MB | pass |
| bpe-tokenizer | local | 1 | ok | 13 | 20 | 100% | 90% | 75% | 1 | 0 | 0 | 2 | 18 | 100% | 100% | 75% | 91.7 s | 37.2 s | 8.1 s | 2147 MB | pass |
| bpe-tokenizer | hybrid | 1 | ok | 18 | 11 | 100% | 100% | 100% | 4 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 20.1 s | 57.7 s | 1.0 s | 2162 MB | pass |
| temperature-top-p | local | 1 | ok | 8 | 14 | 100% | 100% | 0% | 0 | 0 | 0 | 0 | 14 | 100% | 100% | 0% | 73.4 s | 28.9 s | 2.7 s | 2104 MB | fail (facts) |
| temperature-top-p | hybrid | 1 | ok | 15 | 23 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 23 | 100% | 100% | 100% | 24.1 s | 98.1 s | 1.0 s | 2097 MB | pass |
| mcp-protocol | local | 1 | ok | 8 | 12 | 100% | 67% | 40% | 2 | 1 | 0 | 3 | 9 | 100% | 100% | 20% | 54.4 s | 29.0 s | 16.9 s | 2116 MB | fail (accuracy_before changed_share facts) |
| mcp-protocol | hybrid | 1 | ok | 14 | 19 | 100% | 95% | 80% | 8 | 0 | 1 | 0 | 19 | 100% | 100% | 80% | 21.1 s | 104.2 s | 11.6 s | 2094 MB | pass |
| reflexion-agents | local | 1 | ok | 8 | 10 | 100% | 80% | 60% | 0 | 0 | 0 | 2 | 8 | 100% | 100% | 60% | 62.0 s | 26.8 s | 8.1 s | 2176 MB | fail (changed_share facts) |
| reflexion-agents | hybrid | 1 | ok | 13 | 8 | 100% | 100% | 80% | 2 | 0 | 0 | 0 | 8 | 100% | 100% | 80% | 21.0 s | 46.9 s | 1.0 s | 2127 MB | pass |
| swe-bench | local | 1 | ok | 8 | 11 | 100% | 91% | 50% | 1 | 0 | 0 | 1 | 10 | 100% | 100% | 50% | 68.4 s | 22.0 s | 5.6 s | 2591 MB | fail (facts) |
| swe-bench | hybrid | 1 | ok | 18 | 14 | 100% | 93% | 100% | 5 | 0 | 0 | 1 | 13 | 100% | 100% | 100% | 20.9 s | 67.5 s | 6.6 s | 2589 MB | pass |
| rrf-fusion | local | 1 | ok | 10 | 15 | 100% | 60% | 33% | 2 | 0 | 1 | 5 | 10 | 100% | 100% | 33% | 95.8 s | 30.7 s | 26.4 s | 2646 MB | fail (accuracy_before changed_share changed_count facts) |
| rrf-fusion | hybrid | 1 | ok | 21 | 12 | 100% | 100% | 67% | 1 | 0 | 0 | 0 | 12 | 100% | 100% | 67% | 22.1 s | 69.3 s | 1.0 s | 2598 MB | fail (facts) |
| ragas-metrics | local | 1 | ok | 8 | 9 | 100% | 44% | 75% | 1 | 2 | 1 | 2 | 7 | 100% | 100% | 50% | 53.8 s | 16.2 s | 20.0 s | 2592 MB | fail (accuracy_before changed_share facts) |
| ragas-metrics | hybrid | 1 | ok | 25 | 12 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 12 | 100% | 100% | 100% | 19.7 s | 62.0 s | 1.0 s | 2605 MB | pass |
| lost-in-the-middle | local | 1 | ok | 11 | 11 | 100% | 90% | 75% | 0 | 1 | 0 | 1 | 10 | 100% | 100% | 75% | 58.7 s | 23.1 s | 10.3 s | 2641 MB | pass |
| lost-in-the-middle | hybrid | 1 | ok | 28 | 7 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 75% | 22.7 s | 43.1 s | 1.0 s | 2700 MB | pass |
| ollama-packaging | local | 1 | ok | 10 | 9 | 100% | 33% | 50% | 0 | 6 | 0 | 0 | 9 | 100% | 100% | 50% | 84.6 s | 22.7 s | 13.2 s | 2642 MB | fail (accuracy_before facts) |
| ollama-packaging | hybrid | 1 | ok | 8 | 9 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 9 | 100% | 100% | 100% | 18.9 s | 36.9 s | 1.0 s | 2634 MB | pass |
| apple-mlx | local | 1 | ok | 8 | 17 | 100% | 82% | 75% | 0 | 0 | 0 | 3 | 14 | 100% | 100% | 75% | 53.7 s | 32.1 s | 14.4 s | 2692 MB | fail (changed_share) |
| apple-mlx | hybrid | 1 | ok | 10 | 16 | 100% | 94% | 100% | 3 | 0 | 1 | 0 | 16 | 100% | 100% | 100% | 21.0 s | 76.8 s | 7.5 s | 2651 MB | pass |
| simpsons-paradox | local | 1 | ok | 20 | 22 | 100% | 91% | 75% | 0 | 0 | 0 | 2 | 20 | 100% | 100% | 75% | 83.7 s | 42.2 s | 10.0 s | 2646 MB | pass |
| simpsons-paradox | hybrid | 1 | ok | 10 | 11 | 100% | 91% | 75% | 1 | 1 | 0 | 0 | 11 | 100% | 100% | 75% | 16.1 s | 46.2 s | 4.2 s | 2819 MB | pass |
| sql-window-functions | local | 1 | ok | 8 | 9 | 100% | 89% | 33% | 0 | 1 | 0 | 0 | 9 | 100% | 100% | 33% | 42.5 s | 15.9 s | 3.6 s | 2631 MB | fail (facts) |
| sql-window-functions | hybrid | 1 | ok | 10 | 13 | 100% | 85% | 100% | 5 | 0 | 0 | 2 | 11 | 100% | 100% | 100% | 20.0 s | 69.6 s | 18.5 s | 2621 MB | fail (changed_share) |
| parquet-columnar | local | 1 | ok | 8 | 12 | 100% | 67% | 100% | 1 | 0 | 0 | 4 | 8 | 100% | 100% | 100% | 53.9 s | 24.8 s | 20.9 s | 2575 MB | fail (accuracy_before changed_share) |
| parquet-columnar | hybrid | 1 | ok | 21 | 14 | 93% | 100% | 100% | 0 | 0 | 0 | 1 | 13 | 100% | 100% | 100% | 21.9 s | 74.6 s | 6.8 s | 2708 MB | pass |

**local:** 25 reports, mean coverage 100% (before repair 97%), mean accuracy 100% (before 74%), mean facts 57% (before 59%), mean claims removed 17%, 6 pass the gate.
Check errors: 1 of 300 claims (0.3%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Sources by search layer: offline 58, free APIs 164, SearXNG 6, Tavily 0 (of 228; offline and free APIs together 97%).
Questions that passed on every run: 6 of 25.
Pass rate 6/25, 95% Wilson interval 11% to 43%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**hybrid:** 25 reports, mean coverage 100% (before repair 99%), mean accuracy 100% (before 96%), mean facts 89% (before 90%), mean claims removed 2%, 22 pass the gate.
Check errors: 0 of 343 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Questions that passed on every run: 22 of 25.
Pass rate 22/25, 95% Wilson interval 70% to 96%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**local vs hybrid, paired by question and run:** 25 pairs; both pass 6, neither 3, only local 0, only hybrid 16. Exact McNemar p = 0.0 (under 0.05 is a real difference).

**Lowest free RAM:** 2092 MB, during batch-norm-train-vs-infer hybrid run 1: research. Samples every 15 s are in ram.csv.
