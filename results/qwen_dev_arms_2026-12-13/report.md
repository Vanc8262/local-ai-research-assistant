# Qwen3.5 9B dev arms, 2026-12-13 (after the aborted bench v1 round 1 attempt)

Why: in bench v1 round 1, Qwen's test attempt (eval-20261213-023157-f09a20) was aborted by Van at 17 of 25
questions. 10 runs had no report. Qwen's thinking used the whole max_tokens and returned an empty answer
(finish_reason "length"). Van asked for a dev-split comparison of fixes. Every arm was stopped early by Van's
choice, so the samples are tiny (1 to 3 questions). Read this as a diagnosis, not a measurement.

Setup common to all arms:
- Dev questions lora-vs-qlora, aws-pillars and kv-cache; `eval --bench evals/bench_v1.toml --candidate qwen-9b
  --split dev --mode local`.
- Qwen3.5-9B Q4_K_M with its MTP draft.
- The repo's `writer_temperature = 0.3` override switched off. Each arm used its own copy of assistant.toml
  (`A*/assistant.toml`, passed with `--config`), so the repo's assistant.toml is unchanged.

| Arm | Settings (tier local-backup) |
|---|---|
| A1 | thinking on: temp 1.0, top_p 0.95, top_k 20, min_p 0, presence_penalty 1.5, repeat_last_n 1024, max_tokens 6000 |
| A2 | thinking off (chat_template_kwargs enable_thinking false): temp 0.7, top_p 0.8, top_k 20, min_p 0, presence_penalty 1.5, max_tokens 6000 |
| A3 | A1 plus llama-server `--reasoning-budget 3000` (checked first on b12292: thinking stops at about 3,000 tokens, abruptly with no budget message, and an answer follows) |

## Results

| | A2 thinking off | A1 thinking on | A3 thinking + budget 3000 | round 1 Qwen (test, old settings) | round 1 Gemma (test) |
|---|---|---|---|---|---|
| questions finished | 3 of 3 | 1 (stopped) | 2 (stopped) | 17 (aborted) | 25 × 2 modes |
| reports | 3/3 | 1/1 | 2/2 | 7/17 | 50/50 |
| claims, unchecked | 31, 0 | 2, 1 | 20, 13 | -, 37 | -, 1 |
| decider_errors | 0 | 0 | 0 | 0 | 0 |
| "length" calls: research | 0/13 | 2/5 | 0/8 | 45/69 | 0/250 |
| "length" calls: verify | 0/33 | 2/3 | 26/33 | 76/84 | 2/1118 |
| "length" calls: repair | 0/12 | 8/9 | 78/78 | 228/228 | 2/82 |
| completion tokens (research / verify / repair) | 1,570 / 2,261 / 592 | 24,455 / 4,390 / 12,990 | 23,830 / 46,677 / 117,000 | 372,816 / 122,073 / 342,000 | 134,528 / 676,379 / 50,881 |
| prompt tokens (research / verify / repair) | 22,520 / 25,846 / 8,772 | 9,219 / 2,511 / 7,699 | 13,150 / 26,227 / 61,950 | 88,542 / 58,914 / 159,348 | 856,998 / 994,467 / 80,265 |
| median reasoning chars per call | 0 | 5,982 | 6,517 | 6,835 | 2,063 |
| minutes per question (research + verify + repair) | 1.2 (all three) | 12.3 | 23.0 | about 5 for research alone | about 3 (local) |
| dev facts (pipeline's own count) | 0.25, 0.667, 1.0 | 0.25 | 0.5, 0.5 | | |

Phases come from each run's log: research is everything before the research step, verify runs up to the
first verify step, and repair is everything after it. The verify and repair calls (citation checker and
decider) are sent with max_tokens 1500, not the tier's 6000. That is why a thinking budget of 3000 can't help
them.

## Reading

- With thinking on (A1, A3 and round 1), almost every verify and repair call dies in thinking at 1,500 tokens.
  The checker then leaves claims unchecked, and the repairs do nothing. This happened silently in round 1's
  "ok" Qwen runs too.
- A1's sampling (presence_penalty 1.5, repeat_last_n 1024) did not stop research-phase truncation on its one
  question (2 of 5 calls).
- A2 (thinking off) had no truncation anywhere, no unchecked claims, 3 of 3 reports, and ran about 10 to 20
  times faster. Its dev facts are mixed on 3 questions, so it is not a quality result.
- Not tested: a larger max_tokens for the verify/decider calls with thinking on, and the effect of the 0.3
  writer temperature on its own.
- In A2, SearXNG returned 0 sources (all 19 came from the free APIs). Check whether SearXNG was up during the
  arms.

Files: `A*/summary.*` and `A*/manifest.json` (copied from runs/), `arm_stats.py` and `arm_stats_output.txt`
(how the table was built), and `qwen-research.md` (web research on Qwen3.5 thinking, a subagent's report:
unverified points are marked there). A pass in these summaries shows the checker accepts a report, not that
every sentence is true.
