# Search Gap Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A local search router that returns explainer pages first, a Tavily fallback for thin searches of public questions, and runs that fail loud when search is dead.

**Architecture:** The router (assistant/sources.py) classifies each query, picks sources by kind, splits Kiwix into Wikipedia and the other books, and merges with per-source caps. web_pages.search_pages adds Tavily hits when the merged result is thin. research.py adds one seed search of the question's keywords; evaluate.py counts searches per run and stops a dead eval; preflight runs real queries.

**Tech Stack:** Python 3.11+, httpx, pytest (with httpx.MockTransport fakes, as the existing tests use).

**Spec:** docs/superpowers/specs/2026-12-14-search-gap-fix-design.md (approved by Van 2026-12-14).

## Global Constraints

- No change to the writer, WRITER_RULES, checker, repair, referee, scoring, or `evals/bench_v1.toml`.
- Private questions never reach Tavily: the key reaches search_pages only for public questions (research.py's existing rule); offline mode never asks Tavily or any live source.
- Slots per search: 8 (`[research] web_pages = 8` in assistant.toml).
- Per-source caps, as `[search.caps]` in assistant.toml: `kiwix_wikipedia = 3`, `kiwix = 2`, `stackexchange = 2`, `searxng = 3`, `openalex = 1`, `arxiv = 1`, `hf_papers = 1`, `github = 1`, `hackernews = 1`; `[search] per_source = 2` stays the cap for any source not named.
- Thin rule: fewer than `thin_explainers = 3` hits from explainer sources (kiwix_wikipedia, kiwix, stackexchange, searxng) or fewer than `thin_total = 5` hits in all; both in `[search]`. A thin search of a public question asks Tavily for 5 results, appended after the router's hits, engine "tavily", layer "cloud".
- SearXNG gets the query's top 5 keywords (`keywords(query, 5)` joined by spaces), not the full text. Its 4 s spacing stays.
- Dead-search abort: after at least 10 searches in an eval, stop with EvalAborted when more than half of them returned no hits at all (after the fallback if on). Constants `MIN_SEARCHES_FOR_ABORT = 10`, `MAX_EMPTY_SEARCH_SHARE = 0.5` in evaluate.py beside MAX_CHECK_ERROR_SHARE.
- Preflight queries, exactly: "python method resolution order", "semantic versioning major minor patch", "softmax temperature sampling" (explanatory; each needs ≥1 kiwix_wikipedia hit and ≥1 stackexchange hit) and "attention is all you need transformer paper" (needs ≥1 openalex or arxiv hit). SearXNG empty → a warning line, not a problem. Fallback on and TAVILY_API_KEY unset → a problem.
- `--tavily-fallback` is a dev-only bench flag: refused (BenchRefused) on `--split test` and with `--preflight`, like the diagnostic modes of PR #45.
- Tests: pytest, no network, no model. Run with `.venv/bin/python -m pytest` (Linux) or `.\.venv\Scripts\python.exe -m pytest` (Windows). Full suite passes at the end of every task.
- Commit messages end with:
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01QwnMDhL4YV29enfpf6t3pb

## Review Focus

- A query that matches both paper and tool words (e.g. "QLoRA library for fine-tuning"): gets explainer sources, one paper index and GitHub, never three paper indexes. Test in Task 1.
- kiwix-serve down or serving no Wikipedia ZIM: the router still answers from the other layers and the search is judged thin, not an error. Test in Task 1 and Task 3.
- Tavily erroring or rate-limited during a fallback: the router's hits are returned unchanged and the search is logged as fallback attempted, failed. Test in Task 3.
- A replayed (snapshot) run: counts of searches, fallbacks and empty searches come out the same as when recorded. Test in Task 3.
- An offline-mode run with a TAVILY key in the environment: no Tavily call, no live source. Test in Task 3.

---

### Task 1: Query kinds, source choice, Kiwix split, caps

**Files:**
- Modify: `assistant/sources.py`, `assistant/config.py` (SearchSettings), `assistant.toml`
- Test: `tests/test_sources.py`

**Interfaces:**
- Produces: `query_kinds(query: str) -> set[str]` (subset of {"paper", "tool", "news"}; empty = explanatory only); `pick_live(query, allowed) -> list[str]` (new rules below); `merge(lists: list[tuple[str, list[dict]]], k: int, caps: dict[str, int], default_cap: int = 2, explainer_first: bool = True) -> list[dict]` where each list is (source name, hits); `EXPLAINERS = ("kiwix_wikipedia", "kiwix", "stackexchange", "searxng")`; `Router(..., caps: dict[str, int] = {}, ...)`; hits from the Kiwix Wikipedia search carry engine "kiwix:<book>" as today and a new key `"source": "kiwix_wikipedia"`; every hit gets `"source"` = the router source name that produced it. `SearchSettings.caps: dict[str, int]`, `thin_explainers: int = 3`, `thin_total: int = 5`.

- [ ] **Step 1: Write the failing tests**
  - `test_query_kinds`: "How does Python decide which parent class to search first…" → set(); "What did the 'Lost in the Middle' study find…" → {"paper"}; "How does Ollama package and serve models…" → {"tool"}; "What are the main new features in the latest stable Python release?" → {"tool", "news"}.
  - `test_pick_live_by_kind`: explanatory → ["stackexchange"]; paper → ["stackexchange", "openalex"] (+ "hf_papers" when the query names a model or method token per `_technical`); tool → ["stackexchange", "github"]; news adds "hackernews"; paper+tool → stackexchange, openalex, github (never arxiv and openalex together; arxiv only when openalex is not in `allowed`). Replace the old pick_live assertions at tests/test_sources.py:58-65 with these.
  - `test_router_asks_wikipedia_separately`: with a MockTransport kiwix-serve, the router makes one search with only the wikipedia book and one with the other books; hits are tagged source "kiwix_wikipedia" and "kiwix".
  - `test_merge_caps_and_explainers_first`: lists with 5 hits each from kiwix_wikipedia, openalex, github, searxng, k=8 → at most 3 wikipedia, 1 openalex, 1 github, 3 searxng; at equal rank the explainer hits come before openalex and github.
  - `test_searxng_gets_keywords`: the SearXNG request's `q` equals `" ".join(keywords(query, 5))`.
  - `test_router_survives_kiwix_down`: kiwix answers 500 → hits from the other sources, status row outcome "error: …" for kiwix, no exception.
- [ ] **Step 2: Run them; expect FAIL** — `.venv/bin/python -m pytest tests/test_sources.py -q`
- [ ] **Step 3: Implement** in sources.py: narrow ACADEMIC to paper words (paper(s), study, studies, benchmark(s), arxiv, survey, preprint, "et al", proceedings, and a quoted title); a TOOL pattern from the existing CODE words minus generic ones ("code", "coding", "function", "error", "syntax") plus library, package, repo, cli, install, release, version; build `jobs()` from `pick_live` plus kiwix_wikipedia, kiwix and searxng; pass `caps` into `merge`. Config: parse `[search.caps]` into `SearchSettings.caps`, add `thin_explainers`, `thin_total`; assistant.toml gets the caps table, the two thin numbers and `web_pages = 8`. Bump CACHE_VERSION.
- [ ] **Step 4: Run tests; expect PASS**, then the full suite.
- [ ] **Step 5: Commit** "Router: query kinds, Wikipedia first, per-source caps, short SearXNG queries"

### Task 2: Retry once on rate limits

**Files:**
- Modify: `assistant/sources.py`
- Test: `tests/test_sources.py`

**Interfaces:**
- Consumes: Task 1's Router.
- Produces: `_get_with_retry(client, url, *, params, headers=None, gate: RateGate, default_wait_s: float) -> httpx.Response`, used by openalex and arxiv.

- [ ] **Step 1: Failing tests** — `test_openalex_retries_once_on_429`: first response 429 with `Retry-After: 1`, second 200 with one work → one hit, two requests, the sleep called with 1 (patch `time.sleep`). `test_arxiv_retries_once_on_429` with default wait 3.0. `test_second_429_is_an_error`: two 429s → the source's status outcome starts "error:" and the router still returns the other sources' hits.
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement** `_get_with_retry`: on 429 wait `Retry-After` seconds (capped at 10) or `default_wait_s`, retry once, then `raise_for_status()`.
- [ ] **Step 4: Run; expect PASS**, full suite.
- [ ] **Step 5: Commit** "Router: retry OpenAlex and arXiv once on 429"

### Task 3: Thin rule, Tavily fallback, seed search, per-run counts

**Files:**
- Modify: `assistant/web_pages.py`, `assistant/research.py`, `assistant/evaluate.py`
- Test: `tests/test_web_pages.py`, `tests/test_research.py`, `tests/test_evaluate.py`, `tests/test_snapshot.py`

**Interfaces:**
- Consumes: Task 1's `EXPLAINERS`, hit key `"source"`, `SearchSettings.thin_explainers/thin_total`.
- Produces: `is_thin(hits: list[dict], explainers: int, total: int) -> bool` in web_pages.py; `search_pages(..., thin: tuple[int, int] | None = None, status: list | None = None)`: when the router is used, a key is given, not offline, and `is_thin(...)`, Tavily is asked for 5 and its hits appended (deduplicated by URL); a status row `{"source": "tavily", "outcome": "ok"|"empty"|"error: …", "hits": n, "reason": "thin"}` is added. The old "router returned nothing" fallback becomes a case of this rule. Summary rows gain `searches`, `fallback_searches`, `empty_searches` (ints), counted from the run log's search steps (a fallback search = one whose sources list has a tavily row; empty = hits 0).
- research.py: page_search, on its first call in a run, also searches `" ".join(keywords(question, 6))` through the same (snapshot-wrapped) function and appends hits not already present by URL; it logs as its own search step.

- [ ] **Step 1: Failing tests**
  - `test_is_thin`: 2 explainer + 6 others → thin; 3 explainer + 1 other → thin (total 4 < 5); 3 explainer + 2 others → not thin.
  - `test_thin_search_asks_tavily_for_public`: router fake returns 1 wikipedia + 2 github hits, key "k" → Tavily called with max_results 5; result ends with the Tavily hits (layer "cloud"); status has the tavily row with reason "thin".
  - `test_full_search_skips_tavily`: router returns 3 explainers + 2 others → no Tavily request.
  - `test_no_key_or_offline_never_asks_tavily`: key "" → no call; offline=True with key → no call and no live request.
  - `test_tavily_error_keeps_router_hits`: Tavily 500 → router hits unchanged, status outcome starts "error:".
  - `test_seed_search_runs_once` (test_research.py): with a fake page_search transport, two LDR searches in one run → three search steps logged, the first extra one's query is the question's keywords.
  - `test_summary_counts_searches` (test_evaluate.py): a run log with 4 search steps, one with a tavily row and one with hits 0 → row has searches 4, fallback_searches 1, empty_searches 1.
  - `test_replay_keeps_counts` (test_snapshot.py): record a run with one fallback search, replay it → the same three counts.
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement** as in Interfaces. research.py passes `thin=(settings.search.thin_explainers, settings.search.thin_total)` and the existing public-only fallback key.
- [ ] **Step 4: Run; expect PASS**, full suite.
- [ ] **Step 5: Commit** "Search: Tavily fallback for thin searches of public questions, seed search, per-run search counts"

### Task 4: Fail loud — real-query preflight and dead-search abort

**Files:**
- Modify: `assistant/preflight.py`, `assistant/evaluate.py`, `assistant/__main__.py` (where `_bench_eval` calls `search_problems`)
- Test: `tests/test_preflight.py`, `tests/test_evaluate.py`

**Interfaces:**
- Consumes: Task 1's Router and hit `"source"` key; Task 3's summary counts.
- Produces: `PREFLIGHT_QUERIES` (the four queries in Global Constraints); `search_problems(settings, router=None, environ=os.environ) -> tuple[list[str], list[str]]` returning (problems, warnings); `_abort_on_dead_search(rows: list[dict]) -> None` in evaluate.py raising EvalAborted, called after each run beside `_abort_on_check_errors`.

- [ ] **Step 1: Failing tests**
  - `test_preflight_passes_with_real_hits`: fake router gives wikipedia and stackexchange hits for the three explanatory queries and an openalex hit for the paper query → ([], []).
  - `test_preflight_fails_without_wikipedia`: no kiwix_wikipedia hits for "softmax temperature sampling" → a problem naming the query and "Kiwix Wikipedia".
  - `test_preflight_warns_on_empty_searxng`: SearXNG returns no hits → a warning, no problem.
  - `test_preflight_needs_tavily_key_when_fallback_on`: tavily_fallback True, TAVILY_API_KEY unset → a problem.
  - `test_dead_search_abort`: rows totalling 10 searches with 6 empty → EvalAborted; 10 with 5 empty → no abort; 9 with 9 empty → no abort (below the minimum).
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement.** The HTTP 200 checks stay first; the query checks run only when both answer. `_bench_eval` prints warnings and treats problems as before.
- [ ] **Step 4: Run; expect PASS**, full suite.
- [ ] **Step 5: Commit** "Fail loud: preflight runs real queries; an eval stops when most searches come back empty"

### Task 5: Dev-only fallback flag, replay notes, docs

**Files:**
- Modify: `assistant/__main__.py`, `assistant/manifest.py` (or wherever the bench manifest dict is built), `assistant/scorecard.py`, `README.md`
- Test: `tests/test_ledger.py` (bench CLI fixture), `tests/test_scorecard.py`

**Interfaces:**
- Consumes: Task 3's fallback in search_pages (driven by `settings.research.tavily_fallback`).
- Produces: `--tavily-fallback` on `eval`; bench manifest key `"search": {"tavily_fallback": bool, "snapshot": "record"|"replay"|None}`; scorecard Flags cell gains "fallback on" and "replayed" when those hold.

- [ ] **Step 1: Failing tests**
  - `test_tavily_fallback_flag_dev_only`: `--split dev --tavily-fallback` → settings.research.tavily_fallback True during the run and manifest search.tavily_fallback True; `--split test --tavily-fallback` and `--preflight --tavily-fallback` → BenchRefused naming the flag as dev-only.
  - `test_scorecard_flags_fallback_and_replay`: a manifest with search.tavily_fallback True and snapshot "replay" → the card's Flags cell contains "fallback on" and "replayed".
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement.** README: a short "Search" subsection: the router's kinds and caps, the thin rule and fallback (public questions only), the preflight queries, the dead-search stop, and the two-step same-sources comparison:
  `python -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev --record-search runs/search-dev` then `... --candidate gemma-e4b --split dev --replay-search runs/search-dev`.
  Plus the two dev arms: R = plain dev run; RF = add `--tavily-fallback`.
- [ ] **Step 4: Run; expect PASS**, full suite.
- [ ] **Step 5: Commit** "Bench: dev-only --tavily-fallback, manifest and scorecard show fallback and replay; README search section"

---

Not in this plan (per the spec's Scope): the dev runs on the PC (R and RF, Qwen, 25 public dev questions), the bench v2 spec Van chose (after the dev results), and the source-gap study (future improvement).
