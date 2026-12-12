# Referee calibration v2: deviations log

Changes and shortfalls after pre-registration (docs/referee/referee-calibration-v2-plan.md). None changes the
hypothesis, the minimums (supported recall 0.90, not_supported recall 0.85) or the rule that all tuning uses the
210 v1 pairs only.

## 1. v2 holdout below the stop criterion (Task 8, 2026-12-06, before any referee saw the pairs)

**Plan:** label until at least 100 pairs with at least 50 not_supported, or until 160 pairs, whichever comes first.

**What happened:** the first 100 sampled pairs (v001-v100) held 18 not_supported. I sampled 60 more
(v101-v160, same command with `--append --n 60`, so the same exclusions and seed) to reach the 160 cap. The cap
was hit with 25 not_supported of 160 (135 supported). Every sentence is distinct and none is in v1.

**Effect:** as the plan says, the look goes ahead with wider intervals. With 25 not_supported pairs, a referee
needs 22 of 25 (0.88) to reach the 0.85 point estimate; the 95% Wilson interval at 22/25 is about 0.70 to 0.96,
so a pass on not_supported recall is a point estimate on a small sample, not a tight bound. The 60 appended pairs
all came from the `supported` stratum (sentences the pipeline kept); 7 of the 160 come from the `removed` stratum.

**Sealed:** results/referee_rework_v2/holdout.json records the file's sha256.

## 2. Pre-look relabel after the blind check (Task 9, Van chose 2026-12-12 09:05 UTC, 135/25 -> 126/34)

**Found by:** Van's blind check (results/referee_rework_v2/blind_check.md). We agreed on 17 of 20, within the
plan's limit, but all three differences went one way: Van said not_supported where I said supported. That means
my labels were more lenient than his.

**Change:** Van picked the re-check over keeping the holdout as sealed. These nine pairs are now not_supported:
v042, v052, v077, v080, v104, v106, v141, v145 and v160. Only their `label` cells changed; the file is otherwise
byte-identical, and the `note` cells still give my original reasons. The holdout goes from 135 supported /
25 not_supported to 126 / 34. Still below the stop criterion of 50 not_supported (deviation 1).

**Timing:** no referee had seen any v2 holdout pair. The first seal (sha256 59cb8e41...) was replaced with
`referee calibrate seal --reseal`; holdout.json now records sha256 15ec27ef... and lists the earlier seal under `resealed_from`.
