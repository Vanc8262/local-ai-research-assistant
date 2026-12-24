"""Referee scoring of a saved run folder, with a scripted fake gateway (no model, no network)."""
import csv
import json
import os
import re
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from assistant.bench_spec import REFEREE_CAVEAT, BenchSpecError, load_bench
from assistant.config import Settings, Tier
from assistant.evaluate import Question
from assistant.manifest import sha256_file
from assistant.referee import (PROMPT, PROMPT_HASH, PROMPT_VERSION, SCORE_KEYS, Judgement, check_prompt, judge,
                               prompt_hash, score_eval, score_run, statement_verdict, statements, words_in_order)

PAGE = ("BM25 uses term frequency to rank documents. It also applies saturation so that repeated "
        "terms add less and less to the score of a document.")


class FakeGateway:
    def __init__(self, replies):
        self.replies, self.calls, self.kwargs, self.messages = list(replies), 0, [], []

    def ask(self, tier, messages, **kwargs):
        self.kwargs.append(kwargs)
        self.messages.append(messages)
        self.calls += 1
        reply = self.replies.pop(0) if self.replies else ""
        if isinstance(reply, SimpleNamespace):
            return reply
        return SimpleNamespace(content=reply, error="")


def verdict(v, quote="", reason="r"):
    return "Thinking about {braces}.\n" + json.dumps({"verdict": v, "quote": quote, "reason": reason})


def make_run(tmp_path, report, n_sources=1):
    run = tmp_path / "run"
    (run / "pages").mkdir(parents=True)
    (run / "report.md").write_text(report, encoding="utf-8")
    sources = [{"index": i, "title": f"S{i}", "url": f"https://a/{i}", "snippet": "a snippet"}
               for i in range(1, n_sources + 1)]
    (run / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    (run / "pages" / "1.txt").write_text(PAGE, encoding="utf-8")
    return run


def q(expect=None):
    return Question(id="q", text="How does BM25 work?", expect=expect)


def test_statements_are_verbatim_spans():
    s = statements("# Q\n\nBM25 uses term frequency [1]. It saturates [1].\n\n## Sources\n[1] x https://a")
    assert [x.raw.strip() for x in s] == ["BM25 uses term frequency [1].", "It saturates [1]."]


def test_statements_merge_duplicates():
    s = statements("# Q\n\nBM25 uses term frequency [1].\n\nBM25 uses term frequency [2].\n")
    assert len(s) == 1 and s[0].citations == ["1", "2"]


def test_supported_with_matching_quote(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")])
    j = judge("BM25 uses term frequency", "1", {"index": 1, "snippet": "s"}, PAGE, gw, "referee")
    assert j.verdict == "supported"
    kw = gw.kwargs[0]
    assert kw["temperature"] == 0.6 and kw["max_tokens"] == 12000 and kw["purpose"] == "referee"
    assert kw["private"] is True
    assert kw["extra_body"] == {"seed": 20261115, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "repeat_penalty": 1.08,
                                "repeat_last_n": 4096, "chat_template_kwargs": {"enable_thinking": True}}


def test_quote_not_in_source_keeps_verdict_and_flags():
    gw = FakeGateway([verdict("supported", "something never written in the page at all")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "supported" and j.quote_unmatched and not j.referee_failed and not j.referee_error


def test_quote_matching_is_not_flagged():
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "supported" and not j.quote_unmatched


def test_empty_quote_with_supported_is_flagged_not_failed():
    gw = FakeGateway([verdict("supported", "")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "supported" and j.quote_unmatched and not j.referee_failed


def test_loose_quote_passes_by_word_order():
    gw = FakeGateway([verdict("supported", "BM25 uses TERM frequency, to rank some documents")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert not j.quote_unmatched


def test_not_supported_quote_is_not_checked():
    gw = FakeGateway([verdict("not_supported", "invented words only")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "not_supported" and not j.quote_unmatched


def test_words_in_order_helper():
    passages = ["The quick brown fox jumps over the lazy dog."]
    assert words_in_order("quick brown fox jumps over", passages)
    assert words_in_order("Quick, brown FOX! jumps over the lazy cat", passages)      # 7 of 8
    assert not words_in_order("dog lazy the over jumps fox brown quick", passages)    # wrong order
    assert not words_in_order("quick red cat jumps", passages)
    assert not words_in_order("", passages) and not words_in_order("!!!", passages)
    assert not words_in_order("quick brown", [])
    # one passage at a time: words split across two passages do not add up
    assert not words_in_order("quick brown fox lazy dog", ["quick brown fox", "lazy dog"])


def test_words_in_order_needs_at_least_four_words():
    passages = ["The quick brown fox jumps over the lazy dog."]
    assert words_in_order("quick brown fox jumps", passages)
    assert not words_in_order("quick fox dog", passages)      # 3 words in order: too short to count
    assert not words_in_order("brown dog", passages)


def test_a_short_loose_quote_must_be_in_the_source():
    gw = FakeGateway([verdict("supported", "BM25 rank documents")])   # words in order, not one run
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "supported" and j.quote_unmatched


def test_prompt_v3_has_question_and_rules():
    assert PROMPT_VERSION == 3
    text = PROMPT.format(question="Q?", statement="S.", index="1", title="T", passages="P")
    assert "Q?" in text and "not_supported" in text and '"verdict"' in text


def test_judge_sends_question_in_chat_prompt():
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")])
    judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee", question="What is BM25?")
    assert "What is BM25?" in gw.messages[0][0]["content"]


def test_referee_dangling_citation_is_not_supported(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [7].\n")
    gw = FakeGateway([])
    summary = score_run(run, q(), gw, "referee")
    assert summary["not_supported"] == 1 and gw.calls == 0
    data = json.loads((run / "referee.json").read_text(encoding="utf-8"))
    assert data["judgements"][0]["reason"] == "no such source"


def test_uncited_counts_as_not_supported_without_a_call(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency to rank documents every time.\n")
    gw = FakeGateway([])
    summary = score_run(run, q(), gw, "referee")
    assert summary["uncited"] == 1 and summary["not_supported"] == 1 and summary["cited"] == 0
    assert gw.calls == 0


def test_referee_bad_reply_becomes_a_final_unclear():
    """A reply that can't be read after the retry is deterministic: rerunning gives the same reply,
    so it is a final "unclear" flagged referee_failed, not an unjudged statement."""
    gw = FakeGateway(["nope", "still nope"])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "unclear" and j.referee_failed and not j.referee_error and gw.calls == 2
    assert j.reason.startswith("reply was not a verdict")


def test_a_client_error_reply_is_a_final_failure():
    err = SimpleNamespace(content="", error="HTTP 400: the prompt is longer than the context")
    gw = FakeGateway([err, err])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "unclear" and j.referee_failed and "HTTP 400" in j.reason and not j.referee_error


def test_verdict_outside_labels_is_a_final_failure():
    gw = FakeGateway([verdict("maybe"), verdict("maybe")])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee")
    assert j.verdict == "unclear" and j.referee_failed and not j.referee_error


@pytest.mark.parametrize("error", [
    "ConnectError: [WinError 10061] No connection could be made",
    "ReadTimeout: timed out",
    "RemoteProtocolError: Server disconnected without sending a response.",
    "HTTP 502: bad gateway",
    "HTTP 503: {\"error\":{\"code\":503,\"message\":\"Loading model\"}}",
    json.dumps({"code": 500, "message": "slot unavailable", "type": "server_error"}),
    "model not ready after reload",
])
def test_transient_errors_leave_the_statement_unjudged(error):
    """Connection errors, timeouts, 5xx and "not ready" are judged again on a rerun."""
    err = SimpleNamespace(content="", error=error)
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, FakeGateway([err, err]), "referee")
    assert j.verdict == "unclear" and j.referee_error and not j.referee_failed


def test_a_transient_error_then_a_bad_reply_is_still_unjudged():
    err = SimpleNamespace(content="", error="ReadTimeout: timed out")
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, FakeGateway([err, "nope"]), "referee")
    assert j.referee_error and not j.referee_failed
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE,
              FakeGateway([err, verdict("not_supported")]), "referee")
    assert j.verdict == "not_supported" and not j.referee_error and not j.referee_failed


def test_statement_verdict_order():
    mk = lambda v: Judgement("s", "1", v)
    assert statement_verdict([mk("unclear"), mk("supported")]) == "supported"
    assert statement_verdict([mk("unclear"), mk("not_supported")]) == "not_supported"
    assert statement_verdict([mk("unclear")]) == "unclear"


def test_facts_right_ignores_unsupported_sentences(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1]. It has saturation [1].\n")
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents"),
                      verdict("not_supported")])
    summary = score_run(run, q([["term frequency"], ["saturation"]]), gw, "referee")
    assert summary["facts_right"] == 0.5


def test_facts_right_none_without_expect(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    summary = score_run(run, q(), FakeGateway([verdict("unclear")]), "referee")
    assert summary["facts_right"] is None


def test_errors_through_denominator_includes_unclear(tmp_path):
    report = ("# Q\n\nBM25 uses term frequency to rank [1].\n\nIt applies saturation to scores [1].\n\n"
              "Length normalisation matters a lot here [1].\n\nThe constant k1 is tuned per corpus [1].\n")
    run = make_run(tmp_path, report)
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents"),
                      verdict("not_supported"), verdict("unclear"), verdict("unclear")])
    summary = score_run(run, q(), gw, "referee")
    assert summary["statements"] == 4 and summary["errors_through"] == 0.25
    assert summary["supported"] == 1 and summary["unclear"] == 2


def test_referee_reads_no_network(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(httpx, "Client", boom)
    monkeypatch.setattr(httpx, "get", boom)
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    score_run(run, q(), FakeGateway([verdict("unclear")]), "referee")


def test_referee_json_written(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n\nIt applies saturation to scores [1].\n")
    score_run(run, q(), FakeGateway([verdict("unclear"), verdict("unclear")]), "referee")
    data = json.loads((run / "referee.json").read_text(encoding="utf-8"))
    assert data["summary"]["prompt_version"] == PROMPT_VERSION and data["caveat"] == REFEREE_CAVEAT
    assert data["summary"]["prompt_hash"] == PROMPT_HASH
    assert len(data["judgements"]) == 2 and data["statements"][0]["verdict"] == "unclear"


def test_privacy_error_propagates(tmp_path):
    import pytest
    from assistant.gateway import PrivacyError

    class Raising:
        def ask(self, *a, **k):
            raise PrivacyError("no cloud")
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    with pytest.raises(PrivacyError):
        score_run(run, q(), Raising(), "referee")


def test_complete_flag(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    down = SimpleNamespace(content="", error="ConnectError: refused")
    assert score_run(run, q(), FakeGateway([down, down]), "referee")["complete"] is False
    failed = score_run(run, q(), FakeGateway(["nope", ""]), "referee")
    assert failed["complete"] is True and failed["referee_failed"] == 1 and failed["referee_errors"] == 0
    assert score_run(run, q(), FakeGateway([verdict("unclear")]), "referee")["complete"] is True


def test_referee_failed_statements_count_as_not_supported_for_facts(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1]. It has saturation [1].\n")
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents"), "nope", "nope"])
    summary = score_run(run, q([["term frequency"], ["saturation"]]), gw, "referee")
    assert summary["facts_right"] == 0.5 and summary["referee_failed"] == 1 and summary["unclear"] == 1
    assert summary["errors_through"] == 0.0 and summary["complete"] is True
    data = json.loads((run / "referee.json").read_text(encoding="utf-8"))
    assert [s["referee_failed"] for s in data["statements"]] == [False, True]
    assert data["judgements"][1]["referee_failed"] is True


def test_a_failed_judgement_beside_a_supported_one_does_not_fail_the_statement(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1][2].\n", n_sources=2)
    (run / "pages" / "2.txt").write_text(PAGE, encoding="utf-8")
    gw = FakeGateway(["nope", "nope", verdict("supported", "BM25 uses term frequency to rank documents")])
    summary = score_run(run, q(), gw, "referee")
    assert summary["supported"] == 1 and summary["referee_failed"] == 0


def test_last_json_object_ignores_inner_and_trailing_objects():
    from assistant.referee import last_json_object
    inner = '{"verdict": "unclear", "quote": "a {} b", "reason": "r"}'
    assert last_json_object("think " + inner)["verdict"] == "unclear"
    assert last_json_object('{"verdict": "supported"} trailing {"note": 1}') == {"verdict": "supported"}


def test_no_stored_text_is_a_final_failure():
    gw = FakeGateway([])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, "", gw, "referee")
    assert j.verdict == "unclear" and j.referee_failed and not j.referee_error and gw.calls == 0
    assert j.reason == "source has no stored text"


def test_verdict_is_normalised():
    gw = FakeGateway([verdict(" Not_Supported ")])
    assert judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee").verdict == "not_supported"


def test_empty_reply_message():
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, FakeGateway(["", ""]), "referee")
    assert j.reason == "empty reply" and j.referee_failed


def test_stored_source_text(tmp_path):
    from assistant.referee import stored_source_text
    run = make_run(tmp_path, "# Q\n")
    src = {"full_content": "bm25 USES term-frequency to rank documents", "snippet": "a snippet"}
    assert stored_source_text(run, "1", src) == PAGE + "\n\na snippet"   # contained: skipped
    src["full_content"] = "Extra body text."
    assert stored_source_text(run, "1", src) == PAGE + "\n\nExtra body text.\n\na snippet"
    assert stored_source_text(run, "9", {"snippet": "s"}) == "s"


def test_two_sources_one_statement(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1][2].\n", n_sources=2)
    (run / "pages" / "2.txt").write_text(PAGE, encoding="utf-8")
    gw = FakeGateway([verdict("not_supported"), verdict("supported", "BM25 uses term frequency to rank documents")])
    s = score_run(run, q([["term frequency"]]), gw, "referee")
    assert s["statements"] == 1 and s["supported"] == 1 and s["not_supported"] == 0 and s["facts_right"] == 1.0


# ---- score_eval: a whole eval folder ----


BENCH = Path(__file__).resolve().parent.parent / "evals" / "bench_v1.toml"


def eval_folder(tmp_path, outcomes=("ok",)):
    """An eval folder with one run per outcome; the question file holds question `q`."""
    runs = tmp_path / "runs"
    eval_dir = runs / "eval-1"
    eval_dir.mkdir(parents=True)
    rows = []
    for n, outcome in enumerate(outcomes, start=1):
        run_id = f"r{n}"
        if outcome == "ok":
            run = make_run(runs, "# Q\n\nBM25 uses term frequency [1].\n")
            run.rename(runs / run_id)
        rows.append({"question": "q", "mode": "local", "run": n, "outcome": outcome, "run_id": run_id})
    with (eval_dir / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    qfile = tmp_path / "qs.toml"
    qfile.write_text('[[question]]\nid = "q"\ntext = "How does BM25 work?"\n', encoding="utf-8")
    spec = load_bench(BENCH)
    spec.frozen = False   # the stand-in referee below has no pins
    spec.referee = replace(spec.referee, tier="referee", gguf_env="REFEREE_GGUF", sha256="", prompt_hash="", kind="chat",
                           checker_format="", checker_context="", threshold=0.5)   # these tests use a chat referee
    spec.questions = {"dev": [str(qfile)], "test": [str(tmp_path / "not_yet.toml")]}   # test file absent: skipped
    gguf = tmp_path / "ref.gguf"
    gguf.write_bytes(b"gguf bytes")
    settings = Settings(runs_dir=runs, default_tier="local", tiers={"referee": Tier(
        name="referee", kind="local", base_url="http://127.0.0.1:1234/v1", model="referee")})
    return eval_dir, spec, settings, {"REFEREE_GGUF": str(gguf)}


def served(env):
    """llama-swap's answer to /upstream/referee/props: the file the environment names."""
    return lambda base_url, model: env["REFEREE_GGUF"]


def test_score_eval_refuses_wrong_pin(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    spec.referee.sha256 = "0" * 64
    gw, reloads = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")]), []
    with pytest.raises(BenchSpecError, match="pinned sha256"):
        score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: reloads.append(a))
    assert gw.calls == 0 and reloads == []


def test_score_eval_skips_failed_runs(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path, outcomes=("ok", "no_report"))
    gw, reloads = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")]), []
    rows = score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda s, t: reloads.append(t))
    assert [r["run_id"] for r in rows] == ["r1"] and reloads == ["referee"]   # candidate unloaded once
    with (eval_dir / "referee.csv").open(encoding="utf-8") as handle:
        written = list(csv.DictReader(handle))
    assert [r["run_id"] for r in written] == ["r1"]
    assert written[0]["supported"] == "1" and written[0]["referee_sha256"]
    assert written[0]["quote_unmatched"] == "0"                      # carried into referee.csv
    text = (eval_dir / "referee.md").read_text(encoding="utf-8")
    assert REFEREE_CAVEAT in text and "| q |" in text


def test_score_eval_reuses_existing_referee_json(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", "BM25 uses term frequency to rank documents")
    first = FakeGateway([reply])
    score_eval(eval_dir, spec, settings, first, env=env, served=served(env), reloader=lambda *a: None)
    assert first.calls == 1
    again = FakeGateway([reply])
    rows = score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 0 and rows[0]["supported"] == 1
    # a different referee file is not the same judge: judged again
    other = tmp_path / "other.gguf"
    other.write_bytes(b"other bytes")
    third = FakeGateway([reply])
    score_eval(eval_dir, spec, settings, third, env={"REFEREE_GGUF": str(other)},
               served=lambda b, m: str(other), reloader=lambda *a: None)
    assert third.calls == 1


def test_reused_summary_without_matcher_version_reads_as_1(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", "BM25 uses term frequency to rank documents")
    score_eval(eval_dir, spec, settings, FakeGateway([reply]), env=env, served=served(env), reloader=lambda *a: None)
    for path in eval_dir.glob("**/referee.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["summary"].pop("matcher_version", None)
        path.write_text(json.dumps(data), encoding="utf-8")
    again = FakeGateway([reply])
    rows = score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 0 and rows[0]["matcher_version"] == 1
    assert "matcher_version" in (eval_dir / "referee.csv").read_text(encoding="utf-8")


def test_score_eval_unknown_question_id(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    (tmp_path / "qs.toml").write_text('[[question]]\nid = "other"\ntext = "x"\n', encoding="utf-8")
    with pytest.raises(BenchSpecError, match="'q'"):
        score_eval(eval_dir, spec, settings, FakeGateway([]), env=env, served=served(env), reloader=lambda *a: None)


def test_score_eval_judges_an_incomplete_run_again(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", "BM25 uses term frequency to rank documents")
    first = FakeGateway([SimpleNamespace(content="", error="ConnectError: refused")] * 2)
    rows = score_eval(eval_dir, spec, settings, first, env=env, served=served(env), reloader=lambda *a: None)
    assert rows[0]["complete"] is False
    again = FakeGateway([reply])
    rows = score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 1 and rows[0]["complete"] is True


def test_score_eval_reruns_a_deterministic_failure_only_when_something_changed(tmp_path):
    """A final "unclear" from a failed judgement is reused like any verdict: rerunning can't help."""
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    rows = score_eval(eval_dir, spec, settings, FakeGateway(["nope", "nope"]), env=env, served=served(env),
                      reloader=lambda *a: None)
    assert rows[0]["complete"] is True and rows[0]["referee_failed"] == 1
    again = FakeGateway([])
    score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 0
    with (eval_dir / "referee.csv").open(encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert row["referee_failed"] == "1" and row["prompt_hash"] == PROMPT_HASH


# ---- the prompt pin ----

def test_prompt_hash_covers_the_prompt_and_its_settings():
    assert len(PROMPT_HASH) == 64 and PROMPT_HASH == prompt_hash()
    from assistant import referee
    base = dict(prompt=referee.PROMPT, retry=referee.RETRY, passages=referee.PASSAGE_COUNT, seed=referee.SEED,
                max_tokens=referee.MAX_TOKENS, temperature=referee.TEMPERATURE)
    assert prompt_hash(**base) == PROMPT_HASH
    for key, value in (("prompt", referee.PROMPT + " "), ("retry", ""), ("passages", 5), ("seed", 1),
                       ("max_tokens", 3000), ("temperature", 0.1)):
        assert prompt_hash(**{**base, key: value}) != PROMPT_HASH, key


def test_check_prompt(tmp_path):
    spec = load_bench(BENCH)
    spec.frozen, spec.referee.prompt_hash = False, ""
    check_prompt(spec)   # no hash yet (not frozen)
    spec.referee.prompt_version = PROMPT_VERSION + 1
    with pytest.raises(BenchSpecError, match=f"{PROMPT_VERSION + 1}.*{PROMPT_VERSION}"):
        check_prompt(spec)
    spec.referee.prompt_version = PROMPT_VERSION
    spec.referee.prompt_hash = "0" * 64
    with pytest.raises(BenchSpecError, match=f"0{{64}}.*{PROMPT_HASH}"):
        check_prompt(spec)
    spec.referee.prompt_hash = PROMPT_HASH.upper()
    check_prompt(spec)
    spec.frozen, spec.referee.prompt_hash = True, ""
    with pytest.raises(BenchSpecError, match="prompt_hash"):
        check_prompt(spec)


def test_score_eval_refuses_another_prompt_before_judging(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    spec.referee.prompt_version = PROMPT_VERSION + 1
    gw, reloads = FakeGateway([]), []
    with pytest.raises(BenchSpecError, match="prompt version"):
        score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: reloads.append(a))
    assert gw.calls == 0 and reloads == []


def test_score_eval_rejudges_a_run_from_another_prompt_hash(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", "BM25 uses term frequency to rank documents")
    score_eval(eval_dir, spec, settings, FakeGateway([reply]), env=env, served=served(env), reloader=lambda *a: None)
    path = settings.runs_dir / "r1" / "referee.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["summary"]["prompt_hash"] = "0" * 64
    path.write_text(json.dumps(data), encoding="utf-8")
    again = FakeGateway([reply])
    score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 1


# ---- the served referee file ----

def test_score_eval_refuses_when_llama_swap_serves_another_file(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    other = tmp_path / "other.gguf"
    other.write_bytes(b"other bytes")
    gw = FakeGateway([])
    with pytest.raises(BenchSpecError, match="other.gguf"):
        score_eval(eval_dir, spec, settings, gw, env=env, served=lambda b, m: str(other), reloader=lambda *a: None)
    assert gw.calls == 0 and not (eval_dir / "referee.csv").exists()


def test_score_eval_fails_closed_when_the_served_file_cannot_be_read(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    seen = []

    def down(base_url, model):
        seen.append((base_url, model))
        raise BenchSpecError("could not read the served model file: ConnectError: refused")
    gw = FakeGateway([])
    with pytest.raises(BenchSpecError, match="refused"):
        score_eval(eval_dir, spec, settings, gw, env=env, served=down, reloader=lambda *a: None)
    assert gw.calls == 0 and seen == [("http://127.0.0.1:1234/v1", "referee")]


# ---- what the manifest recorded ----

def bench_manifest(eval_dir, qfile, split="dev", **extra):
    bench = {"version": 1, "split": split, "question_files": {str(qfile): sha256_file(qfile)}, **extra}
    (eval_dir / "manifest.json").write_text(json.dumps({"bench": bench}), encoding="utf-8")


def test_score_eval_refuses_a_question_file_changed_after_the_run(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    qfile = tmp_path / "qs.toml"
    bench_manifest(eval_dir, qfile)
    reply = verdict("supported", "BM25 uses term frequency to rank documents")
    score_eval(eval_dir, spec, settings, FakeGateway([reply]), env=env, served=served(env), reloader=lambda *a: None)
    qfile.write_text(qfile.read_text(encoding="utf-8").replace("How does", "Why does"), encoding="utf-8")
    gw = FakeGateway([reply])
    with pytest.raises(BenchSpecError, match="qs.toml changed"):
        score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None)
    assert gw.calls == 0


def test_score_eval_on_the_test_split_needs_the_committed_ledger_row(tmp_path):
    from assistant.ledger import LEDGER_FIELDS
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    bench_manifest(eval_dir, tmp_path / "qs.toml", split="test")
    header = ",".join(LEDGER_FIELDS)
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents")])
    for committed in (None, header, header + "\n1,gemma-e4b,k,g,c,test,eval-2,started,t,"):
        with pytest.raises(BenchSpecError, match="committed"):
            score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None,
                       committed_ledger=committed)
    assert gw.calls == 0
    rows = score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None,
                      committed_ledger=header + "\n1,gemma-e4b,k,g,c,test,eval-1,started,t,")
    assert rows[0]["supported"] == 1


# ---- the CLI ----

CLI_CONFIG = """
[assistant]
default_tier = "local"
runs_dir = "{runs}"

[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "gemma"
"""


@pytest.mark.parametrize("raised", ["missing", "tier", "privacy", "spec", "transport"])
def test_cli_referee_refusals_are_one_line(tmp_path, monkeypatch, capsys, raised):
    from assistant import __main__ as cli
    from assistant.gateway import PrivacyError, TierNotReady
    config = tmp_path / "assistant.toml"
    config.write_text(CLI_CONFIG.format(runs=(tmp_path / "runs").as_posix()), encoding="utf-8")
    eval_dir = tmp_path / "runs" / "eval-1"
    if raised != "missing":
        eval_dir.mkdir(parents=True)
        (eval_dir / "summary.csv").write_text("question,run_id,outcome\n", encoding="utf-8")
    errors = {"tier": TierNotReady("tier 'referee' needs X"), "privacy": PrivacyError("tier leaves this PC"),
              "spec": BenchSpecError("question file a.toml changed\nand more"),
              "transport": httpx.ConnectError("refused")}

    def fake_score_eval(*args, **kwargs):
        raise errors[raised]
    monkeypatch.setattr(cli, "score_eval", fake_score_eval)
    monkeypatch.setattr(cli, "_git", lambda *a: "")
    assert cli.main(["--config", str(config), "referee", str(eval_dir), "--bench", str(BENCH)]) == 1
    out = capsys.readouterr().out
    assert out.startswith("Referee refused: ") and out.count("\n") == 1 and "Traceback" not in out


def test_cli_referee_passes_the_committed_ledger(tmp_path, monkeypatch, capsys):
    from assistant import __main__ as cli
    config = tmp_path / "assistant.toml"
    config.write_text(CLI_CONFIG.format(runs=(tmp_path / "runs").as_posix()), encoding="utf-8")
    eval_dir = tmp_path / "runs" / "eval-1"
    eval_dir.mkdir(parents=True)
    (eval_dir / "summary.csv").write_text("question,run_id,outcome\n", encoding="utf-8")
    seen = []
    monkeypatch.setattr(cli, "score_eval", lambda *a, **kw: seen.append(kw) or [])
    monkeypatch.setattr(cli, "_git", lambda *a: "ledger at HEAD" if a == ("show", "HEAD:results/bench_ledger.csv") else "")
    (eval_dir / "referee.md").write_text("# r\n", encoding="utf-8")
    cli.main(["--config", str(config), "referee", str(eval_dir), "--bench", str(BENCH)])
    assert seen[0]["committed_ledger"] == "ledger at HEAD"


# ---- the grounding-checker referee ----

import math  # noqa: E402

from assistant.bench_spec import RefereePin  # noqa: E402
from assistant.referee import CHECKER_REQUESTS, setup_hash, support_probability  # noqa: E402

PAGE_V = PAGE + " Version 3.5 was released with 24 layers."


def pin(fmt="minicheck", threshold=0.5):
    return RefereePin(tier="referee", gguf_env="REFEREE_GGUF", sha256="", prompt_version=PROMPT_VERSION,
                      min_supported_recall=0.9, min_not_supported_recall=0.85, kind="checker",
                      checker_format=fmt, threshold=threshold)


def checker_reply(p_yes, first="Yes", prefix=()):
    """A checker reply whose first yes/no token has P(yes) = p_yes (the rest of the mass on No)."""
    top = [{"token": " Yes", "logprob": math.log(p_yes)}, {"token": "No", "logprob": math.log(1 - p_yes)},
           {"token": "Maybe", "logprob": -9.0}]
    entries = [{"token": t, "logprob": -0.01, "top_logprobs": []} for t in prefix]
    entries.append({"token": first, "logprob": -0.1, "top_logprobs": top})
    return SimpleNamespace(content=first, error="", logprobs=entries)


def test_support_probability_reads_the_first_yes_no_token():
    reply = checker_reply(0.8, prefix=("<score>",))
    assert support_probability(reply.logprobs, "supported") == pytest.approx(0.8)
    assert support_probability(reply.logprobs, "not_supported") == pytest.approx(0.2)   # Guardian: yes = risk
    assert support_probability([{"token": "Hmm", "top_logprobs": []}], "supported") is None
    assert support_probability([], "supported") is None
    lone = [{"token": "yes", "logprob": -0.5}]   # no top_logprobs: the token's own mass
    assert support_probability(lone, "supported") == 1.0


def test_minicheck_request_shape():
    gw = FakeGateway([checker_reply(0.9)])
    j = judge("BM25 uses term frequency [1], , .", "1", {"index": 1, "snippet": "s"}, PAGE, gw, "referee", pin())
    assert j.verdict == "supported" and j.p_supported == pytest.approx(0.9) and j.missing == [] and not j.quote
    kw = gw.kwargs[0]
    assert kw["temperature"] == 0 and kw["private"] is True and kw["max_tokens"] == 2
    guardian = FakeGateway([checker_reply(0.1, prefix=("<think>", "</think>", "<score>"))])
    judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, guardian, "referee", pin("granite-guardian"))
    assert guardian.kwargs[0]["max_tokens"] == 20
    assert kw["extra_body"]["logprobs"] is True and kw["extra_body"]["top_logprobs"] == 10
    assert "chat_template_kwargs" not in kw["extra_body"]


def test_minicheck_message_has_the_document_and_the_clean_claim():
    seen = []

    class GW:
        def ask(self, tier, messages, **kw):
            seen.append(messages)
            return checker_reply(0.9)

    judge("BM25 uses term frequency [1], , .", "1", {"index": 1, "snippet": ""}, PAGE, GW(), "referee", pin())
    assert seen[0][0]["role"] == "system" and "\"Yes\" or \"No\"" in seen[0][0]["content"]
    text = seen[0][1]["content"]
    assert seen[0][1]["role"] == "user" and text.startswith("Document: BM25 uses term frequency")
    assert text.endswith("\nClaim: BM25 uses term frequency .") or text.endswith("\nClaim: BM25 uses term frequency.")
    assert "[1]" not in text.split("Claim:")[1]


def test_granite_guardian_inverts_yes_and_sends_its_criteria():
    seen = []

    class GW:
        def ask(self, tier, messages, **kw):
            seen.append((messages, kw))
            return checker_reply(0.1, prefix=("<score>",))   # yes = ungrounded, at 0.1

    j = judge("BM25 uses term frequency", "1", {"index": 1, "snippet": ""}, PAGE, GW(), "referee",
              pin("granite-guardian"))
    assert j.verdict == "supported" and j.p_supported == pytest.approx(0.9)
    messages, kw = seen[0]
    assert [m["role"] for m in messages] == ["context", "assistant"]
    assert messages[1]["content"] == "BM25 uses term frequency" and "BM25 uses term frequency" in messages[0]["content"]
    assert kw["extra_body"]["chat_template_kwargs"]["guardian_config"] == {"criteria_id": "groundedness"}


@pytest.mark.parametrize("p,verdict_", [(0.49, "not_supported"), (0.5, "supported"), (0.51, "supported")])
def test_threshold_edge(p, verdict_):
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, FakeGateway([checker_reply(p)]), "referee", pin())
    assert j.verdict == verdict_


def test_the_detail_check_overrules_a_yes():
    gw = FakeGateway([checker_reply(0.99)])
    j = judge("Version 3.6 has 24 layers", "1", {"index": 1}, PAGE_V, gw, "referee", pin())
    assert j.verdict == "not_supported" and j.missing == ["3.6"] and "3.6" in j.reason
    ok = judge("Version 3.5 has 24 layers", "1", {"index": 1}, PAGE_V, FakeGateway([checker_reply(0.99)]),
               "referee", pin())
    assert ok.verdict == "supported"


def test_checker_without_logprobs_is_a_final_failure():
    gw = FakeGateway(["Yes"])   # a reply with content but no logprobs
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee", pin())
    assert j.verdict == "unclear" and j.referee_failed and "logprobs" in j.reason and gw.calls == 1


@pytest.mark.parametrize("error,final", [("HTTP 503: loading", False), ("HTTP 400: bad role", True)])
def test_checker_gateway_errors(error, final):
    gw = FakeGateway([SimpleNamespace(content="", error=error, logprobs=[])])
    j = judge("BM25 uses term frequency", "1", {"index": 1}, PAGE, gw, "referee", pin())
    assert j.verdict == "unclear" and j.referee_failed is final and bool(j.referee_error) is not final


def test_setup_hash_covers_kind_format_and_threshold():
    chat = setup_hash(None)
    assert chat == setup_hash(RefereePin(tier="referee", gguf_env="X", sha256="", prompt_version=PROMPT_VERSION,
                                         min_supported_recall=0.9, min_not_supported_recall=0.85))
    hashes = {chat, setup_hash(pin()), setup_hash(pin(threshold=0.6)), setup_hash(pin("granite-guardian"))}
    assert len(hashes) == 4


def test_prompt_hash_covers_checkers_sampling_and_detail_check():
    from assistant import referee
    changed = {**CHECKER_REQUESTS, "minicheck": {**CHECKER_REQUESTS["minicheck"], "max_tokens": 3}}
    assert prompt_hash(checkers=changed) != PROMPT_HASH
    assert prompt_hash(sampling={**referee.CHAT_SAMPLING, "top_k": 40}) != PROMPT_HASH
    assert prompt_hash(detail_check=referee.DETAIL_CHECK_VERSION + 1) != PROMPT_HASH


def test_score_run_records_the_setup(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    summary = score_run(run, q(), FakeGateway([checker_reply(0.9)]), "referee", pin())
    assert summary["supported"] == 1 and summary["setup_hash"] == setup_hash(pin())
    assert summary["referee_setup"] == "checker minicheck at 0.5"
    data = json.loads((run / "referee.json").read_text(encoding="utf-8"))
    assert data["judgements"][0]["p_supported"] == pytest.approx(0.9)


def test_score_eval_rejudges_when_the_threshold_changes(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    spec.referee.kind, spec.referee.checker_format = "checker", "minicheck"
    score_eval(eval_dir, spec, settings, FakeGateway([checker_reply(0.9)]), env=env, served=served(env),
               reloader=lambda *a: None)
    same = FakeGateway([checker_reply(0.9)])
    score_eval(eval_dir, spec, settings, same, env=env, served=served(env), reloader=lambda *a: None)
    assert same.calls == 0
    spec.referee.threshold = 0.95
    again = FakeGateway([checker_reply(0.9)])
    rows = score_eval(eval_dir, spec, settings, again, env=env, served=served(env), reloader=lambda *a: None)
    assert again.calls == 1 and rows[0]["supported"] == 0


# ---- the source-remark rule ----

REMARK = "It is worth noting that one source states otherwise, but other sources disagree."


@pytest.mark.parametrize("pin_kind", ["chat", "checker"])
def test_a_remark_about_sources_is_not_supported_without_a_model_call(pin_kind):
    gateway = FakeGateway([])
    result = judge(REMARK, "1", {"title": "S1"}, PAGE, gateway, "local", None if pin_kind == "chat" else pin())
    assert (result.verdict, result.reason) == ("not_supported", "remark about sources")
    assert gateway.calls == 0


def test_prompt_hash_covers_the_remark_rule():
    from assistant import remarks
    assert prompt_hash(remark_patterns=remarks.PATTERNS + ("extra",)) != PROMPT_HASH
    assert prompt_hash(remark_version=remarks.REMARK_RULE_VERSION + 1) != PROMPT_HASH


# ---- the question as context for the checker (F3) ----

QUESTION = "How does BM25 rank documents?"


def context_pin(fmt="minicheck", context=""):
    from dataclasses import replace
    return replace(pin(fmt), checker_context=context)


def sent(fmt, context, question=QUESTION):
    seen = []

    class GW:
        def ask(self, tier, messages, **kw):
            seen.append(messages)
            return checker_reply(0.9 if fmt == "minicheck" else 0.1)

    j = judge("BM25 uses term frequency", "1", {"index": 1, "snippet": ""}, PAGE, GW(), "referee",
              context_pin(fmt, context), question=question)
    return j, seen[0] if seen else None


def test_minicheck_context_options():
    _, plain = sent("minicheck", "")
    assert plain[1]["content"] == f"Document: {PAGE}\nClaim: BM25 uses term frequency"   # v1, question unused
    _, claim = sent("minicheck", "claim_prefix")
    assert claim[1]["content"] == f"Document: {PAGE}\nQuestion: {QUESTION}\nClaim: BM25 uses term frequency"
    _, doc = sent("minicheck", "doc_prefix")
    assert doc[1]["content"] == f"Document: Question: {QUESTION}\n\n{PAGE}\nClaim: BM25 uses term frequency"
    assert claim[0] == plain[0] == doc[0]   # the system prompt never changes


def test_granite_guardian_context_options():
    _, plain = sent("granite-guardian", "")
    assert [m["content"] for m in plain] == [PAGE, "BM25 uses term frequency"]
    _, claim = sent("granite-guardian", "claim_prefix")
    assert [m["content"] for m in claim] == [PAGE, f"Question: {QUESTION}\nClaim: BM25 uses term frequency"]
    _, doc = sent("granite-guardian", "doc_prefix")
    assert [m["content"] for m in doc] == [f"Question: {QUESTION}\n\n{PAGE}", "BM25 uses term frequency"]


def test_a_context_without_a_question_is_a_final_failure():
    j, seen = sent("minicheck", "claim_prefix", question="  ")
    assert seen is None and j.verdict == "unclear" and j.referee_failed and "question" in j.reason


def test_braces_in_the_question_or_passages_are_sent_as_written():
    seen = []

    class GW:
        def ask(self, tier, messages, **kw):
            seen.append(messages)
            return checker_reply(0.9)

    page = PAGE + " The {claim} and {question} fields stay literal."
    judge("BM25 uses term frequency", "1", {"index": 1, "snippet": ""}, page, GW(), "referee",
          context_pin("minicheck", "claim_prefix"), question="What is {document}?")
    assert seen[0][1]["content"] == (f"Document: {page}\nQuestion: What is {{document}}?\n"
                                     "Claim: BM25 uses term frequency")


def test_checker_context_is_validated_and_in_the_setup_hash():
    from dataclasses import replace
    from assistant.bench_spec import CHECKER_CONTEXTS, check_referee_kind
    assert CHECKER_CONTEXTS == ("", "claim_prefix", "doc_prefix")
    for context in CHECKER_CONTEXTS:
        check_referee_kind(context_pin(context=context))
    with pytest.raises(BenchSpecError, match="checker_context"):
        check_referee_kind(context_pin(context="question_first"))
    chat = RefereePin(tier="referee", gguf_env="X", sha256="", prompt_version=PROMPT_VERSION,
                      min_supported_recall=0.9, min_not_supported_recall=0.85)
    with pytest.raises(BenchSpecError, match="checker_context"):
        check_referee_kind(replace(chat, checker_context="doc_prefix"))
    hashes = {setup_hash(context_pin(context=c)) for c in CHECKER_CONTEXTS}
    assert len(hashes) == 3 and setup_hash(pin()) in hashes
    from assistant.referee import describe
    assert describe(context_pin(context="doc_prefix")) == "checker minicheck at 0.5 with doc_prefix"


def test_score_run_passes_the_question_text(tmp_path):
    seen = []

    class GW:
        def ask(self, tier, messages, **kw):
            seen.append(messages)
            return checker_reply(0.9)

    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1].\n")
    score_run(run, q(), GW(), "referee", context_pin(context="claim_prefix"))
    assert "\nQuestion: How does BM25 work?\nClaim: BM25 uses term frequency" in seen[0][1]["content"]


def test_cli_referee_refuses_v2_holdout_runs_before_the_sealed_look(tmp_path, monkeypatch, capsys):
    from assistant import __main__ as cli
    config = tmp_path / "assistant.toml"
    config.write_text(CLI_CONFIG.format(runs=(tmp_path / "runs").as_posix()), encoding="utf-8")
    eval_dir = tmp_path / "runs" / "eval-1"
    eval_dir.mkdir(parents=True)
    (eval_dir / "summary.csv").write_text("question,run_id,outcome\nq,r1,ok\nq,r2,ok\nq,r3,ok\n", encoding="utf-8")
    (eval_dir / "referee.md").write_text("# r\n", encoding="utf-8")
    results = tmp_path / "repo" / "results"
    results.mkdir(parents=True)
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path / "repo")
    monkeypatch.setattr(cli, "_git", lambda *a: "")
    seen = []
    monkeypatch.setattr(cli, "score_eval", lambda *a, **kw: seen.append(a) or [])
    argv = ["--config", str(config), "referee", str(eval_dir), "--bench", str(BENCH)]
    cli.main(argv)
    assert len(seen) == 1                                                       # no v2 holdout yet
    (results / "calibration_v2_holdout.csv").write_text(
        "pair_id,run_id,statement\nv001,r3,x\nv002,r1,y\nv003,r9,z\n", encoding="utf-8")
    assert cli.main(argv) == 2
    out = capsys.readouterr().out
    assert "r1" in out and "r3" in out and "r2" not in out and len(seen) == 1   # refused before judging
    looks = results / "referee_rework_v2" / "holdout_looks.csv"
    looks.parent.mkdir()
    looks.write_text("look,setup\n", encoding="utf-8")                          # no look logged yet
    assert cli.main(argv) == 2 and len(seen) == 1
    looks.write_text("look,setup\n1,minicheck\n", encoding="utf-8")            # the sealed look is taken
    cli.main(argv)
    assert len(seen) == 2


def test_summary_carries_matcher_version_and_v1_facts_right_is_unchanged(tmp_path):
    run = make_run(tmp_path, "# Q\n\nBM25 uses term frequency [1]. It has saturation [1].\n")
    gw = FakeGateway([verdict("supported", "BM25 uses term frequency to rank documents"), verdict("not_supported")])
    summary = score_run(run, q([["term frequency"], ["saturation"]]), gw, "referee")
    assert summary["matcher_version"] == 1 and summary["facts_right"] == 0.5
    assert "matcher_version" in SCORE_KEYS and SCORE_KEYS[-1] == "matcher_version"


def test_facts_right_under_matcher_v2_counts_normalized_matches(tmp_path):
    report = "# Q\n\nBM25 uses term-frequency [1].\n"
    expect = [["term frequency"]]
    v1 = score_run(make_run(tmp_path / "a", report), q(expect), FakeGateway([verdict("supported", "term frequency")]),
                   "referee")
    v2 = score_run(make_run(tmp_path / "b", report), q(expect), FakeGateway([verdict("supported", "term frequency")]),
                   "referee", matcher_version=2)
    assert (v1["facts_right"], v1["matcher_version"]) == (0.0, 1)
    assert (v2["facts_right"], v2["matcher_version"]) == (1.0, 2)


# ---- scoring 2 ----

from assistant.referee import PASSAGE_COUNT, prompt_hash_for  # noqa: E402

FACT = "BM25 uses term frequency to rank documents"


def make_v2_run(tmp_path, report, texts):
    """A run with one source per entry of `texts` (index 1 on); "" stores no text for it."""
    run = tmp_path / "run"
    (run / "pages").mkdir(parents=True)
    (run / "report.md").write_text(report, encoding="utf-8")
    sources = [{"index": i, "title": f"S{i}", "url": f"https://a/{i}", "snippet": ""} for i in range(1, len(texts) + 1)]
    (run / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    for i, text in enumerate(texts, start=1):
        (run / "pages" / f"{i}.txt").write_text(text, encoding="utf-8")
    return run


def v2(run, gateway, expect=None):
    return score_run(run, q(expect), gateway, "referee", pin(), scoring=2)


def saved(run):
    return json.loads((run / "referee.json").read_text(encoding="utf-8"))


def replies(*values):
    return FakeGateway([checker_reply(p) if isinstance(p, float) else p for p in values])


def test_v1_hash_is_unchanged():
    assert prompt_hash_for(1) == PROMPT_HASH == load_bench(BENCH).referee.prompt_hash
    assert prompt_hash_for(2) != PROMPT_HASH and len(prompt_hash_for(2)) == 64
    assert setup_hash(pin(), 1) == setup_hash(pin()) != setup_hash(pin(), 2)
    with pytest.raises(ValueError, match="scoring"):
        prompt_hash_for(3)


def test_scoring_1_keeps_its_keys_and_splitter(tmp_path):
    run = make_run(tmp_path, "# Q\n\nThe ranking paper by A. Wiggins uses term frequency [1].\n")
    summary = score_run(run, q(), replies(0.9), "referee", pin())
    assert saved(run)["statements"][0]["text"].startswith("Wiggins")   # v1's splitter cut at the initial
    assert "scoring" not in summary and "labels" not in summary
    assert set(saved(run)["statements"][0]) == {"text", "raw", "citations", "verdict", "referee_failed"}
    other = tmp_path / "two"
    other.mkdir()
    run = make_run(other, "# Q\n\nThe ranking paper by A. Wiggins uses term frequency [1].\n")
    v2(run, replies(0.9))
    assert [s["text"] for s in saved(run)["statements"]] == ["The ranking paper by A. Wiggins uses term frequency ."]


def test_scoring_1_referee_json_is_pinned(tmp_path):
    report = f"# Q\n\n{FACT} [1].\n\nThis sentence has no citation at all but is long enough to count.\n"
    run = make_run(tmp_path, report)
    summary = score_run(run, q([["term frequency"]]), replies(0.9), "referee", pin())
    data = saved(run)
    assert data["summary"] == summary == {
        "statements": 2, "cited": 1, "uncited": 1, "supported": 1, "not_supported": 1, "unclear": 0,
        "referee_errors": 0, "referee_failed": 0, "quote_unmatched": 0, "facts_right": 1.0,
        "errors_through": 0.5, "prompt_version": 3,
        "prompt_hash": "0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63",
        "setup_hash": "9a3ce0553a024564c152685f1f5d89df875c9c987edf504a24311ba2b50e3328",
        "referee_setup": "checker minicheck at 0.5", "matcher_version": 1, "complete": True}
    assert data["statements"] == [
        {"text": f"{FACT} .", "raw": f"{FACT} [1].", "citations": ["1"], "verdict": "supported",
         "referee_failed": False},
        {"text": "This sentence has no citation at all but is long enough to count.",
         "raw": "This sentence has no citation at all but is long enough to count.", "citations": [],
         "verdict": "not_supported", "referee_failed": False}]
    assert set(data) == {"summary", "caveat", "statements", "judgements"}


def test_outcome_of_each_kind(tmp_path):
    report = "\n\n".join([
        "# Q",
        "Context Recall [1]",
        "The provided sources do not specify the release year of BM25.",
        "This sentence has no citation at all but is long enough to count.",
        "BM25 is a ranking function used by many engines [9].",
        "BM25 uses term frequency to rank documents [1].",
        "Saturation and ranking come from the two sources together [1][2].",
        "The cited page of this claim was never stored by the run [3].",
        "BM25 was invented on the moon by a team of astronauts [1].",
    ]) + "\n"
    run = make_v2_run(tmp_path, report, [PAGE, "Ranking also needs saturation.", ""])
    summary = v2(run, replies(0.9, 0.1, 0.1, 0.9, 0.1))
    assert [s["outcome"] for s in saved(run)["statements"]] == [
        "label", "gap", "uncited", "broken_only", "supported", "supported_together", "unclear", "not_supported"]
    assert [s["verdict"] for s in saved(run)["statements"]] == [
        "label", "gap", "not_supported", "not_supported", "supported", "supported", "unclear", "not_supported"]
    assert summary["statements"] == 6 and summary["errors_through"] == round(3 / 6, 3)
    assert (summary["scoring"], summary["labels"], summary["gaps"], summary["skipped"]) == (2, 1, 1, 1)
    assert (summary["uncited"], summary["broken_only"], summary["not_supported"]) == (1, 1, 3)
    assert (summary["supported"], summary["supported_together"], summary["unclear"]) == (1, 1, 1)
    assert (summary["cited"], summary["broken_citations"], summary["broken_statements"]) == (5, 1, 1)
    assert summary["referee_failed"] == 1 and summary["complete"] is True
    assert summary["prompt_hash"] == prompt_hash_for(2) and summary["setup_hash"] == setup_hash(pin(), 2)
    assert set(SCORE_KEYS) - {"referee_sha256"} <= set(summary)


def test_broken_citation_is_dropped_and_the_rest_judged(tmp_path):
    run = make_v2_run(tmp_path, f"{FACT} [1][7][8].\n", [PAGE])
    gw = replies(0.1)
    summary = v2(run, gw)
    assert gw.calls == 1 and saved(run)["statements"][0]["outcome"] == "not_supported"
    assert saved(run)["statements"][0]["broken"] == ["7", "8"]
    assert (summary["broken_citations"], summary["broken_statements"], summary["broken_only"]) == (2, 1, 0)


def test_attribution_is_removed_before_judging(tmp_path):
    run = make_v2_run(tmp_path, f"Some sources state that {FACT} [1].\n", [PAGE])
    gw = replies(0.9)
    v2(run, gw)
    st = saved(run)["statements"][0]
    assert st["outcome"] == "supported" and st["judged_text"].startswith("BM25 uses")
    assert "Some sources" not in gw.messages[0][1]["content"]


def test_a_remark_is_rejected_without_a_call(tmp_path):
    run = make_v2_run(tmp_path, "One source states A, but the consensus of other sources is B [1][2].\n",
                      [PAGE, PAGE])
    gw = replies()
    v2(run, gw)
    assert gw.calls == 0 and saved(run)["statements"][0]["outcome"] == "not_supported"


@pytest.mark.parametrize("cites,ps,outcome", [
    ("[1][2]", (0.9, 0.1), "supported"),
    ("[1][2]", (0.1, 0.1, 0.9), "supported_together"),
    ("[1][2]", (0.1, 0.1, 0.1), "not_supported"),
    ("[1]", (0.1,), "not_supported"),
    ("[1][7]", (0.1,), "not_supported"),
    ("[1][3]", (0.1,), "not_supported"),   # source 3 has no stored text
])
def test_together_is_asked_only_when_needed(tmp_path, cites, ps, outcome):
    run = make_v2_run(tmp_path, f"{FACT} {cites}.\n", [PAGE, PAGE + " More.", ""])
    gw = replies(*ps)
    v2(run, gw)
    assert gw.calls == len(ps)
    assert saved(run)["statements"][0]["outcome"] == outcome


def test_together_uses_the_detail_check(tmp_path):
    run = make_v2_run(tmp_path, "BM25 was released in 1994 with saturation [1][2].\n", [PAGE, PAGE + " More."])
    v2(run, replies(0.1, 0.1, 0.9))
    assert saved(run)["statements"][0]["outcome"] == "not_supported"
    together = saved(run)["judgements"][-1]
    assert together["index"] == "1+2" and together["missing"] == ["1994"]


def _source_text(tag, length):
    return (f"BM25 ranking src{tag}x " * 400)[:length]


@pytest.mark.parametrize("n,length", [(2, 5000), (4, 5000), (6, 1400), (8, 5000)])
def test_together_fits_the_context(tmp_path, monkeypatch, n, length):
    from assistant import referee
    sent_passages = []
    real = referee.judge_checker

    def spy(statement, index, passages, *args, **kwargs):
        sent_passages.append((index, passages))
        return real(statement, index, passages, *args, **kwargs)

    monkeypatch.setattr(referee, "judge_checker", spy)
    cites = "".join(f"[{i}]" for i in range(1, n + 1))
    run = make_v2_run(tmp_path, f"{FACT} {cites}.\n", [_source_text(i, length) for i in range(1, n + 1)])
    v2(run, replies(*[0.1] * (n + 1)))
    index, passages = sent_passages[-1]
    used = min(n, 6)
    assert index == "+".join(str(i) for i in range(1, used + 1))
    assert used <= len(passages) <= PASSAGE_COUNT
    assert sum(map(len, passages)) <= PASSAGE_COUNT * 700   # what one source's windows may hold
    order = [int(re.search(r"src(\d+)x", p).group(1)) for p in passages]
    assert order == sorted(order) and set(order) == set(range(1, used + 1))   # each source, in citation order


def test_transient_error_in_the_combined_call(tmp_path):
    run = make_v2_run(tmp_path, f"{FACT} [1][2].\n", [PAGE, PAGE + " More."])
    down = SimpleNamespace(content="", error="ReadTimeout: timed out")
    summary = v2(run, replies(0.1, 0.1, down))
    assert summary["complete"] is False and summary["referee_errors"] == 1


def test_one_rejection_and_one_failure(tmp_path):
    run = make_v2_run(tmp_path, f"{FACT} [1][2].\n", [PAGE, ""])
    summary = v2(run, replies(0.1))
    st = saved(run)["statements"][0]
    assert st["outcome"] == "not_supported" and st["referee_failed"] is True and summary["referee_failed"] == 1


def test_mixed_gap_becomes_two_statements(tmp_path):
    report = "The sources do not cover the history of saturation, but BM25 uses term frequency to rank [1][9].\n"
    run = make_v2_run(tmp_path, report, [PAGE])
    summary = v2(run, replies(0.9), expect=[["history of saturation"], ["term frequency"]])
    gap, claim = saved(run)["statements"]
    assert (gap["outcome"], claim["outcome"]) == ("gap", "supported")
    assert claim["judged_text"].startswith("BM25 uses") and claim["citations"] == ["1", "9"]
    assert (summary["statements"], summary["gaps"], summary["broken_citations"]) == (1, 1, 1)
    assert summary["facts_right"] == 0.5 and summary["facts_accepted"] == 1   # nothing from the gap part


def test_claim_in_the_gaps_section_is_not_a_gap(tmp_path):
    report = "## Not found in the sources\n\nRedis 8 was released to the public in May 2025.\n"
    run = make_v2_run(tmp_path, report, [PAGE])
    summary = v2(run, replies())
    assert saved(run)["statements"][0]["outcome"] == "uncited" and summary["gaps"] == 0


@pytest.mark.parametrize("below,p,facts", [
    ("BM25 uses term frequency to rank documents [1].", 0.9, 1.0),
    ("BM25 uses term frequency to rank documents [1].", 0.1, 0.0),
    ("Answer Relevancy [1]\n\nBM25 uses term frequency to rank documents [1].", 0.9, 1.0),
    ("", None, 0.0),
    ("## Other\n\nBM25 uses term frequency to rank documents [1].", 0.9, 0.0),
    ("- **Other**\n\nBM25 uses term frequency to rank documents [1].", 0.9, 0.0),
    ("1. **Other**\n\nBM25 uses term frequency to rank documents [1].", 0.9, 0.0),
    ("- ## Other\n\nBM25 uses term frequency to rank documents [1].", 0.9, 0.0),
])
def test_label_facts_need_an_accepted_claim_below(tmp_path, below, p, facts):
    run = make_v2_run(tmp_path, f"Context Recall [1]\n\n{below}\n", [PAGE])
    summary = v2(run, replies(*([p] if p else [])), expect=[["context recall"]])
    assert saved(run)["statements"][0]["outcome"] == "label" and summary["facts_right"] == facts


def test_fact_split(tmp_path):
    run = make_v2_run(tmp_path, f"{FACT} [1].\n", [PAGE])
    summary = v2(run, replies(0.9), expect=[["term frequency"], ["saturation"], ["quantum"]])
    assert (summary["facts_total"], summary["facts_accepted"], summary["facts_in_sources"],
            summary["facts_absent"]) == (3, 1, 1, 1)
    assert summary["facts_right"] == 0.333


def test_other_scoring_is_not_reused(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", FACT)
    run = lambda gw: score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None)
    run(FakeGateway([reply]))
    path = settings.runs_dir / "r1" / "referee.json"
    first = path.read_text(encoding="utf-8")
    with (eval_dir / "referee.csv").open(encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert row["scoring"] == row["labels"] == row["facts_total"] == ""
    spec.scoring = 2
    again = FakeGateway([reply])
    rows = run(again)
    assert again.calls == 1 and rows[0]["scoring"] == 2
    assert (path.parent / "referee.scoring1.json").read_text(encoding="utf-8") == first
    assert json.loads(path.read_text(encoding="utf-8"))["summary"]["scoring"] == 2
    reused = FakeGateway([])
    assert run(reused)[0]["scoring"] == 2 and reused.calls == 0
    from assistant.scorecard import _referee_problems
    assert _referee_problems(eval_dir, spec, True) == []
    spec.scoring = 1
    assert any("setup" in p and "scoring 1" in p for p in _referee_problems(eval_dir, spec, True))


def test_check_prompt_uses_the_spec_scoring():
    spec = load_bench(BENCH)
    spec.scoring = 2
    with pytest.raises(BenchSpecError, match=prompt_hash_for(2)):
        check_prompt(spec)
    spec.referee.prompt_hash = prompt_hash_for(2)
    check_prompt(spec)


def test_inherited_dead_citations_are_not_counted_as_broken(tmp_path):
    report = ("- This first sentence of the bullet carries no citation of its own. "
              f"{FACT} [1][9].\n- Another sentence with no citation, long enough to count. It is cited [8].\n")
    run = make_v2_run(tmp_path, report, [PAGE])
    summary = v2(run, replies(0.9, 0.9))
    first, second, third, fourth = saved(run)["statements"]
    assert first["citations"] == ["1", "9"] and first["broken"] == []
    assert second["broken"] == ["9"]
    assert third["outcome"] == "broken_only" and third["broken"] == []   # inherited [8] still decides it
    assert fourth["outcome"] == "broken_only" and fourth["broken"] == ["8"]
    assert (summary["broken_citations"], summary["broken_statements"], summary["broken_only"]) == (2, 2, 2)


def test_a_citation_written_in_one_duplicate_counts(tmp_path):
    report = f"- {FACT} . It is cited here as well [9].\n\n{FACT} [9].\n"
    run = make_v2_run(tmp_path, report, [PAGE])
    summary = v2(run, replies())
    assert saved(run)["statements"][0]["broken"] == ["9"] and summary["broken_citations"] == 2


def test_a_source_with_a_null_title_is_read_together(tmp_path):
    run = make_v2_run(tmp_path, f"{FACT} [1][2].\n", [PAGE, PAGE + " More."])
    sources = json.loads((run / "sources.json").read_text(encoding="utf-8"))
    for source in sources:
        source["title"] = None
    (run / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    v2(run, replies(0.1, 0.1, 0.9))
    assert saved(run)["statements"][0]["outcome"] == "supported_together"


def _referee_file(path, scoring, complete, tag):
    summary = {"complete": complete, "tag": tag, **({"scoring": scoring} if scoring != 1 else {})}
    path.write_text(json.dumps({"summary": summary}), encoding="utf-8")


@pytest.mark.parametrize("kept,current,expected", [
    (None, False, "current"),
    (False, True, "current"),
    (False, False, "kept"),
    (True, True, "kept"),
    (True, False, "kept"),
])
def test_an_incomplete_kept_referee_json_is_replaced_by_a_complete_one(tmp_path, kept, current, expected):
    run = make_v2_run(tmp_path, f"{FACT} [1].\n", [PAGE])
    path, aside = run / "referee.json", run / "referee.scoring1.json"
    if kept is not None:
        _referee_file(aside, 1, kept, "kept")
    _referee_file(path, 1, current, "current")
    v2(run, replies(0.9))
    assert json.loads(aside.read_text(encoding="utf-8"))["summary"]["tag"] == expected


def test_rescoring_keeps_the_eval_folder_files(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", FACT)
    run = lambda gw: score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None)
    read = lambda name: (eval_dir / name).read_bytes()
    run(FakeGateway([reply]))
    first = read("referee.csv"), read("referee.md")
    run(FakeGateway([]))                       # same scoring: nothing is set aside
    assert not (eval_dir / "referee.scoring1.csv").exists()
    spec.scoring = 2
    run(FakeGateway([reply]))
    assert (read("referee.scoring1.csv"), read("referee.scoring1.md")) == first
    second = read("referee.csv"), read("referee.md")
    spec.scoring = 1
    run(FakeGateway([reply]))
    assert (read("referee.scoring2.csv"), read("referee.scoring2.md")) == second
    assert (read("referee.scoring1.csv"), read("referee.scoring1.md")) == first   # complete: never overwritten


def test_an_incomplete_kept_eval_csv_is_replaced_by_a_complete_one(tmp_path):
    eval_dir, spec, settings, env = eval_folder(tmp_path)
    reply = verdict("supported", FACT)
    run = lambda gw: score_eval(eval_dir, spec, settings, gw, env=env, served=served(env), reloader=lambda *a: None)
    run(FakeGateway([reply]))
    complete = (eval_dir / "referee.csv").read_bytes()
    (eval_dir / "referee.scoring1.csv").write_text("complete\nFalse\n", encoding="utf-8")
    spec.scoring = 2
    run(FakeGateway([reply]))
    assert (eval_dir / "referee.scoring1.csv").read_bytes() == complete


# ---- the scoring 2 prompt hash covers assistant/scoring.py ----

from assistant import scoring  # noqa: E402

RULE_NAMES = sorted(scoring.rules())


def _changed(value):
    if isinstance(value, re.Pattern):
        return re.compile(value.pattern + "x", value.flags)
    if isinstance(value, str):
        return value + "x"
    if isinstance(value, int):
        return value + 1
    if isinstance(value, frozenset):
        return value | {"zzz"}
    return (*value, "zzz")


def test_rules_name_every_constant_of_scoring():
    constants = {name for name in vars(scoring) if re.fullmatch(r"_?[A-Z][A-Z0-9_]*", name)}
    assert set(RULE_NAMES) == constants - {"SCORING_VERSIONS", "_NOT_RULES"}
    assert {"_GAP_RE", "_VERBS", "MAX_LABEL_WORDS", "MIN_CLAIM_PART", "_SECOND_CLAIM_RES"} <= set(RULE_NAMES)


@pytest.mark.parametrize("name", RULE_NAMES)
def test_a_changed_scoring_rule_changes_only_the_v2_hash(monkeypatch, name):
    before = prompt_hash_for(2)
    monkeypatch.setattr(scoring, name, _changed(getattr(scoring, name)))
    assert prompt_hash_for(2) != before and prompt_hash_for(1) == PROMPT_HASH


def test_pattern_flags_are_part_of_the_v2_hash(monkeypatch):
    before = prompt_hash_for(2)
    monkeypatch.setattr(scoring, "_GAP_RE", re.compile(scoring._GAP_RE.pattern))
    assert prompt_hash_for(2) != before


def test_the_v2_hash_is_the_same_in_every_process():
    code = "from assistant.referee import prompt_hash_for; print(prompt_hash_for(2))"
    for seed in ("1", "2"):
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                             cwd=BENCH.parent.parent, env={**os.environ, "PYTHONHASHSEED": seed})
        assert out.stdout.strip() == prompt_hash_for(2)
