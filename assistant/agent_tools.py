"""What the tool servers do, without the MCP wiring (see mcp_servers.py).

Three tools: the codex (private papers and books), the offline Kiwix copies and web search.
Each returns a list of hits, or one short sentence the model can read when the search could
not run. Error details are never passed on: they can hold the query or a key.
"""
from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import threading
from collections.abc import Callable, Mapping
from pathlib import Path
from types import SimpleNamespace

from . import codex
from .config import Settings, is_loopback
from .research import ldr_env
from .swapgen import EMBED_ID

TEXT_LIMIT = 1500   # characters of page text per hit: enough to answer from, small enough for a local model
PRIVACY_HEADER = "X-Assistant-Privacy"
CODEX_WORKER = Path(__file__).with_name("codex_worker.py")
CODEX_TIMEOUT_S = 60.0
QUERY_LIMIT = 2000
OFFLINE_DOWN = "search is not available: is Docker Desktop open?"
WEB_DOWN = "search is not available: is Docker Desktop open, and is this PC online?"
CODEX_DOWN = "codex search is not available: is llama-swap running (python -m assistant up)?"

Search = Callable[[str, list], list]   # research.page_searcher's result


def check_privacy_header(headers: Mapping[str, str]) -> None:
    """PermissionError unless the client says this session is public. Anything else is refused."""
    value = next((v for k, v in headers.items() if k.lower() == PRIVACY_HEADER.lower()), None)
    if value != "public":
        raise PermissionError(f"web search needs a public session (header {PRIVACY_HEADER}: public)")


def offline_docs(search: Search, query: str) -> list[dict] | str:
    """`search` must be page_searcher(settings, public=False, offline=True)."""
    return _pages(search, query, "offline docs", OFFLINE_DOWN)


def web_search(search: Search, query: str) -> list[dict] | str:
    """`search` must be page_searcher(settings, public=True, offline=False)."""
    return _pages(search, query, "web", WEB_DOWN)


def _pages(search: Search, query: str, name: str, down: str) -> list[dict] | str:
    query = query.strip()[:QUERY_LIMIT]
    if not query:
        return []
    status: list[dict] = []
    try:
        hits = search(query, status)
    except Exception as exc:   # the model gets a sentence, not a traceback
        print(f"{name} search failed: {type(exc).__name__}", file=sys.stderr)
        return down
    if not hits and status and all(str(row.get("outcome", "")).startswith("error") for row in status):
        return down
    return [{"title": hit["title"], "url": hit["url"], "text": hit["text"][:TEXT_LIMIT]} for hit in hits]


def codex_search(retriever, query: str) -> list[dict] | str:
    query = query.strip()[:QUERY_LIMIT]
    if not query:
        return []
    try:
        docs = retriever.invoke(query)
    except Exception as exc:
        print(f"codex search failed: {type(exc).__name__}", file=sys.stderr)
        return CODEX_DOWN
    return [{"title": d.metadata.get("title", ""), "page": d.metadata.get("page"), "text": d.page_content}
            for d in docs]


class _Stopped(Exception):
    """The worker ended without answering."""


class CodexWorker:
    """codex_worker.py as a long-lived child of LDR's Python: one JSON line per question and
    answer. It is started on the first search, and it ends by itself when its input closes,
    so it does not outlive a server that was killed."""

    def __init__(self, command: list[str], env: dict | None = None, timeout_s: float = CODEX_TIMEOUT_S) -> None:
        self.command, self.env, self.timeout_s = command, env, timeout_s
        self._child: subprocess.Popen | None = None
        self._replies: queue.Queue = queue.Queue()
        self._lock = threading.Lock()   # tool calls run in threads; the pipe takes one at a time

    def invoke(self, query: str) -> list:
        with self._lock:
            reply = self._ask_twice(json.dumps({"query": query}) + "\n")
        if "error" in reply:
            raise RuntimeError(reply["error"])
        return [SimpleNamespace(page_content=h["text"], metadata={"title": h["title"], "page": h["page"]})
                for h in reply["hits"]]

    def _ask_twice(self, line: str) -> dict:
        for _ in range(2):   # a child that died is started once more
            try:
                return self._ask(line)
            except _Stopped:
                self._stop()
        raise RuntimeError("the codex worker stopped twice")

    def _ask(self, line: str) -> dict:
        if self._child is None or self._child.poll() is not None:
            self._start()
        try:
            self._child.stdin.write(line)
            self._child.stdin.flush()
        except OSError:
            raise _Stopped from None
        try:
            answer = self._replies.get(timeout=self.timeout_s)
        except queue.Empty:
            self._stop(kill=True)   # a late answer must not be taken for the next question's
            raise TimeoutError(f"the codex worker did not answer in {self.timeout_s:g} s") from None
        if answer is None:
            raise _Stopped
        try:
            return json.loads(answer)
        except ValueError:
            self._stop(kill=True)
            raise RuntimeError("the codex worker answered with something that is not JSON") from None

    def _start(self) -> None:
        self._stop()
        child = subprocess.Popen(self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                 encoding="utf-8", errors="replace", env=self.env,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))   # Windows only
        replies: queue.Queue = queue.Queue()

        def read():   # in a thread, because a pipe read cannot time out on Windows
            with child.stdout:
                for answer in child.stdout:
                    replies.put(answer)
            replies.put(None)
        threading.Thread(target=read, daemon=True).start()
        self._child, self._replies = child, replies

    def close(self) -> None:
        self._stop()

    def _stop(self, kill: bool = False) -> None:
        child, self._child = self._child, None
        if child is None:
            return
        try:
            child.stdin.close()   # the worker's loop ends here
        except OSError:
            pass
        if kill:
            child.kill()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def codex_client(settings: Settings) -> CodexWorker:
    """The codex retriever for this PC's index, embedding through llama-swap's tools embedder."""
    command = [str(settings.research.ldr_python), str(CODEX_WORKER), str(codex.index_dir(settings)),
               codex.embed_url(settings), EMBED_ID, settings.research.embed_model, str(settings.research.codex_k)]
    env = {**ldr_env(settings, os.environ), "PYTHONIOENCODING": "utf-8"}   # LDR's venv gets no keys
    return CodexWorker(command, env=env)


def not_ready(name: str, settings: Settings) -> str:
    """Why the server `name` cannot start, in plain words; empty when it can."""
    if name == "codex":
        if not (codex.index_dir(settings) / "index.json").exists():
            return "the codex has no index yet; run: python -m assistant codex index"
        if not settings.research.ldr_python.exists():
            return f"LDR's Python was not found at {settings.research.ldr_python} (set [research] ldr_python)"
        # The tools embedder is nomic-embed-text: vectors from another model would not compare.
        if "nomic" not in str(codex.index_meta(settings).get("embed_model", "")):
            return ("the codex tool embeds with nomic-embed-text, but the index was built with another model; "
                    "set [research] embed_model to the nomic model and run: python -m assistant codex index")
        try:
            codex.embed_url(settings)
        except (ValueError, KeyError) as exc:
            return str(exc)
        return ""
    if name == "offline-docs":
        if not (settings.search.kiwix_books and settings.research.web_pages):
            return ("offline search needs kiwix_books in [search] and web_pages > 0 in [research] "
                    '(see README, "Offline copies")')
        if not is_loopback(settings.search.kiwix_url):
            return f"offline search stays on this PC, so kiwix_url cannot be {settings.search.kiwix_url}"
        return ""
    return "" if settings.research.web_pages else "web search needs web_pages > 0 in [research]"
