"""What an eval ran with, saved as manifest.json in its folder so a result can be traced back.

Records the git commit (and whether the tree had uncommitted changes), Python and OS, the
tiers (no keys: only the name of the environment variable that holds one), the research and
search settings, the search cache version, the question file's hash, and the GGUF files that
llama-swap serves (GEMMA_GGUF, QWEN_GGUF, NOMIC_GGUF; see services/llama-swap/config.yaml)
with their size and sha256. runs/ is git-ignored, so copy the manifest into results/ with the
write-up.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .config import Settings
from .runlog import read_run
from .sources import CACHE_VERSION

GGUF_ENVS = ("GEMMA_GGUF", "QWEN_GGUF", "NOMIC_GGUF", "REFEREE_GGUF", "MINICHECK_GGUF", "GUARDIAN_GGUF")
CHUNK = 1 << 20
REPO_ROOT = Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True,
                              cwd=REPO_ROOT).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def gguf_files(env=os.environ, hash_files: bool = True) -> dict:
    files = {}
    for name in GGUF_ENVS:
        path = env.get(name)
        if not path:
            continue
        entry = {"path": path}
        if Path(path).is_file():
            entry["bytes"] = Path(path).stat().st_size
            if hash_files:
                entry["sha256"] = sha256_file(Path(path))
        else:
            entry["missing"] = True
        files[name] = entry
    return files


def _fetch_props(url: str) -> dict:
    return httpx.get(url, timeout=300).json()   # a cold model load can take minutes


def _fetch_logs(url: str) -> str:
    return httpx.get(url, timeout=10).text


DRAFT_LINE = re.compile(r"(?i)draft|speculative|mtp")


def server_draft_lines(base_url: str, fetch_logs=None) -> list[str]:
    """Up to 20 lines of llama-swap's log that mention draft, speculative decoding or MTP: the proof
    the server really ran it. The lines are server-wide, not tied to one model or run: the per-call
    draft_n / draft_n_accepted in the run log are the proof MTP ran for a call. Best effort: any error gives []."""
    fetch_logs = fetch_logs or _fetch_logs
    try:
        text = fetch_logs(f"{base_url.removesuffix('/').removesuffix('/v1')}/logs")
        return [line.strip() for line in str(text).splitlines() if DRAFT_LINE.search(line)][:20]
    except Exception:   # noqa: BLE001 - the manifest must not fail because the server is down
        return []


def call_summary(run_logs: list[Path]) -> dict:
    """What the model steps of these runs were sent and how well the draft model did, per "tier/step"."""
    groups: dict[str, dict] = {}
    for path in run_logs:
        try:
            steps = read_run(Path(path))
        except (OSError, ValueError):   # a missing log, or a half-written JSONL line
            continue
        for step in steps:
            if step.get("kind") != "model":
                continue
            group = groups.setdefault(f"{step.get('tier')}/{(step.get('sent') or {}).get('step') or '-'}",
                                      {"calls": 0, "sent": {}, "draft_n": 0, "draft_n_accepted": 0})
            group["calls"] += 1
            sent = step.get("sent") or {}
            entry = group["sent"].setdefault(json.dumps(sent, sort_keys=True), {"sent": sent, "count": 0})
            entry["count"] += 1
            group["draft_n"] += step.get("draft_n") or 0
            group["draft_n_accepted"] += step.get("draft_n_accepted") or 0
    for group in groups.values():
        group["sent"] = list(group["sent"].values())
        group["acceptance"] = (round(group["draft_n_accepted"] / group["draft_n"], 3) if group["draft_n"] else None)
    return groups


def refresh_run_facts(settings: Settings, manifest: dict, run_ids: list[str], tier_name: str | None = None) -> None:
    """After the runs: the seed, what the calls were sent and the server's draft lines, into the manifest."""
    manifest["seed"] = settings.seed
    manifest["calls"] = call_summary([Path(settings.runs_dir) / f"{run_id}.jsonl" for run_id in run_ids])
    used = settings.tier(tier_name or settings.default_tier)
    if used.kind == "local":
        manifest.setdefault("server", {})["draft_lines"] = server_draft_lines(used.base_url)


def server_info(settings: Settings, tier_name: str | None = None, fetch_props=None,
                config_path: Path | None = None, fetch_logs=None) -> dict:
    """The llama.cpp build that serves the tier the run uses (llama-server's /props via llama-swap,
    as in bench_spec.served_model_path) and the llama-swap launch command of each local model.
    Only that one tier is probed: the request loads its model, and probing more would swap models
    for nothing. Best effort: no local tier or an unreachable server gives build ""; a missing
    config gives no commands."""
    fetch_props = fetch_props or _fetch_props
    config_path = Path(config_path or REPO_ROOT / "services" / "llama-swap" / "config.yaml")
    local = [t for t in settings.tiers.values() if t.kind == "local"]
    used = settings.tier(tier_name or settings.default_tier)
    build = ""
    draft_lines: list[str] = []
    if used.kind == "local":
        url = f"{used.base_url.removesuffix('/').removesuffix('/v1')}/upstream/{used.model}/props"
        try:
            build = str(fetch_props(url).get("build_info") or "")
        except Exception:   # noqa: BLE001 - the manifest must not fail because the server is down
            pass
        draft_lines = server_draft_lines(used.base_url, fetch_logs)   # after /props, which loads the model
    try:
        text = config_path.read_text(encoding="utf-8")
    except OSError:
        text = ""
    commands = {}
    # shortcut: regex needs 2/4/6-space indentation and the `cmd: |` form; use a YAML parser if the config format changes.
    # No yaml module here: each entry is `  "name":` then `    cmd: |` and an indented block.
    for name, cmd in re.findall(r'^  "?([^"\n:]+)"?:\n    cmd: \|\n((?:      .*\n?)+)', text, re.MULTILINE):
        if any(t.model == name for t in local):
            commands[name] = cmd.strip()
    return {"llama_cpp_build": build, "commands": commands, "draft_lines": draft_lines}


def build_manifest(settings: Settings, *, modes: list[str], runs: int, question_ids: list[str],
                   questions_path: str | Path | None = None, env=os.environ, hash_files: bool = True,
                   bench: dict | None = None, fetch_props=None,
                   llama_swap_config: Path | None = None, server_tier: str | None = None,
                   fetch_logs=None) -> dict:
    """bench: the research bench stamp of a candidate run (version, split, candidate, candidate_key,
    candidate_gguf_sha256), saved under "bench" so a score names the bench and candidate it is for."""
    tiers = {}
    for name, tier in settings.tiers.items():
        tiers[name] = {key: value for key, value in asdict(tier).items() if key != "extra_body"}
        tiers[name]["extra_body"] = tier.extra_body
    manifest = {
        "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_sha": _git("rev-parse", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain", "--untracked-files=no")),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "model_server": settings.model_server,
        "default_tier": settings.default_tier,
        "tiers": tiers,
        "research": {k: str(v) if isinstance(v, Path) else v for k, v in asdict(settings.research).items()},
        "search": asdict(settings.search),
        "search_cache_version": CACHE_VERSION,
        "modes": modes,
        "runs": runs,
        "questions": question_ids,
        "gguf": gguf_files(env, hash_files),
        "server": server_info(settings, server_tier, fetch_props, llama_swap_config, fetch_logs),
        "seed": settings.seed,
    }
    if questions_path and Path(questions_path).is_file():
        manifest["questions_file"] = {"path": str(questions_path), "sha256": sha256_file(Path(questions_path))}
    if bench is not None:
        manifest["bench"] = bench
    return manifest


def write_manifest(out_dir: Path, manifest: dict) -> Path:
    path = Path(out_dir) / "manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return path
