# Stage 2 research eval

Gate: coverage 100%, accuracy at least 95% (and at least 80% before repair), no unchecked claims, at least 6 claims, at most 15% and at most 5 claims removed or rewritten, at least 75% of expected facts in the report body. "Before" columns are the report as written. "Doubted" counts passes the decider overruled. A pass shows the checker accepts the report, not that every sentence is true.

| Question | Mode | Run | Outcome | Sources | Claims before | Coverage before | Accuracy before | Facts before | Doubted | Cited | Rewritten | Removed | Claims | Coverage | Accuracy | Facts | Research | Verify | Repair | Min free RAM | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| python-315 | local | 1 | ok | 8 | 28 | 100% | 93% | 100% | 1 | 1 | 1 | 0 | 28 | 100% | 100% | 100% | 95.7 s | 55.8 s | 14.3 s | 1130 MB | pass |
| python-315 | hybrid | 1 | ok | 27 | 13 | 100% | 100% | 100% | 5 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 28.4 s | 86.2 s | 1.0 s | 1483 MB | pass |
| python-315 | local-tavily | 1 | ok | 28 | 97 | 100% | 95% | 100% | 1 | 2 | 1 | 2 | 95 | 100% | 100% | 100% | 68.2 s | 193.7 s | 28.7 s | 1678 MB | pass |
| python-315 | hybrid-local | 1 | ok | 9 | 12 | 100% | 92% | 100% | 1 | 1 | 0 | 0 | 12 | 100% | 100% | 100% | 51.4 s | 37.3 s | 3.0 s | 2468 MB | pass |
| lora-vs-qlora | local | 1 | ok | 8 | 11 | 100% | 82% | 100% | 2 | 0 | 0 | 2 | 9 | 100% | 100% | 100% | 62.5 s | 24.1 s | 11.0 s | 2544 MB | fail (changed_share) |
| lora-vs-qlora | hybrid | 1 | ok | 21 | 11 | 100% | 91% | 100% | 0 | 0 | 0 | 1 | 10 | 100% | 100% | 100% | 22.1 s | 54.4 s | 18.8 s | 2643 MB | pass |
| lora-vs-qlora | local-tavily | 1 | ok | 28 | 12 | 100% | 58% | 100% | 1 | 1 | 1 | 3 | 9 | 100% | 100% | 100% | 51.9 s | 46.5 s | 41.7 s | 2757 MB | fail (accuracy_before changed_share) |
| lora-vs-qlora | hybrid-local | 1 | ok | 8 | 9 | 100% | 89% | 100% | 1 | 1 | 0 | 0 | 9 | 100% | 100% | 100% | 31.2 s | 29.8 s | 7.5 s | 3098 MB | pass |
| aws-pillars | local | 1 | ok | 8 | 11 | 100% | 82% | 100% | 2 | 1 | 0 | 1 | 10 | 100% | 100% | 100% | 46.6 s | 20.6 s | 7.4 s | 2936 MB | pass |
| aws-pillars | hybrid | 1 | ok | 30 | 14 | 100% | 93% | 100% | 7 | 0 | 0 | 1 | 13 | 100% | 100% | 100% | 20.8 s | 126.3 s | 20.3 s | 2924 MB | pass |
| aws-pillars | local-tavily | 1 | ok | 30 | 30 | 0% | - | 100% | 0 | 18 | 0 | 12 | 18 | 100% | 100% | 100% | 49.3 s | 0.5 s | 125.9 s | 2987 MB | fail (accuracy_before changed_share changed_count) |
| aws-pillars | hybrid-local | 1 | ok | 8 | 7 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 7 | 100% | 100% | 100% | 37.2 s | 25.0 s | 1.0 s | 2981 MB | pass |
| gguf-quants | local | 1 | ok | 11 | 27 | 100% | 89% | 100% | 2 | 1 | 0 | 2 | 25 | 100% | 100% | 100% | 78.5 s | 52.5 s | 15.0 s | 2996 MB | pass |
| gguf-quants | hybrid | 1 | ok | 10 | 23 | 100% | 78% | 100% | 5 | 1 | 0 | 4 | 19 | 100% | 100% | 100% | 23.8 s | 150.5 s | 25.3 s | 3111 MB | fail (accuracy_before changed_share) |
| gguf-quants | local-tavily | 1 | ok | 29 | 14 | 100% | 79% | 100% | 1 | 1 | 1 | 1 | 13 | 100% | 100% | 100% | 60.5 s | 44.3 s | 37.8 s | 3107 MB | fail (accuracy_before) |
| gguf-quants | hybrid-local | 1 | ok | 8 | 12 | 92% | 55% | 100% | 3 | 0 | 0 | 6 | 6 | 100% | 100% | 100% | 43.9 s | 31.3 s | 41.5 s | 2989 MB | fail (accuracy_before changed_share changed_count) |
| self-rag | local | 1 | ok | 14 | 22 | 100% | 82% | 67% | 1 | 1 | 0 | 3 | 19 | 100% | 100% | 33% | 51.4 s | 40.2 s | 17.1 s | 3009 MB | fail (facts) |
| self-rag | hybrid | 1 | ok | 30 | 12 | 100% | 100% | 100% | 8 | 0 | 0 | 0 | 12 | 100% | 100% | 100% | 26.6 s | 69.4 s | 1.0 s | 2974 MB | pass |
| self-rag | local-tavily | 1 | ok | 28 | 13 | 100% | 54% | 100% | 2 | 5 | 0 | 1 | 12 | 100% | 100% | 100% | 45.0 s | 31.8 s | 35.2 s | 2955 MB | fail (accuracy_before) |
| self-rag | hybrid-local | 1 | ok | 9 | 12 | 92% | 100% | 67% | 0 | 0 | 0 | 1 | 11 | 100% | 100% | 67% | 33.8 s | 33.2 s | 6.3 s | 2916 MB | fail (facts) |
| bm25 | local | 1 | ok | 8 | 14 | 100% | 64% | 100% | 0 | 2 | 1 | 2 | 12 | 100% | 100% | 100% | 95.5 s | 26.2 s | 21.7 s | 3008 MB | fail (accuracy_before changed_share) |
| bm25 | hybrid | 1 | ok | 12 | 21 | 95% | 90% | 100% | 3 | 2 | 0 | 1 | 20 | 100% | 100% | 100% | 24.4 s | 112.2 s | 14.3 s | 3128 MB | pass |
| bm25 | local-tavily | 1 | ok | 25 | 21 | 100% | 95% | 100% | 0 | 0 | 0 | 1 | 20 | 100% | 100% | 100% | 45.5 s | 41.3 s | 18.1 s | 2987 MB | pass |
| bm25 | hybrid-local | 1 | ok | 8 | 14 | 100% | 64% | 100% | 0 | 1 | 0 | 4 | 10 | 100% | 100% | 100% | 49.1 s | 70.9 s | 21.2 s | 2957 MB | fail (accuracy_before changed_share) |
| hnsw | local | 1 | ok | 12 | 14 | 100% | 71% | 50% | 1 | 1 | 2 | 1 | 13 | 100% | 100% | 50% | 42.0 s | 28.3 s | 22.4 s | 3133 MB | fail (accuracy_before changed_share facts) |
| hnsw | hybrid | 1 | ok | 19 | 17 | 100% | 94% | 100% | 1 | 0 | 1 | 0 | 17 | 100% | 100% | 100% | 20.4 s | 104.0 s | 14.7 s | 3014 MB | pass |
| hnsw | local-tavily | 1 | ok | 29 | 58 | 100% | 97% | 75% | 1 | 2 | 0 | 0 | 58 | 100% | 100% | 75% | 63.4 s | 121.1 s | 14.1 s | 2992 MB | pass |
| hnsw | hybrid-local | 1 | ok | 13 | 11 | 100% | 100% | 50% | 0 | 0 | 0 | 0 | 11 | 100% | 100% | 50% | 32.1 s | 22.0 s | 1.0 s | 3130 MB | fail (facts) |
| flash-attention | local | 1 | ok | 8 | 12 | 100% | 75% | 0% | 1 | 1 | 2 | 0 | 12 | 100% | 100% | 0% | 41.6 s | 26.1 s | 16.0 s | 3106 MB | fail (accuracy_before changed_share facts) |
| flash-attention | hybrid | 1 | ok | 21 | 17 | 100% | 100% | 100% | 5 | 0 | 0 | 0 | 16 | 100% | 100% | 100% | 20.7 s | 96.3 s | 1.0 s | 3016 MB | pass |
| flash-attention | local-tavily | 1 | ok | 30 | 12 | 100% | 75% | 100% | 1 | 1 | 0 | 2 | 10 | 100% | 100% | 100% | 47.0 s | 28.2 s | 22.7 s | 2964 MB | fail (accuracy_before changed_share) |
| flash-attention | hybrid-local | 1 | ok | 11 | 10 | 100% | 90% | 75% | 0 | 0 | 0 | 1 | 9 | 100% | 100% | 75% | 26.2 s | 21.3 s | 5.3 s | 2973 MB | pass |
| rope | local | 1 | ok | 12 | 20 | 100% | 95% | 75% | 0 | 0 | 0 | 1 | 19 | 100% | 100% | 75% | 53.6 s | 36.9 s | 4.5 s | 2989 MB | pass |
| rope | hybrid | 1 | ok | 21 | 12 | 100% | 100% | 75% | 2 | 0 | 0 | 0 | 12 | 100% | 100% | 75% | 21.8 s | 75.5 s | 1.1 s | 2927 MB | pass |
| rope | local-tavily | 1 | ok | 23 | 27 | 100% | 96% | 100% | 1 | 1 | 0 | 0 | 27 | 100% | 100% | 100% | 49.3 s | 61.9 s | 6.7 s | 2918 MB | pass |
| rope | hybrid-local | 1 | ok | 8 | 10 | 100% | 90% | 50% | 1 | 0 | 0 | 1 | 9 | 100% | 100% | 25% | 23.0 s | 43.5 s | 4.5 s | 2937 MB | fail (facts) |
| kv-cache | local | 1 | ok | 10 | 15 | 100% | 93% | 67% | 1 | 0 | 0 | 1 | 14 | 100% | 100% | 67% | 67.4 s | 31.1 s | 5.7 s | 2953 MB | fail (facts) |
| kv-cache | hybrid | 1 | ok | 13 | 18 | 94% | 94% | 67% | 5 | 2 | 0 | 0 | 18 | 100% | 100% | 67% | 29.7 s | 89.5 s | 5.0 s | 3240 MB | fail (facts) |
| kv-cache | local-tavily | 1 | ok | 19 | 19 | 100% | 95% | 100% | 0 | 0 | 0 | 1 | 18 | 100% | 100% | 100% | 53.4 s | 43.1 s | 15.4 s | 2646 MB | pass |
| kv-cache | hybrid-local | 1 | ok | 13 | 7 | 71% | 100% | 100% | 0 | 0 | 0 | 2 | 5 | 100% | 100% | 67% | 22.0 s | 25.8 s | 6.8 s | 2538 MB | fail (few_claims changed_share facts) |
| speculative-decoding | local | 1 | ok | 8 | 11 | 100% | 82% | 100% | 0 | 0 | 2 | 0 | 11 | 100% | 100% | 100% | 53.2 s | 24.0 s | 12.8 s | 2673 MB | fail (changed_share) |
| speculative-decoding | hybrid | 1 | ok | 30 | 21 | 100% | 100% | 100% | 4 | 0 | 0 | 0 | 21 | 100% | 100% | 100% | 27.6 s | 108.8 s | 4.0 s | 2637 MB | pass |
| speculative-decoding | local-tavily | 1 | ok | 29 | 28 | 100% | 96% | 100% | 1 | 1 | 0 | 0 | 28 | 100% | 100% | 100% | 49.7 s | 70.0 s | 18.7 s | 2679 MB | pass |
| speculative-decoding | hybrid-local | 1 | ok | 9 | 6 | 100% | 83% | 100% | 0 | 0 | 1 | 0 | 6 | 100% | 100% | 75% | 25.2 s | 35.1 s | 13.2 s | 2672 MB | fail (changed_share) |
| moe-routing | local | 1 | ok | 24 | 32 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 32 | 100% | 100% | 100% | 61.2 s | 58.8 s | 1.0 s | 2609 MB | pass |
| moe-routing | hybrid | 1 | ok | 19 | 14 | 100% | 100% | 67% | 5 | 0 | 0 | 0 | 14 | 100% | 100% | 67% | 27.1 s | 97.6 s | 1.0 s | 2600 MB | fail (facts) |
| moe-routing | local-tavily | 1 | ok | 28 | 14 | 100% | 86% | 100% | 0 | 0 | 0 | 2 | 12 | 100% | 100% | 100% | 43.8 s | 38.2 s | 23.9 s | 2733 MB | pass |
| moe-routing | hybrid-local | 1 | ok | 8 | 9 | 100% | 89% | 100% | 1 | 0 | 0 | 1 | 8 | 100% | 100% | 100% | 27.9 s | 22.2 s | 5.0 s | 2729 MB | pass |
| dpo | local | 1 | ok | 9 | 14 | 100% | 93% | 75% | 1 | 0 | 0 | 1 | 13 | 100% | 100% | 75% | 42.5 s | 28.8 s | 4.5 s | 2774 MB | pass |
| dpo | hybrid | 1 | ok | 19 | 26 | 96% | 96% | 75% | 9 | 0 | 0 | 2 | 24 | 100% | 100% | 75% | 24.2 s | 164.8 s | 14.7 s | 2729 MB | pass |
| dpo | local-tavily | 1 | ok | 28 | 17 | 100% | 82% | 100% | 0 | 1 | 0 | 2 | 15 | 100% | 100% | 100% | 48.2 s | 36.0 s | 44.5 s | 2698 MB | pass |
| dpo | hybrid-local | 1 | ok | 10 | 18 | 100% | 89% | 100% | 0 | 0 | 0 | 2 | 16 | 100% | 100% | 100% | 28.1 s | 51.6 s | 8.6 s | 2703 MB | pass |
| react-pattern | local | 1 | ok | 8 | 21 | 100% | 95% | 75% | 0 | 0 | 0 | 1 | 20 | 100% | 100% | 75% | 48.1 s | 39.1 s | 4.1 s | 2733 MB | pass |
| react-pattern | hybrid | 1 | ok | 29 | 13 | 100% | 100% | 100% | 3 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 23.1 s | 109.4 s | 12.6 s | 2522 MB | pass |
| react-pattern | local-tavily | 1 | ok | 26 | 162 | 100% | 97% | 100% | 2 | 2 | 0 | 3 | 159 | 100% | 100% | 100% | 93.0 s | 336.8 s | 38.3 s | 2571 MB | fail (unchecked) |
| react-pattern | hybrid-local | 1 | ok | 8 | 13 | 100% | 85% | 75% | 1 | 0 | 0 | 2 | 11 | 100% | 100% | 75% | 56.4 s | 37.9 s | 9.9 s | 2534 MB | fail (changed_share) |
| free-threaded-python | local | 1 | ok | 9 | 1 | 0% | - | 0% | 0 | 0 | 0 | 1 | 0 | - | - | 0% | 62.9 s | 0.5 s | 8.2 s | 2584 MB | fail (coverage accuracy few_claims accuracy_before changed_share facts) |
| free-threaded-python | hybrid | 1 | ok | 30 | 16 | 100% | 94% | 100% | 5 | 0 | 0 | 1 | 15 | 100% | 100% | 100% | 26.2 s | 111.5 s | 14.3 s | 2547 MB | pass |
| free-threaded-python | local-tavily | 1 | ok | 28 | 12 | 100% | 58% | 100% | 3 | 2 | 1 | 2 | 10 | 100% | 100% | 100% | 47.3 s | 32.3 s | 48.9 s | 2598 MB | fail (accuracy_before changed_share) |
| free-threaded-python | hybrid-local | 1 | ok | 8 | 7 | 100% | 100% | 75% | 0 | 0 | 0 | 0 | 7 | 100% | 100% | 75% | 25.6 s | 34.8 s | 1.1 s | 2632 MB | pass |
| pandas-arrow | local | 1 | ok | 8 | 8 | 88% | 0% | 67% | 5 | 0 | 2 | 6 | 2 | 100% | 100% | 33% | 58.9 s | 16.9 s | 31.1 s | 2575 MB | fail (few_claims accuracy_before changed_share changed_count facts) |
| pandas-arrow | hybrid | 1 | ok | 12 | 12 | 100% | 92% | 67% | 4 | 0 | 0 | 1 | 11 | 100% | 100% | 67% | 21.3 s | 73.5 s | 7.2 s | 2593 MB | fail (facts) |
| pandas-arrow | local-tavily | 1 | ok | 27 | 28 | 100% | 96% | 67% | 0 | 1 | 0 | 0 | 28 | 100% | 100% | 67% | 54.3 s | 57.9 s | 10.3 s | 2618 MB | fail (facts) |
| pandas-arrow | hybrid-local | 1 | ok | 8 | 7 | 100% | 71% | 33% | 2 | 0 | 0 | 2 | 5 | 100% | 100% | 33% | 59.6 s | 14.6 s | 7.1 s | 2563 MB | fail (few_claims accuracy_before changed_share facts) |
| polars-lazy | local | 1 | ok | 6 | 1 | 100% | 100% | 33% | 0 | 0 | 0 | 0 | 1 | 100% | 100% | 33% | 67.2 s | 5.5 s | 0.9 s | 2604 MB | fail (few_claims facts) |
| polars-lazy | hybrid | 1 | ok | 11 | 24 | 100% | 79% | 100% | 9 | 0 | 0 | 5 | 19 | 100% | 100% | 100% | 20.2 s | 134.4 s | 24.8 s | 2575 MB | fail (accuracy_before changed_share) |
| polars-lazy | local-tavily | 1 | ok | 19 | 15 | 100% | 93% | 100% | 0 | 1 | 0 | 0 | 15 | 100% | 100% | 100% | 46.8 s | 42.2 s | 6.6 s | 2527 MB | pass |
| polars-lazy | hybrid-local | 1 | ok | 10 | 6 | 100% | 83% | 67% | 0 | 0 | 0 | 1 | 5 | 100% | 100% | 67% | 27.9 s | 11.0 s | 7.3 s | 2684 MB | fail (few_claims changed_share facts) |
| cap-theorem | local | 1 | ok | 3 | 10 | 100% | 80% | 75% | 1 | 0 | 0 | 2 | 8 | 100% | 100% | 75% | 59.1 s | 21.8 s | 10.4 s | 2615 MB | fail (changed_share) |
| cap-theorem | hybrid | 1 | ok | 14 | 13 | 100% | 100% | 100% | 1 | 0 | 0 | 0 | 13 | 100% | 100% | 100% | 22.5 s | 92.6 s | 1.0 s | 2583 MB | pass |
| cap-theorem | local-tavily | 1 | ok | 28 | 9 | 100% | 89% | 75% | 0 | 1 | 0 | 0 | 9 | 100% | 100% | 75% | 44.5 s | 21.0 s | 42.5 s | 2590 MB | pass |
| cap-theorem | hybrid-local | 1 | ok | 9 | 18 | 94% | 100% | 75% | 1 | 1 | 0 | 0 | 18 | 100% | 100% | 75% | 37.2 s | 40.8 s | 4.8 s | 3101 MB | pass |
| k8s-hpa | local | 1 | ok | 9 | 1 | 100% | 0% | 75% | 0 | 0 | 1 | 0 | 7 | 100% | 100% | 50% | 60.9 s | 13.0 s | 41.2 s | 3118 MB | fail (accuracy_before changed_share facts) |
| k8s-hpa | hybrid | 1 | ok | 10 | 13 | 92% | 83% | 100% | 0 | 1 | 0 | 2 | 11 | 100% | 100% | 75% | 25.1 s | 48.0 s | 14.3 s | 3023 MB | fail (changed_share) |
| k8s-hpa | local-tavily | 1 | ok | 29 | 17 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 17 | 100% | 100% | 100% | 47.9 s | 37.2 s | 1.0 s | 2989 MB | pass |
| k8s-hpa | hybrid-local | 1 | ok | 8 | 11 | 91% | 100% | 50% | 0 | 0 | 0 | 1 | 10 | 100% | 100% | 25% | 36.1 s | 28.3 s | 4.4 s | 3001 MB | fail (facts) |
| terraform-state | local | 1 | ok | 8 | 9 | 100% | 89% | 100% | 0 | 0 | 1 | 0 | 9 | 100% | 100% | 100% | 65.7 s | 18.5 s | 7.4 s | 2990 MB | pass |
| terraform-state | hybrid | 1 | ok | 10 | 13 | 100% | 92% | 100% | 2 | 0 | 0 | 1 | 12 | 100% | 100% | 100% | 21.4 s | 66.7 s | 7.8 s | 3109 MB | pass |
| terraform-state | local-tavily | 1 | ok | 30 | 33 | 100% | 94% | 75% | 2 | 0 | 1 | 1 | 32 | 100% | 100% | 75% | 50.5 s | 64.4 s | 20.8 s | 3018 MB | pass |
| terraform-state | hybrid-local | 1 | ok | 8 | 10 | 100% | 80% | 100% | 1 | 0 | 0 | 2 | 8 | 100% | 100% | 100% | 42.7 s | 29.2 s | 9.0 s | 3022 MB | fail (changed_share) |
| shap | local | 1 | ok | 14 | 13 | 100% | 77% | 100% | 2 | 0 | 1 | 2 | 10 | 100% | 100% | 100% | 45.6 s | 25.3 s | 16.4 s | 3056 MB | fail (accuracy_before changed_share) |
| shap | hybrid | 1 | ok | 30 | 15 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 15 | 100% | 100% | 100% | 22.3 s | 60.5 s | 1.0 s | 3013 MB | pass |
| shap | local-tavily | 1 | ok | 28 | 23 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 23 | 100% | 100% | 100% | 50.4 s | 51.2 s | 1.1 s | 2985 MB | pass |
| shap | hybrid-local | 1 | ok | 13 | 5 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 5 | 100% | 100% | 100% | 34.7 s | 21.4 s | 1.0 s | 2960 MB | fail (few_claims) |
| k-fold-cv | local | 1 | ok | 10 | 20 | 100% | 90% | 33% | 2 | 0 | 0 | 2 | 18 | 100% | 100% | 33% | 45.6 s | 35.7 s | 10.4 s | 3032 MB | fail (facts) |
| k-fold-cv | hybrid | 1 | ok | 28 | 14 | 100% | 100% | 100% | 2 | 0 | 0 | 0 | 14 | 100% | 100% | 100% | 19.5 s | 95.8 s | 1.0 s | 2995 MB | pass |
| k-fold-cv | local-tavily | 1 | ok | 28 | 19 | 100% | 90% | 67% | 1 | 2 | 0 | 0 | 19 | 100% | 100% | 67% | 42.0 s | 34.1 s | 18.9 s | 3044 MB | fail (facts) |
| k-fold-cv | hybrid-local | 1 | ok | 13 | 11 | 91% | 100% | 67% | 0 | 0 | 0 | 1 | 10 | 100% | 100% | 67% | 28.2 s | 30.0 s | 5.8 s | 3100 MB | fail (facts) |
| hyde | local | 1 | ok | 8 | 21 | 100% | 95% | 100% | 1 | 0 | 0 | 1 | 20 | 100% | 100% | 100% | 45.8 s | 39.6 s | 7.5 s | 3033 MB | pass |
| hyde | hybrid | 1 | ok | 30 | 17 | 100% | 94% | 100% | 9 | 0 | 0 | 1 | 16 | 100% | 100% | 100% | 21.7 s | 128.8 s | 15.4 s | 3093 MB | pass |
| hyde | local-tavily | 1 | ok | 30 | 25 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 25 | 100% | 100% | 100% | 46.9 s | 50.3 s | 1.0 s | 3050 MB | pass |
| hyde | hybrid-local | 1 | ok | 8 | 12 | 100% | 92% | 100% | 2 | 0 | 0 | 1 | 11 | 100% | 100% | 100% | 24.3 s | 41.8 s | 4.8 s | 3078 MB | pass |
| cross-encoder-rerank | local | 1 | ok | 8 | 18 | 100% | 94% | 67% | 1 | 0 | 0 | 1 | 17 | 100% | 100% | 67% | 62.9 s | 34.9 s | 4.7 s | 3113 MB | fail (facts) |
| cross-encoder-rerank | hybrid | 1 | ok | 17 | 12 | 100% | 92% | 100% | 1 | 0 | 0 | 1 | 11 | 100% | 100% | 100% | 29.2 s | 121.8 s | 30.4 s | 3072 MB | pass |
| cross-encoder-rerank | local-tavily | 1 | ok | 27 | 18 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 18 | 100% | 100% | 100% | 51.7 s | 47.6 s | 1.0 s | 2968 MB | pass |
| cross-encoder-rerank | hybrid-local | 1 | ok | 8 | 7 | 100% | 86% | 100% | 0 | 1 | 0 | 0 | 7 | 100% | 100% | 100% | 27.2 s | 17.0 s | 4.1 s | 3086 MB | pass |
| gptq-awq | local | 1 | ok | 16 | 12 | 100% | 100% | 100% | 0 | 0 | 0 | 0 | 12 | 100% | 100% | 100% | 51.6 s | 25.5 s | 1.0 s | 3021 MB | pass |
| gptq-awq | hybrid | 1 | ok | 10 | 14 | 93% | 100% | 100% | 2 | 1 | 0 | 0 | 14 | 100% | 100% | 100% | 21.2 s | 95.1 s | 3.8 s | 2994 MB | pass |
| gptq-awq | local-tavily | 1 | ok | 29 | 18 | 100% | 72% | 100% | 6 | 2 | 0 | 3 | 15 | 100% | 100% | 100% | 57.8 s | 64.2 s | 31.9 s | 2941 MB | fail (accuracy_before changed_share) |
| gptq-awq | hybrid-local | 1 | ok | 8 | 9 | 78% | 86% | 100% | 1 | 0 | 0 | 3 | 6 | 100% | 100% | 100% | 52.9 s | 17.1 s | 9.2 s | 2936 MB | fail (changed_share) |

**local:** 25 reports, mean coverage 96% (before repair 96%), mean accuracy 96% (before 77%), mean facts 71% (before 74%), mean claims removed 13%, 10 pass the gate.
Check errors: 0 of 366 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Sources by search layer: offline 47, free APIs 169, SearXNG 31, Tavily 0 (of 247; offline and free APIs together 87%).
Questions that passed on every run: 10 of 25.
Pass rate 10/25, 95% Wilson interval 23% to 59%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**hybrid:** 25 reports, mean coverage 100% (before repair 99%), mean accuracy 100% (before 94%), mean facts 93% (before 94%), mean claims removed 5%, 19 pass the gate.
Check errors: 0 of 395 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Questions that passed on every run: 19 of 25.
Pass rate 19/25, 95% Wilson interval 57% to 89%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**local-tavily:** 25 reports, mean coverage 100% (before repair 96%), mean accuracy 100% (before 84%), mean facts 94% (before 94%), mean claims removed 7%, 15 pass the gate.
Check errors: 2 of 741 claims (0.3%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Questions that passed on every run: 15 of 25.
Pass rate 15/25, 95% Wilson interval 41% to 77%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**hybrid-local:** 25 reports, mean coverage 100% (before repair 96%), mean accuracy 100% (before 89%), mean facts 79% (before 83%), mean claims removed 12%, 10 pass the gate.
Check errors: 0 of 253 claims (0.0%). The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
Sources by search layer: offline 29, free APIs 157, SearXNG 45, Tavily 0 (of 231; offline and free APIs together 81%).
Questions that passed on every run: 10 of 25.
Pass rate 10/25, 95% Wilson interval 23% to 59%. Runs of the same question are not independent, so with more than one run per question the true interval is wider.

**local vs hybrid, paired by question and run:** 25 pairs; both pass 8, neither 4, only local 2, only hybrid 11. Exact McNemar p = 0.0225 (under 0.05 is a real difference).

**local vs local-tavily, paired by question and run:** 25 pairs; both pass 6, neither 6, only local 4, only local-tavily 9. Exact McNemar p = 0.2668 (under 0.05 is a real difference).

**local vs hybrid-local, paired by question and run:** 25 pairs; both pass 5, neither 10, only local 5, only hybrid-local 5. Exact McNemar p = 1.0 (under 0.05 is a real difference).

**hybrid vs local-tavily, paired by question and run:** 25 pairs; both pass 11, neither 2, only hybrid 8, only local-tavily 4. Exact McNemar p = 0.3877 (under 0.05 is a real difference).

**hybrid vs hybrid-local, paired by question and run:** 25 pairs; both pass 9, neither 5, only hybrid 10, only hybrid-local 1. Exact McNemar p = 0.0117 (under 0.05 is a real difference).

**local-tavily vs hybrid-local, paired by question and run:** 25 pairs; both pass 6, neither 6, only local-tavily 9, only hybrid-local 4. Exact McNemar p = 0.2668 (under 0.05 is a real difference).

**Lowest free RAM:** 1130 MB, during python-315 local run 1: research. Samples every 15 s are in ram.csv.
