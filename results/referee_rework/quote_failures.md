# Referee misses by cause, calibration prompts v1-v6

Plan Task 1. Every `results/calibration_v1_*_verdicts.csv` (no verdict CSV was kept for gemma-12b v5).
Labels are the current ones in `results/calibration_v1.csv`. A referee failure is a final `unclear`
with `referee_failed` set; the cause comes from `referee_error`.

## Pairs labelled supported that the referee did not call supported

| run | supported pairs | quote not in source | empty reply / no verdict (loop, cut-off) | other referee failure | real `unclear` verdict | real `not_supported` verdict | total missed |
|---|---|---|---|---|---|---|---|
| gemma-12b_v1 | 104 | 1 | 19 | 0 | 0 | 7 | 27 |
| gemma-12b_v2 | 104 | 4 | 1 | 0 | 2 | 7 | 14 |
| gemma-12b_v3 | 104 | 2 | 0 | 0 | 0 | 28 | 30 |
| gemma-12b_v4 | 104 | 2 | 0 | 0 | 0 | 28 | 30 |
| gemma-12b_v6 | 104 | 1 | 15 | 0 | 0 | 9 | 25 |
| granite-8b_v2 | 104 | 3 | 0 | 0 | 1 | 8 | 12 |
| granite-8b_v3 | 104 | 1 | 10 | 0 | 0 | 40 | 51 |
| granite-8b_v4 | 104 | 0 | 12 | 0 | 0 | 39 | 51 |
| qwen-9b-q6_v4 | 104 | 6 | 0 | 0 | 0 | 29 | 35 |
| qwen-9b_v2 | 104 | 1 | 2 | 0 | 0 | 9 | 12 |
| qwen-9b_v3 | 104 | 1 | 1 | 0 | 0 | 29 | 31 |
| qwen-9b_v4 | 104 | 1 | 1 | 0 | 0 | 21 | 23 |

## Pairs labelled not_supported that the referee called supported

| run | not_supported pairs | judged supported |
|---|---|---|
| gemma-12b_v1 | 45 | 4 |
| gemma-12b_v2 | 46 | 15 |
| gemma-12b_v3 | 46 | 2 |
| gemma-12b_v4 | 46 | 2 |
| gemma-12b_v6 | 46 | 8 |
| granite-8b_v2 | 46 | 26 |
| granite-8b_v3 | 46 | 2 |
| granite-8b_v4 | 46 | 1 |
| qwen-9b-q6_v4 | 46 | 2 |
| qwen-9b_v2 | 46 | 15 |
| qwen-9b_v3 | 46 | 2 |
| qwen-9b_v4 | 46 | 5 |

A `not_supported` pair can only be judged supported with a quote that is in the source (otherwise
it becomes a `quote not in source` failure), so all of those are real verdicts.
"No verdict" covers replies that were empty, JSON cut off before it closed, and replies that wrote a
reasoning breakdown ("Sentence: ... Breakdown of specific details") and never reached the JSON.
Pairs labelled `unclear` are left out of both tables.
