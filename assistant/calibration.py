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
import re
import time
from pathlib import Path

from .bench_spec import BenchSpec
from .detail_check import clean_sentence
from .referee import LABELS, REMARK_REASON, judge, referee_passages, statements, stored_source_text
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
    """The CSV's rows. utf-8-sig: a file saved on Windows with a byte-order mark reads the same."""
    with Path(path).open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:   # a hand-typed " Supported" is still a label
        if row.get("label") is not None:
            row["label"] = row["label"].strip().lower()
    return rows


def _draw(eval_dirs: list[Path], dev_ids: set[str], n: int, seed: int, runs_dir: Path | None,
          exclude: set[str] | None = None, distinct: bool = False,
          shares: dict[str, float] | None = None) -> list[dict]:
    """About n/3 pairs from each stratum, topped up from what remains, drawn with a fixed seed.
    `exclude` drops every pair whose sentence_key is in it; `distinct` first keeps one pair per
    sentence_key, the first in a seeded shuffle of the pool (same rng, so the draw stays seeded).
    `shares` (stratum -> fraction of n) replaces the equal thirds, and the top-up then takes the
    strata in the order given, so the first ones are preferred; a share is cut so the draw never
    passes n (the rounded shares can add up to n + 1)."""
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
    if exclude:
        pool = [p for p in pool if sentence_key(p["statement"]) not in exclude]
    rng = random.Random(seed)
    if distinct:
        order = list(pool)
        rng.shuffle(order)
        first: dict[str, dict] = {}
        for pair in order:
            first.setdefault(sentence_key(pair["statement"]), pair)
        kept = {id(p) for p in first.values()}
        pool = [p for p in pool if id(p) in kept]
    picked = []
    for stratum in (shares or STRATA):
        share = min(round(n * shares[stratum]), n - len(picked)) if shares else n // len(STRATA)
        members = [p for p in pool if p["stratum"] == stratum]
        picked += rng.sample(members, min(share, len(members)))
    chosen = {id(p) for p in picked}
    rest = [p for p in pool if id(p) not in chosen]
    if shares:   # top up in the preferred order, then whatever stratum is left (e.g. "other")
        for stratum in (*shares, None):
            members = [p for p in rest if stratum is None or p["stratum"] == stratum]
            take = rng.sample(members, min(n - len(picked), len(members)))
            picked += take
            taken = {id(p) for p in take}
            rest = [p for p in rest if id(p) not in taken]
    else:
        picked += rng.sample(rest, min(n - len(picked), len(rest)))
    rng.shuffle(picked)
    return picked


def sample_pairs(eval_dirs: list[Path], out: Path, dev_ids: set[str], n: int = 150, seed: int = 20261115,
                 runs_dir: Path | None = None) -> list[dict]:
    """About n/3 pairs from each stratum, topped up from what remains, drawn with a fixed seed."""
    picked = _draw(eval_dirs, dev_ids, n, seed, runs_dir)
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


def judge_pairs(labelled: Path | list[Path], runs_dir: Path, gateway, tier: str, pin=None,
                questions: dict[str, str] | None = None, judge_unclear: bool = False) -> list[dict]:
    """Add referee_verdict (and referee_error, referee_failed) to every pair labelled supported or not_supported,
    reading only the stored sources of its run folder. Blank and unclear labels never reach recall,
    so they are not judged. The question goes to the referee from question_text, or when that is blank
    (a v1 split file has no such column) from the question definitions by id (`questions`, default the repo's
    evals/), and only as a last resort from the run report's title; each row records which in question_source.
    When pin.checker_context is set, a pair with no question text at all raises ValueError before any model call. A label outside LABELS raises ValueError naming the pair_ids.
    `labelled` may be a list of CSVs, read as one set in order (round v2 dev: both v1 files). Each row
    records referee_seconds, the time its judgement took. `judge_unclear` (round v3 looks) judges the
    pairs labelled unclear too, so referee_failed counts every pair the look sent to the referee."""
    every = [r for path in (labelled if isinstance(labelled, (list, tuple)) else [labelled]) for r in _read(path)]
    bad = [r["pair_id"] for r in every if r["label"] and r["label"] not in LABELS]
    if bad:
        raise ValueError(f"labels must be one of {LABELS}; pairs {', '.join(bad)} are not")
    judged = LABELS if judge_unclear else ("supported", "not_supported")
    rows, cache, asked = [r for r in every if r["label"] in judged], {}, {}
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
        started = time.perf_counter()
        judgement = judge(row["statement"], row["index"], source, text, gateway, tier, pin, question=question)
        row["referee_seconds"] = round(time.perf_counter() - started, 3)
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


def agreement_pairs(claude: Path, van: Path) -> list[tuple[str, str]]:
    """(Claude's label, Van's label) for each pair_id both files label, in Van's order; a pair Van
    left blank is not compared."""
    mine = {r["pair_id"]: r["label"] for r in _read(claude) if r.get("label") in LABELS}
    theirs = {r["pair_id"]: r["label"] for r in _read(van) if r.get("label") in LABELS}
    return [(mine[k], theirs[k]) for k in theirs if k in mine]


def agreement(claude: Path, van: Path) -> tuple[int, int]:
    """(agreeing, compared) over pair_ids both files label; a pair Van left blank is not compared."""
    pairs = agreement_pairs(claude, van)
    return sum(a == b for a, b in pairs), len(pairs)


def cohen_kappa(pairs, categories=LABELS) -> float | None:
    """Cohen's kappa of two raters over `categories` (default supported, not_supported, unclear):
    (observed - chance agreement) / (1 - chance). None with no pairs, or when chance agreement is 1
    (both raters gave one and the same category every time), where kappa is undefined."""
    pairs = list(pairs)
    if not pairs:
        return None
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    chance = sum(sum(a == c for a, _ in pairs) * sum(b == c for _, b in pairs) for c in categories) / n / n
    return None if chance >= 1 else (observed - chance) / (1 - chance)


def _true(value) -> bool:
    """A flag from judge_pairs (bool) or from a saved verdicts CSV ("True")."""
    return value is True or str(value).strip().lower() in ("true", "1", "yes")


def run_metrics(rows: list[dict]) -> dict:
    """What a v2 run report gives beyond the recalls, over the judged pairs (labels supported or
    not_supported; judge_pairs does not judge unclear labels): the label x verdict confusion matrix
    over LABELS (a verdict outside LABELS counts as unclear), Cohen's kappa of labels vs verdicts over
    the same three categories, balanced accuracy (the mean of the two recalls; None if a label has no
    pairs), minutes per 100 judged pairs from the summed referee_seconds of the pairs that carry it,
    remark-rule pairs left out (None if none do), and counts of referee_failed, quote_unmatched and verdicts from the remark rule
    (reason REMARK_REASON), the last also among pairs labelled not_supported."""
    judged = [r for r in rows if r.get("label") in ("supported", "not_supported")]
    confusion = {label: {verdict: 0 for verdict in LABELS} for label in LABELS}
    pairs = []
    for row in judged:
        verdict = row.get("referee_verdict") if row.get("referee_verdict") in LABELS else "unclear"
        confusion[row["label"]][verdict] += 1
        pairs.append((row["label"], verdict))
    result = recall(judged)
    rates = [result[label][0] / result[label][1] for label in ("supported", "not_supported") if result[label][1]]
    remark = [r for r in judged if r.get("referee_reason") == REMARK_REASON]
    seconds = [float(r["referee_seconds"]) for r in judged   # remark-rule pairs take ~0 s: left out
               if r.get("referee_reason") != REMARK_REASON and str(r.get("referee_seconds", "")).strip() != ""]
    return {"pairs": len(judged), "confusion": confusion, "kappa": cohen_kappa(pairs),
            "balanced_accuracy": sum(rates) / 2 if len(rates) == 2 else None,
            "minutes_per_100": sum(seconds) / 60 / len(seconds) * 100 if seconds else None,
            "referee_failed": sum(_true(r.get("referee_failed")) for r in judged),
            "quote_unmatched": sum(_true(r.get("quote_unmatched")) for r in judged),
            "remark": len(remark), "remark_not_supported": sum(r["label"] == "not_supported" for r in remark)}


# ---- dev/holdout split, holdout looks and saved verdicts (referee rework plan, 2026-12-05) ----

SPLIT_SEED = 20261205
MAX_HOLDOUT_LOOKS = 2
VERDICT_FIELDS = PAIR_FIELDS + ("referee_verdict", "referee_p", "referee_missing", "referee_failed",
                                "referee_error", "referee_reason", "quote_unmatched", "referee_seconds", "question_source", "split", "setup", "setup_hash", "referee_sha256")
SETUP_KEYS = ("tier", "gguf_env", "kind", "checker_format", "threshold", "referee_sha256")
LOOK_FIELDS = ("look", "setup", "setup_hash", "referee_sha256", "holdout_sha256", "commit", "started_utc")
V3_LOOK_FIELDS = LOOK_FIELDS + ("technical_retry",)
V3_VERDICT_FIELDS = VERDICT_FIELDS + ("server_error",)   # a v3 look's rows: which failures were transient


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
    with path.open(encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def check_look(looks: list[dict], look: int) -> None:
    """ValueError unless `look` is the next holdout look and within MAX_HOLDOUT_LOOKS. One look scores
    every frozen setup at once, so a look number is never reused."""
    done = max((int(r["look"]) for r in looks if str(r.get("look", "")).isdigit()), default=0)
    if done >= MAX_HOLDOUT_LOOKS:
        raise ValueError(f"all {MAX_HOLDOUT_LOOKS} holdout looks are used; the plan allows no more")
    if look != done + 1:
        raise ValueError(f"the next holdout look is {done + 1}, not {look}")


def load_setups(path: Path, v2: bool = False) -> list[dict]:
    """The frozen setups of results/referee_rework/frozen_setups.toml, each a [setups.<name>] table with
    tier, gguf_env, kind, checker_format, threshold and referee_sha256 (and optionally checker_context,
    default ""; in round v2, v2=True, a checker setup must write checker_context, "" included), as
    {"name", "tier", "pin",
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
        if v2 and table["kind"] == "checker" and "checker_context" not in table:
            raise ValueError(f"{path}: setup {name} is a checker setup; round v2 needs checker_context "
                             'written (checker_context = "" for none)')
        if not str(table["referee_sha256"]).strip():
            raise ValueError(f"{path}: setup {name} needs the referee file's sha256")
        pin = RefereePin(tier=table["tier"], gguf_env=table["gguf_env"], sha256="", prompt_version=0,
                         min_supported_recall=0, min_not_supported_recall=0, kind=table["kind"],
                         checker_format=table["checker_format"], threshold=table["threshold"],
                         checker_context=table.get("checker_context", ""))
        out.append({"name": name, "tier": table["tier"], "pin": pin, "referee_sha256": table["referee_sha256"]})
    return out


def record_look(path: Path, row: dict, fields=LOOK_FIELDS) -> None:
    path = Path(path)
    new = not path.is_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        if new:
            writer.writeheader()
        writer.writerow(row)


def write_verdicts(path: Path, rows: list[dict], fields=VERDICT_FIELDS) -> None:
    """Every judged pair with its verdict, P(supported) and missing details, so a new threshold can
    be tried on dev without judging again. Round v3 looks pass V3_VERDICT_FIELDS (adds server_error)."""
    _write(path, rows, fields=fields)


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


# ---- round v2: distinct new sentences, the sealed v2 holdout and Van's blind sheet (v2 plan, Task 6) ----

V2_SEED = 20261206          # sampling the v2 holdout
V2_BLIND_SEED = 20261207    # Van's blind 20
V2_MAX_PAIRS = 160          # the stop criterion's cap
V2_PREFIX = "v"


_CURLY = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
                        "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"'})
_STRONG = re.compile(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1")
_EM = re.compile(r"(?<![\w*])([*_])(?=[^\s*_])(.+?)(?<=[^\s*_])\1(?![\w*])")


def strip_emphasis(text: str) -> str:
    """Markdown bold and emphasis wrappers (**x**, __x__, *x*, _x_) taken out, keeping x. An
    underscore inside a word (max_tokens) and a spaced-out asterisk (2 * 3) stay."""
    for pattern in (_STRONG, _EM):
        text = pattern.sub(r"\2", text)
    return text


def sentence_key(statement: str) -> str:
    """A sentence as compared across files: curly quotes folded to straight ones, markdown emphasis
    taken out (strip_emphasis), citation markers and the comma runs they leave removed
    (detail_check.clean_sentence), no space before punctuation, no trailing " ." or other end
    punctuation, whitespace collapsed, case folded."""
    text = strip_emphasis((statement or "").translate(_CURLY))
    text = re.sub(r"\s+([.,;:!?)])", r"\1", clean_sentence(text))
    text = re.sub(r"[\s.,;:]+$", "", text)
    return " ".join(text.split()).casefold()


def sentences_in(paths) -> set[str]:
    """sentence_key of every `statement` in the CSVs. A file with no statement column is refused."""
    keys = set()
    for path in map(Path, paths):
        rows = _read(path)
        with path.open(encoding="utf-8-sig") as handle:
            header = next(csv.reader(handle), [])
        if "statement" not in header:
            raise ValueError(f"{path} has no statement column")
        keys |= {sentence_key(r["statement"]) for r in rows}
    return keys


def sample_distinct(eval_dirs: list[Path], out: Path, dev_ids: set[str], exclude: list[Path], n: int = 100,
                    seed: int = V2_SEED, runs_dir: Path | None = None, append: bool = False,
                    distinct: bool = True, prefix: str = V2_PREFIX, cap: int = V2_MAX_PAIRS,
                    shares: dict[str, float] | None = None, blind: bool = False) -> list[dict]:
    """Draw up to n new pairs whose sentences are in none of the `exclude` CSVs, one per distinct
    sentence (unless distinct=False), with the strata draw and seed of sample_pairs (or the
    `shares` of _draw). Pair ids are <prefix>001, <prefix>002, ... (v for round v2). `blind` writes
    the file with the stratum column blank; the returned rows keep it. An existing `out` is refused unless `append`: then its sentences are excluded
    too, numbering continues after its highest id, and the new rows are appended without touching
    the rows already there. The file may not grow past `cap` pairs. Returns the new rows."""
    out = Path(out)
    existing: list[dict] = []
    if out.is_file():
        if not append:
            raise ValueError(f"{out} exists; pass --append to add a batch to it")
        with out.open(encoding="utf-8-sig") as handle:
            header = next(csv.reader(handle), [])
        if tuple(header) != PAIR_FIELDS:
            raise ValueError(f"{out} does not have the calibration columns, so a batch can't be appended")
        existing = _read(out)
    if len(existing) + n > cap:
        raise ValueError(f"{out} has {len(existing)} pairs; {n} more would pass the cap of {cap}")
    keys = sentences_in(exclude) | {sentence_key(r["statement"]) for r in existing}
    numbers = [int(r["pair_id"][len(prefix):]) for r in existing
               if r["pair_id"].startswith(prefix) and r["pair_id"][len(prefix):].isdigit()]
    picked = _draw(eval_dirs, dev_ids, n, seed, runs_dir, exclude=keys, distinct=distinct, shares=shares)
    for i, row in enumerate(picked, start=max(numbers, default=0) + 1):
        row["pair_id"] = f"{prefix}{i:03d}"
    written = [{**r, "stratum": ""} for r in picked] if blind else picked
    if existing:
        with out.open("a", newline="", encoding="utf-8") as handle:
            csv.DictWriter(handle, fieldnames=PAIR_FIELDS, extrasaction="ignore").writerows(written)
    else:
        _write(out, written)
    return picked


def seal_holdout(path: Path, dev_files: list[Path], name: str | None = None) -> dict:
    """What results/referee_rework_v2/holdout.json records about the v2 holdout: its file (`name`,
    default the path as given), sha256, pair and label counts and distinct sentences, plus the dev
    files it was checked against. ValueError, naming the pair_ids, when a label is blank or not one
    of LABELS, a pair_id or a sentence repeats, or a sentence is in a dev file."""
    rows = _read(path)
    if not rows:
        raise ValueError(f"{path} holds no pairs")
    problems = []
    unlabelled = [r["pair_id"] for r in rows if r.get("label") not in LABELS]
    if unlabelled:
        problems.append(f"labels must be one of {LABELS}; pairs {', '.join(unlabelled)} are not")
    ids: dict[str, int] = {}
    for row in rows:
        ids[row["pair_id"]] = ids.get(row["pair_id"], 0) + 1
    twice = [k for k, count in ids.items() if count > 1]
    if twice:
        problems.append(f"pair ids used twice: {', '.join(twice)}")
    first: dict[str, str] = {}
    repeats = []
    for row in rows:
        key = sentence_key(row["statement"])
        if key in first:
            repeats.append(f"{row['pair_id']} (same sentence as {first[key]})")
        else:
            first[key] = row["pair_id"]
    if repeats:
        problems.append(f"sentences repeat: {', '.join(repeats)}")
    dev_rows = [r for f in dev_files for r in _read(f)]
    dev_keys = {sentence_key(r["statement"]) for r in dev_rows}
    in_dev = [r["pair_id"] for r in rows if sentence_key(r["statement"]) in dev_keys]
    if in_dev:
        problems.append(f"sentences already in the dev pairs: {', '.join(in_dev)}")
    if problems:
        raise ValueError("; ".join(problems))
    return {"round": "v2",
            "holdout": {"file": name or str(path), "sha256": _sha256(path), "pairs": len(rows),
                        **{label: sum(r["label"] == label for r in rows) for label in LABELS},
                        "distinct_sentences": len(first)},
            "dev": {"files": [str(f) for f in dev_files], "pairs": len(dev_rows), "distinct_sentences": len(dev_keys)}}


def recall_distinct(rows: list[dict]) -> dict:
    """recall() with one pair per distinct sentence: of the pairs labelled supported or
    not_supported, the first by pair_id for each sentence_key."""
    first: dict[str, dict] = {}
    for row in sorted((r for r in rows if r.get("label") in ("supported", "not_supported")),
                      key=lambda r: r.get("pair_id", "")):
        first.setdefault(sentence_key(row.get("statement", "")), row)
    return recall(list(first.values()))


RULE_TEXT = """Rule (agreed 2026-11-29): judge only against the passages of this one source, not against what you know \
is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific \
checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, \
or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A \
sentence whose main point isn't in this source (including remarks about what other sources say) is \
`not_supported`. `unclear` only when you can't tell. A quoted phrase must appear in the source, allowing case, \
punctuation and singular or plural.

The passages are the windows the referee reads from the stored source text. If they don't settle it, the full \
stored text is in the run folder named in the CSV (`runs/<run_id>/pages/<index>.txt` or `sources.json`).
"""

BLIND_HEADER = """# Referee calibration v2: blind label check

{n} of the v2 holdout pairs, drawn with seed {seed}. Nothing here shows anyone's label or notes. Put \
`supported`, `not_supported` or `unclear` in the `label` column of `{csv}` (one of those three words only) \
and your name in `labeller`.

""" + RULE_TEXT


def blind_sheet(labelled: Path, runs_dir: Path, out: Path, n: int = 20, seed: int = V2_BLIND_SEED) -> list[dict]:
    """A seeded n of the pairs for Van to label blind: the CSV keeps the pair's identity, question
    and sentence but blanks label, labeller, note and stratum (the pipeline's own verdict), and
    <out stem>_passages.md next to it gives each sentence, its question and the passages the
    referee reads, with markdown bold taken out."""
    rows = _read(labelled)
    picked = random.Random(seed).sample(rows, min(n, len(rows)))
    for row in picked:
        row.update({"label": "", "labeller": "", "note": "", "stratum": ""})
        for key in ("statement", "question_text"):
            row[key] = strip_emphasis(row.get(key) or "").replace("**", "")
    out = Path(out)
    _write(out, picked)
    header = BLIND_HEADER.format(n=len(picked), seed=seed, csv=out.name)
    passages_sheet(picked, runs_dir, out.with_name(out.stem + "_passages.md"), header)
    return picked


def passages_sheet(rows: list[dict], runs_dir: Path, out: Path, header: str) -> None:
    """`header`, then for each pair its id, source, question, sentence and the passages the referee
    reads (markdown bold taken out), with an empty `Label:` line. No label, note or stratum is shown."""
    lines = [header]
    cache: dict[Path, dict] = {}
    for row in rows:
        run_dir = Path(runs_dir) / row["run_id"]
        if run_dir not in cache:
            cache[run_dir] = _sources(run_dir)
        source = cache[run_dir].get(row["index"])
        text = stored_source_text(run_dir, row["index"], source) if source is not None else ""
        passages = referee_passages(row["statement"], source, text) if text else []
        lines += ["", f"## {row['pair_id']}: source [{row['index']}] {row.get('source_title', '')}", "",
                  f"Question ({row.get('question', '')}): {row.get('question_text', '')}", "",
                  f"Sentence: {row['statement']}", ""]
        if not passages:
            lines += [f"> (no stored source text in runs/{row['run_id']} for source {row['index']})", ""]
        for passage in passages:
            body = strip_emphasis(passage).replace("**", "").strip()
            lines += ["\n".join("> " + line for line in body.splitlines()), ""]
        lines += ["Label: ", ""]
    Path(out).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# ---- round v3: a fresh distinct-sentence holdout for the agreement bar (v3 plan, Task 1) ----

V3_SEED = 20261212
V3_MAX_PAIRS = 140          # hard cap; --n above it is refused
V3_DEFAULT_PAIRS = 100      # the design says "about 100"
V3_PREFIX = "w"
# Half the draw from what the pipeline's own checker removed or doubted (about 50 likely not_supported of
# 100, against the target of 40), half from what it kept, closer to what the bench referee sees in final
# reports (controller ruling, final review). The order is the top-up preference: removed, then doubtful.
V3_SHARES = {"removed": 0.3, "doubtful": 0.2, "supported": 0.5}
V3_MIN_NOT_SUPPORTED = 40   # target: pairs likely not_supported (strata removed + doubtful)

V3_FILES_RULE = """Round v3 only: in a pair's run folder, open only `runs/<run_id>/pages/<index>.txt` and \
`sources.json`. Do not open verification.json, repair.json, report.original.md, referee.json or any other \
file in the run folder: they show the pipeline's or the referee's own verdicts.
"""

V3_HEADER = """# Referee calibration v3: holdout passages

{n} v3 holdout pairs, drawn with seed {seed}. Nothing here shows anyone's label or notes. Each pair gets one \
label: `supported`, `not_supported` or `unclear` (one of those three words only). Van labels from this sheet, \
in any number of sittings, by replying in the project thread with one line per pair, such as \
`w001 supported`; Claude records those lines in `calibration_v3_labels_van.csv` (pair_id, label, note) after \
each batch, without telling Van its own labels. Claude labels every pair blind, with a short note each, in \
`calibration_v3_labels_claude.csv` (pair_id, label, note). Nobody needs Excel or any other spreadsheet program.

""" + RULE_TEXT + "\n" + V3_FILES_RULE


def sample_v3(eval_dirs: list[Path], out: Path, dev_ids: set[str], exclude: list[Path], record: Path,
              n: int = V3_DEFAULT_PAIRS, seed: int = V3_SEED, runs_dir: Path | None = None,
              passages: Path | None = None) -> list[dict]:
    """Draw the v3 holdout: up to n pairs (ids w001...), one per distinct sentence, none of whose
    sentences is in an `exclude` CSV, preferring pairs the pipeline's own checker removed or doubted
    (V3_SHARES: removed 0.3, doubtful 0.2, supported 0.5) so that at least V3_MIN_NOT_SUPPORTED are
    likely not_supported. Writes `out` with
    label, labeller, note and stratum blank, the passages sheet for every pair to `passages`
    (default <out dir>/calibration_v3_holdout_passages.md), and to `record` (JSON, for the
    analysis, not for labellers) the seed, n, shares, stratum counts (never per-pair strata: Claude labels on the same PC and
    must stay blind to the pipeline's verdicts), the excluded files and `runs_with_referee_json`, how many of
    the sampled run folders hold a referee.json (a referee verdict labellers must not open). Refuses to
    overwrite any of the three."""
    out, record = Path(out), Path(record)
    passages = Path(passages) if passages else out.with_name("calibration_v3_holdout_passages.md")
    for path in (out, passages, record):
        if path.exists():
            raise ValueError(f"{path} exists; the v3 sample is drawn once (to redraw, delete the pairs CSV, the "
                             "passages sheet and sample.json first, and log it in "
                             "results/referee_rework_v3/deviations.md)")
    rows = sample_distinct(eval_dirs, out, dev_ids, exclude, n=n, seed=seed, runs_dir=runs_dir, distinct=True,
                           prefix=V3_PREFIX, cap=V3_MAX_PAIRS, shares=V3_SHARES, blind=True)
    counts = {s: sum(r["stratum"] == s for r in rows) for s in sorted({r["stratum"] for r in rows})}
    likely = sum(counts.get(s, 0) for s in ("removed", "doubtful"))
    base = Path(runs_dir) if runs_dir else Path("runs")
    with_referee = sum((base / run_id / "referee.json").is_file() for run_id in sorted({r["run_id"] for r in rows}))
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps({
        "round": "v3", "seed": seed, "n": len(rows), "requested": n, "shares": V3_SHARES, "strata": counts,
        "likely_not_supported": likely, "target_not_supported": V3_MIN_NOT_SUPPORTED,
        "target_met": likely >= V3_MIN_NOT_SUPPORTED,
        "pairs_file": str(out), "pairs_sha256": _sha256(out) if rows else "",
        "excluded_files": [str(Path(p)) for p in exclude],
        "runs_with_referee_json": with_referee}, indent=2) + "\n", encoding="utf-8")
    passages_sheet(rows, runs_dir or Path("runs"), passages, V3_HEADER.format(n=len(rows), seed=seed))
    return rows


# ---- round v3: two labellers, adjudication, seal (referee calibration v3, Task 2) ----

def load_v3_labels(path: Path, pair_ids) -> dict[str, dict]:
    """A labeller's file (pair_id, label, note) as {pair_id: {"label", "note"}}. ValueError, naming the
    ids, for a label outside LABELS (blank counts), a pair_id used twice, or one not in `pair_ids`.
    A pair the file leaves out is not an error here; `require_cover` checks that."""
    known = set(pair_ids)
    out: dict[str, dict] = {}
    bad, twice, stray = [], [], []
    for row in _read(path):
        pid = (row.get("pair_id") or "").strip()
        if pid in out:
            twice.append(pid)
        if pid not in known:
            stray.append(pid)
        if row.get("label") not in LABELS:
            bad.append(pid)
        out.setdefault(pid, {"label": row.get("label", ""), "note": (row.get("note") or "").strip()})
    problems = []
    if bad:
        problems.append(f"labels must be one of {LABELS}; pairs {', '.join(bad)} are not")
    if twice:
        problems.append(f"pair ids used twice: {', '.join(twice)}")
    if stray:
        problems.append(f"pair ids not in the pairs file: {', '.join(stray)}")
    if problems:
        raise ValueError(f"{path}: " + "; ".join(problems))
    return out


def require_cover(labels: dict[str, dict], pair_ids, name: str) -> None:
    """ValueError naming the pairs `labels` (the loaded file called `name`) does not label."""
    missing = [p for p in pair_ids if p not in labels]
    if missing:
        raise ValueError(f"{name} labels do not cover every pair; missing {', '.join(missing)}")


def v3_kappa(van: dict[str, dict], claude: dict[str, dict]) -> tuple[float | None, int]:
    """(kappa, pairs compared) of Van and Claude over the pairs both labelled supported or not_supported."""
    pairs = [(van[p]["label"], claude[p]["label"]) for p in van
             if p in claude and van[p]["label"] != "unclear" and claude[p]["label"] != "unclear"]
    return cohen_kappa(pairs, categories=("supported", "not_supported")), len(pairs)


def v3_differing(pair_ids, van: dict[str, dict], claude: dict[str, dict]) -> list[str]:
    """Pairs where the labels differ; unclear on either side counts as differing, even unclear on both."""
    return [p for p in pair_ids
            if van[p]["label"] != claude[p]["label"] or van[p]["label"] == "unclear"]


def _line(text) -> str:
    return " ".join(str(text or "").split())


def write_disagreements(path: Path, pairs: list[dict], differing: list[str],
                        van: dict[str, dict], claude: dict[str, dict]) -> None:
    """disagreements.md: one `## <pair_id>` block per differing pair with the sentence, both labels and
    notes, and blank `final:` and `reason:` lines for the adjudicator to fill in."""
    by_id = {r["pair_id"]: r for r in pairs}
    lines = ["# Disagreements: referee calibration v3", "",
             "Fill in `final:` (supported, not_supported or unclear) and `reason:` for every pair, then run",
             "`referee calibrate adjudicate --round v3` again. Don't edit anything else in this file.", ""]
    for pid in differing:
        row = by_id[pid]
        lines += [f"## {pid}", "", f"Question: {_line(row.get('question_text'))}",
                  f"Sentence: {_line(row['statement'])}",
                  f"Source: {_line(row.get('source_title'))} {_line(row.get('source_url'))}".rstrip(), "",
                  f"- Van: {van[pid]['label']}" + (f" ({_line(van[pid]['note'])})" if van[pid]["note"] else ""),
                  f"- Claude: {claude[pid]['label']}"
                  + (f" ({_line(claude[pid]['note'])})" if claude[pid]["note"] else ""), "",
                  "final: ", "reason: ", ""]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def read_disagreements(path: Path) -> dict[str, dict]:
    """{pair_id: {"final", "reason"}} from a disagreements.md written by write_disagreements."""
    out: dict[str, dict] = {}
    current = None
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = {"final": "", "reason": ""}
        elif current and line.startswith("final:"):
            out[current]["final"] = line[6:].strip().lower()
        elif current and line.startswith("reason:"):
            out[current]["reason"] = line[7:].strip()
    return out


def adjudicate_v3(pairs_path: Path, van_path: Path, claude_path: Path, holdout_out: Path,
                  disagreements: Path) -> dict:
    """Merge the two label files into the adjudicated holdout CSV (PAIR_FIELDS; label is the agreed or
    final one; labeller "agreed" or "adjudicated", note the reason). Returns the summary. When pairs
    differ and `disagreements` is missing, writes it (blank finals) and returns {"open": [all of them]}
    without a holdout; with it present, ValueError if it lists other pairs than the differing ones,
    and {"open": [...]} (no holdout written) while any final is not one of LABELS or any reason is empty.
    The summary always carries kappa (Van vs Claude, supported/not_supported pairs), the number
    compared and the count of differing pairs."""
    pairs = _read(pairs_path)
    ids = [r["pair_id"] for r in pairs]
    van, claude = load_v3_labels(van_path, ids), load_v3_labels(claude_path, ids)
    require_cover(van, ids, "Van's")
    require_cover(claude, ids, "Claude's")
    kappa, compared = v3_kappa(van, claude)
    differing = v3_differing(ids, van, claude)
    summary = {"kappa": kappa, "kappa_pairs": compared, "differing": len(differing), "open": [], "unclear": 0}
    finals: dict[str, dict] = {}
    if differing:
        if not Path(disagreements).is_file():
            write_disagreements(disagreements, pairs, differing, van, claude)
            summary["open"] = list(differing)
            summary["written"] = True
            return summary
        finals = read_disagreements(disagreements)
        if set(finals) != set(differing):
            raise ValueError(f"{disagreements} lists different pairs than the labels now differ on "
                             f"(extra: {', '.join(sorted(set(finals) - set(differing))) or 'none'}; "
                             f"missing: {', '.join(sorted(set(differing) - set(finals))) or 'none'}); "
                             "the labels changed after it was written")
        summary["open"] = [p for p in differing if finals[p]["final"] not in LABELS or not finals[p]["reason"]]
        if summary["open"]:
            return summary
    rows = []
    for row in pairs:
        pid = row["pair_id"]
        if pid in finals:
            label, labeller, note = finals[pid]["final"], "adjudicated", finals[pid]["reason"]
        else:
            label, labeller, note = van[pid]["label"], "agreed", ""
        rows.append({**row, "label": label, "labeller": labeller, "note": note})
    _write(holdout_out, rows)
    summary["unclear"] = sum(r["label"] == "unclear" for r in rows)
    summary["pairs"] = len(rows)
    summary.update({label: sum(r["label"] == label for r in rows) for label in LABELS})
    return summary


def seal_v3(pairs_path: Path, van_path: Path, claude_path: Path, holdout_path: Path, name=lambda p: str(p),
            disagreements: Path | None = None) -> dict:
    """What results/referee_rework_v3/holdout.json records: the sha256 of the pairs CSV, both label
    files, the adjudicated CSV and `disagreements` (disagreements.md; null in the record when no pair
    differs), label counts per file, kappa(Van, Claude) and the number of pairs whose final label is
    unclear (left out of the recalls). ValueError unless both label files cover every pair and only
    those, and the holdout has exactly those pairs, each labelled one of LABELS, with every pair both
    labellers agreed on (not unclear) keeping that label and every differing pair carrying the final
    label disagreements.md gives it with a reason (the pairs whose label differs, or that have no
    reasoned final there, are named)."""
    pairs = _read(pairs_path)
    if not pairs:
        raise ValueError(f"{pairs_path} holds no pairs")
    ids = [r["pair_id"] for r in pairs]
    van, claude = load_v3_labels(van_path, ids), load_v3_labels(claude_path, ids)
    require_cover(van, ids, "Van's")
    require_cover(claude, ids, "Claude's")
    held = _read(holdout_path)
    problems = []
    blank = [r["pair_id"] for r in held if r.get("label") not in LABELS]
    if blank:
        problems.append(f"labels must be one of {LABELS}; pairs {', '.join(blank)} are not")
    held_ids = [r["pair_id"] for r in held]
    if sorted(held_ids) != sorted(ids):
        problems.append(f"the holdout pairs differ from the pairs file (missing: "
                        f"{', '.join(sorted(set(ids) - set(held_ids))) or 'none'}; extra or repeated: "
                        f"{', '.join(sorted(p for p in set(held_ids) if p not in ids or held_ids.count(p) > 1)) or 'none'})")
    else:
        differing = v3_differing(ids, van, claude)
        changed = [r["pair_id"] for r in held if r["pair_id"] not in differing and r["label"] != van[r["pair_id"]]["label"]]
        if changed:
            problems.append(f"pairs {', '.join(changed)} were agreed but the holdout label differs")
        if differing:
            if disagreements is None or not Path(disagreements).is_file():
                problems.append(f"pairs {', '.join(differing)} differ, so the seal needs disagreements.md with "
                                "their final labels and reasons")
            else:
                finals = read_disagreements(disagreements)
                by_id = {r["pair_id"]: r["label"] for r in held}
                unsettled = [p for p in differing if p not in finals or finals[p]["final"] not in LABELS
                             or not finals[p]["reason"]]
                if unsettled:
                    problems.append(f"pairs {', '.join(unsettled)} have no final label with a reason in "
                                    f"{Path(disagreements).name}")
                extra = sorted(set(finals) - set(differing))
                if extra:
                    problems.append(f"{Path(disagreements).name} lists pairs that do not differ: {', '.join(extra)}")
                off = [p for p in differing if p not in unsettled and by_id[p] != finals[p]["final"]]
                if off:
                    problems.append(f"pairs {', '.join(off)}: the holdout label is not the final label in "
                                    f"{Path(disagreements).name}")
    if problems:
        raise ValueError("; ".join(problems))
    kappa, compared = v3_kappa(van, claude)
    settled = None
    if v3_differing(ids, van, claude):
        settled = {"file": name(Path(disagreements)), "sha256": _sha256(disagreements),
                   "pairs": len(v3_differing(ids, van, claude))}

    def counts(labels):
        return {label: sum(v["label"] == label for v in labels.values()) for label in LABELS}
    return {"round": "v3",
            "pairs": {"file": name(pairs_path), "sha256": _sha256(pairs_path), "pairs": len(pairs)},
            "labels": {"van": {"file": name(van_path), "sha256": _sha256(van_path), **counts(van)},
                       "claude": {"file": name(claude_path), "sha256": _sha256(claude_path), **counts(claude)}},
            "kappa_van_claude": kappa, "kappa_pairs": compared, "disagreements": settled,
            "holdout": {"file": name(holdout_path), "sha256": _sha256(holdout_path), "pairs": len(held),
                        **counts({r["pair_id"]: r for r in held}),
                        "dropped_unclear": sum(r["label"] == "unclear" for r in held)}}


# ---- round v3: agreement metrics and the H3 verdict (referee calibration v3, Task 3) ----

H3_SEED = 20261212
H3_DRAWS = 10000
A1_MARGIN = 0.10
A2_FLOORS = {"supported": 0.90, "not_supported": 0.70}
A3_MAX_FAILED = (1, 50)   # referee_failed / judged pairs <= 1/50 = 2%, compared in integers
_TWO = ("supported", "not_supported")


def _label_of(labels: dict, pair_id: str) -> str:
    entry = labels.get(pair_id)
    return entry.get("label", "") if isinstance(entry, dict) else (entry or "")


def _a1_difference(triples) -> tuple[float | None, tuple | None]:
    """(a1 difference, (kappa_ref_van, kappa_ref_claude, kappa_van_claude)) over (referee, Van, Claude)
    triples; (None, None) when any of the three kappas is undefined."""
    rv = cohen_kappa([(r, v) for r, v, _ in triples], categories=_TWO)
    rc = cohen_kappa([(r, c) for r, _, c in triples], categories=_TWO)
    vc = cohen_kappa([(v, c) for _, v, c in triples], categories=_TWO)
    if rv is None or rc is None or vc is None:
        return None, None
    return (rv + rc) / 2 - vc, (rv, rc, vc)


def v3_verdict(verdict_rows: list[dict], van_labels: dict, claude_labels: dict,
               seed: int = H3_SEED, draws: int = H3_DRAWS) -> dict:
    """The pre-registered H3 verdict for one look. `verdict_rows` are the saved verdict rows
    (pair_id, adjudicated label, referee_verdict, referee_failed); `van_labels` and `claude_labels` map
    pair_id to {"label": ...} (as load_v3_labels returns) or to the label itself.

    Scored pairs (`pairs`) are those whose adjudicated label is supported or not_supported; they are the
    recalls' pairs. `dropped_unclear` counts the others (adjudicated unclear), which only the recalls leave
    out. Remark-rule pairs count everywhere.
    - Kappas (referee-Van, referee-Claude, Van-Claude) use every verdict row, whatever its adjudicated
      label, where the referee did not fail and the referee, Van and Claude each say supported or
      not_supported (the plan's "pairs that all three label supported or not_supported"). So a pair Van
      and Claude labelled differently and settled as unclear still counts, and lowers kappa(Van, Claude).
      A referee_failed pair, or one the referee or either labeller called unclear, is in no kappa.
    - Recalls are against the adjudicated label, over the scored pairs only; a referee_failed pair is a
      MISS (kept in the denominator, never a hit).
    - referee_failed rate is failed / ALL judged pairs (every verdict row, including adjudicated-unclear
      pairs); the numerator is every referee_failed row among them. A3 passes at or below 2%.
    - A1: mean(kappa_ref_van, kappa_ref_claude) - kappa_van_claude >= -0.10 (a difference of exactly
      -0.10 passes; a tiny float tolerance guards the boundary). An undefined kappa fails A1.
    - A2: supported recall >= 0.90 and not_supported recall >= 0.70 (a label with no pairs fails).
    - a1_ci: 2.5th and 97.5th percentiles of the A1 difference over `draws` bootstrap resamples
      (random.Random(seed)) of ALL verdict rows, with replacement; which resampled pairs are
      kappa-eligible (the kappa rule above) is recomputed inside each draw, so their number varies.
      Reported, never deciding.
      Draws where a kappa is undefined are skipped and counted in `ci_skipped`.
    - h3 is "supported" only if A1, A2 and A3 all pass, else "rejected"."""
    scored = [r for r in verdict_rows if r.get("label") in _TWO]
    dropped = len(verdict_rows) - len(scored)
    failed = sum(_true(r.get("referee_failed")) for r in verdict_rows)
    recalls = {}
    for label in _TWO:
        mine = [r for r in scored if r["label"] == label]
        hits = sum(r.get("referee_verdict") == label and not _true(r.get("referee_failed")) for r in mine)
        recalls[label] = {"hits": hits, "total": len(mine), "recall": hits / len(mine) if mine else None}
    triples, per_pair = [], []   # per_pair: each verdict row's kappa triple, or None when not eligible
    for r in verdict_rows:
        pid = r["pair_id"]
        verdict, van, claude = r.get("referee_verdict"), _label_of(van_labels, pid), _label_of(claude_labels, pid)
        if not _true(r.get("referee_failed")) and verdict in _TWO and van in _TWO and claude in _TWO:
            triples.append((verdict, van, claude))
            per_pair.append(triples[-1])
        else:
            per_pair.append(None)
    diff, kappas = _a1_difference(triples)
    rng = random.Random(seed)
    values, skipped = [], 0
    if per_pair:
        for _ in range(draws):
            drawn = [per_pair[rng.randrange(len(per_pair))] for _ in per_pair]
            d, _k = _a1_difference([t for t in drawn if t is not None])
            if d is None:
                skipped += 1
            else:
                values.append(d)
    values.sort()
    ci = (values[int(0.025 * len(values))], values[min(len(values) - 1, int(0.975 * len(values)))]) if values else None
    a1 = diff is not None and diff >= -A1_MARGIN - 1e-9
    a2 = all(recalls[label]["total"] and recalls[label]["recall"] >= floor for label, floor in A2_FLOORS.items())
    a3 = failed * A3_MAX_FAILED[1] <= A3_MAX_FAILED[0] * len(verdict_rows)
    return {"pairs": len(scored), "judged_pairs": len(verdict_rows), "dropped_unclear": dropped, "kappa_pairs": len(triples),
            "kappa_ref_van": kappas[0] if kappas else None, "kappa_ref_claude": kappas[1] if kappas else None,
            "kappa_van_claude": kappas[2] if kappas else None, "a1_diff": diff, "a1_ci": ci,
            "ci_draws": draws, "ci_skipped": skipped, "seed": seed,
            "recall_supported": recalls["supported"], "recall_not_supported": recalls["not_supported"],
            "referee_failed": failed, "referee_failed_rate": failed / len(verdict_rows) if verdict_rows else None,
            "a1": a1, "a2": a2, "a3": a3, "h3": "supported" if a1 and a2 and a3 else "rejected"}


def v3_count_server_errors(rows: list[dict]) -> int:
    """Round v3 looks have no rerun, so a row the referee could not judge for a transient reason (a
    referee_error with the verdict unclear and referee_failed false) counts as referee_failed for A3.
    Sets referee_failed on those rows in place, marks them server_error (saved, so a later render can
    count them again: v3_server_error_rows) and returns how many there were. v2 and normal runs never
    call this."""
    n = 0
    for r in rows:
        if r.get("referee_error") and not _true(r.get("referee_failed")):
            r["referee_failed"] = True
            r["server_error"] = True
            n += 1
        else:
            r["server_error"] = _true(r.get("server_error"))
    return n


def v3_server_error_rows(rows: list[dict]) -> int:
    """How many saved verdict rows v3_count_server_errors marked server_error."""
    return sum(_true(r.get("server_error")) for r in rows)


def v3_server_errors_over(server_errors: int, judged_pairs: int) -> bool:
    """More than 2% of the judged pairs failed for a server reason: the plan's technical failure, for
    which look 2 (--technical-retry) is allowed. Compared in integers, as A3."""
    return server_errors * A3_MAX_FAILED[1] > A3_MAX_FAILED[0] * judged_pairs


def render_v3_verdict(v: dict, primary: bool = True) -> str:
    """The H3 numbers as a markdown table plus the H3 line (only for the primary setup; a secondary
    setup's table ends without one)."""
    def num(x, nd=3):
        return "n/a" if x is None else f"{x:.{nd}f}"

    def mark(ok):
        return "pass" if ok else "FAIL"
    ci = v["a1_ci"]
    ci_text = "n/a" if ci is None else f"[{ci[0]:.3f}, {ci[1]:.3f}]"
    rs, rn = v["recall_supported"], v["recall_not_supported"]
    rows = [
        ("A1 kappa(referee, Van)", num(v["kappa_ref_van"]), ""),
        ("A1 kappa(referee, Claude)", num(v["kappa_ref_claude"]), ""),
        ("A1 kappa(Van, Claude)", num(v["kappa_van_claude"]), f"{v['kappa_pairs']} pairs"),
        ("A1 difference (mean referee kappa - human kappa)", num(v["a1_diff"]),
         f">= -0.10: {mark(v['a1'])}; 95% CI {ci_text} (not deciding; {v['ci_skipped']} of {v['ci_draws']} draws skipped)"),
        ("A2 supported recall", f"{rs['hits']}/{rs['total']} = {num(rs['recall'])}", ">= 0.90"),
        ("A2 not_supported recall", f"{rn['hits']}/{rn['total']} = {num(rn['recall'])}",
         f">= 0.70; A2 {mark(v['a2'])}"),
        ("A3 referee_failed", f"{v['referee_failed']}/{v['judged_pairs']} = {num(v['referee_failed_rate'])}",
         f"<= 0.02: {mark(v['a3'])}"),
        ("Adjudicated unclear (left out of the recalls only)", str(v["dropped_unclear"]), ""),
    ]
    lines = ["| Measure | Value | Bar / note |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    return "\n".join(lines) + (f"\n\nH3: {v['h3']}\n" if primary else "\n")


# ---- round v3: the look runs the v2 frozen setups unchanged (referee calibration v3, Task 4) ----

FROZEN_REMARK_RULE_VERSION = 1   # the plan's "remark rule v1"; frozen_setups.toml does not record it (see below)
V3_PRIMARY = "minicheck"         # H3 is decided by this setup only
V3_FIXED_MINIMUMS = {"supported": 0.90, "not_supported": 0.85}   # the spec's referee minimums, for reference
_PIN_HASH = re.compile(r"referee prompt hash\s+([0-9a-fA-F]{64})")
_PIN_DETAIL = re.compile(r"DETAIL_CHECK_VERSION\s+(\d+)")


def read_frozen_pins(path: Path) -> dict:
    """{"prompt_hash", "detail_check_version"} from the header comment of frozen_setups.toml (the v2 file
    records them only there), ValueError when either is missing. The remark rule version is not written in
    the file: it feeds referee.prompt_hash (remark_patterns and remark_version), so the prompt hash pins it,
    and FROZEN_REMARK_RULE_VERSION pins it a second time by name."""
    header = "\n".join(line for line in Path(path).read_text(encoding="utf-8").splitlines()
                       if line.lstrip().startswith("#"))
    found_hash, found_detail = _PIN_HASH.search(header), _PIN_DETAIL.search(header)
    if not found_hash or not found_detail:
        raise ValueError(f"{path} does not record the referee prompt hash and DETAIL_CHECK_VERSION in its header")
    return {"prompt_hash": found_hash.group(1).lower(), "detail_check_version": int(found_detail.group(1))}


def check_frozen_pins(path: Path, prompt_hash: str, detail_check_version: int, remark_rule_version: int) -> None:
    """ValueError naming every pin of frozen_setups.toml that the current code no longer matches."""
    pins = read_frozen_pins(path)
    problems = []
    if prompt_hash != pins["prompt_hash"]:
        problems.append(f"referee prompt hash is {prompt_hash}, frozen {pins['prompt_hash']}")
    if detail_check_version != pins["detail_check_version"]:
        problems.append(f"DETAIL_CHECK_VERSION is {detail_check_version}, frozen {pins['detail_check_version']}")
    if remark_rule_version != FROZEN_REMARK_RULE_VERSION:
        problems.append(f"REMARK_RULE_VERSION is {remark_rule_version}, frozen {FROZEN_REMARK_RULE_VERSION}")
    if problems:
        raise ValueError(f"the code differs from the frozen setups in {path}: " + "; ".join(problems))


def check_v3_seal(record_path: Path, root: Path) -> dict:
    """The v3 seal record, or ValueError unless it exists and the pairs CSV, both label files, the
    adjudicated holdout CSV and disagreements.md (when the seal records one) on disk still hash to what it
    recorded (file names are relative to `root`). A record without the disagreements entry predates its
    hashing and is refused (reseal)."""
    record_path = Path(record_path)
    if not record_path.is_file():
        raise ValueError(f"the v3 holdout is not sealed: {record_path} is missing (adjudicate and seal first)")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if "disagreements" not in record:
        raise ValueError(f"{record_path} does not record disagreements.md; seal again with --reseal")
    entries = (("pairs file", record["pairs"]), ("Van's labels", record["labels"]["van"]),
               ("Claude's labels", record["labels"]["claude"]), ("holdout file", record["holdout"]))
    if record["disagreements"]:
        entries += (("disagreements file", record["disagreements"]),)
    changed = []
    for what, entry in entries:
        path = Path(root) / entry["file"]
        if not path.is_file():
            changed.append(f"{what} {entry['file']} is missing")
        elif _sha256(path) != entry["sha256"]:
            changed.append(f"{what} {entry['file']} changed since the seal")
    if changed:
        raise ValueError(f"{record_path}: " + "; ".join(changed))
    return record


def check_technical_retry(look: int, reason: str | None) -> str:
    """The recorded reason: look 2 needs one, look 1 refuses one."""
    reason = (reason or "").strip()
    if look == 1 and reason:
        raise ValueError("--technical-retry is only for look 2")
    if look == 2 and not reason:
        raise ValueError('look 2 is allowed only for a technical failure of look 1: give --technical-retry "<reason>"')
    return reason


def render_v3_withheld(look: int, v: dict, retry: str = "") -> str:
    """look_<N>.md when the primary setup's server errors pass 2% (v3_server_errors_over): A3 and the
    server-error count only, no A1, A2, H3 or secondary setup, so look 2 stays open."""
    lines = [f"# Referee calibration v3: holdout look {look}", ""]
    if retry:
        lines += [f"Technical retry, reason logged before scoring: {retry}", ""]
    rate = "n/a" if v["referee_failed_rate"] is None else f"{v['referee_failed_rate']:.3f}"
    lines += [f"Verdict withheld: the primary setup `{V3_PRIMARY}` had {v['server_error_rows']} rows with a server "
              f"error of {v['judged_pairs']} judged pairs, more than 2%. That is a technical failure under the plan, "
              "so only A3 and the server-error count are shown; the other results stay unread.", "",
              f"- A3 referee_failed: {v['referee_failed']}/{v['judged_pairs']} = {rate} (<= 0.02: "
              f"{'pass' if v['a3'] else 'FAIL'})",
              f"- rows with a server error (transient referee error, counted as referee_failed): "
              f"{v['server_error_rows']}", "",
              f"Look {look + 1} with --technical-retry \"<reason>\" is allowed"
              + (f" (`referee calibrate run --round v3 --look {look + 1} --technical-retry \"<reason>\"`)"
                 if look < MAX_HOLDOUT_LOOKS else " only within the 2-look cap, which is used up")
              + "; log it before reading any verdict. If Van decides not to retry, "
              f"`referee calibrate render --round v3 --look {look}` writes the full results from the saved "
              "verdict CSVs.", ""]
    return "\n".join(lines)


def render_v3_look(look: int, results: dict, retry: str = "", incomplete=()) -> str:
    """results/referee_rework_v3/look_<N>.md: per setup (name -> v3_verdict output) the H3 table, the
    primary setup first and marked, plus the fixed minimums for reference. Only the primary setup's
    section ends with an H3 line. `incomplete` names secondary setups the look started but did not
    finish (a crash or an interrupt): each gets a section saying so, with no numbers."""
    lines = [f"# Referee calibration v3: holdout look {look}", ""]
    if retry:
        lines += [f"Technical retry, reason logged before scoring: {retry}", ""]
    lines += [f"Frozen setups of results/referee_rework_v2/frozen_setups.toml, run unchanged. "
              f"`{V3_PRIMARY}` is the primary setup: H3 is decided only by it; other setups are secondary, reported "
              "for reference.", ""]
    for name in sorted(results, key=lambda n: (n != V3_PRIMARY, n)):
        v = results[name]
        primary = name == V3_PRIMARY
        lines += [f"## {name}" + (" (primary: decides H3)" if primary else " (secondary; same bars, does not decide H3)"),
                  "", render_v3_verdict(v, primary=primary),
                  f"Rows with a server error (transient referee error, counted as referee_failed for A3 because "
                  f"a look has no rerun): {v.get('server_error_rows', 0)}", ""]
        parts = []
        for label, minimum in V3_FIXED_MINIMUMS.items():
            r = v[f"recall_{label}"]
            parts.append(f"{label} recall {'n/a' if r['recall'] is None else format(r['recall'], '.3f')} "
                         f"(minimum {minimum:.2f}: " + ("pass" if r["total"] and r["recall"] >= minimum else "fail") + ")")
        lines += ["Fixed minimums (reference, not part of H3): " + "; ".join(parts), ""]
    for name in incomplete:
        lines += [f"## {name} (secondary; incomplete)", "",
                  f"The look stopped before `{name}` finished judging (a crash or an interrupt), so it has no "
                  "results. It does not decide H3.", ""]
    return "\n".join(lines)
