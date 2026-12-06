---
title: "Can a fixed test setup let MiniCheck or the Qwen chat referee meet the bench v1 minimums on fresh pairs?"
type: design
created: 2026-12-06
updated: 2026-12-06
tags: [research-bench, referee, calibration, minicheck]
status: approved
author: mixed
---

# Referee calibration v2: fix the test setup, retest on fresh pairs

## Why

The v1 rework (plan `referee-calibration-rework-plan.md`) was run as pre-registered and **H was rejected** on holdout look 1 (2026-12-06): MiniCheck 0.857 / 0.885, Qwen3.5 9B control 0.917 / 0.846 (one pair short), Guardian 0.798 / 0.673. The review of every misjudged pair (`reports/Referee failures review.md`; `results/referee_rework/failure_review.md`, bb6cf38) found that most misses come from the test setup, not the models:

1. Sentences that remark on other sources: 13 pairs, all not_supported. Grounding checkers can't judge them.
2. The chat prompt contradicts the middle rule ("the passages state the sentence") and never mentions source remarks.
3. The referee sees the bare sentence, while the labeller saw the question and title ("It functions as...").
4. Benchmark tables arrive as one long line of `|` cells.
5. Detail check v3 bugs: punctuation inside quotes, superscripts (O(n²) read as "n2"), plurals of quoted phrases.
6. The control's quote check fails right verdicts whose quote was lightly reworded.
7. 210 pairs hold only 163 distinct sentences, and some identical sentences sit in both halves.
8. Quoted-phrase labels are inconsistent, and the label check was 15 pairs, not blind.

The v1 holdout has now been read for errors, so it can't be used to test fixes. v2 fixes the setup using the 210 old pairs, then tests once on new pairs.

## Research question and hypothesis (to pre-register in the plan)

With the setup fixes below frozen using only the 210 v1 pairs, does MiniCheck-7B + rules, or Qwen3.5 9B + rule prompt + rules, reach supported recall >= 0.90 **and** not_supported recall >= 0.85 on a new holdout of distinct, unseen sentences?

Minimums unchanged. Granite Guardian is dropped: it was clearly below both minimums, and its intervals lie wholly under them.

## Setup fixes (all tuned on the 210 v1 pairs, now all dev)

- **F1 Source-remark rule (code, before the referee):** a sentence that comments on what sources say ("one source states", "other sources", "the source suggests", "consensus") is marked not_supported with reason "remark about sources". It is applied the same way for every referee, and a pattern list is frozen in code with tests. On the 210 v1 pairs it catches 13 pairs, all labelled not_supported.
- **F2 Detail check v4:** strip punctuation at the edges of quoted phrases, map superscript digits (n² -> n^2 or n2 on both sides), and accept the plural or singular of a quoted phrase.
- **F3 Context for the checker:** the claim goes to MiniCheck with the question as a lead-in ("Question: ... Claim: ..."), or with the question placed at the top of the document. Pick one on dev. The chat referee also gets the question.
- **F4 Tables:** in the referee passages, a markdown table keeps one row per line and repeats the header row in each passage window that cuts a table.
- **F5 Chat prompt v3:** states the middle rule in plain words (main point backed, the specific-detail list, source remarks not_supported, wording doesn't count). Same sampling as the v1 control.
- **F6 Quote check:** a quote counts as found when it matches the passages after whitespace and punctuation normalisation, or when at least 80% of its words appear in order in one passage. Otherwise the verdict stands but is flagged, not failed.
- **F7 Quoted-phrase reading (labels):** strict with normalisation. A quoted phrase must appear in the source, allowing case, punctuation and singular/plural. Under this reading x021, x058 and p072 stay supported (found after F2), and x040 stays not_supported. Relabel any v1 pair that disagrees, and log each one.

Dev procedure: the threshold rule from v1 stays the same. At most 3 rounds of fixes on dev. Each round is logged with its dev effect.

## New holdout

- About 100 new pairs, at least 50 labelled not_supported, every sentence distinct and absent from the 163 v1 sentences. The counts treat one pair per sentence.
- Source: the unused pool of dev-question eval runs. If it can't give 100 distinct new sentences, run new research-pipeline runs on the dev questions on the PC (never the 25 bench test questions).
- **Labels:** Claude labels all of them under the rule and F7. Van then labels a seeded 20 **blind**, before seeing Claude's labels or evidence. If more than 3 of 20 differ, stop and settle the rule with Van before any run.
- One look scores both setups, with a maximum of 2 looks under the v1 look-2 rule.

## Pass and pick

The pass rule is the same as v1: both minimums as point estimates on the new holdout. If both setups pass, pick by balanced accuracy, then speed (MiniCheck is about 100x faster), then licence. **MiniCheck is CC BY-NC.** Using it in a personal, non-commercial portfolio project is fine, but note it in the report. If neither passes, H is rejected and the v1 fallbacks (agreement bar, panel, narrower rule) go back to Van.

Report 95% Wilson intervals and kappa. With about 100 pairs, the not_supported interval is roughly ±0.10, so the report must say that a pass near the minimums is uncertain.

## Feasibility

- Code (cloud, subagent-driven per Van's rule): F1, F2, F4, F5, F6 and the context option for F3, with tests. About one PR.
- PC: a dev rerun of 210 pairs (MiniCheck about 4 min, control about 6.5 h), new pair sampling, plus about 1 h of PC time for Van's blind 20. The holdout look takes about 3 h, mostly the control.

## Scope boundaries

Not in scope: new checker models, referee panels, changing the minimums, or re-scoring the v1 holdout. The bench test questions are not used.

## Next step

After Van approves this design, write `referee-calibration-v2-plan.md` with the frozen hypothesis and tasks for pre-registration.
