"""The bench scorecard: quality per question, the paired bootstrap tie rule, ranking, and refusals."""
import csv
import json
from dataclasses import replace
from pathlib import Path

import pytest

from assistant import __main__ as cli
from assistant import scorecard
from assistant.bench_spec import REFEREE_CAVEAT, PassLine, load_bench
from assistant.ledger import LEDGER_FIELDS, read_ledger, record_attempt
from assistant.manifest import sha256_file
from assistant.referee import PROMPT_HASH, PROMPT_VERSION, describe, prompt_hash_for, setup_hash
from assistant.scorecard import (Card, Pairwise, ScorecardRefused, build_cards, outcome_section, paired_bootstrap,
                                 per_question, rank, referee_family, scorecard_markdown, write_scorecard)

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "evals" / "bench_v1.toml"
SPEC = load_bench(SPEC_PATH)
PASS = PassLine(min_facts_right=0.75, max_errors_through=0.05)
SUMMARY_FIELDS = ("question", "mode", "run", "outcome", "research_s", "verify_s", "repair_s", "min_free_ram_mb",
                  "run_id", "claims_before", "check_errors")
REFEREE_FIELDS = ("question", "run", "mode", "run_id", "statements", "not_supported", "referee_failed", "facts_right",
                  "errors_through", "complete", "referee_sha256", "prompt_version", "prompt_hash", "setup_hash")
CALIBRATION = """# Referee calibration: referee

**PASS**

- supported recall: 95 of 100 = 0.950; 95% interval 0.888 to 0.979; minimum 0.9 (pass)
- not_supported recall: 44 of 50 = 0.880; 95% interval 0.762 to 0.944; minimum 0.85 (pass)
- labelled unclear (excluded): 3
- prompt hash: """ + PROMPT_HASH + "\n"


def make_eval(root: Path, name: str, runs: list[dict], *, version=1, split="dev", candidate="gemma-e4b",
              tree_clean=True, offload=(49, 49), referee=True, gguf=None, questions=None, runs_per_q=1,
              spec_sha=None, search=None):
    """An eval folder: manifest.json with a bench block, summary.csv, and referee.csv for the ok runs.
    Each run dict: question, outcome (default ok), minutes, facts, errors (the share of `statements`,
    default 100, that are not_supported), referee_failed (statements), complete, mode, run."""
    out = root / name
    out.mkdir(parents=True)
    qfile = out / "questions.toml"   # stands in for the question files the eval ran with
    qfile.write_text("# the questions\n", encoding="utf-8")
    summary, refs = [], []
    for n, r in enumerate(runs):
        run_id = f"{name}-r{n}"
        minutes = r.get("minutes", 10)
        row = {"question": r["question"], "mode": r.get("mode", "local"), "run": r.get("run", 1),
               "outcome": r.get("outcome", "ok"), "research_s": minutes * 60 * 0.6, "verify_s": minutes * 60 * 0.3,
               "repair_s": minutes * 60 * 0.1, "min_free_ram_mb": r.get("ram", 4000), "run_id": run_id,
               "claims_before": r.get("claims_before", ""), "check_errors": r.get("check_errors", "")}
        if row["outcome"] != "ok":
            row["verify_s"] = row["repair_s"] = ""
        summary.append(row)
        if row["outcome"] == "ok":
            statements, errors = r.get("statements", 100), r.get("errors", 0.02)
            refs.append({"question": r["question"], "run": row["run"], "mode": row["mode"], "run_id": run_id,
                         "statements": statements, "not_supported": round(errors * statements),
                         "referee_failed": r.get("referee_failed", 0),
                         "facts_right": r.get("facts", 0.8), "errors_through": errors,
                         "complete": r.get("complete", True), "referee_sha256": SPEC.referee.sha256, "prompt_version": PROMPT_VERSION,
                         "prompt_hash": PROMPT_HASH, "setup_hash": r.get("setup_hash", setup_hash(SPEC.referee))})
    with (out / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary)
    if referee:
        with (out / "referee.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=REFEREE_FIELDS)
            writer.writeheader()
            writer.writerows(refs)
    bench = {"version": version, "split": split, "candidate": candidate, "candidate_key": f"key-{name}",
             "candidate_gguf_sha256": "a" * 64, "tree_clean": tree_clean,
             "spec": {"path": "evals/bench_v1.toml", "sha256": spec_sha or sha256_file(SPEC_PATH)},
             "ledger": "results/bench_ledger.csv" if split == "test" else None,
             "question_files": {str(qfile): sha256_file(qfile)},
             "offload": list(offload) if offload else None}
    if search is not None:
        bench["search"] = search   # runs from before the fallback flag have no such key
    ids = questions or list(dict.fromkeys(r["question"] for r in runs if r.get("mode", "local") == "local"))
    manifest = {"git_dirty": True, "runs": runs_per_q, "questions": ids, "bench": bench,
                "gguf": gguf or {"GEMMA_GGUF": {"path": "D:\\models\\gemma-4-e4b-it-qat.gguf"},
                                 "MINICHECK_GGUF": {"path": "D:\\models\\granite-4.2-8b-Q6_K.gguf"}}}
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return out


def questions(n, **run):
    return [{"question": f"q{i:02d}", **run} for i in range(n)]


def card(name, facts, errors=None, minutes=10.0, fit=()):
    """A card from per-question lists (all questions shared)."""
    errors = errors if errors is not None else [0.0] * len(facts)
    per_q = {f"q{i:02d}": {"facts_right": f, "errors_through": e, "minutes": minutes}
             for i, (f, e) in enumerate(zip(facts, errors))}
    mean = lambda values: sum(values) / len(values)
    return Card(candidate=name, candidate_key=f"key-{name}", eval_id=f"eval-{name}", bench_version=1,
                fit=list(fit), facts_right=mean(facts), facts_ci=None, errors_through=mean(errors), errors_ci=None,
                median_minutes=minutes, per_question=per_q, flags=[], passes=False)


# --- quality per question ---------------------------------------------------------------------

def test_quality_counts_failed_run_as_zero_facts(tmp_path):
    out = make_eval(tmp_path, "eval-a", [
        {"question": "q1", "run": 1, "facts": 0.8, "errors": 0.0, "minutes": 10},
        {"question": "q1", "run": 2, "facts": 0.6, "errors": 0.1, "minutes": 20},
        {"question": "q2", "run": 1, "outcome": "no_report", "minutes": 5},
        {"question": "q1", "run": 1, "mode": "hybrid", "facts": 1.0, "errors": 0.0},
    ])
    found = per_question(out)
    assert set(found) == {"q1", "q2"}   # local rows only
    assert found["q1"]["facts_right"] == pytest.approx(0.7)
    assert found["q1"]["errors_through"] == pytest.approx(0.05)
    assert found["q1"]["minutes"] == pytest.approx(15)
    assert found["q2"] == {"facts_right": 0.0, "errors_through": None, "minutes": pytest.approx(3),   # research only
                           "statements": 0, "not_supported": 0, "referee_failed": 0}
    assert per_question(out, mode="hybrid")["q1"]["facts_right"] == 1.0


def test_a_question_without_expect_groups_has_no_facts_score(tmp_path):
    out = make_eval(tmp_path, "eval-a", [{"question": "q1", "facts": ""}, {"question": "q2", "facts": 0.5}])
    found = per_question(out)
    assert found["q1"]["facts_right"] is None and found["q2"]["facts_right"] == 0.5


# --- the paired bootstrap -----------------------------------------------------------------------

def test_paired_bootstrap_identical_is_tied():
    a = {f"q{i}": v for i, v in enumerate([0.2, 0.9, 0.5, 0.7, 0.4])}
    mean, low, high = paired_bootstrap(a, dict(a))
    assert mean == 0 and low <= 0 <= high


def test_paired_bootstrap_clear_difference_and_noise():
    a = {f"q{i}": 0.9 for i in range(10)}
    b = {f"q{i}": 0.5 for i in range(10)}
    mean, low, high = paired_bootstrap(a, b)
    assert mean == pytest.approx(0.4) and low > 0
    noisy_b = {f"q{i}": (1.0 if i % 2 else 0.8) for i in range(10)}
    _, low, high = paired_bootstrap({f"q{i}": 0.9 for i in range(10)}, noisy_b)
    assert low < 0 < high


def test_paired_bootstrap_uses_shared_questions_and_skips_none():
    a = {"q1": 0.9, "q2": 0.9, "q3": None, "q4": 0.1}
    b = {"q1": 0.5, "q2": 0.5, "q3": 0.0, "q5": 0.0}
    mean, low, high = paired_bootstrap(a, b, n=200)
    assert (mean, low, high) == (pytest.approx(0.4), pytest.approx(0.4), pytest.approx(0.4))


def test_paired_bootstrap_refuses_when_no_question_is_shared():
    with pytest.raises(ValueError):
        paired_bootstrap({"q1": 0.5}, {"q2": 0.5})


# --- ranking ----------------------------------------------------------------------------------

def test_rank_quality_beats_speed():
    slow_good = card("A", [0.9] * 10, minutes=50)
    fast_poor = card("B", [0.5] * 10, minutes=5)
    assert [c.candidate for c in rank([fast_poor, slow_good], PASS)] == ["A", "B"]


def test_rank_tie_goes_to_faster():
    facts = [0.8, 0.6, 0.9, 0.7, 1.0, 0.5]
    slow, fast = card("slow", facts, minutes=40), card("fast", facts, minutes=20)
    assert [c.candidate for c in rank([slow, fast], PASS)] == ["fast", "slow"]


def test_rank_errors_break_a_facts_tie():
    facts = [0.8] * 10
    careful = card("careful", facts, errors=[0.0] * 10, minutes=50)
    sloppy = card("sloppy", facts, errors=[0.2] * 10, minutes=5)
    assert [c.candidate for c in rank([sloppy, careful], PASS)] == ["careful", "sloppy"]


def test_a_measure_with_fewer_than_10_shared_questions_is_tied():
    good, poor = card("good", [0.9] * 9, minutes=50), card("poor", [0.5] * 9, minutes=5)
    assert [c.candidate for c in rank([good, poor], PASS)] == ["poor", "good"]   # tied on 9: faster wins
    good, poor = card("good", [0.9] * 10, minutes=50), card("poor", [0.5] * 10, minutes=5)
    assert [c.candidate for c in rank([good, poor], PASS)] == ["good", "poor"]


def cycle_cards():
    """The reviewer's example: A beats B on facts; A and C, B and C tie on facts, so the faster wins:
    C beats A, B beats C. A cycle, so every Copeland score is 0 and facts_right orders them."""
    return [card("A", [0.9] * 10, minutes=20), card("B", [0.6] * 10, minutes=5),
            card("C", [0, 1, 1, 1, 0, 1, 1, 0, 1, 1], minutes=10)]


def test_rank_is_the_same_for_every_input_order():
    import itertools
    orders = {tuple(c.candidate for c in rank(list(p), PASS)) for p in itertools.permutations(cycle_cards())}
    assert orders == {("A", "C", "B")}


def test_rank_by_copeland_score():
    # D beats everyone on facts; E and F tie with each other on everything but E is faster
    d = card("D", [0.95] * 10, minutes=30)
    e = card("E", [0.5] * 10, minutes=10)
    f = card("F", [0.5] * 10, minutes=20)
    assert [c.candidate for c in rank([f, e, d], PASS)] == ["D", "E", "F"]


def test_scorecard_notes_a_cycle_and_the_shared_question_count():
    ranked = rank(cycle_cards(), PASS)
    text = scorecard_markdown(ranked, SPEC, None)
    assert "Ranks 1–3 are not separable on this bench (A, C, B)" in text
    assert "10 shared questions" in text
    plain = scorecard_markdown(rank([card("D", [0.95] * 10), card("E", [0.5] * 10)], PASS), SPEC, None)
    assert "not separable" not in plain


def test_ranking_paragraph_states_what_the_tests_assume():
    text = scorecard_markdown([card("A", [0.9] * 10)], SPEC, None)
    assert "no multiple-comparison correction" in text
    assert "both produced a report" in text
    assert "unpaired" in text and "at least 10" in text


def test_rank_fit_failure_last():
    unfit = card("unfit", [1.0] * 10, minutes=5, fit=["ram"])
    fit_ok = card("ok", [0.5] * 10, minutes=50)
    ranked = rank([unfit, fit_ok], PASS)
    assert [c.candidate for c in ranked] == ["ok", "unfit"]
    assert ranked[1].passes is False


def test_rank_sets_passes_from_the_pass_line():
    good = card("good", [0.8] * 5, errors=[0.04] * 5)
    few_facts = card("few", [0.7] * 5, errors=[0.0] * 5)
    leaky = card("leaky", [0.9] * 5, errors=[0.06] * 5)
    ranked = {c.candidate: c.passes for c in rank([good, few_facts, leaky], PASS)}
    assert ranked == {"good": True, "few": False, "leaky": False}


def test_rank_refuses_candidates_with_no_shared_questions():
    a = card("A", [0.9] * 3)
    b = card("B", [0.5] * 3)
    b.per_question = {f"other{k}": v for k, v in b.per_question.items()}
    with pytest.raises(ScorecardRefused):
        rank([a, b], PASS)


# --- building cards ---------------------------------------------------------------------------

def test_referee_family_flag(tmp_path):
    assert referee_family("D:\\models\\gemma-4-e4b-it.gguf", "D:\\models\\Gemma_3_27b.gguf")
    assert referee_family("Qwen3.5-9B-Q4_K_M.gguf", "/models/qwen3.5_27b.gguf")
    assert not referee_family("gemma-4-e4b.gguf", "qwen3.5-27b.gguf")
    assert not referee_family("", "")
    same = make_eval(tmp_path, "eval-a", questions(3), gguf={
        "GEMMA_GGUF": {"path": "D:\\models\\gemma-4-e4b-it-qat.gguf"},
        "MINICHECK_GGUF": {"path": "D:\\models\\gemma-4-12b-it-qat.gguf"}})
    other = make_eval(tmp_path, "eval-b", questions(3))
    (a,), _ = build_cards([same], SPEC, env={})
    (b,), _ = build_cards([other], SPEC, env={})
    assert "referee family" in a.flags and "referee family" not in b.flags


def test_scorecard_flags_fallback_and_replay(tmp_path):
    marked = make_eval(tmp_path, "eval-a", questions(3), search={"tavily_fallback": True, "snapshot": "replay"})
    plain = make_eval(tmp_path, "eval-b", questions(3), search={"tavily_fallback": False, "snapshot": "record"})
    old = make_eval(tmp_path, "eval-c", questions(3))   # an old manifest: no search key
    (a, b, c), _ = build_cards([marked, plain, old], SPEC, env={})
    assert "fallback on" in a.flags and "replayed" in a.flags
    assert not {"fallback on", "replayed"} & set(b.flags) and not {"fallback on", "replayed"} & set(c.flags)


def test_card_numbers_fit_and_unknown_gpu(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(4, facts=0.8, errors=0.02, minutes=10) +
                    [{"question": "q04", "outcome": "no_report"}], offload=None)
    (c,), reference = build_cards([out], SPEC, env={})
    assert reference == []
    assert c.candidate == "gemma-e4b" and c.eval_id == "eval-a" and c.bench_version == 1
    assert c.facts_right == pytest.approx(0.64)    # 4 x 0.8 and a failed run's 0
    assert c.errors_through == pytest.approx(0.02)
    assert c.fit == ["errors"]                      # 1 of 5 runs ended without a report
    assert "gpu?" in c.flags
    assert c.facts_ci[0] <= c.facts_right <= c.facts_ci[1]


def test_missing_local_runs_count_as_failed_runs(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(2, facts=1.0), questions=["q00", "q01", "q02"])
    (c,), _ = build_cards([out], SPEC, env={})
    assert c.per_question["q02"]["facts_right"] == 0.0 and "errors" in c.fit


def test_every_non_local_mode_is_a_reference_row(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3, facts=0.6) + questions(3, mode="hybrid", facts=0.9)
                    + questions(3, mode="local-tavily", facts=0.7) + questions(3, mode="hybrid-local", facts=0.8))
    cards, reference = build_cards([out], SPEC, env={})
    assert len(cards) == 1 and cards[0].facts_right == pytest.approx(0.6)
    assert sorted((r.mode, round(r.facts_right, 2)) for r in reference) == [
        ("hybrid", 0.9), ("hybrid-local", 0.8), ("local-tavily", 0.7)]


def test_hybrid_rows_are_reference_not_ranked(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3, facts=0.6) + questions(3, mode="hybrid", facts=0.9))
    cards, reference = build_cards([out], SPEC, env={})
    assert len(cards) == 1 and cards[0].facts_right == pytest.approx(0.6)
    assert len(reference) == 1 and reference[0].facts_right == pytest.approx(0.9)
    text = scorecard_markdown(rank(cards, SPEC.pass_line), SPEC, None, reference=reference)
    assert "Reference (not ranked)" in text
    assert text.index("Reference (not ranked)") > text.index("| 1 |")


def test_scorecard_refuses_mixed_versions(tmp_path):
    a = make_eval(tmp_path, "eval-a", questions(3), version=1)
    b = make_eval(tmp_path, "eval-b", questions(3), version=2)
    with pytest.raises(ScorecardRefused, match="version"):
        build_cards([a, b], SPEC, env={})


def test_scorecard_refuses_mixed_splits_and_other_spec_versions(tmp_path):
    a = make_eval(tmp_path, "eval-a", questions(3), split="dev")
    b = make_eval(tmp_path, "eval-b", questions(3), split="test")
    with pytest.raises(ScorecardRefused, match="split"):
        build_cards([a, b], SPEC, env={})
    c = make_eval(tmp_path, "eval-c", questions(3), version=2)
    with pytest.raises(ScorecardRefused, match="version"):
        build_cards([c], SPEC, env={})   # one eval, but not the spec's version


def test_scorecard_refuses_an_eval_that_is_not_a_bench_run(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3))
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    del manifest["bench"]
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ScorecardRefused, match="bench"):
        build_cards([out], SPEC, env={})


def test_scorecard_refuses_incomplete_referee_runs_and_names_them(tmp_path):
    out = make_eval(tmp_path, "eval-a", [{"question": "q1"}, {"question": "q2", "complete": False}])
    with pytest.raises(ScorecardRefused, match="eval-a-r1") as exc:
        build_cards([out], SPEC, env={})
    assert "eval-a-r0" not in str(exc.value) and "assistant referee" in str(exc.value)


def test_scorecard_refuses_ok_runs_the_referee_has_not_scored(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(2), referee=False)
    with pytest.raises(ScorecardRefused, match="eval-a-r0"):
        build_cards([out], SPEC, env={})


def test_scorecard_refuses_another_referee_prompt_version(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(2))
    text = (out / "referee.csv").read_text(encoding="utf-8").replace(f",{PROMPT_VERSION},{PROMPT_HASH}", f",{PROMPT_VERSION + 1},{PROMPT_HASH}")
    (out / "referee.csv").write_text(text, encoding="utf-8")
    with pytest.raises(ScorecardRefused, match="prompt"):
        build_cards([out], SPEC, env={})


def committed(*eval_ids):
    lines = [",".join(LEDGER_FIELDS)] + [f"1,gemma-e4b,key-{e},{'a' * 64},c0ffee,test,{e},started,2026-11-15,"
                                          for e in eval_ids]
    return "\n".join(lines)


def test_test_split_refusals(tmp_path):
    no_referee = make_eval(tmp_path, "eval-a", [{"question": "q1", "outcome": "no_report"}], split="test",
                           referee=False)
    with pytest.raises(ScorecardRefused, match="referee.csv"):
        build_cards([no_referee], SPEC, env={}, committed_ledger=committed("eval-a"))
    dirty = make_eval(tmp_path, "eval-b", questions(2), split="test", tree_clean=False)
    with pytest.raises(ScorecardRefused, match="tree"):
        build_cards([dirty], SPEC, env={}, committed_ledger=committed("eval-b"))
    uncommitted = make_eval(tmp_path, "eval-c", questions(2), split="test")
    with pytest.raises(ScorecardRefused, match="commit"):
        build_cards([uncommitted], SPEC, env={}, committed_ledger=committed("eval-b"))
    with pytest.raises(ScorecardRefused, match="commit"):
        build_cards([uncommitted], SPEC, env={}, committed_ledger=None)
    other_spec = make_eval(tmp_path, "eval-d", questions(2), split="test", spec_sha="0" * 64)
    with pytest.raises(ScorecardRefused, match="spec"):
        build_cards([other_spec], SPEC, env={}, committed_ledger=committed("eval-d"),
                    spec_sha256=sha256_file(SPEC_PATH))
    fine = make_eval(tmp_path, "eval-e", questions(2), split="test")
    cards, _ = build_cards([fine], SPEC, env={}, committed_ledger=committed("eval-e"),
                           spec_sha256=sha256_file(SPEC_PATH))
    assert cards[0].split == "test"


# --- the scorecard ----------------------------------------------------------------------------

def test_scorecard_has_caveat(tmp_path):
    a = make_eval(tmp_path, "eval-a", questions(5, facts=0.9, errors=0.01))
    cards, _ = build_cards([a], SPEC, env={})
    text = scorecard_markdown(rank(cards, SPEC.pass_line), SPEC, CALIBRATION)
    assert REFEREE_CAVEAT in text
    assert "supported recall: 95 of 100" in text and "not_supported recall: 44 of 50" in text
    assert "gemma-e4b" in text and "bench v1" in text.lower()
    missing = scorecard_markdown(cards, SPEC, None)
    assert REFEREE_CAVEAT in missing and "not calibrated" in missing.lower()


def test_write_scorecard_writes_markdown_and_csv(tmp_path):
    a = make_eval(tmp_path, "eval-a", questions(10, facts=0.9, errors=0.01, minutes=10))
    b = make_eval(tmp_path, "eval-b", questions(10, facts=0.5, errors=0.01, minutes=5), candidate="qwen-9b")
    cards, _ = build_cards([a, b], SPEC, env={})
    out = tmp_path / "results" / "bench_v1_scorecard.md"
    write_scorecard(out, rank(cards, SPEC.pass_line), SPEC, calibration_md=CALIBRATION)
    assert REFEREE_CAVEAT in out.read_text(encoding="utf-8")
    with out.with_suffix(".csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [(r["rank"], r["candidate"], r["passes"]) for r in rows] == [("1", "gemma-e4b", "True"),
                                                                        ("2", "qwen-9b", "False")]
    assert rows[0]["fit"] == "pass" and float(rows[0]["facts_right"]) == pytest.approx(0.9)
    assert [r["result"] for r in rows] == ["pass", "miss"]


def test_an_errored_attempt_shows_its_scored_result():
    good = card("good", [0.9] * 10)
    good.ledger_status = "error"
    ranked = rank([good, card("poor", [0.5] * 10)], PASS)
    assert "error (scored passed)" in scorecard_markdown(ranked, SPEC, None)
    ranked[0].passes = False
    assert "error (scored missed)" in scorecard_markdown(ranked, SPEC, None)


# --- the CLI ----------------------------------------------------------------------------------

CONFIG = """
[assistant]
default_tier = "local"
runs_dir = "{runs}"

[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "gemma"
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A stand-in for REPO_ROOT with the ledger, and a fake git whose HEAD holds `state["head"]`."""
    root = tmp_path / "repo"
    (root / "results").mkdir(parents=True)
    monkeypatch.setattr(cli, "REPO_ROOT", root)
    ledger = root / "results" / "bench_ledger.csv"
    ledger.write_text(",".join(LEDGER_FIELDS) + "\n", encoding="utf-8")
    state = {"head": ""}
    monkeypatch.setattr(cli, "_git", lambda *args: state["head"] if args[0] == "show" else "")
    config = tmp_path / "assistant.toml"
    config.write_text(CONFIG.format(runs=(tmp_path / "runs").as_posix()), encoding="utf-8")

    def go(*argv):
        return cli.main(["--config", str(config), "scorecard", *argv, "--bench", str(SPEC_PATH)])
    go.ledger, go.state, go.root = ledger, state, root
    return go


def attempt(ledger, eval_id):
    record_attempt(ledger, {"bench_version": 1, "candidate": "gemma-e4b", "candidate_key": f"key-{eval_id}",
                            "gguf_sha256": "a" * 64, "git_commit": "c0ffee", "split": "test", "eval_id": eval_id})


def test_cli_scorecard_marks_test_attempts_passed_or_missed(repo, tmp_path, capsys):
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    poor = make_eval(tmp_path / "runs", "eval-poor", questions(10, facts=0.5, errors=0.01), split="test")
    for name in ("eval-good", "eval-poor"):
        attempt(repo.ledger, name)
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()   # the attempts are committed
    out = tmp_path / "card.md"
    assert repo(str(good), str(poor), "--out", str(out)) == 0
    assert {r["eval_id"]: r["status"] for r in read_ledger(repo.ledger)} == {"eval-good": "passed",
                                                                             "eval-poor": "missed"}
    assert REFEREE_CAVEAT in out.read_text(encoding="utf-8") and out.with_suffix(".csv").is_file()
    assert REFEREE_CAVEAT in capsys.readouterr().out


def test_cli_scorecard_refuses_an_uncommitted_attempt_and_leaves_the_ledger(repo, tmp_path, capsys):
    good = make_eval(tmp_path / "runs", "eval-good", questions(5, facts=0.9), split="test")
    attempt(repo.ledger, "eval-good")   # recorded, but HEAD still holds the header only
    repo.state["head"] = ",".join(LEDGER_FIELDS)
    before = repo.ledger.read_text(encoding="utf-8")
    out = tmp_path / "card.md"
    assert repo(str(good), "--out", str(out)) == 1
    assert "commit" in capsys.readouterr().out
    assert repo.ledger.read_text(encoding="utf-8") == before and not out.exists()


def test_cli_scorecard_dev_split_writes_no_ledger(repo, tmp_path):
    a = make_eval(tmp_path / "runs", "eval-a", questions(3))
    before = repo.ledger.read_text(encoding="utf-8")
    assert repo(str(a), "--out", str(tmp_path / "card.md")) == 0
    assert repo.ledger.read_text(encoding="utf-8") == before


def test_cli_scorecard_refuses_mixed_versions_with_exit_1(repo, tmp_path, capsys):
    a = make_eval(tmp_path / "runs", "eval-a", questions(3), version=1)
    b = make_eval(tmp_path / "runs", "eval-b", questions(3), version=2)
    assert repo(str(a), str(b), "--out", str(tmp_path / "card.md")) == 1
    assert "refused" in capsys.readouterr().out.lower()


def test_cli_scorecard_keeps_an_error_attempt(repo, tmp_path):
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    attempt(repo.ledger, "eval-good")
    from assistant.ledger import finish_attempt
    finish_attempt(repo.ledger, "eval-good", "error")   # a run had no checked report
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    out = tmp_path / "card.md"
    assert repo(str(good), "--out", str(out)) == 0
    assert [r["status"] for r in read_ledger(repo.ledger)] == ["error"]
    assert "error (scored passed)" in out.read_text(encoding="utf-8")
    with out.with_suffix(".csv").open(encoding="utf-8") as handle:
        assert next(csv.DictReader(handle))["result"] == "error (scored passed)"


def test_cli_scorecard_checks_every_attempt_before_writing_any(repo, tmp_path, capsys):
    a = make_eval(tmp_path / "runs", "eval-a", questions(10, facts=0.9), split="test")
    b = make_eval(tmp_path / "runs", "eval-b", questions(10, facts=0.5), split="test")
    attempt(repo.ledger, "eval-a")
    attempt(repo.ledger, "eval-b")
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    lines = repo.ledger.read_text(encoding="utf-8").splitlines(keepends=True)
    repo.ledger.write_text("".join(lines[:2]), encoding="utf-8")   # the working copy lost eval-b
    before = repo.ledger.read_text(encoding="utf-8")
    out = tmp_path / "card.md"
    assert repo(str(a), str(b), "--out", str(out)) == 1
    assert "eval-b" in capsys.readouterr().out
    assert repo.ledger.read_text(encoding="utf-8") == before and not out.exists()


def test_cli_scorecard_default_paths_are_in_the_repo(repo, tmp_path, monkeypatch):
    (repo.root / "results" / "calibration_v1_referee-minicheck.md").write_text(CALIBRATION, encoding="utf-8")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    a = make_eval(tmp_path / "runs", "eval-a", questions(3))
    assert repo(str(a)) == 0
    written = repo.root / "results" / "bench_v1_dev_scorecard.md"   # the dev split never takes the test name
    assert not (repo.root / "results" / "bench_v1_scorecard.md").exists()
    assert "supported recall: 95 of 100" in written.read_text(encoding="utf-8")
    assert written.with_suffix(".csv").is_file() and not (elsewhere / "results").exists()


def test_cli_scorecard_refuses_to_change_a_final_status(repo, tmp_path, capsys):
    """A missed attempt can't be scored again as passed (say, after the referee.csv was edited)."""
    from assistant.ledger import finish_attempt
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    attempt(repo.ledger, "eval-good")
    finish_attempt(repo.ledger, "eval-good", "missed")
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    before = repo.ledger.read_text(encoding="utf-8")
    out = tmp_path / "card.md"
    assert repo(str(good), "--out", str(out)) == 1
    printed = capsys.readouterr().out
    assert "Scorecard refused" in printed and "eval-good" in printed and "already missed" in printed
    assert "Traceback" not in printed
    assert repo.ledger.read_text(encoding="utf-8") == before and not out.exists()


def test_cli_scorecard_run_again_with_the_same_result_is_fine(repo, tmp_path):
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    attempt(repo.ledger, "eval-good")
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    out = tmp_path / "card.md"
    assert repo(str(good), "--out", str(out)) == 0
    assert repo(str(good), "--out", str(out)) == 0
    assert [r["status"] for r in read_ledger(repo.ledger)] == ["passed"]


def test_cli_scorecard_says_how_to_recover_when_the_ledger_is_locked(repo, tmp_path, monkeypatch, capsys):
    from assistant import ledger as ledger_module
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    attempt(repo.ledger, "eval-good")
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    before = repo.ledger.read_text(encoding="utf-8")

    def locked(src, dst):
        raise PermissionError(13, "The process cannot access the file", str(dst))
    monkeypatch.setattr(ledger_module.os, "replace", locked)
    assert repo(str(good), "--out", str(tmp_path / "card.md")) == 1
    printed = capsys.readouterr().out
    assert "Close results/bench_ledger.csv (e.g. in Excel) and run: python -m assistant" in printed
    assert "scorecard" in printed and str(good) in printed
    assert repo.ledger.read_text(encoding="utf-8") == before



def test_cli_scorecard_test_split_keeps_the_plain_name(repo, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    good = make_eval(tmp_path / "runs", "eval-good", questions(10, facts=0.9, errors=0.01), split="test")
    attempt(repo.ledger, "eval-good")
    repo.state["head"] = repo.ledger.read_text(encoding="utf-8").strip()
    assert repo(str(good)) == 0
    assert (repo.root / "results" / "bench_v1_scorecard.md").is_file()
    assert not (repo.root / "results" / "bench_v1_test_scorecard.md").exists()


# --- the question files an eval ran with (I2) ---------------------------------------------------

def test_scorecard_refuses_an_eval_whose_question_file_changed(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3))
    build_cards([out], SPEC, env={})
    (out / "questions.toml").write_text("# other questions\n", encoding="utf-8")
    with pytest.raises(ScorecardRefused, match="eval-a.*questions.toml changed"):
        build_cards([out], SPEC, env={})
    (out / "questions.toml").unlink()
    with pytest.raises(ScorecardRefused, match="gone"):
        build_cards([out], SPEC, env={})


def test_scorecard_reads_relative_question_files_from_the_repo_root(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3))
    (tmp_path / "evals").mkdir()
    qfile = tmp_path / "evals" / "q.toml"
    qfile.write_text("x", encoding="utf-8")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["question_files"] = {"evals/q.toml": sha256_file(qfile)}
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    build_cards([out], SPEC, env={}, repo_root=tmp_path)
    with pytest.raises(ScorecardRefused, match="gone"):
        build_cards([out], SPEC, env={}, repo_root=tmp_path / "elsewhere")


# --- referee failures (I5) and the prompt hash (I6) ---------------------------------------------

def test_card_shows_the_referee_failed_share(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(10, statements=100, referee_failed=1) +
                    [{"question": "q10", "outcome": "no_report"}])
    (c,), _ = build_cards([out], SPEC, env={})
    assert c.referee_failed_share == pytest.approx(0.01)   # 10 of 1000 statements
    text = scorecard_markdown(rank([c], SPEC.pass_line), SPEC, None)
    assert "Referee failed" in text and "| 1.0% |" in text


def test_scorecard_refuses_a_card_above_the_referee_failed_limit(tmp_path):
    over = make_eval(tmp_path, "eval-a", questions(10, statements=100, referee_failed=3))
    with pytest.raises(ScorecardRefused, match="eval-a.*3.0%.*2.0%"):
        build_cards([over], SPEC, env={})
    at = make_eval(tmp_path, "eval-b", questions(10, statements=100, referee_failed=2))
    build_cards([at], SPEC, env={})   # 2.0% is not above the limit
    hybrid = make_eval(tmp_path, "eval-c", questions(3) + questions(3, mode="hybrid", referee_failed=50))
    with pytest.raises(ScorecardRefused, match="hybrid"):
        build_cards([hybrid], SPEC, env={})


def test_scorecard_refuses_a_referee_csv_without_the_failed_count(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(2))
    with (out / "referee.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["referee_failed"] = ""
    with (out / "referee.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REFEREE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ScorecardRefused, match="referee_failed"):
        build_cards([out], SPEC, env={})


def test_scorecard_refuses_another_prompt_hash_or_referee_file(tmp_path):
    from dataclasses import replace
    out = make_eval(tmp_path, "eval-a", questions(2))
    pinned = replace(SPEC, referee=replace(SPEC.referee, prompt_hash="0" * 64))
    with pytest.raises(ScorecardRefused, match="prompt hash"):
        build_cards([out], pinned, env={})
    build_cards([out], replace(SPEC, referee=replace(SPEC.referee, prompt_hash=PROMPT_HASH)), env={})
    text = (out / "referee.csv").read_text(encoding="utf-8").replace(",True," + SPEC.referee.sha256 + ",", ",True," + "AB" * 32 + ",")
    (out / "referee.csv").write_text(text, encoding="utf-8")
    build_cards([out], replace(SPEC, referee=replace(SPEC.referee, sha256="ab" * 32)), env={})   # any case
    with pytest.raises(ScorecardRefused, match="another referee file"):
        build_cards([out], replace(SPEC, referee=replace(SPEC.referee, sha256="cd" * 32)), env={})


# --- errors through is pooled (M4) --------------------------------------------------------------

def test_errors_through_is_pooled_over_all_final_statements(tmp_path):
    """3 of 10 statements on one question and 0 of 90 on the other: pooled 3 of 100 = 3%, where the
    mean of the per-question shares would say 15%."""
    out = make_eval(tmp_path, "eval-a", [
        {"question": "q1", "statements": 10, "errors": 0.3},
        {"question": "q2", "statements": 90, "errors": 0.0},
        {"question": "q3", "outcome": "no_report"},
    ])
    (c,), _ = build_cards([out], SPEC, env={})
    assert c.errors_through == pytest.approx(0.03)
    assert c.per_question["q1"]["errors_through"] == pytest.approx(0.3)   # pairs still compare per question
    assert c.per_question["q3"]["errors_through"] is None
    low, high = c.errors_ci
    assert 0.0 <= low <= 0.03 <= high
    text = scorecard_markdown(rank([c], SPEC.pass_line), SPEC, None)
    assert "pooled over all final statements" in text


def test_errors_through_pools_the_runs_of_one_question(tmp_path):
    out = make_eval(tmp_path, "eval-a", [
        {"question": "q1", "run": 1, "statements": 10, "errors": 0.5},
        {"question": "q1", "run": 2, "statements": 40, "errors": 0.0},
    ], runs_per_q=2)
    found = per_question(out)
    assert found["q1"]["errors_through"] == pytest.approx(0.1)   # 5 of 50, not the mean 25%


def test_the_pass_line_uses_the_pooled_errors_through(tmp_path):
    many = [{"question": f"q{i:02d}", "statements": 100, "errors": 0.04, "facts": 0.9} for i in range(9)]
    short = [{"question": "q09", "statements": 4, "errors": 0.5, "facts": 0.9}]   # 2 of 4: a 50% question
    out = make_eval(tmp_path, "eval-a", many + short)
    (c,), _ = build_cards([out], SPEC, env={})
    assert c.errors_through == pytest.approx(38 / 904)   # pooled: under 5%, so it passes
    assert rank([c], SPEC.pass_line)[0].passes   # the mean of shares (8.6%) would have missed


# --- Copeland ties (Da) ------------------------------------------------------------------------

def test_equal_copeland_scores_are_ordered_by_their_head_to_head(monkeypatch):
    """D beats A, A beats B, B beats C, every other pair tied: A and B both score 0, and A beat B,
    so A ranks above B even though B has the higher facts right."""
    d, a = card("D", [0.5] * 10), card("A", [0.6] * 10)
    b, c = card("B", [0.9] * 10), card("C", [0.4] * 10)
    wins = {("D", "A"), ("A", "B"), ("B", "C")}

    def fake_pairwise(cards):
        fits = [x for x in cards if not x.fit]
        found = []
        for i, x in enumerate(fits):
            for y in fits[i + 1:]:
                winner = x if (x.candidate, y.candidate) in wins else y if (y.candidate, x.candidate) in wins else None
                found.append(Pairwise(x, y, None, 0, None, 0, winner, "facts right" if winner else "tie"))
        return found
    monkeypatch.setattr(scorecard, "pairwise", fake_pairwise)
    import itertools
    orders = {tuple(x.candidate for x in rank(list(p), PASS)) for p in itertools.permutations([d, a, b, c])}
    assert orders == {("D", "A", "B", "C")}


def test_ranking_paragraph_names_the_head_to_head_tie_break():
    text = scorecard_markdown([card("A", [0.9] * 10)], SPEC, None)
    assert "head-to-head" in text


def test_scorecard_refuses_another_referee_setup(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(2, setup_hash="f" * 64))
    with pytest.raises(ScorecardRefused, match="referee setup"):
        build_cards([out], SPEC, env={})


def test_a_calibration_report_from_another_prompt_is_not_quoted():
    cards = rank([card("good", [0.9] * 10)], PASS)
    assert "supported recall: 95 of 100" in scorecard_markdown(cards, SPEC, CALIBRATION)
    for stale in (CALIBRATION.replace(PROMPT_HASH, "0" * 64), CALIBRATION.split("- prompt hash")[0]):
        text = scorecard_markdown(cards, SPEC, stale)
        assert "stale calibration report (prompt hash differs)" in text and "95 of 100" not in text


# --- the referee's measured error rates ---------------------------------------------------------

def test_scorecard_states_the_referee_error_rates_after_the_first_caveat():
    text = scorecard_markdown(rank([card("A", [0.9] * 10)], PASS), SPEC, None)
    head = text.split(REFEREE_CAVEAT, 1)[1]
    para = head.strip().split("\n\n")[0]
    assert para.startswith("Referee error rates:")
    assert "checker minicheck at 0.219902 with doc_prefix" in para
    assert "92.9%" in para and "60.0%" in para and "about 40.0% of unsupported statements pass" in para
    assert "referee calibration v3 holdout look 1" in para
    assert "about 7.1% of supported statements are counted as errors" in para
    assert "off in either direction" in para and "claim and source pairs" in para
    assert "also judged by the referee" in para and "compared on equal terms" in para
    assert "lower bound" not in para and "true share" not in para
    assert "—" not in para


def test_scorecard_says_when_the_referee_rates_were_not_measured():
    spec = replace(SPEC, referee=replace(SPEC.referee, measured_on=""))
    text = scorecard_markdown(rank([card("A", [0.9] * 10)], PASS), spec, None)
    assert "Referee error rates: not measured ([referee] measured_on is empty)." in text
    assert "92.9%" not in text


def test_the_csv_carries_the_referee_rates_on_every_row(tmp_path):
    ranked = rank([card("A", [0.9] * 10)], PASS)
    reference = [replace(card("R", [0.8] * 10), mode="hybrid")]
    write_scorecard(tmp_path / "card.md", ranked, SPEC, reference=reference)
    with (tmp_path / "card.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
        handle.seek(0)
        assert next(csv.reader(handle))[-2:] == ["referee_supported_recall", "referee_not_supported_recall"]
    assert len(rows) == 2
    assert all((r["referee_supported_recall"], r["referee_not_supported_recall"]) == ("0.929", "0.6") for r in rows)
    unmeasured = replace(SPEC, referee=replace(SPEC.referee, measured_on=""))
    write_scorecard(tmp_path / "blank.md", ranked, unmeasured, reference=reference)
    with (tmp_path / "blank.csv").open(encoding="utf-8") as handle:
        assert all((r["referee_supported_recall"], r["referee_not_supported_recall"]) == ("", "")
                   for r in csv.DictReader(handle))


def _setup_lines(setup, sha):
    return (f"- referee setup: {describe(SPEC.referee)} (setup hash {setup})\n"
            f"- referee GGUF sha256: {sha}\n")


def test_a_calibration_report_for_another_referee_setup_is_stale():
    cards = rank([card("good", [0.9] * 10)], PASS)
    same = CALIBRATION + _setup_lines(setup_hash(SPEC.referee), SPEC.referee.sha256)
    assert "supported recall: 95 of 100" in scorecard_markdown(cards, SPEC, same)
    for stale in (CALIBRATION + _setup_lines("f" * 64, SPEC.referee.sha256),
                  CALIBRATION + _setup_lines(setup_hash(SPEC.referee), "e" * 64)):
        text = scorecard_markdown(cards, SPEC, stale)
        assert "stale calibration report (referee setup differs)" in text and "95 of 100" not in text
    # a report written before those lines existed is judged by the prompt hash alone
    assert "supported recall: 95 of 100" in scorecard_markdown(cards, SPEC, CALIBRATION)
    # no pinned file hash: only the setup hash can make it stale
    unpinned = replace(SPEC, referee=replace(SPEC.referee, sha256=""))
    assert "95 of 100" in scorecard_markdown(cards, unpinned, CALIBRATION + _setup_lines(setup_hash(SPEC.referee), "e" * 64))


def test_scorecard_prints_check_error_share(tmp_path):
    out = make_eval(tmp_path, "eval-a", questions(3, claims_before=20, check_errors=1))
    (built,), _ = build_cards([out], SPEC, env={})
    assert built.check_error_share == 3 / 60
    text = scorecard_markdown([built], SPEC, None)
    assert "| Check errors |" in text and "| 5.0% |" in text
    plain = make_eval(tmp_path, "eval-b", questions(3))   # an eval from before the column existed
    (old,), _ = build_cards([plain], SPEC, env={})
    assert old.check_error_share is None


def test_check_error_share_is_unknown_without_the_column(tmp_path):
    out = make_eval(tmp_path, "eval-c", questions(2, claims_before=20))
    text = (out / "summary.csv").read_text(encoding="utf-8").splitlines()
    names = text[0].split(",")
    drop = names.index("check_errors")
    kept = [",".join(v for i, v in enumerate(line.split(",")) if i != drop) for line in text]
    (out / "summary.csv").write_text("\n".join(kept) + "\n", encoding="utf-8")
    (old,), _ = build_cards([out], SPEC, env={})
    assert old.check_error_share is None


def test_scorecard_refuses_a_test_eval_that_breaks_a_pin(tmp_path):
    from assistant.bench_spec import Pins, question_file_hash
    from assistant.detail_check import DETAIL_CHECK_VERSION
    from assistant.remarks import REMARK_RULE_VERSION
    fine = make_eval(tmp_path, "eval-a", questions(2), split="test")
    path = fine / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    tiers = {name: {"model": "gemma"} for name in ("local", "local-backup", "referee-minicheck")}
    manifest.update(seed=1, tiers=tiers,
                    server={"llama_cpp_build": "b1", "commands_resolved": {"gemma": "srv"}})
    path.write_text(json.dumps(manifest), encoding="utf-8")
    hashes = {name: question_file_hash(Path(name)) for name in manifest["bench"]["question_files"]}
    pins = Pins("b1", 1, hashes, {"gemma": "srv"}, DETAIL_CHECK_VERSION, REMARK_RULE_VERSION, 1)
    args = dict(env={}, committed_ledger=committed("eval-a"))
    assert build_cards([fine], replace(SPEC, pins=pins), **args)[0]
    with pytest.raises(ScorecardRefused, match="eval-a: llama.cpp build: pinned b2, found b1"):
        build_cards([fine], replace(SPEC, pins=replace(pins, llama_cpp_build="b2")), **args)
    with pytest.raises(ScorecardRefused, match="not pinned"):
        build_cards([fine], replace(SPEC, pins=replace(pins, commands={"other": "srv"})), **args)
    manifest["tiers"].pop("local")   # nothing says which model the candidate was
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ScorecardRefused, match="no model known for tier local"):
        build_cards([fine], replace(SPEC, pins=pins), **args)


def test_a_crlf_question_file_matches_its_pin_in_the_scorecard(tmp_path):
    from assistant.bench_spec import Pins
    from assistant.detail_check import DETAIL_CHECK_VERSION
    from assistant.remarks import REMARK_RULE_VERSION
    fine = make_eval(tmp_path, "eval-a", questions(2), split="test")
    path = fine / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    qfile = Path(next(iter(manifest["bench"]["question_files"])))
    lf = qfile.read_bytes().replace(b"\r\n", b"\n")
    qfile.write_bytes(lf)
    pinned = {str(qfile): sha256_file(qfile)}
    qfile.write_bytes(lf.replace(b"\n", b"\r\n"))   # a Windows checkout: the run records these bytes
    manifest["bench"]["question_files"] = {str(qfile): sha256_file(qfile)}
    tiers = {name: {"model": "gemma"} for name in ("local", "local-backup", "referee-minicheck")}
    manifest.update(seed=1, tiers=tiers,
                    server={"llama_cpp_build": "b1", "commands_resolved": {"gemma": "srv"}})
    path.write_text(json.dumps(manifest), encoding="utf-8")
    pins = Pins("b1", 1, pinned, {"gemma": "srv"}, DETAIL_CHECK_VERSION, REMARK_RULE_VERSION, 1)
    assert build_cards([fine], replace(SPEC, pins=pins), env={}, committed_ledger=committed("eval-a"))[0]


def test_a_variance_probe_is_never_shown_as_pass_or_miss(repo, tmp_path):
    good = make_eval(tmp_path / "runs", "eval-probe", questions(10, facts=0.9, errors=0.01))
    manifest = json.loads((good / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["run_class"] = "variance_probe"
    (good / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    out = tmp_path / "card.md"
    assert repo(str(good), "--out", str(out)) == 0
    text = out.read_text(encoding="utf-8")
    (row,) = [line for line in text.splitlines() if line.startswith("| 1 |")]
    assert row.endswith("| - |") and "variance probe" in row
    with out.with_suffix(".csv").open(encoding="utf-8") as handle:
        first = next(csv.DictReader(handle))
    assert first["result"] == "-" and first["passes"] == ""


# --- scoring 2 --------------------------------------------------------------------------------

GOLDEN = ROOT / "tests" / "data"
SPEC2 = replace(SPEC, version=2, scoring=2,
                referee=replace(SPEC.referee, prompt_hash=prompt_hash_for(2), measured_on="a test holdout",
                                measured_supported_recall=0.9, measured_not_supported_recall=0.7))
V2_DEFAULTS = {"statements": 10, "cited": 9, "uncited": 0, "supported": 10, "not_supported": 0, "unclear": 0,
               "referee_failed": 0, "labels": 0, "gaps": 0, "skipped": 0, "broken_only": 0,
               "supported_together": 0, "broken_citations": 0, "broken_statements": 0, "facts_total": 4,
               "facts_accepted": 3, "facts_in_sources": 1, "facts_absent": 0}


def v1_cards(tmp_path):
    """A v1 scorecard with two candidates, a hybrid reference and a run without a report."""
    a = make_eval(tmp_path, "eval-a", questions(10, facts=0.9, errors=0.01, claims_before=20, check_errors=1)
                  + questions(3, mode="hybrid", facts=0.7))
    b = make_eval(tmp_path, "eval-b", questions(9, facts=0.5, errors=0.02, minutes=5)
                  + [{"question": "q09", "outcome": "no_report"}], candidate="qwen-9b")
    cards, reference = build_cards([a, b], SPEC, env={})
    return rank(cards, SPEC.pass_line), reference


def test_v1_markdown_is_unchanged(tmp_path):
    cards, reference = v1_cards(tmp_path)
    out = tmp_path / "card.md"
    write_scorecard(out, cards, SPEC, calibration_md=CALIBRATION, reference=reference)
    for suffix in (".md", ".csv"):
        assert out.with_suffix(suffix).read_text(encoding="utf-8") == (
            GOLDEN / f"scorecard_v1{suffix}").read_text(encoding="utf-8")


def make_v2(root, name, runs, *, files=None, candidate="gemma-e4b", drop=(), scoring=2, search=True,
            failed=True):
    """A bench v2 eval. Each run dict: question, outcome, minutes, facts, mode, and any V2_DEFAULTS column.
    files: question file name -> question ids (each expects 4 facts); default one file with every question.
    drop: referee.csv columns left out; scoring: what the referee.csv rows say they were scored with;
    search, failed: whether summary.csv has the search counts, and the one of failed Tavily calls."""
    out = make_eval(root, name, runs, version=2, candidate=candidate)
    ids = list(dict.fromkeys(r["question"] for r in runs))
    recorded = {}
    for filename, wanted in (files or {"questions.toml": ids}).items():
        path = out / filename
        path.write_text("".join(f'[[question]]\nid = "{q}"\ntext = "?"\nexpect = [["a"], ["b"], ["c"], ["d"]]\n'
                                for q in wanted), encoding="utf-8")
        recorded[str(path)] = sha256_file(path)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["question_files"] = recorded
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    rows, refs = [], []
    for n, r in enumerate(runs):
        run_id = f"{name}-r{n}"
        row = {"question": r["question"], "mode": r.get("mode", "local"), "run": 1,
               "outcome": r.get("outcome", "ok"), "research_s": 360, "verify_s": 180, "repair_s": 60,
               "min_free_ram_mb": 4000, "run_id": run_id, "facts": 0.123}   # evaluate.py's facts: never read
        if search:
            row |= {"searches": r.get("searches", 5), "fallback_searches": r.get("fallback_searches", 2)}
            row |= {"tavily_failed": r.get("tavily_failed", 0)} if failed else {}
        row |= {key: r[key] for key in ("writer_tier", "local_tokens") if key in r}
        rows.append(row)
        if row["outcome"] != "ok":
            continue
        values = {key: r.get(key, default) for key, default in V2_DEFAULTS.items()}
        errors = values["not_supported"] / values["statements"] if values["statements"] else ""
        refs.append({"question": r["question"], "run": 1, "mode": row["mode"], "run_id": run_id, **values,
                     "facts_right": r.get("facts", 0.75), "errors_through": errors, "complete": True,
                     "referee_sha256": SPEC.referee.sha256, "prompt_version": PROMPT_VERSION,
                     "prompt_hash": prompt_hash_for(2), "setup_hash": setup_hash(SPEC2.referee, 2),
                     "scoring": scoring})
    summary_fields = list(dict.fromkeys(key for row in rows for key in row))
    referee_fields = [f for f in dict.fromkeys((*REFEREE_FIELDS, *V2_DEFAULTS, "scoring")) if f not in drop]
    for filename, fields, data in (("summary.csv", summary_fields, rows), ("referee.csv", referee_fields, refs)):
        with (out / filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(data)
    return out


def v2_eval(tmp_path):
    """Two reports and one run without one, over an old and a new question file."""
    return make_v2(tmp_path, "eval-a", [
        {"question": "q1", "statements": 10, "supported": 6, "supported_together": 1, "uncited": 1,
         "broken_only": 1, "not_supported": 3, "labels": 2, "gaps": 3, "skipped": 4, "broken_citations": 3,
         "broken_statements": 2, "facts": 0.75},
        {"question": "q2", "statements": 30, "supported": 27, "uncited": 2, "not_supported": 3, "unclear": 0,
         "gaps": 1, "facts": 0.5, "facts_accepted": 2, "facts_in_sources": 1, "facts_absent": 1},
        {"question": "q3", "outcome": "no_report"},
    ], files={"old.toml": ["q1", "q2"], "new.toml": ["q3"]})


def test_v2_card_counts_every_outcome_and_the_facts(tmp_path):
    (c,), _ = build_cards([v2_eval(tmp_path)], SPEC2, env={})
    assert c.counts == {
        "supported": 33, "supported_together": 1, "rejected": 2, "uncited": 3, "broken_only": 1,
        "unclear": 0, "labels": 2, "gaps": 4, "skipped": 4, "broken_citations": 3, "broken_statements": 2,
        "facts_total": 12, "facts_accepted": 5, "facts_in_sources": 2, "facts_absent": 1,
        "searches": 15, "fallback_searches": 6, "tavily_failed": 0, "no_report": 1, "no_claims": 0}
    assert c.errors_through == pytest.approx(6 / 40)   # (uncited + broken_only + rejected) / statements
    assert c.facts_right == pytest.approx((0.75 + 0.5 + 0) / 3)   # the referee's, a run without a report 0
    assert c.halves == {"old.toml": pytest.approx(0.625), "new.toml": 0.0}


def test_v2_section_has_a_row_for_every_count(tmp_path):
    cards, reference = build_cards([v2_eval(tmp_path)], SPEC2, env={})
    text = "\n".join(outcome_section(cards))
    assert "| gemma-e4b | 33 | 1 | 2 | 3 | 1 | 0 | 2 | 4 | 4 |" in text
    # broken citations, sentences with one, gap share, no answer, only gaps or labels, searches, topped up, failed
    assert "| gemma-e4b | 3 | 2 | 8.0% | 1 of 3 | 0 of 3 | 15 | 6 (40.0%) | 0 |" in text   # 4 gaps of 40 + 2 + 4 + 4
    assert "a run that stopped before its research ended adds nothing" in text
    assert "In the sources, not written or only in a sentence that was not accepted" in text
    # written, in the sources only, in no source, no report: shares of the 12 expected facts
    assert "| gemma-e4b | 12 | 41.7% | 16.7% | 8.3% | 33.3% |" in text
    assert "| Candidate | old.toml | new.toml |" in text and "| gemma-e4b | 62.5% | 0.0% |" in text
    assert "Nobody checks whether a gap line is true." in text


def test_v2_one_question_file_has_no_halves_table(tmp_path):
    cards, _ = build_cards([make_v2(tmp_path, "eval-a", [{"question": "q1"}])], SPEC2, env={})
    assert "questions.toml" not in "\n".join(outcome_section(cards))


def test_v2_scorecard_and_csv(tmp_path):
    hybrid = [{"question": "q1", "mode": "hybrid"}]
    out = make_v2(tmp_path, "eval-a", [{"question": "q1"}] + hybrid)
    cards, reference = build_cards([out], SPEC2, env={})
    card_path = tmp_path / "card.md"
    write_scorecard(card_path, rank(cards, SPEC2.pass_line), SPEC2, calibration_md=CALIBRATION,
                    reference=reference)
    text = card_path.read_text(encoding="utf-8")
    assert "## Outcomes" in text and "gemma-e4b (hybrid reference)" in text
    assert REFEREE_CAVEAT in text
    # the measured rates stand where v1 has the calibration report
    assert "## Referee calibration" not in text and "supported recall: 95" not in text
    assert "## Referee measured rates" in text and "caught 70.0%" in text
    with card_path.with_suffix(".csv").open(encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert row["supported"] == "10" and row["facts_accepted"] == "3" and row["fallback_searches"] == "2"
    assert row["rejected"] == "0" and "not_supported" not in row and row["tavily_failed"] == "0"
    assert row["no_claims"] == "0"
    assert row["no_report"] == "0" and float(row["facts_right questions.toml"]) == 0.75


def test_v2_says_no_clear_difference_when_the_interval_holds_0(tmp_path):
    a = make_v2(tmp_path, "eval-a", questions(10, facts=0.75))
    b = make_v2(tmp_path, "eval-b", questions(10, facts=0.75), candidate="qwen-9b")
    cards, _ = build_cards([a, b], SPEC2, env={})
    line = next(l for l in scorecard_markdown(rank(cards, SPEC2.pass_line), SPEC2, None).splitlines()
                if l.startswith("- gemma-e4b"))
    assert line.count("no clear difference") == 2
    c = make_v2(tmp_path, "eval-c", questions(10, facts=0.25), candidate="qwen-9b")
    cards, _ = build_cards([a, c], SPEC2, env={})
    line = next(l for l in scorecard_markdown(rank(cards, SPEC2.pass_line), SPEC2, None).splitlines()
                if l.startswith("- gemma-e4b"))
    assert line.count("no clear difference") == 1   # facts differ, errors through don't


def test_v2_refuses_referee_scores_from_scoring_1(tmp_path):
    out = make_v2(tmp_path, "eval-a", questions(2), scoring="")   # referee.csv leaves it empty under scoring 1
    with pytest.raises(ScorecardRefused, match="scored with scoring 1, but the spec is scoring 2"):
        build_cards([out], SPEC2, env={})


def test_v1_refuses_referee_scores_from_scoring_2(tmp_path):
    out = make_v2(tmp_path, "eval-a", questions(2))
    with pytest.raises(ScorecardRefused, match="scored with scoring 2, but the spec is scoring 1"):
        build_cards([out], replace(SPEC, version=2), env={})


def test_v2_refuses_missing_columns_instead_of_counting_0(tmp_path):
    out = make_v2(tmp_path, "eval-a", questions(2), drop=("gaps", "facts_in_sources"))
    with pytest.raises(ScorecardRefused, match="gaps, facts_in_sources"):
        build_cards([out], SPEC2, env={})


def test_v2_unrecorded_searches_show_a_dash_not_0(tmp_path):
    cards, _ = build_cards([make_v2(tmp_path, "eval-a", questions(2), search=False)], SPEC2, env={})
    assert not {"searches", "fallback_searches", "tavily_failed"} & set(cards[0].counts)
    assert "| 0 of 2 | 0 of 2 | - | - | - |" in "\n".join(outcome_section(cards))


def test_v2_counts_failed_tavily_calls_and_shows_a_dash_for_an_older_summary(tmp_path):
    runs = [{"question": "q1", "tavily_failed": 3, "fallback_searches": 0}, {"question": "q2", "tavily_failed": 1}]
    cards, _ = build_cards([make_v2(tmp_path, "eval-a", runs)], SPEC2, env={})
    assert cards[0].counts["tavily_failed"] == 4
    assert "| 10 | 2 (20.0%) | 4 |" in "\n".join(outcome_section(cards))
    cards, _ = build_cards([make_v2(tmp_path, "eval-b", runs, failed=False)], SPEC2, env={})
    assert "| 10 | 2 (20.0%) | - |" in "\n".join(outcome_section(cards))


def test_v2_counts_reports_with_only_gap_lines_or_labels(tmp_path):
    empty = {"statements": 0, "supported": 0, "facts": 0, "facts_accepted": 0, "facts_absent": 3}
    cards, _ = build_cards([make_v2(tmp_path, "eval-a", [
        {"question": "q1"}, {"question": "q2", "gaps": 5, **empty}, {"question": "q3", "labels": 1, **empty},
        {"question": "q4", "outcome": "no_report"}])], SPEC2, env={})
    assert (cards[0].counts["no_claims"], cards[0].counts["no_report"]) == (2, 1)
    text = "\n".join(outcome_section(cards))
    assert "Reports with no answer | Reports with only gap lines or labels" in text and "| 1 of 4 | 2 of 4 |" in text


def hybrid_card(tmp_path, runs):
    """(the scorecard's text, its reference row in the CSV) for one local run and these hybrid ones."""
    out = make_v2(tmp_path, "eval-a", [{"question": "q0"}] + [
        {"question": f"q{n}", "mode": "hybrid", **run} for n, run in enumerate(runs)])
    cards, reference = build_cards([out], SPEC2, env={})
    write_scorecard(tmp_path / "card.md", cards, SPEC2, reference=reference)
    with (tmp_path / "card.csv").open(encoding="utf-8") as handle:
        return (tmp_path / "card.md").read_text(encoding="utf-8"), list(csv.DictReader(handle))[-1]


def test_v2_flags_a_reference_the_local_model_wrote(tmp_path):
    gemini = {"writer_tier": "gemini", "local_tokens": 0}
    text, row = hybrid_card(tmp_path, [
        gemini, {"writer_tier": "local", "local_tokens": 900}, {"writer_tier": "gemini", "local_tokens": 50},
        {"writer_tier": "local", "local_tokens": 0, "outcome": "no_report"}])   # no report: nothing was written
    flag = ("the local model wrote 1 of 3 reports and answered research calls in 1 more, "
            "because the cloud calls failed")
    assert f"**Warning:** gemma-e4b (hybrid, eval-a): {flag}" in text and flag in row["flags"]


def test_v2_does_not_flag_a_reference_gemini_wrote(tmp_path):
    text, row = hybrid_card(tmp_path, [{"writer_tier": "gemini", "local_tokens": 0}] * 2)
    assert "Warning" not in text and "local model" not in row["flags"]


def test_v2_says_when_the_writer_of_a_reference_was_not_recorded(tmp_path):
    text, _ = hybrid_card(tmp_path, [{"writer_tier": "gemini", "local_tokens": 0}, {"writer_tier": ""}])
    assert "which model wrote 1 of 2 reports was not recorded" in text and "local model wrote" not in text


def test_v2_refuses_a_question_in_none_of_its_files(tmp_path):
    out = make_v2(tmp_path, "eval-a", questions(2), files={"old.toml": ["q00"]})
    with pytest.raises(ScorecardRefused, match="q01"):
        build_cards([out], SPEC2, env={})


def test_v2_variance_probe_keeps_its_dash(tmp_path):
    out = make_v2(tmp_path, "eval-a", questions(2))
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    manifest["bench"]["run_class"] = "variance_probe"
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    cards, _ = build_cards([out], SPEC2, env={})
    assert scorecard.result(cards[0]) == "-"


def audit_file(root, eval_id, **change):
    """results/bench_v2_audit/<eval_id>.json under root. v2_eval's pooled errors through is 0.15."""
    path = root / "results" / "bench_v2_audit" / f"{eval_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"eval_id": eval_id, "raw": 6 / 40, "corrected": 0.09, "ci_low": 0.05,
                                "ci_high": 0.2, "n": 40, "unclear": 1} | change), encoding="utf-8")


def test_v2_prints_the_audit_beside_the_raw_number(tmp_path):
    eval_dir = v2_eval(tmp_path)
    (c,), _ = build_cards([eval_dir], SPEC2, env={}, repo_root=tmp_path)
    assert "The raw number decides the pass." not in scorecard_markdown([c], SPEC2, None)
    audit_file(tmp_path, "eval-a")
    (c,), _ = build_cards([eval_dir], SPEC2, env={}, repo_root=tmp_path)
    assert c.errors_through == pytest.approx(0.15) and not c.passes   # the raw number decides
    text = scorecard_markdown(rank([c], PASS), SPEC2, None)
    assert "| gemma-e4b | 15.0% | 9.0% (5.0% to 20.0%) | 40 | 1 |" in text
    assert "The raw number decides the pass." in text


def test_v2_refuses_an_audit_of_other_referee_scores(tmp_path):
    eval_dir = v2_eval(tmp_path)
    audit_file(tmp_path, "eval-a", raw=0.3)
    with pytest.raises(ScorecardRefused, match="audit"):
        build_cards([eval_dir], SPEC2, env={}, repo_root=tmp_path)


@pytest.mark.parametrize("damage", [lambda d: json.dumps({k: v for k, v in d.items() if k != "ci_low"}),
                                    lambda d: json.dumps({**d, "corrected": "x"}), lambda d: "[1]",
                                    lambda d: "{not json"])
def test_v2_refuses_a_damaged_audit_file(tmp_path, damage):
    eval_dir = v2_eval(tmp_path)
    audit_file(tmp_path, "eval-a")
    path = tmp_path / "results" / "bench_v2_audit" / "eval-a.json"
    path.write_text(damage(json.loads(path.read_text(encoding="utf-8"))), encoding="utf-8")
    with pytest.raises(ScorecardRefused, match="eval-a.json"):
        build_cards([eval_dir], SPEC2, env={}, repo_root=tmp_path)
