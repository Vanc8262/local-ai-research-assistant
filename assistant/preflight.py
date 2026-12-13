"""Preflight: a cheap dev run that must pass before a test-split attempt counts, so a bad model
setup (cut-off replies, empty answers, dead search, slow or starved runs) shows up in minutes."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .config import Tier
from .runlog import read_run

PREFLIGHT_QUESTIONS = 3
MAX_CAP_SHARE = 0.8        # p90 of a step's reply length above this share of its cap is a finding
MIN_CALLS_FOR_P90 = 5      # fewer calls are too few to estimate a 90th percentile
PREFLIGHT_DIR = "results/preflight"
STEP_OF_PURPOSE = {"proxy": "research", "verify": "check", "repair": "repair"}
START_SEARCH = "start Docker Desktop, then docker compose up -d"


class BenchRefused(Exception):
    """A bench run that must not start; the message says why."""


def search_problems(settings, get=httpx.get) -> list[str]:
    """SearXNG and Kiwix must both answer 200 within 10 s."""
    problems = []
    for url in (f"{settings.search.searxng_url}/search?q=test&format=json", settings.search.kiwix_url):
        try:
            status = get(url, timeout=10).status_code
            failure = None if status == 200 else f"answered HTTP {status}"
        except httpx.HTTPError as exc:
            failure = f"did not answer ({type(exc).__name__})"
        if failure:
            problems.append(f"{url} {failure}; {START_SEARCH}")
    return problems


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
