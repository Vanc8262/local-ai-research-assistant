"""Build the blind bench-prevalence gold sheet (2026-12-21).

Every (statement, source) pair the pinned MiniCheck referee judged not_supported in the local-mode
final reports of three bench v1 evals, plus a seeded random sample of pairs it judged supported, to
reach N pairs. Writes a blind passages sheet, a blank labels CSV and a separate key CSV (the
referee's verdicts) that Van should not open until labelling is done.

Usage: python build_gold_sheet.py <repo checkout> <evals root> <out dir> [runs dir]
  evals root: folder holding the eval-* folders (results/retest_diagnosis_raw on branch
  claude/project-thread-lgyybh, or results/ on the PC). runs dir (optional, on the PC): runs/,
  for the full pages/<index>.txt; without it the passages come from the copy's sources.json,
  whose full_content was cut to 4,000 characters.
"""
import csv, json, random, sys
from pathlib import Path

repo, evals_root, out_dir = (Path(a) for a in sys.argv[1:4])
runs_dir = Path(sys.argv[4]) if len(sys.argv) > 4 else None
sys.path.insert(0, str(repo))
from assistant.referee import referee_passages, stored_source_text  # noqa: E402
from assistant.calibration import strip_emphasis, sentence_key, RULE_TEXT  # noqa: E402

EVALS = {"eval-20261212-223816-5d9520": "gemma-e4b round 1",
         "eval-20261213-162847-f7a825": "gemma-e4b retest",
         "eval-20261213-204818-4d7bb5": "qwen-9b retest"}
N, SEED, PREFIX = 150, 20261221, "g"

pairs, seen = [], set()
for ev, label in EVALS.items():
    for run in sorted((evals_root / ev).glob("*_local_*")):
        ref = json.loads((run / "referee.json").read_text(encoding="utf-8"))
        run_id = (run / "run_id.txt").read_text(encoding="utf-8").strip()
        question = run.name.rsplit("_local_", 1)[0]
        title = (run / "report.md").read_text(encoding="utf-8").split("\n", 1)[0]
        qtext = title[2:].strip() if title.startswith("# ") else ""
        for j in ref["judgements"]:
            if j.get("referee_failed"):
                continue
            key = (sentence_key(j["statement"]), j["index"])
            if key in seen:
                continue
            seen.add(key)
            pairs.append({"eval": ev, "candidate": label, "run_folder": run.name, "run_id": run_id,
                          "question": question, "question_text": qtext, "statement": j["statement"],
                          "index": str(j["index"]), "verdict": j["verdict"],
                          "p_supported": j.get("p_supported", ""), "reason": j.get("reason", "")})

flagged = [p for p in pairs if p["verdict"] == "not_supported"]
passed = [p for p in pairs if p["verdict"] == "supported"]
rng = random.Random(SEED)
picked = flagged + rng.sample(passed, N - len(flagged))
rng.shuffle(picked)
for n, p in enumerate(picked, 1):
    p["pair_id"] = f"{PREFIX}{n:03d}"

HEADER = f"""# Referee gold set at bench prevalence: blind labelling sheet

{len(picked)} (sentence, source) pairs from the local-mode final reports of bench v1 (Gemma E4B round 1,
Gemma E4B retest, Qwen3.5 9B retest), drawn with seed {SEED}, in shuffled order. Nothing here shows the
referee's verdict or anyone's label. Give each pair one label: `supported` or `not_supported` (`unclear`
only when you truly can't tell). Label in any number of sittings, either by filling the `label` and `note`
columns of `gold_bench_labels_van.csv` or by replying in the project thread with one line per pair, such
as `g001 supported` (add a short note after it if you like).

Do not open `gold_bench_key.csv` (it holds the referee's verdicts and how each pair was drawn) or the run
folders' verification.json, repair.json or referee.json until you're done.

""" + RULE_TEXT

lines = [HEADER]
cut_rows = 0
for p in picked:
    run = evals_root / p["eval"] / p["run_folder"]
    sources = {str(s.get("index") or n): s for n, s in
               enumerate(json.loads((run / "sources.json").read_text(encoding="utf-8")), start=1)}
    source = sources.get(p["index"], {})
    run_dir = (runs_dir / p["run_id"]) if runs_dir else run
    text = stored_source_text(run_dir, p["index"], source) if source else ""
    passages = referee_passages(p["statement"], source, text) if text else []
    page_bytes = 0
    idx = run / "pages_index.csv"
    if idx.exists():
        for row in csv.DictReader(idx.open(encoding="utf-8")):
            if row["index"] == p["index"]:
                page_bytes = int(row["bytes"])
    cut = runs_dir is None and page_bytes > len(text.encode("utf-8"))
    cut_rows += cut
    sentence = strip_emphasis(p["statement"]).replace("**", "")
    lines += ["", f"## {p['pair_id']}: source [{p['index']}] {source.get('title', '')}", "",
              f"URL: {source.get('link') or source.get('url', '')}", "",
              f"Question ({p['question']}): {p['question_text']}", "", f"Sentence: {sentence}", ""]
    if not passages:
        lines += [f"> (no stored source text for source {p['index']})", ""]
    for passage in passages:
        body = strip_emphasis(passage).replace("**", "").strip()
        lines += ["\n".join("> " + l for l in body.splitlines()), ""]
    if cut:
        lines += [f"(Source text shortened in the copy used for this sheet. If the passages don't settle it, "
                  f"the full page ({page_bytes:,} bytes) is `runs/{p['run_id']}/pages/{p['index']}.txt` on the desktop.)", ""]
    lines += ["Label: ", "", "Note: ", ""]

out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "gold_bench_sheet (150 pairs).md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
with (out_dir / "gold_bench_labels_van.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["pair_id", "label", "note"])
    for p in picked: w.writerow([p["pair_id"], "", ""])
keyf = ["pair_id", "stratum", "verdict", "p_supported", "reason", "candidate", "eval", "run_folder", "run_id",
        "question", "index", "statement"]
with (out_dir / "gold_bench_key.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=keyf, extrasaction="ignore"); w.writeheader()
    for p in sorted(picked, key=lambda x: x["pair_id"]):
        w.writerow({**p, "stratum": "flagged_all" if p["verdict"] == "not_supported" else "passed_random"})
from collections import Counter
print("pool", len(pairs), "flagged", len(flagged), "passed", len(passed))
print("picked by candidate x stratum", Counter((p["candidate"], p["verdict"]) for p in picked))
print("rows with shortened source text", cut_rows)
