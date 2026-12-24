"""The referee audit sheet and corrected errors-through, from fixture eval folders (no model)."""
import csv
import json
import random
from pathlib import Path

import pytest

from assistant import referee_audit
from assistant.referee_audit import sample, sample_strata, score, score_strata, score_table, write_sheet, write_strata


def make_eval(tmp_path, verdicts, numeric=()):
    """eval-1 with one ok run whose statement i has verdicts[i]; statements in `numeric` contain a digit."""
    run = tmp_path / "r1"
    run.mkdir()
    texts = [f"Claim number {i} holds" if i not in numeric else f"Claim has {i} items" for i in range(len(verdicts))]
    texts = [f"{t} word{i}" for i, t in enumerate(texts)]
    (run / "sources.json").write_text(json.dumps([{"index": 1, "title": "T", "url": "https://a/1",
                                                   "snippet": "a snippet"}]), encoding="utf-8")
    (run / "referee.json").write_text(json.dumps({"statements": [
        {"text": t, "raw": t, "citations": ["1"], "verdict": v, "referee_failed": False}
        for t, v in zip(texts, verdicts)]}), encoding="utf-8")
    eval_dir = tmp_path / "eval-1"
    eval_dir.mkdir()
    (eval_dir / "summary.csv").write_text("run_id,outcome,question\nr1,ok,q\n", encoding="utf-8")
    return eval_dir, texts


def labelled(tmp_path, texts, labels, weights=None):
    path = tmp_path / "sheet.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, fieldnames=referee_audit.FIELDS)
        w.writeheader()
        for i, label in labels.items():
            w.writerow({"audit_id": f"a{i}", "run_id": "r1", "statement": texts[i],
                        "weight": (weights or {}).get(i, 1), "label": label})
    return path


def test_sample_hides_verdicts_and_overweights_numbers(tmp_path):
    eval_dir, _ = make_eval(tmp_path, ["supported"] * 100, numeric=range(10))
    rows = sample(eval_dir, n=30)
    assert len(rows) == 30 and [r["audit_id"] for r in rows][:2] == ["a001", "a002"]
    assert sum(r["weight"] == 3 for r in rows) / 30 > 0.2   # 10% of the pool, so clearly over-drawn
    out = write_sheet(rows, tmp_path / "out" / "sheet.csv")
    header = out.read_text(encoding="utf-8").splitlines()[0]
    assert "verdict" not in header and "supported" not in out.read_text(encoding="utf-8")
    assert (tmp_path / "out" / "sheet_passages.md").read_text(encoding="utf-8").count("## a") == 30


def test_sample_is_deterministic(tmp_path):
    eval_dir, _ = make_eval(tmp_path, ["supported"] * 50, numeric=range(5))
    first = [r["statement"] for r in sample(eval_dir, n=10)]
    assert first == [r["statement"] for r in sample(eval_dir, n=10)]
    assert first != [r["statement"] for r in sample(eval_dir, n=10, seed=1)]


def test_score_rogan_gladen_and_ppi(tmp_path):
    # referee: statements 0-3 not_supported, 4-9 supported, so raw 0.4
    eval_dir, texts = make_eval(tmp_path, ["not_supported"] * 4 + ["supported"] * 6)
    sheet = labelled(tmp_path, texts, {0: "not_supported", 1: "supported", 4: "supported", 5: "not_supported",
                                       6: "supported", 2: "not_supported"}, weights={1: 3})
    r = score(sheet, eval_dir)
    assert r["n"] == 6 and r["raw_errors_through"] == pytest.approx(0.4)
    assert r["sensitivity"] == pytest.approx(2 / 3)
    assert r["specificity"] == pytest.approx(6 / 7)   # the weight-3 miss counts 1/3
    assert r["rg_errors_through"] == pytest.approx((0.4 + 6 / 7 - 1) / (2 / 3 + 6 / 7 - 1)) and not r["rg_clipped"]
    assert r["ppi_errors_through"] == pytest.approx(0.4 + (-1 / 3 + 1) / (5 + 1 / 3))
    assert "Rogan-Gladen" in score_table(r)


def test_score_clips_negative_rg(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["not_supported"] * 2 + ["supported"] * 8)
    sheet = labelled(tmp_path, texts, {0: "not_supported", 1: "supported", 2: "supported", 3: "supported",
                                       4: "not_supported"})
    r = score(sheet, eval_dir)   # sens 1/2, spec 2/3, raw 0.2: (0.2 + 2/3 - 1) / (1/6) < 0
    assert r["rg_errors_through"] == 0.0 and r["rg_clipped"]


def test_score_rg_undefined_when_referee_is_no_better_than_chance(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["supported"] * 4)
    sheet = labelled(tmp_path, texts, {0: "not_supported", 1: "supported"})   # sens 0, spec 1
    r = score(sheet, eval_dir)
    assert r["rg_errors_through"] is None and r["rg_clipped"]
    assert "undefined" in score_table(r)


def test_score_names_a_statement_missing_from_the_eval(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["supported"] * 3)
    sheet = labelled(tmp_path, ["edited statement"] * 3, {1: "supported"})
    with pytest.raises(ValueError, match="a1"):
        score(sheet, eval_dir)


def test_score_refuses_bad_weight_and_empty_labels(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["supported"] * 3)
    with pytest.raises(ValueError, match="weight"):
        score(labelled(tmp_path, texts, {0: "supported"}, weights={0: "x"}), eval_dir)
    with pytest.raises(ValueError, match="no labelled rows"):
        score(labelled(tmp_path, texts, {0: ""}), eval_dir)


def test_score_table_counts_unclear_verdicts(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["unclear", "supported", "not_supported"])
    sheet = labelled(tmp_path, texts, {0: "supported", 1: "supported", 2: "not_supported"})
    r = score(sheet, eval_dir)
    assert r["unclear"] == 1 and "1 audited statements have an unclear" in score_table(r)


def test_cli_audit_sample_never_overwrites_a_sheet(tmp_path, monkeypatch, capsys):
    from assistant import __main__ as cli
    eval_dir, _ = make_eval(tmp_path, ["supported"] * 5)
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    args = ["--config", str(Path(__file__).parent.parent / "assistant.toml"), "referee", "audit", "sample",
            str(eval_dir)]
    assert cli.main(args) == 0
    sheet = tmp_path / "results" / "referee_audit" / "eval_1.csv"
    sheet.write_text("my labels", encoding="utf-8")
    assert cli.main(args) == 1
    assert "already exists" in capsys.readouterr().out and sheet.read_text(encoding="utf-8") == "my labels"


def test_only_the_candidates_own_rows_are_sampled(tmp_path):
    eval_dir, texts = make_eval(tmp_path, ["supported"] * 3)
    hybrid = tmp_path / "r2"
    hybrid.mkdir()
    (hybrid / "referee.json").write_text(json.dumps({"statements": [
        {"text": "Hybrid only sentence", "raw": "", "citations": ["1"], "verdict": "supported"}]}), encoding="utf-8")
    (eval_dir / "summary.csv").write_text("run_id,outcome,mode\nr1,ok,local\nr2,ok,hybrid\n", encoding="utf-8")
    assert {r["statement"] for r in sample(eval_dir, n=30)} == set(texts)


def test_cli_audit_sample_writes_nothing_for_an_empty_draw(tmp_path, monkeypatch, capsys):
    from assistant import __main__ as cli
    eval_dir, _ = make_eval(tmp_path, [])
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    args = ["--config", str(Path(__file__).parent.parent / "assistant.toml"), "referee", "audit", "sample",
            str(eval_dir)]
    assert cli.main(args) == 1
    assert not (tmp_path / "results" / "referee_audit").exists()


# --- the two-stratum audit of a scoring 2 eval ------------------------------------------------

def make_v2_eval(tmp_path, outcomes: dict, *, name="eval-2", scoring=2):
    """An ok local run with `outcomes` (outcome -> how many statements), each citing sources 1 and 2.
    A statement's text does not name its outcome."""
    run = tmp_path / "r1"
    run.mkdir(exist_ok=True)
    (run / "sources.json").write_text(json.dumps([
        {"index": 1, "title": "First", "url": "https://a/1", "snippet": "alpha snippet"},
        {"index": 2, "title": "=Second", "url": "https://a/2", "snippet": "beta snippet"}]), encoding="utf-8")
    listed = [o for o, count in outcomes.items() for _ in range(count)]
    random.Random(5).shuffle(listed)
    statements = [{"text": f"Sentence {i:03d} holds", "judged_text": f"Sentence {i:03d} holds",
                   "citations": ["1", "2"], "outcome": o, "broken": [],
                   "verdict": "unclear" if o == "unclear" else "supported"} for i, o in enumerate(listed)]
    (run / "referee.json").write_text(json.dumps({"summary": {"scoring": scoring, "complete": True},
                                                  "statements": statements}), encoding="utf-8")
    eval_dir = tmp_path / name
    eval_dir.mkdir()
    (eval_dir / "summary.csv").write_text("run_id,outcome,mode,question\nr1,ok,local,q\n", encoding="utf-8")
    return eval_dir, {s["text"]: s["outcome"] for s in statements}


def fill(sheet, outcome_of, bad: dict):
    """Label the sheet: the first bad[stratum] rows of a stratum not_supported, the rest supported."""
    with sheet.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    left = dict(bad)
    for row in rows:
        stratum = "rejected" if outcome_of[row["statement"]] == "not_supported" else "accepted"
        row["label"] = "not_supported" if left.get(stratum, 0) > 0 else "supported"
        left[stratum] = left.get(stratum, 0) - 1
    rewrite(sheet, rows)
    return rows


def rewrite(sheet, rows):
    with sheet.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=referee_audit.STRATA_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


@pytest.mark.parametrize("rejected, accepted, want", [(7, 200, (7, 33)), (50, 100, (20, 20)), (3, 5, (3, 5))])
def test_strata_sizes(tmp_path, rejected, accepted, want):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": rejected, "supported": accepted - 2,
                                                   "supported_together": 2, "label": 9, "gap": 9, "uncited": 9,
                                                   "broken_only": 9, "unclear": 9})
    rows, key = sample_strata(eval_dir)
    drawn = [outcome_of[r["statement"]] for r in rows]
    assert (drawn.count("not_supported"), len(drawn) - drawn.count("not_supported")) == want
    assert set(drawn) <= {"not_supported", "supported", "supported_together"}
    assert key["statements"] == rejected + accepted + 27   # all but labels and gaps
    assert [r["audit_id"] for r in rows] == [f"a{n:03d}" for n in range(1, len(rows) + 1)]


def test_strata_sheet_and_passages_are_blind(tmp_path):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": 7, "supported": 30, "supported_together": 30})
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    assert sheet.read_bytes().startswith(b"\xef\xbb\xbf")
    text = sheet.read_text(encoding="utf-8-sig")
    assert text.splitlines()[0] == "audit_id,run_id,statement,source,label"
    assert "First; =Second" in text
    passages = (eval_dir / "audit_passages.md").read_text(encoding="utf-8")
    for leak in ("supported", "verdict", "stratum", "rejected", "accepted", "weight", "together"):
        assert leak not in text and leak not in passages.lower()
    # every entry shows every cited source's passages, whatever its outcome
    entries = ("\n" + passages).split("\n## ")[1:]
    assert len(entries) == 40
    assert all(e.count("### [1]") == 1 and e.count("### [2]") == 1 and "beta snippet" in e for e in entries)
    # shuffled: the seven rejected do not sit together
    where = [i for i, r in enumerate(rows) if outcome_of[r["statement"]] == "not_supported"]
    assert where != list(range(where[0], where[0] + 7))
    assert json.loads((eval_dir / "audit_key.json").read_text(encoding="utf-8")) == key


def test_strata_cells_are_guarded_against_formulas(tmp_path):
    eval_dir, _ = make_v2_eval(tmp_path, {"supported": 1})
    rows, key = sample_strata(eval_dir)
    rows[0]["statement"] = "=1+1"
    text = write_strata(rows, key, tmp_path / "s.csv").read_text(encoding="utf-8-sig")
    assert ",'=1+1," in text


def test_strata_same_seed_same_sheet(tmp_path):
    eval_dir, _ = make_v2_eval(tmp_path, {"not_supported": 30, "supported": 60})
    texts = lambda **kw: [r["statement"] for r in sample_strata(eval_dir, **kw)[0]]
    assert texts() == texts() != texts(seed=1)


def test_strata_needs_a_scoring_2_referee_file(tmp_path):
    eval_dir, _ = make_v2_eval(tmp_path, {"supported": 3}, scoring=1)
    with pytest.raises(ValueError, match="scoring 2"):
        sample_strata(eval_dir)


def test_score_strata_corrects_within_each_stratum(tmp_path):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": 20, "supported": 80})
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    fill(sheet, outcome_of, {"rejected": 5, "accepted": 1})
    r = score_strata(sheet, eval_dir / "audit_key.json")
    assert r["raw"] == pytest.approx(0.20) and r["corrected"] == pytest.approx(0.09)
    assert (r["n"], r["unclear"]) == (40, 0)
    assert 0 <= r["ci_low"] < r["corrected"] < r["ci_high"] <= 1
    assert r == score_strata(sheet, eval_dir / "audit_key.json")   # fixed seed


def test_score_strata_counts_uncited_and_broken_without_labels(tmp_path):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": 2, "supported": 4, "uncited": 2,
                                                   "broken_only": 1, "unclear": 1, "gap": 5})
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    fill(sheet, outcome_of, {})   # every drawn sentence turns out fine
    r = score_strata(sheet, eval_dir / "audit_key.json")
    assert r["raw"] == pytest.approx(0.5) and r["corrected"] == pytest.approx(0.3)


def test_score_strata_leaves_unclear_labels_out(tmp_path):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": 4, "supported": 6})
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    filled = fill(sheet, outcome_of, {"rejected": 3})
    first = next(r for r in filled if r["label"] == "supported" and outcome_of[r["statement"]] == "not_supported")
    first["label"] = "Unclear"   # Excel may capitalise
    rewrite(sheet, filled)
    r = score_strata(sheet, eval_dir / "audit_key.json")
    assert r["corrected"] == pytest.approx(0.4) and (r["n"], r["unclear"]) == (10, 1)   # 4 * 3/3 of 10
    for row in filled:
        if outcome_of[row["statement"]] == "not_supported":
            row["label"] = "unclear"
    rewrite(sheet, filled)
    with pytest.raises(ValueError, match="rejected"):   # no rate to stand on
        score_strata(sheet, eval_dir / "audit_key.json")


def test_score_strata_refuses_unlabelled_missing_and_bad_rows(tmp_path):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"supported": 6})
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    filled = fill(sheet, outcome_of, {})
    for change, match in ((filled[:2] + [{**filled[2], "label": ""}] + filled[3:], "a003"),
                          (filled[:3] + [{**filled[3], "label": "yes"}] + filled[4:], "a004"),
                          (filled[:4] + filled[5:], "a005"),
                          (filled + [filled[0]], "a001"),
                          (filled[:5] + [{**filled[5], "run_id": "other"}], "a006")):
        rewrite(sheet, change)
        with pytest.raises(ValueError, match=match):
            score_strata(sheet, eval_dir / "audit_key.json")


def test_cli_strata_sample_and_score(tmp_path, monkeypatch, capsys):
    from assistant import __main__ as cli
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"not_supported": 20, "supported": 80})
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    base = ["--config", str(Path(__file__).parent.parent / "assistant.toml"), "referee", "audit"]
    assert cli.main([*base, "sample", str(eval_dir), "--strata"]) == 0
    sheet = eval_dir / "audit.csv"   # under the git-ignored runs folder, not results/
    assert sheet.is_file() and (eval_dir / "audit_passages.md").is_file()
    assert not (tmp_path / "results").exists()
    assert cli.main([*base, "sample", str(eval_dir), "--strata"]) == 1
    assert "already exists" in capsys.readouterr().out
    assert cli.main([*base, "score", str(sheet), "--strata"]) == 1   # not labelled yet
    assert "a001" in capsys.readouterr().out
    fill(sheet, outcome_of, {"rejected": 5, "accepted": 1})
    assert cli.main([*base, "score", str(sheet), "--strata"]) == 0
    saved = json.loads((tmp_path / "results" / "bench_v2_audit" / "eval-2.json").read_text(encoding="utf-8"))
    assert saved["corrected"] == pytest.approx(0.09)
    out = capsys.readouterr().out
    assert "9.0%" in out and "The raw number decides the pass." in out


# --- fix round 1 -------------------------------------------------------------------------------

def v2_sheet(tmp_path, outcomes, **kwargs):
    """A sampled and written strata sheet: (eval dir, outcome by text, sheet, key)."""
    eval_dir, outcome_of = make_v2_eval(tmp_path, outcomes)
    rows, key = sample_strata(eval_dir, **kwargs)
    return eval_dir, outcome_of, write_strata(rows, key, eval_dir / "audit.csv"), eval_dir / "audit_key.json"


def test_interval_is_not_zero_width_when_no_label_is_bad(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"supported": 80}, n=39)
    fill(sheet, outcome_of, {})
    r = score_strata(sheet, key)
    assert r["corrected"] == 0 and r["ci_low"] == 0 and r["ci_high"] > 0.01
    assert r == score_strata(sheet, key)   # fixed seed


def test_interval_contains_an_estimate_at_the_edge(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"not_supported": 80}, max_rejected=40)
    fill(sheet, outcome_of, {"rejected": 40})
    r = score_strata(sheet, key)
    assert r["corrected"] == 1 and r["ci_high"] == 1 and 0.9 < r["ci_low"] < 1


def test_a_fully_labelled_stratum_is_fixed(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"not_supported": 4, "supported": 6})
    fill(sheet, outcome_of, {"rejected": 3, "accepted": 2})
    r = score_strata(sheet, key)
    assert r["ci_low"] == r["corrected"] == r["ci_high"] == pytest.approx(0.5)


def test_an_unclear_label_leaves_a_fully_sampled_stratum_drawn(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"not_supported": 4, "supported": 6})
    rows = fill(sheet, outcome_of, {"rejected": 4})
    next(r for r in rows if r["label"] == "not_supported")["label"] = "unclear"
    rewrite(sheet, rows)
    r = score_strata(sheet, key)
    assert r["unclear"] == 1 and r["ci_low"] < r["corrected"] == r["ci_high"] == pytest.approx(0.4)


@pytest.mark.parametrize("kwargs", [{"n": 20}, {"n": 0}, {"n": -1}, {"max_rejected": 0}])
def test_strata_refuses_an_n_that_empties_a_stratum(tmp_path, kwargs):
    eval_dir, _ = make_v2_eval(tmp_path, {"not_supported": 30, "supported": 30})
    with pytest.raises(ValueError, match="stratum|sentences"):
        sample_strata(eval_dir, **kwargs)


def test_score_strata_refuses_an_edited_statement(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"supported": 6})
    filled = fill(sheet, outcome_of, {})
    rewrite(sheet, filled[:2] + [{**filled[2], "statement": "Something else"}] + filled[3:])
    with pytest.raises(ValueError, match="a003.*statement"):
        score_strata(sheet, key)


def test_statement_hash_ignores_the_guard_line_endings_and_outer_spaces(tmp_path):
    eval_dir, _ = make_v2_eval(tmp_path, {"supported": 1})
    path = tmp_path / "r1" / "referee.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["statements"][0]["text"] = "=Total\nis 5"
    path.write_text(json.dumps(saved), encoding="utf-8")
    rows, key = sample_strata(eval_dir)
    sheet = write_strata(rows, key, eval_dir / "audit.csv")
    row = {k: rows[0][k] for k in referee_audit.STRATA_FIELDS} | {"label": "supported"}
    for text in ("'=Total\nis 5", "  =Total\r\nis 5 "):
        rewrite(sheet, [{**row, "statement": text}])
        assert score_strata(sheet, eval_dir / "audit_key.json")["n"] == 1


@pytest.mark.parametrize("delimiter", [";", "\t"])
def test_score_strata_reads_other_delimiters(tmp_path, delimiter):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"not_supported": 4, "supported": 6})
    filled = fill(sheet, outcome_of, {"rejected": 3})
    with sheet.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=referee_audit.STRATA_FIELDS, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(filled)
    assert score_strata(sheet, key)["corrected"] == pytest.approx(0.3)


def test_score_strata_names_a_cp1252_save_and_a_missing_header(tmp_path):
    _, outcome_of, sheet, key = v2_sheet(tmp_path, {"supported": 3})
    filled = fill(sheet, outcome_of, {})
    text = sheet.read_text(encoding="utf-8-sig")
    sheet.write_bytes(text.replace("First", "Caf\u00e9").encode("cp1252"))
    with pytest.raises(ValueError, match="UTF-8"):
        score_strata(sheet, key)
    sheet.write_text(text.split("\n", 1)[1], encoding="utf-8")
    with pytest.raises(ValueError, match="header"):
        score_strata(sheet, key)
    assert filled


def test_passages_give_each_sources_url_and_stored_text(tmp_path):
    eval_dir, _ = make_v2_eval(tmp_path, {"not_supported": 2, "supported": 2})
    (tmp_path / "r1" / "pages").mkdir()
    (tmp_path / "r1" / "pages" / "1.txt").write_text("alpha page", encoding="utf-8")
    write_strata(*sample_strata(eval_dir), eval_dir / "audit.csv")
    entries = ("\n" + (eval_dir / "audit_passages.md").read_text(encoding="utf-8")).split("\n## ")[1:]
    stored = f"Stored text: {tmp_path.name}/r1/pages/1.txt"
    assert len(entries) == 4
    assert all("URL: https://a/1\n" + stored in e and "URL: https://a/2\nStored text: none" in e for e in entries)


def strata_cli(tmp_path, monkeypatch):
    from assistant import __main__ as cli
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    base = ["--config", str(Path(__file__).parent.parent / "assistant.toml"), "referee", "audit"]
    return lambda *args: cli.main([*base, *map(str, args), "--strata"])


def test_cli_strata_key_option_and_no_overwrite_of_a_key(tmp_path, monkeypatch, capsys):
    eval_dir, outcome_of = make_v2_eval(tmp_path, {"supported": 6})
    run = strata_cli(tmp_path, monkeypatch)
    assert run("sample", eval_dir) == 0
    sheet = eval_dir / "audit.csv"
    fill(sheet, outcome_of, {})
    renamed = sheet.rename(eval_dir / "mine.csv")
    capsys.readouterr()
    assert run("score", renamed) == 1
    out = capsys.readouterr().out
    assert "mine_key.json" in out and "--key" in out
    assert run("score", renamed, "--key", eval_dir / "audit_key.json") == 0
    capsys.readouterr()
    assert run("sample", eval_dir) == 1   # the csv is gone, the key is not
    assert "audit_key.json already exists" in capsys.readouterr().out and not sheet.exists()


def test_cli_strata_warns_when_the_question_is_not_found(tmp_path, monkeypatch, capsys):
    eval_dir, _ = make_v2_eval(tmp_path, {"supported": 3})
    assert strata_cli(tmp_path, monkeypatch)("sample", eval_dir) == 0
    assert "Warning: no question text for run r1" in capsys.readouterr().out


def test_cli_strata_passages_carry_the_question_when_found(tmp_path, monkeypatch, capsys):
    eval_dir, _ = make_v2_eval(tmp_path, {"supported": 3})
    questions = tmp_path / "questions.toml"
    questions.write_text('[[question]]\nid = "q"\ntext = "What holds?"\n', encoding="utf-8")
    (eval_dir / "manifest.json").write_text(json.dumps({"bench": {"question_files": [str(questions)]}}),
                                            encoding="utf-8")
    assert strata_cli(tmp_path, monkeypatch)("sample", eval_dir) == 0
    assert "Warning" not in capsys.readouterr().out
    assert (eval_dir / "audit_passages.md").read_text(encoding="utf-8").count("Question: What holds?") == 3
