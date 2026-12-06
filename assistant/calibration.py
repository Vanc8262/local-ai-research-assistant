"""The referee's calibration set: pairs of (report sentence, cited source) that a person labels,
and the check that the referee agrees with those labels often enough to be trusted.

`sample_pairs` draws pairs from finished dev-split evals. The pipeline's own verifier already
sorted each claim (supported, partial or unsupported, or removed by repair), and the sample takes
about a third from each so hard cases are in. Claude labels the set; `spot_check` hands Van a blind
subset to label himself, and `agreement` counts the disagreements. `judge_pairs` then runs the
referee over every pair and `recall` / `meets` compare it with the labels. Labels use the
referee's own words: supported, not_supported, unclear.

Nothing here writes to a run folder, and the test split is refused when sampling, so a
calibration set cannot leak the questions a candidate is scored on.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
from pathlib import Path

from .bench_spec import BenchSpec
from .referee import LABELS, judge, statements, stored_source_text
from .stats import wilson

PAIR_FIELDS = ("pair_id", "question", "question_text", "mode", "run_id", "statement", "index", "stratum",
               "source_title", "source_url", "label", "labeller", "note")
STRATA = ("supported", "doubtful", "removed")


def _load(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _sources(run_dir: Path) -> dict[str, dict]:
    path = run_dir / "sources.json"
    if not path.exists():
        return {}
    return {str(s.get("index") or n): s for n, s in enumerate(_load(path), start=1)}


def _report_question(run_dir: Path) -> str:
    """The question a run answered: its report's "# <question>" title line ("" when there is none)."""
    report = Path(run_dir) / "report.md"
    if not report.is_file():
        return ""
    first = report.read_text(encoding="utf-8").split("\n", 1)[0]
    return first[2:].strip() if first.startswith("# ") else ""


QUESTION_FILES = ("research_questions.toml", "heldout_questions.toml")


def question_definitions(evals_dir: Path | None = None) -> dict[str, str]:
    """question id -> question text from the repo's question sets (the source of truth for a pair's question)."""
    import tomllib
    folder = Path(evals_dir) if evals_dir else Path(__file__).resolve().parent.parent / "evals"
    found: dict[str, str] = {}
    for name in QUESTION_FILES:
        path = folder / name
        if path.is_file():
            with path.open("rb") as handle:
                found.update({q["id"]: q["text"] for q in tomllib.load(handle).get("question", []) if "id" in q})
    return found


def _run_pairs(eval_row: dict, run_dir: Path) -> list[dict]:
    """Every cited (statement, source) pair of one run, with the pipeline's verdict as stratum."""
    report = run_dir / "report.md"
    if not report.exists():
        return []
    sources = _sources(run_dir)
    verdicts = {}
    if (run_dir / "verification.json").exists():
        verdicts = {c["text"]: c.get("verdict", "") for c in _load(run_dir / "verification.json")["claims"]}
    found = [(st, {"supported": "supported", "partial": "doubtful", "unsupported": "doubtful"}.get(
        verdicts.get(st.text, ""), "other")) for st in statements(report.read_text(encoding="utf-8"))]
    repair = run_dir / "repair.json"
    if repair.exists():
        removed = [c["before"] for c in _load(repair)["changes"] if c["action"] == "removed"]
        original = run_dir / "report.original.md"   # the final report no longer holds these sentences
        if original.exists():
            have = {st.text for st, _ in found}
            found += [(st, "removed") for st in statements(original.read_text(encoding="utf-8"))
                      if st.text not in have and any(st.text in before or st.raw.strip() in before for before in removed)]
    out = []
    for st, stratum in found:
        for index in st.citations:
            source = sources.get(index, {})
            out.append({"question": eval_row["question"], "question_text": _report_question(run_dir),
                        "mode": eval_row.get("mode", ""),
                        "run_id": eval_row["run_id"], "statement": st.text, "index": index, "stratum": stratum,
                        "source_title": source.get("title", ""),
                        "source_url": source.get("link") or source.get("url", ""),
                        "label": "", "labeller": "", "note": ""})
    return out


def _write(path: Path, rows: list[dict], fields=PAIR_FIELDS) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _read(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:   # a hand-typed " Supported" is still a label
        if row.get("label") is not None:
            row["label"] = row["label"].strip().lower()
    return rows


def sample_pairs(eval_dirs: list[Path], out: Path, dev_ids: set[str], n: int = 150, seed: int = 20261115,
                 runs_dir: Path | None = None) -> list[dict]:
    """About n/3 pairs from each stratum, topped up from what remains, drawn with a fixed seed."""
    pool, seen = [], set()
    for eval_dir in map(Path, eval_dirs):
        base = Path(runs_dir) if runs_dir else eval_dir.parent
        rows = _read(eval_dir / "summary.csv")
        outside = sorted({r["question"] for r in rows} - set(dev_ids))
        if outside:
            raise ValueError(f"{eval_dir.name} holds questions that are not dev questions: {', '.join(outside)}")
        for row in rows:
            if row.get("outcome") != "ok":
                continue
            for pair in _run_pairs(row, base / row["run_id"]):
                key = (pair["run_id"], pair["statement"], pair["index"])
                if key not in seen:
                    seen.add(key)
                    pool.append(pair)
    rng = random.Random(seed)
    picked = []
    share = n // len(STRATA)
    for stratum in STRATA:
        members = [p for p in pool if p["stratum"] == stratum]
        picked += rng.sample(members, min(share, len(members)))
    chosen = {id(p) for p in picked}
    rest = [p for p in pool if id(p) not in chosen]
    picked += rng.sample(rest, min(n - len(picked), len(rest)))
    rng.shuffle(picked)
    for i, row in enumerate(picked, start=1):
        row["pair_id"] = f"p{i:03d}"
    _write(out, picked)
    return picked


def spot_check(labelled: Path, out: Path, n: int = 25, seed: int = 20261116) -> list[dict]:
    """A random n of the labelled pairs with label and labeller blanked, for Van to label blind."""
    rows = [r for r in _read(labelled) if r.get("label")]
    picked = random.Random(seed).sample(rows, min(n, len(rows)))
    for row in picked:
        row["label"], row["labeller"] = "", ""
    _write(out, picked)
    return picked


def judge_pairs(labelled: Path, runs_dir: Path, gateway, tier: str, pin=None,
                questions: dict[str, str] | None = None) -> list[dict]:
    """Add referee_verdict (and referee_error, referee_failed) to every pair labelled supported or not_supported,
    reading only the stored sources of its run folder. Blank and unclear labels never reach recall,
    so they are not judged. The question goes to the referee from question_text, or when that is blank
    (a v1 split file has no such column) from the question definitions by id (`questions`, default the repo's
    evals/), and only as a last resort from the run report's title; each row records which in question_source.
    When pin.checker_context is set, a pair with no question text at all raises ValueError before any model call. A label outside LABELS raises ValueError naming the pair_ids."""
    every = _read(labelled)
    bad = [r["pair_id"] for r in every if r["label"] and r["label"] not in LABELS]
    if bad:
        raise ValueError(f"labels must be one of {LABELS}; pairs {', '.join(bad)} are not")
    rows, cache, asked = [r for r in every if r["label"] in ("supported", "not_supported")], {}, {}
    questions = question_definitions() if questions is None else questions
    for row in rows:
        run_dir = Path(runs_dir) / row["run_id"]
        if run_dir not in asked:
            asked[run_dir] = _report_question(run_dir)
        text = (row.get("question_text") or "").strip()
        if text:
            row["question_source"] = "row"
        elif (questions.get(row.get("question", "")) or "").strip():
            text, row["question_source"] = questions[row["question"]].strip(), "definitions"
        elif asked[run_dir]:
            text, row["question_source"] = asked[run_dir], "report_title"
        else:
            row["question_source"] = ""
        row["_question"] = text
    if pin is not None and getattr(pin, "checker_context", ""):
        blank = [r["pair_id"] for r in rows if not r["_question"]]
        if blank:
            raise ValueError(f"checker context {pin.checker_context} needs the question; no question text for pairs "
                             f"{', '.join(blank)}")
    for row in rows:
        run_dir = Path(runs_dir) / row["run_id"]
        if run_dir not in cache:
            cache[run_dir] = _sources(run_dir)
        source = cache[run_dir].get(row["index"])
        text = stored_source_text(run_dir, row["index"], source) if source is not None else ""
        question = row.pop("_question")
        judgement = judge(row["statement"], row["index"], source, text, gateway, tier, pin, question=question)
        row["referee_verdict"], row["referee_failed"] = judgement.verdict, judgement.referee_failed
        row["referee_p"] = "" if judgement.p_supported is None else judgement.p_supported
        row["referee_missing"] = "; ".join(judgement.missing or [])
        row["referee_reason"] = judgement.reason
        row["quote_unmatched"] = bool(getattr(judgement, "quote_unmatched", False))
        # any failed judgement, transient or final, with what went wrong; recall counts it a miss
        row["referee_error"] = judgement.referee_error or (judgement.reason if judgement.referee_failed else "")
    return rows


def recall(rows: list[dict]) -> dict:
    """How often the referee gives the label's verdict, per label. `unclear` labels are left out."""
    result = {}
    for label in ("supported", "not_supported"):
        mine = [r for r in rows if r.get("label") == label]
        hits = sum(r.get("referee_verdict") == label for r in mine)
        result[label] = (hits, len(mine), wilson(hits, len(mine)))
    result["unclear_labels"] = sum(r.get("label") == "unclear" for r in rows)
    result["referee_errors"] = sum(bool(r.get("referee_error")) for r in rows)   # judgements that failed
    return result


def meets(result: dict, spec: BenchSpec) -> bool:
    """Both recalls at or above the spec's minimums. A label with no pairs cannot pass."""
    for label, minimum in (("supported", spec.referee.min_supported_recall),
                           ("not_supported", spec.referee.min_not_supported_recall)):
        hits, total = result[label][:2]
        if not total or hits / total < minimum:
            return False
    return True


def agreement(claude: Path, van: Path) -> tuple[int, int]:
    """(agreeing, compared) over pair_ids both files label; a pair Van left blank is not compared."""
    mine = {r["pair_id"]: r["label"] for r in _read(claude) if r.get("label") in LABELS}
    theirs = {r["pair_id"]: r["label"] for r in _read(van) if r.get("label") in LABELS}
    common = [k for k in theirs if k in mine]
    return sum(mine[k] == theirs[k] for k in common), len(common)


# ---- dev/holdout split, holdout looks and saved verdicts (referee rework plan, 2026-12-05) ----

SPLIT_SEED = 20261205
MAX_HOLDOUT_LOOKS = 2
VERDICT_FIELDS = PAIR_FIELDS + ("referee_verdict", "referee_p", "referee_missing", "referee_failed",
                                "referee_error", "referee_reason", "quote_unmatched", "question_source", "split", "setup", "setup_hash", "referee_sha256")
SETUP_KEYS = ("tier", "gguf_env", "kind", "checker_format", "threshold", "referee_sha256")
LOOK_FIELDS = ("look", "setup", "setup_hash", "referee_sha256", "holdout_sha256", "commit", "started_utc")


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def split_pairs(labelled: Path, dev_out: Path, holdout_out: Path, extra: Path | None = None,
                seed: int = SPLIT_SEED) -> dict:
    """Split labelled pairs into dev and holdout, stratified by (label, stratum): each cell is
    shuffled with the seed and its first half (rounded down) goes to dev, the rest to holdout.
    Pairs from `extra` (labelled later, for the holdout) all go to the holdout; a pair_id in both
    files is refused. Returns what split.json records: seed, counts per label, and both files' sha256."""
    rows = _read(labelled)
    added = _read(extra) if extra else []
    clash = sorted({r["pair_id"] for r in rows} & {r["pair_id"] for r in added})
    if clash:
        raise ValueError(f"pair ids in both files: {', '.join(clash)}")
    cells: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        cells.setdefault((row.get("label", ""), row.get("stratum", "")), []).append(row)
    rng = random.Random(seed)
    dev, holdout = [], []
    for key in sorted(cells):
        members = sorted(cells[key], key=lambda r: r["pair_id"])
        rng.shuffle(members)
        half = len(members) // 2
        dev += members[:half]
        holdout += members[half:]
    holdout += added
    dev.sort(key=lambda r: r["pair_id"])
    holdout.sort(key=lambda r: r["pair_id"])
    _write(dev_out, dev)
    _write(holdout_out, holdout)

    def counts(part):
        return {label: sum(r.get("label") == label for r in part) for label in LABELS}
    return {"seed": seed, "labelled": str(labelled), "extra": str(extra) if extra else "",
            "dev": {"file": str(dev_out), "sha256": _sha256(dev_out), "pairs": len(dev), **counts(dev)},
            "holdout": {"file": str(holdout_out), "sha256": _sha256(holdout_out), "pairs": len(holdout),
                        **counts(holdout)}}


def read_looks(path: Path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check_look(looks: list[dict], look: int) -> None:
    """ValueError unless `look` is the next holdout look and within MAX_HOLDOUT_LOOKS. One look scores
    every frozen setup at once, so a look number is never reused."""
    done = max((int(r["look"]) for r in looks if str(r.get("look", "")).isdigit()), default=0)
    if done >= MAX_HOLDOUT_LOOKS:
        raise ValueError(f"all {MAX_HOLDOUT_LOOKS} holdout looks are used; the plan allows no more")
    if look != done + 1:
        raise ValueError(f"the next holdout look is {done + 1}, not {look}")


def load_setups(path: Path) -> list[dict]:
    """The frozen setups of results/referee_rework/frozen_setups.toml, each a [setups.<name>] table with
    tier, gguf_env, kind, checker_format, threshold and referee_sha256 (and optionally checker_context,
    default ""), as {"name", "tier", "pin",
    "referee_sha256"}. The pin is the spec's referee table with these values put in by the caller."""
    import tomllib
    from .bench_spec import RefereePin
    with Path(path).open("rb") as handle:
        tables = tomllib.load(handle).get("setups") or {}
    if not tables:
        raise ValueError(f"{path} names no [setups.<name>] table")
    out = []
    for name, table in tables.items():
        absent = [k for k in SETUP_KEYS if k not in table]
        if absent:
            raise ValueError(f"{path}: setup {name} lacks {', '.join(absent)}")
        if not str(table["referee_sha256"]).strip():
            raise ValueError(f"{path}: setup {name} needs the referee file's sha256")
        pin = RefereePin(tier=table["tier"], gguf_env=table["gguf_env"], sha256="", prompt_version=0,
                         min_supported_recall=0, min_not_supported_recall=0, kind=table["kind"],
                         checker_format=table["checker_format"], threshold=table["threshold"],
                         checker_context=table.get("checker_context", ""))
        out.append({"name": name, "tier": table["tier"], "pin": pin, "referee_sha256": table["referee_sha256"]})
    return out


def record_look(path: Path, row: dict) -> None:
    path = Path(path)
    new = not path.is_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LOOK_FIELDS, extrasaction="ignore")
        if new:
            writer.writeheader()
        writer.writerow(row)


def write_verdicts(path: Path, rows: list[dict]) -> None:
    """Every judged pair with its verdict, P(supported) and missing details, so a new threshold can
    be tried on dev without judging again."""
    _write(path, rows, fields=VERDICT_FIELDS)


def recall_at(rows: list[dict], threshold: float) -> dict:
    """recall() as it would be at another checker threshold, from saved referee_p and referee_missing
    (dev tuning only). A pair with no probability keeps its verdict."""
    again = []
    for row in rows:
        p = row.get("referee_p")
        if p in ("", None):
            again.append(row)
            continue
        ok = float(p) >= threshold and not row.get("referee_missing")
        again.append({**row, "referee_verdict": "supported" if ok else "not_supported"})
    return recall(again)
