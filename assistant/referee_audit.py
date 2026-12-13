"""A blind labelling sheet of the referee's statements, and errors-through corrected by the labels.

Van labels a weighted sample of statements as supported or not_supported without seeing the
referee's verdict (statements with a number, a date or a quote are drawn three times as often,
since that is where the referee is most likely wrong). Scoring then joins the labels to the
verdicts saved in runs/<run_id>/referee.json and prints the raw errors-through share beside two
corrected ones. Weighted draws are undone by weighting each audited row 1/weight.
"""
from __future__ import annotations

import csv
import json
import random
import re
from pathlib import Path

from .referee import referee_passages, stored_source_text

FIELDS = ("audit_id", "run_id", "statement", "source", "weight", "label")
LABELS = ("supported", "not_supported")
NUMERIC_WEIGHT = 3
_NUMERIC = re.compile(r'\d|"[^"]+"|\u201c[^\u201d]+\u201d|\b(?:January|February|March|April|May|June|July|'
                      r'August|September|October|November|December)\b')


def _read_csv(path: Path) -> list[dict]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _judged(eval_dir: Path) -> list[tuple[str, dict]]:
    """(run_id, saved statement) for every statement of the eval's ok runs, in a fixed order."""
    out = []
    for row in sorted(_read_csv(Path(eval_dir) / "summary.csv"), key=lambda r: r["run_id"]):
        if row.get("outcome") != "ok" or (row.get("mode") or "local") != "local":
            continue   # only the candidate's own rows, as scorecard.eval_rows does
        saved = json.loads((Path(eval_dir).parent / row["run_id"] / "referee.json").read_text(encoding="utf-8"))
        out += [(row["run_id"], st) for st in saved["statements"]]
    return out


def _sources(run_dir: Path) -> dict[str, dict]:
    listed = json.loads((run_dir / "sources.json").read_text(encoding="utf-8"))
    return {str(s.get("index") or n): s for n, s in enumerate(listed, start=1)}


def sample(eval_dir: Path, n: int = 30, seed: int = 20261213) -> list[dict]:
    """n statements drawn without replacement, weight 3 for a digit, date or quoted phrase, else 1.
    Rows carry no verdict."""
    eval_dir = Path(eval_dir)
    rng, keyed, sources = random.Random(seed), [], {}
    for run_id, st in _judged(eval_dir):
        weight = NUMERIC_WEIGHT if _NUMERIC.search(st["text"]) else 1
        # Efraimidis-Spirakis: the n largest u**(1/weight) are a weighted draw without replacement
        keyed.append((rng.random() ** (1 / weight), run_id, st, weight))
    rows = []
    for _, run_id, st, weight in sorted(keyed, key=lambda k: -k[0])[:n]:
        found = sources.setdefault(run_id, _sources(eval_dir.parent / run_id))
        cited = [f"[{i}] {found[i].get('title', '')} {found[i].get('link') or found[i].get('url') or ''}".strip()
                 for i in st["citations"] if i in found]
        rows.append({"run_id": run_id, "statement": st["text"], "source": "; ".join(cited),
                     "weight": weight, "label": "", "_citations": st["citations"],
                     "_run_dir": str(eval_dir.parent / run_id)})
    for number, row in enumerate(rows, start=1):
        row["audit_id"] = f"a{number:03d}"
    return rows


def write_sheet(rows: list[dict], out_csv: Path) -> Path:
    """The labelling CSV, plus <out>_passages.md with the passages the referee would read for each statement."""
    out_csv = Path(out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    lines = []
    for row in rows:
        lines += [f"## {row['audit_id']}", "", row["statement"], ""]
        run_dir = Path(row["_run_dir"])
        sources = _sources(run_dir)
        for index in row.get("_citations", []):
            if index not in sources:
                continue
            text = stored_source_text(run_dir, index, sources[index])
            lines += [f"### [{index}] {sources[index].get('title', '')}", ""]
            lines += [f"> {p.strip()}".replace("\n", "\n> ") + "\n" for p in referee_passages(row["statement"], sources[index], text)]
    (out_csv.parent / f"{out_csv.stem}_passages.md").write_text("\n".join(lines), encoding="utf-8")
    return out_csv


def score(labelled_csv: Path, eval_dir: Path) -> dict:
    """Raw errors-through and its two corrections from the labelled rows. None where a rate has no rows
    to stand on; rg_errors_through is None with rg_clipped True when sensitivity + specificity <= 1."""
    verdicts = {(run_id, st["text"]): st["verdict"] for run_id, st in _judged(eval_dir)}
    audited = []
    for row in _read_csv(labelled_csv):
        label = (row.get("label") or "").strip()
        if not label:
            continue
        if label not in LABELS:
            raise ValueError(f"{row['audit_id']}: label must be supported or not_supported, not {label!r}")
        verdict = verdicts.get((row["run_id"], row["statement"]))
        if verdict is None:
            raise ValueError(f"{row['audit_id']}: its run_id and statement are not in {Path(eval_dir).name}; "
                             "do not edit those columns")
        try:
            weight = float(row["weight"])
        except ValueError:
            weight = 0.0
        if not weight > 0:   # also catches nan
            raise ValueError(f"{row['audit_id']}: weight must be a positive number, not {row['weight']!r}")
        audited.append((label == "not_supported", verdict == "not_supported", verdict == "supported", 1 / weight,
                        verdict == "unclear"))
    if not audited:
        raise ValueError(f"{Path(labelled_csv).name} has no labelled rows; fill the label column first")
    raw = sum(v == "not_supported" for v in verdicts.values()) / len(verdicts)

    def rate(hit, among):
        rows = [a for a in audited if among(a)]
        total = sum(a[3] for a in rows)
        return sum(a[3] for a in rows if hit(a)) / total if total else None

    sens = rate(lambda a: a[1], lambda a: a[0])
    spec = rate(lambda a: a[2], lambda a: not a[0])
    result = {"n": len(audited), "unclear": sum(a[4] for a in audited), "sensitivity": sens, "specificity": spec, "raw_errors_through": raw,
              "rg_errors_through": None, "rg_clipped": False, "ppi_errors_through": None}
    if sens is not None and spec is not None:
        if sens + spec - 1 <= 0:
            result["rg_clipped"] = True
        else:
            rg = (raw + spec - 1) / (sens + spec - 1)
            result["rg_errors_through"], result["rg_clipped"] = min(1.0, max(0.0, rg)), not 0 <= rg <= 1
    result["ppi_errors_through"] = raw + sum(a[3] * (a[0] - a[1]) for a in audited) / sum(a[3] for a in audited)
    return result


def score_table(result: dict) -> str:
    def pct(x):
        return "n/a" if x is None else f"{x:.1%}"
    rg = pct(result["rg_errors_through"]) + (" (undefined: sensitivity + specificity <= 1)"
                                             if result["rg_errors_through"] is None and result["rg_clipped"]
                                             else " (clipped to 0-100%)" if result["rg_clipped"] else "")
    return "\n".join([
        f"Audited statements: {result['n']}",
        f"Referee sensitivity (not_supported found among human not_supported): {pct(result['sensitivity'])}",
        f"Referee specificity (supported kept among human supported): {pct(result['specificity'])}",
        f"Errors through, raw: {pct(result['raw_errors_through'])}",
        f"Errors through, Rogan-Gladen corrected: {rg}",
        f"Errors through, PPI corrected: {pct(result['ppi_errors_through'])}",
        *([f"{result['unclear']} audited statements have an unclear referee verdict; they count against "
           "specificity when the human says supported."] if result["unclear"] else []),
        "Corrected numbers rest on a small hand-labelled sample and are estimates, not proof that every "
        "sentence is true; facts right stays raw in bench v1."])
