# Research bench v2: frozen

Frozen on 2026-12-25 with Van's yes, on top of git commit eb02681. This is version 2 of the spec in `evals/bench_v2.toml`. The checks and dev runs below ran on commit e79bb89.

## What is frozen

- Referee: the same as v1 (tier `referee-minicheck`, threshold 0.219902, GGUF sha256 `807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1`), with the sentence rules of scoring 2.
  - Prompt version 3, prompt hash `0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7`.
  - Detail check 5, remark rule 2, splitter 2.
- Measured error rates under scoring 2, on the 140 pairs of referee calibration v3: it accepts 0.929 of the supported statements (79 of 85) and rejects only 0.600 of the unsupported ones (33 of 55).
- Candidates: `gemma-e4b` (tier `local`) and `qwen-9b` (tier `local-backup`).
- Search: SearXNG with the Tavily fallback; reports have a gaps section.
- Fit limits: at least 2048 MB free RAM, a report in at most 60 minutes, at most 10% of runs without a report, context 32768.
- Pass line: facts right at least 0.75, errors through at most 0.10.
- Questions: 25 dev and 50 test (`evals/bench_test_questions.toml`, `evals/bench_v2_test_questions.toml`), 1 run each.
- Pins: llama.cpp build `b12292-af6b5243d`, seed 20261221, the three model commands and a hash of each question file.

## Checks before the freeze

| Check | Result | File |
|---|---|---|
| v1 unchanged | PASS: 150 of 150 runs (1621 stored sentences) reproduced, v1 scorecard identical | `results/bench_v2_checks/v1-same.md` |
| Labelled pairs | PASS: 6 of 16 false alarms cleared, no unsupported pair newly accepted | `results/bench_v2_checks/pairs.md` |
| Unrelated source added | PASS: 3 of 57 bad pairs flipped to accepted (at most 3 allowed) | `results/bench_v2_checks/distractor.md` |
| Labels and gaps, v1 reports | 8 labels and 4 gaps listed from 75 reports | `results/bench_v2_checks/kinds.md` |
| Labels and gaps, v2 dev reports | 0 labels and 94 gaps listed from 50 reports | `results/bench_v2_checks/kinds-dev.md` |
| Qwen's stored Tavily dev run re-scored | PASS: facts right 84.7% | `results/bench_v2_checks/rescore-dev.md` |

The new dev runs (`results/bench_v2_dev_scorecard.md`):

| Candidate | Fit | Facts right | Errors through | Topped up by Tavily | Failed Tavily calls |
|---|---|---|---|---|---|
| qwen-9b | pass | 94.0% | 0.9% | 66 of 125 searches | 0 |
| gemma-e4b | pass | 80.0% | 1.3% | 68 of 125 searches | 0 |

Every report finished. The scorecard marks fit `gpu?`: the GPU offload was not recorded. Dev scores don't count toward the pass line.

## The referee minimum was not met

Calibration asked for not-supported recall of at least 0.85. The measured rate is 0.600, so that minimum is NOT met, as in v1. Van chose this referee for v1 with its measured rates printed on every scorecard, and the v2 design Van approved keeps it. All candidates face the same referee.

## Gap lines with an extra remark

About 25 of the 94 dev gap lines (22 Qwen, 3 Gemma) also carry an extra remark after a word such as "beyond", "other than", "outside of" or "unless", and nothing judges it. Van chose on 2026-12-25 to keep the rule. If every one of those remarks were an error, errors through on dev would be at most 4.1% for Qwen and 2.1% for Gemma.

## Rules from here

Any change to the referee, the scoring, the pass line or the questions means a new bench version, and scores of different versions are not compared. Each candidate gets one test-split run per bench version, plus at most 2 retests after a miss.

Round 1 needs its own yes from Van.

A referee pass means the referee accepted the report, not that every sentence is true.
