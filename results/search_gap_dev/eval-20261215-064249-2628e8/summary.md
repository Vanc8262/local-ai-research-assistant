# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-315 | local | 1 | ok | 15 | 1 | 100% | 0% | 100% | 0 | 0 | 1 | 0 | 1 | 100% | 100% | 67% | 84.6 s | 65.9 s | 52.1 s | 2092 MB | fail (few_claims accuracy_before changed_share facts) |
| lora-vs-qlora | local | 1 | ok | 26 | 19 | 100% | 95% | 100% | 0 | 1 | 0 | 0 | 19 | 100% | 100% | 100% | 81.0 s | 64.5 s | 22.6 s | 2114 MB | pass |
| aws-pillars | local | 1 | ok | 15 | 41 | 100% | 95% | 100% | 0 | 1 | 0 | 1 | 40 | 100% | 100% | 100% | 74.1 s | 156.2 s | 12.6 s | 2274 MB | pass |
| gguf-quants | local | 1 | ok | 11 | 15 | 100% | 80% | 75% | 3 | 2 | 0 | 1 | 14 | 100% | 100% | 75% | 90.0 s | 65.3 s | 18.8 s | 2251 MB | pass |
| self-rag | local | 1 | ok | 8 | 16 | 100% | 94% | 100% | 1 | 0 | 0 | 1 | 15 | 100% | 100% | 100% | 55.2 s | 52.6 s | 9.9 s | 2238 MB | pass |
| bm25 | local | 1 | ok | 16 | 30 | 100% | 87% | 100% | 1 | 3 | 0 | 1 | 29 | 100% | 100% | 100% | 85.8 s | 92.3 s | 42.3 s | 2211 MB | pass |
| hnsw | local | 1 | ok | 26 | 14 | 100% | 79% | 50% | 1 | 3 | 0 | 0 | 14 | 100% | 100% | 50% | 67.9 s | 56.1 s | 14.4 s | 2197 MB | fail (accuracy_before facts) |
| flash-attention | local | 1 | ok | 23 | 36 | 100% | 86% | 75% | 2 | 4 | 0 | 1 | 35 | 100% | 100% | 75% | 81.5 s | 118.6 s | 32.3 s | 2155 MB | pass |
| rope | local | 1 | ok | 20 | 19 | 100% | 79% | 100% | 2 | 3 | 1 | 0 | 19 | 100% | 100% | 100% | 65.5 s | 63.4 s | 28.1 s | 2173 MB | fail (accuracy_before) |
| kv-cache | local | 1 | ok | 23 | 15 | 100% | 87% | 100% | 1 | 0 | 0 | 2 | 13 | 100% | 100% | 100% | 94.8 s | 54.8 s | 17.2 s | 2137 MB | pass |
| speculative-decoding | local | 1 | ok | 12 | 23 | 100% | 78% | 100% | 1 | 1 | 0 | 4 | 19 | 100% | 100% | 100% | 66.0 s | 79.3 s | 28.5 s | 2135 MB | fail (accuracy_before changed_share) |
| moe-routing | local | 1 | ok | 24 | 10 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 10 | 100% | 100% | 67% | 52.1 s | 32.1 s | 1.0 s | 2181 MB | fail (facts) |
| dpo | local | 1 | ok | 23 | 27 | 96% | 65% | 75% | 1 | 6 | 0 | 4 | 23 | 100% | 100% | 75% | 88.4 s | 95.0 s | 65.2 s | 2224 MB | fail (accuracy_before) |
| react-pattern | local | 1 | ok | 14 | 32 | 100% | 94% | 100% | 1 | 2 | 0 | 0 | 32 | 100% | 100% | 100% | 82.2 s | 113.2 s | 11.6 s | 2231 MB | pass |
| free-threaded-python | local | 1 | ok | 17 | 29 | 100% | 93% | 100% | 1 | 0 | 0 | 2 | 27 | 100% | 100% | 100% | 105.2 s | 102.0 s | 24.7 s | 2194 MB | pass |
| pandas-arrow | local | 1 | ok | 28 | 85 | 100% | 93% | 67% | 3 | 1 | 0 | 5 | 80 | 100% | 100% | 67% | 147.7 s | 286.8 s | 43.9 s | 2106 MB | fail (facts) |
| polars-lazy | local | 1 | ok | 10 | 21 | 100% | 90% | 100% | 0 | 1 | 0 | 1 | 20 | 100% | 100% | 100% | 61.6 s | 64.3 s | 13.8 s | 1875 MB | pass |
| cap-theorem | local | 1 | ok | 19 | 16 | 100% | 94% | 75% | 0 | 1 | 0 | 0 | 16 | 100% | 100% | 75% | 61.4 s | 51.1 s | 7.8 s | 2698 MB | pass |
| k8s-hpa | local | 1 | ok | 14 | 11 | 100% | 100% | 100% | 3 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 83.5 s | 64.8 s | 1.0 s | 2676 MB | pass |
| terraform-state | local | 1 | ok | 30 | 43 | 100% | 88% | 50% | 1 | 1 | 3 | 1 | 42 | 100% | 100% | 50% | 88.8 s | 133.6 s | 44.7 s | 3113 MB | fail (facts) |
| shap | local | 1 | ok | 22 | 13 | 100% | 85% | 100% | 0 | 1 | 0 | 1 | 12 | 100% | 100% | 100% | 57.3 s | 57.9 s | 14.3 s | 3253 MB | pass |
| k-fold-cv | local | 1 | ok | 16 | 25 | 100% | 88% | 100% | 2 | 0 | 0 | 3 | 22 | 100% | 100% | 100% | 57.4 s | 81.3 s | 25.9 s | 3172 MB | pass |
| hyde | local | 1 | ok | 11 | 24 | 100% | 79% | 100% | 3 | 0 | 2 | 3 | 20 | 100% | 100% | 67% | 58.5 s | 81.0 s | 50.8 s | 3149 MB | fail (accuracy_before changed_share facts) |
| cross-encoder-rerank | local | 1 | ok | 19 | 8 | 100% | 88% | 100% | 0 | 0 | 0 | 1 | 7 | 100% | 100% | 100% | 52.0 s | 30.6 s | 14.2 s | 3164 MB | pass |
| gptq-awq | local | 1 | ok | 27 | 14 | 100% | 86% | 100% | 3 | 1 | 1 | 0 | 14 | 100% | 100% | 100% | 84.0 s | 137.4 s | 32.0 s | 3131 MB | pass |

**local:** 25 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 84%), mean facts 87% (before 89%), mean claims removed 5%, 16 pass the gate.
Check errors: 0 of 587 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Tavily fallback (topped up thin searches): 23 of these reports used it, for 186 sources in all.
Tavily topped up 55 of 125 searches; 0 of 125 came back empty.
Sources by search layer: offline 81, free APIs 18, SearXNG 184, Tavily 186 (of 469; offline and free APIs together 21%).
Questions that passed on every run: 16 of 25.
Pass rate 16/25, 95% Wilson interval 45% to 80%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**Lowest free RAM:** 1875 MB, during polars-lazy local run 1: research. Samples every 15 s are in ram.csv.
