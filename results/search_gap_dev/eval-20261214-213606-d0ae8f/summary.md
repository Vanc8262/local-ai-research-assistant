# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-315 | local | 1 | ok | 8 | 41 | 100% | 93% | 100% | 3 | 1 | 0 | 2 | 39 | 100% | 100% | 100% | 48.3 s | 81.0 s | 12.8 s | 2106 MB | pass |
| lora-vs-qlora | local | 1 | ok | 10 | 8 | 100% | 75% | 100% | 1 | 1 | 0 | 1 | 7 | 100% | 100% | 100% | 46.2 s | 42.4 s | 20.5 s | 2159 MB | fail (accuracy_before) |
| aws-pillars | local | 1 | ok | 8 | 43 | 100% | 88% | 100% | 2 | 2 | 0 | 3 | 40 | 100% | 100% | 100% | 72.9 s | 127.1 s | 26.7 s | 2121 MB | pass |
| gguf-quants | local | 1 | ok | 8 | 21 | 100% | 67% | 100% | 3 | 3 | 0 | 4 | 17 | 100% | 100% | 75% | 68.8 s | 76.8 s | 64.0 s | 2161 MB | fail (accuracy_before changed_share) |
| self-rag | local | 1 | ok | 8 | 22 | 100% | 86% | 100% | 2 | 1 | 1 | 1 | 21 | 100% | 100% | 100% | 59.1 s | 69.1 s | 24.7 s | 2255 MB | pass |
| bm25 | local | 1 | ok | 8 | 25 | 100% | 88% | 100% | 1 | 0 | 0 | 3 | 22 | 100% | 100% | 100% | 63.9 s | 89.8 s | 25.2 s | 2192 MB | pass |
| hnsw | local | 1 | ok | 8 | 11 | 100% | 91% | 75% | 1 | 1 | 0 | 0 | 11 | 100% | 100% | 75% | 51.2 s | 35.1 s | 4.4 s | 2205 MB | pass |
| flash-attention | local | 1 | ok | 8 | 25 | 100% | 88% | 75% | 1 | 0 | 0 | 3 | 22 | 100% | 100% | 75% | 88.2 s | 81.7 s | 25.5 s | 2173 MB | pass |
| rope | local | 1 | ok | 8 | 25 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 25 | 100% | 100% | 75% | 62.4 s | 77.3 s | 1.1 s | 2220 MB | pass |
| kv-cache | local | 1 | ok | 9 | 16 | 100% | 81% | 100% | 2 | 0 | 2 | 1 | 15 | 100% | 100% | 100% | 66.9 s | 52.2 s | 26.9 s | 2192 MB | fail (changed_share) |
| speculative-decoding | local | 1 | ok | 19 | 18 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 18 | 100% | 100% | 100% | 68.4 s | 67.0 s | 1.0 s | 2164 MB | pass |
| moe-routing | local | 1 | ok | 8 | 1 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 1 | 100% | 100% | 67% | 53.4 s | 13.9 s | 0.9 s | 2133 MB | fail (few_claims facts) |
| dpo | local | 1 | ok | 12 | 22 | 100% | 82% | 75% | 3 | 1 | 2 | 1 | 21 | 100% | 100% | 75% | 60.5 s | 75.9 s | 31.3 s | 2146 MB | pass |
| react-pattern | local | 1 | ok | 8 | 113 | 100% | 82% | 100% | 7 | 0 | 3 | 17 | 96 | 100% | 100% | 100% | 130.1 s | 346.3 s | 141.6 s | 2112 MB | fail (changed_share changed_count) |
| free-threaded-python | local | 1 | ok | 6 | 16 | 100% | 88% | 100% | 2 | 1 | 0 | 1 | 15 | 100% | 100% | 100% | 58.7 s | 51.9 s | 15.0 s | 2101 MB | pass |
| pandas-arrow | local | 1 | ok | 8 | 15 | 100% | 93% | 33% | 1 | 0 | 0 | 1 | 14 | 100% | 100% | 33% | 90.0 s | 46.8 s | 8.1 s | 2165 MB | fail (facts) |
| polars-lazy | local | 1 | ok | 8 | 20 | 100% | 100% | 67% | 0 | 0 | 0 | 0 | 20 | 100% | 100% | 67% | 70.2 s | 58.0 s | 0.9 s | 2127 MB | fail (facts) |
| cap-theorem | local | 1 | ok | 9 | 11 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 100% | 59.3 s | 38.4 s | 0.9 s | 2111 MB | pass |
| k8s-hpa | local | 1 | ok | 15 | 11 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 75% | 94.4 s | 39.0 s | 0.9 s | 2155 MB | pass |
| terraform-state | local | 1 | ok | 8 | 21 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 21 | 100% | 100% | 50% | 84.2 s | 53.6 s | 0.9 s | 2163 MB | fail (facts) |
| shap | local | 1 | ok | 23 | 33 | 100% | 97% | 100% | 1 | 0 | 0 | 1 | 32 | 100% | 100% | 100% | 66.5 s | 93.6 s | 7.6 s | 2147 MB | pass |
| k-fold-cv | local | 1 | ok | 12 | 21 | 100% | 90% | 100% | 0 | 0 | 1 | 1 | 20 | 100% | 100% | 100% | 58.0 s | 66.4 s | 16.6 s | 2109 MB | pass |
| hyde | local | 1 | ok | 8 | 15 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 15 | 100% | 100% | 100% | 49.4 s | 46.3 s | 0.9 s | 2094 MB | pass |
| cross-encoder-rerank | local | 1 | ok | 20 | 9 | 100% | 44% | 33% | 2 | 0 | 1 | 4 | 5 | 100% | 100% | 0% | 64.1 s | 30.7 s | 46.6 s | 2600 MB | fail (few_claims accuracy_before changed_share facts) |
| gptq-awq | local | 1 | ok | 13 | 10 | 100% | 50% | 100% | 1 | 0 | 3 | 2 | 8 | 100% | 100% | 100% | 57.1 s | 38.8 s | 59.1 s | 2645 MB | fail (accuracy_before changed_share) |

**local:** 25 reports, mean coverage 100% (before repair 100%), mean accuracy 100% (before 87%), mean facts 83% (before 85%), mean claims removed 7%, 15 pass the gate.
Check errors: 0 of 573 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Tavily topped up 0 of 125 searches; 3 of 125 came back empty.
Sources by search layer: offline 56, free APIs 22, SearXNG 182, Tavily 0 (of 260; offline and free APIs together 30%).
Questions that passed on every run: 15 of 25.
Pass rate 15/25, 95% Wilson interval 41% to 77%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**Lowest free RAM:** 2094 MB, during hyde local run 1: research. Samples every 15 s are in ram.csv.
