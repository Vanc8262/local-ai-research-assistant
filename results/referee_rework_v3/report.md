# Referee calibration v3: report

**H3 rejected.** The frozen MiniCheck setup fails A1 (by 0.005) and A2 (not_supported recall 0.600 against
0.70). A3 passes.

Pre-registered hypothesis (docs/referee/referee-calibration-v3-plan.md): the frozen MiniCheck setup
(results/referee_rework_v2/frozen_setups.toml: MiniCheck-7B Q8_0, doc_prefix, threshold 0.219902) meets all of

- A1: mean(kappa(MiniCheck, Van), kappa(MiniCheck, Claude)) ≥ kappa(Van, Claude) − 0.10
- A2: supported recall ≥ 0.90 and not_supported recall ≥ 0.70 against the adjudicated labels
- A3: referee_failed ≤ 2%

One look. Look 1, 2026-12-13 02:39 UTC, commit 1b6681c. Holdout sha256 62d71b21… (re-sealed once before any look,
deviation 2): 140 fresh pairs, 85 supported, 55 not_supported, 0 unclear.

## Results (look 1, MiniCheck, the primary and only setup run)

| Measure | Value | Bar | Result |
|---|---|---|---|
| kappa(MiniCheck, Van) | 0.523 | | |
| kappa(MiniCheck, Claude) | 0.552 | | |
| kappa(Van, Claude), before adjudication | 0.642 | | |
| A1 difference (mean referee kappa − human kappa) | −0.105, 95% bootstrap CI −0.265 to 0.040 | ≥ −0.10 | **FAIL** |
| A2 supported recall | 79/85 = 0.929 (0.85 to 0.97) | ≥ 0.90 | pass |
| A2 not_supported recall | 33/55 = 0.600 (0.47 to 0.72) | ≥ 0.70 | **FAIL** |
| A3 referee_failed | 0/140 = 0.000 | ≤ 0.02 | pass |
| server errors | 0 | | |
| minutes per 100 pairs | 0.8 | | |

Recall intervals are 95% Wilson. The bootstrap interval has 10,000 draws, none skipped. It is reported but doesn't
decide anything: the pass rule uses point estimates.

Confusion matrix (rows are adjudicated labels, columns are verdicts):

| | supported | not_supported |
|---|---|---|
| supported | 79 | 6 |
| not_supported | 22 | 33 |

Balanced accuracy 0.765.

Fixed minimums for reference (not part of H3): supported recall 0.929 passes 0.90; not_supported recall 0.600
fails 0.85.

Qwen (setup b) was not run. The plan made it optional, and Van had not said the PC was free.

## What the near miss on A1 means

A1 misses by 0.005, and its interval runs from −0.265 to 0.040. On this sample, MiniCheck's agreement with either
human can't be told apart from the bar. But A2 fails clearly: the upper end of the not_supported interval (0.72)
barely clears 0.70. A different A1 result would not have changed the verdict.

## Misses

**not_supported called supported (22).** I sorted them by why the sentence fails, using my label notes:

| Type | Pairs | Count |
|---|---|---|
| Adds a detail the source doesn't state (extra mechanism, motive, purpose, co-equal claim) | w002 w011 w014 w040 w054 w065 w073 w085 w122 | 9 |
| Source says something different (misattribution, other mechanism) | w003 w024 w038 w051 | 4 |
| Claims the sources say nothing about X, when they do | w034 w044 w061 | 3 |
| Passage is the wrong page: the topic isn't on it at all | w012 w057 w102 | 3 |
| Contradicted by the source (3.15.0 superseded by 3.15.2) | w114 w117 | 2 |
| Borderline (on-demand retrieval read as skipping retrieval) | w106 | 1 |

Twelve of the 22 are pairs where Van and I first disagreed. On the 22 adjudicated pairs (all ended not_supported),
MiniCheck caught 10 (0.45, 0.27 to 0.65). On the 33 pairs we both labelled not_supported from the start, it caught
23 (0.697, 0.53 to 0.83). That is just under the bar even on the clear cases. So the failure isn't only the
hard pairs, though they make it worse. This split is descriptive and wasn't pre-registered.

The types are the same as in v2: a sentence that is mostly right with one extra unstated detail gets a high
P(supported). Meta claims about what the sources lack ("the sources do not detail…") fall outside what an
entailment checker models.

**supported called not_supported (6):** w023 w027 w049 w059 w076 w086. Four have P(supported) under 0.18 on
sentences that paraphrase or combine numbers from the passage. Two (w059, w076) were overruled by the
missing-detail check, on "5-bit" and on "tailor its behavior to diverse task requirements".

## Caveats

- Two labellers, one of them the assistant that helped build the referee. My labels (with Van's) were used for the
  v1 and v2 tuning that set the threshold, so A1's kappa(MiniCheck, Claude) is not independent of me.
- The labelling rule is strict (F7: any unstated detail is not_supported). A sentence-level entailment checker is
  built for a looser notion of support, so part of the gap is the rule, not noise.
- The sample comes from all 36 stored eval runs, not the four v2 runs (deviation 1). The population is wider than
  pre-registered, including older pipeline versions.
- Deviation 2: I sealed with my own picks for 4 pairs (w047, w106, w071, w133) before Van's picks arrived. Two
  of them (w071, w133) changed from supported to not_supported. I stopped look 1 about two minutes after it
  started, before it printed, saved or logged anything, then re-sealed. No score was seen before the re-seal.
- 140 pairs: the not_supported recall interval is about ±0.13 wide.
- A referee pass means the referee accepts a report, not that every sentence in it is true. The same goes for
  `assistant verify`.

## What follows

Task 13 (pin MiniCheck in bench_v1.toml) is skipped because H3 is rejected. The plan leaves the next choice to Van.

Files: look_1.md, look1_minicheck_verdicts.csv, holdout_looks.csv, holdout.json, disagreements.md, deviations.md,
and results/calibration_v3_*.csv.
