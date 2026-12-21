"""Serving-flag probe for Qwen3.5 9B + MTP on the RTX 3060 PC (dev only, no bench split, no ledger attempt).

Starts its own llama-server once per variant (the baseline of services/llama-swap/config.yaml plus one
change), measures speed, memory and three sanity prompts, and stops it. Defaults are left alone.

    python scripts/serving_flags_probe.py run --out results/serving_flags_2026-12-21 [--only lazy] [--variant NAME="ARGS"]
    python scripts/serving_flags_probe.py table results/serving_flags_2026-12-21

`run` writes <out>/<variant>/{server.log,ram.csv,probe.jsonl,summary.json} and <out>/table.md.
This script sends prompts only. It never runs code a model writes.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import qwen4_probe as q4  # noqa: E402
from assistant.sysmon import Timeline, gpu_snapshot, swap_used_mb  # noqa: E402

# Same flags as the `lean` macro and QWEN_DRAFT_ARGS in services/llama-swap and scripts/start_llama_swap.ps1.
LEAN = "-ngl 99 -lm mmap -cram 0 -np 1 -kvu -fa auto -t 4 --no-mmproj"
DRAFT_ARGS = "--spec-type draft-mtp --spec-draft-n-max 2"
MODEL_ID = "qwen3.5-9b"
VARIANTS: dict[str, list[str]] = {
    "base": [],
    "lm-none": ["-lm", "none"],
    "lazy": ["--lazy-mode", "on"],
    "cache-disk": ["--cache-disk", "{dir}/kvcache", "--cache-ram", "512", "--ctx-checkpoints", "2"],
    "ctx-48k": ["-c", "49152"],
    "ctx-64k": ["-c", "65536"],
    "reasoning-off": ["--reasoning", "off"],
    "seed": ["--seed", "42"],
}
BACKGROUND = {"steam.exe", "msedge.exe", "nordvpn.exe", "nordvpn-service.exe"}
SANITY = [
    ("sanity-math", "What is 17 * 23? Reply with only the number.", lambda c: "391" in c),
    ("sanity-capital", "What is the capital of Australia? Reply with one word.", lambda c: "canberra" in c.lower()),
    ("sanity-code", "Write a Python function is_even(n) that returns True if n is even. Reply with only the code.",
     lambda c: "def is_even" in c),
]
DEFAULT_SAMPLING = '{"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.01, "presence_penalty": 1.5}'
COLUMNS = [("variant", None), ("status", "status"), ("load s", "load_s"), ("VRAM after load MB", "vram_after_load_mb"),
           ("peak VRAM MB", "peak_vram_mb"), ("min free RAM MB", "min_free_ram_mb"), ("swap growth MB", "swap_growth_mb"),
           ("decode 2k", "decode_tps_2k"), ("decode 16k", "decode_tps_16k"), ("decode long", "decode_tps_long"),
           ("prefill 16k", "prefill_tps_16k"), ("draft accept %", None), ("sanity", None), ("seed same", None)]


def find_newest(root: Path, pattern: str, exclude: tuple[str, ...] = ()) -> Path | None:
    hits = [p for p in root.rglob(pattern) if p.is_file() and not any(p.name.startswith(x) or x in p.name for x in exclude)]
    return max(hits, key=lambda p: p.stat().st_mtime, default=None)


def build_command(server: Path, qwen: Path, draft: Path, port: int, extra: list[str]) -> list[str]:
    base = [str(server), "--host", "127.0.0.1", "--port", str(port), "-m", str(qwen), "-c", "32768", *LEAN.split(),
            "--model-draft", str(draft), *DRAFT_ARGS.split()]
    return base + extra  # llama.cpp takes the last value of a repeated flag


def effective_ctx(command: list[str]) -> int:
    return [int(command[i + 1]) for i, tok in enumerate(command) if tok == "-c"][-1]


def flag_regex(flag: str) -> re.Pattern:
    return re.compile(r"(?<![\w-])" + re.escape(flag) + r"(?![\w-])")


def check_flags(extra: list[str], help_text: str) -> tuple[list[str], list[str]]:
    """(missing flags, help lines that mention any of the variant's flags)."""
    flags = [t for t in extra if t.startswith("-")]
    missing = [f for f in flags if not flag_regex(f).search(help_text)]
    lines = [ln.strip() for ln in help_text.splitlines() if any(flag_regex(f).search(ln) for f in flags)]
    return missing, lines


def refuse_reasons(process_names: list[str], port: int, port_in_use: bool) -> list[str]:
    busy = sorted({n for n in process_names if n.lower().startswith(("llama-server", "llama-swap"))})
    reasons = [f"{n} is running" for n in busy]
    return reasons + ([f"port {port} is in use"] if port_in_use else [])


def port_busy(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def swap_growth(ram_csv: Path, start: int | None) -> int | None:
    if start is None or not ram_csv.exists():
        return None
    with open(ram_csv, newline="", encoding="utf-8") as handle:
        seen = [int(r["swap_used_mb"]) for r in csv.DictReader(handle) if r.get("swap_used_mb")]
    return max(seen) - start if seen else None


def rollup(rows: list[dict]) -> dict:
    out: dict = {}
    for tag in ("2k", "16k", "long"):
        mine = [r for r in rows if r["step"].startswith(f"speed-{tag}-")]
        out[f"decode_tps_{tag}"] = q4._median([r.get("decode_tps") for r in mine])
        out[f"prefill_tps_{tag}"] = q4._median([r.get("prefill_tps") for r in mine])
    speed = [r for r in rows if r["step"].startswith("speed-")]
    drafted = sum(r.get("draft_n") or 0 for r in speed)
    out["draft_accept_rate"] = sum(r.get("draft_n_accepted") or 0 for r in speed) / drafted if drafted else None
    vram = [r["vram_used_mb"] for r in rows if r.get("vram_used_mb") is not None]
    out["peak_vram_mb"] = max(vram) if vram else None
    out["sanity_passed"] = sum(1 for r in rows if r["step"].startswith("sanity-") and r.get("pass"))
    out["errors"] = [r for r in rows if "error" in r]
    return out


def ask(probe: q4.Probe, step: str, prompt: str, max_tokens: int, check=None) -> tuple[dict, str]:
    """One chat through Probe.chat, reading content and reasoning_content; row is appended to probe.jsonl."""
    row: dict = {"step": step}
    content = reasoning = ""
    try:
        reply = probe.chat(prompt, max_tokens)
        choice = reply["choices"][0]
        content = choice["message"].get("content") or ""
        reasoning = choice["message"].get("reasoning_content") or ""
        row.update(q4.parse_timings(reply), finish_reason=choice.get("finish_reason"),
                   has_reasoning=bool(choice["message"].get("reasoning_content")), content_tail=content[-300:])
        row["pass"] = bool(check(content)) if check else None
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as error:
        row.update(error=f"{type(error).__name__}: {error}", **{"pass": False})
    row["vram_used_mb"] = (gpu_snapshot() or {}).get("vram_used_mb")
    probe.rows.append(row)
    with open(probe.out / "probe.jsonl", "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")
    return row, content + reasoning  # under thinking a short reply can be all reasoning_content


def seed_identical(results: list[tuple[dict, str]]) -> bool | None:
    """None when a request failed or both replies are empty: equal empty strings prove nothing."""
    if any("error" in row for row, _ in results) or not any(text for _, text in results):
        return None
    return results[0][1] == results[1][1]


def stop(proc: subprocess.Popen, port: int) -> None:
    proc.terminate()
    try:
        proc.wait(30)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
    deadline = time.perf_counter() + 30  # the next variant binds the same port
    while port_busy(port) and time.perf_counter() < deadline:
        time.sleep(0.5)


def run_all(names: list[str], variants: dict[str, list[str]], out: Path, runner) -> None:
    """One variant crashing must not skip the rest or the table."""
    for name in names:
        print(f"== {name}")
        try:
            runner(name, variants[name])
        except Exception as error:  # noqa: BLE001
            summary = {"name": name, "status": "crashed", "error": f"{type(error).__name__}: {error}"}
            (out / name).mkdir(parents=True, exist_ok=True)
            (out / name / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
            print(f"{name} crashed: {summary['error']}", file=sys.stderr)


def run_variant(name: str, extra: list[str], out: Path, args, server: Path, qwen: Path, draft: Path,
                help_text: str, sampling: dict, background: list[str]) -> dict:
    vdir = out / name
    vdir.mkdir(parents=True, exist_ok=True)
    for stale in ("ram.csv", "probe.jsonl", "summary.json", "server.log"):  # Timeline and Probe append
        (vdir / stale).unlink(missing_ok=True)
    extra = [t.replace("{dir}", str(vdir)) for t in extra]
    command = build_command(server, qwen, draft, args.port, extra)
    summary: dict = {"name": name, "status": "ok", "extra_args": extra, "command": command,
                     "background_apps": background}
    missing, lines = check_flags(extra, help_text)
    summary["help_lines"] = lines
    if missing:
        summary.update(status="flag_unknown", missing=missing)
        (vdir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary

    base_url = f"http://127.0.0.1:{args.port}"
    swap_start = swap_used_mb()
    summary["swap_start_mb"] = swap_start
    rows: list[dict] = []
    log_path = vdir / "server.log"
    with Timeline(vdir / "ram.csv", interval_s=1.0) as timeline, open(log_path, "wb") as log:
        spawned = time.perf_counter()
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            healthy = False
            while time.perf_counter() - spawned < 300 and proc.poll() is None:
                try:
                    healthy = httpx.get(f"{base_url}/health", timeout=5).status_code == 200
                except httpx.HTTPError:
                    pass
                if healthy:
                    break
                time.sleep(1)
            if not healthy:
                summary["status"] = "load_failed"
                summary["log_tail"] = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-30:]
            else:
                summary["load_s"] = round(time.perf_counter() - spawned, 1)
                summary["vram_after_load_mb"] = (gpu_snapshot() or {}).get("vram_used_mb")
                probe = q4.Probe(base_url, MODEL_ID, vdir, sampling, 256)
                steps = [(f"speed-{t}-{i}", q4.build_prompt(n)) for t, n in (("2k", 2000), ("16k", 16000))
                         for i in (1, 2)]
                ctx = effective_ctx(command)
                if ctx > 32768:
                    steps.append(("speed-long-1", q4.build_prompt(int(ctx * 0.85))))
                for step, prompt in steps:
                    probe.measure(step, prompt, 256, timeline)
                for step, prompt, check in SANITY:
                    ask(probe, step, prompt, 3000, check)
                warm = q4.Probe(base_url, MODEL_ID, vdir, {**sampling, "temperature": 0.8}, 512)
                # 512 tokens: thinking can use 64 before any content
                summary["seed_identical"] = seed_identical(
                    [ask(warm, f"seed-{i}", "Write one sentence about the sea.", 512) for i in (1, 2)])
                rows = probe.rows + warm.rows
        finally:
            stop(proc, args.port)
    log_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    draft_lines = [ln for ln in log_lines if "draft" in ln and "accept" in ln.lower()]
    summary.update(rollup(rows))
    if summary["status"] != "ok":
        summary["sanity_passed"] = None
    summary.update(min_free_ram_mb=timeline.lowest[0] if timeline.lowest else None,
                   swap_growth_mb=swap_growth(vdir / "ram.csv", swap_start),
                   draft_log_count=len(draft_lines), draft_log_tail=draft_lines[-5:])
    (vdir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def render_table(summaries: list[dict]) -> str:
    order = list(VARIANTS)
    summaries = sorted(summaries, key=lambda s: (order.index(s["name"]) if s["name"] in order else len(order), s["name"]))

    def cell(s: dict, header: str, key: str | None) -> str:
        if header == "variant":
            return s["name"]
        if header == "draft accept %":
            rate = s.get("draft_accept_rate")
            return "-" if rate is None else f"{rate * 100:.1f}"
        if header == "sanity":
            return "-" if s.get("sanity_passed") is None else f"{s['sanity_passed']}/3"
        if header == "seed same":
            return "-" if s.get("seed_identical") is None else ("yes" if s["seed_identical"] else "no")
        value = s.get(key)
        return "-" if value is None else str(value)

    head = [h for h, _ in COLUMNS]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(cell(s, h, k) for h, k in COLUMNS) + " |" for s in summaries]
    return "\n".join(lines) + "\n"


def write_table(out: Path) -> str:
    table = render_table([json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob("*/summary.json"))])
    (out / "table.md").write_text(table, encoding="utf-8")
    print(table)
    return table


def run(args) -> int:
    names = [p.info["name"] or "" for p in psutil.process_iter(["name"])]
    reasons = refuse_reasons(names, args.port, port_busy(args.port))
    if reasons:
        print("Refusing to start: " + "; ".join(reasons) + ". Stop them first.", file=sys.stderr)
        return 2
    current = args.llama_cpp / "current.txt"
    if not current.exists():
        print(f"No llama.cpp install found ({current}). Run scripts\\install_llama_cpp.ps1.", file=sys.stderr)
        return 2
    server = Path(current.read_text(encoding="utf-8").strip()) / "llama-server.exe"
    qwen = find_newest(args.models, "*Qwen3.5-9B*Q4_K_M*.gguf", exclude=("mmproj", "MTP-ONLY"))
    draft = find_newest(args.models, "*Qwen3.5-9B-MTP-ONLY*Q4_K_M*.gguf")
    if not server.exists() or not qwen or not draft:
        print(f"Missing: server {server} ({server.exists()}), Qwen GGUF {qwen}, MTP draft {draft} "
              f"(the baseline needs all three, under {args.models}).", file=sys.stderr)
        return 2
    variants = dict(VARIANTS)
    for item in args.variant:
        name, _, extra = item.partition("=")
        variants[name] = shlex.split(extra, posix=False)
    chosen = args.only or list(variants)
    unknown = [n for n in chosen if n not in variants]
    if unknown:
        print(f"Unknown variant(s): {unknown}", file=sys.stderr)
        return 2
    background = sorted({n.lower() for n in names} & BACKGROUND)
    if background:
        print(f"WARNING: background apps running, they can skew the numbers: {background}")
    helped = subprocess.run([str(server), "--help"], capture_output=True, text=True, timeout=60)
    help_text = helped.stdout + helped.stderr  # older builds print help to stderr
    sampling = json.loads(args.sampling)
    args.out.mkdir(parents=True, exist_ok=True)
    run_all(chosen, variants, args.out, lambda name, extra: run_variant(
        name, extra, args.out, args, server, qwen, draft, help_text, sampling, background))
    write_table(args.out)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="start llama-server per variant and measure")
    r.add_argument("--out", required=True, type=Path)
    r.add_argument("--only", action="append", default=[], metavar="NAME")
    r.add_argument("--variant", action="append", default=[], metavar="NAME=ARGS", help="add or replace a variant")
    r.add_argument("--models", type=Path, default=Path("D:/models"))
    r.add_argument("--llama-cpp", type=Path, default=Path(os.environ.get("USERPROFILE", "~")) / "tools" / "llama.cpp")
    r.add_argument("--port", type=int, default=10099)
    r.add_argument("--sampling", default=DEFAULT_SAMPLING)
    t = sub.add_parser("table", help="write <out>/table.md from every variant's summary.json")
    t.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.command == "run":
        return run(args)
    write_table(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
