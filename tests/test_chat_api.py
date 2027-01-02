"""The chat app's routes and the locks around them, and one start of the whole app."""
import asyncio
import io
import json
import logging
import os
import signal
import socket
import sqlite3
import stat
import subprocess
import sys
import threading
import time
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode

import httpx
import psutil
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
from starlette.routing import Route

import fake_model
from assistant.cards import load_cards
from assistant.chat import api, locks as chat_locks, pick_folder, run, secrets_scan
from assistant.chat import engine as chat_engine, remote as chat_remote
from assistant.chat.add_model import Adder, Places
from assistant.chat.drafter import Drafter
from assistant.chat.engine import Engine
from assistant.chat.locks import Locks
from assistant.chat.models import find_models
from assistant.chat.notes import MESSAGES
from assistant.chat.outside import Outside
from assistant.chat.pick_folder import FolderWindow
from assistant.chat import projects as chat_projects
from assistant.chat.projects import Projects
from assistant.chat.remote import Remote
from assistant.chat.server import ModelServer, ServerError
from assistant.chat.store import RUNNING, Store, StoreError
from assistant.client import AsyncChatClient
from assistant.config import ChatSettings

ROOT = Path(__file__).resolve().parents[1]
FAKE = [sys._base_executable, str(Path(__file__).with_name("fake_llama_swap.py"))]     # see test_chat_server.py
GEMMA = "gemma-4-e4b"
HOST = "127.0.0.1:8770"
HOME = f"http://{HOST}"
CHANGE = {"Origin": HOME, "Content-Type": "application/json"}
PAGE = "X-Local-Chat-Page"
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
SIGN_IN = "Start the chat on your PC to sign in here."
SECRET = "my secret question"
LITE = "gemini-3.5-flash-lite"
GOOGLE_KEY = "AIza" + "k3Y" * 12        # put together here, so that no scanner trips over this file

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def no_real_machine(monkeypatch):
    """No graphics card is asked, the bench's server is off, and on Windows nothing is read from or put in the real
    Startup folder and nothing keeps the PC awake. test_chat_remote.py uses this too."""
    monkeypatch.setattr(chat_engine, "gpu_snapshot", lambda: None)
    monkeypatch.setattr(chat_remote, "_startup_folder", lambda: None)
    monkeypatch.setattr(chat_remote, "_set_execution_state", lambda flags: True)
    connections = psutil.net_connections
    monkeypatch.setattr(psutil, "net_connections",
                        lambda kind: [c for c in connections(kind) if not c.laddr or c.laddr.port != 1234])


@pytest.fixture
def store(tmp_path):
    opened = Store(tmp_path / "chat.db")
    yield opened
    opened.close()


@pytest.fixture
def catalog(tmp_path):
    cards = load_cards(ROOT / "model_cards")
    folder = tmp_path / "models"
    folder.mkdir()
    for card in cards.values():
        (folder / card.file).write_bytes(b"x")
    return find_models(cards, tmp_path / "vault", {}, folder)


@pytest.fixture
def page(tmp_path):
    folder = tmp_path / "dist"
    (folder / "assets").mkdir(parents=True)
    (folder / "index.html").write_text("<!doctype html><title>Local chat</title>", encoding="utf-8")
    (folder / "manifest.webmanifest").write_text("{}", encoding="utf-8")
    (folder / "assets" / "index-abc.js").write_text("1", encoding="utf-8")
    (tmp_path / "outside.txt").write_text("outside", encoding="utf-8")
    return folder


def no_adder(engine):
    """Adding models is tested in test_chat_add_model.py."""
    nowhere = Path("/nowhere")
    return Adder(engine, Places(nowhere, nowhere, nowhere, nowhere, nowhere), lambda: pytest.fail("read the cards"))


def no_tailscale(args, stderr):
    """The switch is tested in test_chat_remote.py."""
    raise FileNotFoundError


def window_that(code=""):
    """The folder window, with a script in its place."""
    return FolderWindow([sys._base_executable, "-c", f"import sys, time\n{code}"])


async def sign_in(client, link):
    """What a browser and the page do with the link: keep the cookie, and send the page key from then on."""
    reply = await client.get(link)
    assert reply.status_code == 303 and reply.headers["location"].startswith("/#key=")
    client.headers[PAGE] = reply.headers["location"].removeprefix("/#key=")
    return reply


class LoadedServer:
    """A model server in this process that has its model ready."""
    key = "the-server-key"
    base_url = "http://127.0.0.1:9/v1"      # nothing answers there

    def __init__(self):
        self.model = GEMMA

    async def loaded(self):
        return self.model

    async def ensure(self, model_id):
        self.model = model_id
        return 0.0

    async def unload(self):
        if self.model is None:
            raise ServerError("server_down")
        self.model = None


class Google:
    """Stands in for Gemini. Says "so far" and then waits for `go_on`, which is set unless a test clears it."""

    def __init__(self):
        self.asked, self.go_on, self.connected, self.reached = [], asyncio.Event(), asyncio.Event(), asyncio.Event()
        self.go_on.set()
        self.connected.set()            # a test clears it to stay before the first byte

    async def answer(self, request):
        self.reached.set()
        await self.connected.wait()
        await fake_model.start(request)
        self.asked.append(json.loads(request.content))
        return httpx.Response(200, content=self.pieces())

    async def pieces(self):
        for text in ("so far", ", so good"):
            yield b"data: " + json.dumps({"choices": [{"delta": {"content": text}}]}).encode() + b"\n\n"
            await self.go_on.wait()
        yield b"data: [DONE]\n\n"


@pytest.fixture
async def chat(store, catalog, page, tmp_path, anyio_backend, monkeypatch):
    """The app, its parts, and `open()` for a browser. `hold` keeps the model from answering."""
    monkeypatch.setattr(secrets_scan, "_OF_THIS_APP", ())       # what this PC has in its environment changes nothing
    settings, google = ChatSettings(data_dir=tmp_path / "data"), Google()
    outside = Outside(store, {"GEMINI_API_KEY": GOOGLE_KEY}, httpx.MockTransport(google.answer),
                      httpx.MockTransport(lambda request: httpx.Response(404)))
    projects = Projects(store, settings.data_dir, outside)
    engine = Engine(store, LoadedServer(), catalog, settings, projects, outside)
    drafter = Drafter(engine, store)
    window = window_that()
    hold = asyncio.Event()
    hold.set()

    async def model(request):
        await hold.wait()
        return httpx.Response(200, content=fake_model.sse({"content": "Hello you"}))

    await engine._client.close()
    engine._client = AsyncChatClient(engine.server.base_url, "", transport=httpx.MockTransport(model))
    clients, remotes = [], []

    def build(page_dir=page):
        locks = Locks(store, frozenset({HOST}), frozenset({HOME}))
        remote = Remote(ChatSettings(), store, locks, no_tailscale)
        remotes.append(remote)
        app = api.create_app(engine, store, locks, no_adder(engine), remote, projects, drafter, window,
                             page_dir)
        return SimpleNamespace(app=app, locks=locks, remote=remote)

    async def open_browser(built, signed_in=True):
        client = httpx.AsyncClient(transport=httpx.ASGITransport(built.app), base_url=HOME)
        clients.append(client)
        if signed_in:
            await sign_in(client, built.locks.new_link())
        return client

    built = build()
    yield SimpleNamespace(**vars(built), engine=engine, store=store, projects=projects, window=window, hold=hold,
                          google=google, build=build,
                          open=lambda other=built, **how: open_browser(other, **how))
    for client in clients:
        await client.aclose()
    for remote in remotes:
        await remote.close()
    window.close()
    await engine.close()
    await projects.close()
    await outside.close()


@pytest.fixture
async def browser(chat):
    """Signed in, and sending what the page's own script sends with a change."""
    client = await chat.open()

    async def change(method, path, body=None, **headers):
        content = None if body is None else json.dumps(body)
        return await client.request(method, path, content=content, headers={**CHANGE, **headers})
    client.change = change
    return client


def question(text="hello", parent=None, request="r1", **changes):
    return {"text": text, "parent_id": parent, "model": GEMMA, "think": False, "request_id": request, **changes}


def problem(reply):
    assert set(reply.json()) == {"code", "message"}
    return reply.status_code, reply.json()["code"]


async def new_chat(browser):
    return (await browser.change("POST", "/api/chats")).json()["id"]


async def ask(browser, chat_id, *args, **kwargs):
    reply = await browser.change("POST", f"/api/chats/{chat_id}/messages", question(*args, **kwargs))
    assert reply.status_code == 200, reply.text
    return reply.json()


def parsed(stream):
    """The events of a stream as (id, kind, data), and whether it had a comment."""
    events = []
    for block in stream.split("\n\n")[:-1]:
        if not block.startswith(":"):
            fields = dict(line.split(": ", 1) for line in block.split("\n"))
            events.append((int(fields["id"]), fields["event"], json.loads(fields["data"])))
    return events


async def events_of(browser, message_id, **headers):
    reply = await browser.get(f"/api/messages/{message_id}/events", headers=headers)
    assert reply.status_code == 200 and reply.headers["content-type"].startswith("text/event-stream")
    return parsed(reply.text)


async def until(condition, within=10.0):
    async with asyncio.timeout(within):
        while not condition():
            await asyncio.sleep(0.01)


def all_routes(app):
    """Every (method, address) the app has, with x for each part that varies."""
    grouped = [type(route).__name__ for route in app.routes if not isinstance(route, Route)]
    assert not grouped, (f"{grouped}: the locks know single routes only. Add each with @app.get and so on, not with "
                         "include_router or mount, and decide in test_chat_remote_door.py who may use it.")
    found = []
    for route in app.routes:
        path = route.path.replace("{path:path}", "x")
        for name in route.param_convertors:
            path = path.replace(f"{{{name}}}", "x")
        found += [(method, path) for method in route.methods]
    return found


# -- signing in -----------------------------------------------------------------------


async def test_link_works_once(chat):
    browser = await chat.open(signed_in=False)
    link = chat.locks.new_link()
    assert link.startswith(f"{HOME}/start?t=")
    reply = await browser.get(link)
    assert reply.status_code == 303 and "local_chat" in browser.cookies
    path, _, key = reply.headers["location"].partition("#key=")
    assert path == "/" and len(key) >= 43 and key not in str(browser.cookies)
    assert (await browser.get("/")).status_code == 200
    assert problem(await browser.get(link)) == (403, "refused")
    other = await chat.open(signed_in=False)
    assert problem(await other.get(link)) == (403, "refused") and not other.cookies
    for wrong in ("/start", "/start?t=", "/start?t=%C3%A9%FF"):
        assert problem(await other.get(wrong)) == (403, "refused")


async def test_link_expires(chat, monkeypatch):
    link = chat.locks.new_link()
    monkeypatch.setattr(chat_locks, "LINK_S", 0)
    browser = await chat.open(signed_in=False)
    assert problem(await browser.get(link)) == (403, "refused")
    assert chat.locks._links == {}


async def test_cookie_flags(chat):
    browser = await chat.open(signed_in=False)
    cookie = (await browser.get(chat.locks.new_link())).headers["set-cookie"].lower().split("; ")
    assert cookie[0].startswith("local_chat=")
    assert set(cookie[1:]) == {"httponly", "samesite=strict", "path=/", "max-age=34560000"}


async def test_cookie_works_after_a_restart(chat):
    browser = await chat.open()
    after = await chat.open(chat.build(), signed_in=False)
    after.cookies, after.headers[PAGE] = browser.cookies, browser.headers[PAGE]
    assert (await after.get("/api/chats")).status_code == 200


async def test_a_signed_in_browser_stays_one_device(chat, browser):
    before, old_key = browser.cookies["local_chat"], browser.headers[PAGE]
    await sign_in(browser, chat.locks.new_link())
    assert browser.cookies["local_chat"] == before and browser.headers[PAGE] != old_key
    assert (await browser.get("/api/chats")).status_code == 200
    assert problem(await browser.get("/api/chats", headers={PAGE: old_key})) == (401, "signed_out")
    assert [device["name"] for device in chat.store.list_devices()] == ["Browser on this PC"]


async def test_removed_device_is_refused(chat, browser):
    other = await chat.open()
    devices = (await browser.get("/api/devices")).json()
    assert [device["this_device"] for device in devices] == [True, False]
    assert all(set(device) == {"id", "name", "kind", "created_at", "last_seen", "this_device"} for device in devices)
    assert (await browser.change("DELETE", f"/api/devices/{devices[1]['id']}")).status_code == 204
    assert problem(await other.get("/api/chats")) == (401, "signed_out")
    assert (await browser.get("/api/chats")).status_code == 200


async def test_local_link_needs_the_control_token(chat):
    client = await chat.open(signed_in=False)
    control = {"X-Local-Control": chat.locks.control}
    reply = await client.post("/local/link", headers=control)
    assert reply.status_code == 200 and (await client.get(reply.json()["url"])).status_code == 303
    for headers in ({}, {"X-Local-Control": "wrong"}, {**control, "Origin": HOME}, {**control, "Host": "evil.test"}):
        assert problem(await client.post("/local/link", headers=headers)) == (403, "refused")


# -- the locks -------------------------------------------------------------------------


async def test_no_cookie_no_answer(chat):
    """Walks the routes, so one that is added later cannot be forgotten."""
    client = await chat.open(signed_in=False)
    routes = all_routes(chat.app)
    assert len(routes) >= 22 and ("GET", "/x") in routes and ("GET", "/api/messages/x/events") in routes
    keyless = {("GET", "/start"), ("POST", "/local/link")}      # these need a secret of their own
    for method, path in [*routes, ("GET", "/manifest.webmanifest"), ("GET", "/assets/index-abc.js")]:
        reply = await client.request(method, path, headers=CHANGE)
        assert problem(reply) == ((403, "refused") if (method, path) in keyless else (401, "signed_out")), path
    client.cookies.set("local_chat", "wrong")
    assert problem(await client.get("/api/status")) == (401, "signed_out")
    assert (await client.get("/api/status")).json()["message"] == SIGN_IN
    page = await client.get("/")
    assert page.status_code == 401 and page.headers["content-type"].startswith("text/html")
    assert SIGN_IN in page.text and "<script" not in page.text


async def test_the_cookie_alone_does_not_open_the_api(chat, browser):
    """Every other web server on 127.0.0.1 is sent the cookie too: browsers do not separate cookies by port."""
    other, key = await chat.open(), browser.headers.pop(PAGE)
    for headers in ({}, {PAGE: ""}, {PAGE: "wrong"}, {PAGE: "\u00e9".encode("latin-1")}, {PAGE: other.headers[PAGE]}):
        for method, path in all_routes(chat.app):
            if path not in ("/start", "/local/link", "/x"):
                reply = await browser.request(method, path, headers=[*CHANGE.items(), *headers.items()])
                assert problem(reply) == (401, "signed_out") and reply.json()["message"] == SIGN_IN, path
    for path in ("/", "/manifest.webmanifest", "/assets/index-abc.js"):     # the page can only send it once it is there
        assert (await browser.get(path)).status_code == 200
    stranger = await chat.open(signed_in=False)
    assert problem(await stranger.get("/api/chats", headers={PAGE: key})) == (401, "signed_out")
    assert (await browser.get("/api/chats", headers={PAGE: key})).status_code == 200


@pytest.mark.parametrize("site, files, routes", [
    (None, 200, 200), ("same-origin", 200, 200), ("none", 200, 403), ("same-site", 403, 403), ("cross-site", 403, 403),
    ("", 403, 403)])
async def test_other_sites_are_refused(chat, browser, site, files, routes):
    """Another port on 127.0.0.1 is "same-site". "none" is an address a person or another program opened."""
    headers = {} if site is None else {"Sec-Fetch-Site": site}
    assert [(await browser.get(path, headers=headers)).status_code
            for path in ("/", "/assets/index-abc.js", "/api/chats", "/api/nothing")] == [
                files, files, routes, 404 if routes == 200 else 403]
    assert (await browser.get(chat.locks.new_link(), headers=headers)).status_code == (303 if files == 200 else 403)


@pytest.mark.parametrize("host", ["localhost:8770", "evil.test", "127.0.0.1:9999", "127.0.0.1", ""])
async def test_wrong_host_is_refused(chat, browser, host):
    for path in ("/", "/api/chats", "/start"):
        assert problem(await browser.get(path, headers={"Host": host})) == (403, "refused")
    assert problem(await browser.change("POST", "/api/chats", Host=host)) == (403, "refused")


async def test_two_hosts_are_refused(chat, browser):
    headers = [("Host", HOST), ("Host", "evil.test")]
    assert problem(await browser.get("/api/chats", headers=headers)) == (403, "refused")


@pytest.mark.parametrize("origin", [None, "null", "http://localhost:8770", "https://127.0.0.1:8770", "http://evil.test"])
async def test_wrong_or_missing_origin_cannot_change(chat, browser, origin):
    headers = {"Content-Type": "application/json", **({"Origin": origin} if origin else {})}
    chat_id = await new_chat(browser)
    for method, path in all_routes(chat.app):
        if method != "GET" and path != "/local/link":
            assert problem(await browser.request(method, path, headers=headers)) == (403, "refused"), path
    assert problem(await browser.delete(f"/api/chats/{chat_id}", headers=headers)) == (403, "refused")
    assert chat.store.get_chat(chat_id)
    assert (await browser.get("/api/chats", headers=headers)).status_code == (403 if origin else 200)


@pytest.mark.parametrize("kind", ["text/plain", "application/x-www-form-urlencoded", "", "application/jsonx"])
async def test_change_needs_json(chat, browser, kind):
    reply = await browser.change("POST", "/api/chats", {}, **{"Content-Type": kind})
    assert problem(reply) == (415, "not_json") and chat.store.list_chats() == []
    assert (await browser.change("POST", "/api/chats", **{"Content-Type": "application/json; charset=utf-8"})
            ).status_code == 201


async def test_web_sockets_are_refused(chat):
    sent = []

    async def send(message):
        sent.append(message)
    await chat.app({"type": "websocket", "path": "/api/status", "headers": []}, None, send)
    assert sent == [{"type": "websocket.close", "code": 1008}]


async def test_headers_on_every_reply(chat, browser, monkeypatch):
    stranger = await chat.open(signed_in=False)
    monkeypatch.setattr(chat.store, "list_chats", lambda: 1 / 0)
    replies = [await browser.get("/"), await browser.get("/assets/index-abc.js"), await browser.get("/api/status"),
               await browser.get("/api/chats"), await browser.get("/nowhere"), await stranger.get("/"),
               await stranger.get(chat.locks.new_link()), await browser.get("/", headers={"Host": "evil.test"}),
               await browser.change("POST", "/api/chats", **{"Content-Type": "text/plain"}),
               await browser.change("PUT", "/api/chats"), await browser.change("POST", "/api/models/free")]
    assert [r.status_code for r in replies] == [200, 200, 200, 500, 404, 401, 303, 403, 415, 405, 202]
    for reply in replies:
        assert reply.headers["content-security-policy"] == CSP
        assert reply.headers["x-content-type-options"] == "nosniff"
        assert reply.headers["referrer-policy"] == "no-referrer"
        assert reply.headers["cross-origin-resource-policy"] == "same-origin"
    assert [r.headers["cache-control"] for r in replies] == [
        "no-cache", "private, max-age=31536000, immutable", *["no-store"] * 9]


async def test_no_api_docs(browser):
    for path in ("/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"):
        assert problem(await browser.get(path)) == (404, "not_found")


async def test_no_telemetry(chat, monkeypatch):
    """FastAPI would otherwise hand each request, with the link's token, to whatever tracer is registered."""
    trace = pytest.importorskip("opentelemetry.trace")
    traced = []

    class Tracer(trace.NoOpTracer):
        def start_span(self, name, *args, **kwargs):
            traced.append(name)
            return super().start_span(name, *args, **kwargs)

    class Provider(trace.TracerProvider):
        def get_tracer(self, *args, **kwargs):
            return Tracer()
    monkeypatch.setattr(trace, "_TRACER_PROVIDER", Provider())      # the setter works only once in a process
    monkeypatch.setenv("FASTAPI_OTEL_AUTO_CONFIGURE", "true")
    plain = api.FastAPI()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(plain), base_url=HOME) as client:
        await client.get("/")
    assert traced                   # so the tracer does see an app that leaves telemetry on
    traced.clear()
    built = chat.build()
    await (await chat.open(built)).get("/api/chats")
    assert traced == [] and not built.app._native_telemetry.config["auto_configure"]


async def test_key_never_leaves(chat, browser, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    link = chat.locks.new_link()
    page_keys = [browser.headers[PAGE]]
    stranger = await chat.open(signed_in=False)
    chat_id = await new_chat(browser)
    reply_id = (await ask(browser, chat_id))["reply"]["id"]
    page_keys.append((await sign_in(stranger, link)).headers["location"].partition("#key=")[2])
    replies = [await stranger.get(link), await stranger.get("/"), await stranger.get("/api/devices")]
    replies += [await browser.get(f"/api/messages/{reply_id}/events")]
    replies += [await browser.request(method, path.replace("/x", f"/{chat_id}", 1), headers=CHANGE)
                for method, path in all_routes(chat.app) if path not in ("/start", "/local/link")]
    for reply in replies:
        seen = reply.text + str(reply.headers.raw)
        for secret in (chat.engine.server.key, link.partition("t=")[2], chat.locks.control, *page_keys):
            assert secret not in seen
    logged = "".join(capfd.readouterr()) + "".join(record.getMessage() for record in caplog.records
                                                   if record.name != "httpx")      # the test's own client
    assert not any(secret in logged for secret in (*page_keys, link.partition("t=")[2]))


# -- errors ----------------------------------------------------------------------------


async def test_huge_message_is_refused(chat, browser):
    chat_id = await new_chat(browser)
    path = f"/api/chats/{chat_id}/messages"
    assert problem(await browser.change("POST", path, question("x" * 400_001))) == (413, "too_large")
    assert problem(await browser.change("POST", path, question("x" * 2_000_001))) == (413, "too_large")
    assert chat.store.get_chat(chat_id)["messages"] == []
    # Within the limit, it is the model's window that decides.
    assert problem(await browser.change("POST", path, question("x" * 400_000))) == (409, "too_long")


async def test_a_long_question_for_gemini_is_scanned_for_keys_first(chat, browser):
    chat_id = await new_chat(browser)
    chat.engine.outside = SimpleNamespace(ready=True)
    asked = {**question("AKIA" + "A" * 16 + " word" * 20_000), "model": "gemini-3.5-flash-lite"}
    assert problem(await browser.change("POST", f"/api/chats/{chat_id}/messages", asked)) == (409, "cloud_private")
    project = chat.store.set_project_privacy(chat.store.create_project("P", "", "", [])["id"], True)["id"]
    public = chat.store.create_chat(project, public=True)["id"]
    assert problem(await browser.change("POST", f"/api/chats/{public}/messages", asked)) == (409, "cloud_key_found")
    assert chat.store.get_chat(chat_id)["messages"] == chat.store.get_chat(public)["messages"] == []
    _, reply = chat.store.add_turn(public, None, asked["text"], {"model": GEMMA}, "old", "cloud")
    chat.store.finish(reply["id"], "error")
    again = {"model": asked["model"], "think": False, "request_id": "again"}
    assert problem(await browser.change("POST", f"/api/messages/{reply['id']}/retry", again)) == (
        409, "cloud_key_found")


async def test_body_limit_counts_what_arrives(chat, browser):
    """Content-Length can be missing or wrong. Reading stops at the limit."""
    given = []

    async def endless():
        while True:
            given.append(1)
            yield b" " * 100_000
    reply = await browser.post("/api/chats", content=endless(), headers={**CHANGE, "Content-Length": "2"})
    assert problem(reply) == (413, "too_large") and len(given) <= 22


async def test_bad_ids_are_404(chat, browser):
    chat_id = await new_chat(browser)
    other = await ask(browser, await new_chat(browser))
    again = {"model": GEMMA, "think": False, "request_id": "r2"}
    for method, path, body in [
        ("GET", "/api/chats/x", None), ("PATCH", "/api/chats/x", {"title": "t"}), ("DELETE", "/api/chats/x", None),
        ("POST", "/api/chats/x/messages", question(request="r3")),
        ("POST", f"/api/chats/{chat_id}/messages", question(request="r4", parent="x")),
        ("POST", f"/api/chats/{chat_id}/messages", question(request="r5", parent=other["reply"]["id"])),
        ("PATCH", f"/api/chats/{chat_id}", {"title": "t", "active_leaf": other["reply"]["id"]}),
        ("POST", "/api/messages/x/retry", again), ("POST", f"/api/messages/{other['user']['id']}/retry", again),
        ("POST", "/api/messages/x/stop", None), ("GET", "/api/messages/x/events", None),
        ("DELETE", "/api/devices/x", None),
    ]:
        reply = await browser.change(method, path, body)
        assert problem(reply) == (404, "not_found"), (method, path)
        assert reply.json()["message"] == "That is not here any more."
    assert chat.store.get_chat(chat_id)["title"] == "New chat"


@pytest.mark.parametrize("body", [
    "{", "[]", "null", '"text"', "[" * 100_000, "\udcff",
    json.dumps(question(SECRET, think="yes")), json.dumps(question(SECRET, request="")),
    json.dumps(question(SECRET, mark="cloud")), json.dumps(question(SECRET + "\ud800")),
    json.dumps({"text": SECRET}),
])
async def test_bad_request_does_not_quote_the_input(chat, browser, body):
    path = f"/api/chats/{await new_chat(browser)}/messages"
    reply = await browser.post(path, content=body.encode("utf-8", "surrogateescape"), headers=CHANGE)
    assert reply.status_code in (400, 422) and problem(reply)[1] == "bad_request"
    assert SECRET not in reply.text and "detail" not in reply.text


async def test_refusals_are_409(chat, browser):
    chat_id = await new_chat(browser)
    path = f"/api/chats/{chat_id}/messages"
    assert problem(await browser.change("POST", path, question(" "))) == (409, "empty")
    assert problem(await browser.change("POST", "/api/models/nope/load")) == (409, "unknown_model")
    assert (await browser.change("POST", "/api/models/free")).status_code == 202
    assert problem(await browser.change("POST", "/api/models/free")) == (409, "server_down")


async def test_a_stale_follow_up_is_refused_and_an_edit_is_not(chat, browser):
    chat_id = await new_chat(browser)
    path = f"/api/chats/{chat_id}/messages"
    sent = await ask(browser, chat_id, follow=True)
    await events_of(browser, sent["reply"]["id"])
    assert problem(await browser.change("POST", path, question("other", request="r2", follow=True))) == (409, "moved_on")
    assert (await ask(browser, chat_id, follow=True))["reply"]["id"] == sent["reply"]["id"]
    assert (await ask(browser, chat_id, "edited", request="r3"))["user"]["parent_id"] is None


async def test_a_step_from_an_old_page_does_not_hide_what_came_after(chat, browser):
    chat_id = await new_chat(browser)
    first = (await ask(browser, chat_id, follow=True))["reply"]["id"]
    await events_of(browser, first)
    second = (await ask(browser, chat_id, "more", request="r2", parent_id=first, follow=True))["reply"]["id"]
    await events_of(browser, second)
    shown = (await browser.change("PATCH", f"/api/chats/{chat_id}", {"active_leaf": first})).json()
    assert (shown["active_leaf"], len(shown["messages"])) == (second, 4)
    third = await ask(browser, chat_id, "and more", request="r3", parent_id=shown["active_leaf"], follow=True)
    assert third["user"]["parent_id"] == second


async def test_errors_are_logged_without_their_text(chat, browser, monkeypatch, caplog, capfd):
    def fail(*args):
        raise RuntimeError(SECRET)
    for name in ("create_chat", "device_for"):          # in a route, and in the lock itself
        monkeypatch.setattr(chat.store, name, fail)
        with caplog.at_level(logging.DEBUG):
            reply = await browser.change("POST", "/api/chats")
        assert problem(reply) == (500, "failed")
        assert reply.json()["message"] == "Something went wrong in the app."
        monkeypatch.undo()
    assert "RuntimeError in the chat app" in caplog.text
    assert SECRET not in caplog.text + "".join(capfd.readouterr())


# -- chats, messages and models ----------------------------------------------------------


async def test_a_chat_from_start_to_end(chat, browser):
    made = await browser.change("POST", "/api/chats")
    chat_id = made.json()["id"]
    assert made.status_code == 201 and made.json()["messages"] == []
    sent = await ask(browser, chat_id, "Hi there")
    assert (await ask(browser, chat_id, "Hi there"))["reply"]["id"] == sent["reply"]["id"]      # pressed twice
    events = await events_of(browser, sent["reply"]["id"])
    assert events[-1][1:] == ("end", {**chat.store.path_to(sent["reply"]["id"])[-1], "sent_out": 0})
    assert events[-1][2]["content"] == "Hello you"

    again = {"model": GEMMA, "think": False, "request_id": "r2"}
    retried = (await browser.change("POST", f"/api/messages/{sent['reply']['id']}/retry", again)).json()
    await events_of(browser, retried["id"])
    shown = (await browser.get(f"/api/chats/{chat_id}")).json()
    assert (shown["title"], shown["active_leaf"], len(shown["messages"])) == ("Hi there", retried["id"], 3)

    changes = {"title": " Greetings ", "active_leaf": sent["reply"]["id"]}
    changed = (await browser.change("PATCH", f"/api/chats/{chat_id}", changes)).json()
    assert (changed["title"], changed["active_leaf"]) == ("Greetings", sent["reply"]["id"])
    assert problem(await browser.change("PATCH", f"/api/chats/{chat_id}", {"title": "  "})) == (422, "bad_request")
    assert [c["title"] for c in (await browser.get("/api/chats")).json()] == ["Greetings"]

    gone = await browser.change("DELETE", f"/api/chats/{chat_id}")
    assert (gone.status_code, gone.text) == (204, "") and chat.store.list_chats() == []


async def test_delete_if_empty_keeps_a_chat_with_a_question(chat, browser):
    chat.hold.clear()
    empty, used = await new_chat(browser), await new_chat(browser)
    reply = (await ask(browser, used))["reply"]
    kept = await browser.change("DELETE", f"/api/chats/{used}?if_empty=1")
    assert problem(kept) == (409, "not_empty")
    assert (await chat.engine.status())["running"]["message_id"] == reply["id"]      # nor is its answer stopped
    assert (await browser.change("DELETE", f"/api/chats/{empty}?if_empty=1")).status_code == 204
    assert [row["id"] for row in chat.store.list_chats()] == [used]
    assert problem(await browser.change("DELETE", f"/api/chats/{empty}?if_empty=1")) == (404, "not_found")


async def test_events_resume_with_last_event_id(chat, browser):
    chat.hold.clear()
    reply = (await ask(browser, await new_chat(browser)))["reply"]
    whole = asyncio.create_task(events_of(browser, reply["id"]))
    rest = asyncio.create_task(events_of(browser, reply["id"], **{"Last-Event-ID": "1"}))
    odd = asyncio.create_task(events_of(browser, reply["id"], **{"Last-Event-ID": "x1"}))
    await asyncio.sleep(0.05)
    chat.hold.set()
    whole = await whole
    assert [number for number, _, _ in whole] == list(range(1, len(whole) + 1)) and len(whole) > 3
    assert await rest == whole[1:] and await odd == whole
    late = await events_of(browser, reply["id"], **{"Last-Event-ID": "2"})     # a browser that comes back after the end
    assert [kind for _, kind, _ in late] == ["end"]


async def test_quiet_stream_shows_it_is_alive(chat, browser, monkeypatch):
    monkeypatch.setattr(api, "BEAT_S", 0.02)
    chat.hold.clear()
    reply = (await ask(browser, await new_chat(browser)))["reply"]
    stream = asyncio.create_task(browser.get(f"/api/messages/{reply['id']}/events"))
    await asyncio.sleep(0.1)
    chat.hold.set()
    text = (await stream).text
    assert text.count(": still here\n\n") >= 2 and parsed(text)[-1][2]["content"] == "Hello you"


async def test_stop_and_delete_while_it_answers(chat, browser):
    chat.hold.clear()
    reply = (await ask(browser, await new_chat(browser)))["reply"]
    stopped = await browser.change("POST", f"/api/messages/{reply['id']}/stop")
    assert (stopped.status_code, stopped.json()["state"]) == (200, "stopped")

    chat_id = await new_chat(browser)
    reply = (await ask(browser, chat_id, request="r2"))["reply"]
    assert problem(await browser.change("POST", f"/api/messages/{reply['id']}/retry",
                                        {"model": GEMMA, "think": False, "request_id": "r3"})) == (409, "busy")
    stream = asyncio.create_task(events_of(browser, reply["id"]))
    await asyncio.sleep(0.02)
    assert (await browser.change("DELETE", f"/api/chats/{chat_id}")).status_code == 204
    assert (await stream)[-1][2]["state"] == "stopped"
    assert (await chat.engine.status())["running"] is None and chat.store.get_chat(chat_id) is None


@pytest.mark.parametrize("error", [StoreError("in use"), sqlite3.OperationalError("disk full")])
async def test_deleted_but_not_yet_cleared(chat, browser, monkeypatch, error):
    delete = chat.store.delete_chat

    def rows_only(chat_id):
        delete(chat_id)
        raise error
    monkeypatch.setattr(chat.store, "delete_chat", rows_only)
    reply = await browser.change("DELETE", f"/api/chats/{await new_chat(browser)}")
    assert reply.status_code == 200 and reply.json() == {
        "message": "Deleted. The old text will be cleared from disk the next time the app starts."}

    monkeypatch.setattr(chat.store, "delete_chat", lambda chat_id: (_ for _ in ()).throw(error))
    kept = await new_chat(browser)
    assert problem(await browser.change("DELETE", f"/api/chats/{kept}")) == (500, "failed")


async def test_status_and_models(chat, browser):
    status = (await browser.get("/api/status")).json()
    assert {m["id"]: m["state"] for m in status["models"]}[GEMMA] == "ready"
    loaded = await browser.change("POST", "/api/models/qwen3.5-9b/load")
    assert (loaded.status_code, loaded.text) == (202, "")
    await until(lambda: chat.engine.server.model == "qwen3.5-9b")


# -- projects ------------------------------------------------------------------------------


@pytest.fixture
def files(tmp_path, monkeypatch):
    """`files("notes", a_md="text")` makes a folder with files and gives its path. With repo=True it is a git repo."""
    (tmp_path / "gitconfig").touch()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    def make(name, repo=False, **texts):
        folder = tmp_path / "files" / name
        folder.mkdir(parents=True)
        for file, text in texts.items():
            (folder / file.replace("_", ".")).write_text(text, encoding="utf-8")
        if repo:
            for command in (["init", "-q"], ["add", "."]):
                subprocess.run(["git", "-C", str(folder), *command], check=True, capture_output=True)
        return str(folder.resolve())
    return make


def place(path, kind="folder", **changes):
    return {"kind": kind, "path": path, "data_files": False, **changes}


def project(*places, **changes):
    return {"name": "Garden", "topic": "", "instructions": "", "places": list(places), **changes}


def edited(*places, privacy="private", **changes):
    """The same for a project that is there, with what the page showed of it."""
    return {**project(*places, **changes), "privacy": privacy}


async def make_project(browser, *places, **changes):
    reply = await browser.change("POST", "/api/projects", project(*places, **changes))
    assert reply.status_code == 201, reply.text
    return reply.json()


async def is_read(chat, project_id):
    await until(lambda: chat.projects.state(project_id)["state"] != "reading")


async def test_a_project_from_start_to_end(chat, browser, files):
    path = files("notes", a_md="Beans want warm soil.", b_csv="1,2")
    made = await make_project(browser, place(f' "{path}" '), name="  My\n garden ", topic=" Beans ",
                              instructions="Be short.\nUse metres.")
    assert set(made) == {"id", "name", "topic", "instructions", "created_at", "updated_at", "places", "index",
                         "privacy", "shown"}
    assert (made["name"], made["topic"], made["instructions"]) == ("My garden", "Beans", "Be short.\nUse metres.")
    [kept] = made["places"]
    assert kept == {"id": kept["id"], "kind": "folder", "name": "notes", "path": path, "data_files": False}
    address = f"/api/projects/{made['id']}"
    await is_read(chat, made["id"])
    assert (await browser.get(address)).json()["index"] == {
        "state": "ready", "done": 0, "of": 0, "files": 1, "skipped": [], "problems": []}
    assert (await browser.get(f"{address}/files")).json() == [
        {"place_id": kept["id"], "path": "a.md", "place": "notes"}]
    [row] = (await browser.get("/api/projects")).json()
    assert set(row) == {"id", "name", "topic", "created_at", "updated_at", "chats", "privacy"} and row["chats"] == 0

    changed = await browser.change("PUT", address, edited({**kept, "name": "Notes", "data_files": True}, name="Yard"))
    assert changed.status_code == 200
    assert (changed.json()["name"], changed.json()["topic"], changed.json()["instructions"]) == ("Yard", "", "")
    assert changed.json()["places"] == [{**kept, "name": "Notes", "data_files": True}]
    await is_read(chat, made["id"])
    assert [file["path"] for file in (await browser.get(f"{address}/files")).json()] == ["a.md", "b.csv"]

    chat_id = (await browser.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    gone = await browser.change("DELETE", address)
    assert (gone.status_code, gone.text) == (204, "")
    assert problem(await browser.get(address)) == (404, "not_found")
    assert (await browser.get(f"/api/chats/{chat_id}")).json()["project_id"] is None
    assert sorted(os.listdir(path)) == ["a.md", "b.csv"]


async def test_refresh_by_hand_also_tries_what_gave_nothing(chat, browser, files, monkeypatch):
    made, asked = await make_project(browser, place(files("notes"))), []
    monkeypatch.setattr(chat.projects, "refresh_soon", lambda *args, **how: asked.append((*args, how)))
    reply = await browser.change("POST", f"/api/projects/{made['id']}/refresh")
    assert (reply.status_code, reply.text, asked) == (202, "", [(made["id"], {"again": True})])


async def test_unknown_projects_are_404(chat, browser, files):
    chat_id, path = await new_chat(browser), files("notes")
    for method, address, body in [
        ("GET", "/api/projects/x", None), ("GET", "/api/projects/x/files", None), ("DELETE", "/api/projects/x", None),
        ("PUT", "/api/projects/x", edited(place(path))), ("POST", "/api/projects/x/refresh", None),
        ("POST", "/api/chats", {"project_id": "x"}),
        ("PATCH", f"/api/chats/{chat_id}", {"title": "t", "project_id": "x"}),
        ("PATCH", "/api/chats/x", {"project_id": None}),
    ]:
        assert problem(await browser.change(method, address, body)) == (404, "not_found"), (method, address)
    assert [row["title"] for row in chat.store.list_chats()] == ["New chat"]


async def test_a_project_needs_a_place(chat, browser):
    assert problem(await browser.change("POST", "/api/projects", project())) == (422, "bad_request")
    assert chat.store.list_projects() == []


@pytest.mark.parametrize("changes, fits", [
    ({"name": "x" * 80}, True), ({"name": "x" * 81}, False), ({"name": " "}, False), ({"name": "a\u202eb"}, False),
    ({"topic": "x" * 300}, True), ({"topic": "x" * 301}, False),
    ({"instructions": "x" * 4000}, True), ({"instructions": "x" * 4001}, False), ({"instructions": "\ud800"}, False),
    ({"instructions": None}, False), ({"privacy": "public"}, False)])
async def test_limits_of_a_projects_texts(chat, browser, files, changes, fits):
    reply = await browser.change("POST", "/api/projects", project(place(files("notes")), **changes))
    assert reply.status_code == 201 if fits else problem(reply) == (422, "bad_request")
    assert len(chat.store.list_projects()) == fits


@pytest.mark.parametrize("changes", [
    {"kind": "drive"}, {"name": "x" * 81}, {"name": "\u200b"}, {"path": 1}, {"path": "x" * 1001}, {"path": "/\ud800"},
    {"data_files": 1}, {"data_files": None}, {"id": 5}, {"position": 0}])
async def test_a_place_of_another_shape_is_refused(chat, browser, files, changes):
    body = project({**place(files("notes")), **changes})
    assert problem(await browser.change("POST", "/api/projects", body)) == (422, "bad_request")


async def test_limits_of_the_number_of_places(chat, browser, files, monkeypatch):
    repos = [place(files(f"repo {n}"), "repo") for n in range(21)]
    monkeypatch.setattr(api, "check_place", lambda kind, path, data_dir: Path(path))      # git takes its time
    assert problem(await browser.change("POST", "/api/projects", project(*repos))) == (422, "bad_request")
    assert len((await make_project(browser, *repos[:20]))["places"]) == 20
    two = project(place(repos[0]["path"]), place(repos[1]["path"]))
    assert problem(await browser.change("POST", "/api/projects", two)) == (422, "bad_request")


async def test_several_repos(chat, browser, files):
    app, site = files("app", repo=True, a_md="one"), files("site", repo=True, b_md="two")
    made = await make_project(browser, place(files("notes", c_md="three")), place(app, "repo"), place(site, "repo"))
    assert [(one["kind"], one["name"]) for one in made["places"]] == [
        ("folder", "notes"), ("repo", "app"), ("repo", "site")]
    found = (await browser.get(f"/api/projects/{made['id']}/files")).json()
    assert {(file["place"], file["path"]) for file in found} == {("app", "a.md"), ("site", "b.md"), ("notes", "c.md")}


async def test_a_refused_place_says_which_and_why(chat, browser, files):
    good, plain = place(files("app", repo=True), "repo"), files("plain")
    data = chat.engine.chat.data_dir
    data.mkdir(exist_ok=True)
    for bad, code in [(place(plain, "repo"), "not_repo"), (place(""), "not_absolute"), (place("notes"), "not_absolute"),
                      (place(plain + "x"), "not_found"), (place(str(data)), "app_data")]:
        reply = await browser.change("POST", "/api/projects", project(good, bad))
        assert (reply.status_code, set(reply.json())) == (422, {"code", "message", "place"})
        assert (reply.json()["code"], reply.json()["place"]) == (code, 1)
        assert reply.json()["message"].endswith(".") and plain not in reply.json()["message"]
    assert chat.store.list_projects() == []


async def test_the_same_folder_twice_is_refused(chat, browser, files, tmp_path):
    app = files("app", repo=True, a_md="one")
    reply = await browser.change("POST", "/api/projects", project(place(app, "repo"), place(app + os.sep, "repo")))
    assert reply.status_code == 422 and reply.json() == {
        "code": "twice", "message": "This folder is already in the project.", "place": 1}
    made = await make_project(browser, place(app), place(app, "repo"))      # as folder, it also gives untracked files
    [file] = (await browser.get(f"/api/projects/{made['id']}/files")).json()
    assert file["place_id"] == made["places"][1]["id"]


async def test_two_repos_with_one_name_get_two_names(chat, browser, files, tmp_path):
    first, second, third = [files(f"{owner}/app", repo=True) for owner in "abc"]
    made = await make_project(browser, place(first, "repo"), place(second, "repo", name=" "))
    assert [one["name"] for one in made["places"]] == ["app", "app 2"]
    # A name that is there, or typed, is not changed for one that comes from a folder.
    body = edited(place(third, "repo"), *made["places"])
    changed = (await browser.change("PUT", f"/api/projects/{made['id']}", body)).json()
    assert [one["name"] for one in changed["places"]] == ["app 3", "app", "app 2"]
    body = edited(place(first, "repo", name="x" * 80), place(second, "repo", name="X" * 80))
    changed = (await browser.change("PUT", f"/api/projects/{made['id']}", body)).json()
    assert [one["name"] for one in changed["places"]] == ["x" * 80, "X" * 78 + " 2"]


async def test_editing_keeps_the_ids_of_a_projects_own_places(chat, browser, files):
    a, b = files("a"), files("b", repo=True)
    made = await make_project(browser, place(a), place(b, "repo"))
    other = await make_project(browser, place(a))
    first, second = made["places"]
    address = f"/api/projects/{made['id']}"
    changed = (await browser.change("PUT", address, edited(second, place(a)))).json()["places"]
    assert changed[0] == second and changed[1]["id"] not in (first["id"], second["id"])
    foreign = other["places"][0]["id"]
    for body in (edited(second, place(a, id=foreign)), edited(second, place(a, id=second["id"]))):
        reply = await browser.change("PUT", address, body)
        assert (reply.status_code, reply.json()["code"], reply.json()["place"]) == (422, "unknown_place", 1)
    reply = await browser.change("POST", "/api/projects", project(place(a, id=foreign)))
    assert (reply.status_code, reply.json()["code"], reply.json()["place"]) == (422, "unknown_place", 0)
    assert (await browser.get(address)).json()["places"] == changed and len(chat.store.list_projects()) == 2


async def test_the_app_answers_while_folders_are_checked(chat, browser, files, monkeypatch):
    """Git can take 20 seconds. The project may be deleted meanwhile."""
    made, checking, go_on = await make_project(browser, place(files("notes"))), threading.Event(), threading.Event()

    def slow(kind, path, data_dir):
        checking.set()
        assert go_on.wait(10)
        return Path(path)
    monkeypatch.setattr(api, "check_place", slow)
    address = f"/api/projects/{made['id']}"
    change = asyncio.create_task(browser.change("PUT", address, edited(place(made["places"][0]["path"]))))
    await until(checking.is_set)
    assert (await browser.change("DELETE", address)).status_code == 204
    go_on.set()
    assert problem(await change) == (404, "not_found") and chat.store.list_projects() == []


@pytest.mark.parametrize("change", ["name", "topic", "instructions", "places", None])
async def test_an_edit_does_not_undo_another_that_was_saved_meanwhile(chat, browser, files, monkeypatch, change):
    made = await make_project(browser, place(files("notes")))
    new, checking, go_on = files("new"), threading.Event(), threading.Event()
    address, places = f"/api/projects/{made['id']}", made["places"]

    def slow(kind, path, data_dir):
        checking.set()
        assert go_on.wait(10)
        return Path(path)
    monkeypatch.setattr(api, "check_place", slow)
    first = asyncio.create_task(browser.change("PUT", address, edited({**places[0], "path": new}, name="First")))
    await until(checking.is_set)
    if change:
        body = edited(*places, **({change: "Second"} if change != "places" else {}))
        if change == "places":
            body["places"] = [{**places[0], "name": "Second"}]
        assert (await browser.change("PUT", address, body)).status_code == 200
    else:                   # a chat in it only changes when it was last used
        await browser.change("POST", "/api/chats", {"project_id": made["id"]})
    saved = chat.store.project(made["id"])
    go_on.set()
    reply = await first
    if change:
        assert reply.status_code == 409 and reply.json() == {
            "code": "changed", "message": "This project was changed meanwhile. Open it again."}
        assert chat.store.project(made["id"]) == saved
    else:
        assert (reply.status_code, reply.json()["name"], reply.json()["places"][0]["path"]) == (200, "First", new)


async def test_a_place_that_is_gone_does_not_block_an_edit(chat, browser, files):
    """Such as one on a drive that is off."""
    made = await make_project(browser, place(files("notes")), place(files("app", repo=True), "repo"))
    address, (folder, repo) = f"/api/projects/{made['id']}", made["places"]
    for one in (folder, repo):
        Path(one["path"]).rename(one["path"] + "-away")
    changed = await browser.change("PUT", address, edited(
        {**folder, "name": None}, {**repo, "data_files": True}, name="Yard"))
    assert changed.status_code == 200, changed.text
    assert (changed.json()["name"], changed.json()["places"]) == ("Yard", [folder, {**repo, "data_files": True}])
    await is_read(chat, made["id"])
    assert [one["why"] for one in (await browser.get(address)).json()["index"]["problems"]] == ["was not found"] * 2
    for other in ({**repo, "id": None}, {**repo, "path": repo["path"] + "x"}, {**repo, "kind": "folder"}):
        reply = await browser.change("PUT", address, edited(other))
        assert (reply.status_code, reply.json()["code"], reply.json()["place"]) == (422, "not_found", 0)


async def test_as_many_files_as_a_project_may_have_can_be_picked(chat, browser):
    picked = {"use": "picked", "places": [], "files": [["x" * 32, f"{n}.md"] for n in range(5000)]}
    await ask(browser, await new_chat(browser), scope=picked)


async def test_a_project_deleted_but_not_yet_cleared(chat, browser, files, monkeypatch):
    made, delete = await make_project(browser, place(files("notes"))), chat.store.delete_project

    def rows_only(project_id):
        delete(project_id)
        raise StoreError("in use")
    monkeypatch.setattr(chat.store, "delete_project", rows_only)
    reply = await browser.change("DELETE", f"/api/projects/{made['id']}")
    assert reply.status_code == 200 and reply.json() == {
        "message": "Deleted. The old text will be cleared from disk the next time the app starts."}
    kept = await make_project(browser, place(made["places"][0]["path"]))
    monkeypatch.setattr(chat.store, "delete_project", lambda project_id: (_ for _ in ()).throw(StoreError("in use")))
    assert problem(await browser.change("DELETE", f"/api/projects/{kept['id']}")) == (500, "failed")


async def test_files_when_the_app_closes(chat, browser, files):
    made = await make_project(browser, place(files("notes")))
    await chat.projects.close()
    assert problem(await browser.get(f"/api/projects/{made['id']}/files")) == (503, "closing")


async def test_null_takes_a_chat_out_and_absent_changes_nothing(chat, browser, files):
    made = await make_project(browser, place(files("notes")))
    chat_id = await new_chat(browser)
    address = f"/api/chats/{chat_id}"
    assert (await browser.get(address)).json()["project_id"] is None
    for body, project_id in [({"project_id": made["id"]}, made["id"]), ({"title": "Beans"}, made["id"]),
                             ({}, made["id"]),
                             ({"project_id": None}, None)]:
        reply = await browser.change("PATCH", address, body)
        assert (reply.status_code, reply.json()["project_id"]) == (200, project_id)
    assert reply.json()["title"] == "Beans"


async def test_a_chat_can_be_made_in_a_project(chat, browser, files):
    made = await make_project(browser, place(files("notes")))
    for body, project_id in [({"project_id": made["id"]}, made["id"]), ({"project_id": None}, None), ({}, None),
                             (None, None)]:
        reply = await browser.change("POST", "/api/chats", body)
        assert (reply.status_code, reply.json()["project_id"]) == (201, project_id)
    assert problem(await browser.change("POST", "/api/chats", {"project": "x"})) == (422, "bad_request")
    assert (await browser.get("/api/projects")).json()[0]["chats"] == 1


async def test_a_chat_is_not_moved_while_it_answers(chat, browser, files):
    made = await make_project(browser, place(files("notes")))
    chat.hold.clear()
    chat_id, other = await new_chat(browser), await new_chat(browser)
    reply = (await ask(browser, chat_id))["reply"]
    body = {"title": "Beans", "project_id": made["id"]}
    refused = await browser.change("PATCH", f"/api/chats/{chat_id}", body)
    assert problem(refused) == (409, "busy")
    assert refused.json()["message"] == "This chat is still answering. Wait for it, or stop it."
    row = chat.store.chat_row(chat_id)
    assert (row["title"], row["project_id"]) == ("hello", None)
    assert (await browser.change("PATCH", f"/api/chats/{chat_id}", {"title": "Beans"})).status_code == 200
    assert (await browser.change("PATCH", f"/api/chats/{other}", body)).status_code == 200
    await browser.change("POST", f"/api/messages/{reply['id']}/stop")
    assert (await browser.change("PATCH", f"/api/chats/{chat_id}", body)).json()["project_id"] == made["id"]


async def test_a_question_names_the_files_it_may_use(chat, browser, files):
    made = await make_project(browser, place(files("notes", a_md="one", b_md="two")))
    chat_id = (await browser.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    place_id = made["places"][0]["id"]
    picked = {"use": "picked", "places": [], "files": [[place_id, "b.md"]]}
    for number, (scope, paths) in enumerate([
            ({"use": "all"}, ["a.md", "b.md"]), (None, ["a.md", "b.md"]), ({"use": "none"}, []), (picked, ["b.md"]),
            ({"use": "picked", "places": [place_id], "files": []}, ["a.md", "b.md"])]):
        reply = (await ask(browser, chat_id, request=f"r{number}", scope=scope))["reply"]
        assert reply["settings"]["scope"] == (scope or {"use": "all"})
        end = (await events_of(browser, reply["id"]))[-1][2]
        assert [source["path"] for source in end["sources"]] == paths
    again = {"model": GEMMA, "think": False}
    for request, extra, scope in [("a", {}, picked), ("b", {"scope": None}, picked),
                                  ("c", {"scope": {"use": "none"}}, {"use": "none"})]:
        old = next(m for m in chat.store.get_chat(chat_id)["messages"] if m["request_id"] == "r3")
        body = {**again, "request_id": request, **extra}
        reply = await browser.change("POST", f"/api/messages/{old['id']}/retry", body)
        assert (reply.status_code, reply.json()["settings"]["scope"]) == (200, scope)
        await events_of(browser, reply.json()["id"])


@pytest.mark.parametrize("scope", [
    "all", {}, {"use": "some"}, {"use": "all", "places": []}, {"use": "none", "files": []}, {"use": "picked"},
    {"use": "picked", "places": []}, {"use": "picked", "places": [1], "files": []},
    {"use": "picked", "places": ["x" * 65], "files": []}, {"use": "picked", "places": ["x"] * 21, "files": []},
    {"use": "picked", "places": [], "files": [["x"]]}, {"use": "picked", "places": [], "files": [["x", SECRET, "x"]]},
    {"use": "picked", "places": [], "files": [["x", None]]},
    {"use": "picked", "places": [], "files": [["x", "\ud800"]]},
    {"use": "picked", "places": ["\ud800"], "files": []}, {"use": "picked", "places": [], "files": [["x", "y" * 1001]]},
    {"use": "picked", "places": [], "files": [["x", "y"]] * 5001},
    {"use": "picked", "places": [], "files": [], "more": SECRET}])
async def test_a_scope_of_another_shape_is_refused(chat, browser, scope):
    chat_id = await new_chat(browser)
    reply = await browser.change("POST", f"/api/chats/{chat_id}/messages", question(scope=scope))
    assert problem(reply) == (422, "bad_request") and SECRET not in reply.text
    again = {"model": GEMMA, "think": False, "request_id": "r2", "scope": scope}
    assert problem(await browser.change("POST", "/api/messages/x/retry", again)) == (422, "bad_request")


async def test_nothing_of_a_project_is_logged(chat, browser, files, caplog, capfd, monkeypatch):
    caplog.set_level(logging.DEBUG)
    path = files(SECRET, a_md=SECRET)
    texts = {"name": SECRET, "topic": SECRET, "instructions": SECRET}
    made = await make_project(browser, place(path, name=SECRET), **texts)
    for body in (edited(place(path), **{**texts, "instructions": SECRET * 1000}), edited(place(path + "x"), **texts),
                 edited({**place(path), SECRET: SECRET}, **texts)):
        reply = await browser.change("PUT", f"/api/projects/{made['id']}", body)
        assert reply.status_code == 422 and SECRET not in reply.text
    monkeypatch.setattr(api, "check_place", lambda kind, path, data_dir: 1 / 0 if path else None)
    assert problem(await browser.change("POST", "/api/projects", project(place(path), **texts))) == (500, "failed")
    await browser.change("DELETE", f"/api/projects/{made['id']}")
    said = "".join(capfd.readouterr()) + caplog.text
    assert "ZeroDivisionError in the chat app" in said and SECRET not in said


# -- a project's notes ------------------------------------------------------------------------


@pytest.fixture
async def garden(chat, browser, files):
    """A project with a chat that has one answered question, and the address of its notes."""
    made = await make_project(browser, place(files("notes", a_md="one")))
    chat_id = (await browser.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    sent = await ask(browser, chat_id, request="garden")
    await events_of(browser, sent["reply"]["id"])
    return SimpleNamespace(id=made["id"], chat=chat_id, message=sent["reply"]["id"],
                           notes=f"/api/projects/{made['id']}/notes")


def new_line(text="Use SQLite", **changes):
    return {"heading": "decisions", "text": text, "message_id": None, "quote": "", "privacy": "private", **changes}


async def add_line(browser, garden, *args, **changes):
    reply = await browser.change("POST", garden.notes, new_line(*args, **changes))
    assert reply.status_code == 201, reply.text
    return reply.json()


async def test_a_line_is_saved_with_where_it_came_from(browser, garden):
    assert (await browser.get(garden.notes)).json() == {"number": 0, "at": None, "lines": [], "room": 6000, "drafts": []}
    page = await add_line(browser, garden, " Use\nSQLite ", message_id=garden.message, quote="q" * 400)
    [saved] = page["lines"]
    assert page == {"number": 1, "at": saved["at"], "lines": [saved], "room": 6000 - len("Use SQLite")}
    assert saved == {"id": saved["id"], "heading": "decisions", "text": "Use SQLite", "by": "you", "said": "model",
                     "at": page["at"], "chat_id": garden.chat, "message_id": garden.message, "quote": "q" * 300,
                     "mark": "local"}
    assert (await browser.get(garden.notes)).json() == {**page, "drafts": []}


async def test_a_line_says_whose_message_it_came_from(chat, browser, garden):
    question = chat.store.path_to(garden.message)[0]
    await add_line(browser, garden, "typed")
    await add_line(browser, garden, "asked", message_id=question["id"])
    page = await add_line(browser, garden, "answered", message_id=garden.message)
    assert [(line["text"], line["by"], line["said"]) for line in page["lines"]] == [
        ("typed", "you", None), ("asked", "you", "you"), ("answered", "you", "model")]


async def test_a_quote_without_its_message_is_not_kept(browser, garden):
    """Deleting a chat takes its words out of the notes, which needs to know whose they are."""
    [saved] = (await add_line(browser, garden, quote="said in the chat"))["lines"]
    assert (saved["text"], saved["quote"], saved["chat_id"], saved["message_id"]) == ("Use SQLite", "", None, None)


async def test_a_line_can_be_changed_unless_it_changed_meanwhile(browser, garden):
    saved = (await add_line(browser, garden))["lines"][0]
    address = f"{garden.notes}/{saved['id']}"
    body = {"old_text": "Use SQLite", "heading": "steps", "text": "Use a file", "privacy": "private"}
    changed = await browser.change("PATCH", address, body)
    assert changed.status_code == 200 and changed.json()["number"] == 2 and changed.json()["room"] == 5990
    [line] = changed.json()["lines"]
    assert (line["id"], line["heading"], line["text"], line["by"]) == (saved["id"], "steps", "Use a file", "you")
    for where in (address, f"{garden.notes}/x"):
        again = await browser.change("PATCH", where, body)
        assert (again.status_code, again.json()) == (409, {
            "code": "changed", "message": "This line was changed meanwhile. It is up to date now."})
    assert (await browser.get(garden.notes)).json() == {**changed.json(), "drafts": []}


async def test_a_line_can_be_removed(browser, garden):
    saved = (await add_line(browser, garden))["lines"][0]
    for _ in range(2):          # another window can have removed it already
        reply = await browser.change("DELETE", f"{garden.notes}/{saved['id']}")
        page = reply.json()
        assert (reply.status_code, page["number"], page["lines"], page["room"]) == (200, 2, [], 6000)


async def test_old_versions_can_be_seen_and_brought_back(browser, garden):
    first, second = await add_line(browser, garden, "one"), await add_line(browser, garden, "two")
    versions = f"{garden.notes}/versions"
    assert (await browser.get(versions)).json() == [{"number": page["number"], "at": page["at"], "count": count}
                                                    for page, count in ((second, 2), (first, 1))]
    assert (await browser.get(f"{versions}/1")).json() == first
    back = await browser.change("POST", f"{versions}/1/restore", {"privacy": "private"})
    assert (back.status_code, back.json()["number"], back.json()["lines"]) == (200, 3, first["lines"])
    for number in (0, -1, 4, 10**30):
        assert problem(await browser.get(f"{versions}/{number}")) == (404, "not_found")
        again = await browser.change("POST", f"{versions}/{number}/restore", {"privacy": "private"})
        assert problem(again) == (404, "not_found")
    assert problem(await browser.get(f"{versions}/x")) == (422, "bad_request")
    assert (await browser.get(garden.notes)).json() == {**back.json(), "drafts": []}


async def test_the_notes_name_the_drafts_that_wait(chat, browser, garden):
    chat.store.add_draft(garden.chat, garden.message, "gemma-4-e4b", 1)
    assert (await browser.get(garden.notes)).json()["drafts"] == []         # it is still being made
    chat.store.change_draft(chat.store.draft(garden.chat), state="ready", lines=[{"id": "a"}])
    assert (await browser.get(garden.notes)).json()["drafts"] == [{"chat_id": garden.chat, "title": "hello", "lines": 1}]


async def test_notes_of_an_unknown_project_are_404(browser):
    change = {"old_text": "a", "heading": "steps", "text": "b", "privacy": "private"}
    for method, path, body in [("GET", "", None), ("POST", "", new_line()), ("PATCH", "/x", change),
                               ("DELETE", "/x", None), ("GET", "/versions", None), ("GET", "/versions/1", None),
                               ("POST", "/versions/1/restore", {"privacy": "private"})]:
        assert problem(await browser.change(method, f"/api/projects/x/notes{path}", body)) == (404, "not_found"), path


@pytest.mark.parametrize("changes", [
    {"by": "you"}, {"by": "model"}, {"said": "you"}, {"said": None}, {"chat_id": "x"}, {"at": "2027-01-01"},
    {"id": "x"}, {"heading": "other"}, {"heading": None}, {"text": 1}, {"text": "\ud800"},
    {"quote": None}, {"quote": "\ud800"}, {"message_id": 1}])
async def test_who_wrote_a_line_cannot_be_sent(chat, browser, garden, changes):
    saved = (await add_line(browser, garden))["lines"][0]
    assert problem(await browser.change("POST", garden.notes, new_line(**changes))) == (422, "bad_request")
    if changes.keys() & {"by", "said"}:
        body = {"old_text": "Use SQLite", "heading": "steps", "text": "b", "privacy": "private", **changes}
        assert problem(await browser.change("PATCH", f"{garden.notes}/{saved['id']}", body)) == (422, "bad_request")
    assert chat.store.notes(garden.id)["lines"] == [saved]


async def test_a_message_of_another_project_is_refused(chat, browser, garden, files):
    other = await make_project(browser, place(files("other")))
    loose = await ask(browser, await new_chat(browser), request="loose")
    for address, message_id in ((f"/api/projects/{other['id']}/notes", garden.message),
                                (garden.notes, loose["reply"]["id"]), (garden.notes, "x")):
        reply = await browser.change("POST", address, new_line(message_id=message_id))
        assert problem(reply) == (404, "not_found")
    assert chat.store.notes(garden.id)["number"] == chat.store.notes(other["id"])["number"] == 0


async def test_lines_that_do_not_fit_are_refused(chat, browser, garden):
    for text, code in ((" \u200b\n", "empty"), ("x" * 301, "too_long")):
        saved = (await add_line(browser, garden, "kept"))["lines"][0]["id"]
        for method, address, body in (
                ("POST", garden.notes, new_line(text)),
                ("PATCH", f"{garden.notes}/{saved}", {"old_text": "kept", "heading": "decisions", "text": text,
                                                     "privacy": "private"})):
            reply = await browser.change(method, address, body)
            assert problem(reply) == (422, code) and reply.json()["message"] == MESSAGES[code]
    await browser.change("DELETE", f"{garden.notes}/{saved}")
    for number in range(20):
        page = await add_line(browser, garden, f"{number:02}" + "x" * 298)
    assert page["room"] == 0
    reply = await browser.change("POST", garden.notes, new_line("y"))
    assert problem(reply) == (409, "full") and reply.json()["message"] == MESSAGES["full"]


async def test_notes_never_reach_the_log(chat, browser, garden, caplog, capfd, monkeypatch):
    caplog.set_level(logging.DEBUG)
    saved = (await add_line(browser, garden, SECRET, message_id=garden.message, quote=SECRET))["lines"][0]["id"]
    address = f"{garden.notes}/{saved}"
    for method, where, body, status in (
            ("POST", garden.notes, new_line(SECRET * 100), 422),
            ("POST", garden.notes, new_line(SECRET, by=SECRET), 422),
            ("POST", garden.notes, new_line(SECRET, heading=SECRET), 422),
            ("PATCH", address, {"old_text": SECRET + "x", "heading": "steps", "text": SECRET, "privacy": "private"},
             409)):
        reply = await browser.change(method, where, body)
        assert reply.status_code == status and SECRET not in reply.text
    asked = await ask(browser, garden.chat, request="with notes")
    assert SECRET in (await events_of(browser, asked["reply"]["id"]))[-1][2]["sources"][-1]["text"]

    def fail(project_id, lines):
        raise RuntimeError(lines[0]["text"])
    monkeypatch.setattr(chat.store, "add_notes", fail)
    assert problem(await browser.change("POST", garden.notes, new_line(SECRET))) == (500, "failed")
    said = "".join(capfd.readouterr()) + caplog.text
    assert "RuntimeError in the chat app" in said and SECRET not in said


# -- a draft of notes -------------------------------------------------------------------------


@pytest.fixture
async def says(chat):
    """Has the model give this answer to what it is asked next, once `chat.hold` lets it."""
    async def says(text):
        async def model(request):
            await chat.hold.wait()
            return httpx.Response(200, content=fake_model.sse({"content": text}))
        await chat.engine._client.close()
        chat.engine._client = AsyncChatClient(chat.engine.server.base_url, "", transport=httpx.MockTransport(model))
    return says


DRAFTED = json.dumps({"lines": [
    {"message": 2, "quote": "Hello you", "heading": "state", "text": "It says hello"},
    {"message": 1, "quote": "hello", "heading": "decisions", "text": "Start with hello"}]})


async def drafted(chat, browser, garden):
    reply = await browser.change("POST", f"/api/chats/{garden.chat}/draft", {"model": GEMMA})
    assert reply.status_code == 202 and reply.json()["state"] == "running", reply.text
    await chat.engine.idle()
    return (await browser.get(f"/api/chats/{garden.chat}/draft")).json()


async def test_a_draft_is_made_and_saved(chat, browser, garden, says):
    address = f"/api/chats/{garden.chat}/draft"
    empty = await browser.get(address)
    assert (empty.status_code, empty.json()) == (200, None)
    await says(DRAFTED)
    draft = await drafted(chat, browser, garden)
    assert (draft["state"], draft["behind"], len(draft["lines"])) == ("ready", False, 2)
    assert draft["lines"][0]["message_id"] == garden.message
    assert (await browser.get(garden.notes)).json()["lines"] == []
    line = {name: draft["lines"][0][name] for name in ("id", "heading", "text")}
    saved = await browser.change("POST", f"{address}/save", {"lines": [line], "privacy": "private"})
    assert (saved.status_code, saved.json()) == (200, {"saved": 1, "removed": 0})
    [note] = (await browser.get(garden.notes)).json()["lines"]
    assert (note["text"], note["by"], note["quote"]) == ("It says hello", "model", "Hello you")
    assert (await browser.get(address)).json() is None
    again = await browser.change("POST", f"{address}/save", {"lines": [line], "privacy": "private"})
    assert problem(again) == (404, "not_found")


async def test_a_running_draft_is_stopped_by_deleting_it(chat, browser, garden):
    chat.hold.clear()
    address = f"/api/chats/{garden.chat}/draft"
    await browser.change("POST", address, {"model": GEMMA})
    working = (await browser.get("/api/status")).json()["working"]
    assert working == {"kind": "draft", "project_id": garden.id, "chat_id": garden.chat, "model": GEMMA}
    asked = await browser.change("POST", f"/api/chats/{garden.chat}/messages", question(parent=garden.message))
    assert problem(asked) == (409, "busy")
    for _ in range(2):
        assert (await browser.change("DELETE", address)).status_code == 204
        assert (await browser.get(address)).json() is None
        assert (await browser.get("/api/status")).json()["working"] is None


async def test_a_page_that_is_out_of_date_does_not_drop_a_newer_draft(chat, browser, garden):
    chat.hold.clear()
    address = f"/api/chats/{garden.chat}/draft"
    first = (await browser.change("POST", address, {"model": GEMMA})).json()
    await browser.change("DELETE", address)
    second = (await browser.change("POST", address, {"model": GEMMA})).json()
    for at in (first["at"], "x", ""):
        assert (await browser.change("DELETE", f"{address}?{urlencode({'at': at})}")).status_code == 204
        assert (await browser.get(address)).json() == second
        assert (await browser.get("/api/status")).json()["working"]
    assert (await browser.change("DELETE", f"{address}?{urlencode({'at': second['at']})}")).status_code == 204
    assert (await browser.get(address)).json() is None
    assert (await browser.get("/api/status")).json()["working"] is None
    assert (await browser.change("DELETE", f"{address}?at=x")).status_code == 204


@pytest.mark.parametrize("what", ["chat", "project", "move", "take out"])
async def test_a_draft_ends_with_what_it_is_for(chat, browser, garden, files, what):
    chat.hold.clear()
    address = f"/api/chats/{garden.chat}"
    await browser.change("POST", f"{address}/draft", {"model": GEMMA})
    assert (await browser.change("PATCH", address, {"title": "Hi", "project_id": garden.id})).status_code == 200
    assert (await browser.get("/api/status")).json()["working"]         # it stayed where it is
    if what == "chat":
        reply = await browser.change("DELETE", address)
    elif what == "project":
        reply = await browser.change("DELETE", f"/api/projects/{garden.id}")
    else:
        other = (await make_project(browser, place(files("other"))))["id"] if what == "move" else None
        reply = await browser.change("PATCH", address, {"project_id": other})
    assert reply.is_success
    assert (await browser.get("/api/status")).json()["working"] is None
    left = await browser.get(f"{address}/draft")
    assert left.status_code == 404 if what == "chat" else left.json() is None


async def test_drafts_that_are_refused(chat, browser, garden):
    loose = await new_chat(browser)
    assert problem(await browser.change("POST", f"/api/chats/{loose}/draft", {"model": GEMMA})) == (409, "no_project")
    assert problem(await browser.change("POST", f"/api/chats/{garden.chat}/draft", {"model": "x"})) == (
        409, "unknown_model")
    for method, path, body in (("POST", "", {"model": GEMMA}), ("GET", "", None), ("DELETE", "", None),
                               ("POST", "/save", {"lines": [{"id": "a", "heading": "steps", "text": "b"}],
                                                  "privacy": "private"})):
        assert problem(await browser.change(method, f"/api/chats/x/draft{path}", body)) == (404, "not_found")


@pytest.mark.parametrize("changes", [
    {"by": "you"}, {"quote": "x"}, {"message_id": "x"}, {"action": "add"}, {"heading": "other"}, {"text": 1},
    {"text": "\ud800"}, {"id": None}])
async def test_only_the_heading_and_words_of_a_drafted_line_can_be_sent(chat, browser, garden, says, changes):
    await says(DRAFTED)
    draft = await drafted(chat, browser, garden)
    line = {name: draft["lines"][0][name] for name in ("id", "heading", "text")}
    for body in ({"lines": [{**line, **changes}]}, {"lines": [line, line]}, {"lines": []}, {"lines": [line] * 25}):
        reply = await browser.change("POST", f"/api/chats/{garden.chat}/draft/save", {**body, "privacy": "private"})
        assert problem(reply) == (422, "bad_request")
    assert chat.store.notes(garden.id)["number"] == 0
    assert (await browser.get(f"/api/chats/{garden.chat}/draft")).json() == draft


# -- the folder window -----------------------------------------------------------------------


async def pick(browser):
    return await browser.change("POST", "/api/folders/pick")


async def test_the_folder_window_gives_a_path_or_null(chat, browser):
    for code, path in [("sys.stdout.buffer.write('C:\\\\Bücher'.encode())", "C:\\Bücher"), ("", None),
                       ("sys.exit(1)", None),
                       ("sys.stdout.buffer.write(b'\\xff')", None)]:
        chat.window._command = window_that(code)._command
        reply = await pick(browser)
        assert (reply.status_code, reply.json()) == (200, {"path": path})


async def test_one_folder_window_at_a_time_and_it_ends_with_the_app(chat, browser):
    chat.window._command = window_that("time.sleep(60)")._command
    first = asyncio.create_task(pick(browser))
    await until(lambda: chat.window._child)
    child = chat.window._child
    refused = await pick(browser)
    assert problem(refused) == (409, "window_open") and child.poll() is None
    chat.window.close()
    assert (await asyncio.wait_for(first, 5)).json() == {"path": None} and child.poll() is not None
    assert problem(await pick(browser)) == (503, "closing")


async def test_a_folder_window_that_is_left_open_ends(chat, browser, monkeypatch):
    assert pick_folder.OPEN_S == 600
    monkeypatch.setattr(pick_folder, "OPEN_S", 0.2)
    chat.window._command = window_that("time.sleep(60)")._command
    assert (await asyncio.wait_for(pick(browser), 5)).json() == {"path": None}
    chat.window._command = window_that()._command
    assert (await pick(browser)).json() == {"path": None}       # and another can be opened


async def test_a_folder_window_ends_with_its_request(chat):
    window = window_that("time.sleep(60)")
    asking = asyncio.create_task(window.ask())
    await until(lambda: window._child)
    child = window._child
    asking.cancel()
    await asyncio.wait({asking}, timeout=5)
    assert asking.cancelled() and child.poll() is not None and window._child is None


async def test_the_folder_window_gets_no_secrets(monkeypatch):
    monkeypatch.setenv("SOME_API_KEY", SECRET)
    window = window_that("import os; sys.stdout.write(os.environ.get('SOME_API_KEY', 'none'))")
    assert await window.ask() == "none"


@pytest.mark.skipif(sys.platform in ("win32", "darwin"), reason="it would open a real window")
async def test_without_a_window_system_there_is_no_path(monkeypatch):
    monkeypatch.delenv("DISPLAY", raising=False)
    assert await FolderWindow().ask() is None


@pytest.mark.parametrize("chosen, said", [("/home/van/Bücher", str(Path("/home/van/Bücher"))), ("", ""), ((), "")])
def test_the_child_puts_the_window_on_top_and_says_what_was_chosen(monkeypatch, chosen, said):
    calls, written = [], io.BytesIO()

    class Tk:
        def __getattr__(self, name):
            return lambda *args: calls.append((name, *args))
    dialog = SimpleNamespace(askdirectory=lambda **how: chosen if how["mustexist"] else pytest.fail("not asked for"))
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(Tk=Tk, filedialog=dialog))
    monkeypatch.setitem(sys.modules, "tkinter.filedialog", dialog)
    monkeypatch.setattr(sys, "stdout", SimpleNamespace(buffer=written))
    pick_folder._main()
    assert written.getvalue().decode() == said and ("attributes", "-topmost", True) in calls


# -- what may leave the PC -----------------------------------------------------------------


async def make_public(browser, project_id):
    address = f"/api/projects/{project_id}"
    shown = (await browser.get(address)).json()["shown"]
    reply = await browser.change("PUT", f"{address}/privacy", {"public": True, "shown": shown})
    assert reply.status_code == 200 and reply.json()["privacy"] == "public", reply.text
    return reply.json()


async def release(browser, project_id, *paths):
    """As the page does, with each row as it was given."""
    rows = (await browser.get(f"/api/projects/{project_id}/leaving")).json()["held"]
    files = [{name: row[name] for name in ("place_id", "path", "sha")} for row in rows if row["path"] in paths]
    return await browser.change("POST", f"/api/projects/{project_id}/release", {"files": files, "release": True})


@pytest.fixture
async def public(chat, browser, files):
    """A public project with a released file, a line that may leave, and a public chat."""
    made = await make_project(browser, place(files("notes", a_md="Beans want warm soil.", b_md="Beans hide the key.")))
    await make_public(browser, made["id"])
    assert (await release(browser, made["id"], "a.md")).json() == {"not_released": []}
    address = f"/api/projects/{made['id']}"
    garden = SimpleNamespace(notes=f"{address}/notes")
    line = (await add_line(browser, garden, "Plant beans in May", privacy="public"))["lines"][0]
    opened = await browser.change("POST", "/api/chats", {"project_id": made["id"], "public": True})
    assert opened.status_code == 201 and opened.json()["privacy"] == "public"
    return SimpleNamespace(id=made["id"], places=made["places"], address=address, notes=garden.notes, line=line,
                           chat=opened.json()["id"], file={"place_id": made["places"][0]["id"], "path": "a.md"})


async def test_a_project_goes_public_with_the_words_that_were_shown(chat, browser, files):
    made = await make_project(browser, place(files("notes")), instructions="Be brief.")
    address = f"/api/projects/{made['id']}"
    assert made["privacy"] == "private" and len(made["shown"]) == 64
    assert (await browser.get(address)).json()["shown"] == made["shown"]
    for other in ({"name": "Yard"}, {"topic": "Beans"}, {"instructions": "Be long."}):
        changed = (await browser.change("PUT", address, edited(*made["places"], **{"instructions": "Be brief.",
                                                                                    **other}))).json()
        assert changed["shown"] != made["shown"]
        for shown in (made["shown"], None, ""):
            reply = await browser.change("PUT", f"{address}/privacy", {"public": True, "shown": shown})
            assert reply.status_code == 409 and reply.json() == {"code": "shown_changed", "message": (
                "The project's name, topic or instructions were changed meanwhile. Read them again first.")}
    assert chat.store.project(made["id"])["privacy"] == "private"
    await make_public(browser, made["id"])
    assert [row["privacy"] for row in (await browser.get("/api/projects")).json()] == ["public"]
    back = await browser.change("PUT", f"{address}/privacy", {"public": False})
    assert back.status_code == 200 and back.json()["privacy"] == "private"


@pytest.mark.parametrize("path, body", [
    ("privacy", {}), ("privacy", {"public": "yes"}), ("privacy", {"public": 1}), ("privacy", {"public": None}),
    ("release", {"files": [], "release": True}), ("release", {"files": [["p", "a.md"]], "release": True}),
    ("release", {"files": [{"place_id": "p", "path": "a.md", "sha": "x" * 65}], "release": True}),
    ("release", {"files": [{"place_id": "p", "path": "\ud800", "sha": None}], "release": True}),
    ("release", {"files": [{"place_id": "p", "path": "a.md", "sha": None}]}),
    ("notes/x/mark", {"may_leave": True}), ("notes/x/mark", {"may_leave": "true", "old_text": "x"})])
async def test_what_is_not_plainly_asked_changes_nothing(chat, browser, garden, path, body):
    before = chat.store.project(garden.id)
    method = "POST" if path == "release" else "PUT"
    assert problem(await browser.change(method, f"/api/projects/{garden.id}/{path}", body)) == (422, "bad_request")
    assert chat.store.project(garden.id) == before


async def test_new_routes_know_what_is_gone(browser, garden):
    files = {"files": [{"place_id": "p", "path": "a.md", "sha": None}], "release": False}
    mark = {"may_leave": False, "old_text": "x"}
    for method, path, body in [
        ("PUT", "/api/projects/x/privacy", {"public": False}), ("PUT", "/api/chats/x/privacy", {"public": False}),
        ("PUT", "/api/projects/x/privacy", {"public": True, "shown": "x"}),
        ("PUT", "/api/chats/x/privacy", {"public": True, "seen": 0}), ("GET", "/api/projects/x/leaving", None),
        ("POST", "/api/projects/x/release", files), ("POST", "/api/projects/x/release", {**files, "release": True}),
        ("PUT", "/api/projects/x/notes/y/mark", mark)]:
        assert problem(await browser.change(method, path, body)) == (404, "not_found"), path
    assert problem(await browser.change("PUT", f"/api/projects/{garden.id}/notes/y/mark", mark)) == (409, "changed")


async def test_files_are_released_as_they_were_shown(chat, browser, files):
    path = files("notes", a_md="one", b_md="two", c_md="AKIA" + "A" * 16)
    made = await make_project(browser, place(path))
    address, [kept] = f"/api/projects/{made['id']}", made["places"]
    shown = await browser.get(f"{address}/leaving")
    assert shown.json()["places"] == [{"id": kept["id"], "name": "notes", "kind": "folder", "github": "no",
                                       "may_leave": 0, "held_back": 3}]
    assert {(row["path"], row["why"], row["released"]) for row in shown.json()["held"]} == {
        ("a.md", "folder", False), ("b.md", "folder", False), ("c.md", "key", False)}
    assert json.dumps(path)[1:-1] not in shown.text

    refused = await release(browser, made["id"], "a.md")
    assert refused.status_code == 409 and refused.json() == {
        "code": "private_project", "message": "Make the project public first."}
    await make_public(browser, made["id"])
    rows = (await browser.get(f"{address}/leaving")).json()["held"]
    Path(path, "b.md").write_text("two, and more", encoding="utf-8")
    given = [{name: row[name] for name in ("place_id", "path", "sha")} for row in rows]
    reply = await browser.change("POST", f"{address}/release", {"files": given, "release": True})
    assert reply.json() == {"not_released": [{"place_id": kept["id"], "path": "b.md"},
                                             {"place_id": kept["id"], "path": "c.md"}]}
    assert {row[1] for row in chat.store.released(made["id"])} == {"a.md"}
    back = {"files": [{"place_id": kept["id"], "path": "a.md"}], "release": False}
    assert (await browser.change("POST", f"{address}/release", back)).json() == {"not_released": []}
    assert chat.store.released(made["id"]) == set()


async def test_which_lines_may_leave(chat, browser, garden):
    address = garden.notes
    old = (await add_line(browser, garden, "From before"))["lines"][0]
    assert old["mark"] == "local"
    of_line = f"{address}/{old['id']}/mark"
    let, keep = {"may_leave": True, "old_text": "From before"}, {"may_leave": False, "old_text": "From before"}
    assert problem(await browser.change("PUT", of_line, let)) == (409, "private_project")
    await make_public(browser, garden.id)
    assert problem(await browser.change("PUT", of_line, {**let, "old_text": "Other"})) == (409, "changed")
    for body, mark in ((let, "cloud"), (keep, "local")):
        reply = await browser.change("PUT", of_line, body)
        assert reply.status_code == 200 and reply.json()["lines"][0]["mark"] == mark and "room" in reply.json()
    typed = (await add_line(browser, garden, "Typed now", heading="steps", privacy="public"))["lines"]
    assert [line["mark"] for line in typed if line["heading"] == "steps"] == ["cloud"]


async def test_a_line_from_a_message_may_leave_as_far_as_the_message(chat, browser, public):
    """And only while its chat is public, like a line of a draft."""
    private = (await browser.change("POST", "/api/chats", {"project_id": public.id})).json()
    assert private["privacy"] == "private"

    async def saved(chat_id, message, text):
        page = await add_line(browser, public, text, message_id=message["id"], heading="steps",
                              privacy="public")
        return next(line["mark"] for line in page["lines"] if line["text"] == text)
    for chat_id, mark in ((public.chat, "cloud"), (private["id"], "local")):
        sent = await ask(browser, chat_id, request=chat_id)
        await events_of(browser, sent["reply"]["id"])
        for name, message in sent.items():
            assert await saved(chat_id, message, f"{name} {mark}") == mark
    await browser.change("PUT", f"/api/chats/{public.chat}/privacy", {"public": False})
    [question, _] = (await browser.get(f"/api/chats/{public.chat}")).json()["messages"]
    assert question["mark"] == "cloud" and await saved(public.chat, question, "3") == "local"


async def test_public_chats_are_for_public_projects(chat, browser, garden):
    for project_id in (None, garden.id):
        made = (await browser.change("POST", "/api/chats", {"project_id": project_id})).json()
        assert made["privacy"] == "private"
        for method, path, body in [("POST", "/api/chats", {"project_id": project_id, "public": True}),
                                   ("PUT", f"/api/chats/{made['id']}/privacy", {"public": True, "seen": 0})]:
            assert problem(await browser.change(method, path, body)) == (409, "private_project")
    assert {row["privacy"] for row in (await browser.get("/api/chats")).json()} == {"private"}


async def test_a_chat_goes_public_as_it_was_shown(chat, browser, public):
    address = f"/api/chats/{(await browser.change('POST', '/api/chats', {'project_id': public.id})).json()['id']}"
    chat.hold.clear()
    sent = await ask(browser, address.rpartition("/")[2])
    busy = await browser.change("PUT", f"{address}/privacy", {"public": True, "seen": 2})
    assert busy.status_code == 409 and busy.json() == {
        "code": "busy", "message": "This chat is still answering. Wait for it, or stop it."}
    chat.hold.set()
    await events_of(browser, sent["reply"]["id"])
    for seen in (0, 1, 3, None):
        changed = await browser.change("PUT", f"{address}/privacy", {"public": True, "seen": seen})
        assert changed.status_code == 409 and changed.json() == {
            "code": "chat_changed", "message": "This chat was changed meanwhile. Read it again first."}
    assert [message["mark"] for message in (await browser.get(address)).json()["messages"]] == ["local", "local"]
    shown = (await browser.change("PUT", f"{address}/privacy", {"public": True, "seen": 2})).json()
    assert shown["privacy"] == "public" and [message["mark"] for message in shown["messages"]] == ["cloud", "cloud"]
    assert {row["id"]: row["privacy"] for row in (await browser.get("/api/chats")).json()}[shown["id"]] == "public"
    back = (await browser.change("PUT", f"{address}/privacy", {"public": False})).json()
    assert back["privacy"] == "private" and back["messages"] == shown["messages"]


async def test_gemini_answers_and_says_what_was_sent(chat, browser, public):
    status = (await browser.get("/api/status")).json()
    assert [model["id"] for model in status["cloud"] if model["ready"]] == [LITE, "gemini-helium"]
    sent = await ask(browser, public.chat, "beans?", model=LITE)
    assert sent["user"]["sent_out"] == sent["reply"]["sent_out"] == 0 and sent["user"]["mark"] == "cloud"
    end = (await events_of(browser, sent["reply"]["id"]))[-1][2]
    assert (end["content"], end["mark"], end["sent_out"]) == ("so far, so good", "cloud", 1)
    assert "warm soil" in str(chat.google.asked) and "hide the key" not in str(chat.google.asked)
    again = {"model": GEMMA, "think": False, "request_id": "r2"}
    local = (await browser.change("POST", f"/api/messages/{end['id']}/retry", again)).json()
    assert local["sent_out"] == 0
    await events_of(browser, local["id"])
    shown = (await browser.get(f"/api/chats/{public.chat}")).json()
    assert [(message["mark"], message["sent_out"]) for message in shown["messages"]] == [
        ("cloud", 0), ("cloud", 1), ("cloud", 0)]


async def test_notes_are_written_for_the_privacy_that_the_page_showed(chat, browser, public):
    """A page that still shows "private" would let words leave that were typed for this PC only. And the other way the
    person would count on Gemini reading them."""
    lines = {"lines": [{"id": "x", "heading": "steps", "text": SECRET}]}
    asks = [("POST", public.notes, {name: value for name, value in new_line(SECRET).items() if name != "privacy"}),
            ("PATCH", f"{public.notes}/{public.line['id']}",
             {"old_text": public.line["text"], "heading": "steps", "text": SECRET}),
            ("POST", f"{public.notes}/versions/1/restore", {}),
            ("POST", f"/api/chats/{public.chat}/draft/save", lines)]
    before = chat.store.notes(public.id)
    for now, shown in (("public", "private"), ("private", "public")):
        if now == "private":
            await browser.change("PUT", f"{public.address}/privacy", {"public": False})
        for method, address, body in asks:
            stale = await browser.change(method, address, {**body, "privacy": shown})
            assert (stale.status_code, stale.json()) == (409, {"code": "changed", "message": api.CHANGED}), address
            for wrong in (body, {**body, "privacy": None}, {**body, "privacy": "other"}):
                assert problem(await browser.change(method, address, wrong)) == (422, "bad_request"), address
    assert chat.store.notes(public.id) == before


@pytest.mark.parametrize("what", [
    "project private", "chat private", "chat deleted", "project deleted", "file", "line taken back", "line changed",
    "line removed", "notes restored", "project changed", "place replaced", "data files", "draft saved"])
async def test_gemini_stops_when_something_is_taken_back(chat, browser, public, monkeypatch, what):
    """Each as it is asked for over the routes, while the answer is being written."""
    line, its = f"{public.address}/notes/{public.line['id']}", public.line["text"]
    if what == "draft saved":
        monkeypatch.setattr(Drafter, "save", lambda *args: (0, 1))
    change = {
        "project private": ("PUT", f"{public.address}/privacy", {"public": False}),
        "chat private": ("PUT", f"/api/chats/{public.chat}/privacy", {"public": False}),
        "chat deleted": ("DELETE", f"/api/chats/{public.chat}", None),
        "project deleted": ("DELETE", public.address, None),
        "file": ("POST", f"{public.address}/release", {"files": [public.file], "release": False}),
        "line taken back": ("PUT", f"{line}/mark", {"may_leave": False, "old_text": its}),
        "line changed": ("PATCH", line, {"old_text": its, "heading": "steps", "text": "Other", "privacy": "public"}),
        "line removed": ("DELETE", line, None),
        "notes restored": ("POST", f"{public.address}/notes/versions/1/restore", {"privacy": "public"}),
        "project changed": ("PUT", public.address, edited(*public.places, topic="Peas", privacy="public")),
        "place replaced": ("PUT", public.address, edited({**public.places[0], "id": None}, privacy="public")),
        "data files": ("PUT", public.address, edited({**public.places[0], "data_files": True}, privacy="public")),
        "draft saved": ("POST", f"/api/chats/{public.chat}/draft/save",
                        {"lines": [{"id": "x", "heading": "steps", "text": "x"}], "privacy": "public"})}[what]
    chat.google.go_on.clear()
    reply = (await ask(browser, public.chat, "beans?", model=LITE))["reply"]
    await until(lambda: "so far" in chat.store.path_to(reply["id"])[-1]["content"])
    answer = await browser.change(*change)
    assert answer.status_code in (200, 204), answer.text
    if what == "chat deleted":      # its text went with it
        async with asyncio.timeout(5):
            await chat.engine.idle()
        assert chat.store.get_chat(public.chat) is None and chat.store.sent_out(reply["id"]) == 1
        return
    async with asyncio.timeout(5):
        message = (await events_of(browser, reply["id"]))[-1][2]
    assert (message["state"], message["content"], message["mark"], message["sent_out"]) == ("stopped", "so far",
                                                                                           "local", 1)
    if what == "chat private":
        assert answer.json()["messages"][-1]["sent_out"] == 1


async def test_stop_counts_the_request_it_ended(chat, browser, public):
    chat.google.go_on.clear()
    reply = (await ask(browser, public.chat, "beans?", model=LITE))["reply"]
    await until(lambda: "so far" in chat.store.path_to(reply["id"])[-1]["content"])
    stopped = (await browser.change("POST", f"/api/messages/{reply['id']}/stop")).json()
    assert (stopped["state"], stopped["sent_out"]) == ("stopped", 1)


async def test_an_answer_stopped_while_it_connects_sent_nothing(chat, browser, public):
    """The stop, the end and every later look say the same."""
    chat.google.connected.clear()
    reply = (await ask(browser, public.chat, "beans?", model=LITE))["reply"]
    async with asyncio.timeout(5):
        await chat.google.reached.wait()
    stopped = (await browser.change("POST", f"/api/messages/{reply['id']}/stop")).json()
    end = (await events_of(browser, reply["id"]))[-1][2]
    await chat.engine.idle()
    async with asyncio.timeout(5):
        while not chat.store._db.execute("SELECT 1 FROM calls WHERE message_id = ?", (reply["id"],)).fetchone():
            await asyncio.sleep(0.01)
    shown = (await browser.get(f"/api/chats/{public.chat}")).json()["messages"][-1]
    assert [(one["state"], one["sent_out"]) for one in (stopped, end, shown)] == [("stopped", 0)] * 3
    assert chat.google.asked == []


async def test_what_leaves_nothing_to_take_back_does_not_stop_gemini(chat, browser, public):
    chat.google.go_on.clear()
    reply = (await ask(browser, public.chat, "beans?", model=LITE))["reply"]
    await until(lambda: "so far" in chat.store.path_to(reply["id"])[-1]["content"])
    await add_line(browser, public, "One more", heading="steps", privacy="public")
    assert (await release(browser, public.id, "b.md")).json() == {"not_released": []}
    busy = await browser.change("PATCH", f"/api/chats/{public.chat}", {"project_id": None})
    assert problem(busy) == (409, "busy")           # an answer that runs keeps its chat where it is
    chat.google.go_on.set()
    assert (await events_of(browser, reply["id"]))[-1][2]["state"] == "done"


async def test_a_moved_chat_is_private(chat, browser, public, files):
    other = await make_project(browser, place(files("other", a_md="x")), name="Other")
    await make_public(browser, other["id"])
    for project_id in (other["id"], public.id, None):
        moved = await browser.change("PATCH", f"/api/chats/{public.chat}", {"project_id": project_id})
        assert moved.json()["privacy"] == "private"
    assert problem(await browser.change("POST", f"/api/chats/{public.chat}/messages", question(model=LITE))) == (
        409, "cloud_private")
    assert chat.google.asked == []


async def test_an_edit_does_not_release_words_while_the_project_goes_public(chat, browser, files, monkeypatch):
    """Its folders are checked first, and meanwhile the switch is pressed for the words of before."""
    made = await make_project(browser, place(files("notes")))
    checking, go_on, address = threading.Event(), threading.Event(), f"/api/projects/{made['id']}"

    def slow(kind, path, data_dir):
        checking.set()
        assert go_on.wait(10)
        return Path(path)
    monkeypatch.setattr(api, "check_place", slow)
    edit = edited(*made["places"], place(files("app", repo=True), "repo"), instructions=SECRET)
    first = asyncio.create_task(browser.change("PUT", address, edit))
    await until(checking.is_set)
    await make_public(browser, made["id"])
    go_on.set()
    assert problem(await first) == (409, "changed")
    assert chat.store.project(made["id"])["instructions"] == ""


async def test_an_edit_says_what_the_page_showed(chat, browser, files):
    made = await make_project(browser, place(files("notes")))
    address, edit = f"/api/projects/{made['id']}", project(*made["places"], instructions=SECRET)
    await make_public(browser, made["id"])
    stale = await browser.change("PUT", address, {**edit, "privacy": "private"})
    assert stale.status_code == 409 and stale.json() == {"code": "changed", "message": api.CHANGED}
    for body in (edit, {**edit, "privacy": "other"}, {**edit, "privacy": None}):
        assert problem(await browser.change("PUT", address, body)) == (422, "bad_request")
    assert chat.store.project(made["id"])["instructions"] == ""
    assert (await browser.change("PUT", address, {**edit, "privacy": "public"})).json()["instructions"] == SECRET
    for privacy in ("private", "public"):       # a new one is private, and nothing else can be asked for
        assert problem(await browser.change("POST", "/api/projects", {**edit, "privacy": privacy})) == (
            422, "bad_request")


async def test_an_edit_stops_gemini_only_for_what_it_reads(chat, browser, public, files):
    chat.google.go_on.clear()
    reply = (await ask(browser, public.chat, "beans?", model=LITE))["reply"]
    await until(lambda: "so far" in chat.store.path_to(reply["id"])[-1]["content"])
    edit = edited({**public.places[0], "name": "Attic"}, place(files("app", repo=True), "repo"),
                  privacy="public")
    assert (await browser.change("PUT", public.address, edit)).status_code == 200
    chat.google.go_on.set()
    end = (await events_of(browser, reply["id"]))[-1][2]
    assert (end["state"], end["mark"]) == ("done", "cloud")


async def test_an_answer_that_ran_when_it_was_shown_is_not_released(chat, browser, public):
    address = f"/api/chats/{(await browser.change('POST', '/api/chats', {'project_id': public.id})).json()['id']}"
    chat.hold.clear()
    sent = await ask(browser, address.rpartition("/")[2])
    shown = (await browser.get(address)).json()["messages"]
    seen = sum(message["state"] not in RUNNING for message in shown)
    assert (seen, len(shown)) == (1, 2)
    chat.hold.set()
    await events_of(browser, sent["reply"]["id"])
    for body, answer in (({"public": True, "seen": seen}, 409), ({"public": True, "seen": 2}, 200)):
        assert (await browser.change("PUT", f"{address}/privacy", body)).status_code == answer


@pytest.mark.parametrize("method, path, body", [
    ("GET", "leaving", None), ("GET", "changes", None),
    ("POST", "release", {"files": [{"place_id": "p", "path": "a.md", "sha": "1"}], "release": True})])
async def test_a_project_deleted_while_its_files_are_read_is_404(chat, browser, public, monkeypatch, method, path,
                                                                 body):
    await ask(browser, public.chat, model=GEMMA)        # changes are since a question
    await chat.engine.idle()
    reading, go_on, refresh = threading.Event(), threading.Event(), chat_projects._Worker.refresh

    def slow(*args):
        reading.set()
        assert go_on.wait(10)
        return refresh(*args)
    monkeypatch.setattr(chat_projects._Worker, "refresh", slow)
    asked = asyncio.create_task(browser.change(method, f"{public.address}/{path}", body))
    await until(reading.is_set)
    gone = asyncio.create_task(browser.change("DELETE", public.address))
    try:
        assert problem(await asked) == (404, "not_found")
    finally:
        go_on.set()
    assert (await gone).status_code == 204


# -- the page ----------------------------------------------------------------------------


async def test_page_files(chat, browser):
    kinds = {path: (await browser.get(path)).headers["content-type"].partition(";")[0]
             for path in ("/", "/manifest.webmanifest", "/assets/index-abc.js")}
    assert list(kinds.values()) == ["text/html", "application/manifest+json", "text/javascript"]
    for path in ("/index.html", "/assets", "/assets/", "/../outside.txt", "/%2e%2e/outside.txt",
                 "/assets/..%2f..%2foutside.txt", "/..%5coutside.txt", "//outside.txt", "/api/nothing"):
        url = httpx.URL(HOME).copy_with(raw_path=path.encode())      # as it is: httpx would tidy it up
        assert problem(await browser.get(url)) == (404, "not_found"), path


async def test_page_not_built_says_how(chat, tmp_path):
    browser = await chat.open(chat.build(tmp_path / "no-dist"))
    reply = await browser.get("/")
    assert reply.status_code == 503 and r"scripts\build_chat_ui.ps1" in reply.text
    assert (await browser.get("/api/chats")).status_code == 200


# -- the whole app -------------------------------------------------------------------------


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture
async def started(tmp_path, catalog, page, monkeypatch):
    """`async with started() as app`: the app on a real port with the stand-in model server."""
    opened = []
    monkeypatch.setattr(run, "ModelServer", partial(ModelServer, command=FAKE))
    monkeypatch.setattr(run, "PAGE_DIR", page)
    monkeypatch.setattr(run.webbrowser, "open", lambda url: opened.append(url) or True)

    @asynccontextmanager
    async def start(**changes):
        settings = ChatSettings(port=free_port(), server_port=free_port(), data_dir=tmp_path / "data", **changes)
        app_file = settings.data_dir / "app.json"
        opened.clear()
        with run._listen(settings.port) as sock:
            task = asyncio.create_task(run._run(settings, catalog, sock, no_adder))
            await until(lambda: opened or task.done())
            if task.done():
                task.result()
            async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{settings.port}", trust_env=False,
                                         timeout=10.0) as client:
                try:
                    yield SimpleNamespace(client=client, link=opened[0], opened=opened, settings=settings, task=task,
                                          app_file=app_file, stop=lambda: signal.raise_signal(signal.SIGINT))
                finally:
                    if not task.done():
                        signal.raise_signal(signal.SIGINT)
                    await asyncio.wait({task}, timeout=20)
    return start


async def test_ctrl_c_ends_an_open_stream_and_everything_else(started, capfd):
    async with started() as app:
        if os.name == "posix":
            assert stat.S_IMODE(app.app_file.stat().st_mode) == 0o600
        assert set(json.loads(app.app_file.read_text(encoding="utf-8"))) == {"url", "pid", "control"}
        home = f"http://127.0.0.1:{app.settings.port}"
        app.client.headers["Origin"] = home
        await sign_in(app.client, app.link)
        chat_id = (await app.client.post("/api/chats", json={})).json()["id"]
        sent = await app.client.post(f"/api/chats/{chat_id}/messages", json=question("slow " + "word " * 100))
        text, arrived = "", []
        async with app.client.stream("GET", f"/api/messages/{sent.json()['reply']['id']}/events") as stream:
            async for part in stream.aiter_text():
                text += part
                arrived.append(time.monotonic())
                if "event: text" in text and not app.task.done():
                    app.stop()              # again with each event: pressing it twice must not hurt
        events = parsed(text)
        assert events[-1][1] == "end" and events[-1][2]["state"] == "interrupted" and len(arrived) > 2
        await asyncio.wait_for(app.task, 10)
    assert not app.app_file.exists()
    for port in (app.settings.port, app.settings.server_port):
        with pytest.raises(OSError):
            socket.create_connection(("127.0.0.1", port), timeout=5)
    store = Store(app.settings.data_dir / "chat.db")
    assert store.get_chat(chat_id)["messages"][1]["content"].startswith(GEMMA)
    store.close()
    out, err = capfd.readouterr()
    assert out == f"Chat is running. Press Ctrl+C to stop it.\n{home}\n" and err == ""


async def test_answers_are_sent_at_once(started):
    """Without TCP_NODELAY the system holds the end of an answer back for a moment, 40 ms on Linux."""
    async with started() as app:
        connections = []
        for _ in range(3):
            await app.client.get("/")
        for one in psutil.Process().net_connections("tcp"):
            if one.laddr.port == app.settings.port and one.raddr:
                with socket.socket(fileno=os.dup(one.fd)) as sock:
                    connections.append(sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY))
        assert connections and all(connections)


async def test_ctrl_c_ends_the_folder_window(started, monkeypatch):
    windows = []
    monkeypatch.setattr(run, "FolderWindow", lambda: windows.append(window_that("time.sleep(60)")) or windows[0])
    async with started() as app:
        app.client.headers["Origin"] = f"http://127.0.0.1:{app.settings.port}"
        await sign_in(app.client, app.link)
        asking = asyncio.create_task(app.client.post("/api/folders/pick", json={}))
        await until(lambda: windows[0]._child)
        child, began = windows[0]._child, time.monotonic()
        app.stop()
        await asyncio.wait_for(app.task, 10)
        assert time.monotonic() - began < 4 and child.poll() is not None
        await asyncio.wait({asking})
        assert not asking.exception()


async def test_leaving_a_stream_is_quiet_and_a_too_long_body_is_answered(started, capfd):
    async with started() as app:
        app.client.headers["Origin"] = f"http://127.0.0.1:{app.settings.port}"
        await sign_in(app.client, app.link)
        chat_id = (await app.client.post("/api/chats", json={})).json()["id"]
        sent = await app.client.post(f"/api/chats/{chat_id}/messages", json=question("slow one"))
        path = f"/api/messages/{sent.json()['reply']['id']}/events"
        async with app.client.stream("GET", path) as stream:
            async for _ in stream.aiter_text():
                break
        assert parsed((await app.client.get(path)).text)[-1][2]["state"] == "done"      # it went on
        reply = await app.client.post(f"/api/chats/{chat_id}/messages", json=question("x" * 8_000_000))
        assert problem(reply) == (413, "too_large")
    assert capfd.readouterr().err == ""


async def test_second_start_opens_the_page_of_the_first(started, tmp_path, monkeypatch, capsys):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "app.json").write_text(json.dumps(     # left by an app that was killed
        {"url": f"http://127.0.0.1:{free_port()}", "pid": 1, "control": "old"}), encoding="utf-8")
    async with started() as app:
        chats = Store.__init__
        monkeypatch.setattr(Store, "__init__", lambda *a: pytest.fail("opened the store") or chats(*a))
        settings = SimpleNamespace(chat=app.settings)
        assert await asyncio.to_thread(run.cmd_app, settings, None) == 0
        first, second = app.opened
        assert second.startswith(f"http://127.0.0.1:{app.settings.port}/start?t=") and second != first
        assert (await app.client.get(second)).status_code == 303
        monkeypatch.setattr(run, "PORT_WAIT_S", 0.1)
        app.app_file.unlink()       # with no way to find the first, the second still keeps off its chats
        assert await asyncio.to_thread(run.cmd_app, settings, None) == 1
        out = capsys.readouterr().out
        assert "already running" in out and f"Another program is using port {app.settings.port}" in out
        assert "/start" not in out


async def test_failed_start_leaves_nothing(started, tmp_path, monkeypatch):
    async def fail(self):
        raise ServerError("not_installed")
    monkeypatch.setattr(ModelServer, "start", fail)
    with pytest.raises(ServerError):
        async with started():
            pass
    assert not (tmp_path / "data" / "app.json").exists()


async def test_a_model_server_left_behind_is_named_at_start(tmp_path, catalog, monkeypatch):
    monkeypatch.setattr("assistant.chat.server.PORT_WAIT_S", 0.1)
    with socket.socket() as left:
        left.bind(("127.0.0.1", 0))
        left.listen()
        taken = left.getsockname()[1]
        settings = ChatSettings(port=free_port(), server_port=taken, data_dir=tmp_path / "data")
        with run._listen(settings.port) as sock, pytest.raises(ServerError) as refused:
            await run._run(settings, catalog, sock, no_adder)
    assert f"port {taken}" in str(refused.value)
    assert "End llama-swap, then start the chat again." in str(refused.value)


async def test_ctrl_c_while_the_model_server_starts(tmp_path, catalog, page, monkeypatch):
    begun, ended = asyncio.Event(), []

    class SlowServer(LoadedServer):
        def __init__(self, models, chat):
            super().__init__()

        async def start(self):
            begun.set()
            await asyncio.sleep(60)

        async def stop(self):
            ended.append("stopped")
    monkeypatch.setattr(run, "ModelServer", SlowServer)
    monkeypatch.setattr(run.webbrowser, "open", lambda url: pytest.fail("opened"))
    settings = ChatSettings(port=free_port(), data_dir=tmp_path / "data")
    with run._listen(settings.port) as sock:
        task = asyncio.create_task(run._run(settings, catalog, sock, no_adder))
        await begun.wait()
        signal.raise_signal(signal.SIGINT)
        await asyncio.wait_for(task, 5)
    assert ended == ["stopped"] and signal.getsignal(signal.SIGINT) is signal.default_int_handler


async def test_strangers_print_nothing_and_our_errors_print_their_name(started, caplog):
    """Any website can open a WebSocket, or an https address on this port, which arrives as noise."""
    async with started() as app:
        port = app.settings.port
        for data in (f"GET /api/status HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: Upgrade\r\n"
                     "Upgrade: websocket\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: eA==\r\n\r\n",
                     "\x16\x03\x01\x02\x00", "nonsense\r\n\r\n", "GET /" + "x" * 70_000,
                     f"POST /start HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nOrigin: http://127.0.0.1:{port}\r\n"
                     "Transfer-Encoding: chunked\r\n\r\nnonsense\r\n"):
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(data.encode("latin-1"))
            writer.write_eof()
            await asyncio.wait_for(reader.read(), 5)
            writer.close()
        assert caplog.messages == []
        logging.getLogger("uvicorn.error").error("Exception: %s", SECRET, exc_info=RuntimeError(SECRET))
        asyncio.get_running_loop().call_soon(lambda: [][1])
        await asyncio.sleep(0.01)
        assert caplog.messages == ["RuntimeError in the app", "IndexError in the app"]
        assert not any(record.exc_info for record in caplog.records)


async def test_ctrl_c_does_not_wait_for_an_unfinished_upload_or_the_browser(started, caplog, monkeypatch):
    never, asked = threading.Event(), threading.Event()
    async with started() as app:
        await sign_in(app.client, app.link)
        monkeypatch.setattr(run.webbrowser, "open", lambda url: asked.set() or never.wait(30))
        opening = asyncio.create_task(run._open_browser("the link"))
        assert await asyncio.to_thread(asked.wait, 5)
        given = asyncio.Event()

        async def endless():
            yield b"{"
            given.set()
            await asyncio.sleep(60)
        headers = {**CHANGE, "Origin": f"http://127.0.0.1:{app.settings.port}"}
        upload = asyncio.create_task(app.client.post("/api/chats", content=endless(), headers=headers))
        await given.wait()
        await asyncio.sleep(0.05)
        began = time.monotonic()
        app.stop()
        await asyncio.wait_for(app.task, 10)
        assert time.monotonic() - began < 3
        for task in (upload, opening):
            task.cancel()
        await asyncio.wait({upload, opening})
        never.set()
    assert caplog.messages == []


async def test_ctrl_c_while_the_browser_opener_blocks(tmp_path, catalog, page):
    """In a process of its own: a thread that blocks must not hold up its end either."""
    code = f"""
import sys, time
sys.path[:0] = [{str(ROOT)!r}]
from types import SimpleNamespace
from functools import partial
from pathlib import Path
from assistant.chat import run
async def nothing(): pass
from assistant.chat.models import Catalog
from assistant.chat.server import ModelServer
from assistant.config import ChatSettings
run.ModelServer = partial(ModelServer, command={FAKE!r})
run._catalog = lambda settings: Catalog({{}}, {{}}, {{}})
run.webbrowser.open = lambda url: print("opening", flush=True) or time.sleep(60)
chat = ChatSettings(port={free_port()}, server_port={free_port()}, data_dir=Path({str(tmp_path / "data")!r}))
run._adder = lambda settings, engine: SimpleNamespace(close=nothing)
sys.exit(run.cmd_app(SimpleNamespace(chat=chat), None))
"""
    # Windows can send Ctrl+Break to another process, but not Ctrl+C, and only to a group of its own.
    ctrl_c = getattr(signal, "CTRL_BREAK_EVENT", signal.SIGINT)
    child = await asyncio.create_subprocess_exec(
        sys.executable, "-c", code, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    try:
        async with asyncio.timeout(20):
            while b"opening" not in await child.stdout.readline():
                assert child.returncode is None
            child.send_signal(ctrl_c)
            began = time.monotonic()
            _, err = await child.communicate()
        assert (child.returncode, err) == (0, b"") and time.monotonic() - began < 4
    finally:
        if child.returncode is None:
            child.kill()


@pytest.mark.parametrize("answer", [False, run.webbrowser.Error("no browser")])
async def test_a_browser_that_does_not_open_says_what_to_do(started, monkeypatch, capsys, answer):
    async with started() as app:
        def fail(url):
            app.opened.append(url)
            if answer:
                raise answer
            return False
        monkeypatch.setattr(run.webbrowser, "open", fail)
        capsys.readouterr()
        await run._open_browser("the link")
        assert await asyncio.to_thread(run.cmd_app, SimpleNamespace(chat=app.settings), None) == 0
        out = capsys.readouterr().out
        assert out.count("Your browser did not open. To sign in, run the same command again") == 2
        assert app.opened[1] == "the link" and "the link" not in out and "/start" not in out


@pytest.mark.parametrize("quick, first_opens, comes_up", [
    (True, True, True), (False, True, True), (False, False, True), (False, True, False)])
async def test_second_start_while_the_first_is_starting(
        tmp_path, catalog, page, monkeypatch, capsys, quick, first_opens, comes_up):
    """It opens the page itself: the first can be the one that starts with Windows, which opens none."""
    begun, go_on, opened, later, said = asyncio.Event(), asyncio.Event(), [], 0, ""
    asked, ask = threading.Event(), run._link_from_running_app

    def asks(path):
        asked.set()
        return ask(path)

    async def says(words):
        nonlocal said
        async with asyncio.timeout(20):
            while words not in said:
                await asyncio.sleep(0.01)
                said += capsys.readouterr().out

    class SlowServer(LoadedServer):
        def __init__(self, models, chat):
            super().__init__()

        async def start(self):
            begun.set()
            await go_on.wait()

        async def stop(self):
            pass
    monkeypatch.setattr(run, "ModelServer", SlowServer)
    monkeypatch.setattr(run, "PAGE_DIR", page)
    monkeypatch.setattr(run, "STARTING_S", 60 if quick else 0.1)
    monkeypatch.setattr(run, "_link_from_running_app", asks)
    # The second start's clock, which the test moves on: how fast the machine is does not matter.
    monkeypatch.setattr(run, "time", SimpleNamespace(monotonic=lambda: later, sleep=time.sleep))
    monkeypatch.setattr(run.webbrowser, "open", lambda url: opened.append(url) or True)
    settings = ChatSettings(port=free_port(), data_dir=tmp_path / "data")
    with run._listen(settings.port) as sock:
        first = asyncio.create_task(run._run(settings, catalog, sock, no_adder, open_page=first_opens))
        await begun.wait()
        second = asyncio.create_task(asyncio.to_thread(run.cmd_app, SimpleNamespace(chat=settings), None))
        if quick:
            assert await asyncio.to_thread(asked.wait, 20)
        else:
            await says(run.WAITING)
        assert not second.done() and opened == []
        if comes_up:
            monkeypatch.setattr(run, "STARTING_S", 60)
            go_on.set()
            assert await asyncio.wait_for(second, 60) == 0
            await until(lambda: len(set(opened)) == 1 + first_opens)
        else:
            later = run.WAIT_S
            assert await asyncio.wait_for(second, 60) == 1 and opened == []
        signal.raise_signal(signal.SIGINT)
        await asyncio.wait_for(first, 20)
    said += capsys.readouterr().out
    assert ("already running" if comes_up else run.STILL_STARTING) in said
    assert said.count(run.WAITING) == (not quick)
    assert "Another program" not in said
