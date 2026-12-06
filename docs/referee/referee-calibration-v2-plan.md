---
title: "Referee calibration v2: fix the test setup, retest on fresh pairs"
type: plan
created: 2026-12-06
updated: 2026-12-06 (pre-registered by Van 19:01 UTC)
status: pre-registered
author: mixed
design: "[[referee-calibration-v2-design]]"
methodology: quantitative
---

# Referee calibration v2: research plan

> **For agentic workers:** use `research-superpowers:executing-research-plan`. All coding uses
> `superpowers:subagent-driven-development` (Van's standing rule, 2026-12-06). Code tasks run in the cloud with tests.
> PC tasks run on Van-Desktop through Remote Control. Before PC work, close Steam, Edge, NordVPN and other unneeded
> programs, and check that no other thread is using the GPU. The PC session can't read project files, so give it
> the task text in Van's message or commit this plan to the repo (Task 1).

**Research question:** With the test setup fixed using only the 210 v1 pairs, can MiniCheck-7B or the Qwen3.5 9B
chat referee meet the bench v1 minimums on new, unseen sentences?

**Hypothesis (pre-registered, cannot change):** At least one of
(a) MiniCheck-7B Q8_0 + source-remark rule + detail check v4 + question context, and
(b) Qwen3.5 9B Q4_K_M with chat prompt v3 + source-remark rule + relaxed quote check,
with every setting fixed on the 210 v1 pairs only, gets supported recall >= 0.90 **and** not_supported recall
>= 0.85 as point estimates on the v2 holdout.

**Falsification criteria:** H is rejected if neither (a) nor (b) clears both minimums on the v2 holdout in at most
2 looks. A look 2 is allowed only if no setup passed in look 1, and only after a change justified on the v1 pairs
alone is written up first. Look 2 is reported next to look 1, never in place of it. The minimums are not lowered.
Granite Guardian is not tested.

**Stop criterion for labelling:** draw new pairs until the v2 holdout holds >= 100 pairs with >= 50 labelled
not_supported, every sentence distinct and absent from the 163 v1 sentences, or until 160 new pairs have been
labelled, whichever comes first. If the cap is reached with fewer than 50 not_supported, test anyway and report the
wider interval.

**Method:** fix the setup in code (F1-F7 of the design), tune thresholds and prompt choices on the 210 v1 pairs (now
all dev), freeze, then score both setups once on new pairs that Claude labels and Van blind-checks.

**Output target:** results/referee_rework_v2/report.md, plus a copy in /mnt/project-files/reports/.

---

## Data sources

- Dev: results/calibration_v1_dev.csv + results/calibration_v1_holdout.csv (210 pairs, now all dev). The v1 holdout
  has been read for errors, so it is dev from now on.
- New holdout: unused (sentence, source) pairs from the dev-question eval runs on Van-Desktop (runs/). If fewer than
  the stop criterion needs, new research-pipeline runs on dev questions only. Never the 25 bench test questions.
- Models in D:\models: MiniCheck-7B Q8_0 (sha256 807273d2...), Qwen3.5 9B Q4_K_M (cd76ec20...).

## Tasks

### Task 1 (cloud): put both plans and designs in the repo
**Files:** docs/referee/ (v1 design, plan and log, v2 design and plan)
- [ ] Copy them from project files, so the PC session can read the plans. Done in the Task 2-7 PR.

### Task 2 (cloud, code): F1 source-remark rule
**Files:** assistant/remarks.py (new), tests/test_remarks.py, assistant/referee.py
- [ ] A frozen pattern list for sentences that comment on what sources say ("one source", "other sources",
      "another source", "the source(s) state/suggest/say/claim", "consensus", "Source suggests").
- [ ] judge() returns not_supported with reason "remark about sources" before any model call, for every kind.
- [ ] Tests: the 13 v1 remark pairs are caught, and no v1 supported pair is caught.

### Task 3 (cloud, code): F2 detail check v4
**Files:** assistant/detail_check.py, tests/test_detail_check.py
- [ ] Strip punctuation at the edges of quoted phrases ("approximate nearest neighbors," -> the phrase).
- [ ] Map superscript digits the same way on both sides (O(n²) must match "n²", "n^2" or "n2").
- [ ] Accept the singular or plural of a quoted phrase ("semantic gap" matches "semantic gaps").
- [ ] DETAIL_CHECK_VERSION = 4. Tests for each case, plus the v3 tests still pass.

### Task 4 (cloud, code): F3 question context and F4 table rows
**Files:** assistant/referee.py, assistant/text.py, assistant/calibration.py, tests
- [ ] Calibration pairs carry question_text into judge(), and the bench passes the question the same way.
- [ ] Two checker context options, picked on dev in Task 9: `claim_prefix` ("Question: <q>\nClaim: <c>") and
      `doc_prefix` (question at the top of the document). Each is part of the prompt hash.
- [ ] Table rows: in referee passages, a markdown table keeps one row per line, and a window that cuts a table
      repeats its header row. Tests on a llama.cpp quantize-table sample.

### Task 5 (cloud, code): F5 chat prompt v3 and F6 quote check
**Files:** assistant/referee.py, tests/test_referee.py
- [ ] PROMPT v3 states the middle rule in plain words: main point backed; specific checkable details (number or
      range, version, named feature or tool, quoted phrase) must be in the passages; remarks about other sources
      are not_supported; vague wording, emphasis and incompleteness don't count against a sentence. It also gives
      the question. Same sampling as the v1 control. PROMPT_VERSION = 3.
- [ ] Quote check: found if it matches after whitespace and punctuation normalisation, or if >= 80% of its words
      appear in order within one passage. Otherwise the verdict stands and is flagged `quote_unmatched`.

### Task 6 (cloud, code): v2 sampling and holdout bookkeeping
**Files:** assistant/calibration.py, assistant/__main__.py, tests
- [ ] `referee calibrate sample --exclude results/calibration_v1.csv results/calibration_v1_extra.csv --distinct`:
      draws only sentences not in the excluded files, one pair per distinct sentence, fixed seed 20261206.
- [ ] A v2 look log and frozen file under results/referee_rework_v2/, with the same rules as v1 (clean tree,
      tracked files, max 2 looks, one look scores every frozen setup).

### Task 7 (cloud): tests, review, PR
- [ ] Full test suite. Spec and quality review of each task, as subagent-driven development requires. One PR.
      Van merges.

### Task 8 (PC + Claude): draw and label the v2 holdout
**Files:** results/calibration_v2_holdout.csv, results/calibration_v2_holdout_passages.md
- [ ] Sample per Task 6. Claude labels every pair under the middle rule and F7 (a quoted phrase must appear in the
      source, allowing case, punctuation and singular or plural), before any referee has seen these pairs.
- [ ] Apply the stop criterion.
- [ ] Nobody runs a referee on these pairs before Task 11.

### Task 9 (Van): blind label check
**Files:** results/calibration_v2_blind_van.csv
- [ ] A seeded 20 of the v2 pairs, with sentence, question and passages only: no labels, notes or bold.
- [ ] Van labels them. Then compare. If more than 3 of 20 differ, stop and settle the rule with Van, then relabel.
      Record agreement and kappa.

### Task 10 (PC): tune on the 210 v1 pairs
**Files:** results/referee_rework_v2/dev_tuning.md, dev_<setup>.csv
- [ ] Relabel any v1 pair that disagrees with F7, and log each one in dev_tuning.md.
- [ ] MiniCheck: run both context options. Keep the one with the higher balanced accuracy at its chosen threshold.
      The threshold rule is v1's: the highest balanced accuracy among thresholds meeting both minimums, else the
      maximin margin. Break ties by the threshold nearest 0.5.
- [ ] Qwen prompt v3: one dev run. Nothing is tuned for it beyond Tasks 2-5.
- [ ] Report recalls both per pair and per distinct sentence.
- [ ] At most 3 fix rounds on dev, each logged with its dev effect.

### Task 11: freeze, then holdout look 1
**Files:** results/referee_rework_v2/frozen_setups.toml, holdout_look1.md
- [ ] Commit frozen_setups.toml (GGUF sha256, threshold, context option, DETAIL_CHECK_VERSION, prompt hash,
      commit). Then score both setups on the v2 holdout in one look.
- [ ] Report both recalls with 95% Wilson intervals, balanced accuracy, kappa, confusion matrix, minutes per 100
      pairs, referee_failed share, and the share caught by the remark rule.

### Task 12: decide and report
**Files:** results/referee_rework_v2/report.md, copy in /mnt/project-files/reports/
- [ ] Pass: pick by balanced accuracy, then speed, then licence (MiniCheck is CC BY-NC: fine for this
      non-commercial project, but say so). State "H supported".
- [ ] Null: state "H rejected", give the numbers, and put the fallbacks (agreement bar, panel, narrower rule) to Van.
- [ ] Caveats: with about 100 pairs the intervals are wide (about ±0.10 on not_supported). A referee pass means the
      referee accepted the report, not that every sentence is true.

### Task 13 (PC, only on a pass): pin the referee
- [ ] Pin the picked setup in evals/bench_v1.toml [referee] (kind, checker_format, threshold, context option,
      prompt_version, GGUF sha256). Keep frozen = false until bench Task 9 freezes it. PR for Van.

## Verification

- [ ] PR for Tasks 1-7 merged, with tests green.
- [ ] v2 holdout meets the stop criterion. Every sentence is distinct and none is in v1.
- [ ] Van's blind check is recorded (at most 3 of 20 differ, or the rule was settled).
- [ ] frozen_setups.toml was committed before look 1. The look log shows at most 2 looks.
- [ ] report.md states "H supported" or "H rejected" with the numbers.

## Deviations

Log every change after pre-registration in results/referee_rework_v2/deviations.md, and copy it to
/mnt/project-files/research/ideas/referee-calibration-v2-log.md.
