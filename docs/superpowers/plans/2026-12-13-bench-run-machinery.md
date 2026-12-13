# Bench run machinery fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make a bad model setup impossible to start blind: log the settings actually sent, make failed checks loud, give each model its own per-step settings, require a dev preflight before a test attempt, tighten retests, and give Van a referee audit sheet.

**Architecture:** Per-model profiles live on the existing tiers in `assistant.toml` as `[tiers.<name>.steps.<step>]` tables (steps `research`, `check`, `repair`, `decide`); `Gateway.ask(step=...)` resolves them, so verify, repair, the proxy and the decider stop hard-coding sampling and budgets. The steps join `tier_settings_hash`, so a profile change is a new candidate key. Preflight is a dev eval of 3 questions plus a check of its own logs, written to `results/preflight/<candidate_key>.json`.

**Tech Stack:** Python 3.11+, httpx, pytest, TOML config. Tests use `httpx.MockTransport`; no model or llama-swap is needed for any test.

**Spec:** `docs/superpowers/specs/2026-12-13-bench-run-machinery-design.md` (read section 3 before any task).

## Global Constraints

- The bench v1 freeze stays valid: do not edit `evals/bench_v1.toml`, the question files, `assistant/referee.py`'s pinned prompt or scoring, or the pass line. `PROMPT_HASH` must not change.
- Private prompts never reach a cloud tier; keep the gateway's default-deny check as it is.
- Cloud keys only from environment variables.
- Never run real models through the bench `code` suite.
- Never add a model to `vault.toml`.
- Checks: `.\.venv\Scripts\python.exe -m pytest` must pass after every task (use `--basetemp` under the scratchpad if the default temp folder raises PermissionError).
- A tier with no `steps` table must behave exactly as today for check (temperature 0.0, max_tokens 1500) and repair (0.0, 1000), so tiers nobody profiled (gemini, referee tiers) are unchanged.
- Repo style: plain-English docstrings and comments, the "why" only; match the file you are in.

## Review Focus

1. A tier with `steps` for some steps only: missing steps fall back to the tier's own temperature/max_tokens/extra_body for `research` and to the defaults above for `check`/`repair`. Test in Task 2.
2. `thinking = false` must reach every call of that step, including the decider's own request body (it does not go through `Gateway.ask`). Test in Task 3.
3. A reply cut off by the token limit with some text but no JSON is `truncated`, not `parse`. Test in Task 4.
4. The test split with an untracked preflight record and an otherwise clean tree must not be refused as "dirty", and the candidate key must equal the one in the record. Test in Task 6.
5. Adding columns to `results/bench_ledger.csv` must keep the two existing round 1 rows readable and unchanged in value. Test in Task 7.

---

### Task 1: Log the settings actually sent and the server build (fix 4)

**Files:**
- Modify: `assistant/gateway.py`, `assistant/manifest.py`
- Test: `tests/test_gateway.py`, `tests/test_manifest.py` (create the file if absent)

**Interfaces:**
- Produces: each `model` step in the run log has `sent = {"temperature": float|None, "max_tokens": int, "extra_body": dict, "step": str|None}`. `build_manifest(...)` output gains `"server": {"llama_cpp_build": str, "commands": {model_name: str}}`.

- [ ] **Step 1: Write failing tests**
  - `test_model_step_logs_sent_settings`: a local tier with `extra_body={"top_k": 20}`; `gateway.ask(..., temperature=0.0, max_tokens=1500, extra_body={"x": 1})`; the logged step's `sent == {"temperature": 0.0, "max_tokens": 1500, "extra_body": {"top_k": 20, "x": 1}, "step": None}`.
  - `test_manifest_records_server`: `build_manifest` with a `fetch_props` stub returning `{"build_info": "b12292-abc"}` and a llama-swap config text with a `qwen3.5-9b:` entry; manifest `server.llama_cpp_build == "b12292-abc"` and `server.commands["qwen3.5-9b"]` contains that entry's `cmd`. With the fetch raising, the build is `""` and no exception escapes.
- [ ] **Step 2: Run them, expect FAIL.** `.\.venv\Scripts\python.exe -m pytest tests/test_gateway.py tests/test_manifest.py -v`
- [ ] **Step 3: Implement.** In `Gateway.ask` compute the final temperature, max_tokens and merged extra_body once, pass them to the client and log them as `sent`. In `manifest.py` add `server_info(settings, fetch_props=..., config_path=Path("services/llama-swap/config.yaml")) -> dict` (props from `GET {base_url without /v1}/upstream/<model>/props`, as `bench_spec.served_model_path` already does; commands parsed from the YAML text with the yaml module already used in the repo, or plain text slicing if none is installed) and call it from `build_manifest`.
- [ ] **Step 4: Run the full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Log the settings each model call actually sent, and the llama.cpp build in the manifest"`

### Task 2: Per-step profiles on tiers (fix 3, config and gateway)

**Files:**
- Modify: `assistant/config.py`, `assistant/gateway.py`, `assistant/bench_spec.py`
- Test: `tests/test_config.py` (or the existing config test file), `tests/test_gateway.py`, `tests/test_bench_spec.py`

**Interfaces:**
- Produces:
  - `STEPS = ("research", "check", "repair", "decide")` in `assistant/config.py`.
  - `Tier.steps: dict[str, dict]` parsed from `[tiers.<name>.steps.<step>]`; allowed keys `temperature`, `max_tokens`, `extra_body`, `thinking` (bool). Unknown step or key raises `ValueError` naming the tier.
  - `Tier.for_step(step: str) -> tuple[float, int, dict]`: (temperature, max_tokens, extra_body). Merge order: tier's own values, then `STEP_DEFAULTS` (`{"check": {"temperature": 0.0, "max_tokens": 1500}, "repair": {"temperature": 0.0, "max_tokens": 1000}}`), then the tier's step table. `thinking` adds `{"chat_template_kwargs": {"enable_thinking": <bool>}}` to extra_body.
  - `Gateway.ask(..., step: str | None = None)`: with a step, unset `temperature`/`max_tokens` and the base `extra_body` come from `tier.for_step(step)`; explicit arguments still win; caller `extra_body` merges last.
  - `tier_settings_hash(tier)` includes `steps` (so profile changes are new candidate keys). Existing hashes of tiers without steps must not change: add the key only when `steps` is non-empty.

- [ ] **Step 1: Write failing tests:** `test_for_step_defaults_without_steps` (check → (0.0, 1500, tier extra_body), repair → (0.0, 1000, …), research → tier's own), `test_for_step_overrides_and_thinking` (steps.check = {temperature=0.7, max_tokens=2000, thinking=false} → (0.7, 2000, {...tier extra, "chat_template_kwargs": {"enable_thinking": False}})), `test_unknown_step_key_raises`, `test_gateway_ask_uses_step` (the client receives the step's values; an explicit `max_tokens=3000` wins), `test_settings_hash_unchanged_without_steps` (hash of a steps-less tier equals the value computed by the old formula), `test_settings_hash_changes_with_steps`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** as in Interfaces.
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Per-step profiles on tiers: thinking, sampling and token budgets per pipeline step"`

### Task 3: Callers use the profiles; remove writer_temperature (fix 3, wiring)

**Files:**
- Modify: `assistant/verify.py`, `assistant/repair.py`, `assistant/proxy.py`, `assistant/research.py`, `assistant/config.py`, `assistant/decide.py`, `assistant.toml`
- Test: `tests/test_verify.py`, `tests/test_repair.py`, `tests/test_proxy.py`, `tests/test_decide.py`

**Interfaces:**
- Consumes: `Gateway.ask(step=...)`, `Tier.for_step` (Task 2).
- Produces: verify's two model calls pass `step="check"` and no temperature/max_tokens; repair passes `step="repair"`; the proxy passes `step="research"`; `Proxy(..., local_temperature=...)`, `ResearchSettings.writer_temperature` and `[research] writer_temperature` are removed. The decider's own request body merges `tier.for_step("decide")[2]` (its extra_body) under `NO_THINKING`, keeps temperature 0.0 and `ANSWER_TOKENS`.

- [ ] **Step 1: Write failing tests:** `test_check_uses_check_step` (a tier with steps.check max_tokens 2000 → the request body has max_tokens 2000 and that temperature), `test_repair_uses_repair_step`, replace `test_writer_temperature_applies_to_local_tiers_only` with `test_proxy_uses_research_step` (a local tier with steps.research temperature 0.7 → LDR call sent at 0.7; a tier without steps → its own temperature), `test_decider_body_carries_decide_step_extra_body` (steps.decide thinking=false → the posted JSON contains `"chat_template_kwargs": {"enable_thinking": false}` and `"reasoning_effort": "none"`).
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.** Delete `verify.TEMPERATURE` and `repair.TEMPERATURE` if nothing else uses them. Update the `NO_THINKING` comment in decide.py: it was measured on LM Studio; on llama-server `reasoning_effort` is honoured from llama.cpp PR 26045 and `enable_thinking` from the template, so both are sent. Remove `writer_temperature` from `assistant.toml`.
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Check, repair, research and decider calls take their settings from the tier's profile; drop writer_temperature"`

### Task 4: Fail-loud check states, retry, abort (fix 2)

**Files:**
- Modify: `assistant/verify.py`, `assistant/evaluate.py`, `assistant/__main__.py`, `assistant/scorecard.py`
- Test: `tests/test_verify.py`, `tests/test_evaluate.py`, `tests/test_decide.py`, `tests/test_scorecard.py`

**Interfaces:**
- Produces:
  - `Check.error: str = ""`, one of `""`, `"empty"`, `"truncated"`, `"parse"`; set when the model's reply gives no verdict. `"truncated"` when `finish_reason == "length"`; else `"empty"` when the content is blank; else `"parse"`. Verdict stays `"unchecked"` (gate behaviour unchanged); `reason` starts with `check error (<kind>)`.
  - In `check_citation`, the second attempt uses `max_tokens = 2 * <step cap>` when the first was truncated (`tier.for_step("check")[1]`); the combined check gets the same one retry.
  - `Verification.summary()` gains `check_errors` (claims whose every check has an error) and `decider_calls`.
  - `evaluate.MAX_CHECK_ERROR_SHARE = 0.02`; `class EvalAborted(RuntimeError)`. After each run, `run_eval` raises `EvalAborted` when total `check_errors` across the eval so far is above `0.02 * total claims`. `cmd_eval` prints the reason and returns exit code 3; on the test split the ledger row is marked `error` (as for any exception today).
  - `summary.csv` gains `check_errors`; the summary markdown and the scorecard print the check-error share per candidate.
- [ ] **Step 1: Write failing tests:** `test_cut_off_reply_is_check_error_truncated` (first answer `finish_reason="length"`, content "", second answer a valid verdict → verdict valid and the second request's max_tokens is 3000 for a 1500 cap), `test_empty_and_parse_errors`, `test_check_errors_in_summary`, `test_eval_aborts_above_two_percent` (stub runs yielding 1 check error in 10 claims → `EvalAborted`), `test_decider_cut_off_counts_as_error` (decider reply with empty content and `finish_reason="length"` → `decision.error` non-empty and the summary's `decider_errors` counts it; if it already passes, keep it as a regression test and also assert `decider_calls` is reported so "0 errors from 0 calls" is visible), `test_scorecard_prints_check_error_share`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** as in Interfaces. Note in the summary markdown: "check errors: the checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired."
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Failed checks are loud: error kinds, one larger retry, eval aborts above 2% check errors"`

### Task 5: Model profiles for Gemma and Qwen (fix 3, values)

**Files:**
- Modify: `assistant.toml`, `bench.toml` if the sampling-match test needs it, `README.md` (the tier table or research bench section)
- Test: `tests/test_assistant.py` (the existing sampling-match test must still pass)

**Interfaces:**
- Consumes: Task 2 config format.
- Produces, exact values from the spec, section "Per-model thinking and budget notes":
  - `[tiers.local]` (Gemma 4 E4B): temperature 1.0, extra_body `{top_p = 0.95, top_k = 64}`; steps: research {thinking = true, max_tokens = 6000}; check {temperature = 1.0, thinking = true, max_tokens = 3000}; repair {temperature = 1.0, thinking = true, max_tokens = 3000}; decide {thinking = false}.
  - `[tiers.local-backup]` (Qwen3.5 9B): steps for research, check, repair all {thinking = false, temperature = 0.7, extra_body = {top_p = 0.8, top_k = 20, min_p = 0.0, presence_penalty = 1.5, repeat_last_n = 1024}}, max_tokens 6000 / 1500 / 1000; decide {thinking = false}.
- [ ] **Step 1: Write failing test** `test_candidate_profiles` loading the real `assistant.toml`: `local.for_step("check") == (1.0, 3000, {...})` with `enable_thinking` True; `local-backup.for_step("check")` has `enable_thinking` False and temperature 0.7; both `for_step("decide")` have `enable_thinking` False.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Write the values** with a one-line comment per tier pointing to the spec section. README: one short paragraph saying where profiles live and that a profile change is a new candidate key.
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Profiles for Gemma 4 E4B and Qwen3.5 9B from vendor docs and round 1 measurements"`

### Task 6: Preflight (fix 1)

**Files:**
- Create: `assistant/preflight.py`
- Modify: `assistant/__main__.py`
- Test: `tests/test_preflight.py`

**Interfaces:**
- Consumes: run logs with `sent` and `finish_reason` (Tasks 1, 4), `Tier.for_step` (Task 2), `candidate_key` (bench_spec).
- Produces:
  - `PREFLIGHT_QUESTIONS = 3`, `MAX_CAP_SHARE = 0.8`, `PREFLIGHT_DIR = "results/preflight"`.
  - `search_problems(settings, get=httpx.get) -> list[str]`: SearXNG `GET {searxng_url}/search?q=test&format=json` and Kiwix `GET {kiwix_url}` must answer 200 within 10 s; one message per failure naming the URL and "start Docker Desktop, then docker compose up -d".
  - `log_problems(run_logs: list[Path], tier: Tier) -> list[str]`: for each step (map purposes: proxy → research, verify → check, repair → repair; `decide` log steps → decide): any `finish_reason == "length"` or empty answer (count, step); p90 of `completion_tokens` above `0.8 * cap` (cap = `tier.for_step(step)[1]`, or the `sent.max_tokens` logged); any decide step with an error.
  - `run_problems(rows: list[dict], fit) -> list[str]`: any run without a report, `check_errors > 0`, a report over `fit.max_report_minutes`, `min_free_ram_mb` under `fit.min_free_ram_mb`.
  - `write_record(key: str, eval_id: str, problems: list[str], root: Path) -> Path` → `results/preflight/<key>.json` `{"candidate_key", "eval_id", "passed": not problems, "problems", "at_utc"}`.
  - `require_passed(key: str, root: Path) -> None`, raising `BenchRefused` with "no passing preflight for candidate key <key>; run eval --split dev --preflight first" when missing or not passed.
  - CLI: `eval --bench ... --candidate C --split dev --preflight` runs the first 3 dev questions (local mode only), refuses with a dirty tree (the key must name a real commit), checks search before starting, writes the record, prints problems, exits 0 when passed and 4 when not. The test split calls `require_passed(key)` right after computing the key. `results/preflight/` stays untracked until committed with the ledger after the attempt.
- [ ] **Step 1: Write failing tests:** `test_search_problems_reports_down_services`, `test_log_problems_flags_length_empty_and_p90` (fixture JSONL lines: one check call `finish_reason="length"`; research calls whose p90 is 5,000 against a 6,000 cap), `test_log_problems_clean`, `test_run_problems_check_errors_and_fit`, `test_record_roundtrip_and_require_passed`, `test_test_split_refuses_without_preflight`, `test_untracked_preflight_record_keeps_tree_clean` (Review Focus 4: the tree-clean check uses `--untracked-files=no`, so an untracked `results/preflight/<key>.json` must not count as dirty, and the key computed at test time equals the record's).
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** as in Interfaces; README research bench section gains the preflight command and the rule.
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Preflight: a dev run that must pass before a test attempt counts"`

### Task 7: Retest eligibility and ledger columns (fix 5)

**Files:**
- Modify: `assistant/ledger.py`, `assistant/__main__.py`, `results/bench_ledger.csv` (header and two existing rows gain empty columns)
- Test: `tests/test_ledger.py`

**Interfaces:**
- Produces:
  - `LEDGER_FIELDS` gains `"preflight"` (the record's repo path) and `"looked_at_test"` (`""`, `"yes"`), appended at the end. `read_ledger` fills missing columns with `""` for old files.
  - `check_attempt(ledger, version, gguf_sha256, key, retest_reason: str = "", scorecard_csv: Path | None = None)`: when this GGUF already has a test row for this version, a retest needs `retest_reason` equal to `"interval"` (allowed only when the previous attempt's row in `scorecard_csv` has `facts_ci_low <= min_facts_right <= facts_ci_high` or `errors_ci_low <= max_errors_through <= errors_ci_high`; pass line values from the spec) or starting with `"defect: "` followed by at least 10 characters. Otherwise raise `RetestLimit` explaining both options. The reason goes in the row's `note`.
  - CLI: `eval ... --split test --retest-reason "<text>"`.
- [ ] **Step 1: Write failing tests:** `test_old_ledger_rows_read_with_new_columns` (the two committed rows, values unchanged), `test_retest_needs_reason`, `test_retest_interval_rule` (CI 0.4366–0.6267 with pass line 0.75 → refused; 0.70–0.80 → allowed), `test_retest_defect_reason_recorded_in_note`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement**; rewrite `results/bench_ledger.csv` with the new header and empty values for the two existing rows; README "Test attempts are limited" paragraph gains the rule.
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Retest eligibility: a retest needs the pass line inside the last interval or a named fixed defect"`

### Task 8: Referee audit sheet and corrected numbers (fix 6)

**Files:**
- Create: `assistant/referee_audit.py`
- Modify: `assistant/__main__.py` (subcommands `referee audit sample` and `referee audit score`)
- Test: `tests/test_referee_audit.py`

**Interfaces:**
- Consumes: each run's saved referee judgements (`runs/<run_id>/referee.json`, as written by `assistant referee`; read its structure from `assistant/referee.py`) and the eval's `summary.csv`.
- Produces:
  - `sample(eval_dir: Path, n: int = 30, seed: int = 20261213) -> list[dict]`: one row per statement, weighted draw without replacement: weight 3 for statements with a digit, a date or a quoted phrase, 1 otherwise. Rows: `audit_id` (a001…), `run_id`, `statement`, `source`, `weight`, `label` (blank). Never includes the referee's verdict.
  - `write_sheet(rows, out_csv: Path) -> Path`, plus `<out>_passages.md` with each statement's cited passages from the stored sources.
  - `score(labelled_csv: Path, eval_dir: Path) -> dict`: joins labels (`supported` / `not_supported`) to the referee's verdicts; returns `n`, `sensitivity` (referee not_supported among human not_supported), `specificity` (referee supported among human supported), `raw_errors_through`, `rg_errors_through` (Rogan-Gladen `(p + spec − 1) / (sens + spec − 1)`, clipped to [0, 1], with `rg_clipped: bool`), `ppi_errors_through` (raw share over all statements plus the mean of (human not_supported − referee not_supported) on the audit). Weight each audited row by 1/weight in both the rates and the PPI term. Facts right stays raw in v1; its correction is part of bench v2.
  - CLI writes the sheet to `results/referee_audit/<candidate>_<eval_id>.csv` and prints the score as a short table with the caveat line.
- [ ] **Step 1: Write failing tests:** `test_sample_hides_verdicts_and_overweights_numbers` (fixture with 10 numeric and 90 plain statements, n=30 → numeric share clearly above 10%, no verdict column), `test_sample_is_deterministic`, `test_score_rogan_gladen_and_ppi` (hand-computed small fixture), `test_score_clips_negative_rg`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Full suite, expect PASS.**
- [ ] **Step 5: Commit** `git commit -m "Referee audit: a blind labelling sheet per candidate and corrected errors-through beside the raw number"`

### Task 9 (controller, no subagent): Bench v2 design and dev measurements

- [ ] Write `docs/superpowers/specs/2026-12-13-bench-v2-design.md` from spec fix 7 (design only, not frozen).
- [ ] On the PC with llama-swap and Docker running: preflight `gemma-e4b` and `qwen-9b` on dev; read per-step p90 and max; if a cap breaks the budget rule (cap ≥ 2 × measured p99; p90 ≤ 80% of cap), adjust the profile, rerun, and record the measured tables in the spec's per-model section.
- [ ] Final full test suite, push, one PR. No test-split run: Van approves any retest.
