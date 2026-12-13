# Research bench v2 — design (draft, not frozen)

Written 2026-12-13 as fix 7 of the design review, which Van approved the same day. This is a design only.
Nothing here changes bench v1, whose freeze (`43ed08d`) stays valid, and v1 and v2 scores are never compared.
Freezing v2 is a later decision for Van, after the v1 round with the run machinery fixes
(`2026-12-13-bench-run-machinery-design.md`) is done.

A referee pass means the referee accepted a report, not that every sentence is true.

## 1. Why v2

Bench v1's referee, Bespoke-MiniCheck-7B at threshold 0.219902, catches 0.600 of unsupported sentences
(33 of 55, 95% CI 0.47–0.72). The usual practitioner minimum is 0.80 for both classes, and published
fact-check judges reach about 0.92 on "not supported". Errors through is computed on that weak side, so
about 4 in 10 unsupported sentences pass. The threshold was tuned on 210 pairs that included a holdout
already read for errors, so its holdout number is optimistic. Changing any of this changes every score,
which is why it needs a new version.

## 2. What v2 changes

1. **Referee threshold or abstain band.** Retune MiniCheck's threshold on dev pairs only, aiming at
   not_supported recall of at least 0.80 while keeping supported recall of at least 0.85. As an
   alternative, add an abstain band (for example P(supported) between two thresholds), where those
   sentences go to the detail check or to a second checker instead of passing.
2. **Fresh, larger test set for the referee.** Measure once on new pairs never used for tuning: at least
   80 not_supported and 80 supported, labelled blind by Van and Claude with Van settling disagreements,
   drawn from bench-like repaired reports (round 1 showed the old calibration pairs do not look like bench
   reports: the referee's false-alarm floor of about 7% sits above Gemma's measured 1.7%).
3. **Optional second checker** under "both must say supported". Granite Guardian 3.3 8B measured
   0.798 / 0.673 in the rework round; it is the only local candidate with numbers. Use it only if the
   pair beats MiniCheck alone on the fresh test set.
4. **Gate on corrected numbers.** Either gate on facts right and errors through corrected with the
   per-candidate audit (fix 6: Rogan-Gladen or PPI), or gate on the upper 95% bound of errors through.
   Pick one before freezing.
5. **Pre-registered estimand.** State how each statement outcome counts: supported, not_supported,
   "unclear" (v1 counts it in the errors-through denominator, which the v1 design said it would not),
   check errors and unchecked claims (counted as not_supported, or the run fails).
6. **Pinned inputs.** Put the question files' sha256 and the llama.cpp build in the spec, not only in each
   eval's manifest. Profiles (thinking, sampling, budgets per step) are part of the candidate, as in v1
   after the fixes.
7. **Two runs per question.** Twenty-five questions with one run gave Gemma a 19-point interval. Two runs
   per question, bootstrapped over questions, narrow it without lowering temperature.
8. **Power written down.** Replace v1's unsupported "80% power" sentence with a calculation for the chosen
   question count and runs.

## 3. What stays

The process: frozen spec, dev and test splits, one test attempt per candidate key with at most two retests
under the eligibility rule, the preflight, $0 a month, everything on the PC, private prompts never leave it,
and only Van picks models for `vault.toml`.

## 4. Order of work (when Van decides to start v2)

1. Threshold or abstain-band tuning on dev pairs.
2. Sample and label the fresh referee test set; seal it before any look.
3. One look: if both recalls reach the bars, pin; if not, bring the numbers to Van.
4. Decide the gate (corrected numbers or upper bound) and the estimand; write `evals/bench_v2.toml`.
5. New test questions if v1's have been read beyond the scorecard (the ledger's `looked_at_test` column says).
6. Freeze, then run round 1 of v2.
