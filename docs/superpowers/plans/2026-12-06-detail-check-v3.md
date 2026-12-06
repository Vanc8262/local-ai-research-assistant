# Detail Check v3 Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Fix three bugs in the referee's detail check (`assistant/detail_check.py`) found in the referee rework's dev runs, so supported sentences are not failed over details the passages do contain. Approved by Van 2026-12-06 as a dev-phase deviation ("You have my ok"); logged in `results/referee_rework/deviations.md`, entry 2.

**Spec:** the module docstring of `assistant/detail_check.py` (the agreed "middle" labelling rule, 2026-11-29) and the deviations-log entry. No separate spec file.

## Global Constraints

- Do NOT change the hypothesis, the minimums (supported recall 0.90, not_supported recall 0.85), or the dev/holdout split. Do not read or use `results/calibration_v1_holdout.csv`.
- Do not run the bench `code` suite.
- Tests use made-up sentences, never text from labelled calibration pairs, so no holdout pair shapes the patterns.
- The detail check stays strict: versions and decimals match as written; identifiers must not run on into longer names ("Qwen3" fails on "Qwen3.5"); quoted phrases match word for word (spacing and punctuation aside).
- Bump `DETAIL_CHECK_VERSION` on any behaviour change (it is part of the referee prompt hash).
- All file I/O uses `encoding="utf-8"`.

## Task 1: Detail check v3

**Files:** `assistant/detail_check.py`, `tests/test_detail_check.py`

1. Drop markdown backslash escapes (a backslash before ASCII punctuation, as CommonMark defines) in `_normal`, so a page's `Q4\_K\_M` reads as `Q4_K_M`. `_normal` is used for both the sentence and the passages.
2. In `details()`, extract identifiers that start with a letter before units, so a size inside a name stays part of it: `Llama-3-8B` is one detail, not `Llama-3` and `8B`. Identifiers that start with a digit keep the old order (units first), so `8GB` and `128k` are still checked as numbers.
3. Treat a bracketed arXiv id (`[1509.05393]`, `[2307.08691v2]`) as a citation marker in `_CITATIONS`, so `clean_sentence` drops it and it is not a detail.
4. `DETAIL_CHECK_VERSION` 2 → 3; document the three behaviours in the module docstring.
5. Tests (made-up sentences): escapes in pages are dropped (and an absent identifier is still reported); a name with a size inside stays one detail and does not match a shorter name in the page; bracketed arXiv ids are citations.
6. `pytest tests/test_detail_check.py` passes; the full suite has no new failures (known environment failures: `test_bench_spec.py::test_same_model_file` needs symlink privilege; `test_cli.py::test_cli_calibrate_run_without_referee_file_judges_nothing` fails on main too).

Out of scope: plural/singular matching of quoted phrases, attribution errors (a number belonging to another item in the page).
