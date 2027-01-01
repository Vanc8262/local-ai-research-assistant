"""Who may talk to the chat app: this PC's own page, in a browser that signed in with a one-time link, and
while the outside door is open, a phone or laptop that was paired with a code.

A web page open in the same browser can send requests to 127.0.0.1 too, so the address alone proves nothing.
Nor does the cookie: browsers do not separate cookies by port, so every other web server on 127.0.0.1 gets it.
The API therefore also asks for the page key, which the page keeps in storage that belongs to its own port.
Lock stands around every route: a new one is closed until it is named here.

The outside door is Tailscale Serve, which runs on this PC and passes requests on to the same port. What tells
them apart is what Serve adds and a web page cannot forge. A program on this PC can, and gets no further than a
device that is not paired. OUTSIDE names what may be done from outside; the rest is for the desktop.
"""
from __future__ import annotations

import asyncio
import hmac
import logging
import secrets
import time
from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from starlette.datastructures import Headers, MutableHeaders
from starlette.requests import ClientDisconnect, HTTPConnection
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.routing import Match, Route
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .engine import WENT_WRONG, Refused
from .store import DESKTOP, REMOTE, Store

COOKIE = "local_chat"
OUTSIDE_COOKIE = "__Host-local_chat"     # browsers keep one of this name only when it is Secure and for this host alone
COOKIE_S = 400 * 24 * 3600      # the longest a browser keeps one
LINK_S = 600
PAGE_KEY = "x-local-chat-page"  # the header with the page key
MAX_BODY = 2_000_000            # bytes
PART = 65_536                   # bytes of an answer that are sent outside at a time
START_PATH = "/start"           # needs an unused link instead of the cookie
LINK_PATH = "/local/link"       # needs the control token instead: for a second `python -m assistant app`
PAIR_PATH = "/api/pair"         # needs a code instead of the cookie, and is for the outside door only
PAIR_ROUTE = ("POST", PAIR_PATH)
PAGE_ROUTE = ("GET", "/{path:path}")    # the page's files, which hold no data
OUTSIDE = frozenset({           # the routes an outside device may use, as api.py writes them
    PAGE_ROUTE, PAIR_ROUTE, ("GET", "/api/me"), ("GET", "/api/status"),
    ("POST", "/api/models/free"), ("POST", "/api/models/{model_id}/load"),
    ("GET", "/api/chats"), ("POST", "/api/chats"), ("GET", "/api/chats/{chat_id}"),
    ("PATCH", "/api/chats/{chat_id}"), ("DELETE", "/api/chats/{chat_id}"),
    ("POST", "/api/chats/{chat_id}/messages"), ("POST", "/api/messages/{message_id}/retry"),
    ("POST", "/api/messages/{message_id}/stop"), ("GET", "/api/messages/{message_id}/events"),
    ("GET", "/api/projects"), ("GET", "/api/projects/{project_id}"), ("GET", "/api/projects/{project_id}/files"),
    ("GET", "/api/projects/{project_id}/notes"), ("POST", "/api/projects/{project_id}/notes"),
    ("PATCH", "/api/projects/{project_id}/notes/{line_id}"), ("DELETE", "/api/projects/{project_id}/notes/{line_id}"),
    ("GET", "/api/projects/{project_id}/notes/versions"),
    ("GET", "/api/projects/{project_id}/notes/versions/{number}"),
    ("POST", "/api/projects/{project_id}/notes/versions/{number}/restore"),
    ("POST", "/api/chats/{chat_id}/draft"), ("GET", "/api/chats/{chat_id}/draft"),
    ("DELETE", "/api/chats/{chat_id}/draft"), ("POST", "/api/chats/{chat_id}/draft/save"),
    ("GET", "/api/projects/{project_id}/catch-up"), ("GET", "/api/projects/{project_id}/changes"),
    ("POST", "/api/projects/{project_id}/recap"), ("DELETE", "/api/projects/{project_id}/recap"),
    # From outside these two only take back to private: api.py refuses the other way.
    ("PUT", "/api/projects/{project_id}/privacy"), ("PUT", "/api/chats/{chat_id}/privacy"),
})
CODE_LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"        # none that is easily taken for another
CODE_S = 300
CODE_TRIES = 5
SIGN_IN = "Start the chat on your PC to sign in here."
PAIR_FIRST = "Pair this device with a code from your desktop."
DESKTOP_ONLY = "That can only be done on your desktop."
NO_CODE = "There is no code to use. Make a new one on your desktop."
REMOTE_OFF = "Turn on phone and laptop access first."
TOO_LONG = "That message is too long to send."
CLOSING = "The app is closing."
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

log = logging.getLogger(__name__)


def problem(status: int, code: str, message: str) -> JSONResponse:
    """The one shape of every error the page gets."""
    return JSONResponse({"code": code, "message": message}, status)


def _refused() -> JSONResponse:
    """The same for whatever does not fit a door, so a stranger learns nothing."""
    return problem(403, "refused", "The app only answers its own page.")


def plain_page(status: int, text: str) -> HTMLResponse:
    """For a person who opens `/` when the real page cannot be shown. `text` is ours, so it may hold tags."""
    return HTMLResponse('<!doctype html><html lang="en"><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width"><title>Local chat</title>'
                        f"<p>{text}</p></html>", status)


class PairRefused(RuntimeError):
    """Pairing did not work. `message` is for the page; the exception's own text is just the code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class Door:
    """The outside door while it is open: this PC's name in Tailscale, and the one account that may use it."""
    host: str = field(repr=False)
    login: str = field(repr=False)


@dataclass
class Code:
    """What pairs one device, once."""
    code: str = field(repr=False)       # as it is shown, in two groups
    expires_at: str
    deadline: float                     # the same moment on a clock that nobody sets
    tries_left: int = CODE_TRIES


@dataclass(eq=False)
class _Visit:
    """A request under way, kept so that it can be ended with its device or its door."""
    outside: bool
    device_id: str | None
    task: asyncio.Task
    limit: asyncio.Timeout
    ended: bool = False

    def end(self) -> None:
        """At once: its task stops where it waits, and Lock sends nothing more."""
        if not self.ended:              # a limit that has passed cannot be set again
            self.ended = True
            self.limit.reschedule(0)


class Locks:
    """The addresses the app answers to and the secrets that let a caller in."""

    def __init__(self, store: Store, hosts: frozenset[str], origins: frozenset[str]) -> None:
        self.store = store
        self.hosts = hosts
        self.origins = origins
        self.control = secrets.token_urlsafe(32)
        self._links: dict[str, float] = {}      # unused link token -> when it was made
        self._uploads: set[asyncio.Timeout] = set()     # requests whose body is still arriving
        self._visits: set[_Visit] = set()
        self._closing = False
        self.door: Door | None = None
        self._code: Code | None = None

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

    # The outside door

    def open_door(self, host: str, login: str) -> None:
        """Lets paired devices in that Serve passes on under this name and from this account. `host` as a browser
        sends it: lower case, no dot at the end. Nothing once the app is closing: Serve can be ready too late."""
        if not host or not login:       # a request without them would fit
            raise ValueError("a door needs a name and an account")
        door = Door(host, login)
        if self._closing or door == self.door:
            return
        self.close_door()
        self.door = door

    def close_door(self) -> None:
        """Ends the code and every outside request too. The replies they watch go on."""
        self.door = self._code = None
        self._end_visits(lambda visit: visit.outside)

    @property
    def code(self) -> Code | None:
        """The code that can still be used."""
        if self._code and time.monotonic() >= self._code.deadline:
            self._code = None
        return self._code

    def new_code(self) -> Code:
        """Replaces the one before. Never print or log it."""
        if self.door is None:
            raise Refused("remote_off", REMOTE_OFF)
        letters = "".join(secrets.choice(CODE_LETTERS) for _ in range(8))
        expires = datetime.now(timezone.utc) + timedelta(seconds=CODE_S)
        self._code = Code(f"{letters[:4]}-{letters[4:]}", expires.isoformat(timespec="seconds"),
                          time.monotonic() + CODE_S)
        return self._code

    def pair(self, code: str, name: str) -> tuple[str, str]:
        """The new device's cookie token and page key. PairRefused if the code is not right. Without an await,
        so two devices cannot both use one code."""
        current = self.code
        if current is None:
            raise PairRefused("no_code", NO_CODE)
        given = "".join(letter for letter in code if letter.isalnum()).upper()
        if not _same(current.code.replace("-", ""), given):
            current.tries_left -= 1
            if current.tries_left == 0:
                self._code = None
                raise PairRefused("no_code", NO_CODE)
            tries = "1 try" if current.tries_left == 1 else f"{current.tries_left} tries"
            raise PairRefused("wrong_code", f"That code is not right. {tries} left.")
        self._code = None
        return self.store.add_device(name, REMOTE)

    def end_device(self, device_id: str) -> None:
        """Removes the device and ends its open requests, except the one that asks for this. They end also when the
        store cannot remove it."""
        try:
            self.store.remove_device(device_id)
        finally:
            self._end_visits(lambda visit: visit.device_id == device_id and visit.task is not asyncio.current_task())

    # Requests

    def _is_desktop(self, headers: Headers) -> bool:
        hosts = headers.getlist("host")     # another name that leads here: DNS rebinding
        return len(hosts) == 1 and hosts[0] in self.hosts and not _from_proxy(headers)

    def _is_outside(self, headers: Headers) -> bool:
        added = _from_proxy(headers)
        return (self.door is not None and headers.getlist("host") == [self.door.host]
                and headers.getlist("tailscale-user-login") == [self.door.login]
                and headers.getlist("x-forwarded-proto") == ["https"]
                and not any("_" in name or name == "tailscale-funnel-request" for name in added))

    def refusal(self, scope: Scope) -> Response | None:
        """Why this request may not go on, or None. Leaves the signed-in browser in request.state.device, and in
        request.state.outside which door it came to."""
        headers, method, path = Headers(scope=scope), scope["method"], scope["path"]
        refused = _refused()
        outside = self._is_outside(headers)
        if not outside and not self._is_desktop(headers):
            return refused
        state = scope.setdefault("state", {})
        state.update(outside=outside, device=None)
        origins = headers.getlist("origin")
        if path == LINK_PATH and not outside:
            asked_by_us = _same(self.control, headers.get("x-local-control", ""))
            return None if asked_by_us and not origins else refused
        ours = len(origins) == 1 and origins[0] in ({f"https://{self.door.host}"} if outside else self.origins)
        if not ours and (origins or _changes(method)):
            return refused
        # A request that a person or another program starts, such as opening the link, has the site "none".
        api = path == "/api" or path.startswith("/api/")
        sites = headers.getlist("sec-fetch-site")
        # Android calls it "cross-site" when another app, such as a QR scanner, opens the address. From outside that
        # may open the page: it holds no data, cannot be framed, and all data takes its own requests with the page key.
        opened = outside and method == "GET" and path == "/" and len(sites) == 1 and _opens_a_page(headers)
        if not opened and not set(sites) <= ({"same-origin"} if api else {"same-origin", "none"}):
            return refused
        if outside:
            route = (method, _route_path(scope))
            if route not in OUTSIDE:
                return problem(403, "desktop_only", DESKTOP_ONLY)
            open_to_all = route == PAIR_ROUTE or route == PAGE_ROUTE and not api
            signed_out = problem(401, "not_paired", PAIR_FIRST)
        elif path == START_PATH:
            return None
        else:
            open_to_all = False
            signed_out = problem(401, "signed_out", SIGN_IN)
        if not open_to_all:
            token = HTTPConnection(scope).cookies.get(OUTSIDE_COOKIE if outside else COOKIE)
            device = self.store.device_for(token, REMOTE if outside else DESKTOP) if token else None
            if device is None:
                return plain_page(401, SIGN_IN) if path == "/" and method == "GET" else signed_out
            if (api or _changes(method)) and not self.store.is_page_key(device["id"], headers.get(PAGE_KEY, "")):
                return signed_out
            state["device"] = device
            if (method, path) == PAIR_ROUTE:        # the desktop, which has nothing to pair with
                return refused
        if _changes(method) and _media_type(headers) != "application/json":     # a form cannot send that
            return problem(415, "not_json", "The app only takes JSON.")
        return None

    @asynccontextmanager
    async def visit(self, scope: Scope) -> AsyncIterator[_Visit]:
        """Around answering a request that refusal() let in: TimeoutError when it is ended before."""
        outside, device = scope["state"]["outside"], scope["state"]["device"]
        async with asyncio.timeout(None) as limit:
            visit = _Visit(outside, device["id"] if device else None, asyncio.current_task(), limit)
            self._visits.add(visit)
            try:
                yield visit
            finally:
                self._visits.discard(visit)

    def _end_visits(self, concerned: Callable[[_Visit], bool]) -> None:
        for visit in self._visits:
            if concerned(visit):
                visit.end()

    @asynccontextmanager
    async def while_open(self) -> AsyncIterator[None]:
        """Around reading a body: TimeoutError when the app closes before all of it has arrived."""
        async with asyncio.timeout(0 if self._closing else None) as limit:
            self._uploads.add(limit)
            try:
                yield
            finally:
                self._uploads.discard(limit)

    def close(self) -> None:
        """The app closes, and an upload that never ends must not hold it up, nor anything from outside. The
        desktop's streams end with their reply, which the engine ends next."""
        self._closing = True
        self.close_door()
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
        started = finished = False
        visit: _Visit | None = None

        async def send_guarded(message: Message) -> None:
            nonlocal started, finished
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Content-Security-Policy"] = CSP
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Referrer-Policy"] = "no-referrer"
                headers["Cross-Origin-Resource-Policy"] = "same-origin"
                headers.setdefault("Cache-Control", "no-store")
            for part in _parts(message) if visit and visit.outside else (message,):
                if visit and visit.ended:
                    raise ClientDisconnect
                started = True
                await send(part)
            finished = message["type"] == "http.response.body" and not message.get("more_body", False)

        try:
            if refused := self.locks.refusal(scope):
                return await refused(scope, receive, send_guarded)
            async with self.locks.visit(scope) as visit:
                await self._answer(scope, receive, send_guarded, visit)
        except ClientDisconnect:
            pass
        except Exception as exc:
            if not (visit and visit.ended):
                log.error("%s in the chat app", type(exc).__name__)     # never its text
                if not started:
                    await problem(500, "failed", WENT_WRONG)(scope, receive, send_guarded)
        if visit and visit.ended and not finished:
            if started:
                # The web server then cuts the connection, so nobody takes a part for the whole. Of all errors
                # this one is not reported: run.py knows it as a browser that left.
                raise ConnectionAbortedError
            visit = None
            await (self.locks.refusal(scope) or _refused())(scope, receive, send_guarded)

    async def _answer(self, scope: Scope, receive: Receive, send: Send, visit: _Visit) -> None:
        answer: ASGIApp = self.app
        if _changes(scope["method"]):
            try:
                async with self.locks.while_open():
                    body = await _read_body(receive)
            except TimeoutError:
                answer = problem(503, "closing", CLOSING)
            else:
                if visit.ended:         # in the moment its last part came
                    return
                if body is None:
                    answer = problem(413, "too_large", TOO_LONG)
                else:
                    receive = _replay(body, receive)
        await answer(scope, receive, send)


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


def _parts(message: Message) -> Iterator[Message]:
    """A long body in parts. The web server takes all it is given at once, however slowly it leaves, and what it
    has taken cannot be held back when the device is removed."""
    body = message.get("body", b"")
    if len(body) <= PART:
        yield message
        return
    for start in range(0, len(body), PART):
        more = start + PART < len(body) or message.get("more_body", False)
        yield {**message, "body": body[start:start + PART], "more_body": more}


def _from_proxy(headers: Headers) -> list[str]:
    """The headers that say the request was passed on. With "_" for "-" too, which some servers read alike."""
    return [name for name in map(str.lower, headers.keys())
            if name.replace("_", "-").startswith(("tailscale-", "x-forwarded-")) or name == "forwarded"]


def _opens_a_page(headers: Headers) -> bool:
    """A navigation of a whole tab: not a script's request, nor a frame."""
    return headers.getlist("sec-fetch-mode") == ["navigate"] and headers.getlist("sec-fetch-dest") == ["document"]


def _route_path(scope: Scope) -> str | None:
    """The address, as api.py writes it, of the route that will answer. Asked of the routes themselves, so that
    the lock and the app cannot read an address in two ways. None if the address or the method fits none, or fits a
    group of routes (include_router, mount), whose own addresses are not known here."""
    route = next((route for route in scope["app"].routes if route.matches(scope)[0] == Match.FULL), None)
    return route.path if isinstance(route, Route) else None


def _changes(method: str) -> bool:
    return method not in ("GET", "HEAD")


def _media_type(headers: Headers) -> str:
    return headers.get("content-type", "").partition(";")[0].strip().lower()


def _same(secret: str, given: str) -> bool:
    return hmac.compare_digest(secret.encode(), given.encode("utf-8", "replace"))
