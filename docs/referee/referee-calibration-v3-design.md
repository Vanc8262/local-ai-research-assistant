---
title: "Does a frozen local referee agree with human labels about as well as two humans agree with each other?"
type: design
created: 2026-12-12
updated: 2026-12-12 (approved by Van 20:31 UTC)
tags: [referee, calibration, research-bench, agreement]
status: approved
author: mixed
---

# Referee calibration v3: agreement bar

## Research question
Does the frozen MiniCheck referee (doc_prefix, cutoff 0.219902, detail check v4, remark rule v1; pinned in
`results/referee_rework_v2/frozen_setups.toml`, aa2e5a6) agree with human labels about as well as two human
labellers agree with each other, on fresh pairs it has never seen?

## Why (where we stand)
- v1 and v2 both failed the fixed minimums of 0.90 supported recall and 0.85 not_supported recall. In v2 look 1,
  MiniCheck scored 0.96 and 0.65 (kappa 0.66), and Qwen v3 scored 0.96 and 0.62 (kappa 0.63).
- In the blind check, Van and Claude agreed on 17 of 20 pairs (kappa 0.58). The referee's agreement with Claude's
  labels is already in that range, so the fixed minimums ask more of the referee than two humans achieve.
  But 20 pairs is far too few to know the human level.
- Van chose the agreement bar on 2026-12-12 at 20:21 UTC. Field practice for this is the Alternative Annotator Test
  (Calderon, Reichart and Dror 2025, arXiv:2501.10970): an LLM may replace an annotator if it agrees with the others
  at least as well as they agree with each other, within a margin (epsilon) of 0.1 to 0.2. That test wants 3 or more
  annotators. We have 2 (Van and Claude), so we use a two-annotator version and say so.
- The minimums of 0.90 and 0.85 are not lowered. This round tests a different pass rule, and the write-up reports
  both.

## Method
1. **Fresh pairs.** Draw about 100 new pairs, one per distinct sentence, excluding every v1 and v2 sentence. Use the
   existing `sample --exclude --distinct` flow with a new seed. Aim for at least 40 not_supported (v2 got 25 of 160,
   then 34 after the relabel). If that falls short, oversample the reports with the most removals.
2. **Two blind labellers.** Van and Claude each label all pairs alone, using the instructions doc. Neither sees the
   other's labels or any referee verdict until both are done. Labels are then sealed.
3. **Adjudicated label.** The pairs where they agree keep that label. Each disagreement is settled together with
   short reasons, before any referee look.
4. **One look.** Score the frozen setups once, with no retuning: MiniCheck is the primary setup, and Qwen v3 is
   reported alongside it. Look 2 stays unused unless a run fails for a technical reason.

## Pass rule (to be pre-registered in the plan)
MiniCheck passes if all three hold:
- **Agreement:** its mean kappa with Van and with Claude is at least kappa(Van, Claude) minus 0.10. The difference
  and its bootstrap 95% interval (pairs resampled, 10,000 draws) are reported. The point estimate decides the pass.
- **Floors**, against the adjudicated labels, so a lenient referee can't pass: supported recall of at least 0.90,
  and not_supported recall of at least 0.70.
- **Fit:** no more than 2% referee_failed.

A null result is a failure on any of the three. A pass pins MiniCheck as the bench v1 referee (Task 13 of v2),
with the agreement bar written into `bench_v1.toml` notes.

## Data and cost
- The question pool is `evals/research_questions.toml` and `heldout_questions.toml`, the same runs as v2, minus
  used sentences. If fewer than about 100 distinct new sentences remain, the shortfall is logged.
- Van labels about 100 pairs at 1 to 2 minutes each, so 2 to 3 hours, and it can be split over sessions. Claude
  labels on the PC.
- MiniCheck takes minutes. Qwen takes about 2 hours per 100 pairs, so it is optional and can run overnight.

## Risks
- With only 2 labellers, the human level is uncertain. The bootstrap interval is reported, and the epsilon of 0.10
  is at the strict end of the Alt-Test range.
- Claude labelled the v1 and v2 data used to build the referee, so the referee may lean toward Claude's style.
  Reporting kappa with Van separately shows this.
- Not enough not_supported pairs again. The 0.70 floor is weak if there are fewer than about 30.

## Scope boundaries
This round does not change the referee, detail check, remark rule, cutoff or prompt. It does not lower the 0.90/0.85
minimums or recruit a third human labeller. A panel and a narrower rule stay as later options.

## Next step
Once Van approves, write the pre-registered plan, `referee-calibration-v3-plan.md`.
