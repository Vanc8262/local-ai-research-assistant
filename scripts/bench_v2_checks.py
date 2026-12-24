"""The checks bench v2 must pass before its freeze (docs/superpowers/specs/2026-12-23-bench-v2-design.md).

    v1-same --eval DIR...    check 1: scoring 1 still gives the stored v1 verdicts and scorecard, on all three
                             v1 evals. No model: the referee's stored P(supported) values are replayed.
    pairs                    check 3: the 290 labelled pairs judged again under scoring 2. No bad pair may go from
                             rejected to accepted, and at least 3 of the 16 bench false alarms must clear.
    distractor               check 4: the 57 bad pairs the referee rejects, each read together with a source of
                             another question. At most 3 may flip to accepted.
    kinds --eval DIR...      check 5: every sentence scoring 2 calls a label or a gap, for Van to read, from the
                             610 v1 sentences. No model. With --dev: the same list from the new dev run of
                             each candidate, without the count, in kinds-dev.md.
    rescore-dev --eval DIR   check 6: Qwen's stored Tavily dev run scored under scoring 2, on a copy.
    pins --eval DIR          no check: prints the [pins] table for the freeze from a new dev run's manifest.
                             It only prints; no file changes.

Each check prints PASS or FAIL, writes results/bench_v2_checks/<name>.md and exits 0 or 1. A check that couldn't be
done in full is a FAIL with the reason, and the old result file is removed before a check starts. pairs,
distractor and rescore-dev ask the pinned referee through llama-swap; no check takes a test attempt or changes an eval. The files are
public: they hold report sentences, ids and numbers, never source text, notes, folder names or email addresses.

    .venv\\Scripts\\python.exe scripts\\bench_v2_checks.py pairs
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
from collections import defaultdict, deque
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant import scorecard                                                          # noqa: E402
from assistant.bench_spec import (REFEREE_CAVEAT, BenchSpec, Pins, check_referee_pin, check_served_model,   # noqa: E402
                                  load_bench, pin_problems, question_file_hash)
from assistant.config import load_settings                                               # noqa: E402
from assistant.detail_check import clean_sentence, missing                               # noqa: E402
from assistant.evaluate import load_questions, reload_model                              # noqa: E402
from assistant.gateway import Gateway, PrivacyError, TierNotReady                        # noqa: E402
from assistant.manifest import _git, sha256_file                                         # noqa: E402
from assistant.referee import (DETAIL_CHECK_V2, PASSAGE_COUNT, REMARK_REASON, SCORE_KEYS, _sentences,   # noqa: E402
                               check_prompt, judge_checker, prompt_hash_for, score_eval, score_run,
                               statements)
from assistant.remarks import is_source_remark                                           # noqa: E402
from assistant.runlog import RunLog                                                      # noqa: E402
from assistant.scoring import (REMARK_RULE_V2, SPLITTER_VERSION, is_label, split_gap,     # noqa: E402
                               strip_attribution)

RESULTS = ROOT / "results"
OUT = RESULTS / "bench_v2_checks"
V1, V2 = ROOT / "evals" / "bench_v1.toml", ROOT / "evals" / "bench_v2.toml"
SEED = 20261221                    # which unrelated source each pair gets
RUN_SEED = 20261221                # the seed of every v2 run, which [pins] holds
BENCH_BAD, OLDER_BAD = 24, 33      # labelled bad pairs that the v1 referee rejected
FALSE_ALARMS, MIN_CLEARED = 16, 3
MAX_FLIPS = 3
MAX_DEV_DROP = 0.10
# the three local v1 runs (round 1 and the two retests of the stored scorecard), and their sentences
V1_EVALS = ("eval-20261212-223816-5d9520", "eval-20261213-162847-f7a825", "eval-20261213-204818-4d7bb5")
V1_SENTENCES = 610
DEV_CANDIDATE = "qwen-9b"          # whose stored Tavily dev run check 6 scores again
TOGETHER = ("g053", "g007")        # one sentence and its two sources in citation order, backed only by both together
NO_SOURCE = "no such source"


@dataclass
class Result:
    passed: bool
    headline: str
    lines: list[str]


def _read_csv(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_spec(path: Path) -> BenchSpec:
    """The spec with its question files as full paths, so a check runs from any folder."""
    spec = load_bench(path)
    return replace(spec, questions={split: [str(ROOT / p) for p in paths] for split, paths in spec.questions.items()})


# ---- the labelled pairs ----

@dataclass
class Pair:
    pair_id: str
    group: str            # "bench" (results/gold_bench) or "older" (calibration v3)
    question_id: str
    question: str
    title: str
    statement: str
    index: str
    label: str
    rejected: bool        # by the v1 referee
    no_source: bool       # it cites a source that doesn't exist
    passages: list[str]   # what the v1 referee read, from the labelling sheet

    @property
    def bad(self) -> bool:
        return self.label == "not_supported"


def _sheet(path: Path) -> dict[str, dict]:
    """pair id -> title, question and passages of a labelling sheet. A passage is a run of "> " lines."""
    found = {}
    for section in re.split(r"(?m)^## (?=[gw]\d{3}: )", path.read_text(encoding="utf-8"))[1:]:
        head = re.match(r"([gw]\d{3}): source \[\d+\] ?(.*)", section)
        question = re.search(r"(?m)^Question \([^)]*\): (.*)$", section)
        passages, block = [], []
        for line in [*section.split("\n"), ""]:
            if line.startswith(">"):
                block.append(line[2:])
            elif block:
                passages.append("\n".join(block))
                block = []
        if len(passages) == 1 and passages[0].startswith("(no stored source text"):
            passages = []
        found[head[1]] = {"title": head[2], "question": question[1], "passages": passages}
    return found


def load_pairs() -> list[Pair]:
    """The 150 bench pairs and the 140 older ones, with their labels and the v1 referee's verdicts."""
    labels = {r["pair_id"]: r["label"] for r in _read_csv(RESULTS / "gold_bench" / "gold_bench_labels.csv")}
    rows = [("bench", r, labels[r["pair_id"]], r["verdict"], r["reason"])
            for r in _read_csv(RESULTS / "gold_bench" / "gold_bench_key.csv")]
    rows += [("older", r, r["label"], r["referee_verdict"], r["referee_reason"])
             for r in _read_csv(RESULTS / "referee_rework_v3" / "look1_minicheck_verdicts.csv")]
    sheets = {"bench": _sheet(RESULTS / "gold_bench" / "gold_bench_sheet.md"),
              "older": _sheet(RESULTS / "calibration_v3_holdout_passages.md")}
    pairs = [Pair(r["pair_id"], group, r["question"], statement=r["statement"], index=r["index"], label=label,
                  rejected=verdict == "not_supported", no_source=reason == NO_SOURCE, **sheets[group][r["pair_id"]])
             for group, r, label, verdict, reason in rows]
    counts = [sum(p.group == group and p.bad and p.rejected for p in pairs) for group in ("bench", "older")]
    alarms = sum(_false_alarm(p) for p in pairs)
    if counts != [BENCH_BAD, OLDER_BAD] or alarms != FALSE_ALARMS:
        raise ValueError(f"the label files hold {counts[0]} and {counts[1]} rejected bad pairs and {alarms} false "
                         f"alarms, not the {BENCH_BAD}, {OLDER_BAD} and {FALSE_ALARMS} of the design")
    return pairs


def _false_alarm(pair: Pair) -> bool:
    return pair.group == "bench" and pair.label == "supported" and pair.rejected


@dataclass
class Verdict:
    outcome: str          # accepted, rejected, label, gap or failed (the referee gave no verdict)
    reason: str = ""
    p: float | None = None


def shared_passages(pairs: list[Pair]) -> list[str]:
    """The passages of several sources read together, as referee.combined_passages shares them: the best
    windows of each, evenly. The sheets list each source's windows best first."""
    count = max(1, PASSAGE_COUNT // len(pairs))
    return [passage for pair in pairs for passage in pair.passages[:count]]


def judge_pair(pair: Pair, sources: list[Pair], gateway, spec: BenchSpec) -> Verdict:
    """The pair's sentence under scoring 2, against the passages of `sources` (its own, or several together)."""
    if is_label(pair.statement, [pair.index]):
        return Verdict("label")
    claim = split_gap(pair.statement)[1]
    if not claim:
        return Verdict("gap")
    claim = strip_attribution(claim)
    if is_source_remark(claim):
        return Verdict("rejected", REMARK_REASON)
    if pair.no_source:
        return Verdict("rejected", NO_SOURCE)
    if not all(source.passages for source in sources):
        return Verdict("failed", "its passages are missing from the labelling sheet")
    passages = sources[0].passages if len(sources) == 1 else shared_passages(sources)
    found = judge_checker(claim, "+".join(s.index for s in sources), passages, gateway, spec.referee.tier,
                          spec.referee, pair.question, DETAIL_CHECK_V2)
    if found.referee_error or found.referee_failed:
        return Verdict("failed", found.referee_error or found.reason)
    return Verdict("accepted" if found.verdict == "supported" else "rejected", found.reason, found.p_supported)


def _number(p: float | None) -> str:
    return "-" if p is None else f"{p:.3f}"


def _ids(pair_ids) -> str:
    return ", ".join(pair_ids) or "none"


def _failures(judged: list[tuple[str, Verdict]]) -> list[str]:
    return [f"- {name}: {public(verdict.reason)}" for name, verdict in judged if verdict.outcome == "failed"]


def check_pairs(pairs: list[Pair], gateway, spec: BenchSpec) -> Result:
    by_id = {p.pair_id: p for p in pairs}
    both = [by_id[i] for i in TOGETHER]
    if len({(p.statement, p.question_id) for p in both}) != 1:
        raise ValueError(f"{' and '.join(TOGETHER)} are not one sentence")
    verdicts = {p.pair_id: judge_pair(p, [p], gateway, spec) for p in pairs if p.pair_id not in TOGETHER}
    together = judge_pair(both[0], both, gateway, spec)
    judged = [*verdicts.items(), ("+".join(TOGETHER), together)]
    failed = _failures(judged)
    # a bad sentence that turns into a label or a gap would leave errors through as well
    flips = [i for i, v in verdicts.items() if by_id[i].bad and by_id[i].rejected
             and v.outcome in ("accepted", "label", "gap")]
    cleared = [i for i, v in verdicts.items() if _false_alarm(by_id[i]) and v.outcome == "accepted"]
    problems = []
    if failed:
        problems.append(f"{len(failed)} not judged ({_ids(i for i, v in judged if v.outcome == 'failed')})")
    if flips:
        problems.append(f"bad pairs no longer rejected: {_ids(flips)}")
    if len(cleared) < MIN_CLEARED:
        problems.append(f"at least {MIN_CLEARED} false alarms must clear")
    headline = "; ".join([f"{len(cleared)} of {FALSE_ALARMS} false alarms cleared", *problems])

    def rate(group: str, label: str, outcome: str) -> str:
        found = [v.outcome == outcome for i, v in verdicts.items()
                 if (by_id[i].group, by_id[i].label) == (group, label)]
        return f"{sum(found)} of {len(found)} = {sum(found) / len(found):.3f}"

    changed = [(i, v) for i, v in verdicts.items() if v.outcome != ("rejected" if by_id[i].rejected else "accepted")]
    lines = [f"- False alarms cleared (accepted now): {_ids(cleared)}.",
             f"- Bad pairs that went from rejected to accepted, a label or a gap: {_ids(flips)}.",
             f"- {' and '.join(TOGETHER)} are one sentence that its two sources back together. It was judged once "
             f"against both: {together.outcome} (P {_number(together.p)}). It may be accepted.",
             *(["", "## Not judged", "", *failed] if failed else []),
             "", "## Rates under scoring 2", "",
             "| Pairs | Supported pairs accepted | Not supported pairs rejected |", "|---|---|---|",
             *(f"| {name} | {rate(group, 'supported', 'accepted')} | {rate(group, 'not_supported', 'rejected')} |"
               for name, group in (("140 older pairs", "older"), ("150 bench pairs", "bench"))), "",
             "The older pairs are the ones v1's measured rates come from. The bench pairs hold every sentence v1 "
             f"rejected but only some it accepted, so their rates aren't the referee's error rates; "
             f"{' and '.join(TOGETHER)} are left out.",
             "", "## Changed pairs", "", *([] if changed else ["None."])]
    for i, v in changed:
        before = "rejected" if by_id[i].rejected else "accepted"
        lines.append(f"- {i} (label {by_id[i].label}): {before}, now {v.outcome}. {by_id[i].statement}")
    lines += ["", "## All pairs", "", "| Pair | Label | v1 | Now | P(supported) |", "|---|---|---|---|---|"]
    lines += [f"| {i} | {by_id[i].label} | {'rejected' if by_id[i].rejected else 'accepted'} | {v.outcome} | "
              f"{_number(v.p)} |" for i, v in verdicts.items()]
    return Result(not problems, headline, lines)


def with_distractors(pairs: list[Pair]) -> list[tuple[Pair, Pair]]:
    """Each bad pair the referee rejected, with a pair whose source belongs to another question."""
    rng, drawn = random.Random(SEED), []
    for pair in pairs:
        if pair.bad and pair.rejected:
            drawn.append((pair, rng.choice([p for p in pairs if p.group == pair.group and p.passages
                                            and p.question_id != pair.question_id and p.title != pair.title])))
    return drawn


def check_distractor(pairs: list[Pair], gateway, spec: BenchSpec) -> Result:
    judged = [(pair, other, judge_pair(pair, [pair, other], gateway, spec)) for pair, other in with_distractors(pairs)]
    failed = _failures([(pair.pair_id, v) for pair, _, v in judged])
    # as in check_pairs, a label or a gap would leave errors through as well
    flips = [pair.pair_id for pair, _, v in judged if v.outcome in ("accepted", "label", "gap")]
    problems = [f"{len(failed)} not judged"] if failed else []
    if len(flips) > MAX_FLIPS:
        problems.append(f"at most {MAX_FLIPS} may flip, so reading sources together (fix 1) is dropped from v2")
    lines = [f"- Flipped to accepted: {_ids(flips)}.",
             f"- Each sentence was read with the best {PASSAGE_COUNT // 2} passages of its own source and of one "
             f"source of another question (drawn with seed {SEED}), the way scoring 2 reads two sources together.",
             "- The added passages were picked for another sentence. In a real report they would be the ones closest "
             "to this sentence, so this check is somewhat easier than real use.",
             *(["", "## Not judged", "", *failed] if failed else []),
             "", "## All pairs", "", "| Pair | Unrelated source from | Now | P(supported) |", "|---|---|---|---|",
             *(f"| {pair.pair_id} | {other.pair_id} ({other.question_id}) | {v.outcome} | {_number(v.p)} |"
               for pair, other, v in judged)]
    return Result(not problems, "; ".join([f"{len(flips)} of {len(judged)} flipped to accepted", *problems]), lines)


# ---- the stored evals ----

def _ok_runs(eval_dir: Path, mode: str = "") -> list[dict]:
    """The eval's summary rows that ended with a report (of one mode when given); none is an error."""
    rows = [r for r in _read_csv(Path(eval_dir) / "summary.csv") if r.get("outcome") == "ok"
            and (not mode or (r.get("mode") or "local") == mode)]
    if not rows:
        raise ValueError(f"{Path(eval_dir).name} has no {mode + ' ' if mode else ''}run that ended with a report")
    return rows


def _copy_run(run_dir: Path, target: Path) -> None:
    """What the referee reads of a run, without its earlier verdicts."""
    target.mkdir(parents=True)
    for name in ("report.md", "sources.json"):
        shutil.copyfile(run_dir / name, target / name)
    if (run_dir / "pages").is_dir():
        shutil.copytree(run_dir / "pages", target / "pages")


class ReplayGateway:
    """Answers each referee call with the P(supported) stored for that sentence, in the order judged."""

    def __init__(self, judgements: list[dict]) -> None:
        self.stored = defaultdict(deque)
        for judgement in judgements:
            if judgement.get("p_supported") is not None:
                self.stored[clean_sentence(judgement["statement"])].append(judgement["p_supported"])

    def ask(self, tier, messages, **_):
        waiting = self.stored[messages[-1]["content"].rsplit("\nClaim: ", 1)[-1]]
        if not waiting:   # a changed splitter, or a judgement the referee never gave
            return SimpleNamespace(content="", error="no stored P(supported) for this sentence", logprobs=[])
        return SimpleNamespace(content="", error="", logprobs=[_token(waiting.popleft())])


def _token(p: float) -> dict:
    """An answer token whose yes/no mass reads back as P(supported) = p."""
    return {"token": "Yes", "top_logprobs": [{"token": word, "logprob": math.log(mass)}
                                             for word, mass in (("Yes", p), ("No", 1 - p)) if mass > 0]}


def _differences(old: dict, new: dict) -> list[str]:
    """What differs between a stored and a replayed referee.json, without any quoted source text."""
    found = [f"summary {key}: stored {old['summary'].get(key)}, now {new['summary'].get(key)}"
             for key in {**old["summary"], **new["summary"]} if old["summary"].get(key) != new["summary"].get(key)]
    for part in ("statements", "judgements"):
        if len(old[part]) != len(new[part]):
            found.append(f"{part}: stored {len(old[part])}, now {len(new[part])}")
        for n, (a, b) in enumerate(zip(old[part], new[part]), start=1):
            fields = [key for key in {**a, **b} if a.get(key) != b.get(key)]
            if fields:
                found.append(f"{part} {n}: {', '.join(fields)} differ (verdict stored {a.get('verdict')}, "
                             f"now {b.get('verdict')})")
    return found


def rebuild_scorecard(eval_dirs: list[Path], v1: BenchSpec, summaries: dict[str, dict], out: Path) -> None:
    """The v1 scorecard of these evals from replayed summaries (run id -> summary), written to `out`."""
    status = {r["eval_id"]: r["status"] for r in _read_csv(RESULTS / "bench_ledger.csv")}
    with tempfile.TemporaryDirectory() as folder:
        copies = []
        for eval_dir in eval_dirs:
            copy = Path(folder) / eval_dir.name
            copy.mkdir()
            copies.append(copy)
            for name in ("summary.csv", "manifest.json"):
                shutil.copyfile(eval_dir / name, copy / name)
            with (copy / "referee.csv").open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=("question", "run", "mode", "run_id", *SCORE_KEYS))
                writer.writeheader()
                writer.writerows({**{key: row.get(key) for key in ("question", "run", "mode", "run_id")},
                                  **{key: summaries[row["run_id"]].get(key) for key in SCORE_KEYS}}
                                 for row in _ok_runs(eval_dir))
        cards, reference = scorecard.build_cards(
            copies, v1, committed_ledger=(RESULTS / "bench_ledger.csv").read_text(encoding="utf-8"),
            spec_sha256=sha256_file(V1), repo_root=ROOT)
    for card in cards:
        card.ledger_status = status.get(card.eval_id, "")
    calibration = RESULTS / f"calibration_v1_{v1.referee.tier}.md"
    scorecard.write_scorecard(out, scorecard.rank(cards, v1.pass_line), v1, reference=reference,
                              calibration_md=calibration.read_text(encoding="utf-8"))


def _scorecard_problems(eval_dirs: list[Path], v1: BenchSpec, summaries: dict[str, dict], stored: Path) -> list[str]:
    """Differences between the stored v1 scorecard and the one the replayed verdicts give."""
    rows = _read_csv(stored.with_suffix(".csv"))
    # the scorecard lists its reference rows in the order the evals were given
    wanted = list(dict.fromkeys(r["eval_id"] for r in sorted(rows, key=lambda r: r["mode"] == "local")))
    given = {d.name: d for d in eval_dirs}
    absent = [name for name in wanted if name not in given]
    if absent:
        return [f"not compared: it also needs --eval {', '.join(absent)}"]
    if not all(row["run_id"] in summaries for name in wanted for row in _ok_runs(given[name])):
        return ["not compared: some of its runs could not be replayed"]
    try:
        with tempfile.TemporaryDirectory() as folder:
            new = Path(folder) / stored.name
            rebuild_scorecard([given[name] for name in wanted], v1, summaries, new)
            return [f"{suffix} differs from the stored one" for suffix in (".csv", ".md")
                    if new.with_suffix(suffix).read_text(encoding="utf-8")
                    != stored.with_suffix(suffix).read_text(encoding="utf-8")]
    except scorecard.ScorecardRefused as exc:
        return [f"not compared: {public(str(exc))}"]


def check_v1_same(eval_dirs: list[Path], v1: BenchSpec, stored: Path = RESULTS / "bench_v1_scorecard.md",
                  required: tuple[str, ...] | None = None) -> Result:
    check_prompt(v1)
    absent = [name for name in required or V1_EVALS if name not in {d.name for d in eval_dirs}]
    if absent:
        raise ValueError(f"check 1 needs every v1 eval; also give --eval {', '.join(absent)}")
    questions = {q.id: q for paths in v1.questions.values() for path in paths for q in load_questions(path)}
    differences, summaries, runs, sentences, wrong = [], {}, 0, 0, 0
    for eval_dir in eval_dirs:
        for row in _ok_runs(eval_dir):
            run_dir = eval_dir.parent / row["run_id"]
            kept = run_dir / "referee.scoring1.json"   # where a v2 re-score puts the v1 file
            old = json.loads((kept if kept.is_file() else run_dir / "referee.json").read_text(encoding="utf-8"))
            old["summary"].setdefault("matcher_version", 1)   # files from before matcher 2 lack it
            with tempfile.TemporaryDirectory() as folder:
                copy = Path(folder) / "run"
                _copy_run(run_dir, copy)
                score_run(copy, questions[row["question"]], ReplayGateway(old["judgements"]), v1.referee.tier,
                          v1.referee, matcher_version=v1.matcher_version, scoring=v1.scoring)
                new = json.loads((copy / "referee.json").read_text(encoding="utf-8"))
            new["summary"]["referee_sha256"] = v1.referee.sha256   # score_eval adds the pinned file's
            found = _differences(old, new)
            runs, sentences, wrong = runs + 1, sentences + len(old["statements"]), wrong + bool(found)
            summaries[row["run_id"]] = new["summary"]
            differences += [f"- {eval_dir.name}, {row['question']} ({row['run_id']}): {text}" for text in found]
    card = _scorecard_problems(eval_dirs, v1, summaries, stored)
    headline = (f"{runs - wrong} of {runs} runs ({sentences} stored sentences) reproduced; the v1 scorecard "
                + ("differs or was not compared" if card else "is identical"))
    lines = [f"- Evals: {', '.join(d.name for d in eval_dirs)}.",
             f"- The v1 prompt hash still matches: {v1.referee.prompt_hash}.",
             "- The model was not asked: each stored P(supported) was replayed, and the splitter, remark rule, detail "
             "check, verdicts, facts and scorecard were worked out again. The stored files don't hold the passages the "
             "model read, so a change in the passages would show only through the detail check.",
             *(["", "## Differences", "", *differences, *(f"- scorecard: {text}" for text in card)]
               if differences or card else [])]
    return Result(not wrong and not card, headline, lines)


def _bench_block(eval_dir: Path) -> dict:
    """The manifest's bench block of a v2 dev run; any other eval is an error."""
    bench = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8")).get("bench") or {}
    if (bench.get("version"), bench.get("split")) != (2, "dev"):
        raise ValueError(f"{eval_dir.name} is not a dev run of bench v2")
    return bench


def check_kinds(eval_dirs: list[Path], sentences: int | None = None, dev: bool = False) -> Result:
    """dev: the evals are the new v2 dev runs, one or more of each candidate, so there is no sentence count
    to compare."""
    if dev:
        absent = set(load_bench(V2).candidates) - {_bench_block(d).get("candidate") for d in eval_dirs}
        if absent:
            raise ValueError(f"kinds --dev needs a dev run of each candidate; none given of {', '.join(sorted(absent))}")
    expected = sentences or V1_SENTENCES
    found, v1_sentences, reports = {"label": [], "gap": []}, 0, 0
    for eval_dir in eval_dirs:
        for row in _ok_runs(eval_dir, "local"):
            report = (eval_dir.parent / row["run_id"] / "report.md").read_text(encoding="utf-8")
            reports, v1_sentences = reports + 1, v1_sentences + len(statements(report))
            for sentence in _sentences(report):
                if sentence["kind"] in found:
                    found[sentence["kind"]].append(f"- {eval_dir.name}, {row['question']} ({row['run_id']}): "
                                                   f"{sentence['text']}")
    count = lambda kind: f"{len(found[kind])} {kind}{'' if len(found[kind]) == 1 else 's'}"
    complete = dev or v1_sentences == expected
    headline = f"{count('label')} and {count('gap')} listed from {reports} local reports" + (
        "; Van reads them next" if complete else
        f", but they hold {v1_sentences} sentences as v1 counts them, not the {expected} of the three v1 runs")
    return Result(complete, headline, [
        f"- Evals: {', '.join(d.name for d in eval_dirs)}"
        + ("." if dev else f", with {v1_sentences} sentences as v1 counts them."),
        "- PASS here only means the list is complete. Check 5 passes when Van has read it and none is a claim.",
        "- A sentence that holds a gap and a claim is listed with its gap part; the claim is still judged.",
        "", "## Labels", "", *(found["label"] or ["None."]), "", "## Gaps", "", *(found["gap"] or ["None."])])


def rescore_dev(eval_dir: Path, spec: BenchSpec, settings, gateway, *, candidate: str = DEV_CANDIDATE,
                questions: tuple[str, ...] | None = None, **score_kwargs) -> Result:
    """score_eval on a copy of the stored Tavily dev run: that candidate, the fallback on, and a local report
    for every dev question (`questions`, the spec's when not given). score_kwargs (env, reloader, served) are
    for the tests."""
    eval_dir = Path(eval_dir)
    bench = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8")).get("bench") or {}
    if bench.get("split") != "dev":
        raise ValueError(f"{eval_dir.name} is not a dev bench run; a stored test run gets no v2 score")
    wanted = set(questions or (q.id for path in spec.questions["dev"] for q in load_questions(path)))
    reported = wanted & {r["question"] for r in _read_csv(eval_dir / "summary.csv")
                         if r.get("outcome") == "ok" and (r.get("mode") or "local") == "local"}
    tavily = bool((bench.get("search") or {}).get("tavily_fallback"))
    setup = (f"{bench.get('candidate')}, Tavily fallback {'on' if tavily else 'off'}, "
             f"{len(reported)} of {len(wanted)} dev questions")
    if bench.get("candidate") != candidate or not tavily or reported != wanted:
        raise ValueError(f"{eval_dir.name} has {setup} with a local report; check 6 needs {candidate}, Tavily "
                         f"fallback on and all {len(wanted)}")
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / eval_dir.name
        copy.mkdir()
        for name in ("summary.csv", "manifest.json"):
            shutil.copyfile(eval_dir / name, copy / name)
        for row in _ok_runs(eval_dir):
            _copy_run(eval_dir.parent / row["run_id"], Path(folder) / row["run_id"])
        rows = score_eval(copy, spec, replace(settings, runs_dir=Path(folder)), gateway, **score_kwargs)
        per_question = scorecard.per_question(copy)
    unjudged = [r["run_id"] for r in rows if not r["complete"]]
    failed = scorecard.pooled(per_question, "referee_failed")
    facts = sum(v["facts_right"] for v in per_question.values()) / len(per_question)
    share = lambda value: "-" if value is None else f"{value:.1%}"
    problems = [f"{len(unjudged)} runs not fully judged"] if unjudged else []
    if failed is not None and failed > spec.referee.max_referee_failed:
        problems.append(f"the referee could not judge {share(failed)} of the sentences")
    count = f"{len(per_question)} question{'' if len(per_question) == 1 else 's'}"
    search = f"{bench['candidate']}, Tavily fallback on, {count}"
    headline = "; ".join([f"{search}: facts right {share(facts)} under scoring 2", *problems])
    lines = [f"- Eval: {eval_dir.name}, local mode. Candidate, search setup and questions: {search}.",
             f"- Errors through: {share(scorecard.pooled(per_question))}.",
             f"- Check 6 needs facts right of at least {share(facts - MAX_DEV_DROP)} from this candidate's new dev run "
             f"with the full v2 setup ({MAX_DEV_DROP * 100:.0f} points below this run). This file doesn't make that "
             "comparison.",
             "- A re-scored dev run is not a v2 bench score.",
             *(["", "## Not fully judged", "", *(f"- {run_id}" for run_id in unjudged)] if unjudged else []),
             "", "| Question | Facts right | Errors through | Sentences |", "|---|---|---|---|",
             *(f"| {q} | {share(v['facts_right'])} | {share(v['errors_through'])} | {v['statements']} |"
               for q, v in sorted(per_question.items()))]
    return Result(not problems, headline, lines)


# ---- the [pins] table ----

def pins_table(eval_dir: Path) -> str:
    """The [pins] table of bench_v2.toml, from a v2 dev run's manifest and the question files as they are now.
    ValueError when the run doesn't hold all of it."""
    _bench_block(eval_dir)
    manifest, spec = json.loads((eval_dir / "manifest.json").read_text(encoding="utf-8")), load_bench(V2)
    server, seed = manifest.get("server") or {}, manifest.get("seed")
    if seed != RUN_SEED:
        raise ValueError(f"the run's seed is {seed}, not {RUN_SEED}")
    if not server.get("llama_cpp_build"):
        raise ValueError("the manifest has no llama_cpp_build: the server's build could not be read during the run")
    models = {tier: (table or {}).get("model") for tier, table in (manifest.get("tiers") or {}).items()}
    wanted = [models.get(tier) for tier in (*(c.tier for c in spec.candidates.values()), spec.referee.tier)]
    resolved = server.get("commands_resolved") or {}
    pins = Pins(llama_cpp_build=server["llama_cpp_build"], seed=seed, detail_check=DETAIL_CHECK_V2,
                remark_rule=REMARK_RULE_V2, splitter=SPLITTER_VERSION,
                question_files={path: question_file_hash(ROOT / path)
                                for paths in spec.questions.values() for path in paths},
                commands={model: resolved[model] for model in wanted if model in resolved})
    problems = pin_problems(replace(spec, pins=pins), server=server, seed=seed, question_hashes=pins.question_files,
                            tier_models=models)
    if problems:
        raise ValueError("; ".join(problems))
    quoted = lambda text: json.dumps(text, ensure_ascii=False)   # a JSON string is a TOML one; keys hold dots
    lines = ["[pins]", *(f"{name} = {quoted(getattr(pins, name))}" for name in
                         ("llama_cpp_build", "seed", "detail_check", "remark_rule", "splitter"))]
    for name in ("question_files", "commands"):
        lines += ["", f"[pins.{name}]", *(f"{quoted(k)} = {quoted(v)}" for k, v in getattr(pins, name).items())]
    return "\n".join(lines)


# ---- the command ----

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NO_EMAIL = "[email removed]"
_PROFILE = re.compile(r"""([\\/](?:Users|home)[\\/]+)[^\\/'",;:\n]+?(?=[\\/'",;:\n]|$)""", re.IGNORECASE)
_WINDOWS_FOLDERS = re.compile(r"""(?<![A-Za-z])[A-Za-z]:[\\/]+(?:[^\\/'",;:\n]+[\\/]+)*""")
_POSIX_FOLDERS = re.compile(r"""(?<![\w.:/~])/(?:[^\\/'",;:\s]+/)+""")


def public(text: str) -> str:
    """An error message without folders (each path cut to its file name) and email addresses."""
    text = _PROFILE.sub(r"\1~", text)
    return _EMAIL.sub(NO_EMAIL, _POSIX_FOLDERS.sub("", _WINDOWS_FOLDERS.sub("", text)))


@contextmanager
def _gateway(settings, task: str):
    gateway = Gateway(settings, RunLog(settings.runs_dir, task=task))
    try:
        yield gateway
    finally:
        gateway.close()


def _load_referee(settings, spec: BenchSpec) -> None:
    """The same checks as score_eval: the pinned prompt and file, loaded fresh and really the one served."""
    check_prompt(spec)
    check_referee_pin(spec, os.environ)
    reload_model(settings, spec.referee.tier)
    check_served_model(settings.tier(spec.referee.tier), os.environ.get(spec.referee.gguf_env, ""), "referee GGUF",
                       strict=True)


def _run(name: str, eval_dirs: list[Path]) -> Result:
    if name == "v1-same":
        return check_v1_same(eval_dirs, load_spec(V1))
    if name in ("kinds", "kinds-dev"):
        return check_kinds(eval_dirs, dev=name == "kinds-dev")
    settings, spec = load_settings(ROOT / "assistant.toml"), load_spec(V2)
    settings.runs_dir = ROOT / settings.runs_dir
    if name == "rescore-dev":
        with _gateway(settings, "bench v2 check rescore-dev") as gateway:
            return rescore_dev(eval_dirs[0], spec, settings, gateway)
    pairs = load_pairs()
    _load_referee(settings, spec)
    with _gateway(settings, f"bench v2 check {name}") as gateway:
        return (check_pairs if name == "pairs" else check_distractor)(pairs, gateway, spec)


def _commit() -> str:
    """HEAD, marked when tracked files differ from it (the checks' own result files aside)."""
    git = lambda *args: _git("-C", str(ROOT), *args)
    changed = git("status", "--porcelain", "--untracked-files=no", "--", ".",
                  f":(exclude){OUT.relative_to(ROOT).as_posix()}")
    return (git("rev-parse", "HEAD") or "unknown") + (" with uncommitted changes" if changed else "")


def main(argv: list[str] | None = None, out: Path = OUT) -> int:
    parser = argparse.ArgumentParser(description="The checks bench v2 must pass before its freeze.")
    commands = parser.add_subparsers(dest="check", required=True)
    for name, evals in (("v1-same", "+"), ("pairs", ""), ("distractor", ""), ("kinds", "+"), ("rescore-dev", 1),
                        ("pins", 1)):
        command = commands.add_parser(name)
        if evals:
            command.add_argument("--eval", nargs=evals, type=Path, required=True, metavar="DIR",
                                 help="eval folder under runs/")
        if name == "kinds":
            command.add_argument("--dev", action="store_true",
                                 help="the evals are the new v2 dev runs: no 610 count, written to kinds-dev.md")
    args = parser.parse_args(argv)
    eval_dirs = [d.resolve() for d in getattr(args, "eval", [])]
    if args.check == "pins":
        try:
            print(pins_table(eval_dirs[0]))
        except (OSError, ValueError) as exc:
            print(f"No [pins] table: {exc}", file=sys.stderr)
            return 1
        return 0
    name, commit = "kinds-dev" if getattr(args, "dev", False) else args.check, _commit()
    path = out / f"{name}.md"
    path.unlink(missing_ok=True)   # a crash or Ctrl-C must not leave an earlier PASS behind
    try:
        result = _run(name, eval_dirs)
    except (OSError, KeyError, TypeError, ValueError, TierNotReady, PrivacyError, httpx.HTTPError,
            scorecard.ScorecardRefused) as exc:
        result = Result(False, f"the check could not be done: {type(exc).__name__}: "
                               + public(" ".join(str(exc).split())), [])
    word = "PASS" if result.passed else "FAIL"
    stamp = (f"Run on {date.today().isoformat()} at commit {commit}, "
             f"scoring 2 referee prompt hash {prompt_hash_for(2)}.")
    text = _EMAIL.sub(NO_EMAIL, "\n".join([f"# Bench v2 check: {name}", "", f"**{word}**: {result.headline}", "",
                                           stamp, "", *result.lines, "", REFEREE_CAVEAT, ""]))
    out.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"{word} {name}: {result.headline}")
    print(f"Saved: {path}")
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
