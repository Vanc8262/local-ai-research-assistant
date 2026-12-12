# Referee calibration v2: report

**H rejected.** Neither frozen setup reaches both minimums on the v2 holdout in look 1.

Pre-registered hypothesis: at least one setup reaches supported recall ≥ 0.90 and not_supported recall ≥ 0.85, as
point estimates on the v2 holdout, with all tuning on the 210 v1 pairs only. Look 1 of at most 2, 2026-12-12,
commit aa2e5a6. Holdout sha256 15ec27ef… (re-sealed, deviation 2): 160 pairs, 126 supported, 34 not_supported,
one pair per distinct sentence.

## Results (look 1)

| | (a) MiniCheck-7B Q8_0, doc_prefix @ 0.219902 | (b) Qwen3.5 9B Q4_K_M, chat prompt v3 |
|---|---|---|
| supported recall | 121/126 = **0.960** (0.91 to 0.98) | 121/126 = **0.960** (0.91 to 0.98) |
| not_supported recall | 22/34 = **0.647** (0.48 to 0.79) | 21/34 = **0.618** (0.45 to 0.76) |
| balanced accuracy | 0.804 | 0.789 |
| Cohen's kappa | 0.657 | 0.632 |
| minutes per 100 pairs | 1.1 | 122.3 |
| referee_failed | 0 of 160 | 0 of 160 |
| caught by the remark rule | 0 of 160 | 0 of 160 |
| result | FAIL (not_supported) | FAIL (not_supported) |

Intervals are 95% Wilson. Per pair and per distinct sentence are the same here, because each sentence appears once.

Confusion matrices (rows are labels, columns are verdicts; no unclear labels or verdicts):

| (a) MiniCheck | supported | not_supported |
|---|---|---|
| supported | 121 | 5 |
| not_supported | 12 | 22 |

| (b) Qwen | supported | not_supported |
|---|---|---|
| supported | 121 | 5 |
| not_supported | 13 | 21 |

## Dev versus holdout

Both setups passed on dev per pair: not_supported 0.895 (a) and 0.868 (b). Counted per distinct sentence, dev was
already 33/41 = 0.805 for both, which I flagged before the look (dev_tuning.md). The holdout came in lower still,
at 0.62 to 0.65.

## Where the not_supported misses are

- **The relabelled pairs** (deviation 2): MiniCheck missed 6 of the 9 and Qwen missed 7. These are judgment
  calls: a co-equal extra claim (v052), a range merging two of the source's numbers (v104), "single pass" (v077),
  and a proposal stated as fact (v141).
- **The original 25 not_supported labels**: both setups caught 19 of 25 (0.76; Wilson 0.57 to 0.89). **So even
  without the relabel, both setups fail.** The relabel made the miss rate worse; it did not cause the failure.
- **Missed by both:** v002 (a consequence the source doesn't state), v049 (misattribution: the package named as
  Tachyon), v065 (5.0 GB where the source has 4.9), v077, v104, v106, v141, v160.
- **Missed by MiniCheck only:** v052; v107 (a comparison the source makes about a different pair); v126 (a
  Kubernetes resource written as a plain word, which the detail check can't see); v156 (direction of k1's effect).
- **Missed by Qwen only:** v061 and v086 (quoted phrases absent from the source, F7; the chat setup doesn't run the
  code detail check); v080, v090, v145.
- The two setups miss partly different pairs. Calling a pair not_supported when either setup does would catch
  26 of 34 (0.76) and keep 117 of 126 supported (0.93). **That combination was not frozen or pre-registered**: it is
  an observation for the fallbacks, not a result.

## Caveats

- 34 not_supported pairs, below the 50 the stop rule asked for (deviation 1). The intervals are wide (about ±0.15).
  Still, both setups' upper bounds (0.79 and 0.76) are below 0.85.
- The labels are mine, checked against Van's on 20 pairs (17/20, kappa 0.583). Van's reading was stricter, and 9
  pairs were relabelled before the look (deviation 2).
- MiniCheck is CC BY-NC: fine for this non-commercial portfolio project.
- A referee pass means the referee accepted the report, not that every sentence is true.

## Fallbacks (Van's decision; none started)

From the rework design, all needing a new pre-registered round, since look 2 of this one would only re-score the
same frozen setups:

1. **Agreement bar (approach C):** score the referee against how well it agrees with human labels (for example,
   kappa at or above the human-human level) instead of the fixed recall minimums.
2. **Panel of local referees (approach B with voting):** for example MiniCheck plus Qwen, with not_supported when
   either says so. The observation above hints at 0.76 not_supported recall, still short of 0.85.
3. **Narrower rule:** drop the judgment-heavy parts of the middle rule (named features written as plain words,
   unstated consequences, co-equal extra claims), or make them checkable in code, so the referee is scored only on
   what it can judge.

Task 13 (pin the referee in the bench) does not run, since nothing passed.
