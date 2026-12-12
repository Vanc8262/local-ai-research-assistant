# Referee calibration v2: dev tuning (Task 10)

Dev is the 210 v1 pairs (results/calibration_v1_dev.csv and results/calibration_v1_holdout.csv; 134 supported,
76 not_supported, 163 distinct sentences). No v2 holdout pair was used.

## F7 relabels of v1 pairs

| pair | was | now | why |
|---|---|---|---|
| p010 | supported | not_supported | F7: the quoted "sweet spot" is not in its passages |

No other v1 pair quotes a phrase its passages lack.

## MiniCheck-7B Q8_0 (setup a): context and threshold

Rule: per context, the threshold with the highest balanced accuracy among those meeting both minimums
(supported recall 0.90, not_supported recall 0.85), else the maximin margin; ties go to the threshold nearest 0.5.
Then keep the context with the higher balanced accuracy. The remark rule and detail check v4 apply in both.

| context | threshold | supported | not_supported | balanced accuracy |
|---|---|---|---|---|
| claim_prefix | 0.184416 | 127/134 = 0.948 | 66/76 = 0.868 | 0.908 |
| **doc_prefix** | **0.219902** | 125/134 = 0.933 | 68/76 = 0.895 | **0.914** |

doc_prefix had two tied thresholds (0.212446 and 0.219902); 0.219902 is nearer 0.5. At 0.5 both contexts fail
(balanced accuracy 0.835 and 0.866).

**Picked: doc_prefix at 0.219902.**

Per distinct sentence (first pair by pair_id for each sentence), doc_prefix at 0.219902: supported 114/122 =
0.934, not_supported 33/41 = 0.805 (95% Wilson 0.66 to 0.90). claim_prefix gives 115/122 and the same 33/41.
**Per distinct sentence, not_supported recall is below 0.85.** The v2 holdout is one pair per distinct sentence,
so this is the better guide to what look 1 will show. The threshold rule is pre-registered per pair, so I did not
retune on the distinct view.

No referee_failed pairs in either run. Fix rounds used: 0 of 3.

## Qwen3.5 9B Q4_K_M, chat prompt v3 (setup b)

One dev run, 2026-12-12 (dev_referee_chat.md). Nothing was tuned.

| view | supported | not_supported |
|---|---|---|
| per pair | 129/134 = 0.963 (0.92 to 0.98) | 66/76 = 0.868 (0.77 to 0.93) |
| per distinct sentence | 118/122 = 0.967 | 33/41 = 0.805 |

Kappa 0.843, balanced accuracy 0.916, referee_failed 0, quote_unmatched 3, remark rule 13 of 210.
Speed: 142.4 minutes per 100 judged pairs, against about 1 for MiniCheck.

**PASS per pair.** As with MiniCheck, per distinct sentence not_supported recall is 0.805, below 0.85.

## Summary

| setup | dev per pair S / NS | dev per distinct S / NS | balanced accuracy | min per 100 pairs |
|---|---|---|---|---|
| (a) MiniCheck doc_prefix @ 0.219902 | 0.933 / 0.895 | 0.934 / 0.805 | 0.914 | ~1 |
| (b) Qwen chat prompt v3 | 0.963 / 0.868 | 0.967 / 0.805 | 0.916 | 142 |

Both setups pass both minimums per pair. Neither needed a fix round (0 of 3 used). Both go into frozen_setups.toml
for look 1.
