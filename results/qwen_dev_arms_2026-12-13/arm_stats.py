"""Per-arm stats for the Qwen dev arms: reports, unchecked claims, decider_errors, facts, and
finish_reason "length" counts split by phase (research = before the research step, verify = up to
the first verify step, repair = after it). Usage: arm_stats.py NAME=runs/eval-... [...]"""
import csv, json, sys
from collections import Counter
from pathlib import Path

for arg in sys.argv[1:]:
    name, eval_dir = arg.split("=", 1)
    rows = list(csv.DictReader(open(Path(eval_dir) / "summary.csv", encoding="utf-8")))
    length, calls, reasoning = Counter(), Counter(), []
    for r in rows:
        f = Path("runs") / f"{r['run_id']}.jsonl"
        if not f.is_file():
            continue
        phase = "research"
        for line in open(f, encoding="utf-8"):
            e = json.loads(line)
            k = e.get("kind")
            if k == "research":
                phase = "verify"
            elif k == "verify" and phase == "verify":
                phase = "repair"
            elif k == "model":
                calls[phase] += 1
                for t in ("prompt_tokens", "completion_tokens"):
                    if str(e.get(t)) not in ("None", ""):
                        length[f"{phase}_{t}"] += int(e[t])
                if e.get("finish_reason") == "length":
                    length[phase] += 1
                if e.get("reasoning_chars") not in (None, "None"):
                    reasoning.append(int(e["reasoning_chars"]))
    num = lambda c: sum(float(r[c]) for r in rows if r.get(c) not in ("", None))
    print(f"{name} {eval_dir}")
    for r in rows:
        print(f"  {r['question']}: {r['outcome']}, research {r['research_s']}s verify {r['verify_s']}s "
              f"repair {r['repair_s']}s, claims {r['claims']}, unchecked {r['unchecked']}, "
              f"decider_errors {r['decider_errors']}, facts {r['facts']}")
    print(f"  reports {sum(r['outcome'] == 'ok' for r in rows)}/{len(rows)}, unchecked {num('unchecked'):g}, "
          f"decider_errors {num('decider_errors'):g}")
    print("  length/calls by phase: " + ", ".join(f"{p} {length[p]}/{calls[p]}" for p in ("research", "verify", "repair")))
    print("  tokens prompt/completion by phase: " + ", ".join(
        f"{p} {length[p + '_prompt_tokens']}/{length[p + '_completion_tokens']}" for p in ("research", "verify", "repair")))
    if reasoning:
        print(f"  calls with reasoning {len(reasoning)}, median reasoning chars {sorted(reasoning)[len(reasoning)//2]}")
