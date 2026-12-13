# Referee calibration v3: holdout look 1

Frozen setups of results/referee_rework_v2/frozen_setups.toml, run unchanged. `minicheck` is the primary setup: H3 is decided only by it; other setups are secondary, reported for reference.

## minicheck (primary: decides H3)

| Measure | Value | Bar / note |
|---|---|---|
| A1 kappa(referee, Van) | 0.523 |  |
| A1 kappa(referee, Claude) | 0.552 |  |
| A1 kappa(Van, Claude) | 0.642 | 140 pairs |
| A1 difference (mean referee kappa - human kappa) | -0.105 | >= -0.10: FAIL; 95% CI [-0.265, 0.040] (not deciding; 0 of 10000 draws skipped) |
| A2 supported recall | 79/85 = 0.929 | >= 0.90 |
| A2 not_supported recall | 33/55 = 0.600 | >= 0.70; A2 FAIL |
| A3 referee_failed | 0/140 = 0.000 | <= 0.02: pass |
| Adjudicated unclear (left out of the recalls only) | 0 |  |

H3: rejected

Rows with a server error (transient referee error, counted as referee_failed for A3 because a look has no rerun): 0

Fixed minimums (reference, not part of H3): supported recall 0.929 (minimum 0.90: pass); not_supported recall 0.600 (minimum 0.85: fail)

A referee pass means the referee accepted the report, not that every sentence is true.
