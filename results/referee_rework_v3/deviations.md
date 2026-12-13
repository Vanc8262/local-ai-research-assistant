# Referee calibration v3: deviations log

Changes after pre-registration (docs/referee/referee-calibration-v3-plan.md, Van 2026-12-12 20:44 UTC). None
changes H3, its pass rule (A1, A2, A3), the frozen setups or the one-look rule.

## 1. Sample from all 36 stored eval runs, 140 pairs (Task 6, 2026-12-13, Van chose option 1 at 02:12 UTC)

**Plan:** draw from the v2 pool, and redraw once with `--n 140` if fewer than 40 pairs are likely not_supported.

**Found:** the four eval runs v2 sampled (eval-20261114-050849, -062621, -195649, eval-20261115-041507) gave 100
pairs with 0 likely not_supported. v1 and v2 had already used every removed sentence in them, and they carry no
referee files, so no doubtful ones either. A scratch draw at 140 from the same four also gave 0.

**Change:** I redrew once from all 36 eval runs on the PC (runs/eval-*, 2026-10-25 to 2026-11-15) with `--n 140`,
same seed (20261212) and the same exclusions (every v1 and v2 sentence; dev questions). Result: 140 pairs, 42
removed + 28 doubtful + 70 supported strata, so 70 likely not_supported; the target is met. The first 100-pair
draw was deleted before anyone labelled it.

**Effect:** many reports come from older pipeline versions than v2's. The referee judges one sentence against its
own source, so this shouldn't change what is measured, but the population is wider than pre-registered.

## 2. Re-sealed once before look 1: two adjudicated labels changed (Task 10, 2026-12-13)

**What happened:** Van answered the 22 disagreements with "all suggestions" (02:35 UTC). For four pairs I had
offered no single suggestion (w047, w106, w071, w133), so I filled them myself: not_supported for w047 and w106,
and Van's own first label, supported, for w071 and w133. I sealed (d3fa6b5, 87 supported / 53 not_supported) and
started look 1 with MiniCheck. Two minutes later (02:37 UTC) Van gave his calls for the four: all not_supported.

**Change:** I stopped look 1 within about two minutes of starting it. It had printed nothing, written no file and
logged no look (no holdout_looks.csv), so no score was seen. I set w071 and w133 to not_supported in
disagreements.md, adjudicated again and re-sealed with `--reseal` (85 supported / 55 not_supported). holdout.json
records the first seal's sha256 under `resealed_from`.

**Effect:** none on H3 or the pass rule. kappa(Van, Claude) before adjudication is unchanged at 0.642. Look 1 runs
on the new seal.
