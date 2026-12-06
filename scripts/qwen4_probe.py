"""Fit probe for one model configuration served by llama-swap (Qwen4 plan, Tasks 4 to 8).

Pre-registered plan: research/ideas/qwen4-35b-a3b-plan.md in the project files. It measures,
for the model that llama-swap is serving right now:

  * prefill and decode speed at about 2K, 16K and 30K prompt tokens (3 repeats each), from the
    `timings` block llama-server adds to every reply;
  * free RAM (sampled into ram.csv by assistant.sysmon.Timeline), VRAM and disk reads during
    each request;
  * 10 long-output prompts, checked by the loop rule below;
  * 3 unload/reload cycles through llama-swap.

    python scripts/qwen4_probe.py run --model qwen4-35b-a3b --label A --out results/qwen4_probe/A
    python scripts/qwen4_probe.py decide results/qwen4_probe --tools A=results/<bench run>/summary.json

`run` writes probe.jsonl, ram.csv and summary.json into --out. `decide` applies the five pass-line
items to every summary.json under a folder and writes decision.json there. The pass line is fixed
by the plan; the numbers below are copied from it and must not be tuned after a run.

This script sends prompts only. It never runs code a model writes.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import httpx
import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant.sysmon import Timeline, gpu_snapshot  # noqa: E402

# Pass line, pre-registered 2026-12-05. Do not change after sign-off.
MIN_FREE_RAM_MB = 2048
MIN_DECODE_TPS_16K = 25.0
MIN_PREFILL_TPS_16K = 300.0
MIN_TOOLS_SCORE = 0.90
MAX_LOOPING_PROMPTS = 1
CYCLES = 3

# Loop rule: the same 50-word span 3 or more times, or the reply hit max_tokens.
LOOP_SPAN_WORDS = 50
LOOP_REPEATS = 3

PROMPT_SIZES = {"2k": 2_000, "16k": 16_000, "30k": 30_000}
# measured on this filler with Qwen4 (64,205 chars -> 11,243 tokens; 4 gave "16K" = 11K).
# The reply's timings.prompt_n records the real count.
CHARS_PER_TOKEN = 5.7

LOOP_PROMPTS = [
    "Write a detailed 1,500-word tutorial on Python's asyncio event loop, with examples.",
    "Explain, step by step, how a B-tree insertion works, including node splits, in about 1,200 words.",
    "Write a long guide to cleaning a messy CSV file with pandas: dates, missing values, duplicates, types.",
    "Describe the history of the transformer architecture from 2017 to 2025 in about 1,200 words.",
    "Write a 1,000-word comparison of BM25, dense retrieval and hybrid retrieval for RAG systems.",
    "List and explain 25 common Git commands, each with a short example and a pitfall.",
    "Write a long explanation of how GGUF quantization types (Q4_K_M, IQ2_XXS, Q8_0) differ.",
    "Write a 1,200-word design document for a command-line note-taking app in Python.",
    "Explain gradient descent, momentum, RMSProp and Adam in depth, with the update formulas.",
    "Write a detailed walkthrough of setting up a Docker container for a Flask app, with every file.",
]

FILLER = (
    "The following is background material from an internal engineering notebook. "
    "Section {n}: the team measured request latency, memory use and error rates across "
    "several releases, noted which configuration flags changed, and recorded what each "
    "change did to throughput on a single consumer GPU with limited system memory. "
)


def build_prompt(tokens: int) -> str:
    """About `tokens` tokens of filler, then a short question about it."""
    parts, size, n = [], 0, 1
    while size < tokens * CHARS_PER_TOKEN:
        part = FILLER.format(n=n)
        parts.append(part)
        size += len(part)
        n += 1
    return "".join(parts) + "\n\nIn three sentences, say what kind of document this is and what it measured."


def is_looping(text: str, finish_reason: str | None,
               span: int = LOOP_SPAN_WORDS, repeats: int = LOOP_REPEATS) -> bool:
    """True when the reply was cut off at max_tokens, or some `span`-word run appears `repeats`+ times."""
    if finish_reason == "length":
        return True
    words = text.split()
    if len(words) < span * repeats:
        return False
    seen: dict[tuple, list[int]] = {}
    for start in range(len(words) - span + 1):
        key = tuple(words[start:start + span])
        starts = seen.setdefault(key, [])
        if not starts or start - starts[-1] >= span:  # count non-overlapping copies only
            starts.append(start)
            if len(starts) >= repeats:
                return True
    return False


def parse_timings(reply: dict) -> dict:
    """Speed and token counts from llama-server's `timings` block (absent on other servers)."""
    t = reply.get("timings") or {}
    return {"prompt_n": t.get("prompt_n"), "prefill_tps": t.get("prompt_per_second"),
            "predicted_n": t.get("predicted_n"), "decode_tps": t.get("predicted_per_second"),
            "draft_n": t.get("draft_n"), "draft_n_accepted": t.get("draft_n_accepted")}


def disk_read_mb() -> float:
    io = psutil.disk_io_counters()
    return (io.read_bytes / 1024 / 1024) if io else 0.0


class Probe:
    def __init__(self, base_url: str, model: str, out: Path, sampling: dict, max_tokens: int,
                 client: httpx.Client | None = None, interval_s: float = 2.0) -> None:
        self.base = base_url.rstrip("/")
        self.model, self.out, self.sampling, self.max_tokens = model, out, sampling, max_tokens
        self.client = client or httpx.Client(timeout=1800)
        self.interval_s = interval_s
        out.mkdir(parents=True, exist_ok=True)
        self.rows: list[dict] = []

    def chat(self, prompt: str, max_tokens: int) -> dict:
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                # cache_prompt off: otherwise repeats 2 and 3 reuse the slot's KV and "prefill" 4 tokens
                "max_tokens": max_tokens, "stream": False, "cache_prompt": False, **self.sampling}
        reply = self.client.post(f"{self.base}/v1/chat/completions", json=body)
        reply.raise_for_status()
        return reply.json()

    def measure(self, step: str, prompt: str, max_tokens: int, timeline: Timeline) -> dict:
        timeline.label = step
        timeline.reset_low()
        read0, start = disk_read_mb(), time.perf_counter()
        row: dict = {"step": step}
        try:
            reply = self.chat(prompt, max_tokens)
            choice = reply["choices"][0]
            text = choice["message"].get("content") or ""
            row.update(parse_timings(reply), finish_reason=choice.get("finish_reason"),
                       words=len(text.split()), text_tail=text[-300:])
            row["looping"] = is_looping(text, choice.get("finish_reason"))
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as error:
            row["error"] = f"{type(error).__name__}: {error}"
        row["wall_s"] = round(time.perf_counter() - start, 2)
        row["disk_read_mb"] = round(disk_read_mb() - read0, 1)
        timeline.sample()
        row["min_free_ram_mb"] = timeline.low
        gpu = gpu_snapshot() or {}
        row["vram_used_mb"] = gpu.get("vram_used_mb")
        self.rows.append(row)
        with open(self.out / "probe.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        return row

    def cycle(self, n: int, timeline: Timeline) -> dict:
        """Unload everything through llama-swap, then ask again: a cold load must answer."""
        timeline.label = f"cycle-{n}"
        row: dict = {"step": f"cycle-{n}"}
        start = time.perf_counter()
        try:
            self.client.get(f"{self.base}/unload").raise_for_status()
            reply = self.chat("Reply with the single word: ready", 16)
            message = reply["choices"][0]["message"]
            # a thinking model can spend all 16 tokens reasoning; any reply text shows the load answered
            row["ok"] = bool(message.get("content") or message.get("reasoning_content"))
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as error:
            row["ok"], row["error"] = False, f"{type(error).__name__}: {error}"
        row["load_and_reply_s"] = round(time.perf_counter() - start, 2)
        self.rows.append(row)
        with open(self.out / "probe.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        return row

    def run(self, label: str, repeats: int = 3, loops: int = len(LOOP_PROMPTS), cycles: int = CYCLES,
            sizes: dict[str, int] = PROMPT_SIZES) -> dict:
        with Timeline(self.out / "ram.csv", interval_s=self.interval_s) as timeline:
            for name, tokens in sizes.items():
                prompt = build_prompt(tokens)
                for rep in range(1, repeats + 1):
                    self.measure(f"speed-{name}-{rep}", prompt, 256, timeline)
            for i, prompt in enumerate(LOOP_PROMPTS[:loops], start=1):
                self.measure(f"loop-{i}", prompt, self.max_tokens, timeline)
            for n in range(1, cycles + 1):
                self.cycle(n, timeline)
            lowest = timeline.lowest
        summary = summarize(self.rows, label, lowest[0] if lowest else None)
        (self.out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary


def _median(values: list) -> float | None:
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def summarize(rows: list[dict], label: str, lowest_free_mb: int | None) -> dict:
    speed: dict = {}
    for name in PROMPT_SIZES:
        mine = [r for r in rows if r["step"].startswith(f"speed-{name}-")]
        speed[name] = {"prefill_tps": _median([r.get("prefill_tps") for r in mine]),
                       "decode_tps": _median([r.get("decode_tps") for r in mine]),
                       "prompt_n": _median([r.get("prompt_n") for r in mine]),
                       "disk_read_mb": _median([r.get("disk_read_mb") for r in mine]),
                       "errors": sum(1 for r in mine if "error" in r)}
    loop_rows = [r for r in rows if r["step"].startswith("loop-")]
    cycle_rows = [r for r in rows if r["step"].startswith("cycle-")]
    vram = [r.get("vram_used_mb") for r in rows if r.get("vram_used_mb") is not None]
    return {
        "label": label,
        "min_free_ram_mb": lowest_free_mb,
        "peak_vram_used_mb": max(vram) if vram else None,
        "speed": speed,
        "loop_prompts": len(loop_rows),
        "looping_prompts": sum(1 for r in loop_rows if r.get("looping") or "error" in r),
        "cycles": len(cycle_rows),
        "cycles_ok": sum(1 for r in cycle_rows if r.get("ok")),
        "errors": sum(1 for r in rows if "error" in r),
    }


def pass_line(summary: dict, tools_score: float | None) -> dict:
    """The five pre-registered items. An item that was not measured fails."""
    s16 = summary.get("speed", {}).get("16k", {})
    free = summary.get("min_free_ram_mb")
    decode, prefill = s16.get("decode_tps"), s16.get("prefill_tps")
    items = {
        "1_free_ram": free is not None and free >= MIN_FREE_RAM_MB,
        "2_speed_16k": (decode is not None and prefill is not None and s16.get("errors", 1) == 0
                        and decode >= MIN_DECODE_TPS_16K and prefill >= MIN_PREFILL_TPS_16K),
        "3_tools": tools_score is not None and tools_score >= MIN_TOOLS_SCORE,
        "4_loops": (summary.get("loop_prompts") == len(LOOP_PROMPTS)
                    and summary.get("looping_prompts", 99) <= MAX_LOOPING_PROMPTS),
        "5_cycles": summary.get("cycles") == CYCLES and summary.get("cycles_ok") == CYCLES,
    }
    return {"label": summary.get("label"), "items": items, "passes": all(items.values()),
            "measured": {"min_free_ram_mb": free, "decode_tps_16k": decode, "prefill_tps_16k": prefill,
                         "tools_score": tools_score, "looping_prompts": summary.get("looping_prompts"),
                         "cycles_ok": summary.get("cycles_ok")}}


def tools_score_from(bench_summary: Path) -> float | None:
    data = json.loads(bench_summary.read_text(encoding="utf-8"))
    tools = data.get("tools") or {}
    return None if tools.get("skipped") else tools.get("score")


def decide(folder: Path, tools: dict[str, Path]) -> dict:
    results = []
    for path in sorted(folder.rglob("summary.json")):
        summary = json.loads(path.read_text(encoding="utf-8"))
        if "speed" not in summary or "label" not in summary:
            continue  # a bench summary, not a probe summary
        label = summary["label"]
        score = tools_score_from(tools[label]) if label in tools else None
        results.append(pass_line(summary, score))
    decision = {"pass_line": {"min_free_ram_mb": MIN_FREE_RAM_MB, "min_decode_tps_16k": MIN_DECODE_TPS_16K,
                              "min_prefill_tps_16k": MIN_PREFILL_TPS_16K, "min_tools_score": MIN_TOOLS_SCORE,
                              "max_looping_prompts": MAX_LOOPING_PROMPTS, "cycles": CYCLES},
                "configurations": results,
                "h1_met": any(r["passes"] for r in results)}
    (folder / "decision.json").write_text(json.dumps(decision, indent=2), encoding="utf-8")
    return decision


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="probe the configuration llama-swap serves now")
    run.add_argument("--model", required=True, help="llama-swap model id")
    run.add_argument("--label", required=True, help="configuration name, e.g. A, B, A-mtp")
    run.add_argument("--out", required=True, type=Path)
    run.add_argument("--base-url", default="http://127.0.0.1:1234")
    run.add_argument("--max-tokens", type=int, default=4000, help="for the loop prompts")
    run.add_argument("--sampling", default='{"temperature": 1.0, "top_p": 0.95, "top_k": 20, '
                                           '"min_p": 0.01, "presence_penalty": 1.5}',
                     help="JSON merged into each request (default: Unsloth's small-quant settings)")
    run.add_argument("--repeats", type=int, default=3)
    dec = sub.add_parser("decide", help="apply the pass line to every probe summary under a folder")
    dec.add_argument("folder", type=Path)
    dec.add_argument("--tools", action="append", default=[], metavar="LABEL=SUMMARY_JSON",
                     help="bench summary.json holding the tools score for a configuration")
    args = parser.parse_args(argv)

    if args.command == "run":
        probe = Probe(args.base_url, args.model, args.out, json.loads(args.sampling), args.max_tokens)
        print(json.dumps(probe.run(args.label, repeats=args.repeats), indent=2))
        return 0
    tools = {}
    for item in args.tools:
        label, _, path = item.partition("=")
        tools[label] = Path(path)
    decision = decide(args.folder, tools)
    print(json.dumps(decision, indent=2))
    return 0 if decision["h1_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
