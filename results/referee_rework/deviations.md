# Referee rework: deviations log

Changes made after pre-registration. None changes the hypothesis, the minimums (supported recall 0.90,
not_supported recall 0.85) or the dev/holdout split, and none was made after a holdout look.

## 1. Checker request mechanics (PR #37, 2026-12-06, dev phase)

MiniCheck needs Ollama's system prompt and Guardian needs `max_tokens` about 20 to reach its yes/no token.
Found in the 5-pair mechanics check (`checker_smoke.md`) before any verdict was recorded.

## 2. Detail check version 3 (2026-12-06, dev phase, approved by Van: "You have my ok")

**Found by:** the first dev runs (`*_detailcheck-v2.*`). Both checkers failed at threshold 0.5, and the
detail check alone held supported recall to at most 44 of 51 (0.86): it marked 7 supported dev pairs
not_supported whatever the checker said.

**Cause:** six of the seven were extraction or matching bugs, not real missing details:

| pair | v2 reported missing | cause |
|---|---|---|
| p067, p085 | Q5_K_M; Q8_0 | the page writes `Q5\_K\_M`, `Q8\_0` (markdown escapes) |
| p041 | Qwen2.5; Q4_K_M; Q8_0 | escapes, and "1.5B" cut out of "Qwen2.5-1.5B-Instruct" as a unit, leaving "Qwen2.5" |
| p008 | Llama-3 | "8B" cut out of "Llama-3-8B", leaving "Llama-3", which then runs on in the page |
| p062 | 1509.05393 | a bracketed arXiv id is a citation marker, not a detail |

**Change** (`assistant/detail_check.py`, `DETAIL_CHECK_VERSION` 2 to 3, which changes the referee prompt hash):
drop markdown backslash escapes before matching; extract names that start with a letter before units, so a
size inside a name stays part of it; treat `[NNNN.NNNNN]` arXiv ids as citations. Tests use made-up sentences.

**Not changed:** p010 ("sweet spot", "FP16" really are absent from its passages) and p072 (the sentence quotes
"K-quants" and the page has "K-quant"; quoted phrases match word for word, and loosening that would be tuning
to a dev pair). Both stay not_supported.

**Side effect on not_supported pairs:** p064's sentence writes `Q4\_K\_M`; v2 extracted a broken "Q4" and
reported it missing, which happened to give the right verdict. v3 reads Q4_K_M, which the page has, so p064
now rests on the checker. Its real error (Q5_K_M's numbers attributed to Q4_K_M) is the kind the detail check
documents it cannot see. p060's missing list is unchanged apart from order.

The v2 results are kept, renamed with `_detailcheck-v2`; the reruns use the original names.

**Review fix (same version):** the subagent task review found that the names-first pass also kept prose
compounds whole ("sub-8GB" became one strict detail). Fixed in 9db92b3: a name is kept whole only when its
first hyphen segment starts with a capital or holds a digit or underscore. On the 74 dev pairs this gives the
same detail-check output as f7c489e, which the reruns used, and `clean_sentence` is unchanged, so the reruns
stand for the final code.

**Dev reruns with v3 (threshold 0.5):**

| checker | supported (needs 46 of 51) | not_supported (needs 20 of 23) | result |
|---|---|---|---|
| MiniCheck | 37 of 51 (0.73) | 19 of 23 (0.83) | FAIL |
| Granite Guardian | 45 of 51 (0.88) | 14 of 23 (0.61) | FAIL |

The detail check now lets up to 49 of 51 supported pairs through. No threshold meets both minimums for
either checker (swept 0.01 to 0.99 from the saved probabilities). Best trade-offs, supported / not_supported:
MiniCheck 48/17 (0.94/0.74), 45/18, 41/19, 36/20 (0.71/0.87); Guardian 48/13, 45/14, 42/16, 19/20.
