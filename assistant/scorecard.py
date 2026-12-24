"""The research bench scorecard (spec sections 6.4 to 6.9): fit, quality, ranking, and the pass line.

One card per bench eval: the candidate's fit failures (assistant/fit.py), and its quality from the
referee (referee.csv) and the pipeline (summary.csv):

- facts right: the share of the question's expected facts found in referee-supported statements,
  averaged over runs, then over questions. A run that ended without a report scores 0, so failing
  can't raise the score.
- errors through: pooled over all final statements, the not_supported statements of all the card's
  reports over all their statements (spec 6.5). A run without a report has none, and counts under
  the fit check instead. Per question (for the paired comparison) it is pooled over that question's runs.
- referee failed: the share of the card's statements the referee could not judge (a final "unclear"
  from a failed judgement); a card above [referee] max_referee_failed is refused.
- minutes: research + verify + repair. With several runs of a question, its runs are averaged.

Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided in turn: A
beats B on facts when the paired bootstrap interval (by question, 95%) of A - B lies wholly above 0;
when it holds 0 (or fewer than MIN_SHARED questions pair up) they are tied on facts, and errors
through decides the same way (lower wins); when both are tied, the lower median minutes per report
wins. Those pairwise results need not be transitive (A > B > C > A happens), so a sort by them
would depend on the input order. The rank is therefore the Copeland score, pairwise wins minus
losses. Among equal scores the head-to-head result decides first (wins minus losses against the
others with that score, so of two cards the winner of their pair ranks higher), then facts right,
median minutes and candidate key; a cycle is named on the scorecard as ranks that the bench can't
separate. Only local-mode rows are candidates; a hybrid row (Gemini writes, the candidate checks) is
shown as a reference, not ranked.

The scorecard refuses to mix bench versions or splits, refuses a run the referee hasn't fully
judged or judged with another prompt or referee file, and an eval whose question files changed
after it ran. On the test split it also refuses an eval whose tree wasn't clean, that breaks one of
the spec's [pins], that has no referee.csv, or whose attempt isn't in the committed ledger at HEAD; the caller then marks each
attempt passed or missed, so the result is written only for an attempt that can no longer be quietly
undone. An attempt the ledger already holds as "error" stays "error", and its card shows
"error (scored passed|missed)".

Under scoring 2 the referee's `statements` already leave out labels and gaps and its `not_supported`
already holds uncited, broken_only and rejected, so errors through pools the same way. Such a card
also carries the referee's counts per outcome, the split of the expected facts and facts right per
question file (outcome_section), and prints the referee's measured rates, not the calibration report.
When a card's hand audit has been scored (AUDIT_DIR), errors through is also shown corrected by it.
"""
from __future__ import annotations

import csv
import json
import os
import random
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path

from .bench_spec import (REFEREE_CAVEAT, BenchSpec, PassLine, normal_hash, pin_problems,
                         pinned_question_hashes, question_file_problems)
from .evaluate import MODES, load_questions
from .referee import PROMPT_HASH, describe, setup_hash
from .fit import _number, fit_failures, report_seconds
from .ledger import committed_eval_ids
from .manifest import REPO_ROOT

BOOTSTRAP_N = 10000
SEED = 20261115
LOCAL = "local"
VARIANCE_PROBE = "variance_probe"   # manifest bench.run_class of a dev rerun that never passes or misses
MIN_SHARED = 10   # paired questions a measure needs before it can separate two candidates
# scoring 2: the referee.csv columns a card counts, then summary.csv's
V2_COLUMNS = ("supported", "supported_together", "not_supported", "uncited", "broken_only", "unclear", "labels",
              "gaps", "skipped", "broken_citations", "broken_statements", "facts_total", "facts_accepted",
              "facts_in_sources", "facts_absent")
SEARCH_COLUMNS = ("searches", "fallback_searches", "tavily_failed")
# a card's counts: `rejected` is referee.csv's not_supported without uncited and broken_only; no_claims: reports
# with only gap lines or labels
COUNT_KEYS = (*("rejected" if key == "not_supported" else key for key in V2_COLUMNS), *SEARCH_COLUMNS,
              "no_report", "no_claims")
AUDIT_DIR = "results/bench_v2_audit"   # <eval_id>.json: `referee audit score --strata`
AUDIT_NUMBERS = ("raw", "corrected", "ci_low", "ci_high", "n", "unclear")
RAW_DECIDES = "The raw number decides the pass."


class ScorecardRefused(Exception):
    """These evals can't go on one scorecard; the message says why."""


@dataclass
class Card:
    candidate: str
    candidate_key: str
    eval_id: str
    bench_version: int
    fit: list[str]
    facts_right: float | None
    facts_ci: tuple[float, float] | None
    errors_through: float | None
    errors_ci: tuple[float, float] | None
    median_minutes: float | None
    per_question: dict[str, dict]
    flags: list[str]
    passes: bool
    split: str = ""
    mode: str = LOCAL
    gguf_sha256: str = ""
    gguf_file: str = ""
    ledger_status: str = ""   # the test attempt's status before the scorecard; "error" stays error
    referee_failed_share: float | None = None   # statements the referee could not judge, of all statements
    check_error_share: float | None = None   # claims the checker gave no verdict on, of all claims checked
    run_class: str = "bench"   # "bench" or VARIANCE_PROBE
    # scoring 2 only. counts: COUNT_KEYS summed over the card's runs; facts_total also holds the facts of
    # runs without a report
    counts: dict[str, int] = field(default_factory=dict)
    halves: dict[str, float] = field(default_factory=dict)   # question file name -> facts right
    runs: int = 0              # scoring 2 only: the runs behind the counts
    audit: dict | None = None  # scoring 2 only: the scored hand audit, when there is one
    writer_note: str = ""      # scoring 2 only: a cloud reference that the local model wrote or helped with


@dataclass
class Pairwise:
    """One pair's decision. facts/errors: (mean a - b, low, high), or None when nothing pairs up;
    the *_n counts are the questions both cards scored on that measure."""
    a: Card
    b: Card
    facts: tuple[float, float, float] | None
    facts_n: int
    errors: tuple[float, float, float] | None
    errors_n: int
    winner: Card | None
    decided_by: str   # "facts right", "errors through", "minutes" or "tie"


# --- reading an eval ---------------------------------------------------------------------------

def _read_csv(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _manifest(eval_dir: Path) -> dict:
    path = Path(eval_dir) / "manifest.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _referee_rows(eval_dir: Path) -> dict[str, dict] | None:
    path = Path(eval_dir) / "referee.csv"
    return {r["run_id"]: r for r in _read_csv(path)} if path.is_file() else None


def eval_rows(eval_dir: Path, mode: str = LOCAL) -> list[dict]:
    """summary.csv rows of one mode. In local mode, a (question, run) the manifest planned but
    summary.csv lacks (an eval that stopped early) is added as a failed run, outcome "missing", so
    an eval cut short can't score on the questions it happened to finish."""
    rows = [r for r in _read_csv(Path(eval_dir) / "summary.csv") if r.get("mode") == mode]
    if mode != LOCAL:
        return rows
    manifest = _manifest(eval_dir)
    have = {(r["question"], str(r.get("run") or 1)) for r in rows}
    for question in manifest.get("questions", []):
        for run in range(1, int(manifest.get("runs") or 1) + 1):
            if (question, str(run)) not in have:
                rows.append({"question": question, "mode": mode, "run": run, "outcome": "missing", "run_id": ""})
    return rows


def _mean(values) -> float | None:
    known = [v for v in values if v is not None]
    return sum(known) / len(known) if known else None


def _count(value) -> int:
    number = _number(value)
    return int(number) if number is not None else 0


def per_question(eval_dir: Path, mode: str = LOCAL) -> dict[str, dict]:
    """question -> {facts_right, errors_through, minutes, statements, not_supported, referee_failed}.
    facts_right and minutes are means over the question's runs; errors_through is pooled over them
    (not_supported over statements), and the three counts are their sums. A failed run gives
    facts_right 0.0, no statements and the minutes of what ran. An ok run with no referee row
    raises ScorecardRefused."""
    referee = _referee_rows(eval_dir) or {}
    runs: dict[str, list[tuple]] = {}
    for row in eval_rows(eval_dir, mode):
        if row.get("outcome") == "ok":
            judged = referee.get(row["run_id"])
            if judged is None:
                raise ScorecardRefused(f"{Path(eval_dir).name}: run {row['run_id']} has no referee score")
            scores = (_number(judged.get("facts_right")), _count(judged.get("statements")),
                      _count(judged.get("not_supported")), _count(judged.get("referee_failed")))
        else:
            scores = (0.0, 0, 0, 0)
        runs.setdefault(row["question"], []).append((*scores, report_seconds(row) / 60))
    out = {}
    for question, found in runs.items():
        statements = sum(r[1] for r in found)
        not_supported = sum(r[2] for r in found)
        out[question] = {"facts_right": _mean(r[0] for r in found),
                         "errors_through": not_supported / statements if statements else None,
                         "minutes": _mean(r[4] for r in found), "statements": statements,
                         "not_supported": not_supported, "referee_failed": sum(r[3] for r in found)}
    return out


def pooled(per_q: dict[str, dict], key: str = "not_supported") -> float | None:
    """sum of `key` over sum of statements, across every question: the spec's pooled share."""
    statements = sum(v.get("statements") or 0 for v in per_q.values())
    return sum(v.get(key) or 0 for v in per_q.values()) / statements if statements else None


def _question_files(bench: dict, root: Path) -> dict[str, dict[str, int]]:
    """File name -> {question id: expected facts}, from the question files the eval ran with."""
    return {re.split(r"[\\/]", name)[-1]: {q.id: len(q.expect or []) for q in load_questions(Path(root) / name)}
            for name in bench.get("question_files") or {}}


def _v2_counts(eval_dir: Path, mode: str, files: dict[str, dict[str, int]]) -> dict[str, int]:
    """A scoring 2 card's counts. A run without a report counts as no_report, and its question's
    expected facts go into facts_total alone: none written, found in a source or absent. A search
    count that a finished run lacks is left out, not read as 0."""
    referee = _referee_rows(eval_dir) or {}
    expected = {q: n for found in files.values() for q, n in found.items()}
    counts = dict.fromkeys(COUNT_KEYS, 0)
    unknown = set()
    for row in eval_rows(eval_dir, mode):
        if row["question"] not in expected:
            raise ScorecardRefused(f"{Path(eval_dir).name}: question {row['question']} is in none of the eval's "
                                   "question files")
        for key in SEARCH_COLUMNS:
            counts[key] += _count(row.get(key))
        if row.get("outcome") == "ok":
            unknown |= {key for key in SEARCH_COLUMNS if (row.get(key) or "") == ""}
            judged = referee[row["run_id"]]
            for key in V2_COLUMNS:
                counts["rejected" if key == "not_supported" else key] += _count(judged[key])
            counts["no_claims"] += _count(judged["statements"]) == 0
        else:
            counts["no_report"] += 1
            counts["facts_total"] += expected[row["question"]]
    counts["rejected"] -= counts["uncited"] + counts["broken_only"]
    return {key: value for key, value in counts.items() if key not in unknown}


def _writer_note(eval_dir: Path, mode: str) -> str:
    """For a mode that a cloud model writes: how many of its reports the local model wrote instead, and how many
    it only helped with (the proxy answers a failed cloud call locally). "" when the cloud model did all of it.
    local_tokens holds research calls only: the local check and repair, normal for a reference, aren't in it."""
    wanted = MODES.get(mode, (None,))[0]
    if wanted is None:
        return ""
    rows = [r for r in eval_rows(eval_dir, mode) if r.get("outcome") == "ok"]
    unknown = sum(not r.get("writer_tier") for r in rows)
    wrote = sum((r.get("writer_tier") or wanted) != wanted for r in rows)
    helped = sum(r.get("writer_tier") == wanted and _count(r.get("local_tokens")) > 0 for r in rows)
    notes = []
    if wrote or helped:
        notes.append(f"the local model wrote {wrote} of {len(rows)} reports and answered research calls in {helped} "
                     "more, because the cloud calls failed")
    if unknown:
        notes.append(f"which model wrote {unknown} of {len(rows)} reports was not recorded")
    return "; ".join(notes)


def _halves(per_q: dict[str, dict], files: dict[str, dict[str, int]]) -> dict[str, float]:
    found = {name: _mean(per_q[q]["facts_right"] for q in ids if q in per_q) for name, ids in files.items()}
    return {name: value for name, value in found.items() if value is not None}


# --- the bootstrap -----------------------------------------------------------------------------

def _quantile(ordered: list[float], q: float) -> float:
    position = q * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def bootstrap_mean(values: list[float], n: int = BOOTSTRAP_N, seed: int = SEED) -> tuple[float, float]:
    """95% percentile interval of the mean of `values`, resampled n times with a fixed seed."""
    rng = random.Random(seed)
    k = len(values)
    means = sorted(sum(rng.choices(values, k=k)) / k for _ in range(n))
    return _quantile(means, 0.025), _quantile(means, 0.975)


def paired_bootstrap(a: dict[str, float], b: dict[str, float], n: int = BOOTSTRAP_N,
                     seed: int = SEED) -> tuple[float, float, float]:
    """Mean of a - b over the questions both have (None skipped), and its 95% percentile interval.
    ValueError when there is nothing to pair: two cards on different questions aren't compared."""
    shared = sorted(q for q in a if q in b)   # sorted, so swapping a and b mirrors the interval exactly
    if not shared:
        raise ValueError("no shared questions to compare")
    diffs = [a[q] - b[q] for q in shared if a[q] is not None and b[q] is not None]
    if not diffs:
        raise ValueError("no shared question has a score on both sides")
    low, high = bootstrap_mean(diffs, n, seed)
    return sum(diffs) / len(diffs), low, high


def bootstrap_ratio(pairs: list[tuple[int, int]], n: int = BOOTSTRAP_N, seed: int = SEED) -> tuple[float, float]:
    """95% percentile interval of sum(a) / sum(b), resampling the (a, b) pairs (questions) n times."""
    rng = random.Random(seed)
    ratios = []
    for _ in range(n):
        sample = rng.choices(pairs, k=len(pairs))
        total = sum(b for _, b in sample)
        ratios.append(sum(a for a, _ in sample) / total if total else 0.0)
    ratios.sort()
    return _quantile(ratios, 0.025), _quantile(ratios, 0.975)


def _ci(per_q: dict[str, dict], key: str) -> tuple[float, float] | None:
    values = [v[key] for v in per_q.values() if v[key] is not None]
    return bootstrap_mean(values) if values else None


def _pooled_ci(per_q: dict[str, dict]) -> tuple[float, float] | None:
    pairs = [(v["not_supported"], v["statements"]) for v in per_q.values() if v.get("statements")]
    return bootstrap_ratio(pairs) if pairs else None


# --- ranking -----------------------------------------------------------------------------------

def _passes(card: Card, line: PassLine) -> bool:
    return (card.run_class != VARIANCE_PROBE and not card.fit and card.facts_right is not None and card.errors_through is not None
            and card.facts_right >= line.min_facts_right and card.errors_through <= line.max_errors_through)


def _paired(a: Card, b: Card, key: str) -> tuple[tuple[float, float, float] | None, int]:
    """The paired bootstrap of a - b on one measure, and how many questions pair up."""
    av = {q: v[key] for q, v in a.per_question.items()}
    bv = {q: v[key] for q, v in b.per_question.items()}
    n = sum(av[q] is not None and bv[q] is not None for q in av if q in bv)
    if not n:
        return None, 0
    return paired_bootstrap(av, bv), n


def compare(a: Card, b: Card) -> Pairwise:
    """The spec's pairwise rule: facts right, then errors through, each only when its paired
    interval excludes 0 over at least MIN_SHARED questions; then the lower median minutes."""
    facts, facts_n = _paired(a, b, "facts_right")
    errors, errors_n = _paired(a, b, "errors_through")
    decide = lambda winner, how: Pairwise(a, b, facts, facts_n, errors, errors_n, winner, how)
    if facts and facts_n >= MIN_SHARED:
        if facts[1] > 0:
            return decide(a, "facts right")
        if facts[2] < 0:
            return decide(b, "facts right")
    if errors and errors_n >= MIN_SHARED:
        if errors[2] < 0:   # a lets wholly fewer errors through
            return decide(a, "errors through")
        if errors[1] > 0:
            return decide(b, "errors through")
    slow = float("inf")   # no minutes at all loses to any known time
    a_min = slow if a.median_minutes is None else a.median_minutes
    b_min = slow if b.median_minutes is None else b.median_minutes
    if a_min != b_min:
        return decide(a if a_min < b_min else b, "minutes")
    return decide(None, "tie")


def pairwise(cards: list[Card]) -> list[Pairwise]:
    """Every pair of the fit-passing cards, decided; ScorecardRefused for a pair with no shared question."""
    fits = [c for c in cards if not c.fit]
    found = []
    for i, a in enumerate(fits):
        for b in fits[i + 1:]:
            if not set(a.per_question) & set(b.per_question):
                raise ScorecardRefused(f"{a.eval_id} and {b.eval_id} share no questions, so they can't be compared")
            found.append(compare(a, b))
    return found


def _order_key(card: Card, score: int, head_to_head: int = 0) -> tuple:
    facts = card.facts_right
    minutes = card.median_minutes
    return (-score, -head_to_head, facts is None, -(facts or 0.0), minutes is None, minutes or 0.0,
            card.candidate_key, card.eval_id)


def rank(cards: list[Card], pass_line: PassLine) -> list[Card]:
    """Fit passes by Copeland score (pairwise wins minus losses), then fit failures as given;
    sets each card's `passes`. Among equal scores the head-to-head decides first: wins minus losses
    against the other cards with that score (for two cards, the winner of their pair goes first);
    a cycle among them leaves that at 0 and the tie-breaks decide. The order of the fit passes never
    depends on the input order."""
    for card in cards:
        card.passes = _passes(card, pass_line)
    pairs = pairwise(cards)
    score = {id(c): 0 for c in cards}
    for pair in pairs:
        if pair.winner is not None:
            loser = pair.b if pair.winner is pair.a else pair.a
            score[id(pair.winner)] += 1
            score[id(loser)] -= 1
    head = {id(c): 0 for c in cards}
    for pair in pairs:
        if pair.winner is not None and score[id(pair.a)] == score[id(pair.b)]:
            loser = pair.b if pair.winner is pair.a else pair.a
            head[id(pair.winner)] += 1
            head[id(loser)] -= 1
    fits = sorted((c for c in cards if not c.fit), key=lambda c: _order_key(c, score[id(c)], head[id(c)]))
    return fits + [c for c in cards if c.fit]


def cycles(pairs: list[Pairwise]) -> list[list[Card]]:
    """Groups of cards whose pairwise wins go round in a circle (strongly connected, size > 1)."""
    cards = list({id(c): c for p in pairs for c in (p.a, p.b)}.values())
    beats = {id(c): set() for c in cards}
    for p in pairs:
        if p.winner is not None:
            beats[id(p.winner)].add(id(p.b if p.winner is p.a else p.a))
    reach = {k: set(v) for k, v in beats.items()}
    for mid in reach:   # transitive closure (Floyd-Warshall); a handful of candidates at most
        for k in reach:
            if mid in reach[k]:
                reach[k] |= reach[mid]
    groups, seen = [], set()
    for c in cards:
        if id(c) in seen:
            continue
        group = [d for d in cards if d is c or (id(d) in reach[id(c)] and id(c) in reach[id(d)])]
        seen |= {id(d) for d in group}
        if len(group) > 1:
            groups.append(group)
    return groups


# --- building cards ----------------------------------------------------------------------------

def _first_token(path: str) -> str:
    name = re.split(r"[\\/]", path or "")[-1].lower().removesuffix(".gguf")
    return re.split(r"[-_]", name)[0]


def referee_family(candidate_file: str, referee_file: str) -> bool:
    """Same model family by file name: the first token (split on - or _), e.g. gemma or qwen3.5."""
    token = _first_token(candidate_file)
    return bool(token) and token == _first_token(referee_file)


def _gguf_file(manifest: dict, env_name: str, env) -> str:
    entry = manifest.get("gguf", {}).get(env_name) or {}
    return entry.get("path") or (env.get(env_name, "") if env_name else "")


def _referee_problems(eval_dir: Path, spec: BenchSpec, test: bool) -> list[str]:
    name = Path(eval_dir).name
    referee = _referee_rows(eval_dir)
    if referee is None and test:
        return [f"{name}: no referee.csv; run `assistant referee {name}` first"]
    referee = referee or {}
    problems = []
    rows = [r for r in _read_csv(Path(eval_dir) / "summary.csv") if r.get("outcome") == "ok"]
    unjudged = [r["run_id"] for r in rows if r["run_id"] not in referee or referee[r["run_id"]].get("complete") != "True"]
    if unjudged:
        problems.append(f"{name}: runs not fully judged by the referee: {', '.join(unjudged)}; "
                        f"re-run `assistant referee {name}` until it succeeds")
    uncounted = [run_id for run_id, r in referee.items()
                 if any((r.get(key) or "").strip() == "" for key in ("statements", "not_supported", "referee_failed"))]
    if uncounted:
        problems.append(f"{name}: referee.csv has no statements, not_supported or referee_failed count for "
                        f"{', '.join(uncounted)}; re-run `assistant referee {name}`")
    versions = sorted({r.get("prompt_version", "") for r in referee.values()} - {str(spec.referee.prompt_version)})
    if versions:
        problems.append(f"{name}: referee prompt version {', '.join(versions)}, not the spec's "
                        f"{spec.referee.prompt_version}")
    pinned_prompt = normal_hash(spec.referee.prompt_hash)
    if pinned_prompt and any(normal_hash(r.get("prompt_hash")) != pinned_prompt for r in referee.values()):
        problems.append(f"{name}: judged with another referee prompt hash than the spec's {pinned_prompt[:12]}")
    setups = {r.get("setup_hash") or "" for r in referee.values()} - {setup_hash(spec.referee, spec.scoring)}
    if setups:
        problems.append(f"{name}: judged with another referee setup (kind, checker format, threshold or scoring "
                        f"version) than the spec's {describe(spec.referee)} under scoring {spec.scoring}; "
                        f"re-run `assistant referee {name}`")
    scored = {(r.get("scoring") or "").strip() or "1" for r in referee.values()}   # scoring 1 leaves it empty
    others = ", ".join(sorted(scored - {str(spec.scoring)}))
    if others:
        problems.append(f"{name}: referee.csv was scored with scoring {others}, but the spec is scoring "
                        f"{spec.scoring}; re-run `assistant referee {name}`")
    elif spec.scoring == 2:   # an empty cell must not count as 0
        missing = [key for key in V2_COLUMNS if any((r.get(key) or "").strip() == "" for r in referee.values())]
        if missing:
            problems.append(f"{name}: referee.csv has no value for {', '.join(missing)}; "
                            f"re-run `assistant referee {name}`")
    pinned = normal_hash(spec.referee.sha256)
    if pinned and any(normal_hash(r.get("referee_sha256")) != pinned for r in referee.values()):
        problems.append(f"{name}: judged by another referee file than the spec pins")
    return problems


def _audit(eval_dir: Path, errors_through: float | None, root: Path) -> dict | None:
    """The eval's scored hand audit, or None. Refused when its raw share isn't the card's: the reports
    were judged again after the sample was drawn."""
    path = Path(root) / AUDIT_DIR / f"{Path(eval_dir).name}.json"
    if not path.is_file():
        return None
    try:
        audit = json.loads(path.read_text(encoding="utf-8"))
        if not all(isinstance(audit[key], (int, float)) for key in AUDIT_NUMBERS):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        raise ScorecardRefused(f"{path.name} in {AUDIT_DIR} is damaged; run `referee audit score --strata` "
                               "again") from None
    if errors_through is None or abs(audit["raw"] - errors_through) > 1e-9:
        raise ScorecardRefused(f"{Path(eval_dir).name}: the audit in {AUDIT_DIR} was made from other referee "
                               "scores (its raw errors through differs); draw and label a new sample")
    return audit


_committed_eval_ids = committed_eval_ids   # the ledger's helper, under its old name here


def _card(eval_dir: Path, manifest: dict, spec: BenchSpec, mode: str, env, root: Path) -> Card:
    bench = manifest["bench"]
    per_q = per_question(eval_dir, mode)
    candidate = bench.get("candidate", "")
    flags, fit = [], []
    ref = spec.candidates.get(candidate)
    gguf = _gguf_file(manifest, ref.gguf_env if ref else "", env)
    if mode == LOCAL:
        offload = bench.get("offload")
        fit = fit_failures(eval_rows(eval_dir, mode), spec.fit, tuple(offload) if offload else None)
        if not offload:
            flags.append("gpu?")
        if referee_family(gguf, _gguf_file(manifest, spec.referee.gguf_env, env)):
            flags.append("referee family")
    else:
        flags.append(f"{mode} reference: another writer, checked by {candidate}")
    search = bench.get("search") or {}   # absent in manifests from before the fallback flag
    if search.get("tavily_fallback"):
        flags.append("fallback on")
    if search.get("snapshot") == "replay":
        flags.append("replayed")
    run_class = bench.get("run_class", "bench")   # absent in manifests from before the variance probe
    if run_class == VARIANCE_PROBE:
        flags.append("variance probe")
    minutes = [v["minutes"] for v in per_q.values() if v["minutes"] is not None]
    rows = eval_rows(eval_dir, mode)
    claims = sum(_count(r.get("claims_before")) for r in rows)
    card = Card(candidate=candidate, candidate_key=bench.get("candidate_key", ""), eval_id=Path(eval_dir).name,
                bench_version=bench.get("version"), fit=fit,
                facts_right=_mean(v["facts_right"] for v in per_q.values()), facts_ci=_ci(per_q, "facts_right"),
                errors_through=pooled(per_q), errors_ci=_pooled_ci(per_q),
                median_minutes=statistics.median(minutes) if minutes else None, per_question=per_q, flags=flags,
                passes=False, split=bench.get("split", ""), mode=mode, run_class=run_class,
                gguf_sha256=bench.get("candidate_gguf_sha256", ""), gguf_file=gguf,
                referee_failed_share=pooled(per_q, "referee_failed"),
                check_error_share=(sum(_count(r.get("check_errors")) for r in rows) / claims
                                   if claims and rows and "check_errors" in rows[0] else None))   # round-1 evals lack the column
    card.passes = mode == LOCAL and _passes(card, spec.pass_line)
    if spec.scoring == 2:
        files = _question_files(bench, root)
        card.counts = _v2_counts(eval_dir, mode, files)
        card.halves = _halves(per_q, files)
        card.runs = len(eval_rows(eval_dir, mode))
        if mode == LOCAL:
            card.audit = _audit(eval_dir, card.errors_through, root)
        card.writer_note = _writer_note(eval_dir, mode)
        if card.writer_note:
            card.flags.append(card.writer_note)
    return card


def build_cards(eval_dirs: list[Path], spec: BenchSpec, *, env=os.environ, committed_ledger: str | None = None,
                spec_sha256: str | None = None, repo_root: Path | None = None) -> tuple[list[Card], list[Card]]:
    """(candidate cards, hybrid reference cards) for evals of one bench version and split, or
    ScorecardRefused naming every problem. committed_ledger: the ledger's text at HEAD, needed on
    the test split; spec_sha256: the spec file's hash, which a test-split eval must have run with;
    repo_root: where the manifests' relative question-file paths start (default the repo's)."""
    eval_dirs = [Path(d) for d in eval_dirs]
    names = [d.name for d in eval_dirs]
    if len(set(names)) != len(names):
        raise ScorecardRefused("the same eval is named twice")
    manifests = {}
    for eval_dir in eval_dirs:
        manifest = _manifest(eval_dir)
        if not isinstance(manifest.get("bench"), dict):
            raise ScorecardRefused(f"{eval_dir.name} is not a bench run (no bench block in its manifest.json)")
        manifests[eval_dir] = manifest
    versions = {m["bench"].get("version") for m in manifests.values()}
    if len(versions) > 1:
        raise ScorecardRefused(f"the evals are on bench versions {', '.join(map(str, sorted(versions, key=str)))}; "
                               "one scorecard holds one bench version")
    if versions != {spec.version}:
        raise ScorecardRefused(f"the evals are bench version {versions.pop()}, the spec is version {spec.version}")
    splits = {m["bench"].get("split") for m in manifests.values()}
    if len(splits) > 1:
        raise ScorecardRefused(f"the evals mix the {' and '.join(sorted(map(str, splits)))} splits; "
                               "one scorecard holds one split")
    test = splits == {"test"}
    committed = _committed_eval_ids(committed_ledger)
    problems = []
    for eval_dir, manifest in manifests.items():
        bench, name = manifest["bench"], eval_dir.name
        if test:
            if bench.get("tree_clean") is not True:
                problems.append(f"{name}: the git tree was not clean when it ran (tree_clean is not true)")
            if spec_sha256 and (bench.get("spec") or {}).get("sha256") != spec_sha256:
                problems.append(f"{name}: it ran with another bench spec file than {spec_sha256[:12]}")
            if name not in committed:
                problems.append(f"{name}: its attempt is not in the committed ledger at HEAD; commit "
                                "results/bench_ledger.csv first")
        problems += [f"{name}: {p}" for p in question_file_problems(bench, Path(repo_root or REPO_ROOT))]
        problems += _referee_problems(eval_dir, spec, test)
        if test and spec.pins:
            tiers = manifest.get("tiers") or {}
            problems += [f"{name}: {p}" for p in pin_problems(
                spec, server=manifest.get("server") or {}, seed=manifest.get("seed"),
                question_hashes=pinned_question_hashes(spec, Path(repo_root or REPO_ROOT),
                                                       bench.get("question_files") or ()),
                tier_models={tier: (table or {}).get("model") for tier, table in tiers.items()})]
    if problems:
        raise ScorecardRefused("\n".join(problems))
    cards, reference = [], []
    root = Path(repo_root or REPO_ROOT)
    for eval_dir, manifest in manifests.items():
        cards.append(_card(eval_dir, manifest, spec, LOCAL, env, root))
        other = {r.get("mode") for r in _read_csv(eval_dir / "summary.csv")} - {LOCAL}
        reference += [_card(eval_dir, manifest, spec, mode, env, root) for mode in sorted(other)]
    limit = spec.referee.max_referee_failed
    failed = [f"{c.eval_id} ({c.mode}): the referee could not judge {_pct(c.referee_failed_share)} of its "
              f"statements, above the spec's {_pct(limit)} ([referee] max_referee_failed)"
              for c in cards + reference if c.referee_failed_share is not None and c.referee_failed_share > limit]
    if failed:
        raise ScorecardRefused("\n".join(failed))
    return cards, reference


# --- output ------------------------------------------------------------------------------------

def _pct(value) -> str:
    """One decimal, so 4.6% errors through doesn't print as the 5% line."""
    return "-" if value is None else f"{value:.1%}"


def _with_ci(value, ci) -> str:
    return _pct(value) + (f" ({_pct(ci[0])} to {_pct(ci[1])})" if ci else "")


def _fit_cell(card: Card) -> str:
    if card.mode != LOCAL:
        return "-"
    cell = "fail: " + ", ".join(card.fit) if card.fit else "pass"
    return cell + (", gpu?" if "gpu?" in card.flags else "")


def _minutes(value) -> str:
    return "-" if value is None else f"{value:.1f}"


def result(card: Card) -> str:
    """pass / miss against the pass line; an attempt the ledger already holds as "error" keeps it."""
    if card.mode != LOCAL or card.run_class == VARIANCE_PROBE:
        return "-"
    if card.ledger_status == "error":
        return f"error (scored {'passed' if card.passes else 'missed'})"
    return "pass" if card.passes else "miss"


def _labels(cards: list[Card]) -> dict[int, str]:
    """The candidate name, plus the eval when one candidate has several cards (retests)."""
    names = [c.candidate for c in cards]
    return {id(c): c.candidate if names.count(c.candidate) == 1 else f"{c.candidate} ({c.eval_id})" for c in cards}


def _measure(found, n: int, what: str, say_unclear: bool = False) -> str:
    if found is None:
        return f"{what}: no shared scores"
    mean, low, high = found
    note = "" if n >= MIN_SHARED else f", fewer than {MIN_SHARED} so tied"
    if say_unclear and low <= 0 <= high:
        note += ", no clear difference"
    return f"{what} {mean:+.1%} ({low:+.1%} to {high:+.1%}) over {n} shared questions{note}"


def _pairwise_lines(cards: list[Card], say_unclear: bool = False) -> list[str]:
    """The pairwise decisions behind the ranks, and a note for each cycle. cards in rank order."""
    pairs = pairwise(cards)
    if not pairs:
        return []
    label = _labels(cards)
    lines = ["## Pairwise comparisons", "", "Differences are first minus second, paired by question.", ""]
    for p in pairs:
        verdict = ("tied on everything" if p.winner is None else
                   f"{label[id(p.winner)]} wins the pair on {p.decided_by}")
        lines.append(f"- {label[id(p.a)]} vs {label[id(p.b)]}: "
                     f"{_measure(p.facts, p.facts_n, 'facts right', say_unclear)}; "
                     f"{_measure(p.errors, p.errors_n, 'errors through', say_unclear)}; {verdict}.")
    position = {id(c): n for n, c in enumerate((c for c in cards if not c.fit), start=1)}
    for group in cycles(pairs):
        group.sort(key=lambda c: position[id(c)])
        first, last = position[id(group[0])], position[id(group[-1])]
        lines += ["", f"Ranks {first}–{last} are not separable on this bench "
                      f"({', '.join(label[id(c)] for c in group)}): their pairwise results go round in a "
                      "circle, so the order among them comes from the tie-breaks."]
    return lines


def _ranks(cards: list[Card]) -> list[str]:
    numbers, n = [], 0
    for card in cards:
        if card.fit:
            numbers.append("")
        else:
            n += 1
            numbers.append(str(n))
    return numbers


def _calibration_lines(spec: BenchSpec, calibration_md: str | None) -> list[str]:
    lines = ["## Referee calibration", "",
             f"Minimums: supported recall {spec.referee.min_supported_recall}, not_supported recall "
             f"{spec.referee.min_not_supported_recall}.", ""]
    if not calibration_md:
        return lines + ["Not calibrated yet: no calibration report for the referee "
                        f"(results/calibration_v{spec.version}_{spec.referee.tier}.md)."]
    hashes = [line.split("prompt hash:", 1)[1].strip() for line in calibration_md.splitlines()
              if line.lstrip("- ").startswith("prompt hash:")]
    if hashes[:1] != [PROMPT_HASH]:
        return lines + ["stale calibration report (prompt hash differs)"]
    setups = re.findall(r"^- referee setup: .*\(setup hash ([0-9a-fA-F]+)\)\s*$", calibration_md, flags=re.M)
    ggufs = re.findall(r"^- referee GGUF sha256: *([0-9a-fA-F]+)\s*$", calibration_md, flags=re.M)
    pinned_sha = normal_hash(spec.referee.sha256)
    if (setups and normal_hash(setups[0]) != setup_hash(spec.referee)) or (
            ggufs and pinned_sha and normal_hash(ggufs[0]) != pinned_sha):
        return lines + ["stale calibration report (referee setup differs)"]
    verdict = [line for line in calibration_md.splitlines() if line.startswith("**")]
    return lines + verdict[:1] + [""] + [line for line in calibration_md.splitlines() if line.startswith("- ")]


def _referee_rates_paragraph(spec: BenchSpec) -> str:
    pin = spec.referee
    if not pin.measured_on.strip():
        return "Referee error rates: not measured ([referee] measured_on is empty)."
    miss = 1 - pin.measured_not_supported_recall
    wrong = 1 - pin.measured_supported_recall
    return (f"Referee error rates: the referee is {describe(pin)}. The rates were measured on claim and source "
            f"pairs: {pin.measured_on}. It marked {pin.measured_supported_recall:.1%} of the supported statements "
            f"as supported and caught {pin.measured_not_supported_recall:.1%} of the not_supported statements. So "
            f"about {miss:.1%} of unsupported statements pass as supported, and about {wrong:.1%} of supported "
            "statements are counted as errors, so errors through can be off in either direction. Facts right is "
            "also judged by the referee: it counts facts only in statements the referee accepted. Every candidate "
            "is judged by the same referee, so they are compared on equal terms.")


def _table(header: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + [
        "| " + " | ".join(map(str, row)) + " |" for row in rows]


def _share(count: int, total: int) -> str:
    return _pct(count / total if total else None)


def outcome_section(cards: list[Card]) -> list[str]:
    """Scoring 2's counts, one row per card: outcomes, citations and searches, the split of the expected
    facts, and facts right per question file when there are two or more. A card of another mode than
    local is marked as a reference."""
    local = _labels([c for c in cards if c.mode == LOCAL])
    label = {id(c): local[id(c)] if c.mode == LOCAL else f"{c.candidate} ({c.mode} reference)" for c in cards}
    rows = lambda cells: [[label[id(c)], *cells(c, c.counts)] for c in cards]
    outcomes = ("supported", "supported_together", "rejected", "uncited", "broken_only", "unclear")

    def citations(card, n):
        lines = sum(n[key] for key in (*outcomes, "labels", "gaps", "skipped"))
        searches, topped, failed = (n.get(key) for key in SEARCH_COLUMNS)
        return [n["broken_citations"], n["broken_statements"], _share(n["gaps"], lines),
                f"{n['no_report']} of {card.runs}", f"{n['no_claims']} of {card.runs}",
                "-" if searches is None else searches,
                "-" if searches is None or topped is None else f"{topped} ({_share(topped, searches)})",
                "-" if failed is None else failed]

    facts = ("facts_accepted", "facts_in_sources", "facts_absent")
    lines = ["## Outcomes", "",
             "Every sentence of the reports by its outcome. Errors through counts the not supported, uncited and "
             "broken only ones, over all but labels and gaps.", ""]
    lines += _table(["Candidate", "Supported", "Supported together", "Not supported", "Uncited", "Broken only",
                     "Unclear", "Labels", "Gaps", "Skipped"],
                    rows(lambda c, n: [n[key] for key in (*outcomes, "labels", "gaps", "skipped")]))
    lines += ["", "Gap share: gaps over every sentence or line counted above. Nobody checks whether a gap line "
                  "is true.", ""]
    lines += _table(["Candidate", "Broken citations", "Sentences with one", "Gap share", "Reports with no answer",
                     "Reports with only gap lines or labels", "Searches", "Topped up by Tavily",
                     "Failed Tavily calls"], rows(citations))
    lines += ["", "Topped up: searches that Tavily added hits to. In the last three columns, a run that stopped before "
                  "its research ended adds nothing, and neither do the searches of a run that uses Tavily alone, as "
                  "hybrid does.", ""]
    lines += ["Expected facts, all questions together (so the first share can differ from facts right, an average "
              "over questions). No report: the facts of runs without a report, all missed.", ""]
    lines += _table(["Candidate", "Expected facts", "In accepted text",
                     "In the sources, not written or only in a sentence that was not accepted", "Not in any source",
                     "No report"],
                    rows(lambda c, n: [n["facts_total"], *(_share(n[key], n["facts_total"]) for key in facts),
                                       _share(n["facts_total"] - sum(n[key] for key in facts), n["facts_total"])]))
    names = list(dict.fromkeys(name for card in cards for name in card.halves))
    if len(names) > 1:
        lines += ["", "Facts right per question file.", ""]
        lines += _table(["Candidate", *names], rows(lambda c, n: [_pct(c.halves.get(name)) for name in names]))
    return lines


def audit_section(cards: list[Card]) -> list[str]:
    """Raw beside audit-corrected errors through; empty when no card has a scored audit."""
    if not any(card.audit for card in cards):
        return []
    labels, rows = _labels(cards), []
    for card in cards:
        a = card.audit
        found = (["not audited", "-", "-"] if a is None else
                 [_with_ci(a["corrected"], (a["ci_low"], a["ci_high"])), a["n"], a["unclear"]])
        rows.append([labels[id(card)], _pct(card.errors_through), *found])
    return ["## Audit", "", "Errors through corrected by the hand-labelled sample: rejected and accepted sentences "
            "are each scaled by the share their labels call not supported. " + RAW_DECIDES, "",
            *_table(["Candidate", "Errors through, raw", "Audit-corrected (95% interval)", "Sentences labelled",
                     "Labelled unclear"], rows)]


def scorecard_markdown(cards: list[Card], spec: BenchSpec, calibration_md: str | None,
                       reference: list[Card] = ()) -> str:
    """cards in rank order (see rank)."""
    split = cards[0].split if cards else ""
    v2 = spec.scoring == 2
    counted = ("the not_supported statements of all the card's reports over all their statements" if not v2 else
               "the uncited, broken only and not supported sentences of all the card's reports over all their "
               "sentences except labels and gaps")
    fit, line = spec.fit, spec.pass_line
    lines = [f"# Research bench v{spec.version} scorecard ({split or 'no'} split)", "", REFEREE_CAVEAT, "",
             *([] if v2 else [_referee_rates_paragraph(spec), ""]),
             f"Pass line: facts right at least {line.min_facts_right:.0%} and errors through at most "
             f"{line.max_errors_through:.0%} on the test split, plus fit. Errors through is pooled over all final "
             f"statements: {counted}. "
             f"Fit: fully on the GPU at {fit.context} context, "
             f"free RAM never below {fit.min_free_ram_mb} MB, at most {fit.max_report_minutes:g} minutes per report, "
             f"at most {fit.max_error_share:.0%} of runs without a report. `gpu?` means the offload was not "
             "recorded, so the GPU check is unknown and not counted as a failure.", "",
             "Ranking: fit failures are listed last and not ranked. Every pair of the rest is decided by facts "
             "right, then errors through, each by a paired bootstrap over the questions both have (95%; each pair "
             "is tested on its own, with no multiple-comparison correction). A measure needs at least "
             f"{MIN_SHARED} shared questions to separate a pair; with fewer it counts as tied. When both are tied, "
             "the lower median minutes per report wins the pair. Errors through is compared only on questions "
             "where both produced a report: a failed run already costs facts right (it counts as 0) and counts "
             "toward the fit check's limit on runs without a report; per question it is pooled over that "
             "question's runs. The rank is the Copeland score, pairwise wins minus losses; equal scores are "
             "ordered first by their head-to-head results (the winner of a pair ranks higher), then by facts "
             "right, median minutes and candidate key. The intervals in the table are each card's own, "
             "unpaired bootstrap over questions; the "
             "ranking uses the paired intervals under Pairwise comparisons, so two cards whose intervals "
             "overlap can still be separated.", ""]
    if split != "test":
        lines += [f"This is the {split or '-'} split: the pass line counts only on the test split.", ""]
    lines += [f"Referee failed: the share of the card's statements the referee could not judge (counted as "
              f"unclear); a card above {_pct(spec.referee.max_referee_failed)} is refused. Check errors: the share "
              "of claims the checker gave no verdict on (cut off, empty or unreadable); they stay unchecked and "
              "unrepaired.", "",
              "| Rank | Candidate | Eval | Candidate key | GGUF sha256 | Fit | Facts right (95% CI) | "
              "Errors through, pooled (95% CI) | Referee failed | Check errors | Median minutes | Flags | Pass line |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for number, card in zip(_ranks(cards), cards):
        flags = ", ".join(f for f in card.flags if f != "gpu?") or "-"
        lines.append(f"| {number or '-'} | {card.candidate} | {card.eval_id} | {card.candidate_key} | "
                     f"{card.gguf_sha256[:12] or '-'} | {_fit_cell(card)} | {_with_ci(card.facts_right, card.facts_ci)} | "
                     f"{_with_ci(card.errors_through, card.errors_ci)} | {_pct(card.referee_failed_share)} | "
                     f"{_pct(card.check_error_share)} | {_minutes(card.median_minutes)} | {flags} | {result(card)} |")
    pairs = _pairwise_lines(cards, say_unclear=v2)
    if pairs:
        lines += [""] + pairs
    if reference:
        lines += ["", "## Reference (not ranked)", "",
                  "Rows from another writer in the same eval (hybrid: Gemini writes with Tavily search, the "
                  "candidate checks and repairs), scored by the same referee. Not a candidate.", "",
                  "| Mode | Checked by | Eval | Facts right (95% CI) | Errors through, pooled (95% CI) | "
                  "Referee failed | Median minutes |",
                  "|---|---|---|---|---|---|---|"]
        for card in reference:
            lines.append(f"| {card.mode} | {card.candidate} | {card.eval_id} | {_with_ci(card.facts_right, card.facts_ci)} | "
                         f"{_with_ci(card.errors_through, card.errors_ci)} | {_pct(card.referee_failed_share)} | "
                         f"{_minutes(card.median_minutes)} |")
        for card in reference:
            if card.writer_note:
                lines += ["", f"**Warning:** {card.candidate} ({card.mode}, {card.eval_id}): {card.writer_note}."]
    every = list(cards) + list(reference)
    if v2:
        lines += [""] + outcome_section(every)
        audited = audit_section(cards)
        if audited:
            lines += [""] + audited
        lines += ["", "## Referee measured rates", "", _referee_rates_paragraph(spec)]
    else:
        lines += [""] + _calibration_lines(spec, calibration_md)
    questions = sorted({q for card in every for q in card.per_question})
    if questions:
        lines += ["", "## Per question", "", "Facts right / errors through / minutes; facts and minutes averaged "
                  "over runs, errors through pooled over the runs' statements.", "",
                  "| Question | " + " | ".join(f"{c.candidate} ({c.mode}, {c.eval_id})" for c in every) + " |",
                  "|---|" + "---|" * len(every)]
        for q in questions:
            cells = []
            for card in every:
                v = card.per_question.get(q)
                cells.append("-" if v is None else
                             f"{_pct(v['facts_right'])} / {_pct(v['errors_through'])} / {_minutes(v['minutes'])}")
            lines.append(f"| {q} | " + " | ".join(cells) + " |")
    lines += ["", REFEREE_CAVEAT]
    return "\n".join(lines) + "\n"


CSV_FIELDS = ("rank", "candidate", "mode", "candidate_key", "eval_id", "bench_version", "split", "gguf_sha256",
              "gguf_file", "fit", "facts_right", "facts_ci_low", "facts_ci_high", "errors_through", "errors_ci_low",
              "errors_ci_high", "referee_failed_share", "check_error_share", "median_minutes", "flags", "passes", "result",
              "referee_supported_recall", "referee_not_supported_recall")


def _csv_row(number: str, card: Card, spec: BenchSpec) -> dict:
    ci = lambda interval, i: "" if interval is None else round(interval[i], 4)
    num = lambda v: "" if v is None else round(v, 4)
    measured = bool(spec.referee.measured_on.strip())
    rates = (spec.referee.measured_supported_recall, spec.referee.measured_not_supported_recall) if measured else ("", "")
    return {"rank": number, "candidate": card.candidate, "mode": card.mode, "candidate_key": card.candidate_key,
            "eval_id": card.eval_id, "bench_version": card.bench_version, "split": card.split,
            "gguf_sha256": card.gguf_sha256, "gguf_file": card.gguf_file, "fit": _fit_cell(card),
            "facts_right": num(card.facts_right), "facts_ci_low": ci(card.facts_ci, 0),
            "facts_ci_high": ci(card.facts_ci, 1), "errors_through": num(card.errors_through),
            "errors_ci_low": ci(card.errors_ci, 0), "errors_ci_high": ci(card.errors_ci, 1),
            "referee_failed_share": num(card.referee_failed_share),
            "check_error_share": num(card.check_error_share), "median_minutes": num(card.median_minutes), "flags": " | ".join(card.flags), "passes": "" if card.run_class == VARIANCE_PROBE else card.passes, "result": result(card),
            "referee_supported_recall": rates[0], "referee_not_supported_recall": rates[1]}


def write_scorecard(out: Path, cards: list[Card], spec: BenchSpec, *, calibration_md: str | None = None,
                    reference: list[Card] = ()) -> None:
    """out (.md) and the same name with .csv: one row per card, reference rows unranked."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    halves = list(dict.fromkeys(name for c in [*cards, *reference] for name in c.halves))
    fields = CSV_FIELDS
    if spec.scoring == 2:
        fields += (*COUNT_KEYS, *(f"facts_right {name}" for name in halves))

    def row(number, card):
        found = _csv_row(number, card, spec)
        if spec.scoring == 2:
            found |= card.counts
            found |= {f"facts_right {name}": round(value, 4) for name, value in card.halves.items()}
        return found

    out.write_text(scorecard_markdown(cards, spec, calibration_md, reference), encoding="utf-8")
    with out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows([row(n, c) for n, c in zip(_ranks(cards), cards)] + [row("", c) for c in reference])
