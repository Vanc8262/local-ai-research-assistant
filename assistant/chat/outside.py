"""The one door from the chat app to the internet: Google's free Gemini, and the question to GitHub what is public.

Everything else in the app is private. What goes out of here must be public in every way: the project, the chat and each
part of the request, and no key may be in it. That is looked up when a request is sent, not when it was asked
for, and whatever is missing or unknown counts as private. Nobody else gets the clients that can reach the internet.
"""
from __future__ import annotations

import asyncio
import logging
import os
import re
import time
from collections import defaultdict
from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from contextlib import aclosing
from dataclasses import dataclass, field
from types import MappingProxyType
from urllib.parse import quote

import httpx

from ..client import UNSENDABLE, AsyncChatClient, ChatResult, Delta, once_connected
from ..config import Tier
from ..gateway import PrivacyError, stream
from .secrets_scan import holds_key, secret_values
from .store import Store

KEY_ENV = "GEMINI_API_KEY"
GEMINI_HOST, GITHUB_HOST = "generativelanguage.googleapis.com", "api.github.com"
GEMINI_URL = f"https://{GEMINI_HOST}/v1beta/openai"
GITHUB_URL = f"https://{GITHUB_HOST}"
GEMINI_S = 300.0        # how long Google may be silent: with Think it says nothing until it has thought
GITHUB_S = 10.0         # for all of one question about a repo
PUBLIC_S = 300.0        # how long GitHub's answer is kept
NOT_PUBLIC_S = 60.0     # and when it is not surely public
BRANCH_CHARS = 250      # the longest name that git can keep is about this long
ROLES = ("system", "user", "assistant")
REPO_NAME = re.compile(r"(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}")      # nothing that could lead to another address

# httpx logs each address it asks for, and GitHub's holds the name of the repo.
for _name in ("httpx", "httpcore"):
    logging.getLogger(_name).setLevel(logging.WARNING)


@dataclass(frozen=True)
class CloudModel:
    id: str             # also the name Google knows it by
    label: str
    note: str
    context: int
    plain: dict         # what a request adds without Think
    think: dict         # and with it


CLOUD_MODELS = {model.id: model for model in (
    CloudModel("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite", "Quick. Free from Google, up to a limit.",
               1_000_000, {"reasoning_effort": "low"}, {"reasoning_effort": "high"}),
    CloudModel("gemini-helium", "Gemini Helium", "Free from Google, up to a limit.",
               1_000_000, {"reasoning_effort": "low"}, {"reasoning_effort": "high"}),
)}


@dataclass(frozen=True)
class Part:
    """A piece of a request and where it may go: only the mark "cloud" lets it leave."""
    role: str
    content: str = field(repr=False)
    mark: str

    def __post_init__(self) -> None:
        if self.role not in ROLES:
            raise ValueError("a part of a request needs a role that is known")      # not which: it could be a text


class Blocked(PrivacyError):
    """It may not leave the PC, and nothing was sent. The text is just the code: private_project, private_chat,
    held_back, changed, key_found or no_key."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class Outside:
    def __init__(self, store: Store, env: Mapping[str, str] = os.environ,
                 gemini_transport: httpx.AsyncBaseTransport | None = None,
                 github_transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.store = store
        self._secrets = secret_values(env)
        key = env.get(KEY_ENV, "").strip()
        # A key with a line break or another odd letter cannot be sent, and the error about it would quote it.
        usable = key.isascii() and key.isprintable() and " " not in key and key != ""
        self._gemini = AsyncChatClient(GEMINI_URL, key, GEMINI_S, gemini_transport) if usable else None
        # No sign-in, so GitHub answers what anybody may see. trust_env off: no proxy, and no password from .netrc.
        self._github = httpx.AsyncClient(base_url=GITHUB_URL, transport=github_transport,
                                         timeout=GITHUB_S, follow_redirects=False, trust_env=False,
                                         headers={"Accept": "application/vnd.github+json"})
        # repo -> until when it is kept, and its files
        self._trees: dict[tuple[str, str], tuple[float, Mapping[str, str] | None]] = {}
        self._asking: defaultdict[tuple[str, str], asyncio.Lock] = defaultdict(asyncio.Lock)

    async def close(self) -> None:
        if self._gemini:
            await self._gemini.close()
        await self._github.aclose()

    # -- Gemini --------------------------------------------------------------------

    def models(self) -> list[CloudModel]:
        return list(CLOUD_MODELS.values())

    @property
    def ready(self) -> bool:
        """Whether there is a key."""
        return self._gemini is not None

    def check(self, chat_id: str, parts: list[Part]) -> None:
        """Blocked unless all of this may go to Google now. To refuse a question early: stream() checks again."""
        self._check_open(chat_id, parts)
        self._check_keys(parts)

    def _check_open(self, chat_id: str, parts: Sequence[Part]) -> None:
        """What can change at any moment, and is quick to look up."""
        self._check_chat(chat_id)
        if not parts or any(part.mark != "cloud" for part in parts):
            raise Blocked("held_back")

    def _check_keys(self, parts: Sequence[Part]) -> None:
        """What cannot change, and takes a while for a long chat."""
        if any(holds_key(part.content, self._secrets) for part in parts):
            raise Blocked("key_found")
        if not self.ready:
            raise Blocked("no_key")

    async def stream(self, chat_id: str, model_id: str, messages: list[Part], think: bool, max_tokens: int,
                     result: ChatResult, message_id: str | None,
                     still: Callable[[], bool] | None = None) -> AsyncIterator[Delta]:
        """Gemini's reply as it arrives, like AsyncChatClient.stream. Blocked before anything is sent, KeyError for
        a model that is not offered. `still` says whether all that the messages were made from may still leave. It is
        asked after the scan for keys and once connected, so it must be quick. The caller ends the reply when the
        project or the chat becomes private meanwhile."""
        model = CLOUD_MODELS[model_id]
        call: str | None = None         # the row of the request, once it has started

        def log_call(*, outcome: str, **columns) -> None:
            self.store.log_call(message_id=message_id, call=call, outcome=_outcome(outcome, call), **columns)

        parts = tuple(messages)         # what is scanned is what is sent

        def check_again() -> None:
            self._check_open(chat_id, parts)
            if still and not still():
                raise Blocked("changed")

        def start() -> None:
            """Right before the first byte. What cannot be written down is not sent."""
            nonlocal call
            check_again()
            call = self.store.start_call(message_id=message_id, model=model.id, destination=GEMINI_HOST)

        try:
            self._check_open(chat_id, parts)
            await asyncio.to_thread(self._check_keys, parts)
            # No await from here to the start of the request, so nothing can change in between.
            check_again()
        except Blocked:
            log_call(model=model.id, destination=GEMINI_HOST, outcome="blocked")
            raise
        tier = Tier(name="gemini", kind="cloud", base_url=GEMINI_URL, model=model.id, api_key_env=KEY_ENV)
        try:
            async with aclosing(stream(self._gemini, tier,
                                       [{"role": part.role, "content": part.content} for part in parts],
                                       marks=[part.mark for part in parts], max_tokens=max_tokens,
                                       extra_body=model.think if think else model.plain, result=result,
                                       log_call=log_call,
                                       before_send=start)) as deltas:
                async for delta in deltas:
                    yield delta
        except Blocked:                 # while it was connecting
            raise
        except PrivacyError:            # the gateway's own check, which has logged it
            raise Blocked("held_back") from None

    def trouble(self, result: ChatResult, model_id: str) -> str:
        """What went wrong, for the page. Empty when nothing did."""
        error, label = result.error, CLOUD_MODELS[model_id].label
        if not error:
            return ""
        status = int(error.removeprefix("HTTP ")) if error.startswith("HTTP ") else None
        if status == 429 and result.limit == "day":
            return (f"The free limit of {label} for today is used up. It starts again at midnight Pacific time. "
                    "You can pick another model.")
        if status == 429 and result.limit == "minute":
            return f"{label} takes only a few questions a minute for free. Try again in a minute."
        if status == 429:
            return f"The free limit of {label} is reached for now. Try again later, or pick another model."
        if status == 400:
            return f"Google refused the request. The chat may be too long, or the key in {KEY_ENV} is wrong."
        if status in (401, 403):
            return f"Google refused the request. Check the key in {KEY_ENV}."
        if status == 404:
            return f"{label} is not offered by Google any more."
        if status and status >= 500:
            return f"{label} is busy. Try again later, or pick another model."
        if error == UNSENDABLE:
            return "The text holds a character that cannot be sent."
        if error in ("ConnectError", "ConnectTimeout"):
            return "Google could not be reached. Check the internet connection."
        return f"{label} did not finish its answer. Try again, or pick another model."

    # -- GitHub --------------------------------------------------------------------

    async def repo_tree(self, project_id: str, owner: str, name: str) -> Mapping[str, str] | None:
        """Path to blob sha of all files on the repo's default branch, or None when it is not surely public.
        Blocked for a private project: then GitHub is not even asked."""
        repo = owner.lower(), name.lower()
        async with self._asking[repo]:          # two that ask at once share one answer
            self._check_github(project_id)
            until, tree = self._trees.get(repo, (0.0, None))
            asked = time.monotonic()
            if asked < until:
                return tree
            tree = None
            if REPO_NAME.fullmatch(owner) and REPO_NAME.fullmatch(name):
                try:
                    async with asyncio.timeout(GITHUB_S):
                        tree = await self._ask_for_tree(project_id, f"/repos/{owner}/{name}")
                except TimeoutError:
                    pass
            self._trees[repo] = asked + (NOT_PUBLIC_S if tree is None else PUBLIC_S), tree
            return tree

    def kept_tree(self, owner: str, name: str) -> Mapping[str, str] | None:
        """What repo_tree() gave last, however long ago. GitHub is not asked."""
        return self._trees.get((owner.lower(), name.lower()), (0.0, None))[1]

    async def _ask_for_tree(self, project_id: str, address: str) -> Mapping[str, str] | None:
        about = await self._ask_github(project_id, address)
        if about.get("private") is not False or about.get("visibility") != "public":
            return None
        branch = about.get("default_branch")
        if not isinstance(branch, str) or not 0 < len(branch) <= BRANCH_CHARS or branch in (".", ".."):
            return None
        try:
            branch = quote(branch, safe="")
        except UnicodeEncodeError:
            return None
        found = await self._ask_github(project_id, f"{address}/git/trees/{branch}?recursive=1")
        rows = found.get("tree")
        if found.get("truncated") is not False or not isinstance(rows, list):
            return None
        try:
            tree = {row["path"]: row["sha"] for row in rows if row["type"] == "blob"}
        except (KeyError, TypeError):
            return None
        if not all(isinstance(text, str) for row in tree.items() for text in row):
            return None
        return MappingProxyType(tree)           # read-only: every project gets this same one

    async def _ask_github(self, project_id: str, address: str) -> dict:
        """GitHub's answer, or {} for anything but a plain yes. Each request is checked and logged by itself: the
        project can become private between two."""
        outcome, started, call = "stopped", time.perf_counter(), None

        def start() -> None:
            nonlocal call
            self._check_project(project_id)
            call = self.store.start_call(destination=GITHUB_HOST)

        try:
            self._check_project(project_id)
            try:
                answer = await self._github.get(address, extensions=once_connected(start))
                data = answer.json() if answer.status_code == 200 else None
            except (httpx.HTTPError, ValueError, RecursionError):
                data = None
            outcome = "ok" if isinstance(data, dict) else "error"
            return data if isinstance(data, dict) else {}
        except Blocked:
            outcome = "blocked"
            raise
        finally:
            self.store.log_call(destination=GITHUB_HOST, outcome=_outcome(outcome, call),
                                seconds=time.perf_counter() - started, call=call)

    def _check_github(self, project_id: str) -> None:
        try:
            self._check_project(project_id)
        except Blocked:
            self.store.log_call(destination=GITHUB_HOST, outcome="blocked")
            raise

    def _check_chat(self, chat_id: str) -> None:
        chat = self.store.chat_row(chat_id)
        self._check_project(chat["project_id"] if chat else None)
        if chat["privacy"] != "public":
            raise Blocked("private_chat")

    def _check_project(self, project_id: str | None) -> None:
        project = self.store.project(project_id) if project_id else None
        if project is None or project["privacy"] != "public":
            raise Blocked("private_project")


def _outcome(outcome: str, call: str | None) -> str:
    """What is logged for a request, where `call` is the row that was written right before its first byte. One that was
    stopped or failed without that row was still connecting, so nothing of it left the PC."""
    return "not_sent" if call is None and outcome in ("stopped", "error") else outcome
