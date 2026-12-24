"""A blind labelling sheet of the referee's statements, and errors-through corrected by the labels.

Van labels a weighted sample of statements as supported or not_supported without seeing the
referee's verdict (statements with a number, a date or a quote are drawn three times as often,
since that is where the referee is most likely wrong). Scoring then joins the labels to the
verdicts saved in runs/<run_id>/referee.json and prints the raw errors-through share beside two
corrected ones. Weighted draws are undone by weighting each audited row 1/weight.

A scoring 2 eval is audited in two strata instead (sample_strata, score_strata): every rejected
sentence up to 20, the rest of the 40 at random from the accepted ones. Sheet, passages and key
stay in the eval folder under runs/; the key holds each row's stratum, so it is not for the labeller.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import re
from pathlib import Path

from .evaluate import load_questions
from .manifest import REPO_ROOT
from .referee import ACCEPTED, NOT_CLAIMS, referee_passages, stored_source_text
from .scorecard import BOOTSTRAP_N as DRAWS, SEED as DRAW_SEED, _quantile

FIELDS = ("audit_id", "run_id", "statement", "source", "weight", "label")
LABELS = ("supported", "not_supported")
STRATA_FIELDS = ("audit_id", "run_id", "statement", "source", "label")
STRATA_LABELS = (*LABELS, "unclear")
STRATA_SEED = 20261221
DELIMITERS = (",", ";", "\t")   # Excel writes ";" or tabs in some locales
NUMERIC_WEIGHT = 3
_NUMERIC = re.compile(r'\d|"[^"]+"|\u201c[^\u201d]+\u201d|\b(?:January|February|March|April|May|June|July|'
                      r'August|September|October|November|December)\b')


def _read_csv(path: Path) -> list[dict]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _saved(eval_dir: Path):
    """(run_id, saved referee.json) of the eval's ok runs, in a fixed order."""
    for row in sorted(_read_csv(Path(eval_dir) / "summary.csv"), key=lambda r: r["run_id"]):
        if row.get("outcome") != "ok" or (row.get("mode") or "local") != "local":
            continue   # only the candidate's own rows, as scorecard.eval_rows does
        yield row["run_id"], json.loads(
            (Path(eval_dir).parent / row["run_id"] / "referee.json").read_text(encoding="utf-8"))


def _judged(eval_dir: Path) -> list[tuple[str, dict]]:
    """(run_id, saved statement) for every statement of the eval's ok runs, in a fixed order."""
    return [(run_id, st) for run_id, saved in _saved(eval_dir) for st in saved["statements"]]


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


# --- the two-stratum audit (scoring 2) ---------------------------------------------------------

def sample_strata(eval_dir: Path, n: int = 40, max_rejected: int = 20,
                  seed: int = STRATA_SEED) -> tuple[list[dict], dict]:
    """(shuffled rows without verdicts, key). Rejected sentences (outcome not_supported) up to
    max_rejected, the rest of n from the accepted ones. Labels and gaps are not claims; uncited and
    broken_only are errors without a label; unclear ones are neither rejected nor accepted.
    An n that would leave a non-empty stratum without a row is refused."""
    eval_dir = Path(eval_dir)
    judged = []
    for run_id, saved in _saved(eval_dir):
        summary = saved.get("summary") or {}
        if summary.get("scoring") != 2 or summary.get("complete") is not True:
            raise ValueError(f"run {run_id} is not fully judged under scoring 2; run `assistant referee` on "
                             f"{eval_dir.name} with the v2 spec first")
        judged += [(run_id, st) for st in saved["statements"] if st["outcome"] not in NOT_CLAIMS]
    rejected = [j for j in judged if j[1]["outcome"] == "not_supported"]
    accepted = [j for j in judged if j[1]["outcome"] in ACCEPTED]
    rng = random.Random(seed)
    taken = max(0, min(len(rejected), max_rejected, n))
    others = max(0, min(len(accepted), n - taken))
    if (rejected and not taken) or (accepted and not others):
        raise ValueError(f"n={n} would leave a stratum with no sentences to label; use a larger n")
    drawn = [("rejected", *j) for j in rng.sample(rejected, taken)]
    drawn += [("accepted", *j) for j in rng.sample(accepted, others)]
    rng.shuffle(drawn)   # the order must not tell the strata apart
    rows, sources, strata = [], {}, {}
    for number, (stratum, run_id, st) in enumerate(drawn, start=1):
        audit_id = f"a{number:03d}"
        run_dir = eval_dir.parent / run_id
        found = sources.setdefault(run_id, _sources(run_dir))
        cited = [found[i].get("title") or found[i].get("link") or found[i].get("url") or ""
                 for i in st["citations"] if i in found]
        rows.append({"audit_id": audit_id, "run_id": run_id, "statement": st["text"], "source": "; ".join(cited),
                     "label": "", "_citations": st["citations"], "_query": st.get("judged_text") or st["text"],
                     "_run_dir": str(run_dir), "_question": _question(eval_dir, run_id)})
        strata[audit_id] = {"run_id": run_id, "stratum": stratum, "statement_sha256": _statement_hash(st["text"])}
    count = lambda outcome: sum(st["outcome"] == outcome for _, st in judged)
    key = {"eval_id": eval_dir.name, "seed": seed, "statements": len(judged), "uncited": count("uncited"),
           "broken_only": count("broken_only"), "rejected": len(rejected), "accepted": len(accepted),
           "rows": strata}
    return rows, key


def _question(eval_dir: Path, run_id: str) -> str:
    """The text of the question the run answered, or "" when the eval's question files aren't here."""
    try:
        files = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8"))["bench"]["question_files"]
    except (OSError, KeyError, TypeError, ValueError):
        return ""
    wanted = next((r.get("question") for r in _read_csv(eval_dir / "summary.csv") if r["run_id"] == run_id), "")
    for name in files:
        path = Path(REPO_ROOT) / name
        if path.is_file():
            for question in load_questions(path):
                if question.id == wanted:
                    return question.text
    return ""


def _stored_page(run_dir: Path, index: str) -> str:
    """runs/<run_id>/pages/<index>.txt, or "none" when the run kept no page for the source."""
    if not (run_dir / "pages" / f"{index}.txt").is_file():
        return "none"
    return f"{run_dir.resolve().parent.name}/{run_dir.name}/pages/{index}.txt"


def _cell(text: str) -> str:
    """Excel would read a cell that starts like this as a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def _statement_hash(text: str) -> str:
    """The same for a statement and its sheet cell: line endings, outer spaces and the formula guard aside."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if text.startswith(("'=", "'+", "'-", "'@")):
        text = text[1:]
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_strata(rows: list[dict], key: dict, out_csv: Path) -> Path:
    """The labelling CSV (utf-8 with a byte-order mark, for Excel), <out>_passages.md with every cited
    source's passages for each sentence, and <out>_key.json."""
    out_csv = Path(out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    lines, cache = [], {}
    for row in rows:
        lines += [f"## {row['audit_id']}", ""]
        if row["_question"]:
            lines += [f"Question: {row['_question']}", ""]
        lines += [f"Sentence: {row['statement']}", ""]
        run_dir = Path(row["_run_dir"])
        sources = cache.setdefault(run_dir, _sources(run_dir))
        for index in row["_citations"]:
            if index not in sources:
                lines += [f"### [{index}] no such source", ""]
                continue
            text = stored_source_text(run_dir, index, sources[index])
            lines += [f"### [{index}] {sources[index].get('title', '')}", "",
                      f"URL: {sources[index].get('url') or sources[index].get('link') or 'none'}",
                      f"Stored text: {_stored_page(run_dir, index)}", ""]
            passages = referee_passages(row["_query"], sources[index], text) if text else ["(no stored source text)"]
            lines += [f"> {p.strip()}".replace("\n", "\n> ") + "\n" for p in passages]
    (out_csv.parent / f"{out_csv.stem}_passages.md").write_text("\n".join(lines), encoding="utf-8")
    (out_csv.parent / f"{out_csv.stem}_key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    with out_csv.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=STRATA_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows([{k: _cell(row[k]) for k in STRATA_FIELDS} for row in rows])
    return out_csv


def _labelled_rows(path: Path) -> list[dict]:
    """The labelled sheet's rows, whichever delimiter Excel saved it with."""
    try:
        text = Path(path).read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{Path(path).name} is not UTF-8 (Excel's plain CSV save writes cp1252); "
                         "save it as 'CSV UTF-8' and score again") from None
    needed = [name for name in STRATA_FIELDS if name != "source"]
    for delimiter in DELIMITERS:
        reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
        if set(needed) <= set(reader.fieldnames or ()):
            return list(reader)
    raise ValueError(f"{Path(path).name} has no header row naming {', '.join(needed)}; "
                     "keep the first line as it was written")


def score_strata(labelled_csv: Path, key_json: Path) -> dict:
    """Raw and audit-corrected errors through, with a 95% interval. A partly labelled stratum's bad share
    is drawn from Beta(bad + 0.5, good + 0.5), so it isn't zero wide when all its labels agree; a stratum
    whose every sentence is labelled supported or not_supported is fixed (one unclear label and it is drawn
    too). The interval is stretched to contain the estimate if needed.
    Every row of the key must be labelled; unclear labels are left out of the rates."""
    key = json.loads(Path(key_json).read_text(encoding="utf-8"))
    bad = {"rejected": [], "accepted": []}   # per stratum, whether each labelled row is in truth an error
    seen, unclear = set(), 0
    for row in _labelled_rows(labelled_csv):
        audit_id = (row.get("audit_id") or "").strip()
        drawn = key["rows"].get(audit_id)
        if drawn is None or audit_id in seen or row.get("run_id") != drawn["run_id"]:
            raise ValueError(f"{audit_id or '(no audit_id)'}: not a row of this sample, or there twice; "
                             "do not edit the audit_id and run_id columns")
        seen.add(audit_id)
        if _statement_hash(row.get("statement") or "") != drawn["statement_sha256"]:
            raise ValueError(f"{audit_id}: the statement is not the one sampled; do not edit that column "
                             "(save as 'CSV UTF-8' to keep its characters)")
        label = (row.get("label") or "").strip().lower()
        if label not in STRATA_LABELS:
            raise ValueError(f"{audit_id}: label must be supported, not_supported or unclear, not {label!r}")
        if label == "unclear":
            unclear += 1
        else:
            bad[drawn["stratum"]].append(label == "not_supported")
    missing = sorted(set(key["rows"]) - seen)
    if missing:
        raise ValueError(f"rows missing from the sheet, so unlabelled: {', '.join(missing)}")
    empty = [name for name, found in bad.items() if key[name] and not found]
    if empty or not key["statements"]:
        raise ValueError(f"no supported or not_supported label among the {' or '.join(empty) or 'drawn'} "
                         "sentences, so there is no rate to correct with")

    def corrected(shares: dict) -> float:
        errors = key["uncited"] + key["broken_only"] + sum(key[name] * share for name, share in shares.items())
        return errors / key["statements"]

    shares = {name: sum(found) / len(found) for name, found in bad.items() if found}
    estimate = corrected(shares)
    rng = random.Random(DRAW_SEED)

    def drawn_share(name: str) -> float:
        found = bad[name]
        if len(found) == key[name]:   # every sentence is labelled, none of them unclear
            return shares[name]
        return rng.betavariate(sum(found) + 0.5, len(found) - sum(found) + 0.5)

    draws = sorted(corrected({name: drawn_share(name) for name in shares}) for _ in range(DRAWS))
    return {"eval_id": key["eval_id"],
            "raw": (key["uncited"] + key["broken_only"] + key["rejected"]) / key["statements"],
            "corrected": estimate, "ci_low": min(estimate, _quantile(draws, 0.025)),
            "ci_high": max(estimate, _quantile(draws, 0.975)), "n": len(seen), "unclear": unclear}
