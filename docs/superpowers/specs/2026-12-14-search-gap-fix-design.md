# Search gap fix: a better local router with Tavily as fallback

Status: APPROVED by Van (2026-12-14 21:27 UTC), with option (a): fallback on the test split via bench v2. Thread "Close the bench facts gap".
Evidence: the diagnosis doc (https://claude.ai/artifact/4fbqE4tefTV2yHAMCtC3K8) and the 2x2 dev run
`results/facts_gap_2x2/` (eval-20261214-105103-9093a8).

## Why

The bench's facts gap is search. On the 25 public dev questions Qwen gets 69.7% of facts right with the
local router and 91.3% with Tavily; the writer barely matters (Gemini with the router: 70.3%). On the test
split about a quarter of the expected facts never reach the writer. The router fails for three reasons:

1. SearXNG's general engines are blocked from this PC (DuckDuckGo CAPTCHA, Google CSE and Brave 429,
   Wikidata 403, Wikipedia 400 on long queries), so it came back empty on 71-84% of searches.
2. The sources that do answer are the wrong kind for explanatory questions: GitHub repo search and paper
   indexes filled half the slots (GitHub 121, OpenAlex 97 of 437 kept sources), Wikipedia 51.
3. Six slots per search, at most two per source, ranked by position, so whatever answers first wins.

Van chose (2026-12-14) to do both: fix the router, and call Tavily only when the router comes back thin,
then measure both on dev before any test attempt.

## Goals

- Local search that reaches the facts an explainer page holds: Wikipedia, documentation, Stack Exchange
  answers, with papers and repos only where the question is about a paper or a tool.
- Tavily as a fallback for public questions only, used per search when the router's answer is thin, with
  every use logged and counted.
- Runs that fail loud when search is broken instead of scoring a model on empty sources.
- Candidates compared on the same sources.

## Non-goals

- No change to the writer, WRITER_RULES, checker, repair, referee or scoring. The 2x2 showed the writer
  keeps 95% of the facts it gets once sources are good.
- No new paid service, and no new engine needing a card. No scraping of engines that block us.
- No browsing agent (that is the separate web-browsing-agent plan).

## Anti-goals

- A private question's search reaching Tavily, or any live service its rules forbid. The private-input rule
  (Van, 2026-11-14: model-written queries from private input use only Kiwix and the codex) stays.
- Tavily quietly becoming the main search: if it answers most searches, the local path has failed and the
  numbers must say so.
- Tuning the router on the test questions. All tuning is on the dev split.

## Approaches considered

- A. Fix the router only. Fully local, but the blocked engines leave a hole that may stay below 75%.
- B. Tavily for all public searches. Measured 91% on dev, simplest, but gives up the local path.
- C. Fix the router, Tavily only when a search comes back thin (public questions). Chosen by Van: keeps
  local first, and the fallback covers what the blocked engines leave out.

## Design

### 1. What each search asks (assistant/sources.py)

- Query kinds, from the query text: explanatory by default; paper when it names papers, studies,
  benchmarks, arXiv or a paper's name; tool when it names a tool, library, package, repo, CLI or release.
  The current ACADEMIC regex matches words like "model", "learning" and "LLM", which sent most ML
  questions to three paper indexes; it is narrowed to paper words.
- Sources per kind:
  - explanatory: Kiwix Wikipedia, Kiwix other books (DevDocs, Stack Exchange copies), Stack Exchange live,
    SearXNG.
  - paper: those plus one paper index (OpenAlex, arXiv fallback), plus Hugging Face papers when the query
    names a model or method.
  - tool: those plus GitHub.
  - Hacker News only for news words (latest, release, announced), as today.
- Kiwix: Wikipedia is asked on its own, so it is not outranked by Stack Overflow's 107 GB of questions;
  the other books are one second search. Both use the query's keywords, as today.
- SearXNG gets a short keyword query (the top 5 keywords) instead of the full question, since Wikipedia's
  engine rejects long queries and mwmbl matches short ones better.

### 2. How results are merged

- 8 slots per search instead of 6.
- Per-source caps: Kiwix Wikipedia 3, Kiwix other 2, Stack Exchange 2, SearXNG 3, paper index 1,
  GitHub 1, Hacker News 1.
- Order: reciprocal rank as today, but explanatory sources (Wikipedia, docs, Stack Exchange, SearXNG)
  come before paper and repo sources on ties, for explanatory questions.
- The original question's keywords are searched once at the start of the run as well as LDR's own
  queries, so LDR's drift toward narrow follow-ups can't lose the basic pages. (Builder call: research.py's
  page_search, on its first call in a run, also searches the question's keywords and appends those hits,
  deduplicated by URL. It goes through the same recorded/replayed function and counts as one more search.)
- `[research] web_pages` (the k handed to the router) becomes 8. The caps above go in `[search]` as a
  `caps` table; `per_source = 2` stays the cap for any source not named. SearXNG's 4 s spacing stays.

### 3. Rate limits

- OpenAlex and arXiv: on 429, wait and retry once (OpenAlex honours Retry-After; arXiv 3 s). A free
  OPENALEX_API_KEY from the environment is already supported and is recommended to Van.
- Cache: empty answers stay uncached (unchanged).

### 4. Tavily fallback (public questions only)

- After the merge, a search is thin when it has fewer than 3 hits from the explanatory sources
  (Wikipedia, other Kiwix books, Stack Exchange, SearXNG) or fewer than 5 hits in all.
- A thin search of a public question asks Tavily for 5 results and adds them after the router's hits,
  layer "cloud", engine "tavily". Private questions never do (unchanged gate: research.py passes a key
  only for public questions; offline mode never).
- The fallback sits inside the searched function that recording wraps, so a recording holds what the
  search returned, Tavily hits included, and a replay reproduces it. Counts come from the hits' layers, so
  they are right on replay too.
- Logged per search (fallback yes/no and why), and summed per run in summary.csv as `fallback_searches`
  and `searches`, so every scorecard row shows the share of searches that needed Tavily.
- Config: `[research] tavily_fallback = true` already exists; the thin rule's two numbers go in
  `[search]` (`thin_explainers = 3`, `thin_total = 5`).

### 5. Fail loud

- Preflight runs 3 fixed explanatory queries ("python method resolution order", "semantic versioning
  major minor patch", "softmax temperature sampling") and 1 paper query ("attention is all you need
  transformer paper") through the router. It requires Kiwix Wikipedia hits and Stack Exchange hits on the
  explanatory queries and a paper-index hit on the paper query. SearXNG empty is a warning, not a failure (it is blocked, and nothing should depend
  on it). With the fallback on, a missing TAVILY_API_KEY fails the preflight.
- During an eval, after 10 searches, the run stops (EvalAborted) when more than half of all searches in the
  eval came back with no hits at all from any layer, after the fallback if it is on. Both numbers are
  constants beside the check-error limit. (A router-only run still has Kiwix answering, so this catches a
  dead search stack, not a thin one.)

### 6. Same sources for every candidate

- A bench comparison records the searches on the first candidate's eval and replays them for the others
  (`--record-search` / `--replay-search` exist; the bench gets a documented two-step command). Optional on
  dev; the scorecard notes whether an eval replayed.

## Measuring it (dev split only)

Qwen, 25 public dev questions, 1 run each, two arms:

- R: fixed router, Tavily off.
- RF: fixed router, Tavily fallback on.

Arm selection: bench v1's spec has the fallback off, so R is the plain dev run. RF needs a dev-only
`--tavily-fallback` flag, refused on the test split and in preflight, the same way the 2x2 modes are.

Compared with the 2x2 baseline (router 69.7%, Tavily 91.3%). Reported: facts right with CIs, errors
through, share of facts not in any source, share of searches that used the fallback, sources per layer.
Target for RF: at least 85% facts right on dev with Tavily answering under half of the searches. R is
reported, not gated. If RF misses 85%, one tuning round on dev (the thin numbers and the caps) is allowed,
then the results go to Van whatever they show. About 1.5 to 2 hours on the PC, under 150 Tavily credits.

## Bench rules

Router changes are pipeline changes: allowed under bench v1, they give new candidate keys. The fallback is
different: `evals/bench_v1.toml` is frozen with `tavily_fallback = false`, and the test split runs the
spec as written. Using the fallback on the test split therefore needs a spec change, which the rules allow
only as a new bench version. See the open question below.

## Test split: bench v2 (Van chose (a), 2026-12-14)

Should the test split use the fallback? Van chose (a).

- (a) Bench v2: v1 plus `tavily_fallback = true` and the thin rule, same questions, referee and scoring;
  each candidate starts with 3 fresh attempts and v1 scores stay as they are, not compared with v2.
- (b) Stay on v1: the last test attempts use the fixed router only; the fallback is used outside the bench.

My recommendation: (a). The bench should measure the search the assistant will really use, and (b) spends
the last v1 attempts on a setup that has never cleared 75% even on dev.

## Scope

This plan covers the router, the fallback, fail-loud checks, replay docs and the dev measurement. A bench
v2 spec, if Van picks (a), is one small follow-up task after the dev results, not part of this build.

## Future improvement (Van, 2026-12-14, not in this build)

A source-gap study: compare model + local search with model + Tavily, question by question, to find which
expected facts the local material misses and which sources Tavily found them in (site, page type, whether an
offline copy of it could exist: a ZIM, a docs set, a codex document). The output is a ranked list of
missing source kinds, to decide what to add to Kiwix or the codex. It can start from the 2x2 run files
(results/facts_gap_2x2/) and the per-fact trace script (results/retest_diagnosis/facts_trace.py), and be
repeated on the fixed router's dev runs.

## Left to the builder

Exact regex word lists, retry timings, test fixtures, and where the per-run counts sit in the code.
