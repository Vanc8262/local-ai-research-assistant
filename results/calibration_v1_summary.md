# Referee calibration for bench v1 (Task 9, steps 1 to 6), 2026-11-29

**Result: no candidate meets both minimums (supported recall 0.90, not_supported recall 0.85).** Per the plan, the
minimums are not lowered and the bench is not frozen; the numbers go to Van.

## Labels

- `calibration_v1.csv`: 150 (sentence, cited source) pairs sampled from the dev evals of 2026-11-14/15
  (eval-20261114-050849, -062621, -195649, eval-20261115-041507); no test question ids. Labelled by Claude.
- Rule (agreed with Van 2026-11-29, "middle"): judge only against this source's stored text. `supported` when the
  source backs the main point, unless the sentence adds a specific checkable fact the source lacks (a number or
  range, a version, a named feature, tool or quoted phrase, or a contradiction). Vague wording, emphasis and
  incompleteness don't count against it. Remarks about what other sources say are `not_supported`. Van asked for
  the one `unclear` to be `not_supported`. Final: 104 supported, 46 not_supported.
- Spot check 1 (`calibration_v1_spot_van.csv`, strict rule, before the rule was agreed): 13 of 25 differ. The rule
  was revisited with Van and the set relabelled (10 pairs moved to supported).
- Spot check 2 (`calibration_v1_spot2_van.csv`, 25 pairs not in spot check 1, seed 20261129): 2 of 25 differ
  (p008, p076). Van's free-text labels were mapped to the three words; his "unclear" became `not_supported` at his
  request, and he agreed to `supported` for p041 and p053 in the thread. Van noted many sentences are backed by
  their source but don't answer the question; that is a writer issue, scored by facts_right, not by the referee.

## Referee runs (`calibration_v1_<model>_<prompt>.md` and `_verdicts.csv`)

| Prompt | What changed | Gemma 4 12B QAT Q4_0 | Qwen3.5 9B Q4_K_M | Granite 4.2 8B Q4_K_M |
|---|---|---|---|---|
| v1 | as written, thinking on, 4000 tokens | 0.74 / 0.76 | stopped: 22 of 23 replies cut off | not run |
| v2 | thinking off | 0.87 / 0.61 | 0.88 / 0.63 | 0.88 / 0.43 |
| v3 | labelling rule spelled out, list details first | 0.71 / 0.96 | 0.70 / 0.93 | 0.51 / 0.96 |
| v4 | v3 + citation leftovers are not details | 0.71 / 0.96 | 0.78 / 0.89 | 0.51 / 0.96 |

Cells are supported recall / not_supported recall (v1 Gemma labels predate the p015 change). Qwen3.5 9B **Q6_K** on
v4 (plan step 6, a better quant of the best): 0.66 / 0.96.

- v1 Gemma: 27 of its 38 misses were empty replies (thinking used all 4000 tokens). On the pairs it answered it
  scored 0.92 / 0.89. Thinking is what keeps not_supported recall up; without it every model waves unbacked
  details through (v2), and spelling the rule out (v3, v4) makes them fail backed sentences over details our
  labels treat as wording.
- Caveat: prompts v2 to v4 were tuned and measured on the same 150 pairs, which flatters them; there is no
  separate prompt holdout.

A referee pass means the referee accepted the report, not that every sentence is true.
