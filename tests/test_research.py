import json
import sys

import httpx
import pytest

import fake_model
from assistant.config import Settings, Tier
from assistant.gateway import PrivacyError, TierNotReady
from assistant.research import WRITER_RULES, WRITER_RULES_GAPS, build_overrides, run_research
from assistant.runlog import RunLog, read_run

# Stands in for LDR: makes one model call through the proxy it was given, like LDR's
# openai_endpoint provider would, then writes a result in LDR's shape.
FAKE_LDR = r'''
import json, sys, urllib.request
job = json.load(sys.stdin)
o = job["overrides"]
body = json.dumps({"model": o["llm.model"], "messages": [{"role": "user", "content": job["query"]}]}).encode()
req = urllib.request.Request(o["llm.openai_endpoint.url"] + "/chat/completions", body,
                             {"Content-Type": "application/json"})
answer = json.load(urllib.request.urlopen(req))["choices"][0]["message"]["content"]
echo = o.get("search.engine.web.tavily.api_key", "")
result = {"summary": f"{answer} [1]", "sources": [
    {"index": "1", "title": "Python 3.15 docs", "link": "https://docs.python.org/3/whatsnew/3.15.html",
     "snippet": "lazy imports " + echo}]}
json.dump({"result": result, "error": None, "elapsed_s": 1.0}, open(job["out"], "w"))
'''


def settings_for(tmp_path) -> Settings:
    settings = Settings(runs_dir=tmp_path / "runs", default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["gemini"] = Tier(name="gemini", kind="cloud", base_url="http://cloud/v1",
                                    model="gemini-2.5-flash", api_key_env="TEST_GEMINI_KEY")
    return settings


def fake_runner(tmp_path) -> list[str]:
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    return [sys.executable, str(script)]


def upstream(seen: list):
    def handler(request):
        seen.append(request.url.host)
        return httpx.Response(200, content=fake_model.sse({"content": "Lazy imports are new"}))
    return httpx.MockTransport(handler)


def test_research_runs_ldr_through_the_gateway(tmp_path):
    settings, seen = settings_for(tmp_path), []
    log = RunLog(settings.runs_dir, task="research")
    result = run_research(settings, "What is new in Python 3.15?", log,
                          runner=fake_runner(tmp_path), transport=upstream(seen))

    assert result.error is None and result.summary == "Lazy imports are new [1]"
    assert seen == ["localhost"]
    report = result.report_path.read_text(encoding="utf-8")
    assert report.startswith("# What is new in Python 3.15?") and "https://docs.python.org/3/whatsnew/3.15.html" in report
    assert json.loads((result.run_dir / "sources.json").read_text())[0]["index"] == "1"
    steps = [r for r in read_run(log.path) if r["event"] == "step"]
    assert [(s["kind"], s.get("tier"), s["outcome"]) for s in steps] == [
        ("model", "local", "ok"), ("research", "local", "ok")]
    assert steps[0]["purpose"] == "proxy" and steps[1]["n_sources"] == 1


def test_private_research_refuses_cloud_tier_and_tavily(tmp_path, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-secret")
    settings = settings_for(tmp_path)
    for options in ({"tier": "gemini"}, {"search": "tavily"}):
        with pytest.raises(PrivacyError):
            run_research(settings, "q", RunLog(settings.runs_dir), runner=["never-run"], **options)


def test_tavily_needs_its_key_and_never_lands_in_saved_files(tmp_path, monkeypatch):
    settings, seen = settings_for(tmp_path), []
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    with pytest.raises(TierNotReady):
        run_research(settings, "q", RunLog(settings.runs_dir), search="tavily", public=True, runner=["never-run"])

    monkeypatch.setenv("TAVILY_API_KEY", "tvly-secret")
    log = RunLog(settings.runs_dir)
    result = run_research(settings, "q", log, search="tavily", public=True,
                          runner=fake_runner(tmp_path), transport=upstream(seen))
    assert result.error is None
    for path in [log.path, *result.run_dir.iterdir()]:
        assert "tvly-secret" not in path.read_text(encoding="utf-8")


def test_missing_ldr_python_is_reported(tmp_path):
    settings = settings_for(tmp_path)
    log = RunLog(settings.runs_dir)
    result = run_research(settings, "q", log, runner=[str(tmp_path / "no-such-python")], transport=upstream([]))
    assert "not found" in result.error
    assert [r["outcome"] for r in read_run(log.path)] == ["error"]


def test_overrides_point_ldr_at_the_proxy_and_stay_local(tmp_path):
    overrides = build_overrides(settings_for(tmp_path), tier="local", search="searxng",
                                proxy_url="http://127.0.0.1:5555/v1", private=True)
    assert overrides["llm.provider"] == "openai_endpoint"
    assert overrides["llm.openai_endpoint.url"] == "http://127.0.0.1:5555/v1"
    assert overrides["llm.require_local_endpoint"] is True and overrides["web.host"] == "127.0.0.1"
    assert "search.engine.web.tavily.api_key" not in overrides
    assert "source" in overrides["general.output_instructions"]   # citation rules for the local writer


def test_show_prints_research_steps(tmp_path, capsys):
    from assistant.__main__ import cmd_show
    settings, log = settings_for(tmp_path), RunLog(tmp_path / "runs", task="r")
    log.step("research", tier="local", search="searxng", outcome="ok", n_sources=4, elapsed_s=89.4)

    class Args:
        run = str(log.path)
    cmd_show(settings, Args())
    out = capsys.readouterr().out
    assert "local + searxng -> 4 sources" in out and "total=89.4 s" in out


# Like FAKE_LDR, but it also searches the way web_pages.load_retriever does: through the proxy.
SEARCHING_LDR = FAKE_LDR.replace(
    'echo = o.get("search.engine.web.tavily.api_key", "")',
    'reply = json.load(urllib.request.urlopen(urllib.request.Request(job["pages"]["search_url"], '
    'json.dumps({"query": "q"}).encode(), {"Content-Type": "application/json"})))\n'
    'echo = "engines=" + ",".join(r["engine"] for r in reply["results"]) + " job=" + json.dumps(job)')


def search_upstream(seen: list):
    """SearXNG has no results (its engines are suspended); Tavily answers; anything else is the model."""
    def handler(request):
        seen.append((request.url.host, request.headers.get("authorization", "")))
        if request.url.host == "127.0.0.1" and request.url.path == "/search":
            return httpx.Response(200, json={"results": []})
        if request.url.host == "api.tavily.com":
            return httpx.Response(200, json={"results": [{"title": "T", "url": "https://t.example/a", "content": "x"}]})
        if request.url.host == "t.example":
            return httpx.Response(404)
        return httpx.Response(200, content=fake_model.sse({"content": "Lazy imports are new"}))
    return httpx.MockTransport(handler)


def test_tavily_fallback_is_for_public_questions_and_the_key_stays_out_of_the_ldr_job(tmp_path, monkeypatch):
    import assistant.web_pages
    monkeypatch.setattr(assistant.web_pages, "MIN_GAP_S", 0)
    script = tmp_path / "searching_ldr.py"
    script.write_text(SEARCHING_LDR, encoding="utf-8")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-secret")
    settings, runner = settings_for(tmp_path), [sys.executable, str(script)]

    seen = []
    private = run_research(settings, "q", RunLog(settings.runs_dir), runner=runner, transport=search_upstream(seen))
    assert "engines= job=" in private.sources[0]["snippet"]          # no results, and Tavily was never asked
    assert all(host != "api.tavily.com" for host, _ in seen)

    for options in ({"public": True}, {"public_search": True}):      # the eval's local mode uses public_search
        seen, log = [], RunLog(settings.runs_dir)
        result = run_research(settings, "q", log, runner=runner, transport=search_upstream(seen), **options)
        snippet = result.sources[0]["snippet"]
        assert "engines=tavily job=" in snippet and "tvly" not in snippet   # the job LDR got holds no key
        assert ("api.tavily.com", "Bearer tvly-secret") in seen
        (step,) = [s for s in read_run(log.path) if s.get("kind") == "search"]
        assert step["tier"] == "tavily" and step["tier_kind"] == "cloud" and step["hits"] == 1
        for path in [log.path, *result.run_dir.iterdir()]:
            assert "tvly-secret" not in path.read_text(encoding="utf-8")

    with pytest.raises(PrivacyError):   # public_search never unlocks a cloud model
        run_research(settings, "q", RunLog(settings.runs_dir), tier="gemini", runner=["never-run"], public_search=True)


def test_offline_search_needs_kiwix_books(tmp_path):
    from assistant.gateway import TierNotReady
    settings = settings_for(tmp_path)
    settings.search.kiwix_books = []
    with pytest.raises(TierNotReady, match="kiwix_books"):
        run_research(settings, "q", RunLog(settings.runs_dir), search="offline", runner=["never-run"])


ENV_LDR = r'''
import json, os, sys
job = json.load(sys.stdin)
keys = sorted(k for k in os.environ if k in ("TAVILY_API_KEY", "TEST_GEMINI_KEY", "GITHUB_TOKEN", "HF_TOKEN",
                                             "SOME_OTHER_TOKEN", "LDR_SEARCH_PRIVATE_ENGINE_URL_ALLOWLIST"))
result = {"summary": "env " + ",".join(keys) + " [1]", "sources": [{"index": "1", "title": "t", "link": "https://x.example/"}]}
json.dump({"result": result, "error": None, "elapsed_s": 1.0}, open(job["out"], "w"))
'''


def test_ldr_subprocess_gets_no_keys_or_tokens(tmp_path, monkeypatch):
    """LDR is third-party code; it gets no cloud key in its environment, private or public."""
    script = tmp_path / "env_ldr.py"
    script.write_text(ENV_LDR, encoding="utf-8")
    for name in ("TAVILY_API_KEY", "TEST_GEMINI_KEY", "GITHUB_TOKEN", "HF_TOKEN", "SOME_OTHER_TOKEN"):
        monkeypatch.setenv(name, "secret")
    settings = settings_for(tmp_path)
    settings.research.web_pages = 0
    for public in (False, True):
        result = run_research(settings, "q", RunLog(settings.runs_dir), public=public,
                              runner=[sys.executable, str(script)])
        assert result.summary == "env LDR_SEARCH_PRIVATE_ENGINE_URL_ALLOWLIST [1]", result.error


def test_ldr_gets_the_research_step_max_tokens(tmp_path):
    settings = settings_for(tmp_path)
    settings.tiers["local"].max_tokens = 1000
    settings.tiers["local"].steps = {"research": {"max_tokens": 7000}}
    overrides = build_overrides(settings, tier="local", search="searxng",
                                proxy_url="http://127.0.0.1:5555/v1", private=True)
    assert overrides["llm.max_tokens"] == 7000


TWO_SEARCH_LDR = FAKE_LDR.replace(
    'echo = o.get("search.engine.web.tavily.api_key", "")',
    'for q in ("first question", "second question"):\n'
    '    urllib.request.urlopen(urllib.request.Request(job["pages"]["search_url"], '
    'json.dumps({"query": q}).encode(), {"Content-Type": "application/json"}))\n'
    'echo = ""')


def test_seed_search_runs_once(tmp_path, monkeypatch):
    import assistant.web_pages
    monkeypatch.setattr(assistant.web_pages, "MIN_GAP_S", 0)
    script = tmp_path / "two_search_ldr.py"
    script.write_text(TWO_SEARCH_LDR, encoding="utf-8")
    settings, log = settings_for(tmp_path), None
    settings.search.router = False
    log = RunLog(settings.runs_dir)
    run_research(settings, "How does Python lazy imports speed startup?", log, runner=[sys.executable, str(script)],
                 transport=search_upstream([]))
    queries = [s["query"] for s in read_run(log.path) if s.get("kind") == "search"]
    assert len(queries) == 3
    assert queries[0] == "first question" and queries[1] == "Python lazy imports speed startup"
    assert queries[2] == "second question"


def test_ldr_retriever_keeps_every_hit_of_the_first_search(tmp_path):
    """LDR's retriever engine keeps only docs[:search.max_results]; the first search can hold 8 router hits,
    5 Tavily hits and the seed search's hits, so the limit must leave room for all of them."""
    from assistant.web_pages import TAVILY_FALLBACK_K
    settings = settings_for(tmp_path)
    settings.research.web_pages = 8
    overrides = build_overrides(settings, tier="local", search="searxng",
                                proxy_url="http://127.0.0.1:5555/v1", private=True)
    assert overrides["search.max_results"] == 2 * (8 + TAVILY_FALLBACK_K) >= 26


def test_replayed_tavily_row_counts_only_tavily_hits(tmp_path):
    from assistant.snapshot import SearchSnapshot
    settings = settings_for(tmp_path)
    mixed = [{"title": "a", "url": "http://a", "content": "x", "engine": "kiwix_wikipedia"},
             {"title": "b", "url": "http://b", "content": "x", "engine": "tavily"}]
    folder = tmp_path / "saved"
    folder.mkdir()
    (folder / "searches.jsonl").write_text(json.dumps({"query": "q", "results": mixed}) + "\n", encoding="utf-8")
    script = tmp_path / "searching_ldr.py"
    script.write_text(SEARCHING_LDR, encoding="utf-8")
    settings.research.web_pages = 8
    log = RunLog(settings.runs_dir)
    run_research(settings, "q", log, runner=[sys.executable, str(script)], transport=upstream([]),
                 snapshot=SearchSnapshot(folder, "replay"))
    rows = [r for s in read_run(log.path) if s.get("kind") == "search" for r in s["sources"] if r["source"] == "tavily"]
    assert rows and all(r["hits"] == 1 for r in rows)


def test_gaps_section_picks_the_writer_rules_for_local_tiers_only(tmp_path):
    settings = settings_for(tmp_path)
    settings.tiers["cloud"] = Tier(name="cloud", kind="cloud", base_url="http://cloud/v1", model="m")
    build = lambda tier: build_overrides(settings, tier=tier, search="searxng",
                                         proxy_url="http://127.0.0.1:5555/v1", private=False)
    assert settings.research.gaps_section is False
    off_local, off_cloud = build("local"), build("cloud")
    assert off_local["general.output_instructions"] == WRITER_RULES
    settings.research.gaps_section = True
    assert build("local") == {**off_local, "general.output_instructions": WRITER_RULES_GAPS}
    assert build("cloud") == off_cloud and "general.output_instructions" not in off_cloud


def test_the_gaps_rules_keep_the_first_two_sentences():
    start = WRITER_RULES[:WRITER_RULES.index("Do not comment")]
    assert WRITER_RULES_GAPS == start + (
        "Do not comment on the sources in the body of the report. If the sources do not cover part of the "
        "question, leave that part out of the body and list it at the very end under the heading "
        "\"## Not found in the sources\", one full sentence per line, each starting with \"The sources do not "
        "say\" and with no source number. Put nothing else in that section, and leave it out when nothing is "
        "missing.")


def test_research_searches_through_page_searcher(tmp_path, monkeypatch):
    """Daily research and the tool servers share one search wiring; only a public question gets the key."""
    import assistant.research
    seen = []

    def page_searcher(settings, *, public, offline, transport=None):
        seen.append((public, offline))
        return lambda text, status: []
    monkeypatch.setattr(assistant.research, "page_searcher", page_searcher)
    settings = settings_for(tmp_path)
    for options in ({}, {"public": True}, {"public_search": True}, {"search": "offline"}):
        settings.search.kiwix_books = ["wikipedia_en"]
        run_research(settings, "q", RunLog(settings.runs_dir), runner=fake_runner(tmp_path),
                     transport=upstream([]), **options)
    assert seen == [(False, False), (True, False), (True, False), (False, True)]
