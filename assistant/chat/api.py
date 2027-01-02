"""The chat app's routes. What they do is in engine.py and store.py; who may call them is in locks.py.

Every route is async, also those that never wait: the store belongs to the event loop's thread, and
FastAPI runs a plain function on another one.
"""
from __future__ import annotations

import asyncio
import hashlib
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
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from starlette.exceptions import HTTPException

from .add_model import Adder
from .catch_up import left_off
from .drafter import Drafter
from .engine import WENT_WRONG, Engine, Refused
from .locks import (CLOSING, COOKIE, COOKIE_S, DESKTOP_ONLY, LINK_PATH, OUTSIDE_COOKIE, PAIR_PATH, START_PATH,
                    TOO_LONG, Lock, Locks, PairRefused, plain_page, problem)
from .notes import HEADINGS, MAX_DRAFT, MAX_PAGE, SAID, NoteRefused
from .pick_folder import FolderWindow
from .places import MAX_FILES, PlaceRefused, _same, check_place
from .projects import Ended, Projects
from .remote import Remote
from .server import ServerError
from .store import DESKTOP, REMOTE, RUNNING, ChatBusy, ChatChanged, Store, StoreError

MAX_NAME = 60               # characters in a device's name
MAX_PROJECT_NAME = 80       # characters in a project's name, and in a place's
MAX_TOPIC, MAX_INSTRUCTIONS = 300, 4000
MAX_PLACES = 20             # in one project
MAX_PATH, MAX_ID = 1000, 64
MAX_SHA = 64
MAX_TEXT = 400_000          # characters in one message
BEAT_S = 15.0               # a quiet stream says something this often, so a dead connection is noticed
DEVICE_NAME = "Browser on this PC"
BUILD = r"powershell -ExecutionPolicy Bypass -File scripts\build_chat_ui.ps1"
NOT_BUILT = (f"The page is not built yet. In the project folder, run <code>{BUILD}</code>, then start the "
             "app again.")
CLEARED_LATER = "Deleted. The old text will be cleared from disk the next time the app starts."
STILL_ANSWERING = "This chat is still answering. Wait for it, or stop it."
TWICE = "This folder is already in the project."
CHANGED = "This project was changed meanwhile. Open it again."
SHOWN_CHANGED = "The project's name, topic or instructions were changed meanwhile. Read them again first."
CHAT_CHANGED = "This chat was changed meanwhile. Read it again first."
GONE = "That is not here any more."
NOT_PUBLIC = "Make the project public first."
UNKNOWN_PLACE = "This folder is no longer part of the project. Open the project again."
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
        return _tidy(name, MAX_NAME)


class Startup(_Body):
    on: bool


class NewChat(_Body):
    project_id: str | None = None
    public: bool = False        # only in a project that is public already


class Changes(_Body):
    title: str | None = Field(None, max_length=200, pattern=r"\S")
    active_leaf: str | None = None
    project_id: str | None = None       # null takes the chat out of its project; left out, it stays


class Whole(_Body):
    use: Literal["all", "none"]


class Picked(_Body):
    """can_be_saved does not look into a list, but pydantic refuses half a character in a text that has a limit."""
    use: Literal["picked"]
    places: list[Annotated[str, Field(max_length=MAX_ID)]] = Field(max_length=MAX_PLACES)
    files: list[Annotated[list[Annotated[str, Field(max_length=MAX_PATH)]], Field(min_length=2, max_length=2)]] = (
        Field(max_length=MAX_FILES))       # each a place's id and the path in it


class Ask(_Body):
    model: str
    think: bool
    request_id: str = Field(min_length=1, max_length=200)
    # The files of the chat's project to answer from. Left out: all, and for a retry those of the old answer.
    scope: Annotated[Whole | Picked, Field(discriminator="use")] | None = None

    def files(self) -> dict | None:
        return self.scope and self.scope.model_dump()


class Question(Ask):
    text: str
    parent_id: str | None
    follow: bool = False        # the page means the end of the chat; an edit does not


class Place(_Body):
    id: str | None = None       # of a place the project has already
    kind: Literal["folder", "repo"]
    name: str | None = None     # its folder's name, if there is none
    path: str = Field(max_length=MAX_PATH)
    data_files: bool

    @field_validator("name")
    @classmethod
    def can_be_read(cls, name: str | None) -> str | None:
        return _tidy(name, MAX_PROJECT_NAME) if name and name.strip() else None


class ProjectBody(_Body):
    name: str
    topic: str = Field(max_length=MAX_TOPIC)
    instructions: str = Field(max_length=MAX_INSTRUCTIONS)
    places: list[Place] = Field(min_length=1, max_length=MAX_PLACES)

    @field_validator("name")
    @classmethod
    def can_be_read(cls, name: str) -> str:
        return _tidy(name, MAX_PROJECT_NAME)

    @model_validator(mode="after")
    def has_one_folder(self) -> ProjectBody:
        if sum(place.kind == "folder" for place in self.places) > 1:
            raise ValueError("more than one folder")
        return self


class AsShown(_Body):
    """What writes words into a project. In a public one they may leave, so the page says what it showed."""
    privacy: Literal["private", "public"]


class ProjectChange(ProjectBody, AsShown):
    pass


class ProjectPrivacy(_Body):
    public: bool
    shown: str | None = None    # the project's own `shown`, as the page got it. Going private needs none


class ChatPrivacy(_Body):
    public: bool
    seen: int | None = None     # how many messages that had ended the page showed. Going private needs none


class HeldFile(_Body):
    place_id: str = Field(max_length=MAX_ID)
    path: str = Field(max_length=MAX_PATH)
    sha: str | None = Field(None, max_length=MAX_SHA)       # of the content the person saw. Taking back needs none


class Release(_Body):
    files: list[HeldFile] = Field(min_length=1, max_length=MAX_FILES)
    release: bool


class NoteMark(_Body):
    may_leave: bool
    old_text: str               # what the person saw: other words are not released by it


class NoteChange(AsShown):
    heading: Literal[*HEADINGS]
    text: str                   # the store tidies it and says what is wrong with it
    old_text: str               # what the person saw


class NewNote(AsShown):
    """Who wrote or said it is not for the page to say, so a "by" or "said" is refused like any other extra."""
    heading: Literal[*HEADINGS]
    text: str
    message_id: str | None      # the message it was saved from
    quote: str                  # the words marked there


class ByModel(_Body):
    """Asks for a draft or a recap."""
    model: str


class DraftedLine(_Body):
    """What the person can change in it. The rest is the app's to know."""
    id: str
    heading: Literal[*HEADINGS]
    text: str


class PickedLines(AsShown):
    lines: list[DraftedLine] = Field(min_length=1, max_length=MAX_DRAFT)

    @model_validator(mode="after")
    def has_each_once(self) -> PickedLines:
        if len({line.id for line in self.lines}) < len(self.lines):
            raise ValueError("a line twice")
        return self


class PlaceProblem(ValueError):
    """What is wrong with one of the places sent, by its position from 0. The exception's own text is just the
    code."""

    def __init__(self, place: int, code: str, message: str) -> None:
        super().__init__(code)
        self.place = place
        self.code = code
        self.message = message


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
               projects: Projects, drafter: Drafter, window: FolderWindow, page_dir: Path) -> FastAPI:
    # FastAPI can send request details, the link's token among them, to a server named in the environment.
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False,
                  telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False})
    app.add_middleware(Lock, locks=locks)
    _add_error_replies(app, store)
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
        return JSONResponse({**await engine.status(), "adding": adder.status() if _at_desktop(request) else None})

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

    # Projects

    def open_project(project_id: str) -> dict:
        project = store.project(project_id)
        if project is None:
            raise HTTPException(404)
        return project

    def open_as_shown(project_id: str, body: AsShown) -> dict:
        project = open_project(project_id)
        if body.privacy != project["privacy"]:
            raise Refused("changed", CHANGED)
        return project

    def shown_project(project_id: str, at_desktop: bool) -> dict:
        """Named one by one, so that nothing the store adds later is shown outside by itself."""
        project = open_project(project_id)
        of_project, of_place = ("id", "name", "topic", "created_at", "updated_at"), ("id", "kind", "name", "data_files")
        if at_desktop:
            of_project, of_place = (*of_project, "instructions"), (*of_place, "path")
        return {**{name: project[name] for name in (*of_project, "privacy")},
                **({"shown": _shown(project)} if at_desktop else {}),
                "places": [{name: place[name] for name in of_place} for place in project["places"]],
                "index": projects.state(project_id)}

    async def checked_places(places: list[Place], before: list[dict]) -> list[dict]:
        """As the store takes them, for a project that has those before. On a thread, since git can take its time."""
        refuse_unknown_ids(places, {place["id"] for place in before})
        kept = {(place["id"], place["kind"], place["path"]) for place in before}
        found: list[tuple[str, Path]] = []
        for number, place in enumerate(places):
            is_kept = (place.id, place.kind, place.path) in kept
            folder = await asyncio.to_thread(_checked, number, place, is_kept, found, engine.chat.data_dir)
            found.append((place.kind, folder))
        names = _place_names([place.name for place in places], [folder.name for _, folder in found])
        return [{"id": place.id, "kind": place.kind, "name": name, "path": str(folder), "data_files": place.data_files}
                for place, name, (_, folder) in zip(places, names, found)]

    def refuse_unknown_ids(places: list[Place], known: set[str]) -> None:
        for number, place in enumerate(places):
            if place.id is not None:
                if place.id not in known:
                    raise PlaceProblem(number, "unknown_place", UNKNOWN_PLACE)
                known = known - {place.id}      # an id names one place

    @app.get("/api/projects")
    async def list_projects() -> Response:
        return JSONResponse(store.list_projects())

    @app.post("/api/projects")
    async def create_project(body: ProjectBody) -> Response:
        places = await checked_places(body.places, [])
        project_id = store.create_project(body.name, body.topic.strip(), body.instructions.strip(), places)["id"]
        projects.refresh_soon(project_id)
        return JSONResponse(shown_project(project_id, at_desktop=True), 201)

    @app.get("/api/projects/{project_id}")
    async def get_project(project_id: str, request: Request) -> Response:
        return JSONResponse(shown_project(project_id, _at_desktop(request)))

    @app.put("/api/projects/{project_id}")
    async def change_project(project_id: str, body: ProjectChange) -> Response:
        before = open_as_shown(project_id, body)
        places = await checked_places(body.places, before["places"])
        now = open_project(project_id)      # it can change while its folders are checked
        if any(now[name] != before[name] for name in ("name", "topic", "instructions", "privacy", "places")):
            raise Refused("changed", CHANGED)
        store.change_project(project_id, name=body.name, topic=body.topic.strip(),
                             instructions=body.instructions.strip(), places=places)
        if _took_back(before, store.project(project_id)):
            engine.stop_outside(project_id=project_id)
        projects.refresh_soon(project_id)
        return JSONResponse(shown_project(project_id, at_desktop=True))

    @app.delete("/api/projects/{project_id}")
    async def delete_project(project_id: str) -> Response:
        open_project(project_id)
        # Before it, as the project goes in the first step of delete(), which then waits for its thread. Nothing can
        # start in between.
        engine.stop_outside(project_id=project_id)
        try:
            await projects.delete(project_id)
        except (StoreError, sqlite3.Error):
            if store.project(project_id) is not None:
                raise
            return JSONResponse({"message": CLEARED_LATER})
        finally:
            await drafter.stop_if_gone()
        return Response(status_code=204)

    @app.get("/api/projects/{project_id}/files")
    async def project_files(project_id: str) -> Response:
        with _missing_is_404(KeyError):
            return JSONResponse(await projects.files(project_id))

    @app.post("/api/projects/{project_id}/refresh")
    async def refresh_project(project_id: str) -> Response:
        open_project(project_id)
        projects.refresh_soon(project_id, again=True)
        return Response(status_code=202)

    # What may leave the PC

    def refuse_if_private(project_id: str | None) -> None:
        if project_id is None or open_project(project_id)["privacy"] != "public":
            raise Refused("private_project", NOT_PUBLIC)

    @app.put("/api/projects/{project_id}/privacy")
    async def set_project_privacy(project_id: str, body: ProjectPrivacy, request: Request) -> Response:
        project = open_project(project_id)
        if not body.public:
            projects.make_private(project_id)
            engine.stop_outside(project_id=project_id)
        elif not _at_desktop(request):
            return problem(403, "desktop_only", DESKTOP_ONLY)
        elif body.shown != _shown(project):         # these words are released with it
            raise Refused("shown_changed", SHOWN_CHANGED)
        else:
            store.set_project_privacy(project_id, True)
        return JSONResponse(shown_project(project_id, _at_desktop(request)))

    @app.get("/api/projects/{project_id}/leaving")
    async def leaving(project_id: str) -> Response:
        with _missing_is_404(KeyError):
            return JSONResponse(await projects.leaving(project_id))

    @app.post("/api/projects/{project_id}/release")
    async def release(project_id: str, body: Release) -> Response:
        open_project(project_id)
        left: list[tuple[str, str]] = []
        if body.release:
            refuse_if_private(project_id)
            with _missing_is_404(KeyError):
                left = await projects.release(project_id, [file.model_dump() for file in body.files])
        else:
            projects.unrelease(project_id, [(file.place_id, file.path) for file in body.files])
            engine.stop_outside(project_id=project_id)
        return JSONResponse({"not_released": [{"place_id": place_id, "path": path} for place_id, path in left]})

    # A project's notes

    def shown_notes(page: dict) -> dict:
        return {**page, "room": MAX_PAGE - sum(len(line["text"]) for line in page["lines"])}

    def chat_of(message_id: str, project_id: str) -> str:
        """The chat the message is in, if that is in this project."""
        chat_id = store.chat_of(message_id)
        if chat_id is None or store.chat_row(chat_id)["project_id"] != project_id:
            raise HTTPException(404)
        return chat_id

    def refuse_unknown_version(project_id: str, number: int) -> None:
        open_project(project_id)
        if not 0 < number <= store.notes(project_id)["number"]:     # also one too large for SQLite
            raise HTTPException(404)

    @app.get("/api/projects/{project_id}/notes")
    async def get_notes(project_id: str) -> Response:
        open_project(project_id)
        return JSONResponse({**shown_notes(store.notes(project_id)), "drafts": store.waiting_drafts(project_id)})

    @app.post("/api/projects/{project_id}/notes")
    async def add_note(project_id: str, note: NewNote) -> Response:
        public = open_as_shown(project_id, note)["privacy"] == "public"
        chat_id = None if note.message_id is None else chat_of(note.message_id, project_id)
        if chat_id:         # as far as the message may leave, and like a drafted line only while its chat is public
            public = store.chat_row(chat_id)["privacy"] == "public" and store.may_all_leave([note.message_id])
        # Words of a chat go when the chat is deleted. Without their message nobody would know which.
        quote = note.quote if chat_id else ""
        line = {"heading": note.heading, "text": note.text, "by": "you",
                "said": SAID[store.role_of(note.message_id)] if chat_id else None, "chat_id": chat_id,
                "message_id": note.message_id, "quote": quote, "mark": "cloud" if public else "local"}
        return JSONResponse(shown_notes(store.add_notes(project_id, [line])), 201)

    @app.patch("/api/projects/{project_id}/notes/{line_id}")
    async def change_note(project_id: str, line_id: str, change: NoteChange) -> Response:
        open_as_shown(project_id, change)
        page = store.change_note(project_id, line_id, old_text=change.old_text, heading=change.heading,
                                 text=change.text)
        engine.stop_outside(project_id=project_id)
        return JSONResponse(shown_notes(page))

    @app.put("/api/projects/{project_id}/notes/{line_id}/mark")
    async def mark_note(project_id: str, line_id: str, body: NoteMark) -> Response:
        open_project(project_id)
        if body.may_leave:
            refuse_if_private(project_id)
        page = store.set_note_mark(project_id, line_id, body.may_leave, old_text=body.old_text)
        if not body.may_leave:
            engine.stop_outside(project_id=project_id)
        return JSONResponse(shown_notes(page))

    @app.delete("/api/projects/{project_id}/notes/{line_id}")
    async def remove_note(project_id: str, line_id: str) -> Response:
        open_project(project_id)
        page = store.remove_note(project_id, line_id)
        engine.stop_outside(project_id=project_id)
        return JSONResponse(shown_notes(page))

    @app.get("/api/projects/{project_id}/notes/versions")
    async def note_versions(project_id: str) -> Response:
        open_project(project_id)
        return JSONResponse(store.note_versions(project_id))

    @app.get("/api/projects/{project_id}/notes/versions/{number}")
    async def note_version(project_id: str, number: int) -> Response:
        refuse_unknown_version(project_id, number)
        return JSONResponse(shown_notes(store.note_version(project_id, number)))

    @app.post("/api/projects/{project_id}/notes/versions/{number}/restore")
    async def restore_notes(project_id: str, number: int, body: AsShown) -> Response:
        refuse_unknown_version(project_id, number)
        open_as_shown(project_id, body)
        page = store.restore_notes(project_id, number)
        engine.stop_outside(project_id=project_id)
        return JSONResponse(shown_notes(page))

    # Where the person left off in it

    @app.get("/api/projects/{project_id}/catch-up")
    async def catch_up(project_id: str) -> Response:
        open_project(project_id)
        return JSONResponse(left_off(store, project_id))

    @app.get("/api/projects/{project_id}/changes")
    async def changes(project_id: str) -> Response:
        """Apart from the rest, because reading the files and asking git can take long."""
        open_project(project_id)
        question = store.last_question(project_id)
        since = question and question["created_at"]
        with _missing_is_404(KeyError):
            return JSONResponse({"since": since, "places": await projects.changes(project_id, since) if since else []})

    @app.post("/api/projects/{project_id}/recap")
    async def recap(project_id: str, body: ByModel) -> Response:
        open_project(project_id)
        with _missing_is_404(KeyError):
            return JSONResponse({"text": await drafter.recap(project_id, body.model), "model": body.model})

    @app.delete("/api/projects/{project_id}/recap")
    async def stop_recap(project_id: str) -> Response:
        open_project(project_id)
        await drafter.stop_recap(project_id)
        return Response(status_code=204)

    @app.post("/api/folders/pick")
    async def pick_folder() -> Response:
        return JSONResponse({"path": await window.ask()})

    # Chats

    def open_chat(chat_id: str) -> dict:
        chat = store.get_chat(chat_id)
        if chat is None:
            raise HTTPException(404)
        return chat

    def shown_message(message: dict) -> dict:
        return {**message, "sent_out": store.sent_out(message["id"]) if message["role"] == "assistant" else 0}

    def shown_chat(chat_id: str) -> dict:
        chat = open_chat(chat_id)
        return {**chat, "messages": [shown_message(message) for message in chat["messages"]]}

    async def shown_events(events: AsyncIterator[dict]) -> AsyncIterator[dict]:
        async for event in events:
            if event["kind"] == "end":
                event = {**event, "data": shown_message(event["data"])}
            yield event

    @app.get("/api/chats")
    async def list_chats() -> Response:
        return JSONResponse(store.list_chats())

    @app.post("/api/chats")
    async def create_chat(body: NewChat | None = None) -> Response:
        body = body or NewChat()
        if body.project_id is not None:
            open_project(body.project_id)
        if body.public:
            refuse_if_private(body.project_id)
        return JSONResponse(shown_chat(store.create_chat(body.project_id, body.public)["id"]), 201)

    @app.get("/api/chats/{chat_id}")
    async def get_chat(chat_id: str) -> Response:
        return JSONResponse(shown_chat(chat_id))

    @app.patch("/api/chats/{chat_id}")
    async def change_chat(chat_id: str, changes: Changes) -> Response:
        chat = open_chat(chat_id)
        moved = "project_id" in changes.model_fields_set
        if moved:       # what can fail comes first, so that a refusal changes nothing
            if changes.project_id is not None:
                open_project(changes.project_id)
            if any(message["state"] in RUNNING for message in chat["messages"]):
                raise Refused("busy", STILL_ANSWERING)
        if changes.active_leaf is not None:
            with _missing_is_404(ValueError):
                store.set_leaf(chat_id, changes.active_leaf)
        if moved:
            store.move_chat(chat_id, changes.project_id)
            engine.stop_outside(chat_id=chat_id)
            await drafter.stop_if_gone()
        if changes.title is not None:
            store.rename_chat(chat_id, changes.title.strip())
        return JSONResponse(shown_chat(chat_id))

    @app.put("/api/chats/{chat_id}/privacy")
    async def set_chat_privacy(chat_id: str, body: ChatPrivacy, request: Request) -> Response:
        chat = store.chat_row(chat_id)
        if chat is None:
            raise HTTPException(404)
        if not body.public:
            store.make_chat_private(chat_id)
            engine.stop_outside(chat_id=chat_id)
        elif not _at_desktop(request):
            return problem(403, "desktop_only", DESKTOP_ONLY)
        else:
            refuse_if_private(chat["project_id"])
            try:
                store.release_chat(chat_id, seen=body.seen)
            except ChatBusy:
                raise Refused("busy", STILL_ANSWERING) from None
            except ChatChanged:
                raise Refused("chat_changed", CHAT_CHANGED) from None
        return JSONResponse(shown_chat(chat_id))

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
        finally:
            engine.stop_outside(chat_id=chat_id)        # one that began while the others were stopped
            await drafter.stop_if_gone()
        return Response(status_code=204)

    # A draft of notes from a chat

    def refuse_unknown_chat(chat_id: str) -> None:
        if store.chat_row(chat_id) is None:
            raise HTTPException(404)

    @app.post("/api/chats/{chat_id}/draft")
    async def start_draft(chat_id: str, body: ByModel) -> Response:
        with _missing_is_404(KeyError):
            return JSONResponse(drafter.start(chat_id, body.model), 202)

    @app.get("/api/chats/{chat_id}/draft")
    async def get_draft(chat_id: str) -> Response:
        refuse_unknown_chat(chat_id)
        return JSONResponse(drafter.shown(chat_id))

    @app.delete("/api/chats/{chat_id}/draft")
    async def drop_draft(chat_id: str, at: str | None = None) -> Response:
        """`at` is that of the draft the page shows: another window can have started the next one."""
        refuse_unknown_chat(chat_id)
        await drafter.stop(chat_id, at)
        return Response(status_code=204)

    @app.post("/api/chats/{chat_id}/draft/save")
    async def save_draft(chat_id: str, body: PickedLines) -> Response:
        if project_id := open_chat(chat_id)["project_id"]:
            open_as_shown(project_id, body)
        with _missing_is_404(KeyError):
            saved, removed = drafter.save(chat_id, [line.model_dump() for line in body.lines])
        if removed:
            engine.stop_outside(project_id=project_id)
        return JSONResponse({"saved": saved, "removed": removed})

    # Messages

    @app.post("/api/chats/{chat_id}/messages")
    async def send(chat_id: str, ask: Question) -> Response:
        if len(ask.text) > MAX_TEXT:
            return problem(413, "too_large", TOO_LONG)
        with _missing_is_404(KeyError):
            has_key = await engine.scan(ask.model, ask.text)
            sent = engine.send(chat_id, ask.parent_id, ask.text, ask.model, ask.think, ask.request_id, ask.follow,
                               ask.files(), has_key)
        return JSONResponse({name: shown_message(message) for name, message in sent.items()})

    @app.post("/api/messages/{message_id}/retry")
    async def retry(message_id: str, ask: Ask) -> Response:
        with _missing_is_404(KeyError):
            has_key = await engine.scan(ask.model, message_id=message_id)
            reply = engine.retry(message_id, ask.model, ask.think, ask.request_id, ask.files(), has_key)
        return JSONResponse(shown_message(reply))

    @app.post("/api/messages/{message_id}/stop")
    async def stop(message_id: str) -> Response:
        with _missing_is_404(KeyError):
            message = await engine.stop(message_id)
        return JSONResponse(shown_message(message))

    @app.get("/api/messages/{message_id}/events")
    async def events(message_id: str, request: Request) -> Response:
        seen = request.headers.get("last-event-id", "")
        after = int(seen) if seen.isascii() and seen.isdigit() and len(seen) < 19 else 0
        with _missing_is_404(KeyError):
            return StreamingResponse(_event_lines(shown_events(engine.follow(message_id, after))),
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


def _add_error_replies(app: FastAPI, store: Store) -> None:
    """In our shape, and never with the input, which FastAPI's own reply to a bad body quotes."""

    @app.exception_handler(HTTPException)
    async def refused_by_the_framework(request: Request, exc: HTTPException) -> Response:
        if exc.status_code == 404:
            return problem(404, "not_found", GONE)
        if exc.status_code >= 500:
            return problem(exc.status_code, "failed", WENT_WRONG)
        return problem(exc.status_code, "bad_request", "The app could not read that request.")

    @app.exception_handler(RequestValidationError)
    async def bad_request(request: Request, exc: RequestValidationError) -> Response:
        return problem(422, "bad_request", "The app could not read that request.")

    @app.exception_handler(Refused)
    async def refused(request: Request, exc: Refused) -> Response:
        return problem(409, exc.code, exc.message)

    @app.exception_handler(NoteRefused)
    async def note_refused(request: Request, exc: NoteRefused) -> Response:
        return problem(422 if exc.code in ("empty", "too_long") else 409, exc.code, exc.message)

    @app.exception_handler(PairRefused)
    async def not_paired(request: Request, exc: PairRefused) -> Response:
        return problem(403, exc.code, exc.message)

    @app.exception_handler(PlaceProblem)
    async def bad_place(request: Request, exc: PlaceProblem) -> Response:
        return JSONResponse({"code": exc.code, "message": exc.message, "place": exc.place}, 422)

    @app.exception_handler(Ended)
    async def closing(request: Request, exc: Ended) -> Response:
        """Reading the files of a project also ends when it is deleted."""
        project_id = request.path_params.get("project_id")
        if project_id is not None and store.project(project_id) is None:
            return problem(404, "not_found", GONE)
        return problem(503, "closing", CLOSING)

    @app.exception_handler(ServerError)
    async def model_server(request: Request, exc: ServerError) -> Response:
        return problem(409, exc.code, str(exc))


def _at_desktop(request: Request) -> bool:
    return request.state.device["kind"] == DESKTOP


def _checked(number: int, place: Place, is_kept: bool, before: list[tuple[str, Path]], data_dir: Path) -> Path:
    """The place's folder. One the project keeps as it is may be gone, as on a drive that is off: the refresh tells.
    The project's folder may also be one of its repos: its tracked files are then the repo's."""
    try:
        folder = Path(place.path) if is_kept else check_place(place.kind, place.path, data_dir)
    except PlaceRefused as refused:
        raise PlaceProblem(number, refused.code, refused.message) from None
    if any(kind == place.kind and _same(folder, other) for kind, other in before):
        raise PlaceProblem(number, "twice", TWICE)
    return folder


def _place_names(typed: list[str | None], folders: list[str]) -> list[str]:
    """A name for each place, each another one. Those that were typed go first, so that a folder's name gives way."""
    names, taken = [""] * len(typed), set()
    for index in sorted(range(len(typed)), key=lambda index: typed[index] is None):
        name = typed[index]
        if name is None:
            name = folders[index][:MAX_PROJECT_NAME]
            name = _tidy(name, MAX_PROJECT_NAME) if _is_readable(name) else "folder"     # it must pass when sent back
        first, count = name, 1
        while name.casefold() in taken:
            count += 1
            name = f"{first[:MAX_PROJECT_NAME - len(f' {count}')]} {count}"
        taken.add(name.casefold())
        names[index] = name
    return names


def _shown(project: dict) -> str:
    """Stands for the words of the project that making it public releases. The page sends it back, which tells whether
    they are still the ones the person read."""
    words = json.dumps([project[name] for name in ("name", "topic", "instructions")])
    return hashlib.sha256(words.encode()).hexdigest()


def _took_back(before: dict, now: dict) -> bool:
    """Whether something an answer may have been made from is no longer in the project. Another name for a place, or
    one more, takes nothing back."""
    def read(project: dict) -> set[tuple]:
        return {tuple(place[name] for name in ("id", "kind", "path", "data_files")) for place in project["places"]}

    return any(now[name] != before[name] for name in ("name", "topic", "instructions")) or not read(before) <= read(now)


def _tidy(name: str, most: int) -> str:
    """The name in one line. ValueError when it is too long, or holds what cannot be seen."""
    name = " ".join(name.split())
    if len(name) > most or not _is_readable(name):
        raise ValueError("not a name")
    return name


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
