"""Re-score finished evals under matcher v2, per expected fact, and audit single-spelling groups.

Reads files only (no model, no network). The v1 numbers are recomputed too, and each run's recomputed v1
facts_right must equal the one its referee.json holds: that is the check that this tool reads the runs the
way the referee scored them. Nothing here changes a ledger or a stored score.
"""
from __future__ import annotations

import csv
import json
import re
import tomllib
from collections import Counter
from pathlib import Path

from .evaluate import Question, fact_pattern, report_body
from .matcher import NUMBER_WORDS, group_hit, normalize, verb_forms, word_forms

PER_FACT_COLUMNS = ["eval", "candidate", "question", "mode", "run", "group_index", "terms", "referee_v1", "referee_v2",
                    "referee_v2_kind", "referee_v2_term", "referee_v2_snippet", "body_v1", "body_v2", "body_v2_kind",
                    "matcher_version_old", "matcher_version_new", "new_match"]
NOT_COMPARABLE = ("Bench v1 ledger scores are not changed by this tool. Matcher v2 numbers are not comparable with "
                  "v1 numbers under the bench rules (a scoring change is a new bench version).")
_NUMBER_WORD = re.compile(r"(?<!\w)(" + "|".join(NUMBER_WORDS) + r")(?!\w)", re.IGNORECASE)


def question_files(folder: Path) -> list[Path]:
    return sorted(Path(folder).glob("*questions*.toml"))


def load_all_questions(folder: Path) -> dict[str, tuple[Path, Question]]:
    """Every question of every evals/*questions*.toml, by id (the first file that has an id wins)."""
    found: dict[str, tuple[Path, Question]] = {}
    for path in question_files(folder):
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
        for entry in raw.get("question", []):
            found.setdefault(entry["id"], (path, Question(**entry)))
    return found


def _flag(value: bool) -> str:
    return "true" if value else "false"


def _mean(values: list[float]) -> str:
    return f"{sum(values) / len(values):.3f}" if values else "n/a"


def _run_parts(name: str) -> tuple[str, str, str] | None:
    parts = name.rsplit("_", 2)
    return (parts[0], parts[1], parts[2]) if len(parts) == 3 else None


def _candidate(manifest: dict) -> str:
    return (manifest.get("bench") or {}).get("candidate") or manifest.get("default_tier") or ""


def _read_trace(path: Path | None) -> dict[tuple, str]:
    if not path:
        return {}
    with open(path, encoding="utf-8", newline="") as handle:
        return {(r["eval"], r["question"], r["mode"], r["group"]): r["category"] for r in csv.DictReader(handle)}


def rescore(eval_dirs, out: Path, questions_dir: Path = Path("evals"), trace: Path | None = None) -> dict:
    """Write per_fact.csv, new_matches.csv and summary.md under `out`; return the counts."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    questions = {qid: q for qid, (_, q) in load_all_questions(questions_dir).items()}
    categories = _read_trace(trace)
    columns = PER_FACT_COLUMNS + (["trace_category_v1"] if trace else [])
    rows: list[dict] = []
    stats: dict[tuple, dict] = {}   # (eval, mode) -> lists of per-run scores
    skipped: list[str] = []
    agree, disagree = 0, []
    for eval_dir in map(Path, eval_dirs):
        manifest = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8")) if (eval_dir / "manifest.json").is_file() else {}
        candidate = _candidate(manifest)
        for run_dir in sorted(p for p in eval_dir.iterdir() if p.is_dir()):
            parts = _run_parts(run_dir.name)
            if not parts or not (run_dir / "referee.json").is_file() or not (run_dir / "report.md").is_file():
                continue
            qid, mode, run = parts
            question = questions.get(qid)
            if question is None or not question.expect:
                skipped.append(f"{eval_dir.name}/{run_dir.name}")
                continue
            referee = json.loads((run_dir / "referee.json").read_text(encoding="utf-8"))
            supported = [s["raw"] for s in referee.get("statements", []) if s.get("verdict") == "supported"]
            body = report_body((run_dir / "report.md").read_text(encoding="utf-8"))
            bucket = stats.setdefault((eval_dir.name, mode), {"ref1": [], "ref2": [], "body1": [], "body2": [], "kinds": Counter()})
            hits = {"ref1": 0, "ref2": 0, "body1": 0, "body2": 0}
            for index, group in enumerate(question.expect):
                r1, r2 = group_hit(group, supported, 1), group_hit(group, supported, 2)
                b1, b2 = group_hit(group, [body], 1), group_hit(group, [body], 2)
                for key, hit in (("ref1", r1), ("ref2", r2), ("body1", b1), ("body2", b2)):
                    hits[key] += hit is not None
                new = (r2 is not None and r1 is None) or (b2 is not None and b1 is None)
                row = {"eval": eval_dir.name, "candidate": candidate, "question": qid, "mode": mode, "run": run,
                       "group_index": index, "terms": " | ".join(group),
                       "referee_v1": _flag(r1), "referee_v2": _flag(r2),
                       "referee_v2_kind": r2.kind if r2 else "", "referee_v2_term": r2.term if r2 else "",
                       "referee_v2_snippet": r2.snippet if r2 else "",
                       "body_v1": _flag(b1), "body_v2": _flag(b2), "body_v2_kind": b2.kind if b2 else "",
                       "matcher_version_old": 1, "matcher_version_new": 2, "new_match": _flag(new)}
                if trace:
                    row["trace_category_v1"] = categories.get((eval_dir.name, qid, mode, str(index)), "")
                rows.append(row)
                if new:
                    bucket["kinds"][(r2 if r2 and r1 is None else b2).kind] += 1
            total = len(question.expect)
            recomputed = round(hits["ref1"] / total, 3)
            stored = (referee.get("summary") or {}).get("facts_right")
            if stored is not None:
                if stored == recomputed:
                    agree += 1
                else:
                    disagree.append(f"{eval_dir.name}/{run_dir.name}: referee.json {stored}, recomputed {recomputed}")
                for key in hits:
                    bucket[key].append(round(hits[key] / total, 3))
    with open(out / "per_fact.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(rows)
    with open(out / "new_matches.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns + ["van_verdict"])
        writer.writeheader()
        writer.writerows({**r, "van_verdict": ""} for r in rows if r["new_match"] == "true")
    lines = ["# Matcher v2 re-score", "", NOT_COMPARABLE, "",
             "| eval | mode | runs | facts_right v1 (referee) | facts_right v2 (referee) | body v1 | body v2 | new matches by kind |",
             "|---|---|---|---|---|---|---|---|"]
    for (name, mode), b in sorted(stats.items()):
        kinds = ", ".join(f"{k}: {n}" for k, n in sorted(b["kinds"].items())) or "none"
        lines.append(f"| {name} | {mode} | {len(b['ref1'])} | {_mean(b['ref1'])} | {_mean(b['ref2'])} | "
                     f"{_mean(b['body1'])} | {_mean(b['body2'])} | {kinds} |")
    lines += ["", "Means are over the runs with a referee.json whose facts_right is not null.", "",
              f"v1 recompute equals referee.json facts_right: {agree} of {agree + len(disagree)} runs agree."]
    lines += [f"- DISAGREES {d}" for d in disagree]
    lines += ["", f"Runs skipped (question id not in evals/*questions*.toml): {len(skipped)}"]
    lines += [f"- skipped {s}" for s in skipped]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"rows": len(rows), "new": sum(r["new_match"] == "true" for r in rows), "skipped": len(skipped),
            "agree": agree, "disagree": disagree}


def widening_rules(term: str) -> list[str]:
    """Which v2 rules can make `term` match more than v1 does."""
    rules = []
    if normalize(term) != term.lower():
        rules.append("normalized")
    words = normalize(term).split()
    if any(word_forms(w) != {w} for w in words):
        rules.append("plural")
    if any(verb_forms(w) != {w} for w in words):
        rules.append("lemma")
    if any(c.isdigit() for c in term) or _NUMBER_WORD.search(term):
        rules.append("number")
    return rules


def audit(questions_dir: Path = Path("evals")) -> str:
    """A markdown table of every one-spelling expect group, and any v2 leak (a term found in its question)."""
    rows, leaks = [], []
    for path in question_files(questions_dir):
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
        for entry in raw.get("question", []):
            for group in entry.get("expect") or []:
                if len(group) == 1:
                    rows.append((path.name, entry["id"], group[0]))
                for term in group:
                    if group_hit([term], [entry.get("text", "")], 2):
                        leaks.append((path.name, entry["id"], term,
                                      bool(fact_pattern(term).search(entry.get("text", "")))))
    lines = ["# Single-spelling expect groups", "", f"single-spelling groups: {len(rows)}", "",
             "| file | question | term | v2 rules that can widen it | proposed extra spellings |", "|---|---|---|---|---|"]
    lines += [f"| {f} | {q} | {t.replace('|', chr(92) + '|')} | {', '.join(widening_rules(t)) or 'none'} |  |" for f, q, t in rows]
    lines += ["", "## v2 leaks (a term matches its own question text under v2)", ""]
    lines += [f"- {f}: {q}: {t}{' (also v1)' if v1 else ''}" for f, q, t, v1 in leaks] or ["no v2 leaks"]
    return "\n".join(lines) + "\n"
