"""Preflight: the dev run that must pass before a test attempt counts."""
import json
from types import SimpleNamespace

import httpx
import pytest

from assistant import __main__ as cli
from assistant import preflight
from assistant.bench_spec import FitLimits
from assistant.config import SearchSettings, Settings, Tier
from assistant.preflight import BenchRefused, log_problems, require_passed, run_problems, search_problems, write_record
from test_ledger import bench  # noqa: F401  (the fixture: a fake repo, git, GGUFs and run_eval)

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
