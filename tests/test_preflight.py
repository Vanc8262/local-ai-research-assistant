"""Preflight: the dev run that must pass before a test attempt counts."""
import json
import sys
from types import SimpleNamespace

import httpx
import pytest

from assistant import __main__ as cli
from assistant import preflight
from assistant.bench_spec import FitLimits
from assistant.config import SearchSettings, Settings, Tier
from assistant.preflight import (CANDIDATE_CREDITS, HYBRID_CREDITS, ROUND_CREDITS, BenchRefused, credits_needed,
                                 log_problems, require_passed, run_problems, search_problems, tavily_credits_left,
                                 write_record)
from assistant.ledger import read_ledger, record_attempt
from assistant.referee import PROMPT_HASH, prompt_hash_for
from assistant.research import run_research
from assistant.runlog import RunLog
import test_ledger
from test_ledger import bench  # noqa: F401  (the fixture: a fake repo, git, GGUFs and run_eval)
from test_research import SEARCHING_LDR, search_upstream, settings_for

REAL_REQUIRE = preflight.require_passed
FIT = FitLimits(min_free_ram_mb=2048, max_report_minutes=60, max_error_share=0.1, context=8192)
TIER = Tier(name="local", kind="local", base_url="http://127.0.0.1:1234/v1", model="m", max_tokens=1000)


def _model(path, n, purpose, step=None, tokens=10, finish="stop", answer="text", cap=None, **extra):
    lines = [{"kind": "model", "purpose": purpose, "finish_reason": finish, "completion_tokens": tokens,
              "answer": answer, "sent": {"max_tokens": cap, "step": step}, **extra} for _ in range(n)]
    with path.open("a", encoding="utf-8") as handle:
        handle.writelines(json.dumps(line) + "\n" for line in lines)


def test_search_problems_reports_down_services():
    settings = Settings(searxng_url="http://s:8888", search=SearchSettings(kiwix_url="http://k:8090"))

    def get(url, timeout):
        if "s:8888" in url:
            raise httpx.ConnectError("refused")
        return SimpleNamespace(status_code=200)
    (problem,), _ = search_problems(settings, environ={"TAVILY_API_KEY": "k"}, get=get)
    assert "http://s:8888/search?q=test&format=json" in problem and "docker compose up -d" in problem
    assert len(search_problems(settings, environ={"TAVILY_API_KEY": "k"}, get=lambda url, timeout: SimpleNamespace(status_code=500))[0]) == 2


class FakeRouter:
    def __init__(self, by_query=None, default=("kiwix_wikipedia", "stackexchange", "searxng", "openalex")):
        self.by_query, self.default, self.asked = by_query or {}, default, []

    def search(self, query, k, **kw):
        self.asked.append(query)
        return [{"source": s, "url": f"http://x/{s}"} for s in self.by_query.get(query, self.default)], []


def _ok(url, timeout):
    return SimpleNamespace(status_code=200)


def _settings(fallback=False):
    settings = Settings(searxng_url="http://s:8888", search=SearchSettings(kiwix_url="http://k:8090"))
    settings.research.tavily_fallback = fallback
    return settings


def test_preflight_passes_with_real_hits():
    router = FakeRouter()
    assert search_problems(_settings(), router, {}, _ok) == ([], [])
    assert len(router.asked) == 4


def test_preflight_fails_without_wikipedia():
    router = FakeRouter({"softmax temperature sampling": ("stackexchange", "searxng")})
    problems, warnings = search_problems(_settings(), router, {}, _ok)
    assert len(problems) == 1 and "softmax temperature sampling" in problems[0] and "Kiwix Wikipedia" in problems[0]


def test_preflight_warns_on_empty_searxng():
    router = FakeRouter(default=("kiwix_wikipedia", "stackexchange", "openalex"))
    problems, warnings = search_problems(_settings(), router, {}, _ok)
    assert problems == [] and len(warnings) == 1 and "SearXNG" in warnings[0]


def test_preflight_needs_tavily_key_when_fallback_on():
    problems, _ = search_problems(_settings(fallback=True), FakeRouter(), {}, _ok)
    assert len(problems) == 1 and "TAVILY_API_KEY" in problems[0]
    assert search_problems(_settings(fallback=True), FakeRouter(), {"TAVILY_API_KEY": "k"}, _ok) == ([], [])


def test_preflight_skips_queries_when_search_is_down():
    router = FakeRouter()
    problems, _ = search_problems(_settings(), router, {}, lambda url, timeout: SimpleNamespace(status_code=500))
    assert len(problems) == 2 and router.asked == []


def test_log_problems_flags_length_empty_and_p90(tmp_path):
    log = tmp_path / "a.jsonl"
    _model(log, 1, "verify", finish="length")
    _model(log, 1, "verify", answer="  ")
    _model(log, 1, "verify", answer="", error="timeout")   # a transport error is not an empty reply
    _model(log, 8, "proxy", tokens=5000, cap=6000)         # p90 5000 is over 0.8 * 6000 = 4800
    _model(log, 4, "repair", tokens=990, cap=1000)         # too few calls to judge p90
    with log.open("a") as handle:
        handle.write(json.dumps({"kind": "decide", "error": "down"}) + "\n")
    problems = log_problems([log], TIER)
    assert any(p.startswith("check") and "1 of 3 replies were cut off" in p for p in problems)
    assert any(p.startswith("check") and "1 of 3 replies were empty" in p for p in problems)
    assert any(p.startswith("research") and "p90" in p and "6000" in p for p in problems)
    assert not any(p.startswith("repair") for p in problems)
    assert any(p.startswith("decide") for p in problems)


def test_log_problems_clean(tmp_path):
    log = tmp_path / "a.jsonl"
    _model(log, 6, "proxy", step="research", tokens=3000, cap=6000)
    _model(log, 2, "verify", tokens=50)
    with log.open("a") as handle:
        handle.write(json.dumps({"kind": "decide", "error": None}) + "\n")
    assert log_problems([log], TIER) == []


def test_p90_uses_the_smallest_cap_seen(tmp_path):
    log = tmp_path / "a.jsonl"
    _model(log, 4, "verify", tokens=1300, cap=3000)   # the retry's doubled cap
    _model(log, 4, "verify", tokens=1300, cap=1500)
    assert any("p90" in p and "1500" in p for p in log_problems([log], TIER))


def test_require_passed_checks_the_key_inside_the_record(tmp_path):
    write_record("k1", "e", [], tmp_path)
    (tmp_path / "results/preflight/k2.json").write_text(
        (tmp_path / "results/preflight/k1.json").read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(BenchRefused):
        require_passed("k2", tmp_path)


def test_run_problems_check_errors_and_fit():
    ok = {"question": "q", "run": 1, "outcome": "ok", "research_s": 60, "verify_s": 60, "repair_s": 0,
          "check_errors": 0, "min_free_ram_mb": 4000}
    assert run_problems([ok], FIT) == []
    bad = [{**ok, "outcome": "no_report"}, {**ok, "check_errors": 2}, {**ok, "research_s": 4000},
           {**ok, "min_free_ram_mb": 1000}]
    assert len(run_problems(bad, FIT)) == 4


def test_record_roundtrip_and_require_passed(tmp_path):
    with pytest.raises(BenchRefused, match="no passing preflight for candidate key k1"):
        require_passed("k1", tmp_path)
    path = write_record("k1", "eval-1", ["boom"], tmp_path)
    record = json.loads(path.read_text(encoding="utf-8"))
    assert path == tmp_path / "results" / "preflight" / "k1.json" and record["passed"] is False
    assert record["problems"] == ["boom"] and record["candidate_key"] == "k1" and record["eval_id"] == "eval-1"
    with pytest.raises(BenchRefused):
        require_passed("k1", tmp_path)
    write_record("k1", "eval-2", [], tmp_path)
    require_passed("k1", tmp_path)


def _good_run(bench):
    """One finished run with a clean log, as the fake eval returns it."""
    runs = bench.tmp / "runs"
    runs.mkdir(exist_ok=True)
    _model(runs / "r1.jsonl", 1, "verify", tokens=10)
    bench.state["rows"] = [{"outcome": "ok", "gate": "pass", "run_id": "r1"}]


def _real_rule(monkeypatch):
    monkeypatch.setattr(cli.preflight, "require_passed", REAL_REQUIRE)
    monkeypatch.setattr(cli.preflight, "search_problems", lambda settings: ([], []))


def test_test_split_refuses_without_preflight(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    assert bench("--candidate", "gemma-e4b", "--split", "test") == 2
    assert "no passing preflight" in capsys.readouterr().out and not bench.calls


def test_untracked_preflight_record_keeps_tree_clean(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    _good_run(bench)
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 0
    (call,) = bench.calls
    key = call["bench"]["candidate_key"]
    assert call["questions"] == ["dev_a", "dev_b"] and call["modes"] == ["local"]
    record = bench.repo / "results" / "preflight" / f"{key}.json"
    assert json.loads(record.read_text(encoding="utf-8"))["passed"] is True
    # the record is untracked: the fake git (like --untracked-files=no) reports a clean tree
    assert bench("--candidate", "gemma-e4b", "--split", "test") == 0
    assert bench.calls[1]["bench"]["candidate_key"] == key and bench.calls[1]["bench"]["tree_clean"] is True


def test_preflight_failure_exits_4_and_blocks_the_test_split(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    bench.state["rows"] = [{"outcome": "no_report", "question": "q", "run": 1}]
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 4
    assert "no report" in capsys.readouterr().out
    assert bench("--candidate", "gemma-e4b", "--split", "test") == 2


def test_preflight_refusals(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    assert bench("--candidate", "gemma-e4b", "--split", "test", "--preflight") == 2
    assert bench("--candidate", "gemma-e4b", "--preflight") == 2   # --split dev is required
    bench.state["porcelain"] = " M assistant/verify.py"
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 2
    assert "clean git tree" in capsys.readouterr().out and not bench.calls


def test_preflight_stops_before_the_eval_when_search_is_down(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    monkeypatch.setattr(cli.preflight, "search_problems", lambda settings: (["http://s down; start Docker"], []))
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 4
    assert not bench.calls and "start Docker" in capsys.readouterr().out


def test_aborted_preflight_overwrites_an_older_passing_record(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    _good_run(bench)
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 0
    key = bench.calls[0]["bench"]["candidate_key"]
    bench.state["rows"] = cli.EvalAborted("too many check errors")
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 4
    record = json.loads((bench.repo / "results" / "preflight" / f"{key}.json").read_text(encoding="utf-8"))
    assert record["passed"] is False and "eval aborted: too many check errors" in record["problems"]
    assert bench("--candidate", "gemma-e4b", "--split", "test") == 2


def test_preflight_without_run_logs_does_not_pass(bench, monkeypatch):
    _real_rule(monkeypatch)
    bench.state["rows"] = [{"outcome": "ok", "run_id": "missing"}]
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 4


def test_preflight_refuses_flags_that_change_the_run(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    for flags in (["--only", "dev_a"], ["--verify-tier", "local"], ["--no-tavily"], ["--replay-search", "snap"]):
        assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight", *flags) == 2
        assert "leave out" in capsys.readouterr().out
    assert not bench.calls


def test_preflight_refuses_a_different_served_gguf(bench, monkeypatch, capsys):
    _real_rule(monkeypatch)
    bench.state["served"] = str(bench.tmp / "other.gguf")
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 2
    assert "other.gguf" in capsys.readouterr().out and not bench.calls


def test_default_preflight_router_has_no_cache(monkeypatch):
    """The 7-day search cache would answer the preflight's fixed queries after one good run, hiding a source that is down."""
    seen = []

    monkeypatch.setattr("assistant.sources.Router.search", lambda self, q, k, **kw: (seen.append(self) or ([
        {"source": s} for s in ("kiwix_wikipedia", "stackexchange", "searxng", "openalex")], [])))
    assert search_problems(_settings(), None, {}, _ok) == ([], [])
    assert seen and all(router.cache_dir is None for router in seen)


# --- Tavily credits -------------------------------------------------------------------------------

KEY = "tvly-secret-key"
NORMAL = {"key": {"usage": 10, "limit": None}, "account": {"plan_usage": 100, "plan_limit": 1000}}


def _usage(status=200, body=NORMAL, **reply):
    def get(url, **kwargs):
        assert url == "https://api.tavily.com/usage" and kwargs["headers"] == {"Authorization": f"Bearer {KEY}"}
        assert kwargs["follow_redirects"] is False   # the key never follows a redirect
        return httpx.Response(status, **(reply or {"json": body}))
    return get


def test_tavily_credits_left_reads_the_lower_of_account_and_key():
    assert tavily_credits_left(KEY, _usage()) == 900   # a null key limit: the account decides
    assert tavily_credits_left(KEY, _usage(body={**NORMAL, "key": {"usage": 10, "limit": 210}})) == 200
    assert tavily_credits_left(KEY, _usage(body={**NORMAL, "key": {"usage": 10, "limit": 5000}})) == 900


def _timeout(url, **kwargs):
    raise httpx.ConnectTimeout(f"timed out sending {kwargs['headers']}")


def _bad_header(url, **kwargs):
    raise httpx.LocalProtocolError(f"Illegal header value {kwargs['headers']}")


@pytest.mark.parametrize("get", [
    _usage(401), _usage(429), _usage(302, headers={"location": "https://elsewhere.example/"}), _timeout,
    _bad_header, _usage(text="<html>down for maintenance</html>"), _usage(body=[]), _usage(body={}),
    _usage(body={"account": NORMAL["account"]}), _usage(body={**NORMAL, "account": {"plan_usage": 1}}),
    _usage(body={**NORMAL, "account": {"plan_usage": 1, "plan_limit": None}}),
    _usage(body={**NORMAL, "key": {"limit": 100}}),
    *(_usage(body={**NORMAL, "account": {**NORMAL["account"], field: value}})
      for field in ("plan_usage", "plan_limit") for value in (-1, 1.5, 100.0, "100", True)),
    *(_usage(body={**NORMAL, "key": {"usage": 10, "limit": 210, field: value}})
      for field in ("usage", "limit") for value in (-1, 1.5, "100", True))])
def test_tavily_credits_left_is_none_when_it_cannot_be_read(get, capsys, caplog):
    assert tavily_credits_left(KEY, get) is None
    captured = capsys.readouterr()
    assert KEY not in captured.out + captured.err + caplog.text


def test_credits_needed():
    assert (ROUND_CREDITS, CANDIDATE_CREDITS, HYBRID_CREDITS) == (600, 150, 300)
    assert credits_needed(True, False) == credits_needed(True, True) == 600
    assert credits_needed(False, False) == 150 and credits_needed(False, True) == 450


@pytest.fixture
def tavily(bench, monkeypatch):
    """The bench with a spec whose Tavily fallback is on, a key, and a fake usage endpoint.
    state["left"] is the credits it reports (None: unreadable); state["asked"] lists the keys."""
    text = test_ledger.SPEC.read_text(encoding="utf-8").replace("tavily_fallback = false", "tavily_fallback = true")
    spec = bench.tmp / "fallback.toml"
    spec.write_text(text, encoding="utf-8")
    monkeypatch.setattr(test_ledger, "SPEC", spec)
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    state = {"left": 1000, "asked": []}
    monkeypatch.setattr(cli.preflight, "tavily_credits_left",
                        lambda key: state["asked"].append(key) or state["left"])
    return state


TEST_RUN = ("--candidate", "gemma-e4b", "--split", "test")


@pytest.mark.parametrize("left, needle", [(599, "599"), (None, "--tavily-unchecked")])
def test_test_split_refused_without_enough_credits(bench, tavily, capsys, left, needle):
    tavily["left"] = left
    assert bench(*TEST_RUN) == 2
    out = capsys.readouterr().out
    assert needle in out and "600" in out and KEY not in out
    assert not bench.calls and read_ledger(bench.ledger) == [] and tavily["asked"] == [KEY]


def test_tavily_unchecked_confirms_only_an_unreadable_count(bench, tavily, capsys):
    tavily["left"] = 10
    assert bench(*TEST_RUN, "--tavily-unchecked") == 2 and not bench.calls
    tavily["left"] = None
    assert bench(*TEST_RUN, "--tavily-unchecked") == 0
    assert "not checked" in capsys.readouterr().out and len(bench.calls) == 1


def test_test_split_refused_without_a_key(bench, tavily, monkeypatch, capsys):
    monkeypatch.delenv("TAVILY_API_KEY")
    assert bench(*TEST_RUN, "--tavily-unchecked") == 2
    assert "TAVILY_API_KEY" in capsys.readouterr().out and not bench.calls and tavily["asked"] == []


@pytest.mark.parametrize("version, extra, left, code", [
    (1, [], 599, 2), (1, [], 600, 0),                        # a row of this version: the round has begun
    (2, [], 149, 2), (2, [], 150, 0)])
def test_credits_needed_after_the_first_attempt_of_the_round(bench, tavily, version, extra, left, code):
    record_attempt(bench.ledger, {"bench_version": 2 if version == 1 else 1, "candidate": "qwen-9b",
                                  "candidate_key": "k-other", "gguf_sha256": "f" * 64, "split": "test",
                                  "eval_id": "eval-old"})
    bench.state["head"]["results/bench_ledger.csv"] = bench.ledger.read_text(encoding="utf-8")
    tavily["left"] = left
    assert bench(*TEST_RUN, *extra) == code


@pytest.mark.parametrize("left, code", [(449, 2), (450, 0)])
def test_hybrid_needs_more_credits_mid_round(bench, tavily, left, code):
    record_attempt(bench.ledger, {"bench_version": 1, "candidate": "qwen-9b", "candidate_key": "k-other",
                                  "gguf_sha256": "f" * 64, "split": "test", "eval_id": "eval-old"})
    bench.state["head"]["results/bench_ledger.csv"] = bench.ledger.read_text(encoding="utf-8")
    tavily["left"] = left
    assert bench(*TEST_RUN, "--mode", "hybrid") == code


def test_preflight_needs_the_credits_too(bench, tavily, monkeypatch, capsys):
    _real_rule(monkeypatch)
    tavily["left"] = 100
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--preflight") == 2
    assert "600" in capsys.readouterr().out and not bench.calls


@pytest.mark.parametrize("extra", [[], ["--preflight"], ["--mode", "hybrid"]])
def test_every_run_with_the_fallback_on_is_refused_without_a_key(bench, tavily, monkeypatch, capsys, extra):
    monkeypatch.delenv("TAVILY_API_KEY")
    assert bench("--candidate", "gemma-e4b", "--split", "dev", *extra) == 2
    assert "TAVILY_API_KEY" in capsys.readouterr().out and not bench.calls and tavily["asked"] == []


def test_a_run_with_the_fallback_off_needs_no_key(bench, tavily, monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY")
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--no-tavily") == 0


def test_dev_runs_never_ask_for_credits(bench, tavily):
    assert bench("--candidate", "gemma-e4b", "--split", "dev") == 0 and tavily["asked"] == []


def test_bench_v1_never_asks_tavily(bench, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    monkeypatch.setattr(cli.preflight, "tavily_credits_left", lambda key: pytest.fail("asked Tavily"))
    assert bench(*TEST_RUN) == 0


def test_private_question_never_reaches_tavily(tmp_path, monkeypatch):
    import assistant.web_pages
    monkeypatch.setattr(assistant.web_pages, "MIN_GAP_S", 0)
    monkeypatch.setenv("TAVILY_API_KEY", KEY)
    script = tmp_path / "searching_ldr.py"
    script.write_text(SEARCHING_LDR, encoding="utf-8")
    settings, seen = settings_for(tmp_path), []
    settings.research.tavily_fallback = True
    run_research(settings, "q", RunLog(settings.runs_dir), runner=[sys.executable, str(script)],
                 transport=search_upstream(seen))
    assert seen and all(host != "api.tavily.com" for host, _ in seen)


# --- the variance probe ----------------------------------------------------------------------------

def test_variance_probe_reruns_the_dev_split_and_writes_no_ledger_row(bench):
    assert bench("--candidate", "gemma-e4b", "--split", "dev", "--variance-probe", "3") == 0
    (call,) = bench.calls
    assert call["runs"] == 3 and call["questions"] == ["dev_a", "dev_b"]
    assert call["bench"]["run_class"] == "variance_probe"
    assert bench.ledger.read_text(encoding="utf-8") == bench.header
    assert bench("--candidate", "gemma-e4b", "--split", "dev") == 0
    assert bench.calls[1]["bench"]["run_class"] == "bench" and bench.calls[1]["runs"] == 1


@pytest.mark.parametrize("extra", [["--split", "test", "--variance-probe", "3"],
                                   ["--split", "dev", "--preflight", "--variance-probe", "3"],
                                   ["--split", "dev", "--variance-probe", "0"]])
def test_variance_probe_refusals(bench, capsys, extra):
    assert bench("--candidate", "gemma-e4b", *extra) == 2
    assert "--variance-probe" in capsys.readouterr().out
    assert not bench.calls and read_ledger(bench.ledger) == []


# --- the hybrid reference's key ----------------------------------------------------------------------

@pytest.fixture
def hybrid(bench, monkeypatch):
    """The bench with a scoring 2 spec and a config that has Gemini's tier; run(*argv) starts a hybrid run."""
    _real_rule(monkeypatch)
    monkeypatch.setattr(cli.preflight, "require_passed", lambda key, root: None)
    monkeypatch.delenv("TEST_GEMINI_KEY", raising=False)
    text = test_ledger.SPEC.read_text(encoding="utf-8").replace(PROMPT_HASH, prompt_hash_for(2))
    spec = bench.tmp / "scoring2.toml"
    spec.write_text(text.replace("runs = 1\n", "runs = 1\nscoring = 2\n", 1), encoding="utf-8")
    monkeypatch.setattr(test_ledger, "SPEC", spec)
    config = bench.tmp / "assistant.toml"
    config.write_text(config.read_text(encoding="utf-8") + '\n[tiers.gemini]\nkind = "cloud"\nmodel = "gemini"\n'
                      'base_url = "http://cloud/v1"\napi_key_env = "TEST_GEMINI_KEY"\n', encoding="utf-8")
    _good_run(bench)
    return lambda *argv: bench("--candidate", "gemma-e4b", *argv)


HYBRID_RUNS = [["--split", "test", "--mode", "hybrid"], ["--split", "dev", "--preflight", "--mode", "hybrid"]]


@pytest.mark.parametrize("argv", HYBRID_RUNS)
def test_a_v2_hybrid_test_run_and_its_preflight_need_the_writers_key(bench, hybrid, monkeypatch, capsys, argv):
    assert hybrid(*argv) == 2
    assert "TEST_GEMINI_KEY is not set" in capsys.readouterr().out
    assert not bench.calls and read_ledger(bench.ledger) == []
    monkeypatch.setenv("TEST_GEMINI_KEY", "AIza-secret")
    assert hybrid(*argv) == 0
    assert len(bench.calls) == 1 and "AIza-secret" not in capsys.readouterr().out


def test_a_v2_hybrid_test_run_needs_the_writers_tier(bench, hybrid, capsys):
    config = bench.tmp / "assistant.toml"
    config.write_text(config.read_text(encoding="utf-8").split("\n[tiers.gemini]")[0], encoding="utf-8")
    assert hybrid("--split", "test", "--mode", "hybrid") == 2
    assert "'gemini'" in capsys.readouterr().out and not bench.calls


@pytest.mark.parametrize("argv", [["--split", "test"], ["--split", "dev", "--preflight"],
                                  ["--split", "dev", "--mode", "hybrid"]])
def test_other_v2_runs_need_no_gemini_key(hybrid, argv):
    assert hybrid(*argv) == 0


@pytest.mark.parametrize("argv", HYBRID_RUNS)
def test_v1_hybrid_runs_start_without_the_key_as_before(bench, monkeypatch, argv):
    _real_rule(monkeypatch)
    monkeypatch.setattr(cli.preflight, "require_passed", lambda key, root: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    _good_run(bench)
    assert bench("--candidate", "gemma-e4b", *argv) == 0
