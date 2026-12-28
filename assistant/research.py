"""Cited research reports: Local Deep Research driven through the gateway.

`run_research` starts the gateway proxy on a free port, then runs LDR in its own
venv (see ldr_runner.py) with LDR's model provider pointed at that proxy. Every
model call LDR makes is therefore a logged, privacy-checked gateway step. The
report, its sources and LDR's raw result are saved under runs/<run_id>/.

Privacy follows the rest of the assistant: a run is private unless public=True.
A private run may use only local tiers and the local SearXNG. Tavily is a cloud
service that sees the query, so it needs a public run, like a cloud model tier.
The codex (search "codex") is the opposite: its pages are private, so a codex
run is always private, whatever --public says.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
import threading
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from . import codex
from .config import Settings
from .gateway import Gateway, PrivacyError, TierNotReady
from .proxy import Proxy, make_server
from .runlog import RunLog
from .sources import keywords
from .web_pages import TAVILY_FALLBACK_K

# For local writers: most claims the repair step removed were uncited or inferred
# (results/stage2_eval_2026-11-12.md). LDR puts this at the top of its answer prompts.
_CITE_RULES = ("End every sentence with the number of the source that states it, like [1]. "
               "Write only what a source states in its own words; do not add background knowledge, "
               "comparisons or conclusions that no source states. ")
WRITER_RULES = (_CITE_RULES + "Do not comment on the sources or on "
                "what they leave out. If the sources do not cover part of the question, leave that part out.")
# With [research] gaps_section: what is missing goes in a last section, which verify counts apart.
WRITER_RULES_GAPS = (_CITE_RULES + "Do not comment on the sources in the body of the report. If the sources "
                     "do not cover part of the question, leave that part out of the body and list it at the very "
                     "end under the heading \"## Not found in the sources\", one full sentence per line, each "
                     "starting with \"The sources do not say\" and with no source number. Put nothing else in "
                     "that section, and leave it out when nothing is missing.")
RUNNER = Path(__file__).with_name("ldr_runner.py")
SEARCH_TOOLS = ("searxng", "offline", "tavily", "codex")   # offline: Kiwix copies only, nothing leaves the PC
CLOUD_SEARCH = {"tavily": "TAVILY_API_KEY"}
# Keys the assistant reads, which LDR (third-party code) never needs: its model calls go
# through the gateway proxy, and a public run hands it the Tavily key in the job itself.
KNOWN_SECRETS = ("TAVILY_API_KEY", "HF_TOKEN", "GITHUB_TOKEN", "OPENALEX_API_KEY", "STACKEXCHANGE_KEY",
                 "GEMINI_API_KEY", "BENCH_API_KEY", "OPENWEBUI_API_KEY")
SECRET_SUFFIXES = ("_KEY", "_TOKEN", "_SECRET", "_PASSWORD")


def tier_key_names(settings: Settings) -> set[str]:
    """The variables the tiers read their keys from, which can have any name."""
    return {t.api_key_env for t in settings.tiers.values() if t.api_key_env}


def is_secret(name: str, key_names: Iterable[str]) -> bool:
    """Whether an environment variable holds a key or token, by its name."""
    name = name.upper()
    return name in KNOWN_SECRETS or name in {n.upper() for n in key_names} or name.endswith(SECRET_SUFFIXES)


def ldr_env(settings: Settings, environ=None) -> dict:
    """The environment for the LDR subprocess: this one, minus every key and token. Names
    LDR itself reads (LDR_*) stay."""
    environ = os.environ if environ is None else environ
    key_names = tier_key_names(settings)
    return {name: value for name, value in environ.items()
            if name.startswith("LDR_") or not is_secret(name, key_names)}


@dataclass
class ResearchResult:
    run_dir: Path
    summary: str = ""
    sources: list[dict] = field(default_factory=list)
    elapsed_s: float | None = None
    error: str | None = None
    tavily_sources: int = 0   # sources the Tavily fallback supplied (see web_pages.py)
    layer_sources: dict = field(default_factory=dict)   # sources per search layer: offline, live, bonus, cloud

    @property
    def report_path(self) -> Path:
        return self.run_dir / "report.md"


def build_overrides(settings: Settings, *, tier: str, search: str, proxy_url: str, private: bool,
                    tavily_key: str = "") -> dict:
    """LDR settings for one run. LDR's model provider is the gateway proxy, never a model server."""
    research = settings.research
    overrides = {
        "llm.provider": "openai_endpoint",
        "llm.openai_endpoint.url": proxy_url,
        "llm.openai_endpoint.api_key": "via-gateway",   # the proxy holds the real keys
        "llm.model": tier,
        "llm.local_context_window_size": research.context_window,
        "llm.max_tokens": settings.tier(tier).for_step("research")[1],   # LDR's value wins over the step cap in the proxy
        "llm.temperature": settings.tier(tier).temperature,
        "llm.require_local_endpoint": private,
        "search.tool": search,
        "search.engine.web.searxng.default_params.instance_url": settings.searxng_url,
        "search.iterations": research.iterations,
        # LDR's retriever engine keeps only docs[:search.max_results]. A first search can return the router's
        # web_pages hits, up to TAVILY_FALLBACK_K from Tavily and the seed search's hits; none may be cut.
        "search.max_results": 2 * (research.web_pages + TAVILY_FALLBACK_K),
        "web.host": "127.0.0.1",   # LDR's default, 0.0.0.0, would expose its UI to the LAN
    }
    if settings.tier(tier).kind == "local":
        overrides["general.output_instructions"] = WRITER_RULES_GAPS if research.gaps_section else WRITER_RULES
    if search == "tavily":
        overrides["search.engine.web.tavily.api_key"] = tavily_key
    return overrides


def run_research(settings: Settings, query: str, log: RunLog, *, tier: str | None = None,
                 search: str = "searxng", public: bool = False, mode: str = "quick",
                 runner: list[str] | None = None, transport=None,
                 public_search: bool = False, snapshot=None) -> ResearchResult:
    """public_search: the question itself is public, so a search query may leave this PC
    (the Tavily fallback) even though the prompt, and so the model tier, stays private.
    snapshot: a snapshot.SearchSnapshot that records or replays the page searches."""
    tier = tier or settings.default_tier
    run_dir = Path(settings.runs_dir) / log.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    base = {"query": query, "tier": tier, "search": search, "mode": mode, "private": not public}

    if search not in SEARCH_TOOLS:
        raise ValueError(f"search must be one of {SEARCH_TOOLS}, not {search!r}")
    if search == "codex" and public:
        log.step("research", **base, outcome="blocked", error="the codex is private")
        raise PrivacyError("the codex holds private documents, so codex research runs without --public")
    if not public and (settings.tier(tier).kind != "local" or search in CLOUD_SEARCH):
        log.step("research", **base, outcome="blocked", error="private research stays on this PC")
        raise PrivacyError(f"tier {tier!r} with search {search!r} leaves this PC; add --public "
                           "if the question holds nothing private")
    key_env = CLOUD_SEARCH.get(search, "")
    secret = os.environ.get(key_env, "") if key_env else ""
    if key_env and not secret:
        log.step("research", **base, outcome="not_ready", error=f"{key_env} is not set")
        raise TierNotReady(f"search {search!r} needs the {key_env} environment variable")
    codex_job = None
    if search == "codex":
        if not (codex.index_dir(settings) / "index.json").exists():
            log.step("research", **base, outcome="not_ready", error="no codex index")
            raise TierNotReady("the codex has no index yet; run: python -m assistant codex index")
        codex_job = {"index_dir": str(codex.index_dir(settings)), "embed_url": codex.embed_url(settings),
                     "embed_model": settings.research.embed_model, "k": settings.research.codex_k,
                     "min_sources": settings.research.codex_min_sources}

    if search == "offline" and not (settings.search.kiwix_books and settings.research.web_pages):
        log.step("research", **base, outcome="not_ready", error="no offline copies configured")
        raise TierNotReady("offline search needs kiwix_books in [search] and web_pages > 0 in [research] "
                           "(see README, \"Offline copies\")")
    page_search = None
    if search in ("searxng", "offline") and settings.research.web_pages:
        offline = search == "offline"
        may_leave = public or public_search   # only a public question may reach Tavily
        secret = secret or tavily_fallback_key(settings, public=may_leave, offline=offline)
        live_search = page_searcher(settings, public=may_leave, offline=offline, transport=transport)

        def one_search(text: str) -> list[dict]:
            started, status = time.perf_counter(), []
            if snapshot is None:
                results = live_search(text, status)
            else:   # record: search and save; replay: answer from the saved searches, no network
                results = snapshot.wrap(lambda t: live_search(t, status))(text)
                status.append({"source": f"snapshot-{snapshot.mode}", "hits": len(results), **snapshot.counts})
            if any(r["engine"] == "tavily" for r in results) and not any(s.get("source") == "tavily" for s in status):
                status.append({"source": "tavily", "outcome": "ok", "reason": "thin",
                               "hits": sum(r["engine"] == "tavily" for r in results)})   # replayed
            engines = sorted({r["engine"] for r in results})
            layers = {layer: sum(r.get("layer") == layer for r in results)
                      for layer in ("offline", "live", "bonus", "cloud") if any(r.get("layer") == layer for r in results)}
            log.step("search", tier=",".join(engines) or "none",
                     tier_kind="cloud" if "tavily" in engines else "local", query=text,
                     outcome="ok" if results else "empty", hits=len(results), layers=layers, sources=status,
                     total_s=round(time.perf_counter() - started, 3))
            return results

        seeded, seed_lock = [], threading.Lock()

        def page_search(text: str) -> list[dict]:
            """The search, and on the run's first call also one of the question's keywords: LDR's
            own queries are often questions that the router's sources answer thinly."""
            results = one_search(text)
            with seed_lock:
                first = not seeded
                seeded.append(True)
            seed = " ".join(keywords(query, 6))
            if first and seed:   # logged as its own search step, through the same (snapshot-wrapped) function
                have = {r["url"] for r in results}
                results = results + [r for r in one_search(seed) if r["url"] not in have]
            return results

    gateway = Gateway(settings, log, transport=transport)
    server = make_server(Proxy(settings, gateway, private=not public, search=page_search), port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host, port = server.server_address[:2]
    proxy_url = f"http://{host}:{port}/v1"
    out = run_dir / "result.json"
    job = {"query": query, "mode": mode, "out": str(out),
           "overrides": build_overrides(settings, tier=tier, search=search, proxy_url=proxy_url,
                                        private=not public, tavily_key=secret)}
    if codex_job:
        job["codex"] = codex_job
    if page_search:   # see web_pages.py: page passages instead of SearXNG's 160-character snippets
        job["pages"] = {"search_url": f"{proxy_url}/search", "min_sources": settings.research.web_min_sources}
        job["overrides"]["search.tool"] = "pages"
    env = {**ldr_env(settings), "PYTHONIOENCODING": "utf-8",
           # LDR refuses loopback URLs unless allowed; allow exactly our SearXNG and proxy.
           "LDR_SEARCH_PRIVATE_ENGINE_URL_ALLOWLIST": f"{settings.searxng_url},{proxy_url}"}
    command = runner or [str(settings.research.ldr_python), str(RUNNER)]
    result = ResearchResult(run_dir=run_dir)
    try:
        proc = subprocess.run(command, input=json.dumps(job), text=True, encoding="utf-8",
                              capture_output=True, env=env, timeout=settings.research.timeout_s)
        if out.exists():
            _scrub(out, secret)
            record = json.loads(out.read_text(encoding="utf-8"))
            result.error, result.elapsed_s = record.get("error"), record.get("elapsed_s")
            raw = record.get("result") or {}
            result.summary = raw.get("summary") or raw.get("content") or ""
            result.sources = raw.get("sources") or raw.get("all_links_of_system") or []
            result.summary, result.sources = merge_duplicate_sources(result.summary, result.sources)
        else:
            result.error = f"LDR exited {proc.returncode}: {_scrubbed(proc.stderr, secret)[-1500:]}"
    except FileNotFoundError:
        result.error = f"LDR's Python was not found at {command[0]} (set [research] ldr_python)"
    except subprocess.TimeoutExpired:
        result.error = f"LDR took longer than {settings.research.timeout_s} s"
    finally:
        server.shutdown()
        server.server_close()
        gateway.close()

    if result.summary:
        result.report_path.write_text(report_markdown(query, result), encoding="utf-8")
    (run_dir / "sources.json").write_text(json.dumps(result.sources, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    fallback = sum((s.get("metadata") or {}).get("engine") == "tavily" for s in result.sources)
    result.tavily_sources = fallback
    for source in result.sources:
        layer = (source.get("metadata") or {}).get("layer")
        if layer:
            result.layer_sources[layer] = result.layer_sources.get(layer, 0) + 1
    log.step("research", **base, outcome="error" if result.error or not result.summary else "ok",
             elapsed_s=result.elapsed_s, n_sources=len(result.sources), tavily_fallback_sources=fallback,
             layer_sources=result.layer_sources, report_chars=len(result.summary),
             error=result.error, report=str(result.report_path) if result.summary else None)
    return result


def tavily_fallback_key(settings: Settings, *, public: bool, offline: bool) -> str:
    """The key a page search may use to top up a thin search with Tavily. A private or offline
    search never gets it."""
    if not public or offline or not settings.research.tavily_fallback:
        return ""
    return os.environ.get(CLOUD_SEARCH["tavily"], "")


def page_searcher(settings: Settings, *, public: bool, offline: bool,
                  transport=None) -> Callable[[str, list], list[dict]]:
    """search(text, status) -> [{title, url, text, engine, layer}], as daily research searches:
    the router with its caps, page passages and the Tavily top-up of a thin public search.
    Research and the tool servers both search through here. `status` collects one row per
    source asked."""
    key = tavily_fallback_key(settings, public=public, offline=offline)
    router = make_router(settings, offline=offline) if settings.search.router or offline else None

    def live_search(text: str, status: list) -> list[dict]:
        from .web_pages import search_pages   # see web_pages.py for why this runs here, not in LDR
        return search_pages(settings.searxng_url, text, settings.research.web_pages,
                            transport=transport, tavily_key=key, router=router,
                            offline=offline, status=status,
                            thin=(settings.search.thin_explainers, settings.search.thin_total))
    return live_search


def make_router(settings: Settings, *, offline: bool = False):
    """The search router from [search] in assistant.toml (see sources.py)."""
    from .sources import Router
    cfg = settings.search
    return Router(kiwix_url=cfg.kiwix_url, kiwix_books=list(cfg.kiwix_books),
                  live=[] if offline else list(cfg.live),
                  searxng_url="" if offline or not cfg.searxng_bonus else settings.searxng_url,
                  cache_dir=Path(settings.runs_dir) / "search-cache", cache_days=cfg.cache_days,
                  per_source=cfg.per_source, caps=dict(cfg.caps))


CITATION_GROUP_RE = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


def merge_duplicate_sources(summary: str, sources: list[dict]) -> tuple[str, list[dict]]:
    """LDR lists a passage once per search that returned it, so one codex chunk can be
    [1], [2] and [3]. Keep the first of each (link, text) and point the citations at it,
    so the same evidence is neither shown nor verified more than once."""
    canonical, kept, first = {}, [], {}
    for number, source in enumerate(sources, start=1):
        index = str(source.get("index") or number)
        text = source.get("full_content") or source.get("snippet") or ""
        key = (source.get("link") or source.get("url") or "", hashlib.sha256(text.encode()).hexdigest())
        if key in first:
            canonical[index] = first[key]
        else:
            first[key] = canonical[index] = index
            kept.append(source)
    if len(kept) == len(sources):
        return summary, sources

    def regroup(match):
        numbers = [canonical.get(n.strip(), n.strip()) for n in match.group(1).split(",")]
        return "[" + ", ".join(dict.fromkeys(numbers)) + "]"
    summary = CITATION_GROUP_RE.sub(regroup, summary)
    # "[1], [1], [1]" -> "[1]"
    summary = re.sub(r"(\[(\d+)\])(?:\s*,?\s*\[\2\])+", r"\1", summary)
    return summary, kept


def report_markdown(query: str, result: ResearchResult) -> str:
    lines = [f"# {query}", "", result.summary.strip(), "", "## Sources", ""]
    for number, source in enumerate(result.sources, start=1):
        index = source.get("index") or number
        title = source.get("title") or source.get("link") or "untitled"
        lines.append(f"[{index}] {title}  \n    {source.get('link') or source.get('url') or ''}")
    return "\n".join(lines) + "\n"


def _scrubbed(text: str, secret: str) -> str:
    return text.replace(secret, "***") if secret else text


def _scrub(path: Path, secret: str) -> None:
    """Keys are passed to LDR in memory; make sure none is echoed into a saved file."""
    if secret:
        text = path.read_text(encoding="utf-8")
        if secret in text:
            path.write_text(text.replace(secret, "***"), encoding="utf-8")

