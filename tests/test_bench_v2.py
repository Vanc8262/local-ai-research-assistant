"""The bench v2 spec file and its pre-freeze checks (scripts/bench_v2_checks.py). No model, no network:
a fake gateway answers with the P(supported) values stored in results/."""
import argparse
import csv
import importlib.util
import json
import math
import re
import shutil
import sys
import tomllib
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from assistant import __main__ as cli
from assistant.bench_spec import load_bench, pin_problems, question_file_hash
from assistant.config import Settings, Tier
from assistant.detail_check import clean_sentence
from assistant.evaluate import fact_pattern, load_questions
from assistant.manifest import _macros, sha256_file
from assistant.referee import DETAIL_CHECK_V2, check_prompt, prompt_hash_for, score_run
from assistant.scoring import REMARK_RULE_V2, SPLITTER_VERSION, strip_attribution

ROOT = Path(__file__).resolve().parents[1]
V1, V2 = ROOT / "evals" / "bench_v1.toml", ROOT / "evals" / "bench_v2.toml"
_module = importlib.util.spec_from_file_location("bench_v2_checks", ROOT / "scripts" / "bench_v2_checks.py")
checks = importlib.util.module_from_spec(_module)
sys.modules["bench_v2_checks"] = checks   # its dataclasses look their module up
_module.loader.exec_module(checks)


# ---- the spec file ----

def test_v2_equals_v1_except_for_the_fields_the_design_changes():
    old, new = asdict(load_bench(V1)), asdict(load_bench(V2))
    changed = {"version": 2, "frozen": True, "frozen_on": "2026-12-25", "tavily_fallback": True, "gaps_section": True,
               "scoring": 2}
    assert {k: new[k] for k in changed} == changed
    assert new["questions"] == {"dev": old["questions"]["dev"],
                                "test": ["evals/bench_test_questions.toml", "evals/bench_v2_test_questions.toml"]}
    assert (new["runs"], new["matcher_version"]) == (1, 1) and new["pins"]
    measured = {k: new["referee"][k] for k in
                ("measured_supported_recall", "measured_not_supported_recall", "measured_on")}
    assert new["referee"] == {**old["referee"], "prompt_hash": prompt_hash_for(2), **measured}
    same = set(old) - set(changed) - {"questions", "referee", "pins"}
    assert {k: new[k] for k in same} == {k: old[k] for k in same}


def test_the_code_accepts_the_v2_referee_prompt():
    check_prompt(load_bench(V2))


def test_the_frozen_v2_file_holds_the_measured_rates_and_the_pins():
    spec = load_bench(V2)
    result = (ROOT / "results" / "bench_v2_checks" / "pairs.md").read_text(encoding="utf-8")
    right, supported, caught, unsupported = map(int, re.search(
        r"^\| 140 older pairs \| (\d+) of (\d+) = [\d.]+ \| (\d+) of (\d+) =", result, flags=re.M).groups())
    assert spec.referee.measured_supported_recall == round(right / supported, 3)
    assert spec.referee.measured_not_supported_recall == round(caught / unsupported, 3)
    assert "results/bench_v2_checks/pairs.md" in spec.referee.measured_on
    assert (spec.pins.detail_check, spec.pins.remark_rule, spec.pins.splitter) == (
        DETAIL_CHECK_V2, REMARK_RULE_V2, SPLITTER_VERSION)
    files = [name for split in ("dev", "test") for name in spec.questions[split]]
    assert spec.pins.question_files == {name: question_file_hash(ROOT / name) for name in files}
    text = V2.read_text(encoding="utf-8")
    for part in ("[pins]", "question_file_hash", "commands_resolved", "start_llama_swap.ps1", "measured_on",
                 "GEMINI_API_KEY", "--record-search", "verify or repair"):
        assert part in text


def test_every_v2_command_in_the_readme_parses(monkeypatch):
    """The README's own command lines, through the real argument parsers; nothing runs."""
    class Parsed(Exception):
        pass
    parse = argparse.ArgumentParser.parse_args

    def stop(self, argv=None, namespace=None):
        raise Parsed(parse(self, argv, namespace))
    monkeypatch.setattr(argparse.ArgumentParser, "parse_args", stop)
    text = (ROOT / "README.md").read_text(encoding="utf-8").split("**Bench v2 (")[1]
    found = []
    for line in text.split("**Dev-only diagnostic modes.**")[0].splitlines():
        if line.startswith(".\\.venv"):
            words = line.split("   #")[0].split()[1:]
            main, argv = (cli.main, words[2:]) if words[0] == "-m" else (checks.main, words[1:])
            with pytest.raises(Parsed) as parsed:
                main(argv)
            found.append(parsed.value.args[0])
    assert len(found) == 20
    tests = [args for args in found if getattr(args, "split", None) == "test"]
    assert [(args.candidate, args.mode) for args in tests] == [("gemma-e4b", ["hybrid"]), ("qwen-9b", None)]
    assert len({args.record_search for args in tests} - {None}) == 2
    # the audit takes no --bench
    assert all(args.bench == "evals/bench_v2.toml" for args in found
               if hasattr(args, "bench") and not getattr(args, "strata", False))


def test_the_fifty_test_questions_fit_the_bench_rules():
    split = lambda name: [q for path in load_bench(V2).questions[name] for q in load_questions(ROOT / path)]
    dev, test = split("dev"), split("test")
    assert (len(dev), len(test)) == (25, 50)
    assert len({q.id for q in dev + test}) == len({q.text.strip().lower() for q in dev + test}) == 75
    for q in test:
        assert q.public and not q.codex and len(q.expect) >= 3 and all(q.expect), q.id
        assert not [t for group in q.expect for t in group if fact_pattern(t).search(q.text)], q.id


def test_the_shipped_models_start_without_mmap_except_the_lazy_mode_probe():
    config = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    assert "-lm none" in _macros(config)["lean"] and "mmap" not in _macros(config)["lean"]
    # Qwen4's lazy mode reads its table from the mapped file, so that one entry keeps the mapping
    qwen4 = re.search(r'^  "qwen4-35b-a3b":\n    cmd: \|\n      (.+)$', config, flags=re.M)[1]
    assert "-lm mmap" in qwen4 and "${lean}" not in qwen4 and "--lazy-mode on" in qwen4


# ---- the fake referee ----

def reply(p):
    top = [{"token": word, "logprob": math.log(mass)} for word, mass in (("Yes", p), ("No", 1 - p)) if mass > 0]
    return SimpleNamespace(content="", error="", logprobs=[{"token": "Yes", "top_logprobs": top}])


class FakeReferee:
    """Answers with answer(sentence, document): a probability, or a string for a model error."""

    def __init__(self, answer):
        self.answer, self.asked = answer, []

    def ask(self, tier, messages, **kwargs):
        assert tier == "referee-minicheck" and kwargs["private"] is True
        document, sentence = messages[-1]["content"].rsplit("\nClaim: ", 1)
        self.asked.append((sentence, document))
        found = self.answer(sentence, document)
        return SimpleNamespace(content="", error=found, logprobs=[]) if isinstance(found, str) else reply(found)


def rows_of(name):
    with (ROOT / "results" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(scope="module")
def pairs():
    return checks.load_pairs()


@pytest.fixture(scope="module")
def spec():
    return load_bench(V2)


def sentence_of(pair):
    return clean_sentence(strip_attribution(pair.statement))


@pytest.fixture(scope="module")
def stored(pairs):
    """answer() giving each pair alone its stored P(supported), 0.05 to anything else; `change` overrides
    pairs by id."""
    known = {r["pair_id"]: r["p_supported"] for r in rows_of("gold_bench/gold_bench_key.csv")}
    known |= {r["pair_id"]: r["referee_p"] for r in rows_of("referee_rework_v3/look1_minicheck_verdicts.csv")}

    def make(**change):
        table = {(sentence_of(p), "\n\n".join(p.passages)): change.get(p.pair_id, float(known[p.pair_id] or 0.05))
                 for p in pairs}
        return lambda sentence, document: table.get((sentence, document.split("\n\n", 1)[1]), 0.05)
    return make


# ---- pairs ----

def test_all_290_pairs_load_with_their_passages(pairs):
    assert len(pairs) == 290
    assert [p.pair_id for p in pairs if not p.passages] == ["g097", "g116"]   # cited a source that didn't exist
    g001 = next(p for p in pairs if p.pair_id == "g001")
    assert g001.question.startswith("How does RRF merge") and g001.passages[0].startswith("FTS5 index, and")
    assert not any(line.startswith("> ") for line in g001.passages[0].splitlines())


def test_stored_verdicts_pass_with_the_three_false_alarms_detail_check_5_clears(pairs, spec, stored):
    result = checks.check_pairs(pairs, FakeReferee(stored()), spec)
    assert result.passed and "3 of 16" in result.headline
    text = "\n".join(result.lines)
    assert all(pair_id in text for pair_id in ("g021", "g080", "g088"))


def test_a_bad_pair_that_becomes_accepted_fails(pairs, spec, stored):
    for pair_id in ("g012", next(p.pair_id for p in pairs if p.bad and p.rejected and p.group == "older"
                                 and not checks.missing(p.statement, p.passages, 5))):
        result = checks.check_pairs(pairs, FakeReferee(stored(**{pair_id: 0.9})), spec)
        assert not result.passed and pair_id in result.headline


def test_fewer_than_three_cleared_false_alarms_fails(pairs, spec, stored):
    result = checks.check_pairs(pairs, FakeReferee(stored(g021=0.01)), spec)
    assert not result.passed and "2 of 16" in result.headline


def test_the_compound_sentence_is_judged_once_against_both_sources_and_may_pass(pairs, spec, stored):
    g007, g053 = (next(p for p in pairs if p.pair_id == i) for i in ("g007", "g053"))
    usual = stored()

    def answer(sentence, document):
        return 0.9 if sentence == sentence_of(g007) else usual(sentence, document)
    gateway = FakeReferee(answer)
    result = checks.check_pairs(pairs, gateway, spec)
    assert result.passed
    asked = [document for sentence, document in gateway.asked if sentence == sentence_of(g007)]
    assert len(asked) == 1
    assert asked[0].split("\n\n", 1)[1] == "\n\n".join(g053.passages[:3] + g007.passages[:3])   # as cited: 7, 8


def test_pairs_with_a_model_error_fail_with_the_reason(pairs, spec, stored):
    usual, target = stored(), next(p for p in pairs if p.pair_id == "g001")
    result = checks.check_pairs(pairs, FakeReferee(
        lambda s, d: "HTTP 500: no room" if s == sentence_of(target) else usual(s, d)), spec)
    assert not result.passed and "g001" in result.headline and "HTTP 500: no room" in "\n".join(result.lines)


def test_pairs_without_their_passages_fail(pairs, spec, stored):
    broken = [replace(p, passages=[]) if p.pair_id == "g001" else p for p in pairs]
    result = checks.check_pairs(broken, FakeReferee(stored()), spec)
    assert not result.passed and "g001" in result.headline


# ---- distractor ----

def test_distractor_takes_the_57_rejected_bad_pairs_and_a_source_of_another_question(pairs):
    drawn = checks.with_distractors(pairs)
    assert [sum(p.group == group for p, _ in drawn) for group in ("bench", "older")] == [24, 33]
    for pair, other in drawn:
        assert pair.bad and pair.rejected
        assert other.question_id != pair.question_id and other.title != pair.title and other.passages
    assert drawn == checks.with_distractors(pairs)   # the same draw every time


@pytest.mark.parametrize("flips, passed", [(3, True), (4, False)])
def test_distractor_allows_three_flips(pairs, spec, flips, passed):
    drawn = [(p, o) for p, o in checks.with_distractors(pairs)
             if not checks.missing(p.statement, checks.shared_passages([p, o]), 5)][:flips]
    flipped = {(sentence_of(p), "\n\n".join(checks.shared_passages([p, o]))) for p, o in drawn}
    gateway = FakeReferee(lambda s, d: 0.9 if (s, d.split("\n\n", 1)[1]) in flipped else 0.05)
    result = checks.check_distractor(pairs, gateway, spec)
    assert result.passed is passed and f"{flips} of 57" in result.headline
    assert "picked for another sentence" in "\n".join(result.lines) and "easier" in "\n".join(result.lines)
    assert len(gateway.asked) == 57


def test_distractor_with_a_model_error_fails(pairs, spec):
    result = checks.check_distractor(pairs, FakeReferee(lambda s, d: "ConnectError: refused"), spec)
    assert not result.passed and "57" in result.headline


# ---- stored evals ----

REPORT = """# How does BM25 work?

- Context Recall [1]
- BM25 uses term frequency to rank documents [1].

It has 3 parameters [1]. The sources do not state who invented it [1].

BM25 was designed for whales [2].

## Sources
[1] A https://a/1
"""
PAGE = "BM25 uses term frequency to rank documents. It also applies saturation."


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}


@pytest.fixture
def evals(tmp_path):
    """runs/eval-a with one finished local run of the dev question bm25, judged under scoring 1."""
    runs = tmp_path / "runs"
    run, eval_dir = runs / "r1", runs / "eval-a"
    (run / "pages").mkdir(parents=True)
    eval_dir.mkdir()
    (run / "report.md").write_text(REPORT, encoding="utf-8")
    (run / "sources.json").write_text(json.dumps([{"index": n, "title": f"S{n}", "url": f"https://a/{n}"}
                                                  for n in (1, 2)]), encoding="utf-8")
    for n in (1, 2):
        (run / "pages" / f"{n}.txt").write_text(PAGE, encoding="utf-8")
    fields = {"question": "bm25", "mode": "local", "run": "1", "outcome": "ok", "run_id": "r1", "research_s": "60"}
    with (eval_dir / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fields))
        writer.writeheader()
        writer.writerow(fields)
    files = load_bench(V1).questions["dev"]
    (eval_dir / "manifest.json").write_text(json.dumps({
        "questions": ["bm25"], "runs": 1,
        "bench": {"version": 1, "split": "dev", "candidate": "qwen-9b", "candidate_key": "k",
                  "question_files": {name: sha256_file(ROOT / name) for name in files}}}), encoding="utf-8")
    v1 = load_bench(V1)
    question = next(q for name in files for q in load_questions(ROOT / name) if q.id == "bm25")
    summary = score_run(run, question, FakeReferee(lambda s, d: 0.05 if "whales" in s else 0.9),
                        "referee-minicheck", v1.referee)
    data = json.loads((run / "referee.json").read_text(encoding="utf-8"))
    data["summary"] = {**summary, "referee_sha256": v1.referee.sha256}
    (run / "referee.json").write_text(json.dumps(data), encoding="utf-8")
    return SimpleNamespace(runs=runs, run=run, eval_dir=eval_dir, tmp=tmp_path)


@pytest.fixture
def scorecard(evals):
    """The stored scorecard of eval-a, made by the check's own rebuild."""
    out = evals.tmp / "stored" / "scorecard.md"
    checks.rebuild_scorecard([evals.eval_dir], checks.load_spec(V1), {"r1": saved(evals)["summary"]}, out)
    return out


def saved(evals):
    return json.loads((evals.run / "referee.json").read_text(encoding="utf-8"))


def same(evals, scorecard):
    return checks.check_v1_same([evals.eval_dir], checks.load_spec(V1), scorecard, required=("eval-a",))


def test_v1_same_needs_all_three_v1_evals(evals, scorecard):
    assert checks.V1_EVALS == ("eval-20261212-223816-5d9520", "eval-20261213-162847-f7a825",
                               "eval-20261213-204818-4d7bb5")
    stored = (ROOT / "results" / "bench_v1_scorecard.csv").read_text(encoding="utf-8")
    assert all(name in stored for name in checks.V1_EVALS[1:])
    with pytest.raises(ValueError, match="5d9520.*f7a825.*4d7bb5"):
        checks.check_v1_same([evals.eval_dir], checks.load_spec(V1), scorecard)


def test_v1_same_reproduces_the_stored_verdicts_and_scorecard(evals, scorecard):
    before = snapshot(evals.runs)
    result = same(evals, scorecard)
    assert result.passed, result.lines
    assert snapshot(evals.runs) == before


@pytest.mark.parametrize("change", ["verdict", "p", "hash", "missing statement"])
def test_v1_same_fails_on_a_changed_stored_verdict(evals, scorecard, change):
    data = saved(evals)
    if change == "verdict":
        data["statements"][1]["verdict"] = "not_supported"
    elif change == "p":
        data["judgements"][1]["p_supported"] = 0.01
    elif change == "hash":
        data["summary"]["prompt_hash"] = "0" * 64
    else:
        del data["statements"][-1]
    (evals.run / "referee.json").write_text(json.dumps(data), encoding="utf-8")
    result = same(evals, scorecard)
    assert not result.passed and "r1" in "\n".join(result.lines)


def test_v1_same_reads_the_v1_file_kept_after_a_v2_rescore(evals, scorecard):
    (evals.run / "referee.json").rename(evals.run / "referee.scoring1.json")
    (evals.run / "referee.json").write_text('{"summary": {"scoring": 2}}', encoding="utf-8")
    assert same(evals, scorecard).passed


def test_v1_same_fails_when_the_scorecard_differs_or_names_another_eval(evals, scorecard):
    csv_file = scorecard.with_suffix(".csv")
    text = csv_file.read_text(encoding="utf-8")
    csv_file.write_text(text.replace("eval-a", "eval-b"), encoding="utf-8")
    result = same(evals, scorecard)
    assert not result.passed and "eval-b" in "\n".join(result.lines)
    csv_file.write_text(text, encoding="utf-8")
    scorecard.write_text(scorecard.read_text(encoding="utf-8") + "x", encoding="utf-8")
    result = same(evals, scorecard)
    assert not result.passed and "scorecard" in result.headline


def test_kinds_lists_labels_and_gaps_with_their_report_and_changes_nothing(evals):
    before = snapshot(evals.runs)
    held = len(checks.statements(REPORT))
    result = checks.check_kinds([evals.eval_dir], sentences=held)
    text = "\n".join(result.lines)
    assert result.passed and "1 label" in result.headline and "1 gap" in result.headline
    for sentence in ("Context Recall", "The sources do not state who invented it"):
        assert re.search(rf"eval-a, bm25 \(r1\).*{sentence}", text)
    assert "whales" not in text and "term frequency" not in text
    assert "Van" in text   # the script can't tell a claim from a label: Van reads the list
    assert snapshot(evals.runs) == before


@pytest.mark.parametrize("wrong", [None, 1])
def test_kinds_fails_unless_the_evals_hold_the_610_v1_sentences(evals, wrong):
    assert checks.V1_SENTENCES == 610
    held = len(checks.statements(REPORT))
    result = checks.check_kinds([evals.eval_dir], sentences=wrong and held + wrong)
    assert not result.passed and f"{held} sentences" in result.headline
    assert str(held + 1 if wrong else 610) in result.headline and "Context Recall" in "\n".join(result.lines)


@pytest.fixture
def dev_runs(evals):
    """runs/eval-qwen and runs/eval-gemma: bench v2 dev runs of the two candidates, each with one report."""
    dirs = []
    for name, candidate in (("eval-qwen", "qwen-9b"), ("eval-gemma", "gemma-e4b")):
        folder = evals.runs / name
        shutil.copytree(evals.eval_dir, folder)
        edit_bench(folder, version=2, candidate=candidate)
        dirs.append(folder)
    return dirs


def edit_bench(eval_dir, **change):
    path = eval_dir / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["bench"] |= change
    path.write_text(json.dumps(manifest), encoding="utf-8")


def test_kinds_dev_lists_the_two_dev_runs_in_its_own_file(dev_runs, tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    (out / "kinds.md").write_text("the v1 list", encoding="utf-8")
    assert checks.main(["kinds", "--dev", "--eval", *map(str, dev_runs)], out=out) == 0
    text = (out / "kinds-dev.md").read_text(encoding="utf-8")
    assert (out / "kinds.md").read_text(encoding="utf-8") == "the v1 list"
    assert "2 labels and 2 gaps listed from 2 local reports" in text and "Van" in text
    assert "610" not in text and "v1" not in text.split("prompt hash")[1]
    for name in ("eval-qwen", "eval-gemma"):
        assert re.search(rf"{name}, bm25 \(r1\).*Context Recall", text)
    assert "PASS kinds-dev" in capsys.readouterr().out


@pytest.mark.parametrize("change, reason", [({"split": "test"}, "dev"), ({"version": 1}, "bench v2"),
                                            ({"candidate": "qwen-9b"}, "gemma-e4b")])
def test_kinds_dev_needs_a_v2_dev_run_of_each_candidate(dev_runs, tmp_path, change, reason):
    edit_bench(dev_runs[1], **change)
    assert checks.main(["kinds", "--dev", "--eval", *map(str, dev_runs)], out=tmp_path) == 1
    text = (tmp_path / "kinds-dev.md").read_text(encoding="utf-8")
    assert "**FAIL**" in text and reason in text


# ---- the [pins] table ----

@pytest.fixture
def pinned_run(dev_runs):
    """A dev run whose manifest holds what the PC's would: the server, the tiers' models and the seed."""
    path = dev_runs[0] / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    models = {"local": "gemma-4-e4b-qat", "local-backup": "qwen3.5-9b", "referee-minicheck": "referee-minicheck",
              "referee": "referee"}
    manifest |= {"seed": 20261221, "tiers": {tier: {"model": model} for tier, model in models.items()},
                 "server": {"llama_cpp_build": "b7001-abc", "commands_resolved": {
                     model: f'"llama-server.exe" -m {model}.gguf --grammar "a\\b" --port ${{PORT}}'
                     for model in models.values()}}}

    def write(**change):
        path.write_text(json.dumps(manifest | change), encoding="utf-8")
        return dev_runs[0]
    write()
    return SimpleNamespace(path=dev_runs[0], write=write, manifest=manifest)


def test_pins_prints_a_table_that_a_frozen_spec_loads(pinned_run, tmp_path, capsys):
    before = snapshot(tmp_path)
    assert checks.main(["pins", "--eval", str(pinned_run.path)], out=tmp_path / "out") == 0
    printed = capsys.readouterr().out
    assert snapshot(tmp_path) == before and not (tmp_path / "out").exists()   # to the screen only
    assert printed.startswith("[pins]\n") and '"qwen3.5-9b" = ' in printed
    text = V2.read_text(encoding="utf-8").split("\n[pins]")[0]
    frozen = tmp_path / "frozen.toml"
    frozen.write_text(text + "\n" + printed, encoding="utf-8")
    spec, manifest = load_bench(frozen), pinned_run.manifest
    files = [name for split in ("dev", "test") for name in spec.questions[split]]
    assert spec.pins.question_files == {name: question_file_hash(ROOT / name) for name in files}
    assert set(spec.pins.commands) == {"gemma-4-e4b-qat", "qwen3.5-9b", "referee-minicheck"}   # not the chat referee
    assert pin_problems(spec, server=manifest["server"], seed=20261221, question_hashes=spec.pins.question_files,
                        tier_models={tier: table["model"] for tier, table in manifest["tiers"].items()}) == []


@pytest.mark.parametrize("change, reason", [
    ({"seed": 7}, "20261221"), ({"server": {}}, "llama_cpp_build"),
    ({"server": {"llama_cpp_build": "b1", "commands_resolved": {"qwen3.5-9b": "x"}}}, "gemma-4-e4b-qat"),
    ({"server": {"llama_cpp_build": "b1", "commands_resolved": {
        m: "x ${env.QWEN_DRAFT_ARGS}" for m in ("gemma-4-e4b-qat", "qwen3.5-9b", "referee-minicheck")}}},
     "start_llama_swap.ps1"),
    ({"bench": {"version": 1}}, "bench v2")])
def test_pins_prints_no_table_when_the_run_cannot_fill_it(pinned_run, tmp_path, capsys, change, reason):
    pinned_run.write(**change)
    assert checks.main(["pins", "--eval", str(pinned_run.path)], out=tmp_path / "out") == 1
    shown = capsys.readouterr()
    assert shown.out == "" and reason in shown.err and not (tmp_path / "out").exists()


@pytest.fixture
def rescore(evals):
    gguf = evals.tmp / "mini.gguf"
    gguf.write_bytes(b"gguf")
    manifest = json.loads((evals.eval_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["search"] = {"tavily_fallback": True, "snapshot": None}
    (evals.eval_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    spec = checks.load_spec(V2)
    spec.referee.sha256 = sha256_file(gguf)
    settings = Settings(runs_dir=evals.tmp / "log", model_server="llama-swap", tiers={
        "referee-minicheck": Tier("referee-minicheck", "local", "http://127.0.0.1:1234/v1", "referee-minicheck")})

    def run(answer=lambda s, d: 0.05 if "whales" in s else 0.9, questions=("bm25",)):
        return checks.rescore_dev(evals.eval_dir, spec, settings, FakeReferee(answer), questions=questions,
                                  env={"MINICHECK_GGUF": str(gguf)}, reloader=lambda *a: None,
                                  served=lambda url, model: str(gguf))
    return run


def test_rescore_dev_scores_a_copy_and_leaves_the_eval_alone(evals, rescore):
    before = snapshot(evals.runs)
    result = rescore()
    text = "\n".join(result.lines)
    assert result.passed and "bm25" in text and "facts right" in result.headline
    for part in ("qwen-9b", "Tavily fallback on", "1 question"):
        assert part in result.headline
    assert snapshot(evals.runs) == before


def test_rescore_dev_fails_when_judgements_are_missing_or_the_eval_is_no_dev_run(evals, rescore):
    assert not rescore(lambda s, d: "ConnectError: refused").passed   # transient: not judged
    assert not rescore(lambda s, d: "HTTP 400: bad request").passed   # final, but over the referee-failed limit
    manifest = json.loads((evals.eval_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["split"] = "test"
    (evals.eval_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="dev"):
        rescore()


@pytest.mark.parametrize("field, value, reason", [
    ("candidate", "gemma-e4b", "gemma-e4b"), ("search", {"tavily_fallback": False}, "Tavily fallback off"),
    ("search", None, "Tavily fallback off")])
def test_rescore_dev_refuses_another_candidate_or_the_run_without_tavily(evals, rescore, field, value, reason):
    manifest = json.loads((evals.eval_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"][field] = value
    (evals.eval_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match=reason):
        rescore()


@pytest.mark.parametrize("change", ["second question", "failed run", "hybrid only", "the bench's own"])
def test_rescore_dev_needs_a_local_report_for_every_dev_question(evals, rescore, change):
    summary = evals.eval_dir / "summary.csv"
    text = summary.read_text(encoding="utf-8")
    if change == "failed run":
        summary.write_text(text.replace(",ok,", ",error,"), encoding="utf-8")
    elif change == "hybrid only":
        summary.write_text(text.replace(",local,", ",hybrid,"), encoding="utf-8")
    questions = {"second question": ("bm25", "other"), "the bench's own": None}.get(change, ("bm25",))
    with pytest.raises(ValueError, match="1 of 25" if questions is None else "of [12] dev questions"):
        rescore(questions=questions)


# ---- the command ----

def test_the_command_writes_the_file_and_exits_0_or_1(evals, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(checks, "V1_SENTENCES", len(checks.statements(REPORT)))
    out = tmp_path / "out"
    assert checks.main(["kinds", "--eval", str(evals.eval_dir)], out=out) == 0
    assert "PASS" in capsys.readouterr().out and "PASS" in (out / "kinds.md").read_text(encoding="utf-8")
    (evals.run / "report.md").unlink()
    assert checks.main(["kinds", "--eval", str(evals.eval_dir)], out=out) == 1
    text = (out / "kinds.md").read_text(encoding="utf-8")
    assert "FAIL" in capsys.readouterr().out and "FAIL" in text and "PASS" not in text and "report.md" in text
    assert str(evals.tmp) not in text


def test_every_result_file_names_its_date_commit_and_prompt_hash(evals, tmp_path):
    checks.main(["kinds", "--eval", str(evals.eval_dir)], out=tmp_path)
    text = (tmp_path / "kinds.md").read_text(encoding="utf-8")
    assert date.today().isoformat() in text and prompt_hash_for(2) in text
    assert re.search(r"commit [0-9a-f]{40}", text)


@pytest.mark.parametrize("status, shown", [("", "at commit abc, "),
                                           (" M assistant/scoring.py", "at commit abc with uncommitted changes, ")])
def test_a_result_file_marks_uncommitted_changes(evals, tmp_path, monkeypatch, status, shown):
    asked = []
    monkeypatch.setattr(checks, "_git", lambda *args: asked.append(args) or (status if "status" in args else "abc"))
    checks.main(["kinds", "--eval", str(evals.eval_dir)], out=tmp_path)
    assert shown in (tmp_path / "kinds.md").read_text(encoding="utf-8")
    # the result files are tracked and rewritten by every check; they aren't what the check ran on
    assert ":(exclude)results/bench_v2_checks" in next(args for args in asked if "status" in args)


def test_an_interrupted_check_leaves_no_old_result(tmp_path, monkeypatch):
    (tmp_path / "pairs.md").write_text("**PASS**", encoding="utf-8")

    def interrupted(*args):
        raise KeyboardInterrupt
    monkeypatch.setattr(checks, "_run", interrupted)
    with pytest.raises(KeyboardInterrupt):
        checks.main(["pairs"], out=tmp_path)
    assert not (tmp_path / "pairs.md").exists()


def test_a_check_that_cannot_reach_the_referee_fails(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("MINICHECK_GGUF", raising=False)
    for name in ("pairs", "distractor"):
        assert checks.main([name], out=tmp_path) == 1
        assert "MINICHECK_GGUF is not set" in (tmp_path / f"{name}.md").read_text(encoding="utf-8")
        assert "FAIL" in capsys.readouterr().out


@pytest.mark.parametrize("text, shown", [
    (r"serves C:\Users\some one\models\a.gguf, not D:\models\b c\b.gguf; restart",
     "serves a.gguf, not b.gguf; restart"),
    (r"[Errno 2] No such file: 'C:\\Users\\someone\\runs\\r1\\report.md'", "[Errno 2] No such file: 'report.md'"),
    ("no file /home/someone/runs/r1/report.md", "no file report.md"),
    (r"folder C:\Users\someone", "folder ~"),
    ("could not read http://127.0.0.1:1234/upstream/m/props: HTTP 500", None),
    ("write to a.person@example.com now", "write to [email removed] now"),
])
def test_public_text_has_no_folder_and_no_email(text, shown):
    assert checks.public(text) == (text if shown is None else shown)
