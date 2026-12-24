# Research bench v1 scorecard (dev split)

A referee pass means the referee accepted the report, not that every sentence is true.

Referee error rates: the referee is checker minicheck at 0.219902 with doc_prefix. The rates were measured on claim and source pairs: referee calibration v3 holdout look 1: 140 pairs labelled by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md). It marked 92.9% of the supported statements as supported and caught 60.0% of the not_supported statements. So about 40.0% of unsupported statements pass as supported, and about 7.1% of supported statements are counted as errors, so errors through can be off in either direction. Facts right is also judged by the referee: it counts facts only in statements the referee accepted. Every candidate is judged by the same referee, so they are compared on equal terms.

Pass line: facts right at least 75% and errors through at most 10% on the test split, plus fit. Errors through is pooled over all final statements: the not_supported statements of all the card's reports over all their statements. Fit: fully on the GPU at 32768 context, free RAM never below 2048 MB, at most 60 minutes per report, at most 10% of runs without a report. `gpu?` means the offload was not recorded, so the GPU check is unknown and not counted as a failure.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair is tested on its own, with no multiple-comparison correction). A measure needs at least 10 shared questions to separate a pair; with fewer it counts as tied. When both are tied, the lower median minutes per report wins the pair. Errors through is compared only on questions where both produced a report: a failed run already costs facts right (it counts as 0) and counts toward the fit check's limit on runs without a report; per question it is pooled over that question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts right, median minutes and candidate key. The intervals in the table are each card's own, unpaired bootstrap over questions; the ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals overlap can still be separated.

This is the dev split: the pass line counts only on the test split.

Referee failed: the share of the card's statements the referee could not judge (counted as unclear); a card above 2.0% is refused. Check errors: the share of claims the checker gave no verdict on (cut off, empty or unreadable); they stay unchecked and unrepaired.

| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Check errors | Median minutes | Flags | Pass line |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gemma-e4b | eval-a | key-eval-a | aaaaaaaaaaaa | pass | 90.0% (90.0% to 90.0%) | 1.0% (1.0% to 1.0%) | 0.0% | 5.0% | 10.0 | - | pass |
| 2 | qwen-9b | eval-b | key-eval-b | aaaaaaaaaaaa | pass | 45.0% (35.0% to 50.0%) | 2.0% (2.0% to 2.0%) | 0.0% | - | 5.0 | - | miss |

## Pairwise comparisons

Differences are first minus second, paired by question.

- gemma-e4b vs qwen-9b: facts right +45.0% (+40.0% to +55.0%) over 10 shared questions; errors through -1.0% (-1.0% to -1.0%) over 9 shared questions, fewer than 10 so tied; gemma-e4b wins the pair on facts right.

## Reference (not ranked)

Rows from another writer in the same eval (hybrid: Gemini writes with Tavily search, the candidate checks and repairs), scored by the same referee. Not a candidate.

| Mode | Checked by | Eval | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Median minutes |
|---|---|---|---|---|---|---|
| hybrid | gemma-e4b | eval-a | 70.0% (70.0% to 70.0%) | 2.0% (2.0% to 2.0%) | 0.0% | 10.0 |

## Referee calibration

Minimums: supported recall 0.9, not_supported recall 0.85.

**PASS**

- supported recall: 95 of 100 = 0.950; 95% interval 0.888 to 0.979; minimum 0.9 (pass)
- not_supported recall: 44 of 50 = 0.880; 95% interval 0.762 to 0.944; minimum 0.85 (pass)
- labelled unclear (excluded): 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63

## Per question

Facts right / errors through / minutes; facts and minutes averaged over runs, errors through pooled over the runs' statements.

| Question | gemma-e4b (local, eval-a) | qwen-9b (local, eval-b) | gemma-e4b (hybrid, eval-a) |
|---|---|---|---|
| q00 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | 70.0% / 2.0% / 10.0 |
| q01 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | 70.0% / 2.0% / 10.0 |
| q02 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | 70.0% / 2.0% / 10.0 |
| q03 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q04 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q05 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q06 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q07 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q08 | 90.0% / 1.0% / 10.0 | 50.0% / 2.0% / 5.0 | - |
| q09 | 90.0% / 1.0% / 10.0 | 0.0% / - / 6.0 | - |

A referee pass means the referee accepted the report, not that every sentence is true.
