---
title: "Rework referee calibration for research bench v1"
type: plan
created: 2026-12-05
updated: 2026-12-05
status: pre-registered
author: mixed
design: "[[referee-calibration-rework-design]]"
methodology: quantitative
---

# Rework referee calibration for research bench v1: research plan

> **For agentic workers:** use `research-superpowers:executing-research-plan` to run this plan task by task.
> Code tasks run in the cloud with tests. PC tasks run on Van-Desktop through Remote Control and must not start
> while another thread is using the GPU (check first).

**Research question:** Can a pinned local grounding checker, plus a code check for specific details, reach
supported recall >= 0.90 and not_supported recall >= 0.85 under the agreed middle rule on held-out labelled pairs
on the RTX 3060?

**Hypothesis (pre-registered, cannot change):** At least one of (a) Bespoke-MiniCheck-7B + detail check and
(b) Granite Guardian 3.3 8B + detail check, with its threshold and detail-check patterns fixed on the dev split
only, gets supported recall >= 0.90 **and** not_supported recall >= 0.85 on the holdout split.

**Falsification criteria:** H is rejected if neither (a) nor (b) clears both minimums as point estimates on the
holdout, in at most 2 holdout looks (defined in Task 11). It is also rejected if neither checker can be run
through llama.cpp/llama-swap on the PC with a usable yes/no probability (Task 8). Minimums are not lowered.
Changing the bar (approach C) is a new decision for Van, not a rescue of H.

**Exploratory (not part of H, reported only):**
- E1 control: Qwen3.5 9B (or Gemma 4 12B if Qwen fails to load) on prompt v1 wording with makers' thinking sampling,
  repeat penalty 1.08, thinking on, 12,000 tokens. Dev, then holdout in the same look. It can be picked as referee
  only if it passes and neither checker does.
- E2 speed: minutes per 100 pairs for each setup.
- E3 quote failures: share of earlier supported misses (v1 to v6) that were "quote not in source".

**Stop criterion for labelling:** add new pairs until the holdout holds >= 50 not_supported pairs, or 100 new
pairs have been labelled, whichever comes first.

**Method:** Stratified split of the labels into dev and holdout. All tuning (threshold, detail-check patterns,
sampling) on dev only. Each setup is frozen by a git commit before the holdout is scored. Pick rule (if more than one
passes): higher holdout balanced accuracy, then faster, then Apache licence over CC BY-NC.

**Output target:** other: a pinned referee in `evals/bench_v1.toml`, a calibration report, one PR.

---

## Data sources

- `results/calibration_v1.csv` on the PC: 150 labelled pairs (104 supported, 46 not_supported), *on disk*.
- Spot-check files `calibration_v1_spot_van.csv`, `calibration_v1_spot2_van.csv`, *on disk*.
- Verdict CSVs from prompts v1 to v6 (`calibration_v1_<model>_<prompt>_verdicts.csv`), *on disk (PC)*.
- Dev evals eval-20261114-050849, -062621, -195649, eval-20261115-041507 in `runs/` on the PC, *on disk*. Source of
  the new pairs. Test question ids stay excluded (`sample_pairs` already refuses them).
- Bespoke-MiniCheck-7B GGUF (Ollama library `bespoke-minicheck:7b`, or a Hugging Face GGUF), *acquire pending*.
  CC BY-NC 4.0.
- Granite Guardian 3.3 8B GGUF (`ibm/granite3.3-guardian` on Ollama, or IBM's Hugging Face GGUF), *acquire pending*.
  Apache 2.0.

## Tasks

### Task 1 (PC, no model): count quote failures (E3)
**Files:** `results/referee_rework/quote_failures.md`
- [ ] For every existing `_verdicts.csv`, count pairs labelled supported whose referee verdict is not supported,
      split by cause: `quote not in source`, empty reply/loop, other failure, real `not_supported` verdict.
- [ ] Write the table to `quote_failures.md`. Change nothing else.

### Task 2 (cloud, code): stratified dev/holdout split
**Files:** `assistant/calibration.py`, `assistant/__main__.py`, `tests/test_calibration.py`
- [ ] Add `referee calibrate split <labelled csv>`: stratify by (label, stratum), seed 20261205, about half of each
      cell to dev. Write `<name>_dev.csv` and `<name>_holdout.csv`, and record both sha256 in
      `results/referee_rework/split.json`.
- [ ] `referee calibrate run` gains `--split dev|holdout`. On holdout it refuses on a dirty git tree, and it logs
      each look in `results/referee_rework/holdout_looks.csv` (commit, setups, time). It refuses a third look.
- [ ] Tests: split is deterministic, no pair in both halves, every cell represented, third look refused.

### Task 3 (cloud, code): detail check
**Files:** `assistant/detail_check.py`, `tests/test_detail_check.py`
- [ ] `details(sentence) -> list[str]`: numbers (with %, units, ranges such as 25-40%), version strings (3.5,
      v1.10.7), identifiers with digits or underscores (Q4_K_M, bf16), and text inside quotation marks. Strip
      citation leftovers (`[3]`, stray `, , ,`) first.
- [ ] `missing(sentence, passages) -> list[str]`: details not found in the passages after normalising (case,
      spacing, unicode dashes, thousands separators, "%" vs "percent").
- [ ] Verdict rule: checker says supported **and** `missing` is empty -> supported; otherwise not_supported.
- [ ] `DETAIL_CHECK_VERSION` constant, included in the referee prompt hash.
- [ ] Tests from real sentences in the dev split only (for example the "+0.01 (+0.2%)" pair), never holdout pairs.

### Task 4 (cloud, code): checker referee kind
**Files:** `assistant/referee.py`, `assistant/bench_spec.py`, `assistant.toml`, `evals/bench_v1.toml`,
`tests/test_referee.py`
- [ ] `[referee] kind = "chat" | "checker"` (default `chat`, so current behaviour is unchanged), plus
      `checker_format = "minicheck" | "granite-guardian"` and `threshold`.
- [ ] Checker call: the same 6 passages the labels were made against (`best_passages`, plus the snippet), in the
      model's own input format. Get P(supported) from `logprobs` / `top_logprobs` of the first answer token through
      llama-swap's OpenAI endpoint, with temperature 0 and max_tokens 1 to 5. For Granite Guardian, a "yes" means
      a risk was found, so P(supported) = P("No").
- [ ] No quote is required for checker verdicts. A reply with no readable yes/no probability -> `unclear`,
      `referee_failed` (the existing rule).
- [ ] `prompt_hash` covers kind, format, threshold, passages, seed and `DETAIL_CHECK_VERSION`. `PROMPT_VERSION` = 2.
- [ ] Tests with the fake model server: probability parsing for both formats, threshold edge, Guardian inversion,
      detail check overriding a "yes", hash changes when the threshold changes.

### Task 5 (cloud, code): control sampling for the chat referee (E1)
**Files:** `assistant.toml`, `assistant/referee.py`, `tests/test_referee.py`
- [ ] Referee tier settings move from code to the tier: temperature, top_p, top_k, min_p, repeat penalty
      (`repeat_penalty` / `repeat_last_n` in extra_body), max_tokens. The control uses Qwen thinking presets
      (0.6 / 0.95 / 20 / 0), repeat penalty 1.08, repeat_last_n 4096, 12,000 tokens, fixed seed.
- [ ] Prompt text = v1 wording. All of it is covered by the hash.

### Task 6 (cloud): tests and PR
**Files:** branch `claude/project-thread-d8ls0v`
- [ ] Full pytest passes (the known Windows symlink test aside, which needs the PC).
- [ ] Open the PR: "Referee rework: dev/holdout split, detail check, grounding-checker referee". Van merges before
      the PC tasks start.

### Task 7 (PC + Claude + Van): extra labels for the holdout
**Files:** `results/calibration_v1_extra.csv`, `/mnt/project-files/calibration_v1_extra_passages.md`,
`results/calibration_v1_extra_spot_van.csv`
- [ ] Sample new pairs from the same dev evals, excluding the 150 already labelled. Oversample the `doubtful` and
      `removed` strata (2/3 of the draw) so more are likely not_supported. Draw 60 first.
- [ ] Claude labels them under the middle rule, reading the same passages the referee sees (passages file), before
      any checker has seen them.
- [ ] Van spot-checks 15 (seeded draw). If more than 3 of 15 differ, stop and settle the rule with Van before
      going on.
- [ ] Apply the stop criterion: if the holdout would have < 50 not_supported, draw 20 more (max 100 new in total).
- [ ] Run `split` on the original 150, then append all the new pairs to the holdout. Record the hashes.

### Task 8 (PC): get the checkers running
**Files:** `services/llama-swap/config.yaml` (local edit, committed in the PR for Task 13), `D:\models\...`
- [ ] Download both GGUFs to `D:\models`. Record sha256 and source URL.
- [ ] Add llama-swap entries `referee-minicheck` and `referee-guardian` (all layers on GPU, ctx 8192, prompt cache
      off).
- [ ] Smoke test on 5 **dev** pairs: the reply's first token is yes/no and `top_logprobs` returns both. Record VRAM,
      free RAM and seconds per pair.
- [ ] If a checker can't give a probability through llama-server, record why. If both fail, H is rejected (see
      falsification) and we go to Task 12's null branch.

### Task 9 (PC): tune on dev only
**Files:** `results/referee_rework/dev_<setup>.csv`, `results/referee_rework/dev_tuning.md`
- [ ] Run each checker on the dev split and save raw probabilities, so threshold changes need no rerun.
- [ ] Threshold rule (fixed now): among thresholds where both dev recalls meet the minimums, take the one with the
      highest balanced accuracy. If none meets both, take the one that maximises the smaller of
      (supported recall - 0.90) and (not_supported recall - 0.85).
- [ ] Detail-check patterns: change only when dev misses show a pattern error. Log each change and its dev effect in
      `dev_tuning.md`. At most 3 pattern rounds.
- [ ] Run the control (E1) on dev.

### Task 10: freeze setups before the holdout
**Files:** `results/referee_rework/frozen_setups.md`
- [ ] For each setup: GGUF sha256, threshold, `DETAIL_CHECK_VERSION`, prompt hash, commit. Commit this file. Nothing
      in it changes before the holdout look.

### Task 11 (PC): holdout look 1
**Files:** `results/referee_rework/holdout_look1.md`, `holdout_<setup>.csv`
- [ ] Score all frozen setups (both checkers, plus the control) on the holdout in one look.
- [ ] Report per setup: both recalls with 95% Wilson intervals, balanced accuracy, Cohen's kappa vs labels,
      confusion matrix, minutes per 100 pairs, referee_failed share.
- [ ] **Look 2** is allowed only if no setup passed and a dev-only change is written up first (what, why, dev
      effect). Its result is reported next to look 1, never in place of it.

### Task 12: decide
**Files:** `results/referee_rework/report.md`, copy in `/mnt/project-files/reports/`
- [ ] Pass: pick by the rule (balanced accuracy, then speed, then licence). State "H supported".
- [ ] Null: state "H rejected", give the numbers, and put the fallbacks from the design (agreement-based bar,
      referee panel, narrower rule) to Van as a decision. Do not start any of them without his choice.
- [ ] Include the referee caveat: a referee pass means the referee accepted the report, not that every sentence is
      true.

### Task 13 (PC): pin the referee
**Files:** `evals/bench_v1.toml`, `assistant.toml`, `services/llama-swap/config.yaml`
- [ ] Set `[referee]` kind, format, threshold, sha256, prompt_version 2 and prompt_hash. `REFEREE_GGUF` points to
      the chosen file. Keep `frozen = false`. Freezing and round 1 stay with bench Task 9, which also needs Van's
      OK on the fit limits and pass line.
- [ ] PR with the results and pins. Van merges.

## Verification

Done when:
- [ ] Tasks 2 to 5 merged with tests passing.
- [ ] `split.json`, `frozen_setups.md` and `holdout_looks.csv` are committed, and the holdout look was taken after
      `frozen_setups.md` was committed (git timestamps show this).
- [ ] The holdout has >= 50 not_supported pairs, or 100 new pairs were labelled (stated in the report).
- [ ] `report.md` states H as supported or rejected, with the numbers from Task 11, plus E1 to E3.
- [ ] If supported: `bench_v1.toml` pins the referee and `assistant referee calibrate run --split holdout` reproduces
      `meets = true` from the saved probabilities.

## Deviations log

Record any change to scope, method or data after pre-registration in
`/mnt/project-files/research/ideas/referee-calibration-rework-log.md`, with date and reason. Results after a
deviation are marked exploratory.
