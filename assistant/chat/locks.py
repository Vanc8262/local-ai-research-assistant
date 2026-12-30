"""Who may talk to the chat app: this PC's own page, in a browser that signed in with a one-time link.

A web page open in the same browser can send requests to 127.0.0.1 too, so the address alone proves nothing.
Nor does the cookie: browsers do not separate cookies by port, so every other web server on 127.0.0.1 gets it.
The API therefore also asks for the page key, which the page keeps in storage that belongs to its own port.
Lock stands around every route: a new one is closed until it is named here.
"""
from __future__ import annotations

import asyncio
import hmac
import logging
import secrets
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from starlette.datastructures import Headers, MutableHeaders
from starlette.requests import ClientDisconnect, HTTPConnection
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .store import Store

COOKIE = "local_chat"
COOKIE_S = 400 * 24 * 3600      # the longest a browser keeps one
LINK_S = 600
PAGE_KEY = "x-local-chat-page"  # the header with the page key
MAX_BODY = 2_000_000            # bytes
START_PATH = "/start"           # needs an unused link instead of the cookie
LINK_PATH = "/local/link"       # needs the control token instead: for a second `python -m assistant app`
SIGN_IN = "Start the chat on your PC to sign in here."
TOO_LONG = "That message is too long to send."
WENT_WRONG = "Something went wrong in the app."
CLOSING = "The app is closing."
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

log = logging.getLogger(__name__)


def problem(status: int, code: str, message: str) -> JSONResponse:
    """The one shape of every error the page gets."""
    return JSONResponse({"code": code, "message": message}, status)


def plain_page(status: int, text: str) -> HTMLResponse:
    """For a person who opens `/` when the real page cannot be shown. `text` is ours, so it may hold tags."""
    return HTMLResponse('<!doctype html><html lang="en"><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width"><title>Local chat</title>'
                        f"<p>{text}</p></html>", status)


class Locks:
    """The addresses the app answers to and the secrets that let a caller in."""

    def __init__(self, store: Store, hosts: frozenset[str], origins: frozenset[str]) -> None:
        self.store = store
        self.hosts = hosts
        self.origins = origins
        self.control = secrets.token_urlsafe(32)
        self._links: dict[str, float] = {}      # unused link token -> when it was made
        self._uploads: set[asyncio.Timeout] = set()     # requests whose body is still arriving
        self._closing = False

    def new_link(self) -> str:
        """An address that signs one browser on this PC in, once. Never print or log it."""
        token = secrets.token_urlsafe(32)
        self._links[token] = time.monotonic()
        home = next(origin for origin in self.origins if origin.startswith("http://127.0.0.1:"))
        return f"{home}{START_PATH}?t={token}"

    def use_link(self, token: str) -> bool:
        now = time.monotonic()
        self._links = {known: made for known, made in self._links.items() if now - made < LINK_S}
        found = next((known for known in self._links if _same(known, token)), None)
        return found is not None and self._links.pop(found) is not None

    def refusal(self, scope: Scope) -> Response | None:
        """Why this request may not go on, or None. Leaves the signed-in browser in request.state.device."""
        headers, method, path = Headers(scope=scope), scope["method"], scope["path"]
        refused = problem(403, "refused", "The app only answers its own page.")
        hosts, origins = headers.getlist("host"), headers.getlist("origin")
        if len(hosts) != 1 or hosts[0] not in self.hosts:       # another name that leads here: DNS rebinding
            return refused
        if path == LINK_PATH:
            asked_by_us = _same(self.control, headers.get("x-local-control", ""))
            return None if asked_by_us and not origins else refused
        ours = len(origins) == 1 and origins[0] in self.origins
        if not ours and (origins or _changes(method)):
            return refused
        # A request that a person or another program starts, such as opening the link, has the site "none".
        api = path == "/api" or path.startswith("/api/")
        if not set(headers.getlist("sec-fetch-site")) <= ({"same-origin"} if api else {"same-origin", "none"}):
            return refused
        if path == START_PATH:
            return None
        token = HTTPConnection(scope).cookies.get(COOKIE)
        device = self.store.device_for(token) if token else None
        if device is None:
            return (plain_page(401, SIGN_IN) if path == "/" and method == "GET"
                    else problem(401, "signed_out", SIGN_IN))
        if (api or _changes(method)) and not self.store.is_page_key(device["id"], headers.get(PAGE_KEY, "")):
            return problem(401, "signed_out", SIGN_IN)
        scope.setdefault("state", {})["device"] = device
        if _changes(method) and _media_type(headers) != "application/json":     # a form cannot send that
            return problem(415, "not_json", "The app only takes JSON.")
        return None

    @asynccontextmanager
    async def while_open(self) -> AsyncIterator[None]:
        """Around reading a body: TimeoutError when the app closes before all of it has arrived."""
        async with asyncio.timeout(0 if self._closing else None) as limit:
            self._uploads.add(limit)
            try:
                yield
            finally:
                self._uploads.discard(limit)

    def end_uploads(self) -> None:
        """The app closes, and an upload that never ends must not hold it up."""
        self._closing = True
        for limit in self._uploads:
            limit.reschedule(0)


class Lock:
    """The middleware. Plain ASGI, because BaseHTTPMiddleware holds up streams. Also the last stop for
    errors: past it, the web server would log them with their text, which can quote a prompt."""

    def __init__(self, app: ASGIApp, locks: Locks) -> None:
        self.app = app
        self.locks = locks

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan":
            return await self.app(scope, receive, send)
        if scope["type"] != "http":
            return await send({"type": "websocket.close", "code": 1008})
        started = False

        async def send_guarded(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                headers = MutableHeaders(scope=message)
                headers["Content-Security-Policy"] = CSP
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Referrer-Policy"] = "no-referrer"
                headers["Cross-Origin-Resource-Policy"] = "same-origin"
                headers.setdefault("Cache-Control", "no-store")
            await send(message)

        try:
            answer: ASGIApp = self.locks.refusal(scope) or self.app
            if answer is self.app and _changes(scope["method"]):
                try:
                    async with self.locks.while_open():
                        body = await _read_body(receive)
                except TimeoutError:
                    answer = problem(503, "closing", CLOSING)
                else:
                    if body is None:
                        answer = problem(413, "too_large", TOO_LONG)
                    else:
                        receive = _replay(body, receive)
            await answer(scope, receive, send_guarded)
        except ClientDisconnect:
            pass
        except Exception as exc:
            log.error("%s in the chat app", type(exc).__name__)     # never its text
            if not started:
                await problem(500, "failed", WENT_WRONG)(scope, receive, send_guarded)


async def _read_body(receive: Receive) -> bytes | None:
    """The whole body, or None as soon as it passes MAX_BODY, whatever Content-Length says."""
    body = bytearray()
    while True:
        message = await receive()
        if message["type"] == "http.disconnect":
            raise ClientDisconnect
        body += message.get("body", b"")
        if len(body) > MAX_BODY:
            return None
        if not message.get("more_body", False):
            return bytes(body)


def _replay(body: bytes, receive: Receive) -> Receive:
    """Hands the app the body already read, then the rest of the connection's messages."""
    given = False

    async def again() -> Message:
        nonlocal given
        if given:
            return await receive()
        given = True
        return {"type": "http.request", "body": body, "more_body": False}

    return again


def _changes(method: str) -> bool:
    return method not in ("GET", "HEAD")


def _media_type(headers: Headers) -> str:
    return headers.get("content-type", "").partition(";")[0].strip().lower()


def _same(secret: str, given: str) -> bool:
    return hmac.compare_digest(secret.encode(), given.encode("utf-8", "replace"))
