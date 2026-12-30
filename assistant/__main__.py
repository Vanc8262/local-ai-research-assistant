"""Command line for the assistant.

    python -m assistant tiers                               list tiers and whether each is usable
    python -m assistant ask "prompt"                        ask the default (local) tier
    python -m assistant ask --public -t local -t gemini "prompt"
                                                            the same prompt on several tiers, compared
    python -m assistant search "query"                      search through the local SearXNG
    python -m assistant show <run_id>                       print the steps of a logged run
    python -m assistant proxy [--public]                    serve the tiers as an OpenAI-compatible
                                                            endpoint for tools such as LDR
    python -m assistant codex list|fetch [--only id ...]    the local library of papers and books
    python -m assistant codex index [--force]               embed the codex PDFs for --search codex
    python -m assistant research "question"                 a cited report from Local Deep Research
    python -m assistant research --public -t gemini --search tavily "question"
    python -m assistant verify <run_id>                     check a report's citations against its sources
    python -m assistant repair <run_id>                     fix or remove the claims that failed the check
    python -m assistant eval [--mode local --mode hybrid]   the Stage 2 eval: research + verify per question
                             [--no-tavily] [--mode offline]   fully local: no keyed search; Kiwix copies only
    python -m assistant eval --bench evals/bench_v1.toml --candidate gemma-e4b --split dev|test
                                                            a research bench run of one candidate; the test
                                                            split is capped and logged in results/bench_ledger.csv
                                                            [--tavily-fallback]   dev only: Tavily tops up thin public searches
                                                            [--variance-probe N]  dev only: N runs a question, never pass or miss
                                                            [--tavily-unchecked]  the Tavily credits can't be read; you checked
    python -m assistant rescore runs/eval-<id>               score a finished eval again from its saved reports
    python -m assistant referee runs/eval-<id> --bench evals/bench_v1.toml
                                                            judge an eval's reports with the pinned referee
    python -m assistant referee audit sample runs/eval-<id> | score <labelled csv> runs/eval-<id>
                                                            hand-label a sample of the referee's verdicts; errors through corrected
    python -m assistant referee audit sample runs/eval-<id> --strata | score <eval dir>/audit.csv --strata [--key FILE]
                                                            bench v2's audit: 40 sentences, rejected and accepted apart
    python -m assistant referee calibrate sample|spot|agree|split|seal|run ... [--round v2]
           (v2: seal <csv> --round v2 [--reseal])
           (v3: sample <eval dirs> --round v3 [--exclude <csv>...]; excludes the v1 and v2 pairs itself;
            adjudicate --round v3; seal --round v3 [--reseal];
            run --round v3 --look N [--setup minicheck|all] [--technical-retry "<reason>"];
            render --round v3 --look N)
                                                            the referee's calibration set: sample, spot-check, compare, score
    python -m assistant scorecard runs/eval-<a> runs/eval-<b> --bench evals/bench_v1.toml [--out FILE]
                                                            fit, refereed quality and rank of bench evals; on
                                                            the test split, marks each attempt passed or missed
    python -m assistant claims sample runs/eval-<id> ...    sample checker verdicts to label by hand
    python -m assistant claims score results/claim_sample.csv   false-pass and false-removal rates from the labels
    python -m assistant decide probe [-t local]             which decision method works on a local tier
    python -m assistant decide check [-t local -t local-backup] [--debias]
                                                            score the decider on evals/decide_cases.toml
    python -m assistant matcher rescore runs/eval-<id>... --out DIR | audit --out FILE
                                                            matcher v2 against finished evals; one-spelling audit
    python -m assistant vault add <repo> --why W [--include GLOB] [--revision COMMIT]
                                                            pick a Hugging Face model yourself and download it
    python -m assistant vault import <folder> --name N --license L --why W
                                                            the same for a model folder already on this PC
    python -m assistant vault plan                          what the picks in vault.toml would add
    python -m assistant vault sync [--only NAME ...]        store the picked models, nothing else; draft their cards
    python -m assistant vault list|verify [NAME ...]        the stored models, and a re-hash of their files
    python -m assistant vault scan <file>                   check one weight file before loading it
    python -m assistant code <profile> <repo> --task SLUG [--main main] [--continue]
                                                            a coding session in OpenCode on a new branch;
                                                            --continue: on the task's branch, as you left it
    python -m assistant models                              model cards, what the vault holds, who uses them
    python -m assistant serve                               llama-swap with the vault models added
    python -m assistant up                                  serve, the chat page and the tool servers
    python -m assistant chat <profile>                      open an agent's chat in the browser
    python -m assistant chat sync                           send the chat profiles to Open WebUI
                                                            (needs OPENWEBUI_API_KEY)
    python -m assistant app                                 the local chat page, with its own model server;
                                                            needs pip install -e .[app]
    python -m assistant tools serve codex|offline-docs|web-search
                                                            an agent's tool server (MCP) on 127.0.0.1;
                                                            needs pip install -e .[agents]

Without --public a prompt counts as private and is refused by cloud tiers.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import socket
import struct
import subprocess
import sys
import time
import tomllib
import webbrowser
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import httpx

from .agent_session import SessionError, continue_session, find_opencode, launch_opencode, start_session
from .agent_tools import not_ready
from .codex import CatalogError, build_index, fetch, load_catalog, read_manifest
from .cards import VAULT_RE, CardError, draft_card, load_cards
from .chat.run import cmd_app
from .config import load_settings
from .decide import METHODS, Decider, noul
from . import decide_check
from . import calibration, claim_sample, referee_audit, scorecard
from .evaluate import MODES, RUNS, EvalAborted, load_questions, reload_model, rescore, run_eval
from .fit import fetch_llama_swap_log, parse_offload
from .gateway import Gateway, PrivacyError, TierNotReady
from .profiles import TOOL_PORTS, ProfileError, load_profiles
from .proxy import Proxy, make_server
from .research import SEARCH_TOOLS, run_research, tier_key_names
from .runlog import RunLog, new_run_id, read_run
from .search import SearchError, search
from .repair import RepairError, repair_run
from .bench_spec import (REFEREE_CAVEAT, BenchSpecError, candidate_key, check_referee_kind, check_referee_pin,
                         check_served_model, load_bench, normal_hash, pin_problems, pinned_question_hashes,
                         served_model_path)
from .ledger import (DEFAULT_LEDGER, AttemptFinal, RetestLimit, check_attempt, finish_attempt, finish_attempts,
                     read_ledger, record_attempt)
from .manifest import REPO_ROOT, _git, server_info, sha256_file
from .detail_check import DETAIL_CHECK_VERSION
from .remarks import REMARK_RULE_VERSION
from .referee import (PROMPT_HASH, PROMPT_VERSION, check_prompt, describe, prompt_hash_for, score_eval,
                      setup_hash)
from .verify import CAVEAT, failures, verify_run
from . import vault
from . import preflight
from .preflight import BenchRefused
from . import swapgen, webui


def cmd_tiers(settings, args) -> int:
    print(f"{'tier':<14} {'kind':<6} {'model':<20} {'key':<8} server")
    for tier in settings.tiers.values():
        key = "n/a" if not tier.api_key_env else ("set" if tier.ready else "MISSING")
        try:
            headers = {"Authorization": f"Bearer {tier.api_key}"} if tier.ready else {}
            status = httpx.get(f"{tier.base_url}/models", headers=headers, timeout=10).status_code
            server = "reachable" if status == 200 else f"HTTP {status}"
        except httpx.HTTPError as exc:
            server = f"unreachable ({type(exc).__name__})"
        marks = " (default)" if tier.name == settings.default_tier else (
            " (backup)" if tier.name == settings.backup_tier else "")
        print(f"{tier.name:<14} {tier.kind:<6} {tier.model:<20} {key:<8} {server}{marks}")
    return 0


def cmd_ask(settings, args) -> int:
    tiers = args.tier or [settings.default_tier]
    log = RunLog(settings.runs_dir, task=f"ask: {args.prompt[:200]}")
    gateway = Gateway(settings, log)
    messages = [{"role": "user", "content": args.prompt}]
    rows = []
    try:
        for name in tiers:
            print(f"\n=== {name} ===")
            try:
                result = gateway.ask(name, messages, purpose="ask", private=not args.public,
                                     max_tokens=args.max_tokens)
            except PrivacyError as exc:
                print(f"blocked: {exc}")
                rows.append((name, "blocked", None, None, None, None))
                continue
            except (TierNotReady, KeyError) as exc:
                print(f"not ready: {exc}")
                rows.append((name, "not_ready", None, None, None, None))
                continue
            print(result.error or result.content)
            tokens = result.completion_tokens
            overall = tokens / result.total_s if tokens and result.total_s > 0 else None
            rows.append((name, "error" if result.error else "ok", tokens, result.ttft_s, overall, result.total_s))
    finally:
        gateway.close()
    # tok/s here is tokens over total time, which is comparable across local and cloud tiers.
    print(f"\n{'tier':<14} {'outcome':<9} {'tokens':>7} {'first tok':>10} {'tok/s':>7} {'total':>7}")
    for name, outcome, tokens, ttft, tps, total in rows:
        print(f"{name:<14} {outcome:<9} {_fmt(tokens, '{}'):>7} {_fmt(ttft, '{:.2f} s'):>10} "
              f"{_fmt(tps, '{:.1f}'):>7} {_fmt(total, '{:.1f} s'):>7}")
    print(f"\nRun log: {log.path}")
    return 0 if all(row[1] == "ok" for row in rows) else 1


def cmd_search(settings, args) -> int:
    log = RunLog(settings.runs_dir, task=f"search: {args.query}")
    try:
        hits = search(settings.searxng_url, args.query, log, limit=args.limit)
    except SearchError as exc:
        print(f"search failed: {exc}\nIs SearXNG running? Try: docker compose up -d")
        return 1
    for number, hit in enumerate(hits, start=1):
        print(f"[{number}] {hit.title}\n    {hit.url}\n    {hit.snippet[:200]}")
    print(f"\nRun log: {log.path}")
    return 0


def cmd_show(settings, args) -> int:
    path = Path(args.run) if args.run.endswith(".jsonl") else settings.runs_dir / f"{args.run}.jsonl"
    for record in read_run(path):
        if record["event"] != "step":
            print(f"{record['event']}: {record.get('task', '')}")
            continue
        if record["kind"] == "model":
            detail = f"{record.get('tier')} ({record.get('tier_kind')}) {record.get('model', '')}"
        elif record["kind"] == "research":
            detail = f"{record.get('tier')} + {record.get('search')} -> {record.get('n_sources')} sources"
        elif record["kind"] == "download":
            detail = f"{record.get('topic')}/{record.get('id')} {record.get('bytes')} bytes"
        elif record["kind"] == "vault":
            detail = f"{record.get('action')} {record.get('model')}/{record.get('file')} {record.get('bytes')} bytes"
        elif record["kind"] == "codex-index":
            detail = f"{record.get('n_files')} PDFs -> {record.get('chunks')} chunks"
        else:
            detail = f"{record.get('query', '')!r} -> {record.get('hits')} hits"
        print(f"{record['step']:>3}. {record['kind']:<7} {record['outcome']:<9} {detail}  "
              f"tokens={record.get('completion_tokens')} tok/s={record.get('overall_tps')} "
              f"total={record.get('total_s', record.get('elapsed_s'))} s")
    return 0


def cmd_proxy(settings, args) -> int:
    mode = "public: cloud tiers allowed" if args.public else "private: cloud tiers refused"
    log = RunLog(settings.runs_dir, task=f"proxy ({mode})")
    gateway = Gateway(settings, log)
    server = make_server(Proxy(settings, gateway, private=not args.public), port=args.port or settings.proxy_port)
    host, port = server.server_address[:2]
    print(f"Serving tiers {', '.join(settings.tiers)} at http://{host}:{port}/v1 ({mode})")
    print(f"Run log: {log.path}\nCtrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        gateway.close()
    return 0


def cmd_codex(settings, args) -> int:
    if args.action == "index":
        return _codex_index(settings, args)
    try:
        items = load_catalog(args.catalog)
    except CatalogError as exc:
        print(f"catalog error: {exc}")
        return 1
    if args.action == "list":
        manifest = read_manifest(settings.codex_dir)
        for item in items:
            state = "have" if item.id in manifest else ("html" if item.kind == "html" else "-")
            print(f"{state:<5} {item.topic:<21} {item.id:<24} {item.title}")
        print(f"\n{len(manifest)} of {len(items)} in {settings.codex_dir}")
        return 0
    log = RunLog(settings.runs_dir, task=f"codex fetch into {settings.codex_dir}")
    try:
        outcomes = fetch(items, settings.codex_dir, log, only=args.only)
    except CatalogError as exc:
        print(f"catalog error: {exc}")
        return 1
    for item, outcome in outcomes:
        print(f"{outcome:<14} {item.topic}/{item.id}")
    failed = [item.id for item, outcome in outcomes if outcome not in ("downloaded", "present", "skipped_html")]
    print(f"\nManifest: {settings.codex_dir / 'manifest.csv'}\nRun log: {log.path}")
    if failed:
        print(f"Failed: {', '.join(failed)} (fix the URL in {args.catalog} and run again)")
    return 1 if failed else 0


def _codex_index(settings, args) -> int:
    log = RunLog(settings.runs_dir, task=f"codex index of {settings.codex_dir}")
    try:
        record = build_index(settings, log, force=args.force)
    except ValueError as exc:
        print(f"blocked: {exc}")
        return 1
    if record.get("error"):
        hint = ("Is llama-swap running? scripts/start_llama_swap.ps1" if settings.model_server == "llama-swap"
                else f"Is the embedding model loaded? lms load {settings.research.embed_model}")
        print(f"index failed: {record['error']}\n{hint}")
        return 1
    state = "already up to date" if record.get("current") else f"built in {record.get('elapsed_s')} s"
    print(f"Codex index {state}: {len(record.get('files', []))} PDFs, {record.get('chunks')} chunks\n"
          f"Run log: {log.path}")
    return 0


def cmd_research(settings, args) -> int:
    log = RunLog(settings.runs_dir, task=f"research: {args.question[:200]}")
    try:
        result = run_research(settings, args.question, log, tier=args.tier, search=args.search,
                              public=args.public, mode="report" if args.report else "quick")
    except PrivacyError as exc:
        print(f"blocked: {exc}")
        return 1
    except (TierNotReady, KeyError, ValueError) as exc:
        print(f"not ready: {exc}")
        return 1
    if result.error:
        print(f"research failed: {result.error}")
    if result.summary:
        print(result.report_path.read_text(encoding="utf-8"))
    print(f"Run folder: {result.run_dir}\nRun log: {log.path}")
    if result.summary and args.repair:
        return _repair(settings, result.run_dir, log, tier=None)
    if result.summary and args.verify:
        return _verify(settings, result.run_dir, log, tier=None, private=True)
    return 0 if result.summary and not result.error else 1


def _report_dir(settings, run: str) -> Path | None:
    """A research run folder, from its id or path; None (with a message) when it has no report."""
    run_dir = Path(run) if Path(run).is_dir() else settings.runs_dir / run
    if not (run_dir / "report.md").exists():
        print(f"no report.md in {run_dir}")
        return None
    return run_dir


def cmd_verify(settings, args) -> int:
    run_dir = _report_dir(settings, args.run)
    if run_dir is None:
        return 1
    log = RunLog(settings.runs_dir, task=f"verify: {run_dir.name}")
    return _verify(settings, run_dir, log, tier=args.tier, private=not args.public,
                   reload_every=args.reload_every)


def _verify(settings, run_dir: Path, log: RunLog, *, tier, private: bool, reload_every: int = 0) -> int:
    gateway = Gateway(settings, log)
    decider = Decider(settings, gateway, log, tier=tier) if private else None   # decisions are local only
    try:
        result = verify_run(run_dir, gateway, log, tier=tier, private=private, reload_every=reload_every,
                            reloader=lambda: reload_model(settings, tier), decider=decider)
    finally:
        if decider:
            decider.close()
        gateway.close()
    print((run_dir / "verification.md").read_text(encoding="utf-8"))
    print(f"Saved: {run_dir / 'verification.json'}")
    return _exit_code(result.summary())


def cmd_repair(settings, args) -> int:
    run_dir = _report_dir(settings, args.run)
    if run_dir is None:
        return 1
    log = RunLog(settings.runs_dir, task=f"repair: {run_dir.name}")
    return _repair(settings, run_dir, log, tier=args.tier, reload_every=args.reload_every)


def _repair(settings, run_dir: Path, log: RunLog, *, tier, reload_every: int = 0) -> int:
    gateway = Gateway(settings, log)
    decider = Decider(settings, gateway, log, tier=tier)
    try:
        result = repair_run(run_dir, gateway, log, tier=tier, reload_every=reload_every,
                            reloader=lambda: reload_model(settings, tier), decider=decider)
    except RepairError as exc:
        print(f"repair stopped, report unchanged: {exc}")
        return 1
    finally:
        decider.close()
        gateway.close()
    print((run_dir / "repair.md").read_text(encoding="utf-8"))
    print(f"Saved: {run_dir / 'report.md'} (original: report.original.md)")
    return _exit_code(result.after)


def _exit_code(summary: dict) -> int:
    """0 only when the citation check passes, which shows the checker accepts the report."""
    reasons = failures(summary)
    print(f"Citation check: {'FAIL (' + ', '.join(reasons) + ')' if reasons else 'pass'}. {CAVEAT}")
    return 1 if reasons else 0


def cmd_eval(settings, args) -> int:
    if args.bench:
        try:
            plan = _bench_plan(settings, args)
        except (BenchRefused, BenchSpecError, RetestLimit) as exc:
            print(f"Eval refused: {exc}")
            return 2
        return _bench_eval(settings, args, plan)
    if args.candidate or args.split or args.preflight or args.tavily_unchecked or args.variance_probe is not None:
        print("Eval refused: --candidate, --split, --preflight, --tavily-unchecked and --variance-probe need "
              "--bench (e.g. --bench evals/bench_v1.toml)")
        return 2
    if args.no_tavily:   # the fully local gate: no keyed search service at all
        settings.research.tavily_fallback = False
    questions_path = args.questions or "evals/research_questions.toml"
    questions = load_questions(questions_path)
    if args.only:
        questions = [q for q in questions if q.id in args.only]
    # offline mode runs by default only once Kiwix copies are configured
    modes = args.mode or [m for m in MODES if m != "offline" or settings.search.kiwix_books]
    try:
        out_dir, rows = run_eval(settings, questions, modes, verify_tier=args.verify_tier,
                                  reload=not args.no_reload, runs=RUNS if args.runs is None else args.runs,
                                  questions_path=questions_path, **_snapshot_options(args))
    except EvalAborted as exc:
        print(f"Eval aborted: {exc}")
        return 3
    return _eval_result(out_dir, rows)


BENCH_MODES = ("local", "hybrid")   # the candidate, and Gemini as a reference row
BENCH_DIAGNOSTIC_MODES = ("local-tavily", "hybrid-local")   # dev only; they split the facts gap by writer and search


def _snapshot_options(args) -> dict:
    return {"snapshot_dir": args.record_search or args.replay_search,
            "snapshot_mode": "replay" if args.replay_search else "record"}


def _eval_result(out_dir: Path, rows: list[dict]) -> int:
    print((out_dir / "summary.md").read_text(encoding="utf-8"))
    print(f"Saved: {out_dir / 'summary.csv'}")
    return 0 if rows and all(r.get("gate") == "pass" for r in rows) else 1


def _dirty_paths(porcelain: str) -> list[str]:
    """The repo-relative paths in `git status --porcelain` output ("XY path", or "XY old -> new"
    for a rename). _git strips its output, so the first line may have lost its leading space."""
    paths = []
    for line in porcelain.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2:
            paths.append(parts[1].split(" -> ")[-1].strip('"'))
    return paths


def _reseal_guard(rework, record_name, reseal, version):
    """Check a seal may be written; return the old record when re-sealing, else None."""
    if reseal:
        if not (rework / record_name).is_file():
            raise ValueError(f"{rework / record_name} is missing: nothing to re-seal")
        if calibration.read_looks(rework / "holdout_looks.csv"):
            raise ValueError("a holdout look is logged: re-sealing now would hide relabelling after seeing scores")
        return json.loads((rework / record_name).read_text(encoding="utf-8"))
    if (rework / record_name).is_file():
        raise ValueError(f"{rework / record_name} exists: the {version} holdout is sealed once")
    return None


def _repo_path(path: Path) -> str | None:
    """`path` relative to the repo root, as git names it, or None when it is outside the repo."""
    try:
        return Path(path).resolve().relative_to(Path(REPO_ROOT).resolve()).as_posix()
    except ValueError:
        return None


def _check_ledger_committed(ledger: Path, ledger_rel: str | None) -> None:
    """The test split counts attempts in one ledger per repo, results/bench_ledger.csv, as committed:
    tracked, in HEAD, and with every committed row still there (new rows may follow). Otherwise a
    second ledger, an uncommitted one, or a locally truncated one would reset the retest cap."""
    if ledger_rel is None or PurePosixPath(ledger_rel) != PurePosixPath(DEFAULT_LEDGER):
        raise BenchRefused(f"the test split records attempts only in this repo's {DEFAULT_LEDGER}, not {ledger}")
    if not _git("ls-files", "--error-unmatch", ledger_rel) or not _git("rev-parse", "--verify", "--quiet",
                                                                        f"HEAD:{ledger_rel}"):
        raise BenchRefused(f"{ledger_rel} is not committed (git-tracked and in HEAD); commit it first")
    committed = _git("show", f"HEAD:{ledger_rel}").replace("\r\n", "\n")   # _git strips the final newline
    current = ledger.read_text(encoding="utf-8").replace("\r\n", "\n") if ledger.is_file() else ""
    if committed and not (current.rstrip("\n") == committed or current.startswith(committed + "\n")):
        raise BenchRefused(f"{ledger_rel} no longer starts with its committed rows; restore them "
                           f"(git checkout HEAD -- {ledger_rel}) and add new attempts only after them")


def _check_tavily_credits(spec, ledger: Path, *, hybrid: bool, unchecked: bool) -> None:
    """BenchRefused unless the Tavily account has the credits this run needs. A count that can't be
    read passes only with --tavily-unchecked. No message here holds the key."""
    key = os.environ.get("TAVILY_API_KEY", "")   # _bench_plan has refused a run without one
    round_start = not any(r.get("split") == "test" and r.get("bench_version") == str(spec.version)
                          for r in read_ledger(ledger))
    need = preflight.credits_needed(round_start, hybrid)
    left = preflight.tavily_credits_left(key)
    if left is None:
        if not unchecked:
            raise BenchRefused(f"could not read the Tavily credits left ({preflight.TAVILY_USAGE_URL}); this run "
                               f"needs {need}. Check them at app.tavily.com, then add --tavily-unchecked")
        print(f"Warning: Tavily credits not checked (--tavily-unchecked); this run needs {need}")
    elif left < need:
        raise BenchRefused(f"the Tavily account has {left} credits left; this run needs {need}")


def _check_hybrid_writer(settings) -> None:
    """BenchRefused unless the tier that writes the hybrid reference has its key. Without it the proxy would
    answer every call on the local tier, and the reference can't be run again."""
    writer = MODES["hybrid"][0]
    tier = settings.tiers.get(writer)
    if tier is None:
        raise BenchRefused(f"--mode hybrid needs the tier {writer!r}, which the config doesn't have")
    if not tier.ready:
        raise BenchRefused(f"--mode hybrid needs {tier.api_key_env}, but {tier.api_key_env} is not set in the "
                           "environment, so the local model would write the reference")


def _bench_plan(settings, args) -> dict:
    """Everything a bench run needs, or BenchRefused. The spec sets the questions, runs and Tavily
    setting, so a frozen bench can't be overridden by a flag. The test split also needs a frozen,
    committed spec whose referee prompt is this code's, the committed ledger, a clean tree at a commit
    (the candidate key names it), the candidate's GGUF, the pinned referee, and room under the retest
    cap; a run with the Tavily fallback on needs TAVILY_API_KEY; under scoring 2, --mode hybrid on the test split or
    preflight needs its writer's key; llama-swap must serve the candidate GGUF that was hashed (on dev a mismatch, or no
    answer, is only a warning); last, the spec's [pins] (a warning too, except for a frozen spec on the
    test split or preflight); with the Tavily fallback on, the test split and the preflight also need
    enough Tavily credits. Cheap checks run first."""
    for flag, value in (("--questions", args.questions), ("--runs", args.runs)):
        if value is not None:
            raise BenchRefused(f"{flag} comes from the bench spec; leave it out with --bench")
    if not args.candidate:
        raise BenchRefused("--bench needs --candidate <name>, one of the spec's [candidates]")
    spec = load_bench(args.bench)
    ref = spec.candidates.get(args.candidate)
    if ref is None:
        raise BenchRefused(f"unknown candidate {args.candidate!r}; {args.bench} has: {', '.join(spec.candidates)}")
    tier = settings.tiers.get(ref.tier)
    if tier is None or tier.kind != "local":
        raise BenchRefused(f"candidate {args.candidate!r} runs on tier {ref.tier!r}, which is not a local tier in "
                           f"{args.config}")
    diagnostic = [m for m in BENCH_DIAGNOSTIC_MODES if m in (args.mode or [])]
    other = [m for m in args.mode or [] if m not in BENCH_MODES + BENCH_DIAGNOSTIC_MODES]
    if other:
        raise BenchRefused(f"with --bench only local mode runs, plus hybrid as a reference row (and on dev, the "
                           f"diagnostic modes {', '.join(BENCH_DIAGNOSTIC_MODES)}); not {', '.join(other)}")
    if spec.search != MODES["local"][1]:
        raise BenchRefused(f"the spec's search {spec.search!r} is not the local mode's {MODES['local'][1]!r}")
    split = args.split or "dev"
    test = split == "test"
    pre = bool(args.preflight)
    if args.tavily_fallback and args.no_tavily:
        raise BenchRefused("--tavily-fallback and --no-tavily contradict each other: one turns the Tavily top-up "
                           "on, the other off")
    if args.tavily_fallback and (test or pre):
        raise BenchRefused("--tavily-fallback is a dev-only flag: it runs on --split dev, not on the test split "
                           "or in a --preflight")
    if pre and args.split != "dev":
        raise BenchRefused("--preflight is a dev run; use --split dev")
    probe = args.variance_probe
    if probe is not None and (test or pre or probe < 1):
        raise BenchRefused("--variance-probe N reruns the dev questions N times (N at least 1): it runs on "
                           "--split dev, not on the test split or in a --preflight")
    if diagnostic and (test or pre):
        raise BenchRefused(f"{', '.join(diagnostic)} are dev-only diagnostics: they run on --split dev, not on "
                           "the test split or in a --preflight")
    if test or pre:
        changed = [flag for flag, value in (("--only", args.only), ("--verify-tier", args.verify_tier),
                                            ("--no-tavily", args.no_tavily), ("--replay-search", args.replay_search))
                   if value]
        if changed:
            raise BenchRefused("the test split and the preflight run the spec as written, with the candidate as "
                               f"checker: leave out {', '.join(changed)}")
    if _bench_fallback(spec, args) and not os.environ.get("TAVILY_API_KEY"):   # never run silently without Tavily
        raise BenchRefused("the Tavily fallback is on but TAVILY_API_KEY is not set in the environment")
    if spec.scoring == 2 and (test or pre) and "hybrid" in (args.mode or []):
        _check_hybrid_writer(settings)
    if test and not spec.frozen:
        raise BenchRefused(f"the test split needs a frozen bench spec (frozen = true in {args.bench}); "
                           "use --split dev until then")
    if test:   # the referee will judge this attempt with the spec's prompt, so it must be this code's
        check_prompt(spec)
    files = spec.questions.get(split) or []
    missing = [f for f in files if not Path(f).is_file()]
    if not files or missing:
        raise BenchRefused(f"{split} question files missing: {', '.join(missing) or 'none listed in the spec'}")
    questions = [q for f in files for q in load_questions(f)]
    if args.only:
        questions = [q for q in questions if q.id in args.only]
    if pre:
        questions = questions[:preflight.PREFLIGHT_QUESTIONS]
    ledger, spec_path = Path(args.ledger), Path(args.bench)
    ledger_rel, spec_rel = _repo_path(ledger), _repo_path(spec_path)
    commit = _git("rev-parse", "HEAD")
    # the ledger is the one file a test run is expected to leave changed; it doesn't touch the pipeline
    dirty = [p for p in _dirty_paths(_git("status", "--porcelain", "--untracked-files=no"))
             if (Path(REPO_ROOT) / p).resolve() != ledger.resolve()]
    if pre and (not commit or dirty):
        raise BenchRefused("preflight needs a clean git tree at a commit (the candidate key names it)"
                           + (": " + ", ".join(dirty[:5]) if dirty else ""))
    if test:
        if not commit:
            raise BenchRefused("the test split needs a git commit to name in the candidate key")
        _check_ledger_committed(ledger, ledger_rel)
        if spec_rel is None or not _git("ls-files", "--error-unmatch", spec_rel):
            raise BenchRefused(f"the test split needs the committed bench spec; {spec_path} is not git-tracked "
                               "in this repo")
        if spec_rel in dirty:
            raise BenchRefused(f"the bench spec {spec_rel} has uncommitted changes; a frozen spec changes only "
                               "as a new bench version, committed")
        if dirty:
            raise BenchRefused("the git tree has uncommitted changes (" + ", ".join(dirty[:5]) +
                               "); commit them first: the candidate key names the commit")
    gguf = os.environ.get(ref.gguf_env, "")
    if (test or pre) and not gguf:
        raise BenchRefused(f"candidate GGUF: environment variable {ref.gguf_env} is not set")
    if (test or pre) and not Path(gguf).is_file():
        raise BenchRefused(f"candidate GGUF: file from {ref.gguf_env} does not exist: {gguf}")
    if test:
        check_referee_pin(spec, os.environ)
    gguf_sha = sha256_file(Path(gguf)) if gguf and Path(gguf).is_file() else ""
    key = candidate_key(gguf_sha, commit, tier)
    if test:
        preflight.require_passed(key, Path(REPO_ROOT))
        check_attempt(ledger, spec.version, gguf_sha, key, getattr(args, "retest_reason", "") or "",
                      Path(REPO_ROOT) / "results" / f"bench_v{spec.version}_scorecard.csv",
                      spec.pass_line.min_facts_right, spec.pass_line.max_errors_through)
    # the hash above is of the file the shell names; llama-swap must serve that file (test or preflight: or refuse)
    warning = check_served_model(tier, gguf, f"candidate GGUF ({ref.gguf_env})", strict=test or pre,
                                 fetch=served_model_path)
    if warning:
        print(warning)
    modes = ["local"] + [m for m in ("hybrid", *BENCH_DIAGNOSTIC_MODES) if m in (args.mode or []) and not pre]
    named = lambda path: _repo_path(Path(path)) or Path(path).as_posix()
    snapshot = "replay" if args.replay_search else "record" if args.record_search else None
    bench = {"version": spec.version, "split": split, "run_class": "bench" if probe is None else "variance_probe", "candidate": args.candidate, "candidate_key": key,
             "candidate_gguf_sha256": gguf_sha, "tree_clean": bool(commit) and not dirty,
             "question_files": {named(f): sha256_file(Path(f)) for f in files},
             "spec": {"path": named(spec_path), "sha256": sha256_file(spec_path)},
             "referee_prompt_version": PROMPT_VERSION, "referee_prompt_hash": prompt_hash_for(spec.scoring),
             "ledger": ledger_rel if test else None,
             "search": {"tavily_fallback": _bench_fallback(spec, args), "snapshot": snapshot},
             "retest_reason": (getattr(args, "retest_reason", "") or "").strip()}
    server = None
    if spec.pins:
        server = server_info(settings, ref.tier)   # run_eval records this same reading
        problems = pin_problems(spec, server=server, seed=settings.seed,
                                question_hashes=pinned_question_hashes(spec, Path(REPO_ROOT), bench["question_files"]),
                                tier_models={name: t.model for name, t in settings.tiers.items()})
        if problems and spec.frozen and (test or pre):
            raise BenchRefused("this run doesn't match the spec's [pins]:\n  " + "\n  ".join(problems))
        for problem in problems:
            print(f"Warning: {problem}")
    if (test or pre) and spec.tavily_fallback:   # last: it is the one call that leaves this PC
        _check_tavily_credits(spec, ledger, hybrid="hybrid" in modes, unchecked=args.tavily_unchecked)
    return {"spec": spec, "tier": ref.tier, "questions": questions, "modes": modes, "test": test,
            "commit": commit, "bench": bench, "preflight": pre, "server": server,
            "runs": spec.runs if probe is None else probe}


def _command(args) -> str:
    """The command line that ran this, to repeat after fixing something."""
    return subprocess.list2cmdline(["python", "-m", "assistant", *getattr(args, "argv", [])])


def _ledger_locked(exc: OSError, command: str) -> None:
    print(f"Could not write {DEFAULT_LEDGER}: {exc}")
    print(f"Close {DEFAULT_LEDGER} (e.g. in Excel) and run: {command}")


def _mark_error_command(eval_id: str) -> str:
    return (f'python -c "from assistant.ledger import finish_attempt; '
            f"finish_attempt('{DEFAULT_LEDGER}', '{eval_id}', 'error')\"")


def _bench_fallback(spec, args) -> bool:
    """Whether the Tavily top-up is on: the spec says so, or a dev run asks for it (never with --no-tavily)."""
    return bool((spec.tavily_fallback or args.tavily_fallback) and not args.no_tavily)


def _bench_eval(settings, args, plan: dict) -> int:
    """Run the candidate. On the test split the attempt goes in the ledger before the first
    question, and is marked "error" if the eval raises or any of the candidate's own (local) runs
    has no checked report; a failed hybrid reference row doesn't count. The scorecard decides passed
    or missed later. A ledger that can't be written (open in Excel) is reported with the command to
    run once it is closed; it never hides an exception from the eval itself."""
    spec, bench, ledger = plan["spec"], plan["bench"], Path(args.ledger)
    settings.research.tavily_fallback = _bench_fallback(spec, args)
    settings.research.gaps_section = spec.gaps_section   # the spec decides, not the user's config
    eval_id = new_run_id()
    attempt = f"eval-{eval_id}"
    if plan["preflight"]:
        down, warned = preflight.search_problems(settings)
        for line in warned:
            print(f"warning: {line}")
        if down:
            return _preflight_result(bench["candidate_key"], "", down)
    if plan["test"]:
        try:
            record_attempt(ledger, {"bench_version": spec.version, "candidate": bench["candidate"],
                                    "candidate_key": bench["candidate_key"],
                                    "gguf_sha256": bench["candidate_gguf_sha256"], "git_commit": plan["commit"],
                                    "split": "test", "eval_id": attempt, "note": bench["retest_reason"],
                                    "preflight": f"{preflight.PREFLIGHT_DIR}/{bench['candidate_key']}.json",
                                    "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        except OSError as exc:   # nothing has run yet: the same command starts the attempt
            _ledger_locked(exc, _command(args))
            return 1
    try:
        base_url = settings.tier(plan["tier"]).base_url
        out_dir, rows = run_eval(settings, plan["questions"], plan["modes"], verify_tier=args.verify_tier,
                                 reload=not args.no_reload, runs=plan["runs"], candidate_tier=plan["tier"],
                                 bench=bench, eval_id=eval_id, matcher_version=spec.matcher_version,
                                 **_snapshot_options(args),
                                 **({"server": plan["server"]} if plan["server"] else {}),
                                 offload_probe=lambda: parse_offload(fetch_llama_swap_log(base_url)))
    except BaseException as stopped:   # a crash or Ctrl-C still used up the attempt
        if plan["test"]:
            try:
                finish_attempt(ledger, attempt, "error")
            except OSError as exc:   # report it, then re-raise the eval's own exception
                _ledger_locked(exc, _mark_error_command(attempt))
        if isinstance(stopped, EvalAborted):
            print(f"Eval aborted: {stopped}")
            if plan["preflight"]:   # an older passing record for this key must not stay valid
                return _preflight_result(bench["candidate_key"], attempt, [f"eval aborted: {stopped}"])
            return 3
        raise
    if plan["preflight"]:
        logs = [Path(settings.runs_dir) / f"{r['run_id']}.jsonl" for r in rows if r.get("run_id")]
        logs = [p for p in logs if p.is_file()]
        problems = (preflight.run_problems(rows, spec.fit) + preflight.log_problems(logs, settings.tier(plan["tier"]))
                    + ([] if logs else ["no run logs found"]))
        _eval_result(out_dir, rows)
        return _preflight_result(bench["candidate_key"], attempt, problems)
    own = [r for r in rows if (r.get("mode") or "local") == "local"]
    if plan["test"] and (not own or any(r.get("outcome") != "ok" for r in own)):
        try:
            finish_attempt(ledger, attempt, "error")
        except OSError as exc:
            _eval_result(out_dir, rows)
            _ledger_locked(exc, _mark_error_command(attempt))
            return 1
    code = _eval_result(out_dir, rows)
    if plan["test"]:
        print(f"Test attempt {attempt} is in {ledger}; commit that file.")
    return code


def _preflight_result(key: str, eval_id: str, problems: list[str]) -> int:
    path = preflight.write_record(key, eval_id, problems, Path(REPO_ROOT))
    print(f"Preflight {'FAILED' if problems else 'passed'} for candidate key {key}; record: {path}")
    for problem in problems:
        print(f"  - {problem}")
    return 4 if problems else 0


def cmd_rescore(settings, args) -> int:
    rows = rescore(Path(args.eval_dir), load_questions(args.questions), settings.runs_dir)
    print((Path(args.eval_dir) / "rescore.md").read_text(encoding="utf-8"))
    return 0 if rows else 1


def _one_line(exc: BaseException) -> str:
    return "; ".join(line.strip() for line in str(exc).splitlines() if line.strip()) or type(exc).__name__


def _holdout_runs_before_look(eval_dir: Path) -> list[str]:
    """Per holdout round (v2, v3), "round: run ids": the eval's run_ids that the round's holdout pairs
    (results/calibration_v<N>_holdout.csv, v3: calibration_v3_pairs.csv) draw on, while that round's
    holdout_looks.csv logs no look yet. A round with a look logged, or no pairs file, adds nothing."""
    results = Path(REPO_ROOT) / "results"
    runs = [r.get("run_id") or "" for r in calibration._read(eval_dir / "summary.csv")]
    out = []
    for version, pairs_name in (("v2", V2_HOLDOUT_FILE), ("v3", V3_PAIRS_FILE)):
        pairs = results / pairs_name
        if not pairs.is_file() or calibration.read_looks(results / f"referee_rework_{version}" / "holdout_looks.csv"):
            continue
        held = {r.get("run_id") for r in calibration._read(pairs)}
        found = sorted({run for run in runs if run and run in held})
        if found:
            out.append(f"{version}: " + ", ".join(found))
    return out


def cmd_referee(settings, args) -> int:
    """Judge the finished eval's reports with the pinned referee (README: research bench). A test-split
    eval is judged only once its attempt is in the committed ledger at HEAD. Every refusal is one
    line and exit code 1."""
    if args.words[0] == "calibrate":
        return cmd_calibrate(settings, args)
    if args.words[0] == "audit":
        return cmd_audit(args)
    eval_dir = Path(args.words[0])
    if not (eval_dir / "summary.csv").is_file():
        print(f"Referee refused: {eval_dir} is not a finished eval folder (no summary.csv)")
        return 1
    held = _holdout_runs_before_look(eval_dir)
    if held:
        print("Referee refused: these runs hold holdout sentences, judged only after the sealed look "
              "(results/referee_rework_v<N>/holdout_looks.csv): " + "; ".join(held))
        return 2
    log = RunLog(settings.runs_dir, task=f"referee {eval_dir.name}")
    gateway = Gateway(settings, log)
    try:
        rows = score_eval(eval_dir, load_bench(args.bench), settings, gateway,
                          committed_ledger=_git("show", f"HEAD:{DEFAULT_LEDGER}") or None)
    except (BenchSpecError, TierNotReady, PrivacyError, KeyError, OSError, ValueError, httpx.HTTPError) as exc:
        print(f"Referee refused: {_one_line(exc)}")
        return 1
    finally:
        gateway.close()
    print((eval_dir / "referee.md").read_text(encoding="utf-8"))
    print(f"Saved: {eval_dir / 'referee.csv'}")
    incomplete = [r for r in rows if not r.get("complete")]
    if incomplete:
        print(f"{len(incomplete)} of {len(rows)} runs are incomplete: some judgements failed on a transient "
              "error (connection, timeout, server busy); run the same command again to judge them.")
    failed = sum(int(r.get("referee_failed") or 0) for r in rows)
    if failed:
        total = sum(int(r.get("statements") or 0) for r in rows)
        print(f"The referee could not judge {failed} of {total} statements (counted as unclear); the "
              "scorecard shows the share and refuses a card above [referee] max_referee_failed.")
    return 0 if rows and not incomplete else 1


def cmd_audit(args) -> int:
    """referee audit sample <eval dir> [--n N --seed S] | score <labelled csv> <eval dir>: hand-label a
    sample of the referee's verdicts, then show errors through corrected by the labels."""
    action, paths = (args.words[1:2] or [""])[0], args.words[2:]
    try:
        if args.strata:   # never falls through to the three-weight audit
            if len(paths) == 1 and action in ("sample", "score"):
                return _audit_strata(action, Path(paths[0]), args)
            action = ""
        if action == "sample" and len(paths) == 1:
            eval_dir = Path(paths[0])
            try:
                candidate = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8"))["bench"]["candidate"]
            except (OSError, KeyError, TypeError, ValueError):
                candidate = "eval"
            target = Path(REPO_ROOT) / "results" / "referee_audit" / f"{candidate}_{eval_dir.name.removeprefix('eval-')}.csv"
            if target.exists():   # a second draw would blank Van's hand labels
                print(f"Audit refused: {target} already exists; move it aside to draw a new sample")
                return 1
            kwargs = {key: value for key, value in (("n", args.n), ("seed", args.seed)) if value is not None}
            rows = referee_audit.sample(eval_dir, **kwargs)
            if not rows:   # an empty sheet would block the next draw
                print("Audit refused: the draw has no statements, so nothing was written")
                return 1
            out = referee_audit.write_sheet(rows, target)
            print(f"Wrote {len(rows)} statements to {out} (passages beside it). Fill `label` with supported or "
                  f"not_supported, then run: python -m assistant referee audit score {out} {eval_dir}")
            return 0
        if action == "score" and len(paths) == 2:
            print(referee_audit.score_table(referee_audit.score(Path(paths[0]), Path(paths[1]))))
            return 0
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"Audit refused: {_one_line(exc)}")
        return 1
    print("Usage: referee audit sample <eval dir> [--n N --seed S] | referee audit score <labelled csv> <eval dir>"
          " | with --strata: referee audit sample <eval dir> | score <labelled csv>")
    return 2


def _audit_strata(action: str, path: Path, args) -> int:
    """sample: the two-stratum sheet in the eval folder (under runs/, never committed). score: its
    labels, saved as numbers only under results/ for the scorecard."""
    if action == "sample":
        target = path / "audit.csv"
        for kept in (target, path / "audit_key.json"):   # hand labels, and the key they score against
            if kept.exists():
                print(f"Audit refused: {kept} already exists; move it aside to draw a new sample")
                return 1
        kwargs = {key: value for key, value in (("n", args.n), ("seed", args.seed)) if value is not None}
        rows, key = referee_audit.sample_strata(path, **kwargs)
        if not rows:
            print("Audit refused: the draw has no statements, so nothing was written")
            return 1
        out = referee_audit.write_strata(rows, key, target)
        unfound = sorted({row["run_id"] for row in rows if not row["_question"]})
        if unfound:
            print(f"Warning: no question text for run {', '.join(unfound)}; the passages file leaves it out")
        print(f"Wrote {len(rows)} statements to {out} (passages and key beside it; don't open the key). Fill "
              f"`label` with supported, not_supported or unclear, then run: "
              f"python -m assistant referee audit score {out} --strata")
        return 0
    key = Path(args.key) if args.key else path.with_name(f"{path.stem}_key.json")
    if not key.is_file():
        print(f"Audit refused: no key file {key}; if the sheet was saved under another name, pass --key FILE "
              "(the _key.json written with the sample)")
        return 1
    result = referee_audit.score_strata(path, key)
    saved = Path(REPO_ROOT) / scorecard.AUDIT_DIR / f"{result['eval_id']}.json"
    saved.parent.mkdir(parents=True, exist_ok=True)
    saved.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Errors through, raw: {result['raw']:.1%}; audit-corrected: {result['corrected']:.1%} "
          f"(95% interval {result['ci_low']:.1%} to {result['ci_high']:.1%}); {result['n']} labelled, "
          f"{result['unclear']} of them unclear. {scorecard.RAW_DECIDES}")
    print(f"Saved: {saved}")
    return 0


def _scored(card) -> str:
    return "passed" if card.passes else "missed"


def cmd_scorecard(settings, args) -> int:
    """Fit, refereed quality and rank of bench evals (assistant/scorecard.py). Exit 1 when refused.
    On the test split, every eval's attempt must already be in the committed ledger at HEAD and in
    the working ledger; only then is anything written. Each attempt is marked passed or missed in
    results/bench_ledger.csv (one already marked "error" stays so), which is to be committed next.
    A final status never changes: an attempt already passed or missed that now scores the other way
    is refused before anything is written.
    The default output and the calibration report live in the repo's results/, whatever the cwd."""
    spec_path = Path(args.bench)
    try:
        spec = load_bench(spec_path)
        cards, reference = scorecard.build_cards([Path(d) for d in args.eval_dirs], spec,
                                                 committed_ledger=_git("show", f"HEAD:{DEFAULT_LEDGER}") or None,
                                                 spec_sha256=sha256_file(spec_path))
        ranked = scorecard.rank(cards, spec.pass_line)
    except (scorecard.ScorecardRefused, BenchSpecError, OSError, ValueError) as exc:
        print(f"Scorecard refused: {exc}")
        return 1
    test = bool(ranked) and ranked[0].split == "test"
    ledger = Path(REPO_ROOT) / DEFAULT_LEDGER
    if test:   # check every attempt before writing any, so a refusal leaves the ledger as it was
        status = {r.get("eval_id"): r.get("status", "") for r in read_ledger(ledger)}
        lost = [c.eval_id for c in ranked if c.eval_id not in status]
        if lost:
            print(f"Scorecard refused: {', '.join(lost)} not in the working {DEFAULT_LEDGER}, though HEAD has "
                  f"them; restore it (git checkout HEAD -- {DEFAULT_LEDGER}) and run again")
            return 1
        for card in ranked:
            card.ledger_status = status[card.eval_id]
        changed = [f"{c.eval_id} is already {c.ledger_status}, not {_scored(c)}" for c in ranked
                   if c.ledger_status in ("passed", "missed") and c.ledger_status != _scored(c)]
        if changed:   # a final status never changes (assistant/ledger.py)
            print(f"Scorecard refused: {'; '.join(changed)} in {DEFAULT_LEDGER}; a final status is not changed")
            return 1
    results = Path(REPO_ROOT) / "results"
    calibration_file = results / f"calibration_v{spec.version}_{spec.referee.tier}.md"
    calibration_md = calibration_file.read_text(encoding="utf-8") if calibration_file.is_file() else None
    # the test split's scorecard is the bench's result; a dev one is named so it can't pass for it
    name = f"bench_v{spec.version}_scorecard.md" if test else f"bench_v{spec.version}_{(ranked[0].split if ranked else '') or 'dev'}_scorecard.md"
    out = Path(args.out) if args.out else results / name
    scorecard.write_scorecard(out, ranked, spec, calibration_md=calibration_md, reference=reference)
    print(out.read_text(encoding="utf-8"))
    print(f"Saved: {out} and {out.with_suffix('.csv')}")
    if test:
        try:   # one write for every attempt; an attempt marked "error" keeps it
            finish_attempts(ledger, {c.eval_id: _scored(c) for c in ranked if c.ledger_status != "error"})
        except AttemptFinal as exc:   # changed since the check above
            print(f"Scorecard refused: {exc}")
            return 1
        except OSError as exc:
            _ledger_locked(exc, _command(args))
            return 1
        kept = sum(c.ledger_status == "error" for c in ranked)
        print(f"Marked {len(ranked) - kept} test attempts passed or missed in {DEFAULT_LEDGER}"
              + (f" ({kept} already marked error, kept as error)" if kept else "") + "; commit that file.")
    return 0


def _tracked(path: Path) -> bool:
    rel = _repo_path(path)
    return bool(rel) and bool(_git("ls-files", "--error-unmatch", rel))


# round v2: the 210 v1 pairs (v1 dev plus v1 holdout, read for errors) are all dev (referee calibration v2 plan)
V2_DEV_FILES = ("calibration_v1_dev.csv", "calibration_v1_holdout.csv")
V2_HOLDOUT_FILE = "calibration_v2_holdout.csv"
V3_PAIRS_FILE = "calibration_v3_pairs.csv"


def _refuse_v2_holdout_pairs(paths, results: Path) -> None:
    """ValueError, naming the pair_ids, when any of these CSVs holds a pair of a holdout (v2 or v3): a
    pair_id starting with the round's prefix (v, w), a pair_id of the file sealed in
    referee_rework_v<N>/holdout.json, or a sentence (sentence_key) of that file, of the round's
    holdout CSV (v3: pairs CSV) or of the v3 sealed pairs file. Every run except `--round v2 --split
    holdout --look N` and `--round v3 --look N`, which have their own checks, calls this before judging. A
    CSV that does not exist holds nothing to judge and is skipped; a holdout.json whose file is
    missing or unreadable refuses."""
    rows = [r for path in map(Path, paths) if path.is_file() for r in calibration._read(path)]
    if not rows:
        return
    for version, prefix, base_name, look_words in (
            ("v2", calibration.V2_PREFIX, V2_HOLDOUT_FILE, "--round v2 --split holdout --look N"),
            ("v3", calibration.V3_PREFIX, V3_PAIRS_FILE, "--round v3 --look N")):
        record, held_ids, held = results / f"referee_rework_{version}" / "holdout.json", set(), [results / base_name]
        if record.is_file():
            sealed_record = json.loads(record.read_text(encoding="utf-8"))
            sealed_names = [sealed_record["holdout"]["file"]] + (
                [sealed_record["pairs"]["file"]] if version == "v3" else [])
            for name in sealed_names:
                sealed = Path(REPO_ROOT) / name
                if not sealed.is_file():
                    raise ValueError(f"{record} seals {sealed}, which is missing, so the {version} holdout pairs "
                                     "can't be kept out")
                held_ids |= {r["pair_id"] for r in calibration._read(sealed)}
                held.append(sealed)
        keys = {calibration.sentence_key(r.get("statement", "")) for path in held if path.is_file()
                for r in calibration._read(path)}
        bad = [r.get("pair_id", "") for r in rows
               if (r.get("pair_id") or "").strip().lower().startswith(prefix)
               or r.get("pair_id") in held_ids or calibration.sentence_key(r.get("statement", "")) in keys]
        if bad:
            raise ValueError(f"{version} holdout pairs are judged only in a sealed look ({look_words}); "
                             "this CSV holds " + ", ".join(bad[:10]) + (" ..." if len(bad) > 10 else ""))


def _check_v2_dev(paths, results: Path) -> None:
    """ValueError unless the CSVs hold exactly the v1 pairs (V2_DEV_FILES): every pair_id once, none
    missing or added, and each with its v1 sentence, so a reused v1 id with another sentence is refused."""
    v1: dict[str, str] = {}
    for name in V2_DEV_FILES:
        if not (results / name).is_file():
            raise ValueError(f"round v2 needs the v1 pairs as dev: missing {results / name}")
        for row in calibration._read(results / name):
            if row["pair_id"] in v1:
                raise ValueError(f"pair id {row['pair_id']} is in the v1 files twice")
            v1[row["pair_id"]] = calibration.sentence_key(row.get("statement", ""))
    given = [r for path in map(Path, paths) for r in calibration._read(path)]
    ids = [r.get("pair_id", "") for r in given]
    seen, twice = set(), []
    for pair_id in ids:
        if pair_id in seen:
            twice.append(pair_id)
        seen.add(pair_id)
    problems = []
    if twice:
        problems.append("pair ids used twice: " + ", ".join(twice[:10]))
    extra = [k for k in ids if k not in v1]
    if extra:
        problems.append("not v1 pairs: " + ", ".join(extra[:10]))
    missing = sorted(set(v1) - seen)
    if missing:
        problems.append(f"missing {len(missing)} v1 pairs: " + ", ".join(missing[:10]) + (" ..." if len(missing) > 10 else ""))
    changed = [r["pair_id"] for r in given if r.get("pair_id") in v1
               and calibration.sentence_key(r.get("statement", "")) != v1[r["pair_id"]]]
    if changed:
        problems.append("v1 ids with another sentence: " + ", ".join(changed[:10]))
    if problems:
        raise ValueError(f"round v2 dev runs take exactly the {len(v1)} v1 pairs (run with no CSV to read both v1 "
                         "files); " + "; ".join(problems))


def _holdout_ids(rework: Path, record: str = "split.json") -> set[str]:
    """pair_ids of the holdout recorded in split.json (round v2: holdout.json), or none before it.
    A relative file name there is taken from the repo root."""
    split_file = rework / record
    if not split_file.is_file():
        return set()
    holdout = Path(REPO_ROOT) / json.loads(split_file.read_text(encoding="utf-8"))["holdout"]["file"]
    return {r["pair_id"] for r in calibration._read(holdout)} if holdout.is_file() else set()


def _require_clean_tree() -> None:
    dirty = _dirty_paths(_git("status", "--porcelain", "--untracked-files=no"))
    if dirty:
        raise ValueError("a holdout look needs a clean git tree (commit the frozen setups and the look log "
                         "first); changed: " + ", ".join(dirty[:5]))


def _require_committed(paths, looks_file: Path) -> None:
    for needed in paths:
        if not needed.is_file() or not _tracked(needed):
            raise ValueError(f"a holdout look needs {needed} committed")
    if looks_file.is_file() and not _tracked(looks_file):
        raise ValueError(f"commit {looks_file} before the next look")


def _check_holdout_look(labelled: Path, look, rework: Path, record: str = "split.json") -> list[dict]:
    """The frozen setups to score, or ValueError unless a holdout look may start: a clean git tree,
    split.json (round v2: holdout.json), the holdout CSV and frozen_setups.toml all committed, the
    holdout CSV unchanged since the split (or seal), and the look number the next one (at most
    calibration.MAX_HOLDOUT_LOOKS)."""
    if look is None:
        raise ValueError("--split holdout needs --look 1 or --look 2")
    _require_clean_tree()
    split_file, setups_file, looks_file = rework / record, rework / "frozen_setups.toml", rework / "holdout_looks.csv"
    _require_committed((split_file, labelled, setups_file), looks_file)
    recorded = json.loads(split_file.read_text(encoding="utf-8"))["holdout"]["sha256"]
    if calibration._sha256(labelled) != recorded:
        raise ValueError(f"{labelled} is not the holdout recorded in {record}")
    calibration.check_look(calibration.read_looks(looks_file), look)
    return calibration.load_setups(setups_file, v2=record == "holdout.json")


V3_SETUP_NAMES = ("minicheck", "qwen")


def _check_v3_look(results: Path, look, setup_choice: str, retry) -> tuple[Path, list[dict], str]:
    """(adjudicated holdout CSV, the selected frozen setups, the technical-retry reason), or ValueError
    unless a v3 look may start: the v3 seal exists and the pairs CSV, both label files and the adjudicated
    CSV still match it, the tree is clean with the seal, those files and the v2 frozen_setups.toml
    committed, the code still matches that file's pins (prompt hash, detail check, remark rule), and the
    look is the next one (look 2 only with a technical-retry reason, and only while look_1.md shows no
    verdict). The setups come from results/referee_rework_v2/frozen_setups.toml, never from a v3 copy,
    primary (minicheck) first whatever the file's order; the v2 holdout_looks.csv, whose look-1 rows
    _check_v3_setups_match_v2_look compares them with, must be committed too."""
    if look is None:
        raise ValueError("round v3 runs are looks only: --look 1 or --look 2")
    rework = results / "referee_rework_v3"
    record = calibration.check_v3_seal(rework / "holdout.json", Path(REPO_ROOT))
    reason = calibration.check_technical_retry(look, retry)
    if setup_choice == "qwen":
        raise ValueError("--setup qwen alone is refused: qwen can only run in the same look as minicheck, the "
                         "primary setup that decides H3; use --setup minicheck or --setup all")
    if setup_choice not in ("minicheck", "all"):
        raise ValueError(f"--setup is minicheck or all, not {setup_choice}")
    _require_clean_tree()
    setups_file, looks_file = results / "referee_rework_v2" / "frozen_setups.toml", rework / "holdout_looks.csv"
    sealed = [Path(REPO_ROOT) / record["pairs"]["file"], Path(REPO_ROOT) / record["labels"]["van"]["file"],
              Path(REPO_ROOT) / record["labels"]["claude"]["file"], Path(REPO_ROOT) / record["holdout"]["file"]]
    settled = [Path(REPO_ROOT) / record["disagreements"]["file"]] if record["disagreements"] else []
    _require_committed([rework / "holdout.json", setups_file, results / "referee_rework_v2" / "holdout_looks.csv",
                        *sealed, *settled], looks_file)
    calibration.check_look(calibration.read_looks(looks_file), look)
    earlier = rework / f"look_{look - 1}.md"
    if look > 1 and earlier.is_file() and "\nH3: " in earlier.read_text(encoding="utf-8-sig"):
        raise ValueError(f"{earlier} already shows the H3 verdict; look {look} is allowed only when it is logged "
                         "before any verdict is read")
    calibration.check_frozen_pins(setups_file, PROMPT_HASH, DETAIL_CHECK_VERSION, REMARK_RULE_VERSION)
    setups = calibration.load_setups(setups_file, v2=True)
    wanted = V3_SETUP_NAMES if setup_choice == "all" else (setup_choice,)
    missing = [n for n in wanted if n not in {s["name"] for s in setups}]
    if missing:
        raise ValueError(f"{setups_file} has no setup {', '.join(missing)}")
    chosen = sorted((s for s in setups if s["name"] in wanted), key=lambda s: s["name"] != calibration.V3_PRIMARY)
    return sealed[3], chosen, reason


def _check_v3_setups_match_v2_look(results: Path, setups: list[dict]) -> None:
    """ValueError unless each prepared setup's setup_hash and referee file sha256 equal its look-1 row in
    results/referee_rework_v2/holdout_looks.csv: a v3 look scores exactly what v2 look 1 scored, so an
    edited threshold, format or context in frozen_setups.toml (which the prompt hash does not cover) is
    refused."""
    looks_file = results / "referee_rework_v2" / "holdout_looks.csv"
    first = {r.get("setup"): r for r in calibration.read_looks(looks_file) if str(r.get("look", "")).strip() == "1"}
    problems = []
    for setup in setups:
        row = first.get(setup["name"])
        if row is None:
            problems.append(f"setup {setup['name']} has no look-1 row")
            continue
        if normal_hash(row.get("setup_hash")) != setup_hash(setup["pin"]):
            problems.append(f"setup {setup['name']}: setup hash {setup_hash(setup['pin'])} is not v2 look 1's "
                            f"{normal_hash(row.get('setup_hash'))}")
        if normal_hash(row.get("referee_sha256")) != normal_hash(setup["sha"]):
            problems.append(f"setup {setup['name']}: referee sha256 {setup['sha']} is not v2 look 1's "
                            f"{normal_hash(row.get('referee_sha256'))}")
    if problems:
        raise ValueError(f"a v3 look scores the setups of v2 look 1 unchanged ({looks_file}): " + "; ".join(problems))


def _fmt_num(value, pattern: str = "{:.3f}") -> str:
    return "n/a" if value is None else pattern.format(value)


def _share(count: int, total: int) -> str:
    return f"{count} of {total}" + (f" ({count / total:.1%})" if total else "")


def _metrics_lines(m: dict) -> list[str]:
    """The run_metrics section of a v2 report."""
    labels = calibration.LABELS
    lines = ["", "## Agreement with the labels", "",
             f"- judged pairs: {m['pairs']} (pairs labelled unclear are not judged)",
             f"- Cohen's kappa (labels vs verdicts): {_fmt_num(m['kappa'])} (over {', '.join(labels)})",
             f"- balanced accuracy: {_fmt_num(m['balanced_accuracy'])} (mean of the two recalls)",
             f"- minutes per 100 judged pairs (remark-rule pairs excluded): {_fmt_num(m['minutes_per_100'], '{:.1f}')} "
             "(summed judge time)",
             f"- referee_failed: {_share(m['referee_failed'], m['pairs'])}",
             f"- quote_unmatched: {m['quote_unmatched']}",
             f"- caught by the remark rule (\"{calibration.REMARK_REASON}\"): {_share(m['remark'], m['pairs'])}; "
             f"{m['remark_not_supported']} of them labelled not_supported",
             "", "Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)", "",
             "| label \\ verdict | " + " | ".join(labels) + " |", "|---" * (len(labels) + 1) + "|"]
    lines += [f"| {label} | " + " | ".join(str(m["confusion"][label][v]) for v in labels) + " |" for label in labels]
    return lines


def _calibration_report(path: Path, tier: str, spec, result: dict, passed: bool, sha: str = "", pin=None,
                        distinct: dict | None = None, metrics: dict | None = None) -> None:
    """results/calibration_v<version>_<tier>.md: both recalls with intervals, the verdict, and what pins them.
    `distinct` (round v2) adds both recalls counted once per distinct sentence; `metrics` (round v2,
    calibration.run_metrics) adds kappa, balanced accuracy, timing, failure and remark-rule counts
    and the confusion matrix."""
    lines = [f"# Referee calibration: {tier}", "", f"**{'PASS' if passed else 'FAIL'}**", ""]
    for label, minimum in (("supported", spec.referee.min_supported_recall),
                           ("not_supported", spec.referee.min_not_supported_recall)):
        hits, total, interval = result[label]
        rate = f"{hits / total:.3f}" if total else "n/a"
        ci = f"; 95% interval {interval[0]:.3f} to {interval[1]:.3f}" if interval else ""
        lines.append(f"- {label} recall: {hits} of {total} = {rate}{ci}; minimum {minimum} "
                     f"({'pass' if total and hits / total >= minimum else 'fail'})")
    for label in (("supported", "not_supported") if distinct else ()):
        hits, total, interval = distinct[label]
        rate = f"{hits / total:.3f}" if total else "n/a"
        ci = f"; 95% interval {interval[0]:.3f} to {interval[1]:.3f}" if interval else ""
        lines.append(f"- {label} recall per distinct sentence (first pair by pair_id): {hits} of {total} = {rate}{ci}")
    lines += [f"- labelled unclear (excluded): {result['unclear_labels']}",
              f"- judgements that failed (gateway or reply errors, counted as misses): {result.get('referee_errors', 0)}",
              f"- prompt version: {PROMPT_VERSION}", f"- prompt hash: {PROMPT_HASH}",
              f"- referee setup: {describe(pin)} (setup hash {setup_hash(pin)})"]
    if sha:
        lines.append(f"- referee GGUF sha256: {sha}")
    if metrics:
        lines += _metrics_lines(metrics)
    lines += ["", REFEREE_CAVEAT]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _dev_question_ids(spec) -> set[str]:
    """Ids of every dev question named in the bench spec; these are kept out of calibration samples."""
    ids: set[str] = set()
    for path in spec.questions.get("dev", []):
        path = Path(path) if Path(path).is_absolute() or Path(path).is_file() else Path(REPO_ROOT) / path
        ids |= {q.id for q in load_questions(path)}
    return ids


def _prepared_pin(referee, pin):
    """The spec's referee table with a setup's tier, file variable, kind, format, context and threshold."""
    return replace(referee, **{key: getattr(pin, key) for key in
                               ("tier", "gguf_env", "kind", "checker_format", "checker_context", "threshold")})


def _prepare_setups(setups: list[dict], spec, settings) -> None:
    """Put each setup's pin on the spec, check its referee file against the environment, the pinned
    sha256 and the served model, and set setup["sha"]; ValueError or the checks' own errors refuse, so
    nothing is judged or logged with a file that is not the frozen one."""
    for setup in setups:
        setup["pin"] = _prepared_pin(spec.referee, setup["pin"])
        check_referee_kind(setup["pin"])
        check_referee_pin(replace(spec, referee=setup["pin"]), os.environ)
        env_gguf = os.environ.get(setup["pin"].gguf_env, "")
        setup["sha"] = sha256_file(Path(env_gguf)) if env_gguf else ""
        if setup["referee_sha256"] and normal_hash(setup["referee_sha256"]) != setup["sha"]:
            raise ValueError(f"setup {setup['name']}: {setup['pin'].gguf_env} is not the file frozen_setups.toml pins")
        check_served_model(settings.tier(setup["tier"]), env_gguf, "referee GGUF", strict=True,
                           fetch=served_model_path)


def _save_v3_setup(rework: Path, look: int, setup: dict) -> None:
    """Right after a setup is judged: count its transient-error rows as referee_failed (a look has no
    rerun) and write its verdict CSV, so a later crash keeps it."""
    rows = setup["rows"]
    setup["server_errors"] = calibration.v3_count_server_errors(rows)
    for row in rows:
        row.update({"split": "holdout", "setup": setup["name"], "setup_hash": setup_hash(setup["pin"]),
                    "referee_sha256": setup["sha"]})
    calibration.write_verdicts(rework / f"look{look}_{setup['name']}_verdicts.csv", rows,
                               fields=calibration.V3_VERDICT_FIELDS)


def _finish_v3_look(rework: Path, record_name: str, look: int, retry: str, setups: list[dict],
                    incomplete=(), force_full: bool = False) -> int:
    """look_<N>.md with the H3 numbers (v3_verdict against both label files) of the setups that finished
    (each carries "rows" and "server_errors"; their verdict CSVs were written as each finished); print them.
    `incomplete` names secondary setups that did not finish. When the primary's server errors pass 2%
    (v3_server_errors_over), only A3 and that count are written and printed, nothing of A1, A2, H3 or the
    secondary setups, and the return is 1, unless `force_full` (`render`, once Van decides not to retry).
    Otherwise returns 0: a rejected H3 is a result, not an error."""
    record = json.loads((rework / record_name).read_text(encoding="utf-8"))
    pair_ids = [r["pair_id"] for r in calibration._read(Path(REPO_ROOT) / record["pairs"]["file"])]
    van = calibration.load_v3_labels(Path(REPO_ROOT) / record["labels"]["van"]["file"], pair_ids)
    claude = calibration.load_v3_labels(Path(REPO_ROOT) / record["labels"]["claude"]["file"], pair_ids)
    verdicts = {}
    for setup in setups:
        verdicts[setup["name"]] = dict(calibration.v3_verdict(setup["rows"], van, claude),
                                       server_error_rows=setup["server_errors"])
    report = rework / f"look_{look}.md"
    primary = verdicts[calibration.V3_PRIMARY]
    if not force_full and calibration.v3_server_errors_over(primary["server_error_rows"], primary["judged_pairs"]):
        report.write_text(calibration.render_v3_withheld(look, primary, retry) + "\n" + REFEREE_CAVEAT + "\n",
                          encoding="utf-8")
        rate = _fmt_num(primary["referee_failed_rate"])
        print(f"{calibration.V3_PRIMARY} (primary): {primary['server_error_rows']} rows with a server error of "
              f"{primary['judged_pairs']} judged pairs (more than 2%): a technical failure. Verdict withheld.")
        print(f"  A3 referee_failed: {primary['referee_failed']}/{primary['judged_pairs']} = {rate} "
              f"({'pass' if primary['a3'] else 'FAIL'})")
        print(f"Look {look + 1} with --technical-retry \"<reason>\" is allowed (within the 2-look cap); log it before "
              f"reading any verdict. If Van decides not to retry: referee calibrate render --round v3 --look {look}")
        print(f"Saved: {report}")
        return 1
    report.write_text(calibration.render_v3_look(look, verdicts, retry, incomplete) + "\n" + REFEREE_CAVEAT + "\n",
                      encoding="utf-8")
    for name, v in sorted(verdicts.items(), key=lambda kv: kv[0] != calibration.V3_PRIMARY):
        primary = name == calibration.V3_PRIMARY
        checks = (f"A1 {'pass' if v['a1'] else 'FAIL'}, A2 {'pass' if v['a2'] else 'FAIL'}, "
                  f"A3 {'pass' if v['a3'] else 'FAIL'}")
        print(f"{name} (primary: decides H3): H3 {v['h3']} ({checks})" if primary else
              f"{name} (secondary; same bars, does not decide H3): {checks}")
        print(f"  rows with a server error (counted as referee_failed): {v['server_error_rows']}")
    for name in incomplete:
        print(f"{name} (secondary): incomplete, the look stopped before it finished")
    print(f"Saved: {report}")
    print(REFEREE_CAVEAT)
    return 0


def _render_v3_look(rework: Path, record_name: str, look) -> int:
    """`render --round v3 --look N`: the full look_<N>.md from the saved verdict CSVs of a logged look
    (look<N>_<setup>_verdicts.csv), for when Van decides not to retry after a withheld verdict. Refuses
    unless the seal still matches, look N is logged and the primary's CSV exists; a logged secondary
    with no CSV is shown as incomplete. Judges nothing and logs nothing."""
    if look is None:
        raise ValueError("render needs --look N")
    calibration.check_v3_seal(rework / record_name, Path(REPO_ROOT))
    logged = [r for r in calibration.read_looks(rework / "holdout_looks.csv") if str(r.get("look", "")).strip() == str(look)]
    if not logged:
        raise ValueError(f"look {look} is not logged in {rework / 'holdout_looks.csv'}")
    names = sorted({r["setup"] for r in logged}, key=lambda n: n != calibration.V3_PRIMARY)
    if calibration.V3_PRIMARY not in names:
        raise ValueError(f"look {look} did not run the primary setup {calibration.V3_PRIMARY}")
    setups, incomplete = [], []
    for name in names:
        path = rework / f"look{look}_{name}_verdicts.csv"
        if not path.is_file():
            if name == calibration.V3_PRIMARY:
                raise ValueError(f"{path} is missing: the primary setup's verdicts were not saved, nothing to render")
            incomplete.append(name)
            continue
        rows = calibration._read(path)
        setups.append({"name": name, "rows": rows, "server_errors": calibration.v3_server_error_rows(rows)})
    retry = next((r.get("technical_retry") or "" for r in logged), "")
    return _finish_v3_look(rework, record_name, look, retry, setups, incomplete, force_full=True)


def cmd_calibrate(settings, args) -> int:
    """referee calibrate sample|spot|agree|run (README: research bench). The default files are in the
    repo's results/, named after the bench version: calibration_v<version>.csv, ..._spot.csv, and the
    report calibration_v<version>_<tier>.md that the scorecard reads. `run` first checks the prompt,
    the referee pin and that llama-swap serves the pinned file.

    --round v2 (referee calibration v2 plan): dev is the 210 v1 pairs (V2_DEV_FILES), `seal` records
    the labelled v2 holdout in results/referee_rework_v2/holdout.json, `run` needs --split and writes
    there, `spot` writes Van's blind sheet. `sample --exclude/--distinct` draws new v2 sentences.

    --round v3 (referee calibration v3 plan), fixed file names in results/ and results/referee_rework_v3/:
    `sample <eval dirs>` draws the fresh holdout once (v1 and v2 sentences excluded; calibration_v3_pairs.csv,
    the passages sheet, sample.json); `adjudicate` merges calibration_v3_labels_van.csv and
    calibration_v3_labels_claude.csv into calibration_v3_holdout.csv via disagreements.md; `seal` hashes all
    of them into holdout.json; `run --look N` scores the v2 frozen setups unchanged (minicheck first, the
    primary) and writes look_<N>.md with the H3 verdict, withheld when the primary's server errors pass 2%;
    `render --look N` writes the full look_<N>.md from that look's saved verdict CSVs."""
    action, rest = (args.words[1] if len(args.words) > 1 else ""), args.words[2:]
    v2_dev_default = (action == "run" and not rest and getattr(args, "round", "v1") == "v2"
                      and args.split == "dev")   # reads both v1 files itself
    v3_fixed = action in ("adjudicate", "seal", "run", "render") and getattr(args, "round", "v1") == "v3"   # fixed file names
    if action not in ("sample", "spot", "agree", "split", "seal", "adjudicate", "run", "render") \
            or not (rest or v2_dev_default or v3_fixed):
        print("Usage: referee calibrate sample <eval dirs> [--exclude <csv>... --distinct --append] | spot <csv> | "
              "agree <claude csv> <van csv> | split <csv> [--extra <csv>] | seal <csv> --round v2 [--reseal] | "
              "adjudicate --round v3 | seal --round v3 [--reseal] | run <csv> [--round v2] [--split dev|holdout --look N] | run --round v2 --split dev | "
              'run --round v3 --look N [--setup minicheck|all] [--technical-retry "<reason>"] | render --round v3 --look N')
        return 2
    results = Path(REPO_ROOT) / "results"
    v3 = getattr(args, "round", "v1") == "v3"
    v2 = getattr(args, "round", "v1") == "v2"
    rework = results / ("referee_rework_v3" if v3 else "referee_rework_v2" if v2 else "referee_rework")
    record_name = "holdout.json" if v2 or v3 else "split.json"
    try:
        if v3 and action not in ("sample", "adjudicate", "seal", "run", "render"):
            raise ValueError("round v3 has only `sample`, `adjudicate`, `seal`, `run --look N` and `render --look N`")
        if action == "render":
            if not v3:
                raise ValueError("render is for --round v3")
            return _render_v3_look(rework, record_name, args.look)
        if action == "adjudicate":
            if not v3:
                raise ValueError("adjudicate is for --round v3")
            if (rework / record_name).is_file():
                raise ValueError(f"{rework / record_name} exists: the v3 holdout is sealed")
            summary = calibration.adjudicate_v3(
                results / "calibration_v3_pairs.csv", results / "calibration_v3_labels_van.csv",
                results / "calibration_v3_labels_claude.csv", results / "calibration_v3_holdout.csv",
                rework / "disagreements.md")
            kappa = summary["kappa"]
            print(f"kappa(Van, Claude) before adjudication: {'n/a' if kappa is None else format(kappa, '.3f')} "
                  f"over {summary['kappa_pairs']} pairs both labelled supported or not_supported; "
                  f"{summary['differing']} pairs differ (unclear counts as differing)")
            if summary["open"]:
                if summary.get("written"):
                    print(f"Wrote {rework / 'disagreements.md'}.")
                print(f"{len(summary['open'])} pairs still need a final label and a reason in "
                      f"{rework / 'disagreements.md'}: {', '.join(summary['open'])}. "
                      f"{results / 'calibration_v3_holdout.csv'} is not written yet.")
                return 1
            print(f"holdout: {summary['pairs']} pairs ({summary['supported']} supported, "
                  f"{summary['not_supported']} not_supported, {summary['unclear']} unclear) -> "
                  f"{results / 'calibration_v3_holdout.csv'}")
            print(f"{summary['unclear']} pairs are unclear after adjudication and are left out of the recalls (A2); "
                  "they still count in the kappas when all three say supported or not_supported, and in A3.")
            return 0
        if action == "seal" and v3:
            old = _reseal_guard(rework, record_name, args.reseal, "v3")
            record = calibration.seal_v3(
                results / "calibration_v3_pairs.csv", results / "calibration_v3_labels_van.csv",
                results / "calibration_v3_labels_claude.csv", results / "calibration_v3_holdout.csv",
                name=lambda p: _repo_path(p) or str(p), disagreements=rework / "disagreements.md")
            if old:
                record["resealed_from"] = old.get("resealed_from", []) + [old["holdout"]]
            rework.mkdir(parents=True, exist_ok=True)
            (rework / record_name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            info = record["holdout"]
            if old:
                print(f"re-sealed; the previous seal was sha256 {old['holdout']['sha256']}")
            kappa = record["kappa_van_claude"]
            print(f"holdout: {info['pairs']} pairs ({info['supported']} supported, {info['not_supported']} "
                  f"not_supported, {info['unclear']} unclear); {info['dropped_unclear']} unclear pairs are "
                  f"left out of the recalls; kappa(Van, Claude) {'n/a' if kappa is None else format(kappa, '.3f')}")
            print(f"Saved: {rework / record_name}. Commit it, the label files, the holdout CSV and disagreements.md "
                  "before look 1.")
            return 0
        if action == "seal":
            if not v2:
                raise ValueError("seal is for --round v2; v1 made its holdout with split")
            old = _reseal_guard(rework, record_name, args.reseal, "v2")
            labelled = Path(rest[0])
            dev_files = [results / name for name in V2_DEV_FILES]
            missing = [str(f) for f in dev_files if not f.is_file()]
            if missing:
                raise ValueError("round v2 needs the v1 pairs as dev: missing " + ", ".join(missing))
            record = calibration.seal_holdout(labelled, dev_files, name=_repo_path(labelled) or str(labelled))
            record["dev"]["files"] = [_repo_path(f) or str(f) for f in dev_files]
            if old:
                record["resealed_from"] = old.get("resealed_from", []) + [old["holdout"]]
            rework.mkdir(parents=True, exist_ok=True)
            (rework / record_name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            info = record["holdout"]
            if old:
                print(f"re-sealed; the previous seal was sha256 {old['holdout']['sha256']}")
            print(f"holdout: {info['pairs']} pairs ({info['supported']} supported, {info['not_supported']} "
                  f"not_supported, {info['unclear']} unclear), {info['distinct_sentences']} distinct sentences")
            if info["pairs"] < 100 or info["not_supported"] < 50:
                print("  Below the stop criterion (at least 100 pairs, 50 of them not_supported).")
            print(f"Saved: {rework / record_name}. Commit it, the holdout CSV and frozen_setups.toml before look 1.")
            return 0
        if action == "split":
            if v2:
                raise ValueError("round v2 has no split: dev is the 210 v1 pairs; label the v2 holdout and seal it")
            labelled = Path(rest[0])
            if (rework / "split.json").is_file():
                raise ValueError(f"{rework / 'split.json'} exists: the split is made once, so no pair moves "
                                 "between dev and holdout")
            dev_out = labelled.with_name(labelled.stem + "_dev.csv")
            holdout_out = labelled.with_name(labelled.stem + "_holdout.csv")
            record = calibration.split_pairs(labelled, dev_out, holdout_out,
                                             extra=Path(args.extra) if args.extra else None)
            rework.mkdir(parents=True, exist_ok=True)
            (rework / "split.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            for part in ("dev", "holdout"):
                info = record[part]
                print(f"{part}: {info['pairs']} pairs ({info['supported']} supported, {info['not_supported']} "
                      f"not_supported) -> {info['file']}")
            print(f"Saved: {rework / 'split.json'}. Commit it before any holdout look.")
            return 0
        if action == "agree":
            if len(rest) != 2:
                print("Name two CSVs: Claude's labels, then Van's")
                return 2
            pairs = calibration.agreement_pairs(Path(rest[0]), Path(rest[1]))
            agreeing, compared = sum(a == b for a, b in pairs), len(pairs)
            kappa = calibration.cohen_kappa(pairs)
            print(f"Van agrees on {agreeing} of {compared} (Cohen's kappa "
                  f"{'n/a' if kappa is None else format(kappa, '.3f')}, over {', '.join(calibration.LABELS)})")
            print(f"Van disagrees on {compared - agreeing} of {compared}")
            return 1 if compared - agreeing > 3 else 0
        spec = load_bench(args.bench)
        if spec.scoring != 1:
            raise ValueError(f"calibration measures scoring 1's checks, and this spec has scoring {spec.scoring}; "
                             "use the scoring 1 spec")
        if action == "sample" and v3:
            if args.append:
                raise ValueError("round v3 is drawn once; --append is not allowed")
            defaults = [results / name for name in (*V2_DEV_FILES, V2_HOLDOUT_FILE)]   # v1 210 and v2 160 pairs
            missing = [str(f) for f in defaults if not f.is_file()]
            if missing:   # default-deny: no sampling unless every earlier sentence can be excluded
                raise ValueError("round v3 excludes the v1 and v2 pairs; missing " + ", ".join(missing))
            out = results / "calibration_v3_pairs.csv"
            if args.out and Path(args.out).resolve() != out.resolve():
                raise ValueError(f"round v3 writes {out} and the files next to it; --out is not allowed")
            seed = args.seed if args.seed is not None else calibration.V3_SEED
            if seed != calibration.V3_SEED:
                print(f"Warning: --seed {seed} is not the pre-registered v3 seed {calibration.V3_SEED}; log why in "
                      "results/referee_rework_v3/deviations.md.")
            dev_ids = _dev_question_ids(spec)
            rows = calibration.sample_v3(
                [Path(p) for p in rest], out, dev_ids, defaults + [Path(p) for p in args.exclude or []],
                results / "referee_rework_v3" / "sample.json",
                n=args.n if args.n is not None else calibration.V3_DEFAULT_PAIRS,
                seed=seed, runs_dir=settings.runs_dir,
                passages=out.with_name("calibration_v3_holdout_passages.md"))
            note = json.loads((results / "referee_rework_v3" / "sample.json").read_text(encoding="utf-8"))
            print(f"Sampled {len(rows)} pairs into {out} (unlabelled) and their passages into "
                  f"{out.with_name('calibration_v3_holdout_passages.md')}. Stratum counts and seed are in "
                  f"{results / 'referee_rework_v3' / 'sample.json'}; labellers don't read it.")
            if not note["target_met"]:
                print(f"Warning: only {note['likely_not_supported']} pairs are likely not_supported "
                      f"(target {note['target_not_supported']}); the pool fell short of removed or doubtful "
                      f"sentences. The PC may redraw once with --n {calibration.V3_MAX_PAIRS} before any "
                      f"labelling: first delete {out}, {out.with_name('calibration_v3_holdout_passages.md')} and "
                      f"{results / 'referee_rework_v3' / 'sample.json'}, and log the redraw as a deviation in "
                      "results/referee_rework_v3/deviations.md.")
            if note.get("runs_with_referee_json"):
                print(f"Warning: {note['runs_with_referee_json']} of the sampled run folders hold referee.json, a "
                      "referee verdict. Labellers open only pages/<index>.txt and sources.json there (see the "
                      "passages sheet), never referee.json.")
            return 0 if rows else 1
        if action == "sample" and v2 and not (args.exclude and args.distinct):
            raise ValueError("round v2 sampling needs --exclude <v1 csvs> and --distinct")
        if action == "sample" and (args.exclude or args.distinct):
            dev_ids = _dev_question_ids(spec)
            out = Path(args.out) if args.out else results / "calibration_v2_holdout.csv"
            sealed = results / "referee_rework_v2" / "holdout.json"
            if sealed.is_file() and (Path(REPO_ROOT) / json.loads(sealed.read_text(encoding="utf-8"))["holdout"]["file"]
                                     ).resolve() == out.resolve():
                raise ValueError(f"{out} is the sealed v2 holdout; no pairs can be added to it")
            rows = calibration.sample_distinct(
                [Path(p) for p in rest], out, dev_ids, [Path(p) for p in args.exclude or []],
                n=args.n if args.n is not None else 100,
                seed=args.seed if args.seed is not None else calibration.V2_SEED,
                runs_dir=settings.runs_dir, append=args.append, distinct=args.distinct)
            print(f"Sampled {len(rows)} new pairs into {out}. Fill `label` (supported, not_supported, unclear) "
                  "and `labeller`.")
            return 0 if rows else 1
        if action == "sample":
            dev_ids = _dev_question_ids(spec)
            out = Path(args.out) if args.out else results / f"calibration_v{spec.version}.csv"
            rows = calibration.sample_pairs([Path(p) for p in rest], out, dev_ids, runs_dir=settings.runs_dir)
            print(f"Sampled {len(rows)} pairs into {out}. Fill `label` (supported, not_supported, unclear) and `labeller`.")
            return 0 if rows else 1
        if action == "spot" and v2:
            out = Path(args.out) if args.out else results / "calibration_v2_blind_van.csv"
            if out.exists():
                raise ValueError(f"{out} exists; Van may have labelled it, so it is not overwritten")
            rows = calibration.blind_sheet(Path(rest[0]), settings.runs_dir, out,
                                           n=args.n if args.n is not None else 20,
                                           seed=args.seed if args.seed is not None else calibration.V2_BLIND_SEED)
            print(f"Wrote {len(rows)} pairs with labels, notes and strata blanked to {out}, and their passages to "
                  f"{out.with_name(out.stem + '_passages.md')}, for Van to label blind.")
            return 0 if rows else 1
        if action == "spot":
            out = Path(args.out) if args.out else results / f"calibration_v{spec.version}_spot.csv"
            rows = calibration.spot_check(Path(rest[0]), out)
            print(f"Wrote {len(rows)} pairs with labels blanked to {out}, for Van to label.")
            return 0 if rows else 1
        check_prompt(spec)
        if v3:
            if rest or args.split not in (None, "holdout"):
                raise ValueError("round v3 runs are looks only: `run --round v3 --look N`; the holdout is the "
                                 "sealed file, there are no dev runs")
            if any(v is not None for v in (args.tier, args.kind, args.checker_format, args.checker_context,
                                           args.threshold, args.gguf_env)):
                raise ValueError("a v3 look scores results/referee_rework_v2/frozen_setups.toml unchanged; --tier, "
                                 "--kind, --checker-format, --checker-context, --threshold and --gguf-env are "
                                 "not allowed")
            labelled, setups, retry = _check_v3_look(results, args.look, args.setup, args.technical_retry)
            files = [labelled]
        else:
            if args.setup != "minicheck" or args.technical_retry is not None:
                raise ValueError("--setup and --technical-retry are for `run --round v3 --look N`")
            labelled = [results / name for name in V2_DEV_FILES] if v2_dev_default else Path(rest[0])
            files = labelled if isinstance(labelled, list) else [labelled]
            if v2 and not args.split:
                raise ValueError("round v2 runs need --split dev or --split holdout --look N")
            if args.split == "holdout" and not v2:
                raise ValueError("the v1 holdout is retired (read for errors); round v2 looks only")
        if not v3 and not (v2 and args.split == "holdout"):   # default-deny: only a sealed look sees holdout pairs
            _refuse_v2_holdout_pairs(files, results)
        if v3:
            pass
        elif args.split == "holdout":
            if any(v is not None for v in (args.tier, args.kind, args.checker_format, args.checker_context,
                                           args.threshold, args.gguf_env)):
                raise ValueError("a holdout look scores the committed frozen_setups.toml; --tier, --kind, "
                                 "--checker-format, --checker-context, --threshold and --gguf-env are for dev runs")
            setups = _check_holdout_look(labelled, args.look, rework, record_name)
        else:
            if args.look is not None:
                raise ValueError("--look is only for --split holdout")
            held = _holdout_ids(rework, record_name)
            ids = {r["pair_id"] for f in files for r in calibration._read(f)} if held else set()
            if held and held & ids:
                raise ValueError(f"{labelled} holds holdout pairs; score them only with --split holdout --look N")
            if v2:   # default-deny: dev in round v2 is exactly the v1 pairs, each with its v1 sentence
                _check_v2_dev(files, results)
            pin = replace(spec.referee, kind=args.kind or spec.referee.kind,
                          checker_format=(args.checker_format if args.checker_format is not None
                                          else "" if args.kind == "chat" else spec.referee.checker_format),
                          checker_context=(args.checker_context if args.checker_context is not None
                                           else "" if args.kind == "chat" else spec.referee.checker_context),
                          threshold=spec.referee.threshold if args.threshold is None else args.threshold,
                          gguf_env=args.gguf_env or spec.referee.gguf_env)
            setups = [{"name": "", "tier": args.tier or spec.referee.tier, "pin": pin, "referee_sha256": ""}]
        _prepare_setups(setups, spec, settings)   # every file checked and served before anything is judged or logged
        if v3:
            _check_v3_setups_match_v2_look(results, setups)
        if v3:   # recorded before judging, so a stopped look still counts
            for setup in setups:
                calibration.record_look(rework / "holdout_looks.csv", {
                    "look": args.look, "setup": setup["name"], "setup_hash": setup_hash(setup["pin"]),
                    "referee_sha256": setup["sha"], "holdout_sha256": calibration._sha256(labelled),
                    "commit": _git("rev-parse", "HEAD"),
                    "started_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "technical_retry": retry}, fields=calibration.V3_LOOK_FIELDS)
        elif args.split == "holdout":
            for setup in setups:
                calibration.record_look(rework / "holdout_looks.csv", {
                    "look": args.look, "setup": setup["name"], "setup_hash": setup_hash(setup["pin"]),
                    "referee_sha256": setup["sha"], "holdout_sha256": calibration._sha256(labelled),
                    "commit": _git("rev-parse", "HEAD"),
                    "started_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        log = RunLog(settings.runs_dir, task="referee calibrate " + ", ".join(s["tier"] for s in setups))
        gateway = Gateway(settings, log)
        try:
            for setup in setups:   # v3: the primary (minicheck) is first, _check_v3_look sorts it there
                setup["rows"] = calibration.judge_pairs(labelled, settings.runs_dir, gateway, setup["tier"],
                                                        setup["pin"], **({"judge_unclear": True} if v3 else {}))
                if v3:
                    _save_v3_setup(rework, args.look, setup)
        except BaseException:
            # v3: a secondary setup crashed or the look was interrupted after the primary finished; the
            # look still ends with the primary's verdict and the rest marked incomplete, then the error goes on
            done = [s for s in setups if "server_errors" in s]
            if v3 and done and done[0]["name"] == calibration.V3_PRIMARY:
                print(f"The look stopped after {calibration.V3_PRIMARY} finished; writing look_{args.look}.md "
                      "with the finished setups.")
                _finish_v3_look(rework, record_name, args.look, retry, done,
                                incomplete=[s["name"] for s in setups if "server_errors" not in s])
            raise
        finally:
            gateway.close()
        if v3:
            return _finish_v3_look(rework, record_name, args.look, retry, setups)
    except (BenchSpecError, TierNotReady, PrivacyError, KeyError, ValueError, OSError, httpx.HTTPError) as exc:
        print(f"Calibration refused: {_one_line(exc)}")
        return 1
    any_passed = False
    for setup in setups:
        tier, pin, rows = setup["tier"], setup["pin"], setup["rows"]
        result = calibration.recall(rows)
        passed = calibration.meets(result, spec)
        titled = sum(r.get("question_source") == "report_title" for r in rows)
        if titled:
            print(f"  {titled} of {len(rows)} pairs took the question from the run report's title (no question text or id match)")
        any_passed |= passed
        distinct = calibration.recall_distinct(rows) if v2 else None
        metrics = calibration.run_metrics(rows) if v2 else None
        if v2:
            name = (f"holdout_look{args.look}_{setup['name']}" if args.split == "holdout" else
                    f"dev_{tier}_{pin.checker_format or pin.kind}" + (f"_{pin.checker_context}" if pin.checker_context else ""))
        if args.split:
            name = name if v2 else f"calibration_v{spec.version}_{tier}_{args.split}" + (
                f"_look{args.look}_{setup['name']}" if args.split == "holdout" else
                f"_{pin.checker_format or pin.kind}" + (f"_{pin.checker_context}" if pin.checker_context else ""))
            report = rework / f"{name}.md"
            for row in rows:
                row.update({"split": args.split, "setup": setup["name"] or describe(pin),
                            "setup_hash": setup_hash(pin), "referee_sha256": setup["sha"]})
            calibration.write_verdicts(rework / f"{name}_verdicts.csv", rows)
        else:
            report = results / f"calibration_v{spec.version}_{tier}.md"
        _calibration_report(report, tier, spec, result, passed, setup["sha"], pin, distinct, metrics)
        print(f"{setup['name'] or tier} ({describe(pin)}):")
        for label in ("supported", "not_supported"):
            hits, total, interval = result[label]
            print(f"  {label} recall: {hits} of {total}" + (f" (95% interval {interval[0]:.2f} to {interval[1]:.2f})" if interval else ""))
            if distinct:
                hits, total, _ = distinct[label]
                print(f"  {label} recall per distinct sentence: {hits} of {total}")
        if metrics:
            print(f"  kappa {_fmt_num(metrics['kappa'])}, balanced accuracy {_fmt_num(metrics['balanced_accuracy'])}, "
                  f"{_fmt_num(metrics['minutes_per_100'], '{:.1f}')} minutes per 100 judged pairs (remark-rule pairs "
                  "excluded), referee_failed "
                  f"{metrics['referee_failed']}, quote_unmatched {metrics['quote_unmatched']}, remark rule "
                  f"{metrics['remark']} of {metrics['pairs']}")
        print("  PASS" if passed else "  FAIL", f"against the spec minimums. Saved: {report}")
    print(REFEREE_CAVEAT)
    return 0 if any_passed else 1


def cmd_claims(settings, args) -> int:
    if args.action == "sample":
        if not args.paths:
            print("Name at least one eval folder, e.g. runs/eval-20261115-...")
            return 2
        out = Path(args.out)
        rows = claim_sample.sample([Path(p) for p in args.paths], out, args.passed, args.removed, args.seed,
                                   settings.runs_dir)
        print(f"Sampled {sum(r['group'] == 'passed' for r in rows)} passed and "
              f"{sum(r['group'] == 'removed' for r in rows)} removed claims into {out}. "
              "Fill `label` (true, false or unclear) and `labeller`, then run: python -m assistant claims score " + str(out))
        return 0 if rows else 1
    if len(args.paths) != 1:
        print("Name the one labelled CSV to score")
        return 2
    print(claim_sample.score_markdown(claim_sample.score(Path(args.paths[0]))))
    return 0


def cmd_decide(settings, args) -> int:
    tiers = args.tier or [settings.default_tier]
    log = RunLog(settings.runs_dir, task=f"decide {args.action}: {', '.join(tiers)}")
    gateway = Gateway(settings, log)
    try:
        if args.action == "probe":
            return _probe(settings, gateway, log, tiers)
        cases = decide_check.load_cases(args.cases)
        if args.only:
            cases = [c for c in cases if c.id in args.only]
        results = []
        for tier in tiers:
            decider = Decider(settings, gateway, log, tier=tier, method=args.method, debias=args.debias)
            try:
                print(f"{tier}: {len(cases)} cases ...", flush=True)
                results.append(decide_check.run_check(decider, cases, tier))
            finally:
                decider.close()
    except PrivacyError as exc:
        print(f"refused: {exc}")
        return 1
    finally:
        gateway.close()
    out = settings.runs_dir / f"decide-check-{log.run_id}.json"
    decide_check.save(results, out)
    print(decide_check.check_markdown(results))
    print(f"Saved: {out} and {out.with_suffix('.md')}")
    return 0


def _probe(settings, gateway, log, tiers) -> int:
    question = noul("The sky in the state is green.")
    state = "The sky is blue today."
    for tier in tiers:
        for method in METHODS[1:]:
            decider = Decider(settings, gateway, log, tier=tier, method=method)
            try:
                d = decider.ask(state, question, purpose=f"probe:{method}")
            finally:
                decider.close()
            status = "FAILED " + d.error if d.error else (
                f"answer {d.answer}, p(true)={d.p_true:.3f}, mass={d.mass:.2f}, {d.latency_s} s")
            print(f"{tier:<14} {method:<10} {status}\n{'':<25} first tokens: {d.raw[:120]}")
    return 0


def _print_results(results) -> None:
    for result in results:
        state = "stored" if result.ok else "NOT stored (fix the problems below and rerun)"
        print(f"{result.name}@{result.revision[:12] or 'import'} license={vault.printable(result.license)}: {state}")
        for check in result.files:
            print(f"    {check.outcome:<14} {vault.printable(check.path)}  {vault.printable(check.detail)}")


def _hand_pick(args, root: Path) -> tuple[vault.Pick, str]:
    """The pick `vault add` or `vault import` asks about, and the summary shown before the yes.
    Everything that can be refused is refused here, so nobody is asked about a pick that cannot work."""
    adding = args.action == "add"
    wrong = [flag for flag, value in (("--name", args.name), ("--license", args.license)) if adding and value]
    wrong += [flag for flag, value in (("--include", args.include), ("--revision", args.revision))
              if not adding and value]
    if wrong:
        raise vault.VaultError(f"vault {args.action} does not take {', '.join(wrong)}")
    if len(args.names) != 1:
        raise vault.VaultError("vault add needs one repo" if adding else "vault import needs one folder")
    name = args.names[0] if adding else args.name or ""
    if not VAULT_RE.fullmatch(name):
        raise vault.VaultError(f"model name must be <publisher>/<repo> in letters, digits, '.', '_' and '-', "
                               f"not {name!r}" + ("" if adding else " (--name)"))
    vault.model_dir(Path("."), name)
    vault.check_not_picked(args.picks, name)
    if not (args.why or "").strip():
        raise vault.VaultError(f"{name}: say why you picked it (--why \"...\")")
    if adding:
        found = vault.preview_repo(name, args.revision or "", args.include)
        files, license_, origin = found.files, found.license, f"commit {found.revision}"
        stored = vault.stored_as(root, name, files, revision=found.revision,
                                 hash_of=lambda path: found.hashes.get(path, ""))
        name = stored or name       # the vault's spelling, so sync sees it as stored
        pick = vault.Pick(name=name, why=args.why, revision=found.revision, include=args.include or [])
    else:
        source = Path(args.names[0]).resolve()
        files = vault.preview_folder(source)
        stored = vault.stored_as(root, name, files, hash_of=lambda path: vault.sha256_of(source / path))
        name = stored or name
        pick = vault.Pick(name=name, why=args.why, source="import", path=source.as_posix(),
                          license=args.license or "")
        license_, origin = pick.license, f"from {source.as_posix()}"
    vault.pick_block(pick)      # refuses control characters
    lines = [f"{name}, {origin}"]
    lines += [f"  {size / 1e9:>7.2f} GB  {vault.printable(path)}" for path, size in files]
    lines += [f"{len(files)} files, {sum(size for _, size in files) / 1e9:.2f} GB in all",
              f"license: {vault.printable(license_)}", f"why: {pick.why}"]
    if stored:
        lines.append("These files are already stored in the vault, so nothing is downloaded; "
                     "only the pick is recorded.")
    return pick, "\n".join(lines)


def _read_card(path: Path) -> dict:
    """A card's keys, or {} if it cannot be read, so one broken card stops nothing."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        return {}


def _write_card(root: Path, name: str) -> None:
    """A draft model card for a stored model, unless a card already names it. An existing
    card is never touched."""
    stored = vault.read_manifest(root)["models"].get(name, {}).get("files", {})
    # By the model a card names, not its file name: a hand-written card can have any id.
    naming = []
    for path in sorted((REPO_ROOT / "model_cards").glob("*.toml")):
        card = _read_card(path)
        if str(card.get("vault", "")).casefold() == name.casefold():
            naming.append((path, str(card.get("file", ""))))
    if naming:
        path, file = next((c for c in naming if vault.spelled(c[1], stored)), naming[0])
        print(f"{path} is already the card for {name}, so no new card was written.")
        if not vault.spelled(file, stored):
            print(f"Its file, {vault.printable(file) or '(none)'}, is not among the stored files, so the model "
                  "is not served until the card names a stored one.")
        return
    gguf = next((f for f in sorted(stored) if f.endswith(".gguf") and "/" not in f
                 and not f.lower().startswith("mmproj") and "mtp-only" not in f.lower()), None)
    card_id = vault.card_slug(name)
    if not gguf or not card_id:
        why = "no GGUF file at the top of the model folder" if not gguf else "no card id can be made from its name"
        print(f"No model card written for {name}: {why}.")
        return
    path = REPO_ROOT / "model_cards" / f"{card_id}.toml"
    if path.exists():
        other = str(_read_card(path).get("vault", ""))
        if other:
            print(f"{path} is the card for {vault.printable(other)}, so it was left as is. {name} has no model "
                  "card yet; write one under another file name.")
        else:
            print(f"{path} already exists, so it was left as is.")
        return
    try:
        text = draft_card(card_id, name, vault.model_dir(root, name) / gguf)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as handle:
            handle.write(text)
    except (ValueError, OSError, struct.error) as exc:
        print(f"No model card written for {name}: {vault.printable(exc)}")
        return
    print(f"Draft model card: {path} (check it against the vendor's model page)")


def _vault_by_hand(settings, args) -> int:
    """`vault add` and `vault import`: ask, write the pick, store it, draft its card."""
    root = settings.vault_dir
    pick, summary = _hand_pick(args, root)
    if not vault.confirm_pick(summary):
        print("Nothing was added.")
        return 1
    vault.append_pick(Path(args.picks), pick)
    print(f"Added {pick.name} to {args.picks}.")
    rerun = (f"The pick stays in {args.picks}. No model card was written. To try the download again, which also "
             f"writes the card: python -m assistant vault sync --only {pick.name}")

    def after_failure() -> str:
        if pick.name not in vault.read_manifest(root)["models"]:
            return rerun
        # sync skips a stored model, so a rerun would not write the card.
        return (f"The files are stored and the pick is in {args.picks}. If model_cards has no card for "
                f"{pick.name}, write one by hand: vault sync will not.")

    log = RunLog(settings.runs_dir, task=f"vault {args.action} into {root}")
    try:
        results = vault.sync(root, vault.load_picks(args.picks), log, only=[pick.name])
        _print_results(results)
        if not all(r.ok for r in results):
            print(rerun)
            return 1
        if not results:
            print("Already in the vault, so nothing was downloaded.")
        _write_card(root, pick.name)
    except (vault.VaultError, OSError, struct.error) as exc:     # struct.error: a truncated GGUF
        print(f"vault: {vault.printable(exc)}\n{after_failure()}")
        return 1
    except KeyboardInterrupt:
        print(f"\nvault: stopped.\n{after_failure()}")
        return 1
    return 0


def cmd_vault(settings, args) -> int:
    root = settings.vault_dir
    try:
        if args.action in ("add", "import"):
            return _vault_by_hand(settings, args)
        if args.action == "list":
            models = vault.read_manifest(root)["models"]
            for name, entry in sorted(models.items()):
                size = sum(f["bytes"] for f in entry["files"].values()) / 1e9
                where = entry.get("revision", "")[:12] or "import"
                license_ = vault.printable(entry["license"])
                print(f"{name:<52} {size:>7.2f} GB  {license_:<14} {where}  {entry.get('why', '')}")
            print(f"\n{len(models)} models in {root}")
            return 0
        if args.action == "scan":
            if not args.names:
                print("vault scan needs a file")
                return 1
            path = Path(args.names[0])
            kind = vault.classify(path.name)
            problem = "refused file type (pickle, code or unknown)" if kind == "refused" else vault.scan_file(path)
            print(f"{'REFUSED' if problem else 'ok'}: {path}" + (f" ({problem})" if problem else ""))
            return 1 if problem else 0
        if args.action == "verify":
            report = vault.verify(root, names=args.names or None)
            bad = 0
            for name, checks in report.items():
                problems = [c for c in checks if c.outcome != "ok"]
                bad += len(problems)
                print(f"{'ok' if not problems else 'PROBLEM':<8} {name} ({len(checks)} files)")
                for check in problems:
                    print(f"         {check.outcome:<11} {check.path}  {check.detail}")
            print(f"\n{len(report)} models checked, {bad} problems")
            return 1 if bad else 0
        picks = vault.load_picks(args.picks)
        if args.action == "plan":
            rows = vault.plan(root, picks)
            for name, state in rows:
                print(f"{state:<11} {name}")
            if not rows:
                print(f"Nothing picked yet. Add [[model]] entries to {args.picks} after benchmarking.")
            if any(state == "not picked" for _, state in rows):
                print("\n'not picked' models stay until you delete them; the vault never deletes.")
            return 0
        log = RunLog(settings.runs_dir, task=f"vault sync into {root}")
        results = vault.sync(root, picks, log, only=args.names or None,
                             on_stored=lambda name: _write_card(root, name))
    except vault.VaultError as exc:
        print(f"vault: {vault.printable(exc)}")
        return 1
    _print_results(results)
    if not results:
        print("Every pick is already stored.")
    else:
        print(f"Run log: {log.path}")
    return 0 if all(r.ok for r in results) else 1


def _check_served(profile) -> None:
    """SessionError unless llama-swap serves the profile's model. Loads nothing."""
    served = _llama_list("/v1/models", "data", "id")
    if served is None:
        raise SessionError(f"llama-swap does not answer on 127.0.0.1:{LLAMA_PORT}, so {profile.served_model} "
                           "cannot run; start it with: python -m assistant up")
    if profile.served_model not in served:
        raise SessionError(f"llama-swap does not serve {profile.served_model}. If python -m assistant models "
                           "shows its card in the vault, close the llama-swap window and run: "
                           "python -m assistant up")


def cmd_code(settings, args) -> int:
    try:
        cards = load_cards(REPO_ROOT / "model_cards")
        profiles = load_profiles(REPO_ROOT / "agents", cards)
    except (CardError, ProfileError) as exc:
        print(f"not started: {exc}")
        return 1
    profile = profiles.get(args.profile)
    if profile is None or profile.front_end != "opencode":
        usable = ", ".join(name for name, p in profiles.items() if p.front_end == "opencode") or "none"
        problem = "no such profile" if profile is None else f"its front_end is {profile.front_end!r}"
        print(f"not started: {args.profile}: {problem}. Profiles for coding sessions: {usable}")
        return 1
    try:
        # Before the branch is made, so a missing install or model leaves the repo alone.
        find_opencode()
        _check_served(profile)
        for tool in profile.tools:
            if tool in TOOL_PORTS and not port_answers(TOOL_PORTS[tool]):
                print(f"note: the {tool} tool server does not answer on port {TOOL_PORTS[tool]}, so the agent "
                      "cannot use it. python -m assistant up starts it.")
        # A relative runs_dir is taken from this project, not from the folder the command runs in.
        where = (Path(args.repo), profile, args.task, REPO_ROOT / settings.runs_dir)
        options = {"context": cards[profile.model].context, "key_names": tier_key_names(settings)}
        session = (continue_session(*where, **options) if args.resume
                   else start_session(*where, main=args.main, **options))
        print(f"Branch: {session.branch} (in {session.repo})\nConfig: {session.config_path}\n"
              "The work stays on this branch. Merging is your step.", flush=True)
        return launch_opencode(session)
    except SessionError as exc:
        print(f"not started: {exc}")
        return 1


def cmd_tools(settings, args) -> int:
    problem = not_ready(args.name, settings)
    if problem:
        print(f"not started: {problem}")
        return 1
    try:
        from . import mcp_servers   # imports mcp, which only the agents extra installs
    except ImportError as exc:
        if (exc.name or "").split(".")[0] != "mcp":
            raise
        print("not started: the tool servers need the mcp package: pip install -e .[agents]")
        return 1
    mcp_servers.serve(args.name, settings)
    return 0


# The model runner: llama-swap with the vault models, the Open WebUI chat page, the tool servers.

LLAMA_PORT = 1234
LLAMA_URL = f"http://127.0.0.1:{LLAMA_PORT}"
WEBUI_URL = "http://127.0.0.1:3000"
SERVE_WAIT_S = 60
WEBUI_WAIT_S = 180          # the first start sets up its database before it answers


class RunnerError(RuntimeError):
    """Something the runner cannot start, in words for the user."""


def port_answers(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def has_mcp() -> bool:
    return importlib.util.find_spec("mcp") is not None


def start_in_new_window(command: list[str]) -> subprocess.Popen:
    """A long-running child in its own console window on Windows, so closing the window stops it."""
    return subprocess.Popen(command, cwd=REPO_ROOT, creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))


def _own_command(args, *words: str) -> list[str]:
    return [sys.executable, "-m", "assistant", "--config", str(Path(args.config).resolve()), *words]


def _agents() -> tuple[dict, dict]:
    try:
        cards = load_cards(REPO_ROOT / "model_cards")
        return cards, load_profiles(REPO_ROOT / "agents", cards)
    except (CardError, ProfileError, OSError) as exc:
        raise RunnerError(str(exc)) from None


def _vault_config(settings) -> swapgen.Generated:
    """The llama-swap config for the vault models; RunnerError when it would serve none."""
    try:
        cards = load_cards(REPO_ROOT / "model_cards")     # not the profiles: a bad one must not stop serve
        bench = (REPO_ROOT / "services" / "llama-swap" / "config.yaml").read_bytes().decode("utf-8")
        made = swapgen.generate(bench, cards, settings.vault_dir, vault.read_manifest(settings.vault_dir))
    except (OSError, ValueError, KeyError) as exc:      # CardError is a ValueError
        raise RunnerError(f"no llama-swap config: {vault.printable(exc)}") from None
    if not made.served:
        for card_id, reason in made.skipped:
            print(f"skipped  {card_id}: {reason}")
        raise RunnerError("no vault model can be served. Add one with: python -m assistant vault add "
                          '<repo> --why "..." (python -m assistant models shows what the cards need)')
    return made


def cmd_models(settings, args) -> int:
    cards, profiles = _agents()
    try:
        stored = vault.read_manifest(settings.vault_dir)["models"]
    except (OSError, ValueError, KeyError) as exc:
        raise RunnerError(f"the vault's manifest.json could not be read: {vault.printable(exc)}") from None
    print(f"{'card':<20} {'modes':<44} {'vault':<6} {'size':>9}  profiles")
    for card_id, card in sorted(cards.items()):
        found = swapgen.find_stored(card, stored)
        files = found.files
        size = f"{sum(f['bytes'] for f in files.values()) / 1e9:.2f} GB" if files else "-"
        users = ", ".join(name for name, p in profiles.items() if p.model == card_id) or "-"
        print(f"{card_id:<20} {', '.join(card.modes):<44} {'no' if found.missing else 'yes':<6} {size:>9}  {users}")
    return 0


def cmd_serve(settings, args) -> int:
    made = _vault_config(settings)
    target = REPO_ROOT / swapgen.GENERATED_PATH
    target.write_bytes(made.text.encode("utf-8"))    # bytes: the bench lines keep their line endings
    for model in made.served:
        print(f"serving  {model}")
    for card_id, reason in made.skipped:
        print(f"skipped  {card_id}: {reason}")
    if port_answers(LLAMA_PORT):
        raise RunnerError(f"something already answers on 127.0.0.1:{LLAMA_PORT}, probably llama-swap (the "
                          "bench's, or an earlier serve). Close its window, then run this again.")
    command = ["powershell", "-ExecutionPolicy", "Bypass", "-File",
               str(REPO_ROOT / "scripts" / "start_llama_swap.ps1"), "-Config", str(target)]
    try:
        return subprocess.run(command, cwd=REPO_ROOT).returncode
    except FileNotFoundError:
        raise RunnerError("PowerShell was not found; serve starts llama-swap on Windows") from None
    except KeyboardInterrupt:
        return 0


def _llama_list(path: str, key: str, field: str) -> list[str] | None:
    """The `field` of each row under `key` in llama-swap's answer; None when it cannot be told."""
    try:
        response = httpx.get(f"{LLAMA_URL}{path}", timeout=10, trust_env=False)
        if response.status_code != 200:
            return None
        rows = response.json()[key]
        if not isinstance(rows, list) or not all(isinstance(row[field], str) for row in rows):
            return None
        return [row[field] for row in rows]
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        return None


def _check_running_llama_swap() -> None:
    """Ask before going on past a loaded bench model, and refuse the bench config. Loads nothing."""
    running = _llama_list("/running", "running", "model")
    loaded = None if running is None else webui.bench_model_loaded(running)
    if running is None or loaded:
        print("Could not tell which model llama-swap has loaded." if running is None else
              f"Warning: llama-swap has {loaded} loaded, which is not a vault model.")
        print("A bench or research run may be using it, and chatting would unload it.")
        try:
            answer = input("Go on? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            raise RunnerError("stopped; nothing was changed")
    served = _llama_list("/v1/models", "data", "id")
    if served is None:
        raise RunnerError(f"what answers on 127.0.0.1:{LLAMA_PORT} did not list its models; close it, then "
                          "run python -m assistant up again")
    if not any(model.startswith("vault/") for model in served):
        raise RunnerError("llama-swap is running the bench config, without vault models. Close its window "
                          "and restart it with: python -m assistant serve")


def _start_serve(settings, args) -> None:
    _vault_config(settings)     # here, so a problem shows in this window and not in one that closes
    print("Starting llama-swap in its own window...")
    child = start_in_new_window(_own_command(args, "serve"))
    deadline = time.monotonic() + SERVE_WAIT_S     # a refused connection alone can take seconds on Windows
    while time.monotonic() < deadline:
        if port_answers(LLAMA_PORT):
            return
        if child.poll() is not None:
            break
        time.sleep(1)
    raise RunnerError(f"llama-swap did not start within {SERVE_WAIT_S} s. Run python -m assistant serve "
                      "here to see why.")


def _start_chat_page() -> None:
    try:
        done = subprocess.run(["docker", "compose", "--profile", "chat", "up", "-d"], cwd=REPO_ROOT)
    except FileNotFoundError:
        raise RunnerError("docker was not found; install Docker Desktop, then open a new terminal") from None
    if done.returncode:
        raise RunnerError("Docker could not start the chat page. Is Docker Desktop open and ready?")


def _start_tool_servers(settings, args, profiles: dict) -> bool:
    """Each in its own window; False when one could not be started."""
    names = ["codex", "offline-docs"]
    # Only OpenCode agents can use web search; the chat page is never connected to it.
    if any(p.privacy == "public" and p.front_end == "opencode" and "web-search" in p.tools
           for p in profiles.values()):
        names.append("web-search")
    ok = True
    for name in names:
        if port_answers(TOOL_PORTS[name]):
            print(f"{name}: already running")
            continue
        problem = not_ready(name, settings) if has_mcp() else 'run: pip install -e ".[agents]"'
        if problem:
            print(f"{name}: not started: {problem}")
            ok = False
            continue
        start_in_new_window(_own_command(args, "tools", "serve", name))
        print(f"{name}: started in its own window")
    return ok


def _sync_chat(profiles: dict, key: str) -> None:
    listed = list(profiles.values())
    try:
        with httpx.Client(trust_env=False) as client:   # no proxy between us and 127.0.0.1
            for line in webui.sync_presets(WEBUI_URL, key, listed, client):
                print(line)
    except webui.WebUIError as exc:
        raise RunnerError(str(exc)) from None
    note = webui.web_search_note(listed)
    if note:
        print(note)


def _wait_for_webui() -> None:
    print("Waiting for the chat page...")
    deadline = time.monotonic() + WEBUI_WAIT_S
    while time.monotonic() < deadline:
        try:
            if httpx.get(f"{WEBUI_URL}/health", timeout=5, trust_env=False).status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(1)
    raise RunnerError(f"the chat page did not answer within {WEBUI_WAIT_S} s; see: docker logs open-webui. "
                      "Then run python -m assistant chat sync")


def cmd_up(settings, args) -> int:
    print("Open Docker Desktop first, and wait until it says it is running.")
    _, profiles = _agents()
    if port_answers(LLAMA_PORT):
        _check_running_llama_swap()
    else:
        _start_serve(settings, args)
    _start_chat_page()
    ok = _start_tool_servers(settings, args, profiles)
    key = os.environ.get("OPENWEBUI_API_KEY", "").strip()
    if key:
        _wait_for_webui()
        _sync_chat(profiles, key)
    else:
        print("Chat profiles not sent: OPENWEBUI_API_KEY is not set (README, \"Chat and code by hand\").")
    print(f"Chat page: {WEBUI_URL}")
    return 0 if ok else 1


def cmd_chat(settings, args) -> int:
    _, profiles = _agents()
    if args.target == "sync":
        key = os.environ.get("OPENWEBUI_API_KEY", "").strip()
        if not key:
            raise RunnerError("OPENWEBUI_API_KEY is not set (README, \"Chat and code by hand\")")
        _sync_chat(profiles, key)
        return 0
    profile = profiles.get(args.target)
    if profile is None or profile.front_end != "chat":
        usable = ", ".join(name for name, p in profiles.items() if p.front_end == "chat") or "none"
        raise RunnerError(f"{args.target} is not a chat profile. Chat profiles: {usable}")
    url = f"{WEBUI_URL}/?model={webui.preset_id(profile.name)}"
    print(url)
    webbrowser.open(url)
    return 0


def _runner(command):
    """A runner command whose RunnerError is printed, not raised."""
    def run(settings, args) -> int:
        try:
            return command(settings, args)
        except RunnerError as exc:
            print(f"{args.command}: {exc}")
            return 1
    return run


def _fmt(value, pattern: str) -> str:
    return "-" if value is None else pattern.format(value)


def cmd_matcher(settings, args) -> int:
    """matcher rescore <eval dir>... --out DIR | audit --out FILE: matcher v2 against finished evals, files only."""
    from . import matcher_rescore
    folder = Path(args.questions_dir)
    if args.action == "audit":
        target = Path(args.out or "results/matcher_audit.md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(matcher_rescore.audit(folder), encoding="utf-8")
        print(f"Saved: {target}")
        return 0
    if not args.paths:
        print("matcher rescore needs at least one eval folder")
        return 1
    out = Path(args.out or "results/matcher_rescore")
    result = matcher_rescore.rescore([Path(p) for p in args.paths], out, folder,
                                     trace=Path(args.trace) if args.trace else None)
    print(f"{result['rows']} facts, {result['new']} new matches, {result['skipped']} runs skipped; "
          f"v1 recompute agrees on {result['agree']} of {result['agree'] + len(result['disagree'])} runs. Saved: {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # Windows consoles are cp1252; an emoji in a reply must not crash
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="python -m assistant", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="assistant.toml")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tiers", help="list tiers and check that each is usable")
    ask = sub.add_parser("ask", help="send one prompt to one or more tiers")
    ask.add_argument("prompt")
    ask.add_argument("-t", "--tier", action="append", help="tier name; repeat to compare tiers")
    ask.add_argument("--public", action="store_true",
                     help="the prompt holds no private code, so cloud tiers may receive it")
    ask.add_argument("--max-tokens", type=int, default=None)
    find = sub.add_parser("search", help="search the web through SearXNG")
    find.add_argument("query")
    find.add_argument("-n", "--limit", type=int, default=8)
    show = sub.add_parser("show", help="print the steps of a logged run")
    show.add_argument("run", help="run id or path to its .jsonl file")
    proxy = sub.add_parser("proxy", help="serve the tiers as an OpenAI-compatible endpoint on 127.0.0.1")
    proxy.add_argument("--port", type=int, default=None, help="default: proxy_port in assistant.toml")
    proxy.add_argument("--public", action="store_true",
                       help="every request in this session is public, so cloud tiers may receive it")
    codex = sub.add_parser("codex", help="list, download or index the papers and books in codex/catalog.toml")
    codex.add_argument("action", choices=("list", "fetch", "index"))
    codex.add_argument("--catalog", default="codex/catalog.toml")
    codex.add_argument("--only", nargs="+", metavar="ID", help="fetch just these catalog ids")
    codex.add_argument("--force", action="store_true", help="rebuild the index even if it is up to date")
    research = sub.add_parser("research", help="a cited report from Local Deep Research, via the gateway")
    research.add_argument("question")
    research.add_argument("-t", "--tier", default=None, help="model tier for LDR (default: the default tier)")
    research.add_argument("--search", choices=SEARCH_TOOLS, default="searxng")
    research.add_argument("--public", action="store_true",
                          help="the question holds nothing private, so cloud tiers and Tavily may see it")
    research.add_argument("--report", action="store_true", help="a long sectioned report instead of a summary")
    research.add_argument("--verify", action="store_true", help="check the report's citations when it is done")
    research.add_argument("--repair", action="store_true", help="check the citations, then fix or remove failed claims")
    check = sub.add_parser("verify", help="check a research report's citations against its sources")
    check.add_argument("run", help="research run id (a folder in runs/) or path to the folder")
    check.add_argument("-t", "--tier", default=None, help="model tier for the support check (default: local)")
    check.add_argument("--public", action="store_true", help="the report and its sources may go to a cloud tier")
    check.add_argument("--reload-every", type=int, default=0, metavar="N",
                       help="reload the local model in LM Studio every N model calls (long reports)")
    mend = sub.add_parser("repair", help="fix or remove the claims in a report that fail the citation check")
    mend.add_argument("run", help="research run id (a folder in runs/) or path to the folder")
    mend.add_argument("-t", "--tier", default=None, help="local model tier for the repair (default: local)")
    mend.add_argument("--reload-every", type=int, default=0, metavar="N",
                      help="reload the local model in LM Studio every N model calls (long reports)")
    evaluate = sub.add_parser("eval", help="run the research eval: each question researched, verified and repaired")
    evaluate.add_argument("--questions", default=None, help="default: evals/research_questions.toml")
    evaluate.add_argument("--mode", action="append", choices=list(MODES), help="repeat; default: all modes")
    evaluate.add_argument("--only", nargs="+", metavar="ID", help="just these question ids")
    evaluate.add_argument("--verify-tier", default=None, help="local tier for the citation check")
    evaluate.add_argument("--runs", type=int, default=None, help="runs per question and mode (default 2)")
    evaluate.add_argument("--no-tavily", action="store_true",
                          help="never fall back to Tavily, even for these public questions")
    evaluate.add_argument("--tavily-fallback", action="store_true",
                          help="with --bench, dev split only: top up thin searches of public questions with Tavily")
    evaluate.add_argument("--no-reload", action="store_true",
                          help="keep the loaded model instead of reloading it before each question")
    evaluate.add_argument("--bench", default=None, metavar="SPEC",
                          help="run a research bench candidate; questions, runs and Tavily come from the spec")
    evaluate.add_argument("--candidate", default=None, help="with --bench: a name from the spec's [candidates]")
    evaluate.add_argument("--split", choices=("dev", "test"), default=None,
                          help="with --bench: dev (default; free, not logged) or test (frozen spec, capped, logged)")
    evaluate.add_argument("--preflight", action="store_true",
                          help="with --bench --split dev: 3 questions plus log checks; a test attempt needs it to pass")
    evaluate.add_argument("--tavily-unchecked", action="store_true",
                          help="with --bench, test split or --preflight: you checked the Tavily credits yourself "
                          "because the count can't be read")
    evaluate.add_argument("--variance-probe", type=int, default=None, metavar="N",
                          help="with --bench --split dev: run each question N times to measure the spread; no "
                          "attempt, no pass or miss")
    evaluate.add_argument("--retest-reason", default="", metavar="TEXT",
                          help='with --split test, for a GGUF that already has a test run: "interval" (the pass line '
                          'is inside its last 95% interval) or "defect: <what was fixed>"; goes in the ledger note')
    evaluate.add_argument("--ledger", default=DEFAULT_LEDGER,
                          help="with --bench: the committed record of test-split attempts")
    again = sub.add_parser("rescore", help="score a finished eval again from its saved reports (no model calls)")
    again.add_argument("eval_dir", help="the eval's folder, e.g. runs/eval-20261114-...")
    again.add_argument("--questions", default="evals/research_questions.toml")
    ref = sub.add_parser("referee", help="judge a finished eval's reports with the pinned bench referee")
    ref.add_argument("words", nargs="+", help="an eval folder, e.g. runs/eval-20261115-..., or: calibrate "
                     "sample|spot|agree|run ...")
    ref.add_argument("--bench", default="evals/bench_v1.toml")
    ref.add_argument("--out", help="calibrate sample|spot: the CSV to write")
    ref.add_argument("--tier", help="calibrate run: the tier to judge with (default: the spec's referee tier)")
    ref.add_argument("--extra", help="calibrate split: pairs labelled later, which all go to the holdout")
    ref.add_argument("--split", choices=("dev", "holdout"),
                     help="calibrate run: which half of the labels this CSV is; holdout needs --look")
    ref.add_argument("--setup", default="minicheck", choices=("minicheck", "qwen", "all"),
                     help="calibrate run --round v3: minicheck (default, the primary setup) or all (minicheck and "
                     "qwen); qwen alone is refused, it can only run in the same look as minicheck")
    ref.add_argument("--technical-retry", metavar="REASON",
                     help="calibrate run --round v3 --look 2: why look 1 failed for a technical reason; "
                     "recorded in holdout_looks.csv")
    ref.add_argument("--strata", action="store_true", help="audit sample|score: bench v2's two-stratum audit")
    ref.add_argument("--key", help="audit score --strata: the key file, for a sheet saved under another name")
    ref.add_argument("--look", type=int, help="calibrate run --split holdout, run|render --round v3: the look number "
                     "(1 or 2)")
    ref.add_argument("--kind", choices=("chat", "checker"), help="calibrate run: referee kind (default: the spec's)")
    ref.add_argument("--checker-format", help="calibrate run: minicheck or granite-guardian (default: the spec's)")
    ref.add_argument("--checker-context", help="calibrate run: how a checker gets the question: claim_prefix, "
                     "doc_prefix, or an empty string for none (default: the spec's)")
    ref.add_argument("--threshold", type=float, help="calibrate run: checker threshold (default: the spec's)")
    ref.add_argument("--gguf-env", help="calibrate run (dev): the variable naming the referee file (default: the spec's)")
    ref.add_argument("--round", choices=("v1", "v2", "v3"), default="v1",
                     help="calibrate: v1 (default); v2: dev is the 210 v1 pairs, the holdout is the sealed "
                     "results/calibration_v2_holdout.csv, files go to results/referee_rework_v2/; v3 (the agreement "
                     "bar, files in results/ and results/referee_rework_v3/): sample (fresh distinct pairs, v1 and "
                     "v2 sentences excluded, drawn once), adjudicate (two label files into the holdout via "
                     "disagreements.md), seal, run --look N (the v2 frozen setups unchanged, H3 verdict) and "
                     "render --look N (the full look report from its saved verdict CSVs)")
    ref.add_argument("--reseal", action="store_true",
                     help="calibrate seal --round v2|v3: replace the seal, keeping the old one in the record; "
                     "refused once any holdout look is logged")
    ref.add_argument("--exclude", nargs="+", metavar="CSV",
                     help="calibrate sample: leave out every sentence in these CSVs' statement column (v2 sampling)")
    ref.add_argument("--distinct", action="store_true",
                     help="calibrate sample: one pair per distinct sentence (v2 sampling)")
    ref.add_argument("--append", action="store_true",
                     help="calibrate sample (v2): add a batch of new sentences to an existing --out file")
    ref.add_argument("--n", type=int, help="calibrate sample|spot: how many pairs (default 150 or 25; v2: 100 or 20)")
    ref.add_argument("--seed", type=int, help="calibrate sample|spot: the draw's seed (default: the plan's)")
    snap = evaluate.add_mutually_exclusive_group()
    snap.add_argument("--record-search", metavar="DIR", help="save the page searches of local and offline modes")
    snap.add_argument("--replay-search", metavar="DIR", help="answer the page searches from a recording, offline")
    card = sub.add_parser("scorecard", help="fit, refereed quality and rank of research bench evals")
    card.add_argument("eval_dirs", nargs="+", help="bench eval folders, e.g. runs/eval-20261115-...")
    card.add_argument("--bench", default="evals/bench_v1.toml")
    card.add_argument("--out", default=None, help="default: results/bench_v<version>_scorecard.md (and .csv) for the "
                      "test split, results/bench_v<version>_dev_scorecard.md for dev")
    claims = sub.add_parser("claims", help="sample the checker's verdicts for labelling, or score the labels")
    claims.add_argument("action", choices=["sample", "score"])
    claims.add_argument("paths", nargs="*", help="sample: eval folders; score: the labelled CSV")
    claims.add_argument("--out", default="results/claim_sample.csv")
    claims.add_argument("--passed", type=int, default=40, help="passed claims to sample (default 40)")
    claims.add_argument("--removed", type=int, default=20, help="removed claims to sample (default 20)")
    claims.add_argument("--seed", type=int, default=20261115)
    dec = sub.add_parser("decide", help="fast local decisions: probe the methods, or score the labelled cases")
    dec.add_argument("action", choices=("probe", "check"))
    dec.add_argument("-t", "--tier", action="append", help="local tier; repeat to compare (default: the default tier)")
    dec.add_argument("--cases", default="evals/decide_cases.toml")
    dec.add_argument("--only", nargs="+", metavar="ID", help="just these case ids")
    dec.add_argument("--method", choices=METHODS, default="auto")
    dec.add_argument("--debias", action="store_true",
                     help="also ask with the options reversed and average, against first-option bias")
    store = sub.add_parser("vault", help="the model vault: verified local copies of the models you picked")
    store.add_argument("action", choices=("add", "import", "plan", "sync", "list", "verify", "scan"))
    store.add_argument("names", nargs="*",
                       help="add: one repo; import: one folder; verify: model names; scan: one file")
    store.add_argument("--why", help="add, import: why you picked this model")
    store.add_argument("--include", action="append", metavar="GLOB",
                       help="add: weight files to keep, e.g. *Q4_K_M.gguf; repeat for more")
    store.add_argument("--revision", help="add: the commit to pin (default: the repo's current one)")
    store.add_argument("--name", help="import: the name to file it under, <publisher>/<repo>")
    store.add_argument("--license", help="import: the base model's license")
    store.add_argument("--picks", default="vault.toml", help="the models chosen for the vault")
    store.add_argument("--only", nargs="+", metavar="NAME", help="sync: just these picks")
    mat = sub.add_parser("matcher", help="matcher v2 against finished evals (no model calls): rescore, or audit the questions")
    mat.add_argument("action", choices=("rescore", "audit"))
    mat.add_argument("paths", nargs="*", help="rescore: eval folders")
    mat.add_argument("--out", help="rescore: output folder; audit: output file")
    mat.add_argument("--questions-dir", default="evals", help="the folder holding the *questions*.toml files")
    mat.add_argument("--trace", help="rescore: facts_trace_groups.csv to join as trace_category_v1")
    code = sub.add_parser("code", help="a coding session in OpenCode, on a new branch of your repo")
    code.add_argument("profile", help="an agent profile with front_end = \"opencode\", such as coder")
    code.add_argument("repo", help="the git repository to work in")
    code.add_argument("--task", required=True, help="a short name for the branch, such as fix-dates")
    code.add_argument("--main", default="main", help="the branch to start from (default: main)")
    code.add_argument("--continue", dest="resume", action="store_true",
                      help="go on with the task's branch, which must be checked out; unfinished work may be there")
    sub.add_parser("models", help="the model cards, whether the vault holds them and which agents use them")
    sub.add_parser("serve", help="start llama-swap with the vault models added to the bench config")
    sub.add_parser("up", help="start llama-swap, the chat page and the tool servers")
    chat = sub.add_parser("chat", help="open an agent's chat, or send the chat profiles to Open WebUI")
    chat.add_argument("target", metavar="profile|sync", help="a chat profile such as researcher, or sync")
    sub.add_parser("app", help="open the local chat page, with a model server of its own")
    tools = sub.add_parser("tools", help="run a tool server that agents connect to")
    tools.add_argument("action", choices=("serve",))
    tools.add_argument("name", choices=list(TOOL_PORTS))
    args = parser.parse_args(argv)
    args.argv = list(sys.argv[1:] if argv is None else argv)
    if args.command == "vault" and args.action == "sync":
        args.names = args.only or []

    settings = load_settings(args.config)
    handler = {"tiers": cmd_tiers, "ask": cmd_ask, "search": cmd_search, "show": cmd_show,
               "proxy": cmd_proxy, "codex": cmd_codex,
               "research": cmd_research, "verify": cmd_verify, "repair": cmd_repair,
               "eval": cmd_eval, "rescore": cmd_rescore, "referee": cmd_referee, "scorecard": cmd_scorecard, "claims": cmd_claims, "decide": cmd_decide, "vault": cmd_vault, "matcher": cmd_matcher,
               "code": cmd_code, "tools": cmd_tools,
               "models": _runner(cmd_models), "serve": _runner(cmd_serve), "up": _runner(cmd_up),
               "chat": _runner(cmd_chat), "app": cmd_app}[args.command]
    return handler(settings, args)


if __name__ == "__main__":
    sys.exit(main())
