# Research bench: run machinery fixes and per-model profiles — design

Written 2026-12-13, after bench v1 round 1 and the Qwen dev arms. Van approved all seven fixes of the
design review on 2026-12-13 ("I approve and want to implement each of the above fixes"). This document
records what the review found, what each fix changes, and which part of the bench each fix touches.
It sits beside the bench design (`2026-11-15-research-bench-design.md`), which still holds for
everything not named here.

Sources: the design review (`research/reports/Referee and bench design review.md` in the project files),
the Qwen failure breakdown and empty-answer research (same folder), `results/qwen_dev_arms_2026-12-13/report.md`,
and the round 1 run logs on the PC. A referee pass means the referee accepted a report, not that every
sentence is true.

## 1. What the review found

Bench v1's process is sound: a frozen spec, a dev/test split, a capped retest ledger, a pinned referee with
its error rates printed, and bootstrap intervals over questions. Two parts are below standard.

**The referee's weak side.** MiniCheck-7B catches 0.600 of unsupported sentences (33 of 55, 95% CI
0.47–0.72) against a common minimum of 0.80. About 4 in 10 unsupported sentences pass. The threshold
0.219902 was tuned on pairs that included an already-read holdout, so a new threshold needs a fresh test
set. Fixing this changes every score, so it belongs in bench v2 (fix 7).

**The run machinery, which caused the repeated failures.** Four gaps came back under new names in seven
rounds (calibration v1, the v5/v6 chat prompts, round 1, the Qwen arms):

1. *Budgets sized for Gemma, applied to every model.* Writer 6,000, check 1,500 and repair 1,000 tokens were
   set while Gemma (about 600 tokens per answer) was the only local model. Qwen thinking needs several times
   more. Round 1 Qwen: 45 of 69 writer calls and 304 of 312 check calls were cut off.
2. *Settings chosen for one model and applied to all.* The proxy forces `writer_temperature = 0.3` on every
   local LDR call (`assistant.toml`, `assistant/proxy.py`). Check and repair calls hard-code temperature 0
   and their own `max_tokens` (`assistant/verify.py`, `assistant/repair.py`), and the gateway lets those
   override the tier, so a tier's sampling never reaches them. Only the tier's `extra_body` gets through.
   Thinking is never switched per step.
3. *Silent failure.* An empty or cut-off check reply is parsed as "unchecked", repair skips unchecked
   claims, and nothing outside the client reads `finish_reason`. Qwen's round 1 "ok" reports were mostly
   unrepaired drafts. The decider's error counter stayed 0 even when its calls failed.
4. *No cheap run before an expensive one.* The only check before a test attempt is that llama-swap serves
   the right file.

None of the settings actually sent are logged, so none of these mismatches could be seen in the run log.

Two smaller departures from the bench design: errors through counts "unclear" verdicts in its denominator
(design 6.5 said they would be reported, not counted), and the question files' hashes are in each eval's
manifest but not in the spec. Both are left as they are for v1 and fixed in v2.

## 2. New findings from 2026-12-13

**Search ran without SearXNG and Kiwix in round 1 and in the Qwen arms.** Docker Desktop was not running
on the PC, so the SearXNG and Kiwix containers were down. Every round 1 Gemma run and every Qwen arm got
all its sources from the free public APIs (Gemma round 1: 202 of 202 sources from free APIs, SearXNG 0,
offline 0). Nothing warned. The spec says `search = "searxng"`, which the router still satisfied with its
API layer, so the runs are valid under the spec, but every candidate must face the same search layers in a
round. The preflight (fix 1) checks that SearXNG and Kiwix answer before an attempt.

**Gemma thought in round 1.** Its logs show reasoning text on every call (median 2,000–3,500 characters).
Measured completion tokens, round 1, 50 runs, thinking on:

| Step | calls | cut off | p50 | p90 | max | cap |
|---|---|---|---|---|---|---|
| research (LDR via proxy) | 125 | 0 | 931 | 1,291 | 1,807 | 6,000 |
| check (verify) | 1,188 | 3 | 573 | 851 | 1,500 | 1,500 |
| repair | 12 | 1 | 761 | 942 | 1,000 | 1,000 |

Gemma's check and repair caps were already tight: repair's p90 is 94% of its cap.

**Qwen with thinking off fits every cap with room.** A2 (3 dev questions): research max 436 tokens, check
max 117, repair max 45, nothing cut off, 0 unchecked claims, 1.2 minutes per question. With thinking on,
every check call hit 1,500 (A1, A3, round 1) with about 6,500 reasoning characters, so its real need is
above 1,500 and unknown.

## 3. The seven fixes and what each touches

"v1" means the change leaves the referee, pass line, questions, splits, run count and scoring formula alone,
so v1 scores stay comparable. Any pipeline code change produces a new pipeline commit, and the candidate key
(GGUF hash, pipeline commit, tier settings) already changes with it, so it is a new candidate under the
ledger rules. The bench v1 freeze (`43ed08d`) stays valid. Round 1's ledger rows stay as they are.

| # | Fix | Touches | Version |
|---|---|---|---|
| 1 | Preflight before a test attempt | New tooling; ledger column | v1, tooling only |
| 2 | Fail-loud check states, abort above 2%, decider error counter | verify, repair, evaluate, scorecard | v1 reporting and abort; the repair retry is a pipeline change (new candidate) |
| 3 | Per-model profiles | assistant.toml tiers, proxy, gateway, verify, repair, decide, llama-swap config | pipeline change (new candidate keys) |
| 4 | Log effective per-call settings and the server build | gateway log, manifest, candidate key | v1 |
| 5 | Retest eligibility rule | ledger, eval refusal | v1 (only tightens) |
| 6 | Hand-labelled referee audit per candidate | new `referee audit` commands, scorecard extra columns | v1, reporting only; the gate stays on raw numbers |
| 7 | Bench v2 package | this design and a v2 design doc only | v2, not frozen |

### Fix 1. Preflight (dev only, costs no attempt)

`assistant eval --preflight --candidate X` runs the full pipeline on 2–3 dev questions with the exact
candidate setup (profile, GGUF, pipeline commit) and fails if:

- any writer, check, repair or decider call ends with `finish_reason = "length"` or empty content;
- any step's p90 completion tokens is above 80% of that step's cap;
- the check-error share (fix 2) is above 0;
- SearXNG or Kiwix does not answer, or llama-swap serves a different file;
- a fit limit is breached (free RAM, minutes per report).

The result is written to `results/preflight/<candidate_key>.json`; it stays untracked until after the test attempt
(committing it first would change HEAD and the key), then is committed with the ledger. A test-split eval refuses
a candidate key without a passing preflight record for that same key. Preflight uses research dev questions
only and never runs the bench `code` suite.

### Fix 2. Fail-loud check states

- Verify reads `finish_reason`. A failed check becomes `check_error_empty`, `check_error_truncated`,
  `check_error_transport` (the gateway returned an error) or `check_error_parse`, separate from "unchecked: source could not be read".
- A check cut off by its limit is asked once more with double the step's cap before it counts as an error
  (pipeline change). Repair's re-check goes through the same code, so it gets the same retry.
- The decider counts a call as an error when it returns no letter, an empty reply or a cut-off reply. Today
  the counter stays 0 when every decider call is cut off.
- The summary and scorecard print the check-error share per run and per candidate.
- An eval aborts with a non-zero exit and no gate verdict when check errors pass 2% of claims (checked after each run once at least 100 claims are in, and always after
  the last run), as Inspect
  does with `fail_on_error`. A test attempt that aborts is recorded as `error` in the ledger.

### Fix 3. Per-model profiles

One profile per model is the single place its settings live. Each profile sets, per step (research, check,
repair, decider): thinking on or off, sampling (every field explicit, since llama.cpp defaults differ from
vendor defaults), `max_tokens`; plus context size and any server flags. The proxy's global
`writer_temperature` and the hard-coded temperature 0, 1,500 and 1,000 in verify and repair are removed;
callers ask the profile. A profile hash joins the candidate key.

Written policy (Artificial Analysis's rule): reasoning models run at their vendor's recommended sampling;
temperature 0 only for non-reasoning calls such as the one-letter decider and the referee. Budget rule: a
step's cap is at least twice its measured p99 on dev, and the preflight fails when p90 passes 80% of it.

Profiles live on the tiers in `assistant.toml` as `[tiers.<name>.steps.<step>]` tables. Round 1 stays
reproducible from its own pipeline commit (`43ed08d`); no legacy profile is kept.

#### Per-model thinking and budget notes

**Gemma 4 E4B QAT** (tier `local`, the default).
- Thinking: switched by the chat template's `enable_thinking`; on, the template adds a `<|think|>` system
  turn and the model writes a thought channel before the answer
  ([Unsloth Gemma 4 guide](https://unsloth.ai/docs/models/gemma-4)). On llama-server it is set with
  `--chat-template-kwargs` or per request in `chat_template_kwargs`. Our round 1 logs show it was on.
  Whether thinking off fully removes the thought block on E4B is not documented; measure it in the preflight.
- Sampling: Google's defaults, temperature 1.0, top_p 0.95, top_k 64 (relayed by Unsloth); no separate
  thinking and non-thinking presets. Context up to 128K.
- History: keep only final answers in multi-turn history, never earlier thoughts (Unsloth guide).
- Budgets from round 1 (thinking on): research p90 1,291 / max 1,807; check p90 851 / max 1,500 (3 cut);
  repair p90 942 / max 1,000 (1 cut). Proposed profile `gemma-e4b`: thinking on, vendor sampling on every
  step, research 6,000, check 3,000, repair 3,000; confirm on dev.

**Qwen3.5 9B Q4_K_M** (tier `local-backup`).
- Thinking: on by default; off with `chat_template_kwargs = {enable_thinking = false}`; the `/think` and
  `/nothink` soft switches are not supported ([Qwen3.5-9B card](https://huggingface.co/Qwen/Qwen3.5-9B)).
  On llama-server b12292, `enable_thinking = false` gives 0 reasoning characters (S1 bench 2026-12-05, A2).
- Vendor presets (model card): thinking general 1.0 / 0.95 / top_k 20 / min_p 0 / presence 1.5; thinking
  precise 0.6 / 0.95 / 20 / 0 / presence 0; non-thinking general 0.7 / 0.8 / 20 / 0 / presence 1.5. Do not
  use greedy decoding ("endless repetitions"). presence_penalty in llama.cpp only looks at `repeat_last_n`
  tokens (default 64), so the profile sets the window too.
- Budget: the card recommends 32,768 output tokens and at least 128K context "to preserve thinking
  capabilities". Neither fits the 12 GB GPU with 32K context and long source passages.
- Measured: thinking on, every check call hit 1,500 and writer calls sat at 4,000–6,000; thinking off
  (A2), research max 436, check max 117, repair max 45.
- Proposed profile `qwen-9b`: thinking off on every step, non-thinking general preset, repeat_last_n 1024,
  research 6,000, check 1,500, repair 1,000. A thinking-on profile is a dev experiment only: its check step
  would need 8,000 tokens or more and has no measured need yet.

**Dev preflight measurements, 2026-12-13** (commit 593673c, first 3 dev questions, one run each, SearXNG
and Kiwix up; completion tokens per call; both preflights passed with 0 cut-off replies and 0 check errors):

| Candidate | Step | Calls | p50 | p90 | Max | Cap | Cap after |
|---|---|---|---|---|---|---|---|
| gemma-e4b (thinking on) | research | 14 | 990 | 1,532 | 1,766 | 6,000 | 6,000 |
| gemma-e4b | check | 73 | 476 | 815 | 1,812 | 3,000 | 4,000 |
| gemma-e4b | repair | 0 | - | - | - | 3,000 | 3,000 |
| qwen-9b (thinking off) | research | 14 | 75 | 422 | 1,205 | 6,000 | 6,000 |
| qwen-9b | check | 72 | 71 | 106 | 221 | 1,500 | 1,500 |
| qwen-9b | repair | 6 | 47 | 55 | 55 | 1,000 | 1,000 |

- Budget rule: a cap is at least 2x the dev p99 (with under 100 calls, the max). Gemma's check max of 1,812
  needs 3,624, so its check cap goes to 4,000. Every other cap already holds. Gemma needed no repair on
  these questions, so its repair cap stays at 3,000 from the round 1 numbers (round 1 hit its 1,000 cap once).
- Gemma's thinking was on in every call (reasoning p50 3,739 characters for research, 1,761 for check).
  Qwen's thinking was off (0 reasoning characters).
- Sources by layer: Gemma offline 3, free APIs 17, SearXNG 4; Qwen offline 6, free APIs 20, SearXNG 3.
- Qwen's lowest free RAM was 2,065 MB against the 2,048 MB fit limit: close enough that a test run may
  fail fit on RAM alone.
- The first real preflight runs found two defects that tests had missed, both fixed before these numbers:
  the SearXNG address was read from the wrong settings object, and a search hit with no host
  ("http:///go/v1/...") crashed the claim check.
- The cap change makes a new candidate key, and so does any later commit, so both preflights run again at
  the commit a test attempt uses.

**The decider** (runs on the candidate's own model).
- A one-letter answer read from logprobs: temperature 0, 8 tokens (32 for the greedy fallback), thinking
  must be off. It sends `reasoning_effort: "none"`, which llama.cpp honours since PR
  [#26045](https://github.com/ggml-org/llama.cpp/pull/26045) (merged 2026-07-24); whether b12292 includes it
  is unverified. The profile sends `chat_template_kwargs = {enable_thinking = false}` as well, and the
  preflight checks that decider calls come back with a letter and logprobs.

**Bespoke-MiniCheck-7B** (the pinned referee, unchanged in v1).
- A grounding classifier: one document and one sentence in, supported or not out, with a raw probability
  ([model card](https://huggingface.co/bespokelabs/Bespoke-MiniCheck-7B)). No thinking mode. Documents
  under 32K tokens need no chunking. Our setup: 2 output tokens, temperature 0, P(supported) from logprobs,
  threshold 0.219902. Frozen by the v1 spec; any change is v2.

**Gemini 2.5 Flash** (hybrid reference row only, not ranked). Keeps its tier settings; it is not a
candidate and gets no profile work.

### Fix 4. Log effective settings

The gateway logs the temperature, max_tokens and extra_body actually sent on each model call, after every
override. The eval manifest records the llama.cpp build (`/props` or `--version`), the llama-swap command
line for each served model, and the resolved profile with its hash.

### Fix 5. Retest eligibility

A retest is allowed only when (a) the pass line lies inside the previous attempt's 95% interval, or (b) the
ledger note names a defect that was fixed and logged. The ledger gains a `looked_at_test` column for
attempts whose test-split details were read beyond the scorecard. Gemma's round 1 interval (43.7–62.7%
facts right) does not contain 75%, so Gemma qualifies for a retest only under (b), for example the move to
its vendor-preset profile.

### Fix 6. Referee audit per candidate

`assistant referee audit sample` draws 20–40 of a candidate's own bench statements, weighted toward
numbers, dates and near-quotes, into a blind labelling sheet (statement, cited passages, no verdict) for Van.
`referee audit score` compares Van's labels with the referee's verdicts and prints Rogan-Gladen- and
PPI-corrected facts right and errors through beside the raw numbers, with the audit size. The v1 gate stays
on raw numbers.

### Fix 7. Bench v2 (design only, not frozen)

A separate design doc (`2026-12-13-bench-v2-design.md`): retune the MiniCheck threshold or add an abstain
band on dev, aiming at not_supported recall of at least 0.80, then measure once on a fresh, larger
not_supported test set; optionally a second checker under "both must say supported"; gate on corrected
numbers or on the upper bound of errors through; pre-register how unchecked, check-error and "unclear"
verdicts count; pin question hashes and the server build in the spec; two runs per question.

## 4. Order of work

Plan: `docs/superpowers/plans/2026-12-13-bench-run-machinery.md`.

1. This document, the bench design note, the README and project memory (one commit, no code).
2. Fix 4 (logging) and fix 2 (fail-loud states): the signals the preflight reads.
3. Fix 3 (profiles), with the per-model dev measurements.
4. Fix 1 (preflight), fix 5 (eligibility).
5. Fix 6 (audit tooling), fix 7 (v2 design doc).
6. One PR. Van approves before any Qwen or Gemma retest.

## 5. Constraints (unchanged)

$0 a month, everything on the PC. Private prompts never reach a cloud tier. Only Van picks models for
`vault.toml`; a bench result never adds one. The bench `code` suite runs model-written code without a
sandbox and stays out of all of this.
