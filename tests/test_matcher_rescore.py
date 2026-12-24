"""Matcher v2 re-score and single-spelling audit: files in, files out, no model."""
import csv
import json

from assistant import __main__ as cli
from assistant import matcher_rescore as mr

QUESTIONS = """
[[question]]
id = "dash-q"
text = "How does the thing work?"
expect = [["cross-attention"], ["index"], ["alpha", "beta gamma"]]

[[question]]
id = "plain-q"
text = "What is plain?"
expect = [["alpha"]]
"""
QUESTIONS_2 = """
[[question]]
id = "other-q"
text = "Other question about Foo?"
expect = [["lazy imports", "lazy import"], ["Python 3.15"], ["two workers"]]
"""


def make_run(eval_dir, name, report, statements, facts):
    run = eval_dir / name
    run.mkdir(parents=True)
    (run / "report.md").write_text(report, encoding="utf-8")
    rows = [{"text": s, "raw": s + " [1].", "citations": ["1"], "verdict": v, "referee_failed": False}
            for s, v in statements]
    (run / "referee.json").write_text(json.dumps({"summary": {"facts_right": facts}, "statements": rows,
                                                  "judgements": []}), encoding="utf-8")


def make_eval(tmp_path):
    ev = tmp_path / "eval-1"
    ev.mkdir()
    (ev / "manifest.json").write_text(json.dumps({"default_tier": "local",
                                                  "bench": {"candidate": "gemma-e4b"}}), encoding="utf-8")
    make_run(ev, "dash-q_local_1", "# T\n\nCross attention links them. Two indices exist.\n\n## Sources\n\n[1] cross-attention\n",
             [("Cross attention links the layers", "supported"), ("Indices exist", "supported"),
              ("beta gamma was absent", "not_supported")], 0.0)
    make_run(ev, "plain-q_local_1", "# T\n\nAlpha is here.\n", [("Alpha is here", "supported")], 1.0)
    make_run(ev, "gone-q_local_1", "# T\n\nAlpha.\n", [("Alpha", "supported")], 1.0)
    return ev


def make_questions(tmp_path):
    folder = tmp_path / "evals"
    folder.mkdir()
    (folder / "a_questions.toml").write_text(QUESTIONS, encoding="utf-8")
    (folder / "b_questions.toml").write_text(QUESTIONS_2, encoding="utf-8")
    (folder / "notes.toml").write_text("ignored = true\n", encoding="utf-8")
    return folder


def read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_rescore_writes_per_fact_rows_and_new_matches(tmp_path):
    ev, folder, out = make_eval(tmp_path), make_questions(tmp_path), tmp_path / "out"
    result = mr.rescore([ev], out, folder)
    rows = read(out / "per_fact.csv")
    assert list(rows[0]) == mr.PER_FACT_COLUMNS
    assert len(rows) == 4   # 3 groups of dash-q + 1 of plain-q; gone-q is skipped
    assert result["skipped"] == 1
    dash = {r["group_index"]: r for r in rows if r["question"] == "dash-q"}
    first = dash["0"]
    assert (first["eval"], first["candidate"], first["mode"], first["run"]) == ("eval-1", "gemma-e4b", "local", "1")
    assert first["terms"] == "cross-attention"
    assert (first["referee_v1"], first["referee_v2"], first["body_v1"], first["body_v2"]) == ("false", "true", "false", "true")
    assert first["referee_v2_kind"] == "normalized" and first["referee_v2_term"] == "cross-attention"
    assert "Cross attention" in first["referee_v2_snippet"] and first["body_v2_kind"] == "normalized"
    assert (first["matcher_version_old"], first["matcher_version_new"], first["new_match"]) == ("1", "2", "true")
    assert dash["1"]["referee_v2_kind"] == "plural" and dash["1"]["new_match"] == "true"
    assert dash["2"]["terms"] == "alpha | beta gamma"
    assert (dash["2"]["referee_v2"], dash["2"]["body_v2"], dash["2"]["new_match"]) == ("false", "false", "false")
    plain = next(r for r in rows if r["question"] == "plain-q")
    assert (plain["referee_v1"], plain["referee_v2"], plain["new_match"]) == ("true", "true", "false")
    assert plain["referee_v2_kind"] == "exact"
    new = read(out / "new_matches.csv")
    assert len(new) == 2 and list(new[0])[-1] == "van_verdict" and new[0]["van_verdict"] == ""


def test_rescore_summary_and_v1_agreement(tmp_path):
    ev, folder, out = make_eval(tmp_path), make_questions(tmp_path), tmp_path / "out"
    result = mr.rescore([ev], out, folder)
    assert result["agree"] == 2 and result["disagree"] == []
    text = (out / "summary.md").read_text(encoding="utf-8")
    assert "eval-1" in text and "local" in text
    assert "2 of 2 runs" in text and "skipped" in text
    assert "not changed" in text and "not comparable" in text
    assert "normalized: 1" in text and "plural: 1" in text


def test_rescore_lists_disagreeing_run(tmp_path):
    ev, folder, out = make_eval(tmp_path), make_questions(tmp_path), tmp_path / "out"
    data = json.loads((ev / "plain-q_local_1" / "referee.json").read_text(encoding="utf-8"))
    data["summary"]["facts_right"] = 0.0
    (ev / "plain-q_local_1" / "referee.json").write_text(json.dumps(data), encoding="utf-8")
    result = mr.rescore([ev], out, folder)
    assert result["agree"] == 1 and len(result["disagree"]) == 1
    assert "plain-q_local_1" in (out / "summary.md").read_text(encoding="utf-8")


def test_rescore_joins_trace_category(tmp_path):
    ev, folder, out = make_eval(tmp_path), make_questions(tmp_path), tmp_path / "out"
    trace = tmp_path / "trace.csv"
    trace.write_text("eval,question,mode,group,category\neval-1,dash-q,local,1,in_report_rejected\n", encoding="utf-8")
    mr.rescore([ev], out, folder, trace=trace)
    rows = read(out / "per_fact.csv")
    assert "trace_category_v1" in rows[0]
    by = {(r["question"], r["group_index"]): r["trace_category_v1"] for r in rows}
    assert by[("dash-q", "1")] == "in_report_rejected" and by[("dash-q", "0")] == ""


def test_audit_lists_single_spelling_groups(tmp_path):
    folder = make_questions(tmp_path)
    table = mr.audit(folder)
    assert "dash-q" in table and "cross-attention" in table
    assert "normalized" in table and "plural" in table
    assert "| lazy imports" not in table   # two spellings: not listed
    assert "Python 3.15" in table and "number" in table
    assert "single-spelling groups: 5" in table
    assert "alpha" in table   # plain-q's "alpha" is one spelling
    assert "no v2 leaks" in table


def test_audit_reports_a_v2_leak(tmp_path):
    folder = tmp_path / "evals"
    folder.mkdir()
    (folder / "x_questions.toml").write_text(
        '[[question]]\nid = "leaky"\ntext = "What are cross attention layers?"\nexpect = [["cross-attention"]]\n',
        encoding="utf-8")
    table = mr.audit(folder)
    assert "leak" in table and "leaky" in table and "no v2 leaks" not in table


def test_cli_matcher_rescore_and_audit(tmp_path, capsys):
    ev, folder, out = make_eval(tmp_path), make_questions(tmp_path), tmp_path / "out"
    config = tmp_path / "assistant.toml"
    config.write_text('[assistant]\ndefault_tier = "local"\nruns_dir = "%s"\n\n[tiers.local]\nkind = "local"\n'
                      'base_url = "http://127.0.0.1:1234/v1"\nmodel = "gemma"\n' % (tmp_path / "runs").as_posix(),
                      encoding="utf-8")
    base = ["--config", str(config), "matcher"]
    assert cli.main(base + ["rescore", str(ev), "--out", str(out), "--questions-dir", str(folder)]) == 0
    assert (out / "per_fact.csv").is_file() and (out / "summary.md").is_file()
    target = tmp_path / "sub" / "audit.md"
    assert cli.main(base + ["audit", "--out", str(target), "--questions-dir", str(folder)]) == 0
    assert "dash-q" in target.read_text(encoding="utf-8")
    assert cli.main(base + ["rescore", "--out", str(out)]) == 1   # no eval dirs


def test_audit_marks_a_leak_that_v1_also_has(tmp_path):
    folder = tmp_path / "evals"
    folder.mkdir()
    (folder / "x_questions.toml").write_text(
        '[[question]]\nid = "both"\ntext = "Explain cross-attention."\nexpect = [["cross-attention"]]\n\n'
        '[[question]]\nid = "v2only"\ntext = "What are cross attention layers?"\nexpect = [["cross-attention"]]\n',
        encoding="utf-8")
    lines = mr.audit(folder).splitlines()
    both = [l for l in lines if l.startswith("- ") and ": both:" in l]
    only = [l for l in lines if l.startswith("- ") and ": v2only:" in l]
    assert both and both[0].endswith("(also v1)")
    assert only and "(also v1)" not in only[0]
