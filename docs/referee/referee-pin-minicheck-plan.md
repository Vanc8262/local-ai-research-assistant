# Pin MiniCheck as the bench v1 referee, with documented error rates

Decision (Van, 2026-12-13 02:45 UTC, after referee calibration v3 rejected H3): "Pin MiniCheck, document
error rates". Use MiniCheck as the bench v1 referee with its measured rates on every scorecard; no more
calibration rounds. The bench compares models under the same referee, so a fixed, documented leniency
still ranks them fairly.

Spec: this file. Background: docs/referee/referee-calibration-v3-plan.md, results/referee_rework_v3/report.md,
results/referee_rework_v2/frozen_setups.toml.

## Global Constraints

- The pinned setup is exactly the one frozen in results/referee_rework_v2/frozen_setups.toml [setups.minicheck]
  and scored in v3 look 1: tier "referee-minicheck", gguf_env "MINICHECK_GGUF", kind "checker",
  checker_format "minicheck", checker_context "doc_prefix", threshold 0.219902,
  GGUF sha256 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1,
  prompt_version 3, prompt_hash 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63.
  assistant.referee.setup_hash of this pin must be 7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268
  (the setup_hash in results/referee_rework_v3/holdout_looks.csv).
- Measured rates to document (v3 holdout look 1, 140 pairs, adjudicated labels): supported recall 0.929
  (79 of 85), not_supported recall 0.600 (33 of 55).
- Do not change referee prompts, the detail check, the remark rule, thresholds or any calibration code path.
  PROMPT_HASH must stay 0e33e55e....
- Keep frozen = false in evals/bench_v1.toml (freezing is bench plan Task 9, Van's step on the PC).
- Keep the calibration minimums min_supported_recall 0.90 / min_not_supported_recall 0.85 as fields (the
  calibration code still reads them); they are documented as not met.
- Plain English in user-facing text, no em dashes. Tests: `.venv/bin/python -m pytest -q` (no model needed).

## Task 1: Spec fields, bench_v1.toml pin, scorecard rates

**Files:** assistant/bench_spec.py, evals/bench_v1.toml, assistant/scorecard.py, assistant.toml, tests/test_bench_spec.py,
tests/test_scorecard.py (and any test that breaks because bench_v1.toml now pins a checker).

- [ ] `RefereePin` gains three optional fields: `measured_supported_recall: float = 0.0`,
  `measured_not_supported_recall: float = 0.0`, `measured_on: str = ""` (where and how the rates were measured).
  Loading fails (BenchSpecError) when either rate is not a number in [0, 1], and when `frozen = true` and
  `measured_on` is empty ("frozen = true needs the referee's measured error rates in [referee]").
- [ ] evals/bench_v1.toml [referee] pins the setup in Global Constraints, plus
  `measured_supported_recall = 0.929`, `measured_not_supported_recall = 0.600`,
  `measured_on = "referee calibration v3 holdout look 1: 140 pairs labelled by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md)"`.
  Comments say the minimums were not met and the referee is pinned with its measured rates by Van's decision
  of 2026-12-13. A test loads the real file and checks every pinned value and that
  `setup_hash(spec.referee)` equals 7d0b1bc1... in full.
- [ ] Scorecard markdown: right after the first REFEREE_CAVEAT paragraph, a "Referee error rates" paragraph.
  With measured_on set: name the referee (`assistant.referee.describe(pin)`), the rates as percentages with one
  decimal, where they were measured, that about (1 - not_supported recall) of unsupported statements pass as
  supported, that errors through counts only what the referee catches so the true share is higher, and that
  every candidate is judged by the same referee so the ranking stays comparable. With measured_on empty:
  "Referee error rates: not measured ([referee] measured_on is empty)."
- [ ] Scorecard CSV gains columns `referee_supported_recall` and `referee_not_supported_recall` on every row
  (ranked and reference), from the spec; blank when measured_on is empty.
- [ ] `_calibration_lines`: besides the prompt-hash check, the report is stale when its "referee setup" line
  names a setup hash different from `setup_hash(spec.referee)`, or its "referee GGUF sha256" line differs from a
  non-empty `spec.referee.sha256`. Message: "stale calibration report (referee setup differs)".
- [ ] assistant.toml: the referee-minicheck tier label and comment say it is the bench v1 referee pinned in
  evals/bench_v1.toml (not a candidate).
- [ ] Tests for each point above; full suite green.

## Task 2: Documentation (controller, no code)

- [ ] results/calibration_v1_referee-minicheck.md: verdict line, both rates with counts and intervals, v2 holdout
  rates as a second measurement, kappas, prompt hash, setup hash, GGUF sha256, caveat. The scorecard reads it.
- [ ] README research bench section: the referee is pinned MiniCheck with documented rates.
- [ ] This plan and the decision recorded in docs/referee/.

## Follow-up (2026-12-13)

The design review rated the pinned referee's not_supported recall (0.600) below the usual 0.80 minimum. Van approved a referee audit per candidate (20 to 40 hand-labelled verdicts on each candidate's own statements, corrected numbers reported beside raw ones, v1 gate unchanged) and a bench v2 design that retunes the threshold on a fresh test set. See `docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md`, fixes 6 and 7.
