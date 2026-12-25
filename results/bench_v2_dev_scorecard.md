# Research bench v2 scorecard (dev split)

A referee pass means the referee accepted the report, not that every sentence is true.

Pass line: facts right at least 75% and errors through at most 10% on the test split, plus fit. Errors through is pooled over all final statements: the uncited, broken only and not supported sentences of all the card's reports over all their sentences except labels and gaps. Fit: fully on the GPU at 32768 context, free RAM never below 2048 MB, at most 60 minutes per report, at most 10% of runs without a report. `gpu?` means the offload was not recorded, so the GPU check is unknown and not counted as a failure.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair is tested on its own, with no multiple-comparison correction). A measure needs at least 10 shared questions to separate a pair; with fewer it counts as tied. When both are tied, the lower median minutes per report wins the pair. Errors through is compared only on questions where both produced a report: a failed run already costs facts right (it counts as 0) and counts toward the fit check's limit on runs without a report; per question it is pooled over that question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts right, median minutes and candidate key. The intervals in the table are each card's own, unpaired bootstrap over questions; the ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals overlap can still be separated.

This is the dev split: the pass line counts only on the test split.

Referee failed: the share of the card's statements the referee could not judge (counted as unclear); a card above 2.0% is refused. Check errors: the share of claims the checker gave no verdict on (cut off, empty or unreadable); they stay unchecked and unrepaired.

| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | Errors through, pooled (95% CI) | Referee failed | Check errors | Median minutes | Flags | Pass line |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | qwen-9b | eval-20261224-192134-78b119 | cd76ec205963-e79bb893c-9d6426b954dd | cd76ec205963 | pass, gpu? | 94.0% (89.0% to 98.7%) | 0.9% (0.3% to 1.8%) | 0.0% | 0.3% | 3.5 | fallback on | pass |
| 2 | gemma-e4b | eval-20261225-033237-dab525 | 676c35070db6-e79bb893c-0a8084f483b8 | 676c35070db6 | pass, gpu? | 80.0% (68.7% to 89.7%) | 1.3% (0.3% to 2.4%) | 0.0% | 0.3% | 6.8 | fallback on | pass |

## Pairwise comparisons

Differences are first minus second, paired by question.

- qwen-9b vs gemma-e4b: facts right +14.0% (+3.7% to +26.3%) over 25 shared questions; errors through +0.2% (-1.4% to +1.8%) over 25 shared questions, no clear difference; qwen-9b wins the pair on facts right.

## Outcomes

Every sentence of the reports by its outcome. Errors through counts the not supported, uncited and broken only ones, over all but labels and gaps.

| Candidate | Supported | Supported together | Not supported | Uncited | Broken only | Unclear | Labels | Gaps | Skipped |
|---|---|---|---|---|---|---|---|---|---|
| qwen-9b | 650 | 2 | 6 | 0 | 0 | 0 | 0 | 76 | 52 |
| gemma-e4b | 364 | 7 | 5 | 0 | 0 | 0 | 0 | 18 | 80 |

Gap share: gaps over every sentence or line counted above. Nobody checks whether a gap line is true.

| Candidate | Broken citations | Sentences with one | Gap share | Reports with no answer | Reports with only gap lines or labels | Searches | Topped up by Tavily | Failed Tavily calls |
|---|---|---|---|---|---|---|---|---|
| qwen-9b | 0 | 0 | 9.7% | 0 of 25 | 0 of 25 | 125 | 66 (52.8%) | 0 |
| gemma-e4b | 0 | 0 | 3.8% | 0 of 25 | 0 of 25 | 125 | 68 (54.4%) | 0 |

Topped up: searches that Tavily added hits to. In the last three columns, a run that stopped before its research ended adds nothing, and neither do the searches of a run that uses Tavily alone, as hybrid does.

Expected facts, all questions together (so the first share can differ from facts right, an average over questions). No report: the facts of runs without a report, all missed.

| Candidate | Expected facts | In accepted text | In the sources, not written or only in a sentence that was not accepted | Not in any source | No report |
|---|---|---|---|---|---|
| qwen-9b | 93 | 94.6% | 5.4% | 0.0% | 0.0% |
| gemma-e4b | 93 | 79.6% | 19.4% | 1.1% | 0.0% |

Facts right per question file.

| Candidate | research_questions.toml | heldout_questions.toml |
|---|---|---|
| qwen-9b | 100.0% | 92.5% |
| gemma-e4b | 80.0% | 80.0% |

## Referee measured rates

Referee error rates: not measured ([referee] measured_on is empty).

## Per question

Facts right / errors through / minutes; facts and minutes averaged over runs, errors through pooled over the runs' statements.

| Question | qwen-9b (local, eval-20261224-192134-78b119) | gemma-e4b (local, eval-20261225-033237-dab525) |
|---|---|---|
| aws-pillars | 100.0% / 0.0% / 3.9 | 100.0% / 0.0% / 11.1 |
| bm25 | 100.0% / 0.0% / 3.1 | 100.0% / 0.0% / 5.9 |
| cap-theorem | 100.0% / 0.0% / 3.8 | 75.0% / 0.0% / 4.5 |
| cross-encoder-rerank | 66.7% / 4.8% / 2.7 | 66.7% / 0.0% / 3.7 |
| dpo | 75.0% / 6.2% / 3.5 | 75.0% / 0.0% / 11.2 |
| flash-attention | 75.0% / 9.1% / 2.1 | 75.0% / 6.7% / 10.9 |
| free-threaded-python | 100.0% / 0.0% / 4.0 | 100.0% / 0.0% / 8.1 |
| gguf-quants | 100.0% / 0.0% / 2.4 | 25.0% / 0.0% / 7.1 |
| gptq-awq | 100.0% / 0.0% / 5.0 | 100.0% / 6.2% / 8.7 |
| hnsw | 100.0% / 0.0% / 5.5 | 100.0% / 0.0% / 6.8 |
| hyde | 66.7% / 0.0% / 2.1 | 100.0% / 7.1% / 4.7 |
| k-fold-cv | 100.0% / 0.0% / 3.7 | 100.0% / 0.0% / 4.8 |
| k8s-hpa | 100.0% / 0.0% / 4.3 | 25.0% / 0.0% / 7.6 |
| kv-cache | 100.0% / 0.0% / 3.0 | 66.7% / 0.0% / 4.2 |
| lora-vs-qlora | 100.0% / 12.5% / 2.6 | 75.0% / 0.0% / 6.2 |
| moe-routing | 100.0% / 0.0% / 2.6 | 100.0% / 8.3% / 11.0 |
| pandas-arrow | 66.7% / 0.0% / 4.0 | 66.7% / 4.3% / 7.5 |
| polars-lazy | 100.0% / 0.0% / 4.4 | 100.0% / 0.0% / 5.5 |
| python-315 | 100.0% / 0.0% / 3.7 | 100.0% / 0.0% / 11.5 |
| react-pattern | 100.0% / 0.0% / 3.9 | 100.0% / 0.0% / 6.1 |
| rope | 100.0% / 0.0% / 3.2 | 75.0% / 0.0% / 11.6 |
| self-rag | 100.0% / 0.0% / 2.4 | 100.0% / 0.0% / 5.9 |
| shap | 100.0% / 0.0% / 3.5 | 100.0% / 0.0% / 6.5 |
| speculative-decoding | 100.0% / 4.5% / 3.6 | 75.0% / 0.0% / 7.7 |
| terraform-state | 100.0% / 0.0% / 3.1 | 0.0% / 0.0% / 2.1 |

A referee pass means the referee accepted the report, not that every sentence is true.
