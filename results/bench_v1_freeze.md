# Research bench v1: frozen

Frozen on 2026-12-13, on top of git commit 26019ef. This is version 1 of the spec in `evals/bench_v1.toml`.

## What is frozen

- Referee: tier `referee-minicheck`, a MiniCheck grounding checker plus the detail check.
  - GGUF sha256: `807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1` (the file on disk was checked against it).
  - Prompt version 3, prompt hash `0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63`.
  - Setup hash `7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268`.
  - Threshold 0.219902: the lowest P(supported) that counts as supported.
- Measured error rates, on the 140-pair holdout of referee calibration v3 (look 1): it accepts 0.929 of the supported statements (79 of 85) and rejects only 0.600 of the unsupported ones (33 of 55). Details: `results/referee_rework_v3/report.md` and `results/calibration_v1_referee-minicheck.md`.
- Candidates: `gemma-e4b` (tier `local`) and `qwen-9b` (tier `local-backup`).
- Fit limits: at least 2048 MB free RAM, a report in at most 60 minutes, at most 10% of runs without a report, context 32768. (The referee itself is refused when it fails to judge more than 2% of a card's statements.)
- Pass line: facts right at least 0.75, errors through at most 0.10. The errors-through limit was raised from 0.05 by Van's choice on 2026-12-13. His reason: with the pinned referee's measured error rates, errors through is uncertain in both directions (unsupported statements pass, supported ones are counted as errors), so 0.05 would claim a precision the referee does not have. Facts right and the fit limits are unchanged.
- Test questions: `evals/bench_test_questions.toml`, 25 questions.

## The referee minimums were not met

Calibration asked for supported recall of at least 0.90 and not-supported recall of at least 0.85. The measured not-supported recall is 0.600, so that minimum was NOT met (supported recall 0.929 meets its 0.90). Van pinned the referee anyway, by his decision of 2026-12-13, with the measured rates documented in the spec and printed on every scorecard. All candidates face the same referee, so the ranking stays comparable even though the referee is lenient.

## Rules from here

Any change to the referee, the scoring, the pass line or the test questions means bench v2, and v1 scores are not compared with v2. Pipeline changes stay free on the dev split; each candidate gets one test-split run per bench version, plus at most 2 retests after a miss.

## After round 1 (2026-12-13)

The freeze stays valid. Van approved seven fixes from the design review (`docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md`). Pipeline and tier changes among them (per-model profiles, the repair retry) produce new candidate keys under rule 1; reporting, logging, the preflight and the retest eligibility rule leave v1 scores comparable; the referee threshold and scoring changes wait for bench v2. Round 1 ran with SearXNG and Kiwix down (all sources from the free APIs), which the preflight now checks.

A referee pass means the referee accepted the report, not that every sentence is true.
