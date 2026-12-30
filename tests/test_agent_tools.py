import io
import json
import sys
from types import SimpleNamespace

import httpx
import pytest

import assistant.web_pages
from assistant import agent_tools, codex_worker, research
from assistant.config import Settings, Tier
from assistant.swapgen import EMBED_ID


def settings_for(tmp_path, **research_kw) -> Settings:
    settings = Settings(runs_dir=tmp_path / "runs", default_tier="local", codex_dir=tmp_path / "codex")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://127.0.0.1:1234/v1", model="gemma")
    for key, value in research_kw.items():
        setattr(settings.research, key, value)
    settings.search.kiwix_books = ["wikipedia_en"]
    return settings


def captured_calls(monkeypatch) -> list:
    calls = []

    def search_pages(searxng_url, text, k, **kwargs):
        calls.append({"url": searxng_url, "text": text, "k": k, **kwargs})
        return [{"title": "T", "url": "http://127.0.0.1:8090/a", "engine": "kiwix", "layer": "offline",
                 "text": "x" * 4000}]
    monkeypatch.setattr(assistant.web_pages, "search_pages", search_pages)
    return calls


def test_page_searcher_matches_daily_research(tmp_path, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-secret")
    calls = captured_calls(monkeypatch)
    settings = settings_for(tmp_path, web_pages=7)
    settings.search.thin_explainers, settings.search.thin_total = 2, 9

    research.page_searcher(settings, public=True, offline=False)("q", [])
    research.page_searcher(settings, public=False, offline=False)("q", [])
    research.page_searcher(settings, public=True, offline=True)("q", [])
    public, private, offline = calls
    assert (public["tavily_key"], public["k"], public["thin"], public["offline"]) == ("tvly-secret", 7, (2, 9), False)
    assert public["url"] == settings.searxng_url and public["router"].live
    assert private["tavily_key"] == "" and private["router"] is not None
    assert offline["offline"] is True and offline["tavily_key"] == ""
    assert offline["router"].live == [] and offline["router"].searxng_url == ""

    settings.research.tavily_fallback = False
    research.page_searcher(settings, public=True, offline=False)("q", [])
    settings.search.router = False
    research.page_searcher(settings, public=True, offline=False)("q", [])
    assert calls[3]["tavily_key"] == "" and calls[4]["router"] is None


def test_offline_docs_uses_offline_layer(tmp_path, monkeypatch):
    calls = captured_calls(monkeypatch)
    search = research.page_searcher(settings_for(tmp_path), public=False, offline=True)
    hits = agent_tools.offline_docs(search, "python lazy imports")
    assert calls[0]["offline"] is True and calls[0]["tavily_key"] == ""
    assert hits == [{"title": "T", "url": "http://127.0.0.1:8090/a", "text": "x" * 1500}]


def test_offline_docs_sends_nothing_off_this_pc(tmp_path):
    hosts = []

    def handler(request):
        hosts.append(request.url.host)
        raise httpx.ConnectError("down")
    search = research.page_searcher(settings_for(tmp_path), public=False, offline=True,
                                    transport=httpx.MockTransport(handler))
    assert agent_tools.offline_docs(search, "lazy imports") == "search is not available: is Docker Desktop open?"
    assert set(hosts) == {"127.0.0.1"}


@pytest.mark.parametrize("tool", [agent_tools.offline_docs, agent_tools.web_search])
def test_search_tools_empty_and_failed(tool):
    assert tool(lambda text, status: [], "q") == []
    assert tool(lambda text, status: status.append({"source": "kiwix", "outcome": "empty"}) or [], "q") == []

    def all_failed(text, status):
        status.extend([{"source": "kiwix", "outcome": "error: ConnectError: x"},
                       {"source": "tavily", "outcome": "error: Bearer tvly-secret"}])
        return []
    failed = tool(all_failed, "q")
    assert failed.startswith("search is not available") and "tvly" not in failed


def test_search_tool_crash_keeps_query_and_key_out(capsys):
    def boom(text, status):
        raise RuntimeError(f"bad header Bearer tvly-secret for {text}")
    answer = agent_tools.web_search(boom, "my private words")
    assert answer.startswith("search is not available")
    shown = answer + "".join(capsys.readouterr())
    assert "tvly-secret" not in shown and "private words" not in shown


def test_web_search_requires_public_header():
    for headers in ({}, {"X-Assistant-Privacy": "private"}, {"X-Assistant-Privacy": "Public "}):
        with pytest.raises(PermissionError):
            agent_tools.check_privacy_header(headers)
    agent_tools.check_privacy_header({"X-Assistant-Privacy": "public"})
    agent_tools.check_privacy_header({"x-assistant-privacy": "public"})


def doc(text, **metadata):
    return SimpleNamespace(page_content=text, metadata=metadata)


class Retriever:
    def invoke(self, query):
        if query == "boom":
            raise RuntimeError("embedding server down")
        return [doc("chunk " + query, title="Book (p. 3)", page=3, source="file:///x.pdf#page=3")]


def test_codex_search_shapes_hits():
    assert agent_tools.codex_search(Retriever(), "rag") == [{"title": "Book (p. 3)", "page": 3, "text": "chunk rag"}]


def test_codex_search_failure_is_a_short_text(capsys):
    answer = agent_tools.codex_search(Retriever(), "boom")
    assert answer.startswith("codex search is not available")
    assert "boom" not in answer + "".join(capsys.readouterr())


def test_codex_worker_protocol():
    lines = io.StringIO('{"query": "rag"}\n{"query": "boom"}\nnot json\n{"query": "é"}\n')
    out = io.StringIO()
    codex_worker.serve(Retriever, lines, out)
    replies = [json.loads(line) for line in out.getvalue().splitlines()]
    assert replies[0]["hits"] == [{"title": "Book (p. 3)", "page": 3, "text": "chunk rag"}]
    assert "embedding server down" in replies[1]["error"] and "error" in replies[2]
    assert replies[3]["hits"][0]["text"] == "chunk é"


def test_codex_worker_retries_a_load_that_failed():
    loads = []

    def load():
        loads.append(1)
        if len(loads) == 1:
            raise OSError("no index")
        return Retriever()
    out = io.StringIO()
    codex_worker.serve(load, io.StringIO('{"query": "a"}\n{"query": "b"}\n{"query": "c"}\n'), out)
    assert ["error" in json.loads(line) for line in out.getvalue().splitlines()] == [True, False, False]
    assert len(loads) == 2


def test_codex_worker_asks_the_tools_embedder_with_the_index_prefixes(monkeypatch):
    seen = {}

    def embeddings(url, model):
        return SimpleNamespace(prefixes="nomic" in model, model=model)

    def load_retriever(index_dir, url, model, k):
        seen["embedder"] = sys.modules["codex_index"].embeddings(url, model)
        seen["args"] = (index_dir, url, model, k)
        return Retriever()
    monkeypatch.setitem(sys.modules, "codex_index",
                        SimpleNamespace(embeddings=embeddings, load_retriever=load_retriever))
    codex_worker.load("idx", "http://127.0.0.1:1234/v1", EMBED_ID, "text-embedding-nomic-embed-text-v1.5", 8)
    assert seen["args"] == ("idx", "http://127.0.0.1:1234/v1", EMBED_ID, 8)
    assert (seen["embedder"].model, seen["embedder"].prefixes) == (EMBED_ID, True)


def test_codex_worker_as_a_script_keeps_stdout_for_replies(tmp_path, capfd):
    """The real worker file, beside a stand-in codex_index that prints to stdout like a noisy library."""
    (tmp_path / "codex_worker.py").write_text(agent_tools.CODEX_WORKER.read_text(encoding="utf-8"),
                                              encoding="utf-8")
    (tmp_path / "codex_index.py").write_text("""
import os
from types import SimpleNamespace as N

def embeddings(url, model):
    return N(model=model)

def load_retriever(index_dir, url, model, k):
    print("loading")
    os.write(1, b"from C\\n")
    return N(invoke=lambda q: [N(page_content=q, metadata={"title": "t", "page": 2})])
""", encoding="utf-8")
    worker = agent_tools.CodexWorker([sys.executable, str(tmp_path / "codex_worker.py"), "idx", "url", "served",
                                      "nomic", "8"], timeout_s=10.0)
    try:
        assert [d.page_content for d in worker.invoke("é 漢")] == ["é 漢"]
    finally:
        worker.close()
    err = capfd.readouterr().err
    assert "loading" in err and "from C" in err


# A stand-in worker: the first life dies on "die", "hang" never answers, "noise" prints to stderr.
FAKE_WORKER = r'''
import json, os, sys, time
sys.stdin.reconfigure(encoding="utf-8")
for line in sys.stdin:
    query = json.loads(line)["query"]
    if query == "die" or (query == "die once" and not os.path.exists(sys.argv[1])):
        open(sys.argv[1], "w").close()
        sys.exit(1)
    if query == "hang":
        time.sleep(60)
    if query == "fail":
        print(json.dumps({"error": "RuntimeError: down"}), flush=True)
        continue
    print(json.dumps({"hits": [{"title": "t", "page": 1, "text": f"{query} {os.getpid()}"}]}), flush=True)
'''


@pytest.fixture
def worker(tmp_path):
    script = tmp_path / "fake_worker.py"
    script.write_text(FAKE_WORKER, encoding="utf-8")
    worker = agent_tools.CodexWorker([sys.executable, str(script), str(tmp_path / "died")], timeout_s=5.0)
    yield worker
    worker.close()


def test_codex_worker_client_keeps_one_child_and_restarts_a_dead_one(worker):
    first = worker.invoke("é")[0].page_content.split()
    assert first[0] == "é" and worker.invoke("b")[0].page_content.split()[1] == first[1]
    again = worker.invoke("die once")[0].page_content.split()   # died, restarted, asked again
    assert again[-1] != first[1]
    with pytest.raises(RuntimeError, match="stopped"):
        worker.invoke("die")
    assert worker.invoke("c")[0].metadata == {"title": "t", "page": 1}


def test_codex_worker_client_errors_and_timeouts(worker):
    with pytest.raises(RuntimeError, match="down"):
        worker.invoke("fail")
    worker.timeout_s = 0.5
    with pytest.raises(TimeoutError):
        worker.invoke("hang")
    worker.timeout_s = 5.0
    assert worker.invoke("after")[0].page_content.startswith("after ")   # not the stale answer


def test_codex_worker_close_stops_the_child(worker):
    worker.invoke("a")
    child = worker._child
    worker.close()
    assert child.poll() is not None


def test_codex_worker_command(tmp_path, monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-secret")
    settings = settings_for(tmp_path, ldr_python=tmp_path / "ldr" / "python")
    worker = agent_tools.codex_client(settings)
    assert worker.command == [str(settings.research.ldr_python), str(agent_tools.CODEX_WORKER),
                              str(tmp_path / "codex" / ".index"), "http://127.0.0.1:1234/v1", EMBED_ID,
                              settings.research.embed_model, str(settings.research.codex_k)]
    assert "TAVILY_API_KEY" not in worker.env and worker.env["PYTHONIOENCODING"] == "utf-8"


def test_not_ready_reasons(tmp_path):
    settings = settings_for(tmp_path, ldr_python=tmp_path / "no-python")
    assert "codex index" in agent_tools.not_ready("codex", settings)
    index = tmp_path / "codex" / ".index"
    index.mkdir(parents=True)
    (index / "index.json").write_text('{"embed_model": "nomic-embed"}', encoding="utf-8")
    assert "LDR's Python was not found" in agent_tools.not_ready("codex", settings)
    settings.research.ldr_python = tmp_path / "codex"
    assert agent_tools.not_ready("codex", settings) == ""
    (index / "index.json").write_text('{"embed_model": "other"}', encoding="utf-8")
    assert "nomic" in agent_tools.not_ready("codex", settings)

    assert agent_tools.not_ready("offline-docs", settings) == agent_tools.not_ready("web-search", settings) == ""
    settings.search.kiwix_url = "http://kiwix.example:8090"
    assert "this PC" in agent_tools.not_ready("offline-docs", settings)
    settings.search.kiwix_books = []
    assert "kiwix_books" in agent_tools.not_ready("offline-docs", settings)
    settings.research.web_pages = 0
    assert "web_pages" in agent_tools.not_ready("web-search", settings)
