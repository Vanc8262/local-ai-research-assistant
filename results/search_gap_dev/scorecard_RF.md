# Research bench v1 scorecard (dev split)

A referee pass means the referee accepted the report, not that every sentence is true.

Referee error rates: the referee is checker minicheck at 0.219902 with doc_prefix. The rates were measured on claim and source pairs: referee calibration v3 holdout look 1: 140 pairs labelled by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md). It marked 92.9% of the supported statements as supported and caught 60.0% of the not_supported statements. So about 40.0% of unsupported statements pass as supported, and about 7.1% of supported statements are counted as errors, so errors through can be off in either direction. Facts right is also judged by the referee: it counts facts only in statements the referee accepted. Every candidate is judged by the same referee, so they are compared on equal terms.

Pass line: facts right at least 75% and errors through at most 10% on the test split, plus fit. Errors through is pooled over all final statements: the not_supported statements of all the card's reports over all their statements. Fit: fully on the GPU at 32768 context, free RAM never below 2048 MB, at most 60 minutes per report, at most 10% of runs without a report. `gpu?` means the offload was not recorded, so the GPU check is unknown and not counted as a failure.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair is tested on its own, with no multiple-comparison correction). A measure needs at least 10 shared questions to separate a pair; with fewer it counts as tied. When both are tied, the lower median minutes per report wins the pair. Errors through is compared only on questions where both produced a report: a failed run already costs facts right (it counts as 0) and counts toward the fit check's limit on runs without a report; per question it is pooled over that question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts right, median minutes and candidate key. The intervals in the table are each card's own, unpaired bootstrap over questions; the ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals overlap can still be separated.

This is the dev split: the pass line counts only on the test split.

Referee failed: the share of the card's statements the referee could not judge (counted as unclear); a card above 2.0% is refused. Check errors: the share of claims the checker gave no verdict on (cut off, empty or unreadable); they stay unchecked and unrepaired.

| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Check errors | Median minutes | Flags | Pass line |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| - | qwen-9b | eval-20261215-064249-2628e8 | cd76ec205963-6033a58c2-9d6426b954dd | cd76ec205963 | fail: ram, gpu? | 84.7% (77.3% to 91.7%) | 2.6% (1.4% to 4.1%) | 0.0% | 0.0% | 2.9 | fallback on | miss |

## Referee calibration

Minimums: supported recall 0.9, not_supported recall 0.85.

**PINNED WITH DOCUMENTED ERROR RATES (Van, 2026-12-13): the calibration minimums were not met.**

- supported recall: 79 of 85 = 0.929; 95% interval 0.85 to 0.97; minimum 0.9 (pass)
- not_supported recall: 33 of 55 = 0.600; 95% interval 0.47 to 0.72; minimum 0.85 (fail)
- measured on: referee calibration v3 holdout look 1 (2026-12-13), 140 fresh pairs labelled blind by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md)
- agreement: kappa(referee, Van) 0.523, kappa(referee, Claude) 0.552, kappa(Van, Claude) 0.642 before adjudication; the v3 agreement bar missed by 0.005
- second measurement: v2 holdout look 1 (2026-12-12), 160 pairs, Claude's labels: supported 121 of 126 = 0.960, not_supported 22 of 34 = 0.647, kappa 0.657 (results/referee_rework_v2/report.md)
- judgements that failed (gateway or reply errors): 0 of 140
- what it means: about 4 in 10 unsupported statements pass as supported and about 1 in 14 supported statements is counted as an error, so errors through can be off in either direction; with these rates it reads high when the true share is below about 15%. Facts right is also judged by the referee. Every candidate is judged by the same pinned referee, so they are compared on equal terms.
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: checker minicheck at 0.219902 with doc_prefix (setup hash 7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268)
- referee GGUF sha256: 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1

## Per question

Facts right / errors through / minutes; facts and minutes averaged over runs, errors through pooled over the runs' statements.

| Question | qwen-9b (local, eval-20261215-064249-2628e8) |
|---|---|
| aws-pillars | 100.0% / 2.5% / 4.0 |
| bm25 | 100.0% / 3.4% / 3.7 |
| cap-theorem | 75.0% / 0.0% / 2.0 |
| cross-encoder-rerank | 100.0% / 0.0% / 1.6 |
| dpo | 75.0% / 8.7% / 4.1 |
| flash-attention | 75.0% / 2.9% / 3.9 |
| free-threaded-python | 100.0% / 3.7% / 3.9 |
| gguf-quants | 75.0% / 0.0% / 2.9 |
| gptq-awq | 100.0% / 21.4% / 4.2 |
| hnsw | 50.0% / 0.0% / 2.3 |
| hyde | 66.7% / 5.0% / 3.2 |
| k-fold-cv | 100.0% / 4.5% / 2.7 |
| k8s-hpa | 50.0% / 9.1% / 2.5 |
| kv-cache | 100.0% / 0.0% / 2.8 |
| lora-vs-qlora | 100.0% / 0.0% / 2.8 |
| moe-routing | 66.7% / 0.0% / 1.4 |
| pandas-arrow | 66.7% / 1.4% / 8.0 |
| polars-lazy | 100.0% / 0.0% / 2.3 |
| python-315 | 66.7% / 0.0% / 3.4 |
| react-pattern | 100.0% / 3.1% / 3.5 |
| rope | 100.0% / 0.0% / 2.6 |
| self-rag | 100.0% / 0.0% / 2.0 |
| shap | 100.0% / 0.0% / 2.2 |
| speculative-decoding | 100.0% / 0.0% / 2.9 |
| terraform-state | 50.0% / 0.0% / 4.5 |

A referee pass means the referee accepted the report, not that every sentence is true.
