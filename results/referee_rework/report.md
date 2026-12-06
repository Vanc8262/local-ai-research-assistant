# Referee rework: report (plan Task 12)

**H rejected.** No frozen setup met both pre-registered minimums (supported recall 0.90 and not_supported
recall 0.85) on holdout look 1. Per the plan I stop here: the fallbacks (an agreement-based bar, a referee
panel, a narrower rule) are Van's decision. The minimums are not lowered. Look 2 has not been taken; it may only
follow a dev-only change that is written up first.

## Holdout look 1

2026-12-06, 14:24 to 18:37 UTC, Van-Desktop (RTX 3060 12 GB), llama.cpp via llama-swap. One look scored all three
setups of `frozen_setups.toml` (commit b4ad969; code as main 2f8a4ae, detail check version 3, prompt hash
2ca31280...). Holdout: `results/calibration_v1_holdout.csv`, 136 pairs (84 supported, 52 not_supported), sha256
fb64da6c... as recorded in `split.json`; the look is logged in `holdout_looks.csv`.

| setup | threshold | supported recall | not_supported recall | balanced acc. | Cohen's kappa | referee_failed | min / 100 pairs | result |
|---|---|---|---|---|---|---|---|---|
| MiniCheck 7B Q8_0 | 0.250414 | 72/84 = **0.857** (0.767-0.916) | 46/52 = 0.885 (0.770-0.946) | 0.871 | 0.726 | 0/136 (0.000) | 1.8 | FAIL (supported) |
| Granite Guardian 3.3 8B Q6_K | 0.618812 | 67/84 = **0.798** (0.700-0.870) | 35/52 = **0.673** (0.538-0.785) | 0.735 | 0.484 | 3/136 (0.022) | 2.3 | FAIL (both) |
| Control E1: Qwen3.5 9B Q4_K_M, chat, thinking | n/a | 77/84 = 0.917 (0.838-0.959) | 44/52 = **0.846** (0.725-0.920) | 0.881 | 0.771 | 1/136 (0.007) | 181.7 | FAIL (not_supported) |

Recalls are hits over pairs with that label, with 95% Wilson intervals; bold marks a recall under its minimum.
A failed judgement counts as a miss. Kappa is Cohen's, labels (supported, not_supported) against verdicts
(supported, not_supported, unclear). Minutes per 100 pairs are wall time in the look, model load included.

Confusion matrices (label: verdict supported / not_supported / unclear):

| setup | supported-labelled | not_supported-labelled |
|---|---|---|
| MiniCheck | 72 / 12 / 0 | 6 / 46 / 0 |
| Guardian | 67 / 16 / 1 | 15 / 35 / 2 |
| Control E1 | 77 / 6 / 1 | 6 / 44 / 2 |

## What the numbers say

- **The control came closest**: it passed supported (0.917) and missed not_supported by one pair (44/52 = 0.846;
  45/52 = 0.865 would have passed). It is also by far the slowest, about 100 times the checkers. Even had it
  passed, the plan allows it only when neither checker passes, which held.
- **MiniCheck** has the best not_supported recall (0.885, passes) and the cheapest run, but supported recall 0.857
  misses 0.90 by 4 pairs (76/84 would pass). Its holdout numbers are better than its dev numbers (0.843 / 0.783).
- **Guardian** fails both recalls and is the weakest on every measure.
- All intervals are wide (holdout 84 + 52 pairs). For MiniCheck and the control, the interval of the failed recall
  still spans its minimum, so they missed the bar on this look without being shown to be far below it. Guardian's
  intervals for both recalls lie wholly below the minimums.
- Dev results for comparison (`dev_tuning.md`): MiniCheck 0.843 / 0.783, Guardian 0.824 / 0.696, control
  0.843 / 0.696. All three did better on the holdout than on dev.

## Files

`calibration_v1_referee-minicheck_holdout_look1_minicheck*`, `calibration_v1_referee-guardian_holdout_look1_guardian*`,
`calibration_v1_referee_holdout_look1_control*` (reports and verdicts), `holdout_looks.csv`, `frozen_setups.toml`,
`dev_tuning.md`, `deviations.md`. Balanced accuracy, kappa and confusion matrices were computed from the verdict
CSVs with a short script outside the repo (the formulas are as stated above).

A referee pass means the referee accepted the report, not that every sentence is true.
