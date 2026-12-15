import httpx
import pytest

from assistant.config import load_settings
from assistant.sources import Router, abstract, keywords, merge, pick_live, query_kinds
from assistant.web_pages import search_pages

ARXIV = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><id>http://arxiv.org/abs/2305.14314v1</id><title>QLoRA: Efficient Finetuning
  of Quantized LLMs</title><summary>We present QLoRA ... 4-bit NormalFloat (NF4) ... paged optimizers.</summary></entry>
</feed>"""

KIWIX = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <item><title>QLoRA</title><link>/content/wikipedia_en_all_nopic_2026-06/A/QLoRA</link>
  <description>QLoRA uses &lt;b&gt;4-bit&lt;/b&gt; quantization</description></item>
  <item><title>LoRA</title><link>/content/wikipedia_en_all_nopic_2026-06/A/LoRA</link>
  <description>Low-rank adaptation</description></item>
</channel></rss>"""

KIWIX_DOCS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <item><title>QLoRA docs</title><link>/content/devdocs_en_python_2026-10/A/qlora</link>
  <description>QLoRA reference</description></item>
</channel></rss>"""


@pytest.fixture(autouse=True)
def _no_real_sleeps(monkeypatch):
    """Any 429 in these tests takes the retry path; never wait for real."""
    monkeypatch.setattr("assistant.sources.time.sleep", lambda s: None)


def upstream(seen: list):
    def handler(request):
        seen.append(request.url.host)
        host = request.url.host
        if request.url.path == "/catalog/v2/entries":
            return httpx.Response(200, text='<feed><entry><link type="text/html" href="/content/wikipedia_en_all_nopic_2026-01"/></entry>'
                                            '<entry><link type="text/html" href="/content/wikipedia_en_all_nopic_2026-06"/></entry>'
                                            '<entry><link type="text/html" href="/content/devdocs_en_python_2026-10"/></entry></feed>')
        if host == "127.0.0.1" and request.url.path == "/search" and request.url.port == 8090:
            books = request.url.params.get_list("books.name")
            assert books in (["wikipedia_en_all_nopic_2026-06"], ["devdocs_en_python_2026-10"])
            if books[0].startswith("devdocs"):
                return httpx.Response(200, text=KIWIX_DOCS)
            return httpx.Response(200, text=KIWIX)
        if host == "127.0.0.1" and request.url.port == 8090:
            return httpx.Response(200, text="<html><p>QLoRA backpropagates through a frozen 4-bit model "
                                             "into low rank adapters, with paged optimizers.</p></html>",
                                  headers={"content-type": "text/html"})
        if host == "export.arxiv.org":
            return httpx.Response(200, text=ARXIV)
        if host == "api.openalex.org":
            return httpx.Response(200, json={"results": [{
                "title": "QLoRA", "doi": "https://doi.org/10.1/qlora",
                "abstract_inverted_index": {"QLoRA": [0], "uses": [1], "NF4": [2]}}]})
        if host == "api.stackexchange.com":
            return httpx.Response(200, json={"items": [{"title": "How does QLoRA work?", "link": "https://stackoverflow.com/q/1",
                                                        "body": "<p>QLoRA quantizes the base model</p>"}]})
        if host == "huggingface.co":
            return httpx.Response(200, json=[{"paper": {"id": "2305.14314", "title": "QLoRA", "summary": "s"}}])
        if host == "127.0.0.1" and request.url.port == 8888:
            return httpx.Response(200, json={"results": [{"title": "QLoRA notes", "url": "https://s.example/x", "content": "c"}]})
        return httpx.Response(404)
    return httpx.MockTransport(handler)


def router(tmp_path, **kw):
    return Router(kiwix_url="http://127.0.0.1:8090", kiwix_books=["wikipedia_en_all_nopic", "not_downloaded", "devdocs_en_python"],
                  searxng_url="http://127.0.0.1:8888", cache_dir=tmp_path / "cache", **kw)


def test_query_kinds():
    assert query_kinds("How does Python decide which parent class to search first when a method is called?") == set()
    assert query_kinds("What did the 'Lost in the Middle' study find about long contexts?") == {"paper"}
    assert query_kinds("What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?") == {"paper"}
    assert query_kinds("How does Python's MRO differ from Java's approach?") == set()
    assert query_kinds("What's the difference between a mutex and a semaphore, and why isn't one enough?") == set()
    assert query_kinds("How does Ollama package and serve models on a laptop?") == {"tool"}
    assert query_kinds("What are the main new features in the latest stable Python release?") == {"tool", "news"}


def test_pick_live_by_kind():
    assert pick_live("How does Python decide which parent class to search first?") == ["stackexchange"]
    assert pick_live("What did the 'Lost in the Middle' study find about long contexts?") == [
        "stackexchange", "openalex"]
    assert pick_live("What does the QLoRA paper say about NF4?") == ["stackexchange", "openalex", "hf_papers"]
    assert pick_live("What do the GGUF types in llama.cpp mean?") == ["stackexchange", "github"]
    assert pick_live("What are the main new features in the latest stable Python release?") == [
        "stackexchange", "github", "hackernews"]
    assert pick_live("QLoRA library for fine-tuning, with a paper") == ["stackexchange", "openalex", "github"]
    both = pick_live("QLoRA library for fine-tuning")
    assert "arxiv" not in both and sum(n in both for n in ("openalex", "hf_papers", "arxiv")) <= 1
    assert pick_live("QLoRA paper", allowed=["openalex"]) == ["openalex"]
    assert pick_live("QLoRA paper", allowed=["arxiv", "stackexchange"]) == ["stackexchange", "arxiv"]


def test_merge_takes_rank_one_from_every_source_first_and_caps_each():
    a = [{"url": f"a{i}"} for i in range(5)]
    b = [{"url": f"b{i}"} for i in range(5)]
    c = [{"url": "a0"}, {"url": "c1"}]
    assert [h["url"] for h in merge([("x", a), ("y", b), ("z", c)], 5, {})] == ["a0", "b0", "a1", "b1", "c1"]
    assert abstract({"b": [1], "a": [0], "c": [2, 3]}) == "a b c c"


def test_merge_caps_and_explainers_first():
    caps = {"kiwix_wikipedia": 3, "openalex": 1, "github": 1, "searxng": 3}
    lists = [(name, [{"url": f"{name}{i}", "source": name} for i in range(5)])
             for name in ("openalex", "github", "kiwix_wikipedia", "searxng")]
    out = merge(lists, 8, caps)
    counts = {n: sum(h["source"] == n for h in out) for n, _ in lists}
    assert counts == {"openalex": 1, "github": 1, "kiwix_wikipedia": 3, "searxng": 3}
    assert [h["source"] for h in out][:4] == ["kiwix_wikipedia", "searxng", "openalex", "github"]
    unexplained = merge(lists, 8, caps, explainer_first=False)
    assert [h["source"] for h in unexplained][:2] == ["openalex", "github"]


def test_router_asks_wikipedia_separately(tmp_path):
    asked = []

    def handler(request):
        if request.url.path == "/search" and request.url.port == 8090:
            asked.append(request.url.params.get_list("books.name"))
        return upstream([]).handler(request)
    hits, status = router(tmp_path).search("What is QLoRA?", 8, offline=True, transport=httpx.MockTransport(handler))
    assert sorted(asked) == [["devdocs_en_python_2026-10"], ["wikipedia_en_all_nopic_2026-06"]]
    assert {h["source"] for h in hits} == {"kiwix_wikipedia", "kiwix"}
    assert {s["source"] for s in status} == {"kiwix_wikipedia", "kiwix"}


def test_no_wikipedia_book_skips_that_search_quietly(tmp_path):
    r = Router(kiwix_url="http://127.0.0.1:8090", kiwix_books=["devdocs_en_python"], cache_dir=tmp_path / "c")
    hits, status = r.search("What is QLoRA?", 8, offline=True, transport=upstream([]))
    assert [s["source"] for s in status] == ["kiwix"] and all(s["outcome"] in ("ok", "empty") for s in status)


def test_searxng_gets_keywords(tmp_path):
    seen = {}

    def handler(request):
        if request.url.port == 8888:
            seen["q"] = request.url.params["q"]
        return upstream([]).handler(request)
    query = "How does QLoRA reduce memory when fine-tuning large language models?"
    router(tmp_path).search(query, 6, transport=httpx.MockTransport(handler))
    assert seen["q"] == " ".join(keywords(query, 5))


def test_router_survives_kiwix_down(tmp_path):
    def handler(request):
        if request.url.port == 8090:
            return httpx.Response(500, text="down")
        return upstream([]).handler(request)
    hits, status = router(tmp_path).search("How does QLoRA reduce memory?", 6, transport=httpx.MockTransport(handler))
    rows = {s["source"]: s["outcome"] for s in status}
    assert rows["kiwix"].startswith("error: ")
    assert hits and all(h["source"] in ("searxng", "stackexchange", "openalex") for h in hits)


def test_hits_carry_their_source_and_caps_reach_the_router(tmp_path):
    hits, _ = router(tmp_path, caps={"kiwix_wikipedia": 1}).search("What is QLoRA?", 8, offline=True,
                                                                   transport=upstream([]))
    assert [h["source"] for h in hits].count("kiwix_wikipedia") == 1


def test_router_merges_layers_caches_and_offline_stays_on_the_pc(tmp_path):
    seen = []
    query = "How does QLoRA reduce memory when fine-tuning large language models?"
    hits, status = router(tmp_path).search(query, 6, transport=upstream(seen))
    assert [h["engine"] for h in hits][:3] == ["kiwix:wikipedia_en_all_nopic_2026-06", "kiwix:devdocs_en_python_2026-10", "stackexchange"]
    assert {h["layer"] for h in hits} == {"offline", "live", "bonus"}
    assert hits[0]["url"] == "http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/A/QLoRA"
    assert hits[0]["content"] == "QLoRA uses 4-bit quantization"
    assert {s["source"]: s["outcome"] for s in status}["kiwix_wikipedia"] == "ok"

    seen.clear()   # the same query again comes from the cache
    _, status = router(tmp_path).search(query, 6, transport=upstream(seen))
    assert {s["outcome"] for s in status} == {"cached"} and seen == ["127.0.0.1"]   # only the book list

    seen.clear()
    hits = search_pages("http://127.0.0.1:8888", "QLoRA paged optimizers", k=4, transport=upstream(seen),
                        tavily_key="tvly-never", router=router(tmp_path / "fresh"), offline=True)
    assert set(seen) == {"127.0.0.1"} and {h["layer"] for h in hits} == {"offline"}
    assert "paged optimizers" in hits[0]["text"]   # the article itself, fetched from kiwix-serve


def test_a_failing_source_is_reported_not_raised_and_tavily_is_last(tmp_path):
    def handler(request):
        if request.url.host == "api.tavily.com":
            return httpx.Response(200, json={"results": [{"title": "T", "url": "https://t.example", "content": "x"}]})
        if request.url.host == "t.example":
            return httpx.Response(404)
        return httpx.Response(429, text="slow down")
    status = []
    hits = search_pages("http://127.0.0.1:8888", "QLoRA paper", k=3, transport=httpx.MockTransport(handler),
                        tavily_key="tvly-k", router=router(tmp_path), status=status)
    assert [h["engine"] for h in hits] == ["tavily"] and hits[0]["layer"] == "cloud"
    assert all(s["outcome"].startswith("error: HTTPStatusError") for s in status if s["source"] != "tavily")
    assert status[-1] == {"source": "tavily", "outcome": "ok", "hits": 1, "reason": "thin"}
    assert not (tmp_path / "cache").exists() or not any((tmp_path / "cache").iterdir())   # errors are not cached


def test_search_settings_load_and_reject_unknown_sources(tmp_path):
    base = (tmp_path / "a.toml")
    base.write_text('[tiers.local]\nkind = "local"\nbase_url = "http://127.0.0.1:1234/v1"\nmodel = "m"\n'
                    '[search]\nkiwix_books = ["devdocs_en_python_2026-10"]\nlive = ["arxiv"]\n', encoding="utf-8")
    settings = load_settings(base)
    assert settings.search.kiwix_books == ["devdocs_en_python_2026-10"] and settings.search.live == ["arxiv"]
    base.write_text(base.read_text(encoding="utf-8").replace('["arxiv"]', '["tavily"]'), encoding="utf-8")
    try:
        load_settings(base)
    except ValueError as exc:
        assert "tavily" in str(exc)
    else:
        raise AssertionError("tavily is not a free public source")


def test_keywords_put_names_first_and_drop_question_words():
    from assistant.sources import keywords
    assert keywords("What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp?", 6) == [
        "GGUF", "Q4_K_M", "Q5_K_M", "Q8_0", "llama.cpp", "quantization"]
    assert keywords("How does Self-RAG differ from standard retrieval-augmented generation?", 3) == [
        "Self-RAG", "retrieval-augmented", "generation"]
    assert keywords("How does QLoRA reduce memory use compared with LoRA?", 2) == ["QLoRA", "LoRA"]


def test_kiwix_drops_words_until_it_finds_pages():
    from assistant.sources import kiwix
    patterns = []

    def handler(request):
        patterns.append(request.url.params["pattern"])
        if request.url.params["pattern"] == "GGUF":
            return httpx.Response(200, text=KIWIX)
        return httpx.Response(200, text="<rss><channel></channel></rss>")
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        hits = kiwix(client, "http://127.0.0.1:8090", ["wikipedia_en_all_nopic_2026-06"],
                     "What do the GGUF quantization types Q4_K_M mean?", 3)
    assert patterns == ["GGUF Q4_K_M quantization", "GGUF Q4_K_M", "GGUF"] and len(hits) == 2


def test_on_topic_drops_pages_without_the_question_names():
    from assistant.sources import on_topic
    hits = [{"title": "Somali architecture", "content": "pillars and arches"},
            {"title": "AWS Well-Architected", "content": "six pillars"},
            {"title": "Retrieval-augmented generation", "content": "RAG combines retrieval"}]
    q = "What are the pillars of the AWS Well-Architected Framework?"
    assert [h["title"] for h in on_topic(q, hits)] == ["AWS Well-Architected"]
    rag = on_topic("How does Self-RAG differ from standard retrieval-augmented generation?", hits)
    assert [h["title"] for h in rag] == ["Retrieval-augmented generation"]
    # no names in the query: nothing is dropped
    assert on_topic("What are the main new features in the latest stable Python release?", hits) == hits


def test_github_drops_words_until_it_finds_repos():
    import httpx
    from assistant.sources import github
    asked = []

    def handler(request):
        q = request.url.params["q"]
        asked.append(q)
        items = [{"full_name": "a/AWS-Well-Architected", "html_url": "https://github.com/a/b", "description": ""}] \
            if len(q.split()) <= 3 else []
        return httpx.Response(200, json={"items": items})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        hits = github(client, "What are the pillars of the AWS Well-Architected Framework and what does each one cover?", 5)
    assert len(asked) == 2 and len(asked[0].split()) == 4 and hits[0]["url"] == "https://github.com/a/b"


def _rate_limited_then(responses):
    """A handler that answers each request from `responses` in turn (the last one repeats)."""
    calls = []

    def handler(request):
        calls.append(request.url.host)
        return responses[min(len(calls), len(responses)) - 1]
    return handler, calls


def test_openalex_retries_once_on_429(monkeypatch):
    from assistant.sources import openalex
    slept = []
    monkeypatch.setattr("assistant.sources.time.sleep", slept.append)
    body = {"results": [{"title": "QLoRA", "doi": "https://doi.org/10.1/qlora",
                         "abstract_inverted_index": {"QLoRA": [0]}}]}
    handler, calls = _rate_limited_then([httpx.Response(429, headers={"Retry-After": "1"}),
                                         httpx.Response(200, json=body)])
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        hits = openalex(client, "QLoRA paper", 3)
    assert [h["title"] for h in hits] == ["QLoRA"] and len(calls) == 2
    assert 1.0 in slept


def test_arxiv_retries_once_on_429_with_default_wait(monkeypatch):
    from assistant.sources import arxiv
    slept = []
    monkeypatch.setattr("assistant.sources.time.sleep", slept.append)
    handler, calls = _rate_limited_then([httpx.Response(429), httpx.Response(200, text=ARXIV)])
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        hits = arxiv(client, "QLoRA paper", 2)
    assert [h["title"] for h in hits] == ["QLoRA: Efficient Finetuning of Quantized LLMs"] and len(calls) == 2
    assert 3.0 in slept


def test_second_429_is_an_error_and_other_sources_still_answer(tmp_path, monkeypatch):
    monkeypatch.setattr("assistant.sources.time.sleep", lambda s: None)
    base = upstream([])

    def handler(request):
        if request.url.host == "api.openalex.org":
            return httpx.Response(429, headers={"Retry-After": "1"})
        return base.handler(request)
    hits, status = router(tmp_path).search("What did the 'Lost in the Middle' study find about long contexts?", 8,
                                            transport=httpx.MockTransport(handler))
    rows = {s["source"]: s["outcome"] for s in status}
    assert rows["openalex"].startswith("error: ")
    assert rows["stackexchange"] in ("ok", "cached")
    assert any(h["source"] == "stackexchange" for h in hits)
