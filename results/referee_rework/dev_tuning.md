# Referee rework: dev tuning (plan Task 9)

2026-12-06, Van-Desktop (RTX 3060 12 GB), llama.cpp via llama-swap. Dev split only: `results/calibration_v1_dev.csv`,
74 pairs (51 supported, 23 not_supported, 0 unclear). The holdout was not read. Code at main 2f8a4ae
(detail check version 3, PR #39). Minimums: supported recall 0.90, not_supported recall 0.85.

## Threshold rule (fixed in the plan)

Among thresholds where both dev recalls meet the minimums, take the highest balanced accuracy. If none meets both,
take the one that maximises min(supported recall - 0.90, not_supported recall - 0.85). The candidate thresholds are
the distinct saved P(supported) values plus 0.5 (any threshold between two of them gives the same verdicts), with
the verdict rule of the code: supported when P >= threshold and the detail check finds every detail.

**No threshold meets both minimums for either checker**, so the second clause picks:

| checker | threshold | supported | not_supported | balanced acc. | kappa | smaller margin |
|---|---|---|---|---|---|---|
| Bespoke-MiniCheck-7B | 0.250414 | 43/51 = 0.843 (0.720-0.918) | 18/23 = 0.783 (0.581-0.903) | 0.813 | 0.604 | -0.067 |
| Granite Guardian 3.3 8B | 0.618812 | 42/51 = 0.824 (0.697-0.904) | 16/23 = 0.696 (0.491-0.844) | 0.760 | 0.512 | -0.154 |

Intervals are 95% Wilson. Kappa is Cohen's, labels against verdicts (supported / not_supported / unclear).

Ties: the maximum was reached by 5 MiniCheck thresholds (0.196923 to 0.250414) and 4 Guardian thresholds (0.618812 to
0.663052), all with the same dev recalls. The plan does not say how to break a tie; I took the one nearest the
pre-registered default 0.5 (the highest for MiniCheck, the lowest for Guardian).

Dev confusion matrices at these thresholds (label: verdict supported / not_supported / unclear):

- MiniCheck: supported 43 / 8 / 0; not_supported 5 / 18 / 0; referee_failed 0 of 74.
- Guardian: supported 42 / 8 / 1; not_supported 7 / 16 / 0; referee_failed 1 of 74 (p100: no yes/no in the reply).

The best other points on the dev curve, for reference: MiniCheck 48/17 (0.94 / 0.74) or 36/20 (0.71 / 0.87);
Guardian 48/13 or 19/20. Full sweep in `deviations.md`.

## Detail-check patterns

Round 1 is detail check version 3 (PR #39, `deviations.md` entry 2). With it, 49 of 51 supported dev pairs pass the
detail check. The two it still fails are not pattern errors: p010 ("sweet spot", "FP16" are not in its passages) and
p072 (the sentence quotes "K-quants", the page has "K-quant"; quoted phrases match word for word by rule). So no
round 2 or 3.

## Control E1 (chat referee)

Qwen3.5 9B Q4_K_M (`D:\models\lmstudio-community\Qwen3.5-9B-GGUF\Qwen3.5-9B-Q4_K_M.gguf`, sha256
cd76ec205963b3b33350093e6904d9de16c4e666fd104e1f632d25c7f15f2a13; it loaded, so Gemma 4 12B was not needed),
served as the `referee` tier at 32K context. Prompt v1 wording (the `PROMPT` text is unchanged since 18bec06; the
prompt version is 2 because sampling changed), thinking on, the makers' thinking sampling (temperature 0.6, top_p
0.95, top_k 20, min_p 0), repeat penalty 1.08 over the last 4096 tokens, at most 12,000 tokens, seed 20261115.
Prompt hash 2ca31280bc3f071f801c3fa9cb2526b12942233547f8a73726a4773e23fce67c.

| | supported | not_supported | balanced acc. | kappa | referee_failed |
|---|---|---|---|---|---|
| E1, dev | 43/51 = 0.843 (0.720-0.918) | 16/23 = 0.696 (0.491-0.844) | 0.769 | 0.541 | 2/74 (0.027) |

Confusion: supported 43 / 6 / 2 (the 2 unclear are the failed judgements); not_supported 7 / 16 / 0. FAIL on dev.
Nothing was tuned for the control.

## Speed on dev (74 pairs)

| setup | minutes | minutes per 100 pairs |
|---|---|---|
| MiniCheck | 0.7 | 1.0 |
| Guardian | 1.5 | 2.0 |
| E1 Qwen3.5 9B, thinking | 163.2 | 220.5 |

Files: `calibration_v1_referee-minicheck_dev_minicheck*`, `calibration_v1_referee-guardian_dev_granite-guardian*`
(threshold 0.5 runs; the thresholds above are applied to their saved probabilities), and
`calibration_v1_referee_dev_chat*` for E1.

All three setups fail on dev. The plan scores all of them on the holdout anyway (Task 11).
A referee pass means the referee accepted the report, not that every sentence is true.
