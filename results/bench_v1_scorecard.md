# Research bench v1 scorecard (test split)

A referee pass means the referee accepted the report, not that every sentence is true.

Referee error rates: the referee is checker minicheck at 0.219902 with doc_prefix. The rates were measured on claim and source pairs: referee calibration v3 holdout look 1: 140 pairs labelled by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md). It marked 92.9% of the supported statements as supported and caught 60.0% of the not_supported statements. So about 40.0% of unsupported statements pass as supported, and about 7.1% of supported statements are counted as errors, so errors through can be off in either direction. Facts right is also judged by the referee: it counts facts only in statements the referee accepted. Every candidate is judged by the same referee, so they are compared on equal terms.

Pass line: facts right at least 75% and errors through at most 10% on the test split, plus fit. Errors through is pooled over all final statements: the not_supported statements of all the card's reports over all their statements. Fit: fully on the GPU at 32768 context, free RAM never below 2048 MB, at most 60 minutes per report, at most 10% of runs without a report. `gpu?` means the offload was not recorded, so the GPU check is unknown and not counted as a failure.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair is tested on its own, with no multiple-comparison correction). A measure needs at least 10 shared questions to separate a pair; with fewer it counts as tied. When both are tied, the lower median minutes per report wins the pair. Errors through is compared only on questions where both produced a report: a failed run already costs facts right (it counts as 0) and counts toward the fit check's limit on runs without a report; per question it is pooled over that question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts right, median minutes and candidate key. The intervals in the table are each card's own, unpaired bootstrap over questions; the ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals overlap can still be separated.

Referee failed: the share of the card's statements the referee could not judge (counted as unclear); a card above 2.0% is refused. Check errors: the share of claims the checker gave no verdict on (cut off, empty or unreadable); they stay unchecked and unrepaired.

| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Check errors | Median minutes | Flags | Pass line |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | qwen-9b | eval-20261213-204818-4d7bb5 | cd76ec205963-062aa7333-9d6426b954dd | cd76ec205963 | pass, gpu? | 56.9% (45.6% to 67.9%) | 1.6% (0.4% to 3.0%) | 0.0% | 0.3% | 1.6 | - | miss |
| 2 | gemma-e4b | eval-20261213-162847-f7a825 | 676c35070db6-3f5f22533-0a8084f483b8 | 676c35070db6 | pass, gpu? | 49.2% (39.0% to 59.5%) | 4.5% (1.6% to 7.4%) | 0.0% | 1.1% | 2.9 | - | miss |

## Pairwise comparisons

Differences are first minus second, paired by question.

- qwen-9b vs gemma-e4b: facts right +7.7% (-3.7% to +20.0%) over 25 shared questions; errors through -2.7% (-6.8% to +1.0%) over 25 shared questions; qwen-9b wins the pair on minutes.

## Reference (not ranked)

Rows from another writer in the same eval (hybrid: Gemini writes with Tavily search, the candidate checks and repairs), scored by the same referee. Not a candidate.

| Mode | Checked by | Eval | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Median minutes |
|---|---|---|---|---|---|---|
| hybrid | gemma-e4b | eval-20261213-162847-f7a825 | 86.1% (77.0% to 93.2%) | 3.1% (1.6% to 4.7%) | 0.0% | 6.3 |
| hybrid | qwen-9b | eval-20261213-204818-4d7bb5 | 82.3% (72.8% to 90.2%) | 6.3% (3.6% to 9.2%) | 0.0% | 1.7 |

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

| Question | qwen-9b (local, eval-20261213-204818-4d7bb5) | gemma-e4b (local, eval-20261213-162847-f7a825) | gemma-e4b (hybrid, eval-20261213-162847-f7a825) | qwen-9b (hybrid, eval-20261213-204818-4d7bb5) |
|---|---|---|---|---|
| apple-mlx | 75.0% / 0.0% / 1.7 | 50.0% / 0.0% / 2.6 | 100.0% / 9.1% / 7.8 | 100.0% / 0.0% / 1.8 |
| asyncio-single-thread | 100.0% / 0.0% / 1.4 | 50.0% / 0.0% / 2.3 | 100.0% / 0.0% / 6.7 | 100.0% / 5.9% / 1.9 |
| batch-norm-train-vs-infer | 50.0% / 0.0% / 1.8 | 75.0% / 0.0% / 3.8 | 75.0% / 0.0% / 5.2 | 75.0% / 0.0% / 1.2 |
| boosting-vs-forest | 75.0% / 0.0% / 1.5 | 50.0% / 14.3% / 3.7 | 100.0% / 5.6% / 8.6 | 100.0% / 14.3% / 2.0 |
| bpe-tokenizer | 75.0% / 0.0% / 2.3 | 75.0% / 0.0% / 2.5 | 100.0% / 8.3% / 7.2 | 75.0% / 27.3% / 1.3 |
| circuit-breaker | 100.0% / 8.3% / 1.2 | 25.0% / 0.0% / 3.7 | 100.0% / 0.0% / 7.7 | 100.0% / 0.0% / 1.9 |
| cpython-memory-freeing | 66.7% / 0.0% / 2.0 | 66.7% / 0.0% / 2.4 | 100.0% / 0.0% / 5.1 | 100.0% / 11.1% / 2.4 |
| imbalanced-accuracy | 100.0% / 4.0% / 2.1 | 100.0% / 7.1% / 5.6 | 100.0% / 4.5% / 8.3 | 75.0% / 0.0% / 2.6 |
| lost-in-the-middle | 75.0% / 0.0% / 1.5 | 75.0% / 0.0% / 4.1 | 75.0% / 0.0% / 2.3 | 75.0% / 14.3% / 1.1 |
| mcp-protocol | 20.0% / 11.1% / 1.7 | 20.0% / 0.0% / 4.0 | 80.0% / 0.0% / 5.4 | 60.0% / 15.8% / 2.3 |
| mutation-testing | 75.0% / 0.0% / 1.6 | 75.0% / 0.0% / 3.0 | 100.0% / 6.2% / 7.0 | 100.0% / 5.9% / 1.9 |
| ollama-packaging | 50.0% / 0.0% / 2.0 | 50.0% / 0.0% / 3.4 | 100.0% / 7.7% / 5.9 | 100.0% / 11.1% / 0.9 |
| parquet-columnar | 100.0% / 0.0% / 1.7 | 25.0% / 0.0% / 2.8 | 100.0% / 0.0% / 4.6 | 100.0% / 7.7% / 1.7 |
| python-mro | 25.0% / 0.0% / 1.6 | 50.0% / 0.0% / 3.3 | 75.0% / 0.0% / 7.9 | 75.0% / 7.1% / 1.8 |
| ragas-metrics | 50.0% / 0.0% / 1.5 | 100.0% / 11.8% / 5.1 | 0.0% / 0.0% / 5.9 | 0.0% / 0.0% / 1.4 |
| reflexion-agents | 60.0% / 0.0% / 1.6 | 60.0% / 0.0% / 2.5 | 80.0% / 11.1% / 3.6 | 80.0% / 0.0% / 1.1 |
| rrf-fusion | 33.3% / 0.0% / 2.5 | 33.3% / 12.5% / 4.7 | 100.0% / 0.0% / 7.5 | 66.7% / 0.0% / 1.5 |
| s3-read-after-write | 33.3% / 0.0% / 0.9 | 66.7% / 25.0% / 1.8 | 100.0% / 0.0% / 6.3 | 100.0% / 22.2% / 1.2 |
| semver-numbers | 0.0% / 0.0% / 1.7 | 25.0% / 0.0% / 1.9 | 75.0% / 0.0% / 6.0 | 50.0% / 0.0% / 2.1 |
| simpsons-paradox | 75.0% / 0.0% / 2.3 | 50.0% / 0.0% / 2.9 | 75.0% / 9.1% / 8.0 | 75.0% / 0.0% / 1.1 |
| solid-l-principle | 50.0% / 0.0% / 1.5 | 0.0% / 33.3% / 2.3 | 75.0% / 0.0% / 3.5 | 75.0% / 0.0% / 1.2 |
| sql-window-functions | 33.3% / 0.0% / 1.0 | 33.3% / 0.0% / 2.5 | 66.7% / 0.0% / 4.5 | 100.0% / 9.1% / 1.8 |
| swe-bench | 50.0% / 0.0% / 1.6 | 50.0% / 0.0% / 1.8 | 75.0% / 0.0% / 6.4 | 75.0% / 7.7% / 1.6 |
| temperature-top-p | 0.0% / 0.0% / 1.8 | 0.0% / 0.0% / 4.5 | 100.0% / 7.7% / 11.0 | 100.0% / 0.0% / 2.1 |
| twelve-factor-config | 50.0% / 14.3% / 1.3 | 25.0% / 0.0% / 2.2 | 100.0% / 0.0% / 2.5 | 100.0% / 0.0% / 0.9 |

A referee pass means the referee accepted the report, not that every sentence is true.
