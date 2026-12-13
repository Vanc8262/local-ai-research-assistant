# Research bench v1 scorecard (test split)

A referee pass means the referee accepted the report, not that every sentence is true.

Referee error rates: the referee is checker minicheck at 0.219902 with doc_prefix. The rates were measured on claim and source pairs: referee calibration v3 holdout look 1: 140 pairs labelled by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md). It marked 92.9% of the supported statements as supported and caught 60.0% of the not_supported statements. So about 40.0% of unsupported statements pass as supported, and about 7.1% of supported statements are counted as errors, so errors through can be off in either direction. Facts right is also judged by the referee: it counts facts only in statements the referee accepted. Every candidate is judged by the same referee, so they are compared on equal terms.

Pass line: facts right at least 75% and errors through at most 10% on the test split, plus fit. Errors through is pooled over all final statements: the not_supported statements of all the card's reports over all their statements. Fit: fully on the GPU at 32768 context, free RAM never below 2048 MB, at most 60 minutes per report, at most 10% of runs without a report. `gpu?` means the offload was not recorded, so the GPU check is unknown and not counted as a failure.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair is tested on its own, with no multiple-comparison correction). A measure needs at least 10 shared questions to separate a pair; with fewer it counts as tied. When both are tied, the lower median minutes per report wins the pair. Errors through is compared only on questions where both produced a report: a failed run already costs facts right (it counts as 0) and counts toward the fit check's limit on runs without a report; per question it is pooled over that question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts right, median minutes and candidate key. The intervals in the table are each card's own, unpaired bootstrap over questions; the ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals overlap can still be separated.

Referee failed: the share of the card's statements the referee could not judge (counted as unclear); a card above 2.0% is refused.

| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Median minutes | Flags | Pass line |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gemma-e4b | eval-20261212-223816-5d9520 | 676c35070db6-43ed08df3-8b7111bcf0dc | 676c35070db6 | pass, gpu? | 52.9% (43.7% to 62.7%) | 1.7% (0.0% to 4.0%) | 0.0% | 3.1 | - | miss |

## Reference (not ranked)

Rows from another writer in the same eval (hybrid: Gemini writes with Tavily search, the candidate checks and repairs), scored by the same referee. Not a candidate.

| Mode | Checked by | Eval | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Median minutes |
|---|---|---|---|---|---|---|
| hybrid | gemma-e4b | eval-20261212-223816-5d9520 | 79.1% (68.3% to 88.5%) | 4.2% (2.2% to 6.5%) | 0.0% | 5.9 |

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

| Question | gemma-e4b (local, eval-20261212-223816-5d9520) | gemma-e4b (hybrid, eval-20261212-223816-5d9520) |
|---|---|---|
| apple-mlx | 25.0% / 0.0% / 2.5 | 50.0% / 18.2% / 6.8 |
| asyncio-single-thread | 75.0% / 0.0% / 2.5 | 100.0% / 0.0% / 6.0 |
| batch-norm-train-vs-infer | 50.0% / 0.0% / 3.6 | 75.0% / 0.0% / 4.4 |
| boosting-vs-forest | 50.0% / 0.0% / 3.0 | 100.0% / 0.0% / 12.0 |
| bpe-tokenizer | 25.0% / 0.0% / 2.9 | 100.0% / 6.7% / 5.9 |
| circuit-breaker | 75.0% / 0.0% / 3.3 | 100.0% / 0.0% / 8.0 |
| cpython-memory-freeing | 66.7% / 0.0% / 3.2 | 100.0% / 5.9% / 8.0 |
| imbalanced-accuracy | 100.0% / 12.5% / 3.7 | 100.0% / 5.0% / 6.3 |
| lost-in-the-middle | 75.0% / 0.0% / 3.8 | 75.0% / 0.0% / 3.6 |
| mcp-protocol | 20.0% / 0.0% / 3.9 | 40.0% / 0.0% / 7.2 |
| mutation-testing | 50.0% / 0.0% / 3.0 | 100.0% / 0.0% / 5.8 |
| ollama-packaging | 50.0% / 0.0% / 3.4 | 75.0% / 14.3% / 7.4 |
| parquet-columnar | 50.0% / 0.0% / 2.5 | 100.0% / 7.1% / 5.6 |
| python-mro | 50.0% / 0.0% / 2.6 | 75.0% / 6.7% / 5.2 |
| ragas-metrics | 100.0% / 0.0% / 3.7 | 0.0% / 7.7% / 5.9 |
| reflexion-agents | 20.0% / 0.0% / 3.1 | 80.0% / 11.1% / 3.9 |
| rrf-fusion | 33.3% / 10.0% / 4.1 | 66.7% / 0.0% / 6.8 |
| s3-read-after-write | 100.0% / 0.0% / 3.2 | 100.0% / 0.0% / 7.6 |
| semver-numbers | 25.0% / 0.0% / 2.2 | 75.0% / 0.0% / 4.3 |
| simpsons-paradox | 50.0% / 0.0% / 3.0 | 25.0% / 9.1% / 5.0 |
| solid-l-principle | 75.0% / 0.0% / 2.0 | 100.0% / 0.0% / 2.4 |
| sql-window-functions | 33.3% / 0.0% / 2.6 | 66.7% / 13.6% / 9.7 |
| swe-bench | 50.0% / 0.0% / 2.6 | 75.0% / 0.0% / 5.5 |
| temperature-top-p | 25.0% / 0.0% / 3.4 | 100.0% / 0.0% / 7.8 |
| twelve-factor-config | 50.0% / 0.0% / 3.8 | 100.0% / 0.0% / 3.2 |

A referee pass means the referee accepted the report, not that every sentence is true.
