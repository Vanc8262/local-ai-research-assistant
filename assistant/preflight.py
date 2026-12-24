"""Preflight: a cheap dev run that must pass before a test-split attempt counts, so a bad model
setup (cut-off replies, empty answers, dead search, slow or starved runs) shows up in minutes."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .config import Tier
from .runlog import read_run

PREFLIGHT_QUESTIONS = 3
MAX_CAP_SHARE = 0.8        # p90 of a step's reply length above this share of its cap is a finding
MIN_CALLS_FOR_P90 = 5      # fewer calls are too few to estimate a 90th percentile
PREFLIGHT_DIR = "results/preflight"
TAVILY_USAGE_URL = "https://api.tavily.com/usage"
ROUND_CREDITS = 600        # free Tavily credits needed at the start of a round (no test row yet)
CANDIDATE_CREDITS = 150    # after that, before each local candidate
HYBRID_CREDITS = 300       # and on top of that when the hybrid reference runs too
STEP_OF_PURPOSE = {"proxy": "research", "verify": "check", "repair": "repair"}
START_SEARCH = "start Docker Desktop, then docker compose up -d"


class BenchRefused(Exception):
    """A bench run that must not start; the message says why."""


PREFLIGHT_QUERIES = ("python method resolution order", "semantic versioning major minor patch",
                     "softmax temperature sampling")   # explanatory: each needs Wikipedia and Stack Exchange hits
PREFLIGHT_PAPER_QUERY = "attention is all you need transformer paper"   # needs an OpenAlex or arXiv hit


def search_problems(settings, router=None, environ=os.environ, get=httpx.get) -> tuple[list[str], list[str]]:
    """(problems, warnings). SearXNG and Kiwix must both answer 200 within 10 s; only when both do,
    four real queries go through the search router and must find what the research needs. A missing
    Tavily key with the fallback on is a problem; SearXNG finding nothing is only a warning."""
    problems, warnings = [], []
    for url in (f"{settings.searxng_url}/search?q=test&format=json", settings.search.kiwix_url):
        try:
            status = get(url, timeout=10).status_code
            failure = None if status == 200 else f"answered HTTP {status}"
        except httpx.HTTPError as exc:
            failure = f"did not answer ({type(exc).__name__})"
        if failure:
            problems.append(f"{url} {failure}; {START_SEARCH}")
    if settings.research.tavily_fallback and not environ.get("TAVILY_API_KEY"):
        problems.append("the Tavily fallback is on but TAVILY_API_KEY is not set in the environment")
    if problems and any(START_SEARCH in p for p in problems):
        return problems, warnings
    if router is None:
        from .research import make_router
        import dataclasses
        # No cache: the queries never change, so a 7-day cache would answer for a source that is down.
        router = dataclasses.replace(make_router(settings), cache_dir=None)
    k = settings.research.web_pages
    searxng_seen = False

    def sources_of(query: str) -> set[str]:
        nonlocal searxng_seen
        hits, _ = router.search(query, k)
        found = {h.get("source") for h in hits}
        searxng_seen = searxng_seen or "searxng" in found
        return found
    for query in PREFLIGHT_QUERIES:
        found = sources_of(query)
        if "kiwix_wikipedia" not in found:
            problems.append(f'search "{query}" found no Kiwix Wikipedia page; is the Wikipedia ZIM loaded in kiwix-serve?')
        if "stackexchange" not in found:
            problems.append(f'search "{query}" found no Stack Exchange hit; is Stack Exchange reachable?')
    if not sources_of(PREFLIGHT_PAPER_QUERY) & {"openalex", "arxiv"}:
        problems.append(f'search "{PREFLIGHT_PAPER_QUERY}" found no OpenAlex or arXiv hit; are the paper indexes reachable?')
    if not searxng_seen:
        warnings.append("SearXNG returned no hits for any of the preflight queries; its upstream engines may "
                        f"be blocked ({START_SEARCH} will not fix that)")
    return problems, warnings


def tavily_credits_left(key: str, get=httpx.get) -> int | None:
    """Credits left on the Tavily account, or on the key when its own limit leaves fewer; None when
    that can't be read. Errors are dropped, not reported: their text can hold the key."""
    try:
        reply = get(TAVILY_USAGE_URL, headers={"Authorization": f"Bearer {key}"}, timeout=10,
                    follow_redirects=False)
        if reply.status_code != 200:
            return None
        body = reply.json()

        def number(part: str, name: str) -> int:
            value = body[part][name]
            if type(value) is not int or value < 0:
                raise ValueError("not a count")
            return value

        left = number("account", "plan_limit") - number("account", "plan_usage")
        if body["key"]["limit"] is not None:
            left = min(left, number("key", "limit") - number("key", "usage"))
        return left
    except Exception:   # noqa: BLE001
        return None


def credits_needed(round_start: bool, hybrid: bool) -> int:
    if round_start:
        return ROUND_CREDITS
    return CANDIDATE_CREDITS + (HYBRID_CREDITS if hybrid else 0)


def _p90(values: list[int]) -> int:
    values = sorted(values)
    return values[min(len(values) - 1, int(0.9 * len(values)))]


def log_problems(run_logs: list[Path], tier: Tier) -> list[str]:
    """Cut-off or empty replies, replies that crowd the token cap, and decider errors, per step."""
    calls: dict[str, list[dict]] = {}
    decide_errors = 0
    for path in run_logs:
        for line in read_run(path):
            if line.get("kind") == "decide":
                decide_errors += bool(line.get("error"))
                continue
            if line.get("kind") != "model":
                continue
            sent = line.get("sent") or {}
            step = sent.get("step") or STEP_OF_PURPOSE.get(line.get("purpose"))
            if step:
                calls.setdefault(step, []).append(line)
    problems = []
    for step, lines in sorted(calls.items()):
        cut = sum(l.get("finish_reason") == "length" for l in lines)
        empty = sum(not (l.get("answer") or "").strip() and not l.get("error") for l in lines)
        if cut:
            problems.append(f"{step}: {cut} of {len(lines)} replies were cut off by the token limit")
        if empty:
            problems.append(f"{step}: {empty} of {len(lines)} replies were empty")
        sizes = [l["completion_tokens"] for l in lines if l.get("completion_tokens") is not None]
        if len(sizes) >= MIN_CALLS_FOR_P90:
            # the smallest cap seen: a retry may send a larger one
            caps = [l["sent"]["max_tokens"] for l in lines if (l.get("sent") or {}).get("max_tokens")]
            cap = min(caps) if caps else tier.for_step(step)[1]
            p90 = _p90(sizes)
            if p90 > MAX_CAP_SHARE * cap:
                problems.append(f"{step}: p90 reply length {p90} tokens is over {MAX_CAP_SHARE:.0%} of its {cap} cap")
    if decide_errors:
        problems.append(f"decide: {decide_errors} decider calls failed")
    return problems


def run_problems(rows: list[dict], fit) -> list[str]:
    """Summary rows against the fit limits: no report, check errors, too slow, too little free RAM."""
    problems = []
    for row in rows:
        name = f"{row.get('question')} run {row.get('run')}"
        if row.get("outcome") != "ok":
            problems.append(f"{name}: no report ({row.get('outcome')})")
        if int(row.get("check_errors") or 0) > 0:
            problems.append(f"{name}: {row['check_errors']} claim checks failed")
        minutes = sum(float(row.get(k) or 0) for k in ("research_s", "verify_s", "repair_s")) / 60
        if minutes > fit.max_report_minutes:
            problems.append(f"{name}: took {minutes:.1f} min, over {fit.max_report_minutes} min")
        free = row.get("min_free_ram_mb")
        if free not in (None, "") and float(free) < fit.min_free_ram_mb:
            problems.append(f"{name}: free RAM fell to {free} MB, under {fit.min_free_ram_mb} MB")
    return problems


def write_record(key: str, eval_id: str, problems: list[str], root: Path) -> Path:
    path = Path(root) / PREFLIGHT_DIR / f"{key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {"candidate_key": key, "eval_id": eval_id, "passed": not problems, "problems": problems,
              "at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return path


def require_passed(key: str, root: Path) -> None:
    path = Path(root) / PREFLIGHT_DIR / f"{key}.json"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        passed = record.get("passed") is True and record.get("candidate_key") == key
    except (OSError, ValueError):
        passed = False
    if not passed:
        raise BenchRefused(f"no passing preflight for candidate key {key}; run eval --split dev --preflight first")
