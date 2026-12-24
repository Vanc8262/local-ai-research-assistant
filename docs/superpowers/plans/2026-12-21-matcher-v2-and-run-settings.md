# Matcher v2, repair check, seed and MTP logging — implementation plan

Requested by Van (2026-12-21), step 1 of the external bench review follow-ups. Branch
`claude/project-thread-v8zbdw` from main `307cd4b`. PR #45 is separate and is not touched.

## Findings that shape this plan (read before any task)

- `assistant/evaluate.py:fact_pattern(term)` is the v1 matcher: `(?<!\w)<re.escape(term)>s?(?!\w)`,
  case-insensitive. `re.escape` IS applied to every term. It has three users:
  1. `Question.facts_found` (Stage 2 eval `facts` / `facts_before` columns, matched on the report body);
  2. `assistant/referee.py:446` — the bench's **facts_right** score: a group counts when any term matches
     any statement the referee judged "supported";
  3. `tests/test_bench_questions.py:59` — the leak check that no expected term appears in the question text.
- Bench v1 is frozen (`evals/bench_v1.toml`, rule 2: a scoring change creates bench v2; v1 scores are not
  compared with v2). So v1 scoring must stay byte-identical. Matcher v2 is opt-in by version.
- 98 expect groups in `evals/bench_test_questions.toml`; 18 have a single spelling (dev files: 13 of 20).
- Repair (item b): checked on the raw retest files. Repair acts only on claims the **verify** step
  failed; it makes a model call when verify flags a claim (e.g. Gemma retest python-mro_local_1: one
  `repair` model call, one removal) and none when verify flags nothing (apple-mlx_local_1). Gemma retest
  local: 15 of 25 runs had nothing for repair to do, which is why the median is 1 s. The "4.5% flagged"
  is the **referee's** not_supported share, measured after repair by a different checker (MiniCheck);
  repair never sees it by design. Not a defect: no code change, only a pinning test (Task 4).

## Global Constraints

- Never change `fact_pattern`'s behaviour, `evals/bench_v1.toml`, any `evals/*questions*.toml`, the
  ledger (`assistant/ledger.py` data or `results/**/ledger*`), or any existing file under `results/`.
- `MATCHER_VERSION_DEFAULT = 1`. Matcher v2 is used only when a caller passes `matcher_version=2`
  (or a bench spec sets `matcher_version = 2`). A bench toml without the key means version 1.
- No model, bench, eval, llama-swap or network call in tests or in any task. Tests use fakes.
- Python 3.11+ stdlib only for new code (no new dependencies).
- Run the touched test files while working; the final task runs the whole suite
  (`python -m pytest -q`, about 2 minutes).
- Commit messages end with:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_01QwnMDfY3ZC1kLCBwihKz9x`
- Code style: match the repo (short docstrings that say why, no type-stub churn, 120-char lines).

## Task 1: Matcher v2 module and version plumbing

Create `assistant/matcher.py`:

- `MATCHER_VERSIONS = (1, 2)`, `MATCHER_VERSION_DEFAULT = 1`.
- `normalize(text) -> str` (v2 only): `unicodedata.normalize("NFKC", text).casefold()`; then
  thousands separators removed between digit groups (`11,434` / `11 434` / `11\u202f434` / `11_434`
  → `11434`, only when the group after the separator is exactly 3 digits); then every dash or
  underscore character (`-`, `_`, U+2010–U+2015, U+2212) replaced by a space; then number words
  `two`…`twenty` (two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
  sixteen seventeen eighteen nineteen twenty) replaced by digits as whole words (`one` is NOT mapped:
  it is usually a pronoun); then runs of whitespace collapsed to one space and stripped.
- `word_forms(word) -> set[str]` for one normalized word: the word itself; plural forms `+s`, `+es`,
  `y`→`ies` (consonant before y), and the reverse (strip `s`, `es`, `ies`→`y`); an irregular table both
  ways: index/indices/indexes, matrix/matrices, vertex/vertices, analysis/analyses, criterion/criteria,
  child/children, mouse/mice, datum/data, hypothesis/hypotheses, axis/axes. Words shorter than 3 chars
  or containing a digit get only themselves.
- `verb_forms(word) -> set[str]`: small lemma fallback: `+ed`, `+d` (word ends in e), `+ing`,
  e-drop `+ing` (cache→caching), and the reverse (strip `ed`/`d`/`ing`, restoring a dropped `e`).
  Words shorter than 4 chars or containing a digit get only themselves.
- `match(term, text, version) -> Match | None` where `Match` is a frozen dataclass
  `(term: str, kind: str, snippet: str)`; `kind` is one of `"exact"` (the v1 pattern matches),
  `"normalized"` (v2 normalization alone), `"plural"`, `"number_word"`, `"lemma"`. Order: exact first,
  then normalized (term and text both normalized, whole words, the v1 optional `s` kept), then plural
  (each word of the term may take any `word_forms`), then lemma (each word may take
  `word_forms | verb_forms`). `number_word` is reported instead of `normalized` when the match exists
  only because a number word was mapped. Version 1 returns only `"exact"` matches, using
  `evaluate.fact_pattern` itself, so v1 can never drift. `snippet` is up to 60 chars of the ORIGINAL
  text around the match when it can be located, else of the normalized text.
  Whole-word boundaries on normalized text: `(?<![\w])` / `(?![\w])`. Every term and form passes
  through `re.escape`.
- `group_hit(group, texts, version) -> Match | None`: first match over the group's terms in order, over
  each text.

Plumbing:
- `assistant/evaluate.py`: `Question.facts_found(report, exact=True, matcher_version=1)`; with
  version 2 it uses `matcher.group_hit` on the body. Summary rows gain a `matcher_version` column
  (append to `FIELDS` at the end) holding the version used (1 unless set). `run_eval` gets an optional
  `matcher_version: int = 1` passed through.
- `assistant/bench_spec.py`: optional `matcher_version` (int, default 1, must be in `MATCHER_VERSIONS`,
  else `ValueError`) read from the top level of the bench toml.
- `assistant/referee.py` (around line 446): the facts_right count uses `matcher.group_hit(group,
  supported_raw, version)`; the version comes from a new keyword argument `matcher_version: int = 1`
  on the function, which its callers pass from the bench spec when they have one. The summary gains
  `"matcher_version"`, and the referee CSV columns list (line ~473) appends `matcher_version` at the end.
- `tests/test_bench_questions.py` stays as is (v1 leak check). v2 leaks are listed by Task 2's audit.

Tests (new `tests/test_matcher.py`, plus additions to existing files):
- v1 parity: for every term in all `evals/*questions*.toml` files and a set of sample texts, `match(...,
  1)` agrees with `fact_pattern(term).search(text)`.
- Each normalization rule has a positive case and a negative case: `"Event-loop"` matches `event loop`;
  `"11,434"` matches `11434`; `"1,23"` stays (not a thousands group); NFKC `ﬁ`→`fi`; casefold `ß`;
  `"six pillars"` ↔ `"6 pillars"`; `"one"` is not mapped; `context_precision` matches
  `context precision`; `"indices"` matches `index`; `"queries"` matches `query`; `"yielded control"`
  matches `yield control` with kind `lemma`; `"caching"` matches `cache` (lemma); `"C3"` does not
  match `"C30"`; a term with regex characters (`"super()"`, `"__mro__"`, `"Q4_K_M"`) is escaped.
- Kinds are reported as specified; version 1 never returns a non-exact kind.
- `bench_spec` default 1, explicit 2, invalid 3 → `ValueError`; `evals/bench_v1.toml` loads as 1.
- referee summary carries `matcher_version` and facts_right is unchanged under v1 for the existing
  referee tests.

## Task 2: Re-score tool, per-fact diff and single-spelling audit

Add `assistant/matcher_rescore.py` and a CLI subcommand `python -m assistant matcher rescore <eval dir>...
--out <dir>` and `python -m assistant matcher audit --out <file>` (wire into `assistant/__main__.py`'s
argparse like the other subcommands).

`rescore` (no model calls; reads files only):
- For each eval dir: read `manifest.json` (candidate from `bench.candidate` if present, else
  `default_tier`), and each run folder `<question>_<mode>_<run>/` having `referee.json` and `report.md`.
- Questions come from the repo's `evals/*questions*.toml` by id (all files merged; unknown id → the row
  is skipped and counted in the summary).
- For each expect group write one CSV row to `<out>/per_fact.csv` with columns:
  `eval, candidate, question, mode, run, group_index, terms, referee_v1, referee_v2, referee_v2_kind,
  referee_v2_term, referee_v2_snippet, body_v1, body_v2, body_v2_kind, matcher_version_old,
  matcher_version_new, new_match`
  where `referee_*` match against the raw text of the referee.json statements whose verdict is
  "supported" (the facts_right rule), `body_*` against `report_body(report.md)` (the Stage 2 rule),
  `matcher_version_old = 1`, `matcher_version_new = 2`, and `new_match` is `true` when v2 hits and v1
  doesn't on either rule. `terms` is the group joined with ` | `.
- `<out>/new_matches.csv`: only the `new_match` rows, with an empty `van_verdict` column last, for Van
  to adjudicate (accept/reject).
- `<out>/summary.md`: per eval and mode, facts_right mean over questions under v1 and v2 (referee rule)
  and the body rule, the number of new matches by kind, and a line saying v1 ledger scores are not
  changed and v2 numbers are not comparable with v1 under the bench rules. Recomputed v1 facts_right
  per run must equal the `facts_right` in that run's referee.json; the summary reports how many runs
  agree and lists any that don't.
- Optional `--trace <facts_trace_groups.csv>`: when given, join its `category` column (key eval,
  question, mode, group) onto per_fact.csv as `trace_category_v1`.

`audit` writes a markdown table of every expect group with exactly one spelling across all
`evals/*questions*.toml` files: file, question id, the term, which v2 rules can widen it (normalized /
plural / lemma / number), and a column of proposed extra spellings left empty for the controller to fill.
It also lists any v2 leak (a term matching the question text under v2).

Tests: a tmp eval dir fixture with two runs (one where a dash/plural variant only matches under v2, one
with no change) checks every CSV column, `new_match`, the v1 equality check, unknown-question
skipping, and the audit's single-spelling count on a small toml fixture. CLI wiring test via the same
helper the other CLI tests use.

## Task 3: Seed on every candidate call, resolved args and MTP proof in the log and manifest

- `assistant/config.py`: a new optional top-level `[run]` table with `seed` (int). `Settings.seed: int |
  None`, None when the table or key is absent (then no seed is sent, as before). Set it in
  `assistant.toml` as `[run]` / `seed = 20261221` with a comment: one fixed seed for every local call so reruns are comparable;
  llama.cpp results still vary with batch/slot state, so equal seeds do not promise equal output.
- `assistant/gateway.py` `ask`: for a local tier, `seed = sent extra_body.get("seed", settings.seed)`;
  pass `seed=` to `ChatClient.chat` and remove it from extra_body before sending so it is sent once;
  `sent["seed"]` holds the value sent (None for cloud tiers, which get no seed). The step log keeps
  `sent` (now including `seed`) as the resolved per-call args.
- `assistant/client.py`: `ChatResult` gains `draft_n: int | None = None` and
  `draft_n_accepted: int | None = None`, read from the `timings` object llama-server puts on a streamed
  chunk (`timings.draft_n`, `timings.draft_n_accepted`); absent → None. `ChatResult.timing()` (or the
  gateway step log) includes both.
- `assistant/manifest.py`:
  - `call_summary(run_logs: list[Path]) -> dict`: from the run logs' `model` steps, grouped by
    `"<tier>/<step>"`: `calls`, the distinct resolved `sent` dicts (temperature, max_tokens, extra_body,
    seed) each with its count, `draft_n` sum, `draft_n_accepted` sum, and `acceptance` (accepted/draft_n
    rounded to 3, None when draft_n is 0 or None).
  - `server_draft_lines(base_url, fetch_logs=None) -> list[str]`: best effort GET of llama-swap's
    `<root>/logs` (root = base_url without `/v1`), returning up to 20 lines matching
    `(?i)draft|speculative|mtp`; any error → `[]`.
  - `server_info` adds `"draft_lines"` for the probed tier (using an injectable fetch).
- `assistant/evaluate.py` `run_eval`: after the last run (before return, also when it aborts via
  `EvalAborted`, in a `finally`), add `manifest["calls"] = call_summary(<the run logs of rows with a
  run_id>)` and `manifest["server"]["draft_lines"]` refreshed, and rewrite manifest.json. Also record
  `manifest["seed"] = settings.seed`.
- Tests: gateway sends `seed` to local tiers and not to cloud tiers; a tier `extra_body.seed` wins and is
  sent once; `sent.seed` logged; client parses `timings` draft fields from a streamed fake response and
  leaves None without them; `call_summary` on a fixture log; `server_draft_lines` with a fake fetch and
  with a raising fetch; `run_eval` with the existing fakes writes `calls`, `seed` and `draft_lines`
  into manifest.json, including when the eval aborts. Existing tests that compare exact request bodies
  must be updated only to add the seed field.

## Task 4: Pin repair's behaviour (no fix)

Add tests to `tests/test_repair.py` (using its existing fakes) proving: (1) when verify fails no claim,
`repair_run` makes no model call with `step="repair"` and changes nothing; (2) when verify fails one
claim, at least one repair-step model call is made and the change is recorded in repair.json; (3) a
report whose repair made no change has `changes == []`, so nothing counts it as a repair. If any of
these fails on current code, stop and report it (that would be a defect, contradicting the plan's
finding) instead of changing repair.py.

## Task 5: Run the re-score and the audit, write the findings note

Controller task (no code): run Task 2's tools on the three raw evals (Gemma round 1
`eval-20261212-223816-5d9520`, Gemma retest `eval-20261213-162847-f7a825`, Qwen retest
`eval-20261213-204818-4d7bb5`, from branch `claude/project-thread-lgyybh`
`results/retest_diagnosis_raw/`) with `--trace` from branch `claude/project-thread-kdb8w6`
`results/retest_diagnosis/facts_trace_groups.csv`; commit outputs to `results/matcher_v2_rescore/`
and the audit to `results/matcher_v2_rescore/single_spelling_audit.md`; fill in proposed spellings;
write `results/matcher_v2_rescore/README.md` with the findings (including the repair finding and that
v1 ledger scores are unchanged). Then the whole test suite.
