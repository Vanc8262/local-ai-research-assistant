"""Calibration set for the referee: sampling, spot check, recall, agreement (no model, fake gateway)."""
import csv
import json
from types import SimpleNamespace

import pytest

from assistant.verify import CITATION_RE
from assistant.referee import PROMPT_VERSION
from assistant.calibration import (PAIR_FIELDS, agreement, judge_pairs, meets, recall, sample_pairs, spot_check)

PAGE = "Alpha is very fast indeed. Beta is slow. Gamma is blue."


def write_run(runs, run_id, claims, removed=()):
    """claims: list of (text, verdict) in the final report; removed: texts repair took out."""
    run = runs / run_id
    (run / "pages").mkdir(parents=True)
    body = " ".join(f"{t} [1]." for t, _ in claims)
    claims = [(" ".join(CITATION_RE.sub("", f"{t} [1].").split()), v) for t, v in claims]
    (run / "report.md").write_text(f"# Q\n\n{body}\n\n## Sources\n[1] S https://a/1\n", encoding="utf-8")
    (run / "sources.json").write_text(json.dumps([{"index": 1, "title": "S1", "url": "https://a/1"}]), encoding="utf-8")
    (run / "pages" / "1.txt").write_text(PAGE, encoding="utf-8")
    (run / "verification.json").write_text(json.dumps(
        {"claims": [{"text": t, "verdict": v, "citations": ["1"]} for t, v in claims]}), encoding="utf-8")
    if removed:
        orig = " ".join(f"{t} [1]." for t in [*[t for t, _ in claims], *removed])
        (run / "report.original.md").write_text(f"# Q\n\n{orig}\n\n## Sources\n[1] S https://a/1\n", encoding="utf-8")
        (run / "repair.json").write_text(json.dumps(
            {"changes": [{"action": "removed", "before": f"{t} [1].", "reason": "x"} for t in removed]}), encoding="utf-8")
    return run


def make_eval(tmp_path, name="eval-1", question="d1", n_runs=3):
    runs = tmp_path
    eval_dir = runs / name
    eval_dir.mkdir()
    rows = []
    for i in range(n_runs):
        rid = f"{name}-r{i}"
        write_run(runs, rid,
                  [(f"Alpha number {i} one is fast", "supported"), (f"Beta number {i} two is slow", "supported"),
                   (f"Gamma number {i} three is blue", "unsupported"), (f"Delta number {i} four is red", "partial")],
                  removed=[f"Epsilon number {i} five is green", f"Zeta number {i} six is grey"])
        rows.append({"question": question, "mode": "local", "run": i + 1, "run_id": rid, "outcome": "ok"})
    rows.append({"question": question, "mode": "local", "run": 9, "run_id": "bad", "outcome": "error"})
    with (eval_dir / "summary.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return eval_dir


def read(path):
    with path.open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def test_sample_refuses_test_questions(tmp_path):
    eval_dir = make_eval(tmp_path, question="t1")
    with pytest.raises(ValueError, match="t1"):
        sample_pairs([eval_dir], tmp_path / "o.csv", {"d1"}, runs_dir=tmp_path)


def test_sample_is_seeded_and_stratified(tmp_path):
    eval_dir = make_eval(tmp_path)
    a = sample_pairs([eval_dir], tmp_path / "a.csv", {"d1"}, n=9, runs_dir=tmp_path)
    b = sample_pairs([eval_dir], tmp_path / "b.csv", {"d1"}, n=9, runs_dir=tmp_path)
    assert [r["pair_id"] for r in a] == [r["pair_id"] for r in b]
    assert [r["statement"] for r in a] == [r["statement"] for r in b]
    assert len(a) == 9
    assert {"supported", "doubtful", "removed"} <= {r["stratum"] for r in a}
    assert all(r["run_id"] != "bad" for r in a)
    assert all(r["label"] == "" and r["labeller"] == "" for r in a)
    rows = read(tmp_path / "a.csv")
    assert tuple(rows[0]) == PAIR_FIELDS and rows[0]["source_url"] == "https://a/1"
    assert any("Epsilon" in r["statement"] for r in a if r["stratum"] == "removed")


def test_sample_tops_up_when_a_stratum_is_short(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=1)
    rows = sample_pairs([eval_dir], tmp_path / "o.csv", {"d1"}, n=6, runs_dir=tmp_path)
    assert len(rows) == 6
    assert len({r["pair_id"] for r in rows}) == 6


def labelled(n, **over):
    rows = [{"pair_id": f"p{i}", "label": "supported", "labeller": "claude", "referee_verdict": "supported"}
            for i in range(n)]
    for r in rows:
        r.update(over)
    return rows


def test_spot_check_blanks_labels(tmp_path):
    src = tmp_path / "l.csv"
    rows = [{f: "x" for f in PAIR_FIELDS} | {"pair_id": f"p{i}", "label": "supported", "labeller": "claude"}
            for i in range(40)]
    with src.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=PAIR_FIELDS)
        w.writeheader()
        w.writerows(rows)
    out = spot_check(src, tmp_path / "s.csv", n=25)
    assert len(out) == 25 and len({r["pair_id"] for r in out}) == 25
    assert all(r["label"] == "" and r["labeller"] == "" for r in read(tmp_path / "s.csv"))
    assert [r["pair_id"] for r in out] == [r["pair_id"] for r in spot_check(src, tmp_path / "s2.csv", n=25)]


def test_recall_excludes_unclear():
    rows = (labelled(8) + labelled(2, referee_verdict="not_supported")
            + labelled(3, label="unclear") + labelled(4, label="not_supported", referee_verdict="not_supported")
            + labelled(1, label="not_supported", referee_verdict="supported") + labelled(2, label=""))
    r = recall(rows)
    assert r["supported"][:2] == (8, 10) and r["not_supported"][:2] == (4, 5)
    assert r["unclear_labels"] == 3
    assert r["supported"][2][0] < 0.8 < r["supported"][2][1]


def spec_with(s=0.90, n=0.85):
    return SimpleNamespace(referee=SimpleNamespace(min_supported_recall=s, min_not_supported_recall=n))


def result(s, n):
    return {"supported": (round(s * 100), 100, None), "not_supported": (round(n * 100), 100, None), "unclear_labels": 0}


def test_meets_uses_spec_minimums():
    assert meets(result(0.92, 0.86), spec_with())
    assert not meets(result(0.92, 0.80), spec_with())
    assert not meets(result(0.85, 0.90), spec_with())
    assert not meets({"supported": (0, 0, None), "not_supported": (0, 0, None), "unclear_labels": 0}, spec_with())


def test_agreement_counts(tmp_path):
    def put(name, labels):
        p = tmp_path / name
        with p.open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=("pair_id", "label"))
            w.writeheader()
            w.writerows({"pair_id": k, "label": v} for k, v in labels.items())
        return p
    claude = put("c.csv", {"a": "supported", "b": "supported", "c": "not_supported", "d": "unclear", "e": "supported"})
    van = put("v.csv", {"a": "supported", "b": "not_supported", "c": "not_supported", "d": "", "z": "supported"})
    assert agreement(claude, van) == (2, 3)


def test_judge_pairs_reads_run_folder(tmp_path):
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    src = tmp_path / "l.csv"
    base = {f: "" for f in PAIR_FIELDS}
    rows = [base | {"pair_id": "p1", "run_id": "r1", "statement": "Alpha is fast", "index": "1", "label": "supported"},
            base | {"pair_id": "p2", "run_id": "r1", "statement": "Alpha is fast", "index": "7", "label": "not_supported"}]
    with src.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=PAIR_FIELDS)
        w.writeheader()
        w.writerows(rows)
    calls = []

    class GW:
        def ask(self, tier, messages, **kw):
            calls.append((tier, kw["private"]))
            return SimpleNamespace(content=json.dumps({"verdict": "supported", "quote": "Alpha is very fast indeed", "reason": "r"}), error="")
    before = sorted(p.name for p in (tmp_path / "r1").iterdir())
    out = judge_pairs(src, tmp_path, GW(), "referee")
    assert [r["referee_verdict"] for r in out] == ["supported", "not_supported"]
    assert calls == [("referee", True)]
    assert sorted(p.name for p in (tmp_path / "r1").iterdir()) == before


def test_judge_pairs_skips_unlabelled_normalises_and_rejects_bad_labels(tmp_path):
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    base = {f: "" for f in PAIR_FIELDS} | {"run_id": "r1", "statement": "Alpha is fast", "index": "1"}

    def put(labels):
        src = tmp_path / "l.csv"
        with src.open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=PAIR_FIELDS)
            w.writeheader()
            w.writerows(base | {"pair_id": f"p{i}", "label": lab} for i, lab in enumerate(labels))
        return src
    calls = []

    class GW:
        def ask(self, tier, messages, **kw):
            calls.append(1)
            return SimpleNamespace(content="", error="boom")
    out = judge_pairs(put([" Supported ", "", "unclear", "NOT_SUPPORTED"]), tmp_path, GW(), "referee")
    assert [r["label"] for r in out] == ["supported", "not_supported"]
    assert all(r["referee_error"] for r in out) and recall(out)["referee_errors"] == 2
    assert len(calls) == 4   # two rows, each asked twice (retry)
    with pytest.raises(ValueError, match="p1"):
        judge_pairs(put(["supported", "suported"]), tmp_path, GW(), "referee")


# --- the CLI: referee calibrate ------------------------------------------------------------------

from pathlib import Path

from assistant import __main__ as cli
from assistant import calibration
from assistant.bench_spec import BenchSpecError

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "evals" / "bench_v1.toml"
CONFIG = """
[assistant]
default_tier = "local"
runs_dir = "{runs}"

[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "gemma"

[tiers.referee]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "referee"
"""


def chat_referee_bench(tmp_path):
    """The real spec with a chat referee on REFEREE_GGUF and no GGUF hash: what these tests calibrate
    (the shipped spec pins the MiniCheck checker and its file hash)."""
    text = BENCH.read_text(encoding="utf-8").replace("frozen = true", "frozen = false")   # no pins, so not frozen
    start, end = text.index("[referee]"), text.index("[candidates.")
    text = text[:start] + (
        '[referee]\ntier = "referee"\ngguf_env = "REFEREE_GGUF"\nsha256 = ""\nprompt_version = 3\nprompt_hash = ""\n'
        'kind = "chat"\nchecker_format = ""\nchecker_context = ""\nthreshold = 0.5\nmax_referee_failed = 0.02\n'
        'min_supported_recall = 0.90\nmin_not_supported_recall = 0.85\n\n') + text[end:]
    path = tmp_path / "bench_chat_referee.toml"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def calibrate(tmp_path, monkeypatch):
    """A stand-in repo root, a cwd elsewhere, a referee GGUF, a fake served-file check and a fake
    judge_pairs that labels every pair as the referee would."""
    repo = tmp_path / "repo"
    (repo / "results").mkdir(parents=True)
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    gguf = tmp_path / "referee.gguf"
    gguf.write_bytes(b"GGUF referee")
    monkeypatch.setenv("REFEREE_GGUF", str(gguf))
    state = {"served": str(gguf), "judged": 0}

    def served(base_url, model):
        if isinstance(state["served"], Exception):
            raise state["served"]
        return state["served"]
    monkeypatch.setattr(cli, "served_model_path", served)

    def fake_judge(labelled, runs_dir, gateway, tier, pin=None):
        state["pin"] = pin
        state["labelled"] = labelled
        state["judged"] += 1
        return [{"label": "supported", "referee_verdict": "supported", "referee_error": ""},
                {"label": "not_supported", "referee_verdict": "not_supported", "referee_error": ""}]
    monkeypatch.setattr(calibration, "judge_pairs", fake_judge)
    config = tmp_path / "assistant.toml"
    config.write_text(CONFIG.format(runs=(tmp_path / "runs").as_posix()), encoding="utf-8")
    labelled = tmp_path / "labelled.csv"
    labelled.write_text(",".join(PAIR_FIELDS) + "\n", encoding="utf-8")

    default_bench = chat_referee_bench(tmp_path)

    def go(*words, bench=None):
        return cli.main(["--config", str(config), "referee", "calibrate", *words, "--bench",
                         str(bench or default_bench)])
    go.repo, go.state, go.labelled, go.elsewhere, go.tmp = repo, state, labelled, elsewhere, tmp_path
    return go


def test_calibrate_run_writes_the_report_the_scorecard_reads(calibrate):
    assert calibrate("run", str(calibrate.labelled)) == 0
    report = calibrate.repo / "results" / "calibration_v1_referee.md"   # what cmd_scorecard reads
    assert report.is_file() and "PASS" in report.read_text(encoding="utf-8")
    assert not (calibrate.elsewhere / "results").exists()


def test_calibrate_report_name_follows_the_spec_version(calibrate):
    spec = calibrate.tmp / "bench_v2.toml"
    spec.write_text(chat_referee_bench(calibrate.tmp).read_text(encoding="utf-8").replace("version = 1", "version = 2", 1), encoding="utf-8")
    assert calibrate("run", str(calibrate.labelled), bench=spec) == 0
    assert (calibrate.repo / "results" / "calibration_v2_referee.md").is_file()


def test_calibrate_sample_and_spot_default_to_the_repo_results(calibrate, monkeypatch):
    (calibrate.repo / "evals").mkdir()
    for name in ("research_questions", "heldout_questions"):   # the spec's dev files, from the repo root
        (calibrate.repo / "evals" / f"{name}.toml").write_text(f'[[question]]\nid = "{name}"\ntext = "q"\n',
                                                               encoding="utf-8")
    seen = []
    monkeypatch.setattr(calibration, "sample_pairs", lambda dirs, out, ids, **kw: seen.append(out) or [{}])
    monkeypatch.setattr(calibration, "spot_check", lambda labelled, out: seen.append(out) or [{}])
    assert calibrate("sample", "runs/eval-x") == 0
    assert calibrate("spot", str(calibrate.labelled)) == 0
    assert seen == [calibrate.repo / "results" / "calibration_v1.csv",
                    calibrate.repo / "results" / "calibration_v1_spot.csv"]


@pytest.mark.parametrize("action", ["run", "spot", "sample"])
def test_calibrate_refuses_a_scoring_2_spec(calibrate, capsys, action):
    spec = calibrate.tmp / "bench.toml"
    spec.write_text("scoring = 2\n" + chat_referee_bench(calibrate.tmp).read_text(encoding="utf-8"), encoding="utf-8")
    assert calibrate(action, str(calibrate.labelled), bench=spec) == 1
    out = capsys.readouterr().out
    assert "scoring 1's checks" in out and "scoring 1 spec" in out and len(out.strip().splitlines()) == 1
    assert calibrate.state["judged"] == 0


def test_calibrate_run_refuses_another_prompt(calibrate, capsys):
    spec = calibrate.tmp / "bench.toml"
    spec.write_text(BENCH.read_text(encoding="utf-8").replace("prompt_version = 3", "prompt_version = 4"),
                    encoding="utf-8")
    assert calibrate("run", str(calibrate.labelled), bench=spec) == 1
    assert "prompt version" in capsys.readouterr().out and calibrate.state["judged"] == 0


def test_calibrate_run_refuses_when_llama_swap_serves_another_file(calibrate, capsys):
    other = calibrate.tmp / "other.gguf"
    other.write_bytes(b"other")
    calibrate.state["served"] = str(other)
    assert calibrate("run", str(calibrate.labelled)) == 1
    assert "other.gguf" in capsys.readouterr().out and calibrate.state["judged"] == 0
    calibrate.state["served"] = BenchSpecError("could not read the served model file: ConnectError: refused")
    assert calibrate("run", str(calibrate.labelled)) == 1
    assert "refused" in capsys.readouterr().out and calibrate.state["judged"] == 0


def test_judge_pairs_marks_a_final_failure(tmp_path):
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    src = tmp_path / "l.csv"
    base = {f: "" for f in PAIR_FIELDS}
    with src.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=PAIR_FIELDS)
        w.writeheader()
        w.writerow(base | {"pair_id": "p1", "run_id": "r1", "statement": "Alpha is fast", "index": "1",
                           "label": "supported"})

    class GW:
        def ask(self, tier, messages, **kw):
            return SimpleNamespace(content="no verdict here", error="")
    (row,) = judge_pairs(src, tmp_path, GW(), "referee")
    assert row["referee_verdict"] == "unclear" and row["referee_failed"] is True and row["referee_error"]


# ---- dev/holdout split, holdout looks, saved verdicts (referee rework) ----

from assistant.calibration import (check_look, load_setups, read_looks, recall_at, record_look,  # noqa: E402
                                   split_pairs, write_verdicts)

SETUPS = """
[setups.minicheck]
tier = "referee"
gguf_env = "REFEREE_GGUF"
kind = "checker"
checker_format = "minicheck"
threshold = 0.62
referee_sha256 = "aa"

[setups.guardian]
tier = "referee"
gguf_env = "REFEREE_GGUF"
kind = "checker"
checker_format = "granite-guardian"
threshold = 0.5
referee_sha256 = "bb"
"""


def write_labels(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=PAIR_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return path


def mixed(n=40, prefix="p"):
    labels, strata = ("supported", "not_supported"), ("supported", "doubtful", "removed")
    return [{"pair_id": f"{prefix}{i:03d}", "label": labels[i % 2], "stratum": strata[i % 3], "statement": f"s{i}"}
            for i in range(n)]


def test_split_is_deterministic_disjoint_and_stratified(tmp_path):
    src = write_labels(tmp_path / "cal.csv", mixed(41))
    one = split_pairs(src, tmp_path / "d1.csv", tmp_path / "h1.csv")
    two = split_pairs(src, tmp_path / "d2.csv", tmp_path / "h2.csv")
    assert one["dev"]["sha256"] == two["dev"]["sha256"] and one["holdout"]["sha256"] == two["holdout"]["sha256"]
    dev, hold = read(tmp_path / "d1.csv"), read(tmp_path / "h1.csv")
    assert not {r["pair_id"] for r in dev} & {r["pair_id"] for r in hold} and len(dev) + len(hold) == 41
    for label in ("supported", "not_supported"):
        for stratum in ("supported", "doubtful", "removed"):
            cell = [r for r in mixed(41) if r["label"] == label and r["stratum"] == stratum]
            in_dev = [r for r in dev if r["label"] == label and r["stratum"] == stratum]
            assert len(in_dev) == len(cell) // 2 and cell   # every cell on both sides
    assert one["dev"]["pairs"] == len(dev) and one["holdout"]["not_supported"] == sum(
        r["label"] == "not_supported" for r in hold)


def test_split_sends_every_extra_pair_to_the_holdout_and_refuses_clashing_ids(tmp_path):
    src = write_labels(tmp_path / "cal.csv", mixed(20))
    extra = write_labels(tmp_path / "extra.csv", mixed(6, prefix="x"))
    record = split_pairs(src, tmp_path / "d.csv", tmp_path / "h.csv", extra=extra)
    hold = {r["pair_id"] for r in read(tmp_path / "h.csv")}
    assert {f"x{i:03d}" for i in range(6)} <= hold
    assert record["holdout"]["pairs"] == 20 - record["dev"]["pairs"] + 6
    assert not any(r["pair_id"].startswith("x") for r in read(tmp_path / "d.csv"))
    clash = write_labels(tmp_path / "clash.csv", mixed(2))
    with pytest.raises(ValueError, match="both files"):
        split_pairs(src, tmp_path / "d.csv", tmp_path / "h.csv", extra=clash)


def test_holdout_looks_are_limited(tmp_path):
    log = tmp_path / "looks.csv"
    check_look([], 1)
    with pytest.raises(ValueError, match="next holdout look is 1"):
        check_look([], 2)
    record_look(log, {"look": 1, "setup_hash": "A"})
    record_look(log, {"look": 1, "setup_hash": "B"})
    looks = read_looks(log)
    with pytest.raises(ValueError, match="next holdout look is 2"):
        check_look(looks, 1)   # no new setup can be added to a look already taken
    check_look(looks, 2)
    record_look(log, {"look": 2, "setup_hash": "C"})
    for bad in (1, 2, 3):
        with pytest.raises(ValueError, match="all 2 holdout looks"):
            check_look(read_looks(log), bad)


def test_load_setups(tmp_path):
    path = tmp_path / "frozen_setups.toml"
    path.write_text(SETUPS, encoding="utf-8")
    setups = load_setups(path)
    assert [s["name"] for s in setups] == ["minicheck", "guardian"]
    assert setups[1]["pin"].checker_format == "granite-guardian" and setups[0]["pin"].threshold == 0.62
    path.write_text(SETUPS.replace('referee_sha256 = "aa"', 'referee_sha256 = ""'), encoding="utf-8")
    with pytest.raises(ValueError, match="sha256"):
        load_setups(path)
    path.write_text("[setups.x]\ntier = 'referee'\n", encoding="utf-8")
    with pytest.raises(ValueError, match="lacks"):
        load_setups(path)


def test_recall_at_another_threshold_from_saved_probabilities(tmp_path):
    rows = [{"label": "supported", "referee_verdict": "supported", "referee_p": 0.7, "referee_missing": ""},
            {"label": "supported", "referee_verdict": "not_supported", "referee_p": 0.9, "referee_missing": "3.5"},
            {"label": "not_supported", "referee_verdict": "supported", "referee_p": 0.6, "referee_missing": ""},
            {"label": "not_supported", "referee_verdict": "unclear", "referee_p": "", "referee_missing": ""}]
    at_low, at_high = recall_at(rows, 0.5), recall_at(rows, 0.65)
    assert at_low["supported"][:2] == (1, 2) and at_low["not_supported"][:2] == (0, 2)
    assert at_high["supported"][:2] == (1, 2) and at_high["not_supported"][:2] == (1, 2)
    write_verdicts(tmp_path / "v.csv", rows)
    saved = read(tmp_path / "v.csv")
    assert recall_at(saved, 0.65)["not_supported"][:2] == (1, 2)   # works from the CSV's strings too


def fake_git(dirty=""):
    """_git as a clean repo where every file is tracked, at commit abc123 (dirty: porcelain output)."""
    def git(*a):
        if a[:1] == ("rev-parse",):
            return "abc123"
        if a[:1] == ("status",):
            return dirty
        if a[:1] == ("ls-files",):
            return a[-1]
        return ""
    return git


def holdout_ready(calibrate, monkeypatch, n=12):
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    src = write_labels(calibrate.repo / "results" / "cal.csv", mixed(n))
    assert calibrate("split", str(src)) == 0
    rework = calibrate.repo / "results" / "referee_rework"
    sha = cli_mod.sha256_file(__import__("pathlib").Path(__import__("os").environ["REFEREE_GGUF"]))
    (rework / "frozen_setups.toml").write_text(
        SETUPS.replace('"aa"', f'"{sha}"').replace('"bb"', f'"{sha}"'), encoding="utf-8")
    return rework, calibrate.repo / "results" / "cal_holdout.csv"


def test_cli_split_once_and_the_v1_holdout_is_never_looked_at(calibrate, monkeypatch):
    rework, holdout = holdout_ready(calibrate, monkeypatch)
    assert calibrate("split", str(holdout.with_name("cal.csv"))) == 1                     # the split is made once
    record = json.loads((rework / "split.json").read_text(encoding="utf-8"))
    assert record["holdout"]["file"] == str(holdout)
    for look in ((), ("--look", "1"), ("--look", "2")):                                  # retired: round v2 looks only
        assert calibrate("run", str(holdout), "--split", "holdout", *look) == 1
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


def test_cli_dev_run_writes_verdicts_and_keeps_holdout_pairs_out(calibrate, monkeypatch):
    rework, holdout = holdout_ready(calibrate, monkeypatch)
    dev = holdout.with_name("cal_dev.csv")
    assert calibrate("run", str(dev), "--split", "dev", "--look", "1") == 1
    assert calibrate("run", str(dev), "--split", "dev", "--kind", "checker", "--checker-format", "granite-guardian") == 0
    assert (rework / "calibration_v1_referee_dev_granite-guardian_verdicts.csv").is_file()
    assert "granite-guardian" in (rework / "calibration_v1_referee_dev_granite-guardian.md").read_text(encoding="utf-8")
    assert not (rework / "holdout_looks.csv").exists()
    assert calibrate("run", str(dev), "--split", "dev", "--kind", "checker") == 1        # checker needs a format
    judged = calibrate.state["judged"]
    assert calibrate("run", str(holdout), "--split", "dev") == 1                         # holdout pairs, no look
    assert calibrate("run", str(holdout.with_name("cal.csv"))) == 1                     # the full set holds them too
    assert calibrate.state["judged"] == judged


# --- the question as checker context (v2, F3) ---------------------------------------------------

def test_pairs_carry_the_question_text(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=1)
    rows = sample_pairs([eval_dir], tmp_path / "s.csv", {"d1"}, n=4, runs_dir=tmp_path)
    assert "question_text" in PAIR_FIELDS and rows and all(r["question_text"] == "Q" for r in rows)


def test_judge_pairs_passes_the_question_text(tmp_path, monkeypatch):
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    base = {f: "" for f in PAIR_FIELDS} | {"run_id": "r1", "statement": "Alpha is fast", "index": "1",
                                          "label": "supported"}
    src = tmp_path / "l.csv"
    fields = [f for f in PAIR_FIELDS if f != "question_text"]   # a v1 split file has no question_text
    with src.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=[*fields, "question_text"])
        w.writeheader()
        w.writerows([base | {"pair_id": "p1", "question_text": "Is alpha fast?"}, base | {"pair_id": "p2"}])
    seen = []

    def fake(statement, index, source, text, gateway, tier, pin=None, question=""):
        seen.append(question)
        return SimpleNamespace(verdict="supported", referee_failed=False, p_supported=None, missing=None,
                               reason="", referee_error="")
    monkeypatch.setattr(calibration, "judge", fake)
    judge_pairs(src, tmp_path, None, "referee")
    assert seen == ["Is alpha fast?", "Q"]   # blank: the run report's title, which is the question


def test_load_setups_reads_an_optional_checker_context(tmp_path):
    path = tmp_path / "frozen_setups.toml"
    path.write_text(SETUPS.replace('threshold = 0.62', 'threshold = 0.62\nchecker_context = "doc_prefix"'),
                    encoding="utf-8")
    setups = load_setups(path)
    assert setups[0]["pin"].checker_context == "doc_prefix" and setups[1]["pin"].checker_context == ""


def test_cli_dev_run_takes_a_checker_context(calibrate, monkeypatch):
    rework, holdout = holdout_ready(calibrate, monkeypatch)
    dev = holdout.with_name("cal_dev.csv")
    assert calibrate("run", str(dev), "--split", "dev", "--kind", "checker", "--checker-format", "minicheck",
                     "--checker-context", "claim_prefix") == 0
    assert calibrate.state["pin"].checker_context == "claim_prefix"
    assert (rework / "calibration_v1_referee_dev_minicheck_claim_prefix_verdicts.csv").is_file()
    assert calibrate("run", str(dev), "--split", "dev", "--kind", "checker", "--checker-format", "minicheck",
                     "--checker-context", "both") == 1
    assert calibrate("run", str(holdout), "--split", "holdout", "--look", "1", "--checker-context",
                     "doc_prefix") == 1


# ---- question text from the question definitions, and the context guard (v2 fix round 1) ----

def _pairs_file(tmp_path, rows):
    src = tmp_path / "l.csv"
    fields = [f for f in PAIR_FIELDS if f != "question_text"]   # a v1 dev/holdout file has no question_text
    base = {f: "" for f in fields} | {"run_id": "r1", "statement": "Alpha is fast", "index": "1", "label": "supported"}
    with src.open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=fields)
        w.writeheader()
        w.writerows(base | r for r in rows)
    return src


def _fake_judge(monkeypatch, seen):
    def fake(statement, index, source, text, gateway, tier, pin=None, question=""):
        seen.append(question)
        return SimpleNamespace(verdict="supported", referee_failed=False, p_supported=None, missing=None,
                               reason="", referee_error="")
    monkeypatch.setattr(calibration, "judge", fake)


def test_question_text_comes_from_the_definitions_by_id(tmp_path, monkeypatch):
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    src = _pairs_file(tmp_path, [{"pair_id": "p1", "question": "bm25"}, {"pair_id": "p2", "question": "nope"}])
    seen = []
    _fake_judge(monkeypatch, seen)
    rows = judge_pairs(src, tmp_path, None, "referee", questions={"bm25": "What is BM25?"})
    assert seen == ["What is BM25?", "Q"]   # unknown id: the report title, last resort
    assert [r["question_source"] for r in rows] == ["definitions", "report_title"]


def test_judge_pairs_judges_unclear_labels_only_when_asked(tmp_path, monkeypatch):
    # the real judge_pairs with a stub judge (no model, no gateway): a v3 look judges adjudicated-unclear pairs
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    src = _pairs_file(tmp_path, [{"pair_id": "w001", "label": "supported"}, {"pair_id": "w002", "label": "not_supported"},
                                 {"pair_id": "w003", "label": "unclear"}, {"pair_id": "w004", "label": ""}])
    seen = []
    _fake_judge(monkeypatch, seen)
    rows = judge_pairs(src, tmp_path, None, "referee", questions={}, judge_unclear=True)
    assert [r["pair_id"] for r in rows] == ["w001", "w002", "w003"] and len(seen) == 3   # blank: never judged
    assert rows[2]["label"] == "unclear" and rows[2]["referee_verdict"] == "supported"
    assert all(r["referee_failed"] is False and "referee_seconds" in r for r in rows)
    seen.clear()
    assert [r["pair_id"] for r in judge_pairs(src, tmp_path, None, "referee", questions={})] == ["w001", "w002"]
    assert len(seen) == 2


def test_the_repo_definitions_cover_and_agree_with_the_v1_files():
    from assistant.calibration import question_definitions
    defs = question_definitions()
    results = Path(calibration.__file__).resolve().parent.parent / "results"
    for name in ("calibration_v1.csv", "calibration_v1_extra.csv"):
        for r in read(results / name):
            assert defs[r["question"]] == r["question_text"], (name, r["pair_id"])
    for name in ("calibration_v1_dev.csv", "calibration_v1_holdout.csv"):
        assert {r["question"] for r in read(results / name)} <= set(defs), name


def test_a_checker_context_with_no_question_text_raises_before_any_model_call(tmp_path, monkeypatch):
    (tmp_path / "r2").mkdir()   # no report, so no title either
    src = _pairs_file(tmp_path, [{"pair_id": "p1", "question": "x", "run_id": "r2"}])
    seen = []
    _fake_judge(monkeypatch, seen)
    pin = SimpleNamespace(checker_context="doc_prefix")
    with pytest.raises(ValueError, match="p1"):
        judge_pairs(src, tmp_path, None, "referee", pin, questions={})
    assert seen == []


# ---- v2 sampling and holdout bookkeeping (referee calibration v2, Task 6) ----

from assistant.calibration import (agreement_pairs, cohen_kappa, run_metrics,  # noqa: E402
                                   blind_sheet, recall_distinct, sample_distinct, seal_holdout,
                                   sentence_key, sentences_in)


def shared_eval(tmp_path, name="eval-s", runs=3):
    """An eval whose runs all write the same four sentences, so a sentence comes up in several pairs."""
    eval_dir = tmp_path / name
    eval_dir.mkdir()
    rows = []
    for i in range(runs):
        rid = f"{name}-r{i}"
        write_run(tmp_path, rid, [("Alpha one is fast", "supported"), ("Beta two is slow", "supported"),
                                  ("Gamma three is blue", "unsupported"), (f"Own sentence {i} here", "partial")],
                  removed=["Epsilon five is green"])
        rows.append({"question": "d1", "mode": "local", "run": i + 1, "run_id": rid, "outcome": "ok"})
    with (eval_dir / "summary.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return eval_dir


def test_sentence_key_ignores_citations_case_spacing_and_tails():
    assert sentence_key("Alpha  is FAST [1], [2] .") == sentence_key("alpha is fast.") == "alpha is fast"
    assert sentence_key('Top layers are "sparse" , with links [3] .') == 'top layers are "sparse", with links'
    assert sentence_key("Alpha is fast") != sentence_key("Alpha is slow")


def test_the_v1_files_hold_163_distinct_sentences():
    results = Path(calibration.__file__).resolve().parent.parent / "results"
    keys = sentences_in([results / "calibration_v1_dev.csv", results / "calibration_v1_holdout.csv"])
    assert len(keys) == 163
    assert keys == sentences_in([results / "calibration_v1.csv", results / "calibration_v1_extra.csv"])


def test_sample_distinct_excludes_and_keeps_one_pair_per_sentence(tmp_path):
    eval_dir = shared_eval(tmp_path)
    old = write_labels(tmp_path / "old.csv", [{"pair_id": "p001", "statement": "ALPHA one is fast [4] ."}])
    out = tmp_path / "v2.csv"
    rows = sample_distinct([eval_dir], out, {"d1"}, [old], n=50, runs_dir=tmp_path)
    keys = [sentence_key(r["statement"]) for r in rows]
    assert len(keys) == len(set(keys)) == 6          # beta, gamma, epsilon and the three own sentences
    assert "alpha one is fast" not in keys
    assert [r["pair_id"] for r in rows] == [f"v{i:03d}" for i in range(1, 7)]
    saved = read(out)
    assert tuple(saved[0]) == PAIR_FIELDS and saved[0]["question_text"] == "Q"
    again = sample_distinct([eval_dir], tmp_path / "v2b.csv", {"d1"}, [old], n=50, runs_dir=tmp_path)
    assert [(r["pair_id"], r["run_id"], r["statement"]) for r in again] == \
        [(r["pair_id"], r["run_id"], r["statement"]) for r in rows]        # seeded
    with pytest.raises(ValueError, match="not dev questions: t1"):
        sample_distinct([make_eval(tmp_path, name="eval-t", question="t1")], tmp_path / "t.csv", {"d1"}, [],
                        runs_dir=tmp_path)


def test_sample_distinct_keeps_the_strata_draw(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=3)
    rows = sample_distinct([eval_dir], tmp_path / "v2.csv", {"d1"}, [], n=9, runs_dir=tmp_path)
    assert len(rows) == 9 and {r["stratum"] for r in rows} == {"supported", "doubtful", "removed"}
    assert sum(r["stratum"] == "removed" for r in rows) == 3


def test_sample_distinct_appends_new_sentences_with_new_ids(tmp_path):
    eval_dir = shared_eval(tmp_path)
    out = tmp_path / "v2.csv"
    first = sample_distinct([eval_dir], out, {"d1"}, [], n=3, runs_dir=tmp_path)
    before = out.read_bytes()
    with pytest.raises(ValueError, match="append"):
        sample_distinct([eval_dir], out, {"d1"}, [], n=3, runs_dir=tmp_path)
    assert out.read_bytes() == before
    more = sample_distinct([eval_dir], out, {"d1"}, [], n=3, runs_dir=tmp_path, append=True)
    assert out.read_bytes().startswith(before)                                # earlier rows untouched
    assert [r["pair_id"] for r in more] == ["v004", "v005", "v006"]
    every = read(out)
    assert len(every) == 6 and len({sentence_key(r["statement"]) for r in every}) == 6
    with pytest.raises(ValueError, match="160"):
        sample_distinct([eval_dir], out, {"d1"}, [], n=155, runs_dir=tmp_path, append=True)
    assert len(read(out)) == 6


def v1_dev_files(results):
    """Stand-in v1 dev files (the 210 v1 pairs that are all dev in v2)."""
    write_labels(results / "calibration_v1_dev.csv",
                 [{"pair_id": "p001", "statement": "Old one", "label": "supported"},
                  {"pair_id": "p002", "statement": "Old two", "label": "not_supported"}])
    write_labels(results / "calibration_v1_holdout.csv",
                 [{"pair_id": "x001", "statement": "Old three", "label": "supported"}])
    return [results / "calibration_v1_dev.csv", results / "calibration_v1_holdout.csv"]


def v2_rows(n=6):
    labels = ("supported", "not_supported", "unclear")
    return [{"pair_id": f"v{i:03d}", "statement": f"New sentence {i}", "label": labels[i % 3], "run_id": "r",
             "index": "1"} for i in range(1, n + 1)]


def test_seal_records_the_holdout_and_refuses_bad_files(tmp_path):
    dev = v1_dev_files(tmp_path)
    good = write_labels(tmp_path / "h.csv", v2_rows())
    record = seal_holdout(good, dev, name="results/h.csv")
    hold = record["holdout"]
    assert hold["file"] == "results/h.csv" and hold["sha256"] == calibration._sha256(good)
    assert (hold["pairs"], hold["supported"], hold["not_supported"], hold["unclear"], hold["distinct_sentences"]) \
        == (6, 2, 2, 2, 6)
    assert record["round"] == "v2" and record["dev"]["pairs"] == 3
    cases = {"blank": [{"label": ""}], "nope": [{"label": "maybe"}],
             "repeat": [{"statement": "new SENTENCE 1 [2] ."}], "v1": [{"statement": "Old two."}]}
    for case, (change,) in cases.items():
        rows = v2_rows()
        rows[3] = rows[3] | change
        bad = write_labels(tmp_path / f"{case}.csv", rows)
        with pytest.raises(ValueError, match="v004"):
            seal_holdout(bad, dev)


def test_recall_per_distinct_sentence_counts_the_first_pair_of_each():
    rows = [{"pair_id": "p2", "statement": "A [1].", "label": "supported", "referee_verdict": "not_supported"},
            {"pair_id": "p1", "statement": "a", "label": "supported", "referee_verdict": "supported"},
            {"pair_id": "p3", "statement": "B", "label": "not_supported", "referee_verdict": "not_supported"},
            {"pair_id": "p4", "statement": "B .", "label": "not_supported", "referee_verdict": "supported"}]
    per_pair, per_sentence = recall(rows), recall_distinct(rows)
    assert per_pair["supported"][:2] == (1, 2) and per_pair["not_supported"][:2] == (1, 2)
    assert per_sentence["supported"][:2] == (1, 1) and per_sentence["not_supported"][:2] == (1, 1)


def test_blind_sheet_has_sentence_question_and_passages_only(tmp_path):
    write_run(tmp_path, "r1", [("Alpha is very fast", "supported")])
    rows = [{"pair_id": f"v{i:03d}", "question": "d1", "question_text": "Is alpha fast?", "run_id": "r1",
             "statement": f"Alpha is very fast {i}", "index": "1", "stratum": "removed", "source_title": "S1",
             "label": "not_supported", "labeller": "claude", "note": "**secret** evidence"} for i in range(30)]
    src = write_labels(tmp_path / "h.csv", rows)
    (tmp_path / "r1" / "pages" / "1.txt").write_text("Alpha is **very** fast indeed. " + PAGE, encoding="utf-8")
    out = tmp_path / "blind.csv"
    picked = blind_sheet(src, tmp_path, out, n=20)
    saved = read(out)
    assert len(saved) == 20 and len({r["pair_id"] for r in saved}) == 20
    assert all(r["label"] == r["labeller"] == r["note"] == r["stratum"] == "" for r in saved)
    assert [r["pair_id"] for r in picked] == [r["pair_id"] for r in blind_sheet(src, tmp_path, tmp_path / "b2.csv")]
    md = out.with_name("blind_passages.md").read_text(encoding="utf-8")
    assert md.count("\n## v") == 20 and "Is alpha fast?" in md and "Alpha is very fast indeed" in md
    assert "**" not in md and "secret" not in md and "not_supported\n" not in md and "claude" not in md
    assert "removed" not in md


# --- the CLI in round v2 ---

def v2_repo(calibrate, monkeypatch, rows=None):
    """A stand-in repo with the v1 dev files, a labelled v2 holdout, a clean git tree and frozen v2 setups."""
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    results = calibrate.repo / "results"
    v1_dev_files(results)
    holdout = write_labels(results / "calibration_v2_holdout.csv", rows or v2_rows())
    rework = results / "referee_rework_v2"
    rework.mkdir()
    sha = cli_mod.sha256_file(Path(__import__("os").environ["REFEREE_GGUF"]))
    (rework / "frozen_setups.toml").write_text(
        SETUPS.replace('"aa"', f'"{sha}"').replace('"bb"', f'"{sha}"').replace(
            'threshold = 0.62', 'threshold = 0.62\nchecker_context = "doc_prefix"').replace(
            'checker_format = "granite-guardian"', 'checker_format = "granite-guardian"\nchecker_context = ""') +
        f'\n[setups.qwen]\ntier = "referee"\ngguf_env = "REFEREE_GGUF"\nkind = "chat"\nchecker_format = ""\n'
        f'threshold = 0.5\nreferee_sha256 = "{sha}"\n', encoding="utf-8")
    return rework, holdout


def test_cli_v2_seal_once_then_holdout_looks(calibrate, monkeypatch, capsys):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    v1_rework = calibrate.repo / "results" / "referee_rework"
    assert calibrate("seal", str(holdout)) == 1                                           # round v2 only
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1   # not sealed
    assert calibrate("seal", str(holdout), "--round", "v2") == 0
    record = json.loads((rework / "holdout.json").read_text(encoding="utf-8"))
    assert record["holdout"]["file"] == "results/calibration_v2_holdout.csv" and record["holdout"]["pairs"] == 6
    assert calibrate("seal", str(holdout), "--round", "v2") == 1                          # sealed once
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "2") == 1
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1",
                     "--threshold", "0.3") == 1
    assert calibrate.state["judged"] == 0
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 0
    assert calibrate.state["judged"] == 3                                                 # every frozen setup
    assert calibrate.state["pin"].kind == "chat"
    looks = read(rework / "holdout_looks.csv")
    assert [r["setup"] for r in looks] == ["minicheck", "guardian", "qwen"]
    report = (rework / "holdout_look1_minicheck.md").read_text(encoding="utf-8")
    assert "per distinct sentence" in report and "doc_prefix" in report
    assert read(rework / "holdout_look1_qwen_verdicts.csv")[0]["split"] == "holdout"
    assert not v1_rework.exists()                                                         # v1 files untouched
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "2") == 0
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "3") == 1
    assert calibrate.state["judged"] == 6


def test_cli_v2_reseal_replaces_the_seal_before_any_look(calibrate, monkeypatch):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    reseal = ("seal", str(holdout), "--round", "v2", "--reseal")
    assert calibrate(*reseal) == 1                                                        # nothing sealed yet
    assert calibrate("seal", str(holdout), "--round", "v2") == 0
    first = json.loads((rework / "holdout.json").read_text(encoding="utf-8"))
    assert "resealed_from" not in first
    assert calibrate("seal", str(holdout), "--round", "v2") == 1                          # plain seal still refuses
    holdout.write_text(holdout.read_text(encoding="utf-8").replace("not_supported", "supported", 1), encoding="utf-8")
    assert calibrate(*reseal) == 0
    second = json.loads((rework / "holdout.json").read_text(encoding="utf-8"))
    assert second["resealed_from"] == [first["holdout"]] and second["holdout"]["sha256"] != first["holdout"]["sha256"]
    holdout.write_text(holdout.read_text(encoding="utf-8").replace("unclear", "supported", 1), encoding="utf-8")
    assert calibrate(*reseal) == 0
    third = json.loads((rework / "holdout.json").read_text(encoding="utf-8"))
    assert third["resealed_from"] == [first["holdout"], second["holdout"]]
    calibration.record_look(rework / "holdout_looks.csv", {"look": 1})
    assert calibrate(*reseal) == 1                                                        # a look is logged
    assert json.loads((rework / "holdout.json").read_text(encoding="utf-8")) == third


def test_cli_v2_holdout_refusals_before_judging(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    rework, holdout = v2_repo(calibrate, monkeypatch)
    assert calibrate("seal", str(holdout), "--round", "v2") == 0
    capsys.readouterr()
    monkeypatch.setattr(cli_mod, "_git", fake_git(dirty=" M assistant/referee.py"))
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    assert "clean git tree" in capsys.readouterr().out
    monkeypatch.setattr(cli_mod, "_git", lambda *a: "" if a[:1] == ("ls-files",) else fake_git()(*a))
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    assert "committed" in capsys.readouterr().out
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    text = (rework / "frozen_setups.toml").read_text(encoding="utf-8")
    (rework / "frozen_setups.toml").write_text(text.replace(text.split('referee_sha256 = "')[1][:64], "c" * 64, 1),
                                               encoding="utf-8")
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    assert "not the file" in capsys.readouterr().out                    # (moved here from the retired v1 look)
    (rework / "frozen_setups.toml").write_text(text, encoding="utf-8")
    holdout.write_text(holdout.read_text(encoding="utf-8") + "v999,x\n", encoding="utf-8")
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    assert "not the holdout recorded in holdout.json" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


def test_cli_v2_seal_refuses_unlabelled_repeated_or_v1_sentences(calibrate, monkeypatch, capsys):
    rows = v2_rows()
    rows[1]["statement"] = "old ONE [2] ."
    rework, holdout = v2_repo(calibrate, monkeypatch, rows)
    assert calibrate("seal", str(holdout), "--round", "v2") == 1
    assert "v002" in capsys.readouterr().out and not (rework / "holdout.json").exists()


def test_cli_v2_dev_runs_take_only_v1_pairs(calibrate, monkeypatch, capsys):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    results = calibrate.repo / "results"
    dev = results / "calibration_v1_dev.csv"
    every = write_labels(calibrate.tmp / "all_v1.csv", read(dev) + read(results / "calibration_v1_holdout.csv"))
    assert calibrate("run", str(every), "--round", "v2") == 1                              # needs --split
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "dev") == 1          # sealed or not
    assert "v001" in capsys.readouterr().out and calibrate.state["judged"] == 0
    assert calibrate("run", str(every), "--round", "v2", "--split", "dev", "--kind", "checker",
                     "--checker-format", "minicheck", "--checker-context", "claim_prefix") == 0
    assert calibrate.state["pin"].checker_context == "claim_prefix"
    report = rework / "dev_referee_minicheck_claim_prefix.md"
    assert "per distinct sentence" in report.read_text(encoding="utf-8")
    assert (rework / "dev_referee_minicheck_claim_prefix_verdicts.csv").is_file()
    # the v1 holdout is dev now: v1's split.json refuses it in round v1 only
    v1_hold = results / "calibration_v1_holdout.csv"
    (results / "referee_rework").mkdir()
    (results / "referee_rework" / "split.json").write_text(
        json.dumps({"holdout": {"file": str(v1_hold)}}), encoding="utf-8")
    assert calibrate("run", str(v1_hold), "--split", "dev") == 1
    assert calibrate("split", str(dev), "--round", "v2") == 1


# --- fix round 1: no v2 holdout pair is judged outside a look; dev is all 210 v1 pairs ---

def test_cli_v2_dev_with_no_csv_reads_both_v1_files_as_one_set(calibrate, monkeypatch):
    rework, _ = v2_repo(calibrate, monkeypatch)
    results = calibrate.repo / "results"
    assert calibrate("run", "--round", "v2", "--split", "dev", "--kind", "checker",
                     "--checker-format", "minicheck") == 0
    assert [Path(p).name for p in calibrate.state["labelled"]] == ["calibration_v1_dev.csv",
                                                                    "calibration_v1_holdout.csv"]
    assert calibrate.state["judged"] == 1                                                 # one run, one report
    assert (rework / "dev_referee_minicheck.md").is_file()
    assert calibrate("run", "--split", "dev") == 2                                         # v1 needs the CSV
    assert calibrate("run", "--round", "v2", "--split", "holdout", "--look", "1") == 2     # a look names its CSV
    for name in ("calibration_v1_dev.csv", "calibration_v1_holdout.csv"):
        assert read(results / name)                                                       # read, never rewritten


def test_judge_pairs_reads_several_files_as_one_set(tmp_path, monkeypatch):
    seen = []
    _fake_judge(monkeypatch, seen)
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    base = {f: "" for f in PAIR_FIELDS} | {"run_id": "r1", "index": "1", "question_text": "Q"}
    a = write_labels(tmp_path / "a.csv", [base | {"pair_id": "p1", "statement": "Alpha is fast", "label": "supported"}])
    b = write_labels(tmp_path / "b.csv", [base | {"pair_id": "x1", "statement": "Beta", "label": "not_supported"}])
    rows = judge_pairs([a, b], tmp_path, None, "referee")
    assert [r["pair_id"] for r in rows] == ["p1", "x1"]


@pytest.mark.parametrize("change, match", [
    ("subset", "missing 1 v1 pairs: p002"), ("extra", "not v1 pairs: p999"), ("reused", "p002"), ("twice", "twice: p001")])
def test_cli_v2_dev_csv_must_hold_exactly_the_v1_pairs(calibrate, monkeypatch, capsys, change, match):
    v2_repo(calibrate, monkeypatch)
    results = calibrate.repo / "results"
    rows = read(results / "calibration_v1_dev.csv") + read(results / "calibration_v1_holdout.csv")
    if change == "subset":
        rows = [r for r in rows if r["pair_id"] != "p002"]
    elif change == "extra":
        rows.append(rows[0] | {"pair_id": "p999", "statement": "Brand new"})
    elif change == "reused":
        rows[1] = rows[1] | {"statement": "Another sentence under an old id"}
    else:
        rows.append(dict(rows[0]))
    given = write_labels(calibrate.tmp / "given.csv", rows)
    assert calibrate("run", str(given), "--round", "v2", "--split", "dev") == 1
    assert match in capsys.readouterr().out and calibrate.state["judged"] == 0


def _v2_csv(calibrate, rows):
    return write_labels(calibrate.tmp / "probe.csv", rows)


@pytest.mark.parametrize("words", [(), ("--split", "dev"), ("--round", "v1"), ("--round", "v1", "--split", "dev"),
                                   ("--round", "v2", "--split", "dev")])
def test_no_run_but_a_v2_look_judges_a_v_pair(calibrate, monkeypatch, capsys, words):
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    v1_dev_files(calibrate.repo / "results")     # no v2 holdout file and no seal yet: the v prefix alone refuses
    probe = _v2_csv(calibrate, v2_rows(2))
    assert calibrate("run", str(probe), *words) == 1
    out = capsys.readouterr().out
    assert "v001" in out and "--look" in out and calibrate.state["judged"] == 0


@pytest.mark.parametrize("words", [(), ("--split", "dev"), ("--round", "v2", "--split", "dev")])
def test_no_run_but_a_v2_look_judges_a_sealed_pair_or_a_holdout_sentence(calibrate, monkeypatch, capsys, words):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    # a sealed file under another name, with ids that don't start with v
    sealed = write_labels(calibrate.repo / "results" / "sealed.csv",
                          [{"pair_id": "h001", "statement": "Sealed one", "label": "supported"}])
    (rework / "holdout.json").write_text(json.dumps({"holdout": {"file": "results/sealed.csv"}}), encoding="utf-8")
    assert sealed.is_file()
    by_id = _v2_csv(calibrate, [{"pair_id": "h001", "statement": "Some other text", "label": "supported"}])
    assert calibrate("run", str(by_id), *words) == 1
    assert "h001" in capsys.readouterr().out
    by_sentence = _v2_csv(calibrate, [{"pair_id": "p777", "statement": "NEW sentence 2 [3] .", "label": "supported"}])
    assert calibrate("run", str(by_sentence), *words) == 1                    # in calibration_v2_holdout.csv
    assert "p777" in capsys.readouterr().out
    in_sealed = _v2_csv(calibrate, [{"pair_id": "p778", "statement": "sealed ONE", "label": "supported"}])
    assert calibrate("run", str(in_sealed), *words) == 1                      # in the sealed file
    assert "p778" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0


def test_a_v1_holdout_look_refuses_a_v2_csv(calibrate, monkeypatch, capsys):
    rework, holdout = holdout_ready(calibrate, monkeypatch)
    probe = _v2_csv(calibrate, v2_rows(2))
    assert calibrate("run", str(probe), "--split", "holdout", "--look", "1") == 1
    assert "retired" in capsys.readouterr().out and calibrate.state["judged"] == 0


def test_the_sealed_v2_look_still_runs(calibrate, monkeypatch):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    assert calibrate("seal", str(holdout), "--round", "v2") == 0
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 0
    assert calibrate.state["judged"] == 3


# --- fix round 1: kappa, confusion matrix and the run metrics ---

def test_cohen_kappa_by_hand():
    pairs = ([("supported", "supported")] * 4 + [("supported", "not_supported")]
             + [("not_supported", "not_supported")] * 3 + [("not_supported", "unclear"), ("not_supported", "supported")])
    # po = 7/10; pe = (5*5 + 5*4 + 0*1) / 100 = 0.45; kappa = 0.25 / 0.55 = 5/11
    assert cohen_kappa(pairs) == pytest.approx(5 / 11)
    assert cohen_kappa([("supported", "supported")] * 3) is None             # pe = 1: undefined
    assert cohen_kappa([]) is None
    assert cohen_kappa([("supported", "not_supported"), ("not_supported", "supported")]) == pytest.approx(-1.0)


def metric_rows():
    rows = ([{"label": "supported", "referee_verdict": "supported"}] * 4
            + [{"label": "supported", "referee_verdict": "not_supported", "referee_reason": "remark about sources"}]
            + [{"label": "not_supported", "referee_verdict": "not_supported"}] * 2
            + [{"label": "not_supported", "referee_verdict": "not_supported", "referee_reason": "remark about sources"}]
            + [{"label": "not_supported", "referee_verdict": "unclear", "referee_failed": "True"},
               {"label": "not_supported", "referee_verdict": "supported", "quote_unmatched": True}])
    return [dict(r, referee_seconds=3.0) for r in rows]


def test_run_metrics_by_hand():
    m = run_metrics(metric_rows())
    assert m["pairs"] == 10
    assert m["confusion"]["supported"] == {"supported": 4, "not_supported": 1, "unclear": 0}
    assert m["confusion"]["not_supported"] == {"supported": 1, "not_supported": 3, "unclear": 1}
    assert m["confusion"]["unclear"] == {"supported": 0, "not_supported": 0, "unclear": 0}
    assert m["kappa"] == pytest.approx(5 / 11)
    assert m["balanced_accuracy"] == pytest.approx((4 / 5 + 3 / 5) / 2)
    assert m["minutes_per_100"] == pytest.approx(5.0)                       # 30 s for 10 pairs
    assert (m["referee_failed"], m["quote_unmatched"], m["remark"], m["remark_not_supported"]) == (1, 1, 2, 1)
    assert run_metrics([{"label": "supported", "referee_verdict": "supported"}])["minutes_per_100"] is None


def test_judge_pairs_times_each_judgement(tmp_path, monkeypatch):
    seen = []
    _fake_judge(monkeypatch, seen)
    write_run(tmp_path, "r1", [("Alpha is fast", "supported")])
    base = {f: "" for f in PAIR_FIELDS} | {"run_id": "r1", "index": "1", "question_text": "Q"}
    a = write_labels(tmp_path / "a.csv", [base | {"pair_id": "p1", "statement": "Alpha is fast", "label": "supported"}])
    rows = judge_pairs(a, tmp_path, None, "referee")
    assert isinstance(rows[0]["referee_seconds"], float) and rows[0]["referee_seconds"] >= 0
    assert "referee_seconds" in calibration.VERDICT_FIELDS


@pytest.mark.parametrize("words, prefix", [(("--split", "dev"), "dev_referee_chat"), (("--split", "holdout", "--look", "1"), "holdout_look1_minicheck")])
def test_v2_reports_carry_the_run_metrics(calibrate, monkeypatch, capsys, words, prefix):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    monkeypatch.setattr(calibration, "judge_pairs", lambda *a, **k: calibrate.state.update(judged=1) or metric_rows())
    if "holdout" in words:
        assert calibrate("seal", str(holdout), "--round", "v2") == 0
        target = [str(holdout)]
    else:
        target = []
    # 4 of 5 and 3 of 5 are below the spec minimums: FAIL, exit 1, but the report is written
    assert calibrate("run", *target, "--round", "v2", *words, *(("--kind", "chat") if "dev" in words else ())) == 1
    text = (rework / f"{prefix}.md").read_text(encoding="utf-8")
    for part in ("Cohen's kappa (labels vs verdicts): 0.455", "balanced accuracy: 0.700",
                 "minutes per 100 judged pairs (remark-rule pairs excluded): 5.0",
                 "referee_failed: 1 of 10 (10.0%)", "quote_unmatched: 1", "remark rule",
                 "2 of 10 (20.0%)", "| supported | 4 | 1 | 0 |", "| not_supported | 1 | 3 | 1 |"):
        assert part in text, part
    out = capsys.readouterr().out
    assert "kappa 0.455" in out and "balanced accuracy 0.700" in out


def test_agree_prints_agreement_and_kappa(calibrate, capsys):
    claude = write_labels(calibrate.tmp / "c.csv", [{"pair_id": f"v{i}", "label": l} for i, l in
                                                     enumerate(["supported"] * 5 + ["not_supported"] * 5)])
    van = write_labels(calibrate.tmp / "v.csv", [{"pair_id": f"v{i}", "label": l} for i, l in
                                                  enumerate(["supported"] * 4 + ["not_supported"] * 4
                                                            + ["unclear", "supported"])])
    assert calibrate("agree", str(claude), str(van)) == 0
    out = capsys.readouterr().out
    # same pairs as test_cohen_kappa_by_hand: 7 of 10 agree, kappa 5/11
    assert "Van agrees on 7 of 10" in out and "Cohen's kappa 0.455" in out and "Van disagrees on 3 of 10" in out
    assert agreement_pairs(claude, van)[0] == ("supported", "supported")


# --- fix round 1: emphasis and curly quotes ---

def test_sentence_key_drops_emphasis_and_folds_curly_quotes():
    plain = sentence_key('Top layers are "sparse" and fast')
    for variant in ('Top layers are **"sparse"** and fast', "Top layers are __\u201csparse\u201d__ and *fast*",
                    "Top layers are _\u201csparse\u201d_ and **fast**"):
        assert sentence_key(variant) == plain, variant
    assert sentence_key("It\u2019s max_tokens and snake_case_name") == "it's max_tokens and snake_case_name"
    assert sentence_key("2 * 3 * 4 is 24") == "2 * 3 * 4 is 24"


def test_blind_sheet_strips_emphasis_from_sentence_and_question(tmp_path):
    write_run(tmp_path, "r1", [("Alpha is very fast", "supported")])
    rows = [{"pair_id": "v001", "question": "d1", "question_text": "Is __alpha__ *fast*?", "run_id": "r1",
             "statement": "Alpha is **very** _fast_", "index": "1", "label": "supported"}]
    out = tmp_path / "blind.csv"
    blind_sheet(write_labels(tmp_path / "h.csv", rows), tmp_path, out, n=1)
    md = out.with_name("blind_passages.md").read_text(encoding="utf-8")
    assert "Is alpha fast?" in md and "Sentence: Alpha is very fast" in md
    assert "**" not in md and "__" not in md and "_fast_" not in md and "*fast*" not in md


def test_cli_v2_sample_and_blind_sheet(calibrate, monkeypatch):
    (calibrate.repo / "evals").mkdir()
    for name in ("research_questions", "heldout_questions"):
        (calibrate.repo / "evals" / f"{name}.toml").write_text(f'[[question]]\nid = "{name}"\ntext = "q"\n',
                                                               encoding="utf-8")
    seen = []
    monkeypatch.setattr(calibration, "sample_distinct", lambda dirs, out, ids, exclude, **kw:
                        seen.append((out, [Path(p).name for p in exclude], kw)) or [{}])
    monkeypatch.setattr(calibration, "blind_sheet", lambda labelled, runs, out, **kw:
                        seen.append((out, kw)) or [{}])
    assert calibrate("sample", "runs/eval-x", "--exclude", "a.csv", "b.csv", "--distinct") == 0
    assert calibrate("sample", "runs/eval-x", "--round", "v2") == 1                        # never the v1 draw
    assert calibrate("sample", "runs/eval-x", "--exclude", "a.csv", "--distinct", "--n", "20", "--seed", "7",
                     "--append") == 0
    results = calibrate.repo / "results"
    assert seen[0] == (results / "calibration_v2_holdout.csv", ["a.csv", "b.csv"],
                       {"n": 100, "seed": 20261206, "runs_dir": calibrate.tmp / "runs", "append": False,
                        "distinct": True})
    assert seen[1][2] == {"n": 20, "seed": 7, "runs_dir": calibrate.tmp / "runs", "append": True,
                         "distinct": True}
    holdout = write_labels(results / "calibration_v2_holdout.csv", v2_rows())
    assert calibrate("spot", str(holdout), "--round", "v2") == 0
    assert seen[2] == (results / "calibration_v2_blind_van.csv", {"n": 20, "seed": 20261207})
    (results / "calibration_v2_blind_van.csv").write_text("filled by Van", encoding="utf-8")
    assert calibrate("spot", str(holdout), "--round", "v2") == 1                            # never overwrites
    (calibrate.repo / "results" / "referee_rework_v2").mkdir()
    (calibrate.repo / "results" / "referee_rework_v2" / "holdout.json").write_text(
        json.dumps({"holdout": {"file": "results/calibration_v2_holdout.csv"}}), encoding="utf-8")
    assert calibrate("sample", "runs/eval-x", "--distinct", "--append") == 1                # sealed: no more pairs


# --- final review fixes ---

def test_the_v1_holdout_is_retired(calibrate, monkeypatch, capsys):
    rework, holdout = holdout_ready(calibrate, monkeypatch)
    assert calibrate("run", str(holdout), "--split", "holdout", "--look", "1") == 1
    assert "the v1 holdout is retired (read for errors); round v2 looks only" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


def test_load_setups_in_round_v2_needs_checker_context_written_for_checkers(tmp_path):
    path = tmp_path / "frozen_setups.toml"
    chat = '\n[setups.qwen]\ntier = "referee"\ngguf_env = "G"\nkind = "chat"\nchecker_format = ""\n' \
           'threshold = 0.5\nreferee_sha256 = "cc"\n'
    path.write_text(SETUPS + chat, encoding="utf-8")
    assert len(load_setups(path)) == 3                                          # v1 keeps the default
    with pytest.raises(ValueError, match="minicheck.*checker_context"):
        load_setups(path, v2=True)
    path.write_text(SETUPS.replace('threshold = 0.62', 'threshold = 0.62\nchecker_context = "doc_prefix"')
                    .replace('threshold = 0.5', 'threshold = 0.5\nchecker_context = ""') + chat, encoding="utf-8")
    setups = load_setups(path, v2=True)                                         # "" written counts; chat needs none
    assert [s["pin"].checker_context for s in setups] == ["doc_prefix", "", ""]


def test_cli_v2_look_refuses_a_checker_setup_without_checker_context(calibrate, monkeypatch, capsys):
    rework, holdout = v2_repo(calibrate, monkeypatch)
    assert calibrate("seal", str(holdout), "--round", "v2") == 0
    setups = rework / "frozen_setups.toml"
    setups.write_text(setups.read_text(encoding="utf-8").replace('checker_context = ""\n', "", 1), encoding="utf-8")
    capsys.readouterr()
    assert calibrate("run", str(holdout), "--round", "v2", "--split", "holdout", "--look", "1") == 1
    out = capsys.readouterr().out
    assert "guardian" in out and "checker_context" in out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


@pytest.mark.parametrize("flags", [("--distinct",), ("--exclude", "a.csv")])
def test_cli_v2_sample_needs_both_exclude_and_distinct(calibrate, monkeypatch, capsys, flags):
    (calibrate.repo / "evals").mkdir()
    for name in ("research_questions", "heldout_questions"):
        (calibrate.repo / "evals" / f"{name}.toml").write_text(f'[[question]]\nid = "{name}"\ntext = "q"\n',
                                                               encoding="utf-8")
    seen = []
    monkeypatch.setattr(calibration, "sample_distinct", lambda *a, **kw: seen.append(a) or [{}])
    assert calibrate("sample", "runs/eval-x", "--round", "v2", *flags) == 1
    assert "needs --exclude <v1 csvs> and --distinct" in capsys.readouterr().out and not seen
    assert calibrate("sample", "runs/eval-x", "--round", "v2", "--exclude", "a.csv", "--distinct") == 0


def test_minutes_per_100_leave_out_remark_rule_pairs():
    rows = ([{"label": "supported", "referee_verdict": "supported", "referee_seconds": 6.0}] * 4
            + [{"label": "not_supported", "referee_verdict": "not_supported", "referee_seconds": 0.0,
                "referee_reason": calibration.REMARK_REASON}] * 4)
    assert calibration.run_metrics(rows)["minutes_per_100"] == pytest.approx(10.0)          # 6 s a judged pair, not 3
    assert calibration.run_metrics(rows[4:])["minutes_per_100"] is None


# ---- round v3 sampling (referee calibration v3, Task 1) ----

def test_draw_shares_prefer_the_first_strata(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=10)           # per run: 2 supported, 2 doubtful, 2 removed
    rows = sample_distinct([eval_dir], tmp_path / "w.csv", {"d1"}, [], n=20, runs_dir=tmp_path, prefix="w",
                           shares={"removed": 0.5, "doubtful": 0.3, "supported": 0.2})
    counts = {s: sum(r["stratum"] == s for r in rows) for s in ("removed", "doubtful", "supported")}
    assert counts == {"removed": 10, "doubtful": 6, "supported": 4}
    # a short stratum is topped up from the preferred ones, in order
    short = sample_distinct([eval_dir], tmp_path / "w2.csv", {"d1"}, [], n=40, runs_dir=tmp_path, prefix="w",
                            shares={"removed": 0.9, "doubtful": 0.05, "supported": 0.05})
    assert len(short) == 40 and sum(r["stratum"] == "removed" for r in short) == 20


def test_sample_v3_writes_blind_files_and_a_private_record(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=10)
    old = write_labels(tmp_path / "old.csv", [{"pair_id": "p001", "statement": "alpha number 0 one is fast"}])
    out, record = tmp_path / "res" / "calibration_v3_pairs.csv", tmp_path / "res" / "v3" / "sample.json"
    rows = calibration.sample_v3([eval_dir], out, {"d1"}, [old], record, n=40, runs_dir=tmp_path)
    assert [r["pair_id"] for r in rows] == [f"w{i:03d}" for i in range(1, 41)]
    saved = read(out)
    assert tuple(saved[0]) == PAIR_FIELDS
    assert all(r["label"] == r["labeller"] == r["note"] == r["stratum"] == "" for r in saved)
    keys = [sentence_key(r["statement"]) for r in saved]
    assert len(set(keys)) == 40 and "alpha number 0 one is fast" not in keys
    md = (out.parent / "calibration_v3_holdout_passages.md").read_text(encoding="utf-8")
    assert md.count("\n## w") == 40 and "calibration_v3_labels_van.csv" in md \
        and "calibration_v3_labels_claude.csv" in md and "v2" not in md
    assert calibration.RULE_TEXT in md and all(w not in md for w in ("removed", "doubtful", "stratum"))
    assert "`w001 supported`" in md and "project thread" in md and "Nobody needs Excel" in md
    assert calibration.V3_FILES_RULE in md and "referee.json" in md and "verification.json" in md
    info = json.loads(record.read_text(encoding="utf-8"))
    assert info["seed"] == 20261212 and info["n"] == 40 and info["excluded_files"] == [str(old)]
    # shares 0.3 / 0.2 / 0.5 of 40 = 12 / 8 / 20; one supported sentence is excluded, so removed tops it up
    assert info["strata"] == {"removed": 13, "doubtful": 8, "supported": 19}
    assert info["shares"] == {"removed": 0.3, "doubtful": 0.2, "supported": 0.5}
    assert info["likely_not_supported"] == 21 and info["target_met"] is False   # target is 40 of 100, not of 40
    assert info["runs_with_referee_json"] == 0
    assert "pair_strata" not in info and "w001" not in json.dumps(info)   # counts only: labellers stay blind
    with pytest.raises(ValueError, match="exists"):
        calibration.sample_v3([eval_dir], tmp_path / "again.csv", {"d1"}, [old], record, n=40, runs_dir=tmp_path,
                              passages=tmp_path / "other.md")
    assert not (tmp_path / "again.csv").exists()
    with pytest.raises(ValueError) as err:                # an existing pairs file: drawn once, never --append
        calibration.sample_v3([eval_dir], out, {"d1"}, [old], tmp_path / "r2.json", n=40, runs_dir=tmp_path,
                              passages=tmp_path / "p2.md")
    assert "drawn once" in str(err.value) and "--append" not in str(err.value) and "deviations.md" in str(err.value)
    with pytest.raises(ValueError, match="cap of 140"):   # --n above the cap is refused
        calibration.sample_v3([eval_dir], tmp_path / "big.csv", {"d1"}, [old], tmp_path / "big.json", n=141,
                              runs_dir=tmp_path, passages=tmp_path / "big.md")


def test_sample_v3_counts_run_folders_with_a_referee_json(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=10)
    for i in (0, 3):
        (tmp_path / f"eval-1-r{i}" / "referee.json").write_text("{}", encoding="utf-8")
    record = tmp_path / "res" / "sample.json"
    rows = calibration.sample_v3([eval_dir], tmp_path / "res" / "calibration_v3_pairs.csv", {"d1"}, [], record,
                                 n=40, runs_dir=tmp_path)
    expected = sum((tmp_path / r / "referee.json").is_file() for r in {row["run_id"] for row in rows})
    assert expected == 2 and json.loads(record.read_text(encoding="utf-8"))["runs_with_referee_json"] == 2


def test_v3_draw_never_passes_n_when_the_rounded_shares_add_up_to_more(tmp_path):
    eval_dir = make_eval(tmp_path, n_runs=10)
    for n in (3, 19, 23, 39):   # round(0.3n) + round(0.2n) + round(0.5n) == n + 1 for these
        rows = sample_distinct([eval_dir], tmp_path / f"d{n}.csv", {"d1"}, [], n=n, runs_dir=tmp_path, prefix="w",
                               shares=calibration.V3_SHARES)
        assert len(rows) == n


def test_blind_header_keeps_the_v2_wording():
    assert "labels of the v2" not in calibration.BLIND_HEADER and "v2 holdout pairs" in calibration.BLIND_HEADER
    assert calibration.BLIND_HEADER.endswith(calibration.RULE_TEXT)
    assert "Rule (agreed 2026-11-29)" in calibration.RULE_TEXT


def test_cli_v3_sample_excludes_v1_and_v2_by_default(calibrate, monkeypatch, capsys):
    (calibrate.repo / "evals").mkdir()
    for name in ("research_questions", "heldout_questions"):
        (calibrate.repo / "evals" / f"{name}.toml").write_text(f'[[question]]\nid = "{name}"\ntext = "q"\n',
                                                               encoding="utf-8")
    results = calibrate.repo / "results"
    seen = []

    def fake(dirs, out, ids, exclude, record, **kw):
        seen.append((out, [Path(p).name for p in exclude], record, kw))
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps({"target_met": False, "likely_not_supported": 12, "target_not_supported": 40}),
                          encoding="utf-8")
        return [{}]
    monkeypatch.setattr(calibration, "sample_v3", fake)
    assert calibrate("sample", "runs/eval-x", "--round", "v3") == 1               # a default file is missing
    assert "missing" in capsys.readouterr().out and not seen
    for name in ("calibration_v1_dev.csv", "calibration_v1_holdout.csv"):
        write_labels(results / name, v2_rows(1))
    assert calibrate("sample", "runs/eval-x", "--round", "v3") == 1               # still no v2 holdout
    assert not seen
    write_labels(results / "calibration_v2_holdout.csv", v2_rows(1))
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--exclude", "extra.csv") == 0
    out, excluded, record, kw = seen[0]
    assert out == results / "calibration_v3_pairs.csv"
    assert excluded == ["calibration_v1_dev.csv", "calibration_v1_holdout.csv", "calibration_v2_holdout.csv",
                        "extra.csv"]
    assert record == results / "referee_rework_v3" / "sample.json"
    assert (kw["n"], kw["seed"]) == (100, 20261212)
    warning = capsys.readouterr().out
    assert "Warning: only 12" in warning and "fell short" in warning and "--n 140" in warning \
        and "deviations.md" in warning and "--seed" not in warning
    for name in ("calibration_v3_pairs.csv", "calibration_v3_holdout_passages.md", "sample.json"):
        assert name in warning.split("first delete")[1]               # the files to delete before the redraw
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--append") == 1
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--n", "140") == 0 and seen[-1][3]["n"] == 140
    capsys.readouterr()
    count = len(seen)
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--out", str(calibrate.tmp / "mine.csv")) == 1
    assert "--out is not allowed" in capsys.readouterr().out and len(seen) == count
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--out", str(results / "calibration_v3_pairs.csv")) == 0
    assert calibrate("sample", "runs/eval-x", "--round", "v3", "--seed", "7") == 0 and seen[-1][3]["seed"] == 7
    assert "Warning: --seed 7 is not the pre-registered v3 seed 20261212" in capsys.readouterr().out


def test_cli_v3_sample_warns_about_run_folders_with_a_referee_json(calibrate, monkeypatch, capsys):
    (calibrate.repo / "evals").mkdir()
    for name in ("research_questions", "heldout_questions"):
        (calibrate.repo / "evals" / f"{name}.toml").write_text(f'[[question]]\nid = "{name}"\ntext = "q"\n',
                                                               encoding="utf-8")
    results = calibrate.repo / "results"
    for name in ("calibration_v1_dev.csv", "calibration_v1_holdout.csv", "calibration_v2_holdout.csv"):
        write_labels(results / name, v2_rows(1))

    def fake(dirs, out, ids, exclude, record, **kw):
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps({"target_met": True, "runs_with_referee_json": 3}), encoding="utf-8")
        return [{}]
    monkeypatch.setattr(calibration, "sample_v3", fake)
    assert calibrate("sample", "runs/eval-x", "--round", "v3") == 0
    out = capsys.readouterr().out
    assert "Warning: 3 of the sampled run folders hold referee.json" in out and "Warning: only" not in out


# ---- round v3: two labellers, adjudication, seal (Task 2) ----

def v3_files(res, n=6, van=None, claude=None):
    """results/ with a v3 pairs file of n pairs and two label files; returns the three paths."""
    rows = [{"pair_id": f"w{i:03d}", "question": "q", "question_text": "Q?", "mode": "m", "run_id": "r",
             "statement": f"sentence number {i} is here", "index": i, "stratum": "", "source_title": "T",
             "source_url": "u", "label": "", "labeller": "", "note": ""} for i in range(1, n + 1)]
    res.mkdir(parents=True, exist_ok=True)
    calibration._write(res / "calibration_v3_pairs.csv", rows)
    out = []
    for name, labels in (("van", van), ("claude", claude)):
        path = res / f"calibration_v3_labels_{name}.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["pair_id", "label", "note"])
            for i, label in enumerate(labels or [], 1):
                writer.writerow([f"w{i:03d}", label, f"{name} note {i}"])
        out.append(path)
    return (res / "calibration_v3_pairs.csv", *out)


S, N, U = "supported", "not_supported", "unclear"


def test_load_v3_labels_names_the_bad_ids(tmp_path):
    pairs, van, _ = v3_files(tmp_path, 3, van=[S, N, S])
    ids = ["w001", "w002", "w003"]
    assert calibration.load_v3_labels(van, ids)["w002"] == {"label": N, "note": "van note 2"}
    van.write_text("pair_id,label,note\nw001, Supported ,\nw002,maybe,\nw002,supported,\nw009,supported,\nw003,,\n",
                   encoding="utf-8")
    with pytest.raises(ValueError) as err:
        calibration.load_v3_labels(van, ids)
    msg = str(err.value)
    assert "pairs w002, w003 are not" in msg and "used twice: w002" in msg and "not in the pairs file: w009" in msg


def test_v3_files_saved_with_a_byte_order_mark_read_the_same(tmp_path):
    pairs, van, _ = v3_files(tmp_path, 3, van=[S, N, S])
    for path in (pairs, van):
        path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())          # Excel / Notepad on Windows
    ids = [r["pair_id"] for r in calibration._read(pairs)]
    assert ids == ["w001", "w002", "w003"]
    assert calibration.load_v3_labels(van, ids)["w001"] == {"label": S, "note": "van note 1"}
    looks = tmp_path / "looks.csv"
    looks.write_bytes(b"\xef\xbb\xbf" + (",".join(calibration.V3_LOOK_FIELDS) + "\n1,minicheck,a,b,c,d,e,\n").encode())
    assert calibration.read_looks(looks)[0]["look"] == "1"
    md = tmp_path / "d.md"
    md.write_bytes(b"\xef\xbb\xbf## w002\nfinal: supported\nreason: x\n")
    assert calibration.read_disagreements(md) == {"w002": {"final": S, "reason": "x"}}


def test_adjudicate_v3_agreed_pairs_pass_and_differing_ones_wait(tmp_path):
    res = tmp_path / "results"
    pairs, van, claude = v3_files(res, 6, van=[S, S, N, N, U, S], claude=[S, N, N, N, U, S])
    out, md = res / "calibration_v3_holdout.csv", res / "referee_rework_v3" / "disagreements.md"
    first = calibration.adjudicate_v3(pairs, van, claude, out, md)
    assert first["open"] == ["w002", "w005"] and not out.exists()       # unclear on both counts as differing
    assert first["kappa_pairs"] == 5 and first["kappa"] == pytest.approx(0.615, abs=1e-3)   # w005 (unclear) is left out
    text = md.read_text(encoding="utf-8")
    assert "## w002" in text and "## w001" not in text and "van note 2" in text and "claude note 2" in text
    assert text.count("final: \n") == 2 and text.count("reason: \n") == 2
    again = calibration.adjudicate_v3(pairs, van, claude, out, md)      # nothing filled in: still open, file kept
    assert again["open"] == ["w002", "w005"] and not out.exists()
    md.write_text(text.replace("final: \nreason: \n", "final: not_supported\nreason: quote absent\n", 1)
                  .replace("final: \nreason: \n", "final: unclear\nreason:\n", 1), encoding="utf-8")
    assert calibration.adjudicate_v3(pairs, van, claude, out, md)["open"] == ["w005"]   # empty reason
    assert not out.exists()
    md.write_text(md.read_text(encoding="utf-8").replace("reason:\n", "reason: cannot tell\n"), encoding="utf-8")
    done = calibration.adjudicate_v3(pairs, van, claude, out, md)
    assert done["open"] == [] and done["unclear"] == 1 and (done["supported"], done["not_supported"]) == (2, 3)
    rows = read(out)
    assert tuple(rows[0]) == PAIR_FIELDS and [r["label"] for r in rows] == [S, N, N, N, U, S]
    assert [r["labeller"] for r in rows] == ["agreed", "adjudicated", "agreed", "agreed", "adjudicated", "agreed"]
    assert rows[1]["note"] == "quote absent"


def test_adjudicate_v3_refuses_a_bad_final_and_a_stale_file(tmp_path):
    res = tmp_path / "results"
    pairs, van, claude = v3_files(res, 3, van=[S, S, N], claude=[S, N, N])
    out, md = res / "holdout.csv", res / "d.md"
    calibration.adjudicate_v3(pairs, van, claude, out, md)
    md.write_text(md.read_text(encoding="utf-8").replace("final: ", "final: probably", 1)
                  .replace("reason: ", "reason: x", 1), encoding="utf-8")
    assert calibration.adjudicate_v3(pairs, van, claude, out, md)["open"] == ["w002"] and not out.exists()
    claude.write_text("pair_id,label,note\nw001,supported,\nw002,supported,\nw003,supported,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="changed after"):               # w003 now differs; w002 no longer does
        calibration.adjudicate_v3(pairs, van, claude, out, md)
    claude.write_text("pair_id,label,note\nw001,supported,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing w002, w003"):
        calibration.adjudicate_v3(pairs, van, claude, out, md)


def test_adjudicate_v3_with_no_disagreement_writes_the_holdout(tmp_path):
    res = tmp_path / "results"
    pairs, van, claude = v3_files(res, 3, van=[S, N, N], claude=[S, N, N])
    done = calibration.adjudicate_v3(pairs, van, claude, res / "h.csv", res / "d.md")
    assert done["open"] == [] and not (res / "d.md").exists() and done["differing"] == 0
    assert [r["label"] for r in read(res / "h.csv")] == [S, N, N]


def settled_md(path, finals, reason="settled"):
    """A disagreements.md with each {pair_id: final} settled, with `reason` (blank leaves it unreasoned)."""
    lines = ["# Disagreements: referee calibration v3", ""]
    for pid, final in finals.items():
        lines += [f"## {pid}", "", f"final: {final}", f"reason: {reason}", ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return Path(path)


def test_seal_v3_hashes_everything_and_checks_coverage(tmp_path):
    res = tmp_path / "results"
    pairs, van, claude = v3_files(res, 4, van=[S, S, N, U], claude=[S, N, N, N])
    holdout, md = res / "h.csv", settled_md(res / "d.md", {"w002": N, "w004": U})
    with pytest.raises(OSError):                                         # no holdout yet
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    rows = [{**r, "label": l} for r, l in zip(read(pairs), [S, N, N, U])]
    calibration._write(holdout, rows)
    record = calibration.seal_v3(pairs, van, claude, holdout, name=lambda p: p.name, disagreements=md)
    assert record["disagreements"] == {"file": "d.md", "sha256": calibration._sha256(md), "pairs": 2}
    assert record["pairs"]["sha256"] == calibration._sha256(pairs) and record["pairs"]["pairs"] == 4
    assert record["labels"]["van"] == {"file": van.name, "sha256": calibration._sha256(van), S: 2, N: 1, U: 1}
    assert record["labels"]["claude"]["sha256"] == calibration._sha256(claude)
    assert record["holdout"]["sha256"] == calibration._sha256(holdout) and record["holdout"]["dropped_unclear"] == 1
    assert record["kappa_pairs"] == 3 and record["kappa_van_claude"] == pytest.approx(0.4)   # w004 (unclear) left out
    calibration._write(holdout, [{**r, "label": ""} if r["pair_id"] == "w002" else r for r in rows])
    with pytest.raises(ValueError, match="pairs w002 are not"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    calibration._write(holdout, [{**r, "label": N} if r["pair_id"] == "w001" else r for r in rows])
    with pytest.raises(ValueError, match="w001 were agreed"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    calibration._write(holdout, rows[:3])
    with pytest.raises(ValueError, match="missing: w004"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    calibration._write(holdout, rows)
    van.write_text("pair_id,label,note\nw001,supported,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Van's labels do not cover every pair; missing w002, w003, w004"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)


def test_seal_v3_holds_differing_pairs_to_their_reasoned_finals(tmp_path):
    res = tmp_path / "results"
    pairs, van, claude = v3_files(res, 4, van=[S, S, N, U], claude=[S, N, N, N])
    holdout = res / "h.csv"
    rows = [{**r, "label": l} for r, l in zip(read(pairs), [S, N, N, U])]
    calibration._write(holdout, rows)
    with pytest.raises(ValueError, match="w002, w004 differ, so the seal needs disagreements.md"):
        calibration.seal_v3(pairs, van, claude, holdout)                  # no disagreements file
    md = settled_md(res / "d.md", {"w002": S, "w004": U})                 # a hand edit: w002 sealed as N
    with pytest.raises(ValueError, match="pairs w002: the holdout label is not the final label in d.md"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    settled_md(md, {"w002": N, "w004": U}, reason="")
    with pytest.raises(ValueError, match="pairs w002, w004 have no final label with a reason"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    settled_md(md, {"w002": N})
    with pytest.raises(ValueError, match="pairs w004 have no final label"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    settled_md(md, {"w001": S, "w002": N, "w004": U})
    with pytest.raises(ValueError, match="lists pairs that do not differ: w001"):
        calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)
    settled_md(md, {"w002": N, "w004": U})
    md.write_bytes(b"\xef\xbb\xbf" + md.read_bytes())                      # a byte-order mark from Windows
    assert calibration.seal_v3(pairs, van, claude, holdout, disagreements=md)["disagreements"]["pairs"] == 2
    # no differing pair: no disagreements file needed, and the record says so
    pairs, van, claude = v3_files(tmp_path / "agreed", 2, van=[S, N], claude=[S, N])
    calibration._write(tmp_path / "agreed" / "h.csv", [{**r, "label": l} for r, l in zip(read(pairs), [S, N])])
    assert calibration.seal_v3(pairs, van, claude, tmp_path / "agreed" / "h.csv")["disagreements"] is None


def test_cli_v3_adjudicate_then_seal_once_and_reseal(calibrate, capsys):
    res = calibrate.repo / "results"
    v3_files(res, 5, van=[S, S, N, N, S], claude=[S, N, N, N, S])
    assert calibrate("adjudicate") == 2                                   # round v3 only
    assert calibrate("seal", "--round", "v3") == 1                        # nothing adjudicated
    capsys.readouterr()
    assert calibrate("adjudicate", "--round", "v3") == 1
    out = capsys.readouterr().out
    assert "kappa(Van, Claude) before adjudication: 0.615" in out and "w002" in out and "not written" in out
    holdout, md = res / "calibration_v3_holdout.csv", res / "referee_rework_v3" / "disagreements.md"
    assert not holdout.exists() and md.is_file()
    md.write_text(md.read_text(encoding="utf-8").replace("final: ", "final: unclear").replace("reason: ", "reason: ambiguous"),
                  encoding="utf-8")
    assert calibrate("adjudicate", "--round", "v3") == 0
    assert "1 pairs are unclear after adjudication and are left out of the recalls" in capsys.readouterr().out
    assert calibrate("seal", "--round", "v3") == 0
    record = json.loads((res / "referee_rework_v3" / "holdout.json").read_text(encoding="utf-8"))
    assert record["disagreements"]["file"].endswith("referee_rework_v3/disagreements.md")
    assert record["disagreements"]["sha256"] == calibration._sha256(md)
    assert record["holdout"]["dropped_unclear"] == 1 and record["holdout"]["pairs"] == 5
    assert record["holdout"]["file"].endswith("calibration_v3_holdout.csv")
    assert record["kappa_van_claude"] == pytest.approx(0.6153846, abs=1e-5)
    assert calibrate("seal", "--round", "v3") == 1                        # sealed once
    assert calibrate("adjudicate", "--round", "v3") == 1                  # and adjudication is closed
    first = record["holdout"]
    assert calibrate("seal", "--round", "v3", "--reseal") == 0
    again = json.loads((res / "referee_rework_v3" / "holdout.json").read_text(encoding="utf-8"))
    assert again["resealed_from"] == [first]
    (res / "referee_rework_v3" / "holdout_looks.csv").write_text(
        ",".join(calibration.LOOK_FIELDS) + "\n1,a,b,c,d,e,f\n", encoding="utf-8")
    assert calibrate("seal", "--round", "v3", "--reseal") == 1            # a look is logged


# ---- v3 agreement metrics and the H3 verdict (Task 3) ----

def _v3_case(triples, adjudicated=None, failed=()):
    """(rows, van, claude) from (referee, van, claude) triples; adjudicated defaults to Van's label."""
    rows, van, claude = [], {}, {}
    for i, (r, v, c) in enumerate(triples):
        pid = f"p{i}"
        rows.append({"pair_id": pid, "label": (adjudicated[i] if adjudicated else v), "referee_verdict": r,
                     "referee_failed": i in failed})
        van[pid], claude[pid] = {"label": v, "note": ""}, {"label": c, "note": ""}
    return rows, van, claude


S, N = "supported", "not_supported"


def test_v3_kappas_by_hand():
    # referee/Van: 3 of 4 agree, both 50/50 marginals -> (0.75 - 0.5) / 0.5 = 0.5; Van/Claude identical -> 1.0
    t = [(S, S, S), (S, S, S), (N, N, N), (S, N, N)]
    out = calibrate_module().v3_verdict(*_v3_case(t), draws=50)
    assert out["kappa_ref_van"] == pytest.approx(0.5)
    assert out["kappa_ref_claude"] == pytest.approx(0.5)
    assert out["kappa_van_claude"] == pytest.approx(1.0)
    assert out["a1_diff"] == pytest.approx(-0.5)
    assert out["a1"] is False and out["h3"] == "rejected"


def calibrate_module():
    from assistant import calibration
    return calibration


def test_v3_a1_just_below_boundary_fails():
    # referee kappa 0.5 against humans at 1.0 -> diff -0.5
    t = [(S, S, S), (S, S, S), (N, N, N), (S, N, N)]
    assert calibrate_module().v3_verdict(*_v3_case(t), draws=10)["a1"] is False


# (referee, Van, Claude) triples found by search: a1_diff is exactly -0.10, and -0.1176 (just below)
_A1_AT_BOUNDARY = [(S, N, S), (N, S, N), (S, N, N), (S, S, S), (N, N, S), (S, N, N)]
_A1_BELOW_BOUNDARY = [(S, S, S), (S, S, N), (S, S, N), (S, N, N), (S, S, N)]


def test_v3_a1_passes_at_exactly_minus_010():
    out = calibrate_module().v3_verdict(*_v3_case(_A1_AT_BOUNDARY), draws=10)
    assert out["a1_diff"] == pytest.approx(-0.10, abs=1e-12)
    assert out["a1"] is True


def test_v3_a1_fails_just_below_minus_010():
    out = calibrate_module().v3_verdict(*_v3_case(_A1_BELOW_BOUNDARY), draws=10)
    assert out["a1_diff"] == pytest.approx(-0.1176, abs=1e-3)
    assert out["a1"] is False


def _perfect(n_s, n_n):
    return [(S, S, S)] * n_s + [(N, N, N)] * n_n


def test_v3_all_agree_supports_h3():
    out = calibrate_module().v3_verdict(*_v3_case(_perfect(10, 10)), draws=200)
    assert (out["a1"], out["a2"], out["a3"], out["h3"]) == (True, True, True, "supported")
    assert out["a1_diff"] == pytest.approx(0.0)
    assert out["a1_ci"] is not None


def test_v3_a2_floors_at_090_and_070():
    cal = calibrate_module()
    # supported 9/10 = 0.90 passes, not_supported 7/10 = 0.70 passes
    t = [(S, S, S)] * 9 + [(N, S, S)] + [(N, N, N)] * 7 + [(S, N, N)] * 3
    out = cal.v3_verdict(*_v3_case(t), draws=10)
    assert out["a2"] is True
    # supported 8/10 fails
    t = [(S, S, S)] * 8 + [(N, S, S)] * 2 + [(N, N, N)] * 10
    assert cal.v3_verdict(*_v3_case(t), draws=10)["a2"] is False
    # not_supported 6/10 fails
    t = [(S, S, S)] * 10 + [(N, N, N)] * 6 + [(S, N, N)] * 4
    assert cal.v3_verdict(*_v3_case(t), draws=10)["a2"] is False


def test_v3_a3_at_two_percent():
    cal = calibrate_module()
    t = _perfect(25, 25)                                    # 50 pairs: 1 failed = 2% passes
    assert cal.v3_verdict(*_v3_case(t, failed={0}), draws=10)["a3"] is True
    assert cal.v3_verdict(*_v3_case(t, failed={0, 30}), draws=10)["a3"] is False   # 4%


def test_v3_failed_pair_is_a_recall_miss_and_out_of_the_kappas():
    cal = calibrate_module()
    rows, van, claude = _v3_case(_perfect(10, 10), failed={0})
    out = cal.v3_verdict(rows, van, claude, draws=10)
    assert out["recall_supported"]["hits"] == 9 and out["recall_supported"]["total"] == 10
    assert out["kappa_pairs"] == 19
    assert out["referee_failed"] == 1 and out["referee_failed_rate"] == pytest.approx(0.05)


def test_v3_a3_counts_a_failed_pair_that_was_adjudicated_unclear():
    cal = calibrate_module()
    # passes only under the all-pairs denominator: 1 failed / 50 judged = 2%, but 1 / 49 scored is over
    t = _perfect(24, 25) + [(N, S, N)]
    out = cal.v3_verdict(*_v3_case(t, adjudicated=[S] * 24 + [N] * 25 + ["unclear"], failed={49}), draws=10)
    assert out["pairs"] == 49 and out["judged_pairs"] == 50 and out["referee_failed"] == 1
    assert out["referee_failed_rate"] == pytest.approx(0.02) and out["a3"] is True
    # fails only under it: 1 failed among 50 scored passes alone, the unclear pair's failure makes 2 / 51
    t = _perfect(25, 25) + [(N, S, N)]
    out = cal.v3_verdict(*_v3_case(t, adjudicated=[S] * 25 + [N] * 25 + ["unclear"], failed={0, 50}), draws=10)
    assert out["referee_failed"] == 2 and out["judged_pairs"] == 51 and out["a3"] is False
    assert cal.v3_verdict(*_v3_case(t[:50], failed={0}), draws=10)["a3"] is True


def test_v3_bootstrap_resamples_all_scored_pairs_so_the_eligible_count_varies():
    cal = calibrate_module()
    # 20 scored pairs, 4 of them ineligible (referee failed or unclear); eligibility is recomputed per draw
    t = _perfect(8, 8) + [(S, S, S)] * 2 + [("unclear", S, S)] * 2
    case = _v3_case(t, adjudicated=[S] * 8 + [N] * 8 + [S] * 4, failed={16, 17})
    seen = []
    real = cal._a1_difference
    cal._a1_difference = lambda tr: seen.append(len(tr)) or real(tr)
    try:
        out = cal.v3_verdict(*case, draws=100)
    finally:
        cal._a1_difference = real
    assert out["kappa_pairs"] == 16
    assert len(set(seen[1:])) > 1 and max(seen[1:]) <= 20


def test_v3_adjudicated_unclear_pairs_leave_the_recalls_but_count_in_the_kappas():
    cal = calibrate_module()
    # Van said supported, Claude not_supported, settled as unclear; the referee said not_supported
    t = _perfect(5, 5) + [(N, S, N)]
    rows, van, claude = _v3_case(t, adjudicated=[S] * 5 + [N] * 5 + ["unclear"])
    out = cal.v3_verdict(rows, van, claude, draws=10)
    assert out["dropped_unclear"] == 1 and out["pairs"] == 10 and out["judged_pairs"] == 11
    assert out["recall_supported"]["total"] == 5 and out["recall_not_supported"]["total"] == 5
    assert out["kappa_pairs"] == 11
    # Van/Claude agree on 10 of 11, marginals S 6/5 vs 5/6: (10/11 - 60/121) / (1 - 60/121) = 50/61, not 1.0
    assert out["kappa_van_claude"] == pytest.approx(50 / 61) and out["kappa_van_claude"] < 1
    assert out["kappa_ref_claude"] == pytest.approx(1.0) and out["kappa_ref_van"] == pytest.approx(50 / 61)
    assert out["a1_diff"] == pytest.approx((1 - 50 / 61) / 2)
    alone = cal.v3_verdict(*_v3_case(_perfect(5, 5)), draws=10)              # without it, the humans agree fully
    assert alone["kappa_van_claude"] == pytest.approx(1.0)


def test_v3_adjudicated_unclear_pairs_are_in_the_bootstrap_too():
    cal = calibrate_module()
    t = _perfect(10, 10) + [(N, S, N)]
    out = cal.v3_verdict(*_v3_case(t, adjudicated=[S] * 10 + [N] * 10 + ["unclear"]), draws=300)
    lo, hi = out["a1_ci"]
    assert lo == pytest.approx(0.0) and hi > 0                # draws holding the unclear-settled pair move it


def test_v3_adjudicated_unclear_pairs_still_need_all_three_to_say_s_or_ns():
    cal = calibrate_module()
    t = _perfect(5, 5) + [(S, U, S), (U, S, N), (N, S, N)]
    rows, van, claude = _v3_case(t, adjudicated=[S] * 5 + [N] * 5 + [U, U, U], failed={12})
    out = cal.v3_verdict(rows, van, claude, draws=10)
    assert out["kappa_pairs"] == 10                           # a labeller unclear, the referee unclear, the referee failed
    assert out["kappa_van_claude"] == pytest.approx(1.0)
    assert out["referee_failed"] == 1 and out["judged_pairs"] == 13 and out["pairs"] == 10   # A3 counts it


def test_v3_pairs_with_an_unclear_labeller_or_referee_leave_the_kappas_only():
    cal = calibrate_module()
    t = _perfect(5, 5) + [(S, "unclear", S), ("unclear", S, S)]
    out = cal.v3_verdict(*_v3_case(t, adjudicated=[S] * 5 + [N] * 5 + [S, S]), draws=10)
    assert out["kappa_pairs"] == 10 and out["pairs"] == 12


def test_v3_remark_rule_pairs_count():
    cal = calibrate_module()
    rows, van, claude = _v3_case(_perfect(5, 5))
    for r in rows:
        r["referee_reason"] = "remark about sources"
    assert cal.v3_verdict(rows, van, claude, draws=10)["kappa_pairs"] == 10


def test_v3_bootstrap_is_deterministic_and_seed_sensitive():
    cal = calibrate_module()
    t = [(S, S, S)] * 8 + [(N, S, S)] * 2 + [(N, N, N)] * 7 + [(S, N, N)] * 2 + [(S, S, N)]
    case = _v3_case(t)
    a, b = cal.v3_verdict(*case, draws=300), cal.v3_verdict(*case, draws=300)
    assert a == b
    assert cal.v3_verdict(*case, draws=300, seed=1)["a1_ci"] != a["a1_ci"]
    lo, hi = a["a1_ci"]
    assert -2 <= lo <= hi <= 2 and a["seed"] == 20261212


def test_v3_bootstrap_skips_draws_with_an_undefined_kappa():
    cal = calibrate_module()
    # one not_supported among 6: many resamples hold only supported -> kappa undefined -> skipped
    t = [(S, S, S)] * 5 + [(N, N, N)]
    out = cal.v3_verdict(*_v3_case(t), draws=200)
    assert out["ci_skipped"] > 0
    assert out["a1_diff"] == pytest.approx(0.0)


def test_v3_undefined_point_kappa_fails_a1():
    out = calibrate_module().v3_verdict(*_v3_case([(S, S, S)] * 5), draws=10)
    assert out["a1"] is False and out["a1_ci"] is None and out["h3"] == "rejected"


def test_v3_accepts_plain_label_maps_and_renders():
    cal = calibrate_module()
    rows, van, claude = _v3_case(_perfect(10, 10))
    van = {k: v["label"] for k, v in van.items()}
    out = cal.v3_verdict(rows, van, claude, draws=50)
    text = cal.render_v3_verdict(out)
    assert "| A1 difference" in text and "A2 supported recall" in text and text.rstrip().endswith("H3: supported")
    assert "H3: rejected" in cal.render_v3_verdict(cal.v3_verdict(*_v3_case([(S, S, S)] * 5), draws=5))


# ---- round v3: the look runs the v2 frozen setups unchanged (Task 4) ----

def v3_header(prompt_hash=None, detail=4):
    from assistant.referee import PROMPT_HASH
    return (f"# Referee calibration v2: frozen.\n# DETAIL_CHECK_VERSION {detail}; referee prompt hash "
            f"{prompt_hash or PROMPT_HASH}.\n")


def v3_repo(calibrate, monkeypatch, header=None):
    """A stand-in repo with a sealed v3 holdout (5 pairs, both labellers agree, w005 unclear), a clean git
    tree and the v2 frozen setups (minicheck, qwen) pinned to the test referee file."""
    import os
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    res = calibrate.repo / "results"
    labels = [S, S, N, N, U]
    v3_files(res, 5, van=labels, claude=labels)
    assert calibrate("adjudicate", "--round", "v3") == 1             # w005 (both unclear) still needs a final label
    md = res / "referee_rework_v3" / "disagreements.md"
    md.write_text(md.read_text(encoding="utf-8").replace("final: ", "final: unclear").replace("reason: ", "reason: unclear"),
                  encoding="utf-8")
    assert calibrate("adjudicate", "--round", "v3") == 0
    assert calibrate("seal", "--round", "v3") == 0
    sha = cli_mod.sha256_file(Path(os.environ["REFEREE_GGUF"]))
    v2dir = res / "referee_rework_v2"
    v2dir.mkdir()
    (v2dir / "frozen_setups.toml").write_text(
        (header or v3_header()) +
        f'\n[setups.minicheck]\ntier = "referee"\ngguf_env = "REFEREE_GGUF"\nkind = "checker"\n'
        f'checker_format = "minicheck"\nchecker_context = "doc_prefix"\nthreshold = 0.22\nreferee_sha256 = "{sha}"\n'
        f'\n[setups.qwen]\ntier = "referee"\ngguf_env = "REFEREE_GGUF"\nkind = "chat"\nchecker_format = ""\n'
        f'threshold = 0.5\nreferee_sha256 = "{sha}"\n', encoding="utf-8")
    v2_look1(v2dir, sha)
    return res, res / "referee_rework_v3"


def v2_look1(v2dir, sha):
    """results/referee_rework_v2/holdout_looks.csv with the look-1 row of each setup in frozen_setups.toml, as
    the v2 look logged it: the setup hash of the prepared pin and the referee file's sha256."""
    import assistant.__main__ as cli_mod
    spec = cli_mod.load_bench(BENCH)
    for setup in calibration.load_setups(v2dir / "frozen_setups.toml", v2=True):
        calibration.record_look(v2dir / "holdout_looks.csv", {
            "look": 1, "setup": setup["name"], "setup_hash": cli_mod.setup_hash(cli_mod._prepared_pin(spec.referee, setup["pin"])),
            "referee_sha256": sha, "holdout_sha256": "h", "commit": "aa2e5a6", "started_utc": "2026-12-12T14:11:33Z"})


def v3_judge(calibrate, monkeypatch, verdict=lambda r: r["label"], seen=None):
    """judge_pairs fake for a v3 look: judges every row of the holdout CSV, as the real one with
    judge_unclear, giving each the verdict `verdict(row)`; records what it saw."""
    def fake(labelled, runs_dir, gateway, tier, pin=None, questions=None, judge_unclear=False):
        looks = calibrate.repo / "results" / "referee_rework_v3" / "holdout_looks.csv"
        calibrate.state.setdefault("calls", []).append(
            {"labelled": labelled, "judge_unclear": judge_unclear, "pin": pin, "looked_first": looks.is_file()})
        calibrate.state["judged"] += 1
        return [dict(r, referee_verdict=verdict(r), referee_failed=False, referee_error="")
                for r in read(labelled) if judge_unclear or r["label"] != U]
    monkeypatch.setattr(calibration, "judge_pairs", fake)


V3_RUN = ("run", "--round", "v3")


def test_cli_v3_look_needs_the_seal_and_every_sealed_file_unchanged(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "not sealed" in capsys.readouterr().out
    res, rework = v3_repo(calibrate, monkeypatch)
    for name in ("calibration_v3_pairs.csv", "calibration_v3_labels_van.csv", "calibration_v3_labels_claude.csv",
                 "calibration_v3_holdout.csv", "referee_rework_v3/disagreements.md"):
        path = res / name
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\n", encoding="utf-8")
        assert calibrate(*V3_RUN, "--look", "1") == 1
        assert f"{name} changed since the seal" in capsys.readouterr().out
        path.write_text(text, encoding="utf-8")
    record = json.loads((rework / "holdout.json").read_text(encoding="utf-8"))
    assert record["disagreements"]["file"] == "results/referee_rework_v3/disagreements.md"
    old = dict(record)
    del record["disagreements"]
    (rework / "holdout.json").write_text(json.dumps(record), encoding="utf-8")
    assert calibrate(*V3_RUN, "--look", "1") == 1 and "--reseal" in capsys.readouterr().out
    (rework / "holdout.json").write_text(json.dumps(old), encoding="utf-8")
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()
    assert calibrate(*V3_RUN) == 1                                         # a look number is required
    assert calibrate("run", "x.csv", "--round", "v3", "--look", "1") == 1  # no dev runs, no other files
    assert calibrate(*V3_RUN, "--look", "1", "--threshold", "0.3") == 1    # frozen setups only
    assert calibrate.state["judged"] == 0


def test_cli_v3_look_needs_a_clean_tree_and_committed_files(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    monkeypatch.setattr(cli_mod, "_git", fake_git(dirty=" M assistant/referee.py"))
    assert calibrate(*V3_RUN, "--look", "1") == 1 and "clean git tree" in capsys.readouterr().out
    monkeypatch.setattr(cli_mod, "_git", lambda *a: "" if a[:1] == ("ls-files",) else fake_git()(*a))
    assert calibrate(*V3_RUN, "--look", "1") == 1 and "committed" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


def test_cli_v3_look_refuses_when_the_code_differs_from_the_v2_pins(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    res, rework = v3_repo(calibrate, monkeypatch, header=v3_header(prompt_hash="0" * 64))
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "referee prompt hash" in capsys.readouterr().out
    toml = res / "referee_rework_v2" / "frozen_setups.toml"
    toml.write_text(toml.read_text(encoding="utf-8").replace("0" * 64, __import__("assistant.referee", fromlist=["x"]).PROMPT_HASH)
                    .replace("DETAIL_CHECK_VERSION 4", "DETAIL_CHECK_VERSION 3"), encoding="utf-8")
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "DETAIL_CHECK_VERSION is 4, frozen 3" in capsys.readouterr().out
    toml.write_text(toml.read_text(encoding="utf-8").replace("DETAIL_CHECK_VERSION 3", "DETAIL_CHECK_VERSION 4"),
                    encoding="utf-8")
    monkeypatch.setattr(cli_mod, "REMARK_RULE_VERSION", 2)
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "REMARK_RULE_VERSION is 2, frozen 1" in capsys.readouterr().out
    monkeypatch.setattr(cli_mod, "REMARK_RULE_VERSION", 1)
    text = toml.read_text(encoding="utf-8")
    toml.write_text(text.replace(text.split('referee_sha256 = "')[1][:64], "c" * 64, 1), encoding="utf-8")
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "not the file" in capsys.readouterr().out                       # the GGUF sha256 pin
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()


def test_v3_help_and_usage_describe_every_v3_action(capsys):
    with pytest.raises(SystemExit):
        cli.main(["referee", "--help"])
    text = " ".join(capsys.readouterr().out.split())
    for words in ("sample (fresh distinct pairs", "adjudicate", "seal", "run --look N", "render --look N"):
        assert words in text, words
    assert "v3 (sample only" not in text
    for words in ("adjudicate", "`seal`", "run --look N", "render --look N"):
        assert words in cli.cmd_calibrate.__doc__, words


def test_cli_v3_look_ignores_a_v3_copy_of_the_setups(calibrate, monkeypatch):
    res, rework = v3_repo(calibrate, monkeypatch)
    (rework / "frozen_setups.toml").write_text("not even toml [[[", encoding="utf-8")
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1") == 0
    assert calibrate.state["calls"][0]["pin"].threshold == 0.22            # the v2 file's value


def v3_server_errors(monkeypatch, failing):
    """judge_pairs fake whose first `failing` rows end in a transient referee error (verdict unclear)."""
    def fake(labelled, runs_dir, gateway, tier, pin=None, questions=None, judge_unclear=False):
        return [dict(r, referee_verdict="unclear" if i < failing else r["label"], referee_failed=False,
                     referee_error="gateway 503" if i < failing else "") for i, r in enumerate(read(labelled))]
    monkeypatch.setattr(calibration, "judge_pairs", fake)


def test_cli_v3_looks_are_logged_first_limited_and_the_retry_is_recorded(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1", "--technical-retry", "server crashed") == 1   # look 1 refuses it
    assert calibrate(*V3_RUN, "--look", "2", "--technical-retry", "x") == 1                 # not the next look
    assert not (rework / "holdout_looks.csv").exists()
    real = calibration.judge_pairs

    def flaky(labelled, *a, **kw):   # look 1: one of five rows has a server error (20%), so it is withheld
        rows = real(labelled, *a, **kw)
        rows[0].update(referee_verdict="unclear", referee_error="gateway 503")
        return rows
    monkeypatch.setattr(calibration, "judge_pairs", flaky)
    assert calibrate(*V3_RUN, "--look", "1") == 1
    monkeypatch.setattr(calibration, "judge_pairs", real)
    assert "Verdict withheld" in (rework / "look_1.md").read_text(encoding="utf-8")
    assert calibrate.state["calls"][0]["looked_first"] is True              # logged before the judge ran
    looks = read(rework / "holdout_looks.csv")
    assert [(r["look"], r["setup"], r["technical_retry"]) for r in looks] == [("1", "minicheck", "")]
    assert looks[0]["commit"] == "abc123" and looks[0]["started_utc"] and looks[0]["setup_hash"]
    assert looks[0]["holdout_sha256"] == calibration._sha256(res / "calibration_v3_holdout.csv")
    assert calibrate(*V3_RUN, "--look", "1") == 1                           # never reused
    assert calibrate(*V3_RUN, "--look", "2") == 1                           # needs the reason
    assert "--technical-retry" in capsys.readouterr().out
    assert calibrate(*V3_RUN, "--look", "2", "--technical-retry", "  ") == 1
    assert calibrate(*V3_RUN, "--look", "2", "--technical-retry", "llama-swap crashed at pair 40") == 0
    assert read(rework / "holdout_looks.csv")[-1]["technical_retry"] == "llama-swap crashed at pair 40"
    assert "llama-swap crashed at pair 40" in (rework / "look_2.md").read_text(encoding="utf-8")
    assert calibrate(*V3_RUN, "--look", "3", "--technical-retry", "again") == 1   # at most 2 looks
    assert calibrate.state["judged"] == 2


def test_cli_v3_look_2_is_refused_once_look_1_shows_a_verdict(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1") == 0 and "H3: supported" in (rework / "look_1.md").read_text(encoding="utf-8")
    capsys.readouterr()
    assert calibrate(*V3_RUN, "--look", "2", "--technical-retry", "I did not like it") == 1
    assert "already shows the H3 verdict" in capsys.readouterr().out
    assert calibrate.state["judged"] == 1 and len(read(rework / "holdout_looks.csv")) == 1


def test_cli_v3_look_scores_the_selected_setups_with_the_verdict(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 0
    assert [c["pin"].kind for c in calibrate.state["calls"]] == ["checker", "chat"]
    assert all(c["judge_unclear"] and c["labelled"] == res / "calibration_v3_holdout.csv"
               for c in calibrate.state["calls"])                           # unclear pairs are judged too
    assert [r["setup"] for r in read(rework / "holdout_looks.csv")] == ["minicheck", "qwen"]
    rows = read(rework / "look1_minicheck_verdicts.csv")
    assert len(rows) == 5 and {r["split"] for r in rows} == {"holdout"} and rows[0]["referee_sha256"]
    assert (rework / "look1_qwen_verdicts.csv").is_file()
    report = (rework / "look_1.md").read_text(encoding="utf-8")
    assert report.index("## minicheck (primary: decides H3)") < report.index("## qwen (secondary; same bars, does not decide H3)")
    assert "H3: supported" in report and "A1 difference" in report \
        and "Adjudicated unclear (left out of the recalls only) | 1" in report
    assert "minimum 0.90" in report and "minimum 0.85" in report and "not that every sentence is true" in report
    out = capsys.readouterr().out
    assert "minicheck (primary: decides H3): H3 supported" in out
    assert "qwen (secondary; same bars, does not decide H3): A1" in out and "qwen: H3" not in out
    assert out.count("H3 supported") == 1 and "qwen (secondary; same bars, does not decide H3): H3" not in out
    qwen = report.split("## qwen")[1]
    assert "H3:" not in qwen.replace("does not decide H3", "") and report.count("\nH3: ") == 1


def test_cli_v3_look_refuses_qwen_alone_and_logs_nothing(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "qwen") == 1
    assert "same look as minicheck" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()
    assert not list(rework.glob("look*"))


def test_cli_v3_look_withholds_the_verdict_when_server_errors_pass_2_percent(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_server_errors(monkeypatch, 2)
    capsys.readouterr()
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 1
    rows = read(rework / "look1_minicheck_verdicts.csv")
    assert [r["referee_failed"] for r in rows][:3] == ["True", "True", "False"]
    assert [r["server_error"] for r in rows][:3] == ["True", "True", "False"]
    assert (rework / "look1_qwen_verdicts.csv").is_file()                  # saved, but not shown
    report = (rework / "look_1.md").read_text(encoding="utf-8")
    assert "Verdict withheld" in report and "A3 referee_failed: 2/5 = 0.400 (<= 0.02: FAIL)" in report
    assert "rows with a server error (transient referee error, counted as referee_failed): 2" in report
    assert "Look 2 with --technical-retry" in report and "render --round v3 --look 1" in report
    for hidden in ("A1", "A2", "H3", "kappa", "recall", "qwen", "minimum"):
        assert hidden not in report, hidden
    out = capsys.readouterr().out
    assert "Verdict withheld" in out and "A3 referee_failed: 2/5" in out and "--technical-retry" in out
    for hidden in ("A1", "A2", "H3", "qwen", "kappa"):
        assert hidden not in out, hidden


def test_cli_v3_look_at_2_percent_server_errors_shows_the_verdict(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    pairs = res / "calibration_v3_holdout.csv"
    assert len(read(pairs)) == 5
    # 1 of 5 is 20%: withheld; the rule is server errors * 50 > judged pairs, checked directly at the edge
    assert calibration.v3_server_errors_over(1, 50) is False and calibration.v3_server_errors_over(2, 99) is True
    assert calibration.v3_server_errors_over(2, 100) is False
    v3_server_errors(monkeypatch, 0)
    assert calibrate(*V3_RUN, "--look", "1") == 0
    assert "H3: supported" in (rework / "look_1.md").read_text(encoding="utf-8")
    assert "rows with a server error (counted as referee_failed): 0" in capsys.readouterr().out


def test_cli_v3_render_writes_the_full_look_from_the_saved_csvs(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    res, rework = v3_repo(calibrate, monkeypatch)
    assert calibrate("render", "--round", "v3", "--look", "1") == 1        # no look logged
    assert "not logged" in capsys.readouterr().out
    v3_server_errors(monkeypatch, 2)
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 1
    looks = (rework / "holdout_looks.csv").read_text(encoding="utf-8")
    capsys.readouterr()
    judged = []
    monkeypatch.setattr(calibration, "judge_pairs", lambda *a, **k: judged.append(1) or [])
    monkeypatch.setattr(cli_mod, "Gateway", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no gateway")))
    assert calibrate("render", "--look", "1") == 2 and "render --round v3 --look N" in capsys.readouterr().out
    assert calibrate("render", "--round", "v3", "--look", "1") == 0
    report = (rework / "look_1.md").read_text(encoding="utf-8")
    assert "Verdict withheld" not in report and "\nH3: rejected" in report    # A3 fails at 2/5
    assert "## qwen (secondary; same bars, does not decide H3)" in report
    assert "server error (transient referee error, counted as referee_failed for A3 because a look has no rerun): 2" in report
    assert "| A3 referee_failed | 2/5 = 0.400 | <= 0.02: FAIL |" in report
    out = capsys.readouterr().out
    assert "minicheck (primary: decides H3): H3 rejected" in out and "qwen (secondary" in out
    assert not judged and (rework / "holdout_looks.csv").read_text(encoding="utf-8") == looks   # nothing new logged
    (rework / "look1_minicheck_verdicts.csv").unlink()
    assert calibrate("render", "--round", "v3", "--look", "1") == 1
    assert "look1_minicheck_verdicts.csv is missing" in capsys.readouterr().out
    assert calibrate("render", "--round", "v3") == 1                       # needs --look


def v3_crash_on(monkeypatch, call, error):
    """judge_pairs fake that raises `error` on call number `call` (1-based) and records each pin's kind."""
    calls = []

    def fake(labelled, runs_dir, gateway, tier, pin=None, questions=None, judge_unclear=False):
        calls.append(pin.kind)
        if len(calls) == call:
            raise error
        return [dict(r, referee_verdict=r["label"], referee_failed=False, referee_error="") for r in read(labelled)]
    monkeypatch.setattr(calibration, "judge_pairs", fake)
    return calls


def test_cli_v3_look_finishes_with_the_primary_if_a_secondary_crashes(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_crash_on(monkeypatch, 2, OSError("llama-swap died"))
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 1
    assert len(read(rework / "look1_minicheck_verdicts.csv")) == 5
    assert not (rework / "look1_qwen_verdicts.csv").exists()
    report = (rework / "look_1.md").read_text(encoding="utf-8")
    assert "## minicheck (primary: decides H3)" in report and "\nH3: supported" in report
    assert "## qwen (secondary; incomplete)" in report and report.count("| A1 difference") == 1
    out = capsys.readouterr().out
    assert "H3 supported" in out and "qwen (secondary): incomplete" in out and "llama-swap died" in out


def test_cli_v3_look_finishes_with_the_primary_if_interrupted_then_re_raises(calibrate, monkeypatch):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_crash_on(monkeypatch, 2, KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        calibrate(*V3_RUN, "--look", "1", "--setup", "all")
    report = (rework / "look_1.md").read_text(encoding="utf-8")
    assert "\nH3: supported" in report and "## qwen (secondary; incomplete)" in report


def test_cli_v3_look_writes_no_verdict_if_the_primary_fails(calibrate, monkeypatch):
    res, rework = v3_repo(calibrate, monkeypatch)
    calls = v3_crash_on(monkeypatch, 1, OSError("llama-swap died"))
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 1
    assert calls == ["checker"] and not list(rework.glob("look*_verdicts.csv")) and not (rework / "look_1.md").exists()
    assert len(read(rework / "holdout_looks.csv")) == 2                    # the look still counts
    res2 = calibrate.repo / "results"
    with pytest.raises(KeyboardInterrupt):
        v3_crash_on(monkeypatch, 1, KeyboardInterrupt())
        calibrate(*V3_RUN, "--look", "2", "--technical-retry", "llama-swap died at pair 1")
    assert not (res2 / "referee_rework_v3" / "look_2.md").exists()


def test_cli_v3_look_judges_the_primary_first_whatever_the_toml_order(calibrate, monkeypatch):
    res, rework = v3_repo(calibrate, monkeypatch)
    toml = res / "referee_rework_v2" / "frozen_setups.toml"
    text = toml.read_text(encoding="utf-8")
    head, mini, qwen = text.split("\n[setups.minicheck]")[0], "[setups.minicheck]" + text.split("[setups.minicheck]")[1].split("[setups.qwen]")[0], "[setups.qwen]" + text.split("[setups.qwen]")[1]
    toml.write_text(head + "\n" + qwen + "\n" + mini, encoding="utf-8")
    assert [s["name"] for s in calibration.load_setups(toml, v2=True)] == ["qwen", "minicheck"]
    v3_judge(calibrate, monkeypatch)
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 0
    assert [c["pin"].kind for c in calibrate.state["calls"]] == ["checker", "chat"]
    assert [r["setup"] for r in read(rework / "holdout_looks.csv")] == ["minicheck", "qwen"]


def test_cli_v3_look_needs_the_setups_of_v2_look_1(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    toml = res / "referee_rework_v2" / "frozen_setups.toml"
    text = toml.read_text(encoding="utf-8")
    toml.write_text(text.replace("threshold = 0.22", "threshold = 0.3"), encoding="utf-8")   # a threshold edit
    assert calibrate(*V3_RUN, "--look", "1") == 1
    out = capsys.readouterr().out
    assert "setups of v2 look 1 unchanged" in out and "setup minicheck: setup hash" in out
    toml.write_text(text, encoding="utf-8")
    looks = res / "referee_rework_v2" / "holdout_looks.csv"
    saved = looks.read_text(encoding="utf-8")
    rows = read(looks)
    rows[0]["referee_sha256"] = "d" * 64
    with looks.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=calibration.LOOK_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "setup minicheck: referee sha256" in capsys.readouterr().out
    looks.write_text(saved.splitlines()[0] + "\n" + saved.splitlines()[2] + "\n", encoding="utf-8")   # qwen row only
    assert calibrate(*V3_RUN, "--look", "1") == 1
    assert "setup minicheck has no look-1 row" in capsys.readouterr().out
    assert calibrate.state["judged"] == 0 and not (rework / "holdout_looks.csv").exists()
    looks.write_text(saved, encoding="utf-8")                                # the match passes
    assert calibrate(*V3_RUN, "--look", "1", "--setup", "all") == 0 and calibrate.state["judged"] == 2


def test_cli_v3_look_reports_a_rejected_h3_and_defaults_to_minicheck(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch, verdict=lambda r: "supported")         # never says not_supported
    assert calibrate(*V3_RUN, "--look", "1") == 0
    assert [c["pin"].kind for c in calibrate.state["calls"]] == ["checker"]
    assert not (rework / "look1_qwen_verdicts.csv").exists()
    assert "H3: rejected" in (rework / "look_1.md").read_text(encoding="utf-8")


def test_v3_pairs_are_kept_out_of_every_other_run(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    v3_judge(calibrate, monkeypatch)
    v1_dev_files(res)
    by_prefix = write_labels(calibrate.tmp / "a.csv", [{"pair_id": "w900", "statement": "Fresh", "label": "supported"}])
    by_sentence = write_labels(calibrate.tmp / "b.csv", [{"pair_id": "p900", "statement": "Sentence NUMBER 2 is here",
                                                          "label": "supported"}])
    for csv_path, bad in ((by_prefix, "w900"), (by_sentence, "p900")):
        for words in ((), ("--split", "dev"), ("--round", "v2", "--split", "dev")):
            assert calibrate("run", str(csv_path), *words) == 1
            out = capsys.readouterr().out
            assert bad in out and "v3 holdout pairs are judged only in a sealed look" in out
    assert calibrate.state["judged"] == 0


def test_v3_sentences_are_refused_before_the_seal_too(calibrate, monkeypatch, capsys):
    import assistant.__main__ as cli_mod
    monkeypatch.setattr(cli_mod, "_git", fake_git())
    v1_dev_files(calibrate.repo / "results")
    v3_files(calibrate.repo / "results", 3)                                 # the pairs file only, not sealed
    probe = write_labels(calibrate.tmp / "p.csv", [{"pair_id": "p900", "statement": "sentence number 1 is here",
                                                    "label": "supported"}])
    assert calibrate("run", str(probe), "--round", "v2", "--split", "dev") == 1
    assert "p900" in capsys.readouterr().out and calibrate.state["judged"] == 0


def test_referee_on_a_dev_eval_refuses_v3_runs_until_a_v3_look(calibrate, monkeypatch, capsys):
    res, rework = v3_repo(calibrate, monkeypatch)
    pairs = res / "calibration_v3_pairs.csv"
    rows = read(pairs)
    for r in rows:
        r["run_id"] = "run-v3"
    calibration._write(pairs, rows)
    eval_dir = calibrate.tmp / "eval-x"
    eval_dir.mkdir()
    (eval_dir / "summary.csv").write_text("question,run_id,outcome\nq,run-v3,ok\nq,other,ok\n", encoding="utf-8")
    config = calibrate.tmp / "assistant.toml"
    assert cli.main(["--config", str(config), "referee", str(eval_dir)]) == 2
    out = capsys.readouterr().out
    assert "v3: run-v3" in out and "v2" not in out
    calibration.record_look(rework / "holdout_looks.csv", {"look": 1}, fields=calibration.V3_LOOK_FIELDS)
    capsys.readouterr()
    cli.main(["--config", str(config), "referee", str(eval_dir)])
    assert "these runs hold holdout sentences" not in capsys.readouterr().out
