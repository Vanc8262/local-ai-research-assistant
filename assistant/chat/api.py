"""The chat app's routes. What they do is in engine.py and store.py; who may call them is in locks.py.

Every route is async, also those that never wait: the store belongs to the event loop's thread, and
FastAPI runs a plain function on another one.
"""
from __future__ import annotations

import asyncio
import json
import re
import sqlite3
import unicodedata
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.exceptions import HTTPException

from .add_model import Adder
from .engine import WENT_WRONG, Engine, Refused
from .locks import (COOKIE, COOKIE_S, LINK_PATH, OUTSIDE_COOKIE, PAIR_PATH, START_PATH, TOO_LONG, Lock, Locks,
                    PairRefused, plain_page, problem)
from .remote import Remote
from .server import ServerError
from .store import DESKTOP, REMOTE, RUNNING, Store, StoreError

MAX_NAME = 60               # characters in a device's name
MAX_TEXT = 400_000          # characters in one message
BEAT_S = 15.0               # a quiet stream says something this often, so a dead connection is noticed
DEVICE_NAME = "Browser on this PC"
BUILD = r"powershell -ExecutionPolicy Bypass -File scripts\build_chat_ui.ps1"
NOT_BUILT = (f"The page is not built yet. In the project folder, run <code>{BUILD}</code>, then start the "
             "app again.")
CLEARED_LATER = "Deleted. The old text will be cleared from disk the next time the app starts."
# Named here because Windows takes them from the registry, where other programs change them.
MEDIA_TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
               ".webmanifest": "application/manifest+json", ".png": "image/png", ".svg": "image/svg+xml",
               ".woff2": "font/woff2", ".woff": "font/woff"}


class _Body(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    @field_validator("*")
    @classmethod
    def can_be_saved(cls, value: object) -> object:
        """JSON can hold half a character, which SQLite refuses. UnicodeEncodeError is a ValueError, so a 422."""
        if isinstance(value, str):
            value.encode()
        return value


class Pairing(_Body):
    code: str
    name: str

    @field_validator("name")
    @classmethod
    def can_be_read(cls, name: str) -> str:
        """The desktop's list shows it, and what cannot be seen there could pass for another device."""
        name = " ".join(name.split())
        if len(name) > MAX_NAME or not _is_readable(name):
            raise ValueError("not a name")
        return name


class Startup(_Body):
    on: bool


class Changes(_Body):
    title: str | None = Field(None, max_length=200, pattern=r"\S")
    active_leaf: str | None = None


class Ask(_Body):
    model: str
    think: bool
    request_id: str = Field(min_length=1, max_length=200)


class Question(Ask):
    text: str
    parent_id: str | None
    follow: bool = False        # the page means the end of the chat; an edit does not


class Look(_Body):
    repo: str


class FromPc(_Body):
    source: Literal["pc"]
    id: str
    label: str
    why: str
    license: str


class FromHub(_Body):
    source: Literal["hub"]
    repo: str
    revision: str
    file: str
    label: str
    why: str


def create_app(engine: Engine, store: Store, locks: Locks, adder: Adder, remote: Remote,
               page_dir: Path) -> FastAPI:
    # FastAPI can send request details, the link's token among them, to a server named in the environment.
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False,
                  telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False})
    app.add_middleware(Lock, locks=locks)
    _add_error_replies(app)
    page = _page_files(page_dir)

    # Signing in

    @app.get(START_PATH)
    async def start(request: Request, t: str = "") -> Response:
        if not locks.use_link(t):
            return problem(403, "refused", "This link was used or is too old. Start the chat on your PC again.")
        token = request.cookies.get(COOKIE, "")
        if device := store.device_for(token):
            page_key = store.new_page_key(device["id"])
        else:
            token, page_key = store.add_device(DEVICE_NAME)
        # After "#", because a browser sends that part to no server. The page takes it out of the address.
        reply = RedirectResponse(f"/#key={page_key}", 303)
        reply.set_cookie(COOKIE, token, max_age=COOKIE_S, path="/", httponly=True, samesite="strict")
        return reply

    @app.post(LINK_PATH)
    async def link() -> Response:
        return JSONResponse({"url": locks.new_link()})

    @app.post(PAIR_PATH)
    async def pair(ask: Pairing, request: Request) -> Response:
        token, page_key = locks.pair(ask.code, ask.name)
        # A browser that lost its page key pairs again. What it was before must not stay in the list.
        if before := store.device_for(request.cookies.get(OUTSIDE_COOKIE, ""), REMOTE):
            locks.end_device(before["id"])
        reply = JSONResponse({"page_key": page_key}, 201)
        reply.set_cookie(OUTSIDE_COOKIE, token, max_age=COOKIE_S, path="/", secure=True, httponly=True,
                         samesite="strict")
        return reply

    @app.get("/api/me")
    async def me(request: Request) -> Response:
        return JSONResponse({name: request.state.device[name] for name in ("kind", "name")})

    @app.get("/api/devices")
    async def devices(request: Request) -> Response:
        this = request.state.device["id"]
        return JSONResponse([{**device, "this_device": device["id"] == this} for device in store.list_devices()])

    @app.delete("/api/devices/{device_id}")
    async def remove_device(device_id: str) -> Response:
        if device_id not in [device["id"] for device in store.list_devices()]:
            raise HTTPException(404)
        locks.end_device(device_id)
        return Response(status_code=204)

    # The switch for phone and laptop, on the desktop only

    @app.get("/api/remote")
    async def remote_state() -> Response:
        return JSONResponse(remote.state())

    @app.post("/api/remote/on")
    async def remote_on() -> Response:
        remote.turn_on()
        return Response(status_code=202)

    @app.post("/api/remote/off")
    async def remote_off() -> Response:
        remote.turn_off()
        return Response(status_code=202)

    @app.post("/api/remote/code")
    async def new_code() -> Response:
        code = locks.new_code()
        return JSONResponse({"code": code.code, "expires_at": code.expires_at}, 201)

    @app.post("/api/remote/startup")
    async def start_with_windows(startup: Startup) -> Response:
        await remote.start_with_windows(startup.on)
        return Response(status_code=204)

    # Models

    @app.get("/api/status")
    async def status(request: Request) -> Response:
        # Adding models is for the desktop only, and so is what it says about itself.
        at_desktop = request.state.device["kind"] == DESKTOP
        return JSONResponse({**await engine.status(), "adding": adder.status() if at_desktop else None})

    @app.post("/api/models/free")
    async def free_model() -> Response:
        await engine.free()
        return Response(status_code=202)

    @app.post("/api/models/{model_id}/load")
    async def load_model(model_id: str) -> Response:
        engine.load(model_id)
        return Response(status_code=202)

    @app.get("/api/models/found")
    async def models_on_this_pc() -> Response:
        return JSONResponse(await adder.found())

    @app.post("/api/models/look")
    async def look_up_model(look: Look) -> Response:
        return JSONResponse(await adder.look(look.repo))

    @app.post("/api/models/add")
    async def add_model(ask: Annotated[FromPc | FromHub, Field(discriminator="source")]) -> Response:
        if isinstance(ask, FromPc):
            await adder.add_from_pc(ask.id, ask.label, ask.why, ask.license)
        else:
            await adder.add_from_hub(ask.repo, ask.revision, ask.file, ask.label, ask.why)
        return Response(status_code=202)

    @app.post("/api/models/add/cancel")
    async def cancel_add() -> Response:
        adder.cancel()
        return Response(status_code=202)

    @app.post("/api/models/add/dismiss")
    async def dismiss_add() -> Response:
        adder.dismiss()
        return Response(status_code=204)

    # Chats

    def open_chat(chat_id: str) -> dict:
        chat = store.get_chat(chat_id)
        if chat is None:
            raise HTTPException(404)
        return chat

    @app.get("/api/chats")
    async def list_chats() -> Response:
        return JSONResponse(store.list_chats())

    @app.post("/api/chats")
    async def create_chat() -> Response:
        return JSONResponse(open_chat(store.create_chat()["id"]), 201)

    @app.get("/api/chats/{chat_id}")
    async def get_chat(chat_id: str) -> Response:
        return JSONResponse(open_chat(chat_id))

    @app.patch("/api/chats/{chat_id}")
    async def change_chat(chat_id: str, changes: Changes) -> Response:
        open_chat(chat_id)
        if changes.active_leaf is not None:     # first, because it can fail and a new title cannot
            with _missing_is_404(ValueError):
                store.set_leaf(chat_id, changes.active_leaf)
        if changes.title is not None:
            store.rename_chat(chat_id, changes.title.strip())
        return JSONResponse(open_chat(chat_id))

    @app.delete("/api/chats/{chat_id}")
    async def delete_chat(chat_id: str, if_empty: bool = False) -> Response:
        messages = open_chat(chat_id)["messages"]
        if if_empty and messages:       # with none, nothing below lets another request in before the chat is gone
            return problem(409, "not_empty", "This chat has a question in it, so it was kept.")
        for message in messages:
            if message["state"] in RUNNING:
                await engine.stop(message["id"])
        try:
            store.delete_chat(chat_id)
        except (StoreError, sqlite3.Error):
            if store.get_chat(chat_id) is not None:
                raise
            return JSONResponse({"message": CLEARED_LATER})
        return Response(status_code=204)

    # Messages

    @app.post("/api/chats/{chat_id}/messages")
    async def send(chat_id: str, ask: Question) -> Response:
        if len(ask.text) > MAX_TEXT:
            return problem(413, "too_large", TOO_LONG)
        with _missing_is_404(KeyError):
            return JSONResponse(engine.send(chat_id, ask.parent_id, ask.text, ask.model, ask.think,
                                            ask.request_id, ask.follow))

    @app.post("/api/messages/{message_id}/retry")
    async def retry(message_id: str, ask: Ask) -> Response:
        with _missing_is_404(KeyError):
            return JSONResponse(engine.retry(message_id, ask.model, ask.think, ask.request_id))

    @app.post("/api/messages/{message_id}/stop")
    async def stop(message_id: str) -> Response:
        with _missing_is_404(KeyError):
            return JSONResponse(await engine.stop(message_id))

    @app.get("/api/messages/{message_id}/events")
    async def events(message_id: str, request: Request) -> Response:
        seen = request.headers.get("last-event-id", "")
        after = int(seen) if seen.isascii() and seen.isdigit() and len(seen) < 19 else 0
        with _missing_is_404(KeyError):
            return StreamingResponse(_event_lines(engine.follow(message_id, after)),
                                     media_type="text/event-stream")

    # The page. Last, because it takes every other path.

    @app.get("/{path:path}")
    async def page_file(request: Request) -> Response:
        path = request.scope["path"]
        file = page.get(path)
        if file is None:
            if path == "/":
                return plain_page(503, NOT_BUILT)
            raise HTTPException(404)
        # Vite puts a hash in the names under /assets, so what such a name holds never changes.
        cache = "private, max-age=31536000, immutable" if path.startswith("/assets/") else "no-cache"
        return FileResponse(file, media_type=MEDIA_TYPES.get(file.suffix, "application/octet-stream"),
                            headers={"Cache-Control": cache})

    return app


def _add_error_replies(app: FastAPI) -> None:
    """In our shape, and never with the input, which FastAPI's own reply to a bad body quotes."""

    @app.exception_handler(HTTPException)
    async def refused_by_the_framework(request: Request, exc: HTTPException) -> Response:
        if exc.status_code == 404:
            return problem(404, "not_found", "That is not here any more.")
        if exc.status_code >= 500:
            return problem(exc.status_code, "failed", WENT_WRONG)
        return problem(exc.status_code, "bad_request", "The app could not read that request.")

    @app.exception_handler(RequestValidationError)
    async def bad_request(request: Request, exc: RequestValidationError) -> Response:
        return problem(422, "bad_request", "The app could not read that request.")

    @app.exception_handler(Refused)
    async def refused(request: Request, exc: Refused) -> Response:
        return problem(409, exc.code, exc.message)

    @app.exception_handler(PairRefused)
    async def not_paired(request: Request, exc: PairRefused) -> Response:
        return problem(403, exc.code, exc.message)

    @app.exception_handler(ServerError)
    async def model_server(request: Request, exc: ServerError) -> Response:
        return problem(409, exc.code, str(exc))


def _is_readable(name: str) -> bool:
    """Something to see and nothing hidden. Some hidden characters belong to ordinary text: the two joiners, in
    emoji and in Persian or Hindi, and the tags that make a black flag that of England, Scotland or Wales."""
    name = re.sub("\U0001f3f4[\U000e0020-\U000e007e]+\U000e007f", "\U0001f3f4", name)
    kinds = {letter: unicodedata.category(letter) for letter in name if letter not in "\u200c\u200d"}
    if any(kind in ("Cc", "Cf", "Co") for kind in kinds.values()):
        return False
    # Marks only change the letter before them, and these five are letters or signs that are blank.
    return any(kind[0] not in "MZ" and letter not in "\u115f\u1160\u2800\u3164\uffa0" for letter, kind in kinds.items())


@contextmanager
def _missing_is_404(error: type[Exception]) -> Iterator[None]:
    try:
        yield
    except error:
        raise HTTPException(404) from None


async def _event_lines(events: AsyncIterator[dict]) -> AsyncIterator[str]:
    """Server-sent events, ending after the reply's end."""
    async def next_event() -> dict | None:
        return await anext(events, None)

    waiting = None
    try:
        while True:
            # A task, because cutting the wait short directly would end `events` with it.
            waiting = waiting or asyncio.create_task(next_event())
            done, _ = await asyncio.wait({waiting}, timeout=BEAT_S)
            if not done:
                yield ": still here\n\n"
                continue
            event, waiting = waiting.result(), None
            if event is None:
                return
            yield f"id: {event['seq']}\nevent: {event['kind']}\ndata: {json.dumps(event['data'])}\n\n"
            if event["kind"] == "end":
                return
    finally:
        if waiting:
            waiting.cancel()


def _page_files(folder: Path) -> dict[str, Path]:
    """Address to file, listed once: no request can name a file that is not here."""
    files = {f"/{file.relative_to(folder).as_posix()}": file
             for file in folder.rglob("*") if file.is_file() and not file.is_symlink()}
    if index := files.pop("/index.html", None):
        files["/"] = index
    return files
