---
title: "Referee calibration v3: agreement bar"
type: plan
created: 2026-12-12
updated: 2026-12-12 (pre-registered by Van 20:44 UTC)
status: pre-registered
author: mixed
design: "[[referee-calibration-v3-design]]"
---

# Referee calibration v3: agreement bar (research plan)

> **For agentic workers:** use `research-superpowers:executing-research-plan` to run this plan task by task. The code
> tasks (1-5) use `superpowers:subagent-driven-development`, per Van's standing rule for all coding.

**Research question:** Does the frozen MiniCheck referee agree with human labels about as well as two human labellers
agree with each other, on fresh pairs it has never seen?

**Hypothesis H3 (pre-registered, immutable):** On the v3 holdout, the frozen MiniCheck setup (`[setups.minicheck]` in
`results/referee_rework_v2/frozen_setups.toml`, aa2e5a6) meets all three of these:
- **A1 agreement:** mean(kappa(MiniCheck, Van), kappa(MiniCheck, Claude)) ≥ kappa(Van, Claude) − 0.10
- **A2 floors:** against the adjudicated labels, supported recall ≥ 0.90 and not_supported recall ≥ 0.70
- **A3 fit:** referee_failed ≤ 2% of pairs

**Falsification:** H3 is rejected if any one of A1, A2 or A3 fails at the point estimate. The bootstrap 95% interval
for the A1 difference is reported but doesn't decide the result.

**Secondary (reported, not part of H3):** the same three numbers for Qwen chat prompt v3 (`[setups.qwen]`), if it is
run; the fixed 0.90/0.85 minimums for both setups; and kappa with each labeller separately.

**Stop criterion:** sampling stops at 140 pairs or when the pool runs out. Exactly one holdout look. Look 2 is allowed
only if look 1 fails for a technical reason (a crash, or more than 2% referee_failed caused by the server) and is
logged before any verdict is read.

**Method:** new distinct-sentence holdout, two blind labellers, adjudication, seal, then one look at frozen setups
with no retuning.

**Output target:** results/referee_rework_v3/report.md, plus a copy in project files under reports/.

---

## Data sources

- Stored runs and questions: the v2 pool (`evals/research_questions.toml`, `evals/heldout_questions.toml` and their
  runs), excluding every sentence in the v1 210 pairs and the v2 160 pairs.
- Frozen setups: `results/referee_rework_v2/frozen_setups.toml` (aa2e5a6), read unchanged. MiniCheck GGUF sha256
  807273d2..., Qwen sha256 cd76ec20..., detail check v4, remark rule v1, prompt hash 0e33e55e...
- Labelling instructions: `docs/referee/blind-check-instructions.md` (45dc740). The rule text is unchanged from v2.

## Tasks

### Task 1 (code): round v3 sampling and sealing
**Files:** `assistant/calibration.py`, CLI, tests
- [ ] `sample --round v3`: excludes v1 and v2 sentences, one pair per distinct sentence, seed 20261212, ids w001...,
      cap 140, writes `results/calibration_v3_holdout_passages.md` and an unlabelled `results/calibration_v3_pairs.csv`
- [ ] Prefer pairs from reports whose own checker removed claims, so that at least 40 are likely not_supported. The
      stratum of each pair is recorded and the target logged.
- [ ] `seal --round v3`: hashes the pairs CSV, both label files and the adjudicated CSV into
      `results/referee_rework_v3/holdout.json`. It refuses unless both label files cover every pair and the
      adjudicated file has no blank label.

### Task 2 (code): two labellers and adjudication
**Files:** `assistant/calibration.py`, CLI, tests
- [ ] Label files `results/calibration_v3_labels_van.csv` and `results/calibration_v3_labels_claude.csv`
      (pair_id, label, note). Labels are supported, not_supported or unclear.
- [ ] `adjudicate --round v3`: writes `results/calibration_v3_holdout.csv`. Agreed pairs take that label. Pairs that
      differ (unclear counts as differing) are listed in `results/referee_rework_v3/disagreements.md`, with both
      labels and notes and a blank `final` and `reason`. It refuses to finish while any final is blank.
- [ ] A pair whose final is still `unclear` is dropped from scoring, and the number dropped is reported.

### Task 3 (code): agreement metrics and the H3 verdict
**Files:** `assistant/calibration.py`, tests
- [ ] Cohen's kappa for referee vs Van, referee vs Claude, and Van vs Claude, on pairs that all three label
      supported or not_supported.
- [ ] A1 difference = mean referee kappa − human kappa, with a bootstrap 95% interval (pairs resampled with
      replacement, 10,000 draws, seed 20261212).
- [ ] Recalls against the adjudicated labels, the referee_failed rate, and A1/A2/A3 pass or fail, with
      `H3: supported` only if all three pass.
- [ ] Remark-rule pairs count in the scores (unlike minutes per 100 pairs, as in v2).

### Task 4 (code): v3 look runs the v2 frozen setups unchanged
**Files:** `assistant/calibration.py`, CLI, tests
- [ ] `run --round v3 --look N` reads `results/referee_rework_v2/frozen_setups.toml`. It refuses if the current
      prompt hash, detail check version, remark rule version or GGUF sha256 differs from the pins.
- [ ] Each look is logged in `results/referee_rework_v3/holdout_looks.csv` before scoring. Max 2 looks, and the
      second needs `--technical-retry "<reason>"`.
- [ ] No path judges v3 pairs before the seal, including `assistant referee` on dev evals (same guard as v2).

### Task 5 (code): review, tests, PR
- [ ] Final whole-branch review and fix wave. The full test suite passes, apart from the 2 known PC-environment
      failures, and fixes `test_cli_calibrate_run_bad_label_exits_1` (a known failure since a11559f).
- [ ] Copy this plan and the design into `docs/referee/` so the PC can read them. Open a PR, and Van merges it.

### Task 6 (PC): sample
- [ ] On main after the merge, run `sample --round v3`. Commit the passages and pairs CSV. Log in
      `results/referee_rework_v3/deviations.md` if fewer than 100 pairs or fewer than 40 likely not_supported.

### Task 7 (PC, Claude): Claude labels all pairs blind
- [ ] Label every pair in `calibration_v3_labels_claude.csv`, with a short note each, following the instructions
      doc. Commit it. Van doesn't open this file until Task 9.

### Task 8 (Van): Van labels all pairs blind
- [ ] Van labels from the passages sheet (copy in project files), in any number of sittings, replying in the thread
      with "w001 supported" lines. Claude records them in `calibration_v3_labels_van.csv` after each batch,
      without telling Van its own labels.

### Task 9 (PC + Van): adjudicate
- [ ] Run `adjudicate --round v3`. Claude and Van settle each disagreement with a one-line reason. Report
      kappa(Van, Claude) before adjudication.

### Task 10 (PC): seal
- [ ] Run `seal --round v3`, then commit and push.

### Task 11 (PC): one look
- [ ] Run `run --round v3 --look 1` with MiniCheck. Qwen is optional and runs in the same look (about 2 h per 100
      pairs), if Van says the PC is free.

### Task 12 (PC): report
- [ ] `results/referee_rework_v3/report.md`: H3 verdict, A1/A2/A3 table, bootstrap interval, both setups,
      the fixed-minimum numbers, misses by type, caveats (two labellers, Claude's labels were used to build the
      referee). It also states that a referee pass means the referee accepts a report, not that every sentence is
      true. Copy it to project files under reports/.

### Task 13 (PC): pin on a pass
- [ ] Only if H3 is supported: set MiniCheck as the bench v1 referee in `bench_v1.toml` with its pins and a note
      naming the agreement bar. Open a PR. If H3 is rejected, skip this task, and the next choice is Van's.

## Verification
- [ ] PR merged with tests green (bar the 2 known environment failures)
- [ ] Both label files and the adjudicated file are sealed, and the seal precedes look 1 in git history
- [ ] Exactly one look is logged (or two with a technical reason logged before the verdict)
- [ ] report.md states H3 supported or rejected, with every number from the pass rule
- [ ] Report copy in project files

## Deviations log
`results/referee_rework_v3/deviations.md`, with each entry dated and naming what changed and why.
