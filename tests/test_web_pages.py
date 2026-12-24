import json

import httpx

import assistant.web_pages
from assistant.web_pages import is_thin, search_pages

assistant.web_pages.MIN_GAP_S = 0   # no pacing in tests





def test_results_carry_page_passages_and_fall_back_to_the_snippet():
    long_page = "<html><nav>menu</nav><p>" + "filler text. " * 300 + "QLoRA uses 4-bit NormalFloat (NF4) quantization. " \
                + "more filler. " * 300 + "</p></html>"

    def handler(request):
        if request.url.path == "/search":
            return httpx.Response(200, json={"results": [
                {"title": "QLoRA", "url": "https://a.example/qlora", "content": "QLoRA paper"},
                {"title": "Down", "url": "https://b.example/down", "content": "only a snippet"},
                {"title": "Third", "url": "https://c.example/3", "content": "beyond k"}]})
        if request.url.host == "a.example":
            return httpx.Response(200, text=long_page, headers={"content-type": "text/html"})
        return httpx.Response(503)

    first, second = search_pages("http://127.0.0.1:8888", "QLoRA NF4 quantization", k=2,
                                 transport=httpx.MockTransport(handler))
    assert first["url"] == "https://a.example/qlora" and first["text"].startswith("QLoRA paper")
    assert "NF4" in first["text"] and "menu" not in first["text"] and len(first["text"]) < 2500
    assert second["text"] == "only a snippet"


def test_tavily_answers_only_when_searxng_is_empty_and_a_key_was_passed():
    seen = []

    def handler(request):
        seen.append((request.url.host, request.headers.get("authorization", "")))
        if request.url.path == "/search" and request.url.host == "127.0.0.1":
            return httpx.Response(200, json={"results": [], "unresponsive_engines": [["brave", "Suspended"]]})
        if request.url.host == "api.tavily.com":
            return httpx.Response(200, json={"results": [{"title": "T", "url": "https://t.example/a", "content": "from tavily"}]})
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    assert search_pages("http://127.0.0.1:8888", "q", transport=transport) == []
    assert all(host != "api.tavily.com" for host, _ in seen)        # no key, no cloud request
    (hit,) = search_pages("http://127.0.0.1:8888", "q", transport=transport, tavily_key="tvly-k")
    assert hit["engine"] == "tavily" and hit["text"] == "from tavily"
    assert ("api.tavily.com", "Bearer tvly-k") in seen


def test_web_pages_loads_without_the_gateway():
    """ldr_runner imports web_pages inside LDR's venv; it must not drag in the gateway,
    the model client or the verifier."""
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    code = ("import sys, assistant.web_pages; "
            "print(sorted(m for m in sys.modules if m.startswith(('assistant.', 'bench'))))")
    out = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, check=True).stdout
    for module in ("assistant.gateway", "assistant.client", "assistant.verify", "bench"):
        assert f"'{module}" not in out, out


def test_hits_with_no_host_are_dropped():
    def handler(request):
        if request.url.path == "/search":
            return httpx.Response(200, json={"results": [
                {"title": "Bad", "url": "/go/v1/x", "content": "relative"},
                {"title": "Bad2", "url": "http:///go/v1/x", "content": "empty host"},
                {"title": "Good", "url": "https://a.example/p", "content": "fine"}]})
        return httpx.Response(503)

    hits = search_pages("http://127.0.0.1:8888", "q", transport=httpx.MockTransport(handler))
    assert [h["url"] for h in hits] == ["https://a.example/p"]


def test_a_malformed_link_is_dropped_not_a_crash():
    def handler(request):
        if request.url.path == "/search":
            return httpx.Response(200, json={"results": [
                {"title": "Bad", "url": "http://[abc", "content": "unclosed bracket"},
                {"title": "Good", "url": "https://a.example/p", "content": "fine"}]})
        return httpx.Response(503)

    hits = search_pages("http://127.0.0.1:8888", "q", transport=httpx.MockTransport(handler))
    assert [h["url"] for h in hits] == ["https://a.example/p"]


class FakeRouter:
    def __init__(self, hits):
        self.hits = hits

    def search(self, query, k, *, offline=False, transport=None):
        return [dict(h) for h in self.hits], [{"source": "fake", "outcome": "ok", "hits": len(self.hits), "s": 0}]


def router_hit(source, n):
    return {"title": f"{source} {n}", "url": f"https://{source}.example/{n}", "content": f"{source} text",
            "engine": source, "layer": "live", "source": source}


def tavily_transport(seen, status=200):
    def handler(request):
        if request.url.host == "api.tavily.com":
            seen.append(json.loads(request.content))
            if status != 200:
                return httpx.Response(status)
            return httpx.Response(200, json={"results": [
                {"title": "T1", "url": "https://t.example/1", "content": "one"},
                {"title": "Dup", "url": "https://kiwix_wikipedia.example/0", "content": "same url as a router hit"}]})
        seen.append({"fetched": request.url.host})
        return httpx.Response(404)
    return httpx.MockTransport(handler)


def test_is_thin():
    wiki, other = router_hit("kiwix_wikipedia", 0), router_hit("github", 0)
    assert is_thin([wiki, wiki] + [other] * 6, 3, 5)         # 2 explainers
    assert is_thin([wiki] * 3 + [other], 3, 5)                # 4 in all
    assert not is_thin([wiki] * 3 + [other] * 2, 3, 5)
    assert is_thin([], 3, 5)


def test_thin_search_asks_tavily_for_public():
    seen, status = [], []
    router = FakeRouter([router_hit("kiwix_wikipedia", 0), router_hit("github", 1), router_hit("github", 2)])
    hits = search_pages("http://127.0.0.1:8888", "q", router=router, tavily_key="k", thin=(3, 5), status=status,
                        transport=tavily_transport(seen))
    assert {"query": "q", "max_results": 5} in seen
    assert [h["url"] for h in hits][-1] == "https://t.example/1" and hits[-1]["layer"] == "cloud"
    assert [h["engine"] for h in hits].count("tavily") == 1   # the duplicate URL was dropped
    assert {"source": "tavily", "outcome": "ok", "hits": 1, "reason": "thin"} in status


def test_full_search_skips_tavily():
    seen = []
    router = FakeRouter([router_hit("kiwix_wikipedia", i) for i in range(3)] + [router_hit("github", i) for i in range(2)])
    search_pages("http://127.0.0.1:8888", "q", router=router, tavily_key="k", thin=(3, 5), transport=tavily_transport(seen))
    assert all("max_results" not in s for s in seen)


def test_no_key_or_offline_never_asks_tavily():
    seen = []
    router = FakeRouter([router_hit("github", 1)])
    search_pages("http://127.0.0.1:8888", "q", router=router, tavily_key="", thin=(3, 5), transport=tavily_transport(seen))
    assert all("max_results" not in s for s in seen)
    seen.clear()
    search_pages("http://127.0.0.1:8888", "q", router=router, tavily_key="k", thin=(3, 5), offline=True,
                 transport=tavily_transport(seen))
    assert seen == []   # offline: no Tavily call and no page fetched from a live host


def test_tavily_error_keeps_router_hits():
    seen, status = [], []
    router = FakeRouter([router_hit("kiwix_wikipedia", 0)])
    hits = search_pages("http://127.0.0.1:8888", "q", router=router, tavily_key="k", thin=(3, 5), status=status,
                        transport=tavily_transport(seen, status=500))
    assert [h["engine"] for h in hits] == ["kiwix_wikipedia"]
    row = status[-1]
    assert row["source"] == "tavily" and row["outcome"].startswith("error:") and row["hits"] == 0
