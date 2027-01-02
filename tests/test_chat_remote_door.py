"""The outside door: who comes through Tailscale Serve, pairing with a code, and what ends when a device goes."""
import asyncio
import json
import logging
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")

from fastapi import APIRouter

from assistant.chat import api, locks as chat_locks
from assistant.chat.engine import Refused
from assistant.chat.locks import OUTSIDE, Locks
from test_chat_api import (  # noqa: F401  (the fixtures: the app in this process, and the whole app on a port)
    CHANGE, GEMMA, HOME, HOST, LITE, PAGE, SECRET, all_routes, anyio_backend, ask, browser, catalog, chat, events_of,
    files, is_read, make_project, new_chat, no_real_machine, page, parsed, place, problem, project, question, sign_in,
    started, store, until)

DESK = "desk.example.ts.net"
AWAY = f"https://{DESK}"
LOGIN = "van@example.com"
SERVE = {"Tailscale-User-Login": LOGIN, "Tailscale-User-Name": "Van", "X-Forwarded-Host": DESK,
         "X-Forwarded-Proto": "https", "X-Forwarded-For": "100.64.0.2"}       # what Serve adds
AWAY_CHANGE = {"Origin": AWAY, "Content-Type": "application/json"}
REFUSED = {"code": "refused", "message": "The app only answers its own page."}

# Every route is in one of these two, or test_every_route_is_decided fails. Think before adding to the first.
FROM_OUTSIDE = {
    ("GET", "/{path:path}"), ("POST", "/api/pair"), ("GET", "/api/me"), ("GET", "/api/status"),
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
    # These two only back to private: see test_a_phone_can_only_take_back
    ("PUT", "/api/projects/{project_id}/privacy"), ("PUT", "/api/chats/{chat_id}/privacy")}
DESKTOP_ONLY = {
    ("GET", "/start"), ("POST", "/local/link"), ("GET", "/api/devices"), ("DELETE", "/api/devices/{device_id}"),
    ("GET", "/api/models/found"), ("POST", "/api/models/look"), ("POST", "/api/models/add"),
    ("POST", "/api/models/add/cancel"), ("POST", "/api/models/add/dismiss"),
    ("GET", "/api/remote"), ("POST", "/api/remote/on"), ("POST", "/api/remote/off"), ("POST", "/api/remote/code"),
    ("POST", "/api/remote/startup"), ("POST", "/api/projects"), ("PUT", "/api/projects/{project_id}"),
    ("DELETE", "/api/projects/{project_id}"), ("POST", "/api/projects/{project_id}/refresh"),
    ("POST", "/api/folders/pick"), ("GET", "/api/projects/{project_id}/leaving"),
    ("POST", "/api/projects/{project_id}/release"), ("PUT", "/api/projects/{project_id}/notes/{line_id}/mark")}

pytestmark = pytest.mark.anyio


@pytest.fixture
async def away(chat):
    """The door is open. `away()` is a browser on another device; it sends what Serve adds and what the page's
    script sends with a change. `await away.paired()` is one that has paired."""
    chat.locks.open_door(DESK, LOGIN)
    clients = []

    def device(built=chat):
        client = httpx.AsyncClient(transport=httpx.ASGITransport(built.app), base_url=AWAY, headers=SERVE)
        clients.append(client)

        async def change(method, path, body=None, **headers):
            content = None if body is None else json.dumps(body)
            return await client.request(method, path, content=content, headers={**AWAY_CHANGE, **headers})
        client.change = change
        return client

    async def paired(name="iPhone"):
        client = device()
        reply = await pair(client, chat.locks.new_code().code, name)
        assert reply.status_code == 201, reply.text
        client.headers[PAGE] = reply.json()["page_key"]
        return client
    device.paired = paired
    yield device
    for client in clients:
        await client.aclose()


async def pair(client, code, name="iPhone"):
    return await client.change("POST", "/api/pair", {"code": code, "name": name})


def device_id(chat, name="iPhone"):
    return next(device["id"] for device in chat.store.list_devices() if device["name"] == name)


def wrong(code):
    return ("B" if code[0] == "A" else "A") + code[1:]


# -- which door a request came to ------------------------------------------------------


async def test_the_page_is_served_and_the_api_asks_for_pairing(chat, away):
    phone = away()
    for path in ("/", "/manifest.webmanifest", "/assets/index-abc.js"):
        assert (await phone.get(path)).status_code == 200
    reply = await phone.get("/api/me")
    assert reply.status_code == 401 and reply.json() == {
        "code": "not_paired", "message": "Pair this device with a code from your desktop."}


async def test_exactly_what_serve_sends(chat, away):
    """The headers seen on a Windows desktop with Tailscale 1.106.6, with another account and name."""
    async def send(method, path, content=None, **more):
        request = httpx.Request(method, AWAY + path, content=content, headers=[
            ("Host", DESK), ("User-Agent", "Mozilla/5.0 (Linux; Android 16)"), ("Accept", "*/*"),
            ("Accept-Encoding", "gzip"), ("Sec-Fetch-Site", "same-origin"), *more.items(),
            ("Tailscale-Headers-Info", "https://tailscale.com/s/serve-headers"), ("Tailscale-User-Login", LOGIN),
            ("Tailscale-User-Name", "Van Example"), ("Tailscale-User-Profile-Pic", "https://example.com/van.png"),
            ("X-Forwarded-For", "100.64.0.2"), ("X-Forwarded-Host", DESK), ("X-Forwarded-Proto", "https")])
        async with httpx.AsyncClient(transport=httpx.ASGITransport(chat.app)) as client:
            return await client.send(request)
    assert (await send("GET", "/")).status_code == 200
    assert problem(await send("GET", "/api/me")) == (401, "not_paired")
    body = json.dumps({"code": chat.locks.new_code().code, "name": "Galaxy A17"}).encode()
    paired = await send("POST", "/api/pair", body, **AWAY_CHANGE)
    assert paired.status_code == 201
    signed_in = {"Cookie": paired.headers["set-cookie"].partition(";")[0], PAGE: paired.json()["page_key"]}
    assert (await send("GET", "/api/me", **signed_in)).json() == {"kind": "remote", "name": "Galaxy A17"}
    assert (await send("POST", "/api/chats", b"", **AWAY_CHANGE, **signed_in)).status_code == 201
    assert problem(await send("GET", "/api/devices", **signed_in)) == (403, "desktop_only")
    chat.locks.close_door()
    assert problem(await send("GET", "/api/me", **signed_in)) == (403, "refused")


@pytest.mark.parametrize("change", [
    {"Tailscale-User-Login": None}, {"Tailscale-User-Login": "other@example.com"}, {"Tailscale-User-Login": ""},
    {"Tailscale-User-Login": LOGIN.upper()}, {"Tailscale-User-Login": f"{LOGIN}, {LOGIN}"},
    {"Tailscale-User-Login": None, "Tailscale_User_Login": LOGIN}, {"Tailscale_User_Login": LOGIN},
    {"tailscale_user-login": "other@example.com"}, {"X-Forwarded-Proto": None}, {"X-Forwarded-Proto": "http"},
    {"X-Forwarded-Proto": "https, http"}, {"Tailscale-Funnel-Request": "?1"}, {"Tailscale-Funnel-Request": "?0"},
    {"tailscale_funnel_request": "?1"}, {"Host": "other.example.ts.net"}, {"Host": f"{DESK}:443"},
    {"Host": f"{DESK}."}, {"Host": HOST}, {"Host": "127.0.0.1"}, {"Host": ""},
    {"Origin": "https://evil.test"}, {"Origin": f"http://{DESK}"}, {"Origin": HOME}, {"Origin": "null"},
    {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"}])
async def test_not_quite_the_outside_door_is_refused_as_any_stranger(chat, away, change):
    phone = await away.paired()
    headers = {name: value for name, value in {**SERVE, PAGE: phone.headers[PAGE], **change}.items()
               if value is not None}
    code = chat.locks.new_code().code
    async with httpx.AsyncClient(transport=httpx.ASGITransport(chat.app), base_url=AWAY, cookies=phone.cookies
                                 ) as client:
        for path in ("/", "/api/chats", "/api/devices", "/start"):
            reply = await client.get(path, headers=headers)
            assert (reply.status_code, reply.json()) == (403, REFUSED), path
        reply = await client.post("/api/pair", json={"code": code, "name": "x"}, headers={"Origin": AWAY, **headers})
        assert (reply.status_code, reply.json()) == (403, REFUSED)
    assert chat.locks.code.tries_left == 5 and (await phone.get("/api/chats")).status_code == 200


@pytest.mark.parametrize("twice", [
    ("Host", DESK), ("Host", HOST), ("Tailscale-User-Login", LOGIN), ("Tailscale-User-Login", "other@example.com"),
    ("X-Forwarded-Proto", "https"), ("Origin", AWAY)])
async def test_a_doubled_header_is_refused(chat, away, twice):
    phone = await away.paired()
    given = [("Host", DESK), ("Origin", AWAY), *SERVE.items(), (PAGE, phone.headers[PAGE])]
    for headers in ([*given, twice], [twice, *given]):
        request = httpx.Request("GET", f"{AWAY}/api/chats", headers=headers)
        assert problem(await phone.send(request)) == (403, "refused")


@pytest.mark.parametrize("name", [
    "Tailscale-User-Login", "tailscale_user_login", "TAILSCALE-FUNNEL-REQUEST", "Tailscale-Anything", "X-Forwarded-For",
    "x_forwarded_proto", "X-Forwarded-Host", "Forwarded"])
async def test_the_desktop_door_takes_nothing_a_proxy_passed_on(chat, browser, name):
    """Such as an older Serve or Funnel setting that leads to this port."""
    for path in ("/", "/api/chats"):
        reply = await browser.get(path, headers={name: "x"})
        assert (reply.status_code, reply.json()) == (403, REFUSED)
    link = chat.locks.new_link()
    assert problem(await browser.get(link, headers={name: "x"})) == (403, "refused")
    assert problem(await browser.post("/local/link", headers={"X-Local-Control": chat.locks.control, name: "x"})) == (
        403, "refused")
    assert (await browser.get(link)).status_code == 303


async def test_a_change_from_outside_needs_the_origin_and_json(chat, away):
    phone = await away.paired()
    assert problem(await phone.post("/api/chats", headers={"Content-Type": "application/json"})) == (403, "refused")
    for kind in ("text/plain", "application/x-www-form-urlencoded", ""):
        assert problem(await phone.change("POST", "/api/chats", {}, **{"Content-Type": kind})) == (415, "not_json")
        assert problem(await phone.change("POST", "/api/pair", {}, **{"Content-Type": kind})) == (415, "not_json")
    assert chat.store.list_chats() == []


async def test_a_closed_door_is_no_door(chat, away):
    phone = await away.paired()
    chat.locks.new_code()
    chat.locks.close_door()
    assert chat.locks.door is None and chat.locks.code is None
    for path in ("/", "/api/chats", "/api/devices", "/start"):
        reply = await phone.get(path)
        assert (reply.status_code, reply.json()) == (403, REFUSED)
    chat.locks.open_door(DESK, LOGIN)
    assert (await phone.get("/api/chats")).status_code == 200       # it stays paired
    with pytest.raises(ValueError):
        chat.locks.open_door(DESK, "")
    with pytest.raises(ValueError):
        chat.locks.open_door("", LOGIN)


async def test_another_account_or_name_closes_the_door_before(chat, away):
    phone = await away.paired()
    chat.locks.new_code()
    chat.locks.open_door(DESK, LOGIN)
    assert chat.locks.code                  # the same door
    chat.locks.open_door(DESK, "other@example.com")
    assert chat.locks.code is None
    assert problem(await phone.get("/api/chats")) == (403, "refused")


OPENED = {"Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}     # a page that opens in a tab of its own


@pytest.mark.parametrize("site", ["cross-site", "same-site", "none"])
async def test_the_page_opens_from_another_app(chat, away, site):
    """Android marks an address that a QR scanner or another app opens as from another site."""
    headers = {"Sec-Fetch-Site": site, **OPENED}
    for phone in (away(), await away.paired()):
        for path in ("/", "/?from=qr"):
            assert (await phone.get(path, headers=headers)).status_code == 200, path
        if site == "none":
            continue
        for path in ("/api/me", "/api/chats", "/assets/index-abc.js", "/start"):
            reply = await phone.get(path, headers=headers)
            assert (reply.status_code, reply.json()) == (403, REFUSED), path
        reply = await phone.change("POST", "/", {}, **headers)
        assert (reply.status_code, reply.json()) == (403, REFUSED)


@pytest.mark.parametrize("change", [
    {"Sec-Fetch-Mode": "cors"}, {"Sec-Fetch-Mode": "no-cors"}, {"Sec-Fetch-Mode": None},
    {"Sec-Fetch-Dest": "iframe"}, {"Sec-Fetch-Dest": "empty"}, {"Sec-Fetch-Dest": "script"}, {"Sec-Fetch-Dest": None},
    {"Tailscale-User-Login": "other@example.com"}, {"Origin": "https://evil.test"}])
async def test_only_a_page_that_is_opened_comes_from_another_site(chat, away, change):
    headers = {**SERVE, "Sec-Fetch-Site": "cross-site", **OPENED, **change}
    headers = {name: value for name, value in headers.items() if value is not None}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(chat.app), base_url=AWAY) as client:
        reply = await client.get("/", headers=headers)
        assert (reply.status_code, reply.json()) == (403, REFUSED)


@pytest.mark.parametrize("twice", [
    ("Sec-Fetch-Site", "cross-site"), ("Sec-Fetch-Mode", "navigate"), ("Sec-Fetch-Mode", "cors"),
    ("Sec-Fetch-Dest", "document"), ("Sec-Fetch-Dest", "iframe")])
async def test_a_doubled_fetch_header_does_not_open_the_page(chat, away, twice):
    given = [*SERVE.items(), ("Sec-Fetch-Site", "cross-site"), *OPENED.items()]
    for headers in ([*given, twice], [twice, *given]):
        reply = await away().send(httpx.Request("GET", f"{AWAY}/", headers=headers))
        assert problem(reply) == (403, "refused")


async def test_the_desktop_page_does_not_open_from_another_site(chat, browser):
    reply = await browser.get("/", headers={"Sec-Fetch-Site": "cross-site", **OPENED})
    assert (reply.status_code, reply.json()) == (403, REFUSED)


# -- what may be done from outside -------------------------------------------------------


async def test_every_route_is_decided(chat, away, browser):
    """Walks the app's own routes: one that is added must be put in one of the lists above, on purpose."""
    walk = all_routes(chat.app)
    routes = {(method, route.path) for route in chat.app.routes for method in route.methods}
    assert not FROM_OUTSIDE & DESKTOP_ONLY and routes == FROM_OUTSIDE | DESKTOP_ONLY
    assert OUTSIDE == FROM_OUTSIDE

    stranger, phone, removed = away(), await away.paired(), await away.paired("lost phone")
    chat.locks.end_device(device_id(chat, "lost phone"))
    addresses = dict(zip(walk, [(method, route.path) for route in chat.app.routes for method in route.methods]))
    for (method, path), route in addresses.items():
        got = [problem_or_status(await client.change(method, path)) for client in (stranger, removed, phone)]
        if route in DESKTOP_ONLY:
            assert got == [(403, "desktop_only")] * 3, route
        elif route == ("GET", "/{path:path}"):
            assert got == [(404, "not_found")] * 3
        elif route == ("POST", "/api/pair"):
            assert got == [(422, "bad_request")] * 3
        else:
            assert got[:2] == [(401, "not_paired")] * 2, route
            assert got[2] not in [(401, "not_paired"), (403, "desktop_only"), (403, "refused")], route
        if path not in ("/start", "/local/link", "/api/models/found",       # the last reads the cards
                        "/api/remote/on", "/api/remote/off"):       # these close the door: see below
            at_home = problem_or_status(await browser.change(method, path))
            assert at_home == (403, "refused") if route[1] == "/api/pair" else at_home[0] not in (401, 403), route
    for press in ("on", "off"):
        assert (await browser.change("POST", f"/api/remote/{press}")).status_code == 202
    chat.locks.open_door(DESK, LOGIN)
    reply = await phone.get("/api/devices")
    assert reply.json() == {"code": "desktop_only", "message": "That can only be done on your desktop."}


def problem_or_status(reply):
    return problem(reply) if reply.status_code >= 400 else (reply.status_code, None)


async def test_a_route_that_is_not_named_is_for_the_desktop(chat, away, browser):
    @chat.app.get("/later")
    async def later():
        return {}
    chat.app.router.routes.insert(0, chat.app.router.routes.pop())       # before the page, which takes every path
    assert problem(await (await away.paired()).get("/later")) == (403, "desktop_only")
    assert (await browser.get("/later")).status_code == 200


async def test_a_group_of_routes_is_for_the_desktop_and_fails_the_walk(chat, away, browser):
    """The lock cannot name what is in the group, also when an address in it is one of those on the list."""
    group = APIRouter(prefix="/api")
    for path in ("/later", "/me"):
        group.add_api_route(path, lambda: {"from": "the group"})
    chat.app.include_router(group)
    chat.app.router.routes.insert(0, chat.app.router.routes.pop())
    phone = await away.paired()
    for path in ("/api/later", "/api/me"):
        for client in (phone, away()):
            assert problem(await client.get(path)) == (403, "desktop_only")
        assert (await browser.get(path)).json() == {"from": "the group"}
    assert (await phone.get("/api/chats")).status_code == 200
    with pytest.raises(AssertionError, match="not with include_router"):
        all_routes(chat.app)


@pytest.mark.parametrize("path, status", [
    ("/api/devices/", (404, 401)), ("//api/devices", (404, 404)), ("/api//devices", (404, 401)),
    ("/API/devices", (404, 404)), ("/api/devices%2f", (404, 401)), ("/api%2fdevices", (403, 403)),
    ("/%61pi/devices", (403, 403)), ("/api/chats/..%2fdevices", (404, 401)),
    ("/api/devices%00", (404, 401)), ("/api/devices;x", (404, 401)),
    ("/api/devices?x=/api/chats", (403, 403)), ("/api", (404, 401)), ("/start/", (404, 404)),
    ("/%73tart", (403, 403)), ("/api/chats/", (404, 401))])
async def test_odd_addresses_open_nothing(chat, away, path, status):
    """The lock asks the app's own routes, so the two cannot read an address in different ways."""
    phone, stranger = await away.paired(), away()
    for client, expected in zip((phone, stranger), status):
        url = httpx.URL(AWAY).copy_with(raw_path=path.encode())
        reply = await client.get(url)
        assert reply.status_code == expected, reply.text
        assert reply.json()["code"] in ("not_found", "not_paired", "desktop_only")


@pytest.mark.parametrize("method", ["HEAD", "OPTIONS", "PUT", "TRACE"])
async def test_other_methods_are_not_on_the_list(chat, away, method):
    phone = await away.paired()
    for client in (phone, away()):
        for path in ("/", "/api/chats", "/api/pair", "/api/devices"):
            reply = await client.change(method, path)
            assert reply.status_code == 403 and "access-control-allow-origin" not in reply.headers, path


async def test_the_desktops_link_does_not_work_outside(chat, away):
    phone, link = away(), chat.locks.new_link()
    for path in (link.removeprefix(HOME), "/start"):
        assert problem(await phone.get(path)) == (403, "desktop_only")
    control = {"X-Local-Control": chat.locks.control}
    assert problem(await phone.change("POST", "/local/link", **control)) == (403, "desktop_only")
    assert not phone.cookies
    assert (await (await chat.open(signed_in=False)).get(link)).status_code == 303      # nor was it used up


async def test_a_chat_from_outside(chat, away, browser):
    phone = await away.paired()
    assert (await phone.get("/api/me")).json() == {"kind": "remote", "name": "iPhone"}
    assert (await browser.get("/api/me")).json() == {"kind": "desktop", "name": "Browser on this PC"}
    chat_id = await new_chat(phone)
    reply = (await ask(phone, chat_id))["reply"]
    assert (await events_of(phone, reply["id"]))[-1][2]["content"] == "Hello you"
    assert (await browser.get(f"/api/chats/{chat_id}")).json() == (await phone.get(f"/api/chats/{chat_id}")).json()
    assert (await phone.change("POST", f"/api/models/{GEMMA}/load")).status_code == 202
    assert (await phone.change("DELETE", f"/api/chats/{chat_id}")).status_code == 204


async def test_only_these_project_routes_work_from_outside(chat, away, browser, files):
    made = await make_project(browser, place(files("notes", a_md="one")))
    phone, address = await away.paired(), f"/api/projects/{made['id']}"
    for method, path, body in [
        ("POST", "/api/projects", project(*made["places"])), ("PUT", address, project(*made["places"], name="Mine")),
        ("DELETE", address, None), ("POST", f"{address}/refresh", None), ("POST", "/api/folders/pick", None)]:
        assert problem(await phone.change(method, path, body)) == (403, "desktop_only"), (method, path)
    assert [row["name"] for row in chat.store.list_projects()] == ["Garden"]

    assert [row["id"] for row in (await phone.get("/api/projects")).json()] == [made["id"]]
    assert (await phone.get(address)).status_code == (await phone.get(f"{address}/files")).status_code == 200
    chat_id = (await phone.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    reply = (await ask(phone, chat_id, scope={"use": "all"}))["reply"]
    assert [source["path"] for source in (await events_of(phone, reply["id"]))[-1][2]["sources"]] == ["a.md"]
    assert (await phone.change("PATCH", f"/api/chats/{chat_id}", {"project_id": None})).json()["project_id"] is None


async def test_a_phone_can_only_take_back(chat, away, browser, files):
    """It uses public chats and makes what is public private. Releasing anything is for the desktop."""
    made = await make_project(browser, place(files("notes", a_md="one")), instructions=SECRET)
    phone, address, opened = await away.paired(), f"/api/projects/{made['id']}", {"project_id": made["id"]}
    public, desktop_only = {"public": True, "shown": made["shown"]}, (403, "desktop_only")
    assert problem(await phone.change("PUT", f"{address}/privacy", public)) == desktop_only
    assert problem(await phone.change("POST", "/api/chats", {**opened, "public": True})) == (409, "private_project")
    assert (await browser.change("PUT", f"{address}/privacy", public)).status_code == 200
    line = {"heading": "steps", "text": "Buy seeds", "message_id": None, "quote": "", "privacy": "public"}
    [typed] = (await phone.change("POST", f"{address}/notes", line)).json()["lines"]
    assert typed["mark"] == "cloud"
    of_file = {"files": [{"place_id": made["places"][0]["id"], "path": "a.md", "sha": None}], "release": False}
    for method, path, body in [("GET", "leaving", None), ("POST", "release", of_file),
                               ("PUT", f"notes/{typed['id']}/mark", {"may_leave": False, "old_text": "Buy seeds"})]:
        assert problem(await phone.change(method, f"{address}/{path}", body)) == desktop_only, path

    asked = await phone.change("POST", "/api/chats", {**opened, "public": True})
    assert (asked.status_code, asked.json()["privacy"]) == (201, "public")
    of_chat = f"/api/chats/{asked.json()['id']}"
    reply = (await ask(phone, asked.json()["id"], model=LITE))["reply"]
    assert (await events_of(phone, reply["id"]))[-1][2]["sent_out"] == 1
    assert {model["ready"] for model in (await phone.get("/api/status")).json()["cloud"]} == {True}
    back = await phone.change("PUT", f"{of_chat}/privacy", {"public": False})
    assert (back.status_code, back.json()["privacy"]) == (200, "private")
    assert problem(await phone.change("PUT", f"{of_chat}/privacy", {"public": True, "seen": 2})) == desktop_only
    shown = await phone.change("PUT", f"{address}/privacy", {"public": False})
    assert shown.json()["privacy"] == "private" and chat.store.project(made["id"])["privacy"] == "private"
    # Not even the hash of the instructions, which could be guessed from it.
    assert not {"shown", "instructions"} & set(shown.json())
    path = json.dumps(made["places"][0]["path"])[1:-1]
    assert path not in shown.text + back.text and SECRET not in shown.text + back.text


async def test_a_paired_phone_can_use_the_notes(chat, away, browser, files):
    made = await make_project(browser, place(files("notes", a_md="one")), instructions=SECRET)
    phone, notes = await away.paired(), f"/api/projects/{made['id']}/notes"
    line = {"heading": "steps", "text": "Buy seeds", "message_id": None, "quote": "", "privacy": "private"}
    first = await phone.change("POST", notes, line)
    assert first.status_code == 201
    address = f"{notes}/{first.json()['lines'][0]['id']}"
    change = {"old_text": "Buy seeds", "heading": "steps", "text": "Buy beans", "privacy": "private"}
    replies = [first, await phone.change("PATCH", address, change), await phone.change("DELETE", address),
               await phone.get(f"{notes}/versions"), await phone.get(f"{notes}/versions/1"),
               await phone.change("POST", f"{notes}/versions/1/restore", {"privacy": "private"}),
               await phone.get(notes)]
    assert [reply.status_code for reply in replies[1:]] == [200] * 6
    assert replies[-1].json() == (await browser.get(notes)).json()
    assert [saved["text"] for saved in replies[-1].json()["lines"]] == ["Buy seeds"]
    path = json.dumps(made["places"][0]["path"])[1:-1]
    assert not any(path in reply.text or SECRET in reply.text for reply in replies)


async def test_a_paired_phone_can_draft_notes(chat, away, browser, files):
    made = await make_project(browser, place(files("notes", a_md="one")), instructions=SECRET)
    phone = await away.paired()
    chat_id = (await phone.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    await events_of(phone, (await ask(phone, chat_id))["reply"]["id"])
    address, line = f"/api/chats/{chat_id}/draft", {"id": "x", "heading": "steps", "text": "Buy seeds"}
    assert (await phone.change("POST", address, {"model": GEMMA})).status_code == 202
    await chat.engine.idle()
    shown = await phone.get(address)
    assert shown.json()["state"] == "ready" and shown.json() == (await browser.get(address)).json()
    assert SECRET not in shown.text and made["places"][0]["path"] not in shown.text
    again = await phone.change("POST", f"{address}/save", {"lines": [line], "privacy": "private"})
    assert problem(again) == (409, "changed")
    assert (await phone.change("DELETE", address)).status_code == 204


async def test_outside_never_sees_a_path_or_instructions(chat, away, browser, files, tmp_path):
    good = files("notes", a_md="Beans want warm soil.", big_md="x" * 1024**2 + "x", my_key="x")
    gone = files("app", repo=True, b_md="two")
    made = await make_project(browser, place(good), place(gone, "repo"), instructions=SECRET)
    await is_read(chat, made["id"])
    Path(gone).rename(f"{gone}-renamed")
    await browser.change("POST", f"/api/projects/{made['id']}/refresh")
    await is_read(chat, made["id"])
    phone, address = await away.paired(), f"/api/projects/{made['id']}"
    chat_id = (await phone.change("POST", "/api/chats", {"project_id": made["id"]})).json()["id"]
    reply = (await ask(phone, chat_id))["reply"]
    seen = [await phone.get(path) for path in (
        f"/api/messages/{reply['id']}/events", "/api/projects", address, f"{address}/files", "/api/chats",
        f"/api/chats/{chat_id}", "/api/status")]
    seen.append(await phone.change("PATCH", f"/api/chats/{chat_id}", {"title": "Beans"}))
    for answer in seen:
        assert answer.status_code == 200
        assert tmp_path.name not in answer.text and SECRET not in answer.text, answer.url

    shown = seen[2].json()
    assert set(shown) == {"id", "name", "topic", "created_at", "updated_at", "places", "index", "privacy"}
    assert [set(one) for one in shown["places"]] == [{"id", "kind", "name", "data_files"}] * 2
    index = shown["index"]
    assert index["state"] == "problem" and index["problems"] == [{"place": "app", "why": "was not found"}]
    assert {one["path"] for one in index["skipped"]} == {"big.md", ""}
    [answered] = [m for m in seen[5].json()["messages"] if m["role"] == "assistant"]
    assert answered["searched"]["problems"] == index["problems"]
    assert [(source["place"], source["path"]) for source in answered["sources"]] == [("notes", "a.md")]
    at_home = (await browser.get(address)).json()
    assert at_home["instructions"] == SECRET and [one["path"] for one in at_home["places"]] == [good, gone]


async def test_status_says_nothing_outside_about_adding_a_model(chat, away, browser, monkeypatch):
    monkeypatch.setattr(api.Adder, "status", lambda self: {"label": "New one"})
    phone = await away.paired()
    assert (await browser.get("/api/status")).json()["adding"] == {"label": "New one"}
    status = (await phone.get("/api/status")).json()
    assert status["adding"] is None and status["models"]


# -- cookies -------------------------------------------------------------------------------


async def test_the_outside_cookie(chat, away):
    phone = away()
    reply = await pair(phone, chat.locks.new_code().code)
    cookie = reply.headers["set-cookie"].lower().split("; ")
    assert cookie[0].startswith("__host-local_chat=") and "domain" not in reply.headers["set-cookie"].lower()
    assert set(cookie[1:]) == {"secure", "httponly", "samesite=strict", "path=/", "max-age=34560000"}
    assert set(reply.json()) == {"page_key"} and reply.json()["page_key"] not in reply.headers["set-cookie"]
    assert problem(await phone.get("/api/chats")) == (401, "not_paired")        # the cookie alone
    assert problem(await phone.get("/api/chats", headers={PAGE: "wrong"})) == (401, "not_paired")
    assert (await phone.get("/api/chats", headers={PAGE: reply.json()["page_key"]})).status_code == 200


async def test_a_cookie_does_not_open_the_other_door(chat, away, browser):
    phone = await away.paired()
    of_phone, of_desktop = phone.cookies["__Host-local_chat"], browser.cookies["local_chat"]
    page_keys = phone.headers[PAGE], browser.headers[PAGE]
    for name in ("local_chat", "__Host-local_chat"):
        stranger = away()
        cookie = {"Cookie": f"{name}={of_desktop}", PAGE: page_keys[1]}
        assert problem(await stranger.get("/api/chats", headers=cookie)) == (401, "not_paired")
        visitor = await chat.open(signed_in=False)
        cookie = {"Cookie": f"{name}={of_phone}", PAGE: page_keys[0]}
        assert problem(await visitor.get("/api/chats", headers=cookie)) == (401, "signed_out")
        reply = await visitor.get(chat.locks.new_link(), headers=cookie)       # it signs in as a device of its own
        assert reply.cookies["local_chat"] != of_phone
    assert [device["kind"] for device in chat.store.list_devices()].count("remote") == 1


# -- codes -----------------------------------------------------------------------------------


async def test_a_code_works_once(chat, away):
    code = chat.locks.new_code()
    assert chat.locks.code is code
    first, second = code.code.split("-")
    alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    assert len(first) == len(second) == 4 and set(first + second) <= set(alphabet)
    assert (await pair(away(), f" {first.lower()} {second}- ", "  My \n phone ")).status_code == 201
    assert chat.locks.code is None
    assert [(d["name"], d["kind"]) for d in chat.store.list_devices()] == [("My phone", "remote")]
    reply = await pair(away(), code.code)
    assert reply.status_code == 403 and reply.json() == {
        "code": "no_code", "message": "There is no code to use. Make a new one on your desktop."}


async def test_two_devices_with_one_code_at_the_same_moment(chat, away):
    code = chat.locks.new_code().code
    replies = await asyncio.gather(*(pair(away(), code, f"phone {number}") for number in range(5)))
    assert sorted(reply.status_code for reply in replies) == [201, 403, 403, 403, 403]
    assert len(chat.store.list_devices()) == 1


async def test_the_fifth_wrong_try_ends_the_code(chat, away):
    code = chat.locks.new_code().code
    said = [(await pair(away(), given)).json() for given in (wrong(code), "", "\u00e9\u2014", code[:-1], wrong(code))]
    assert [reply["code"] for reply in said] == ["wrong_code"] * 4 + ["no_code"]
    assert [reply["message"] for reply in said[:4]] == [
        "That code is not right. 4 tries left.", "That code is not right. 3 tries left.",
        "That code is not right. 2 tries left.", "That code is not right. 1 try left."]
    assert problem(await pair(away(), code)) == (403, "no_code") and chat.store.list_devices() == []


async def test_a_new_code_replaces_the_one_before(chat, away):
    old = chat.locks.new_code().code
    await pair(away(), wrong(old))
    new = chat.locks.new_code()
    assert new.tries_left == 5 and new.code != old
    assert problem(await pair(away(), old)) == (403, "wrong_code")
    assert (await pair(away(), new.code)).status_code == 201


async def test_a_code_expires(chat, away, monkeypatch):
    assert chat_locks.CODE_S == 300
    monkeypatch.setattr(chat_locks, "CODE_S", 0)
    code = chat.locks.new_code().code
    assert chat.locks.code is None
    assert problem(await pair(away(), code)) == (403, "no_code") and chat.store.list_devices() == []


async def test_no_code_without_the_door(chat, away):
    chat.locks.close_door()
    with pytest.raises(Refused) as refused:
        chat.locks.new_code()
    assert refused.value.code == "remote_off" and chat.locks.code is None


@pytest.mark.parametrize("body", [
    {"name": ""}, {"name": " \n"}, {"name": "x" * 61}, {"name": None}, {"code": 1}, {"kind": "desktop"},
    {"name": "\ud800"}, {"name": "\u001f"}, {"name": "\u0000"}, {"name": "a\u0000b"}, {"name": "\u200b"},
    {"name": "a\u200bb"}, {"name": "\u202eenohPi"}, {"name": "a\u2066b"}, {"name": "\ufeffa"}, {"name": "a\u007f"},
    {"name": "\u200d"}, {"name": "\u200d \ufe0f"}, {"name": "\u3164"}, {"name": "\u2800"}, {"name": "\ue000"},
    {"name": "a\U000e0061"}])
async def test_a_bad_name_does_not_use_the_code(chat, away, body):
    code = chat.locks.new_code().code
    reply = await away().change("POST", "/api/pair", {"code": code, "name": "iPhone", **body})
    assert problem(reply) == (422, "bad_request") and code not in reply.text
    assert chat.locks.code.tries_left == 5 and chat.store.list_devices() == []


@pytest.mark.parametrize("name, kept", [
    ("Van\u2019s  phone (2)", "Van\u2019s phone (2)"), (" " * 70 + "x" * 60 + "\n", "x" * 60), ("7", "7"),
    *[(name, name) for name in (
        "T\u00e9l\u00e9phone", "\u624b\u6a5f", "\u0647\u0627\u062a\u0641", "\u05d8\u05dc\u05e4\u05d5\u05df",
        "\u06af\u0648\u0634\u06cc\u200c\u0647\u0627",                   # Persian, with a zero-width non-joiner
        "\u0939\u093f\u0928\u094d\u0926\u0940", "\U0001f4f1", "\u2764\ufe0f",
        "\U0001f469\u200d\U0001f4bb",                                 # a woman at a laptop: two joined
        "\U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f")]])     # the flag of England
async def test_ordinary_names_in_any_language_are_kept(chat, away, name, kept):
    assert (await pair(away(), chat.locks.new_code().code, name)).status_code == 201
    assert [device["name"] for device in chat.store.list_devices()] == [kept]


async def test_a_browser_that_pairs_again_stays_one_device(chat, away):
    """Its storage, with the page key, can be cleared while the cookie stays."""
    phone = await away.paired()
    old_cookie = phone.cookies["__Host-local_chat"]
    del phone.headers[PAGE]
    assert problem(await pair(phone, wrong(chat.locks.new_code().code))) == (403, "wrong_code")
    assert len(chat.store.list_devices()) == 1 and phone.cookies["__Host-local_chat"] == old_cookie
    reply = await pair(phone, chat.locks.new_code().code, "New name")
    assert reply.status_code == 201 and phone.cookies["__Host-local_chat"] != old_cookie
    assert [device["name"] for device in chat.store.list_devices()] == ["New name"]


async def test_secrets_are_in_no_log_and_no_text_of_an_object(chat, away, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    phone, code = await away.paired(), chat.locks.new_code()
    await pair(away(), wrong(code.code))
    await phone.get("/api/devices")
    with pytest.raises(chat_locks.PairRefused) as refused:
        chat.locks.pair(wrong(code.code), "x")
    chat.locks.close_door()
    chat.locks.open_door(DESK, LOGIN)
    said = "".join(capfd.readouterr()) + "".join(record.getMessage() for record in caplog.records
                                                 if record.name != "httpx")         # the test's own client
    said += repr(code) + repr(chat.locks.door) + repr(refused.value)
    for secret in (code.code, code.code.replace("-", ""), DESK, LOGIN, phone.headers[PAGE],
                   phone.cookies["__Host-local_chat"]):
        assert secret not in said


# -- what ends when a device goes ----------------------------------------------------------


def remove_phone(chat):
    chat.locks.end_device(device_id(chat))


def close_door(chat):
    chat.locks.close_door()


def close_app(chat):
    chat.locks.close()


@pytest.mark.parametrize("ending", [remove_phone, close_door, close_app])
async def test_a_quiet_stream_ends_at_once_and_the_reply_goes_on(chat, away, browser, caplog, ending):
    phone, other = await away.paired(), await away.paired("laptop")
    chat.hold.clear()
    reply = (await ask(phone, await new_chat(phone), SECRET))["reply"]
    at_home, on_phone, on_laptop = [asyncio.create_task(client.get(f"/api/messages/{reply['id']}/events"))
                                    for client in (browser, phone, other)]
    await asyncio.sleep(0.05)
    ending(chat)
    with pytest.raises(ConnectionAbortedError):     # cut, so that no one takes what came for the whole answer
        await asyncio.wait_for(on_phone, 1)
    await asyncio.sleep(0)
    assert not at_home.done() and on_laptop.done() == (ending is not remove_phone)
    chat.hold.set()
    assert parsed((await at_home).text)[-1][2]["content"] == "Hello you"
    assert chat.store.path_to(reply["id"])[-1]["state"] == "done"
    refused = (401, "not_paired") if ending is remove_phone else (403, "refused")
    assert problem(await phone.get("/api/chats")) == refused
    await asyncio.wait({on_laptop})
    assert (on_laptop.exception() is None) == (ending is remove_phone)
    assert caplog.text == "" or all(record.name == "httpx" for record in caplog.records)
    assert chat.locks._visits == set()


@pytest.mark.parametrize("ending", [remove_phone, close_door, close_app])
@pytest.mark.parametrize("last_part_is_there", [False, True])
async def test_an_upload_under_way_does_nothing_any_more(chat, away, ending, last_part_is_there):
    phone = await away.paired()
    begun, go_on = asyncio.Event(), asyncio.Event()

    async def slowly():
        yield b"{"
        begun.set()
        await go_on.wait()
        yield b"}"
    upload = asyncio.create_task(phone.post("/api/chats", content=slowly(), headers=AWAY_CHANGE))
    await begun.wait()
    if last_part_is_there:
        go_on.set()             # the upload goes on in the same moment, after this
    ending(chat)
    reply = await asyncio.wait_for(upload, 1)
    assert problem(reply) == ((401, "not_paired") if ending is remove_phone else (403, "refused"))
    assert chat.store.list_chats() == []


async def test_a_pairing_under_way_ends_with_the_door(chat, away):
    phone, code = away(), chat.locks.new_code().code
    begun = asyncio.Event()

    async def slowly():
        yield json.dumps({"code": code, "name": "iPhone"}).encode()
        begun.set()
        await asyncio.sleep(60)
    pairing = asyncio.create_task(phone.post("/api/pair", content=slowly(), headers=AWAY_CHANGE))
    await begun.wait()
    chat.locks.close_door()
    chat.locks.open_door(DESK, LOGIN)       # even when another door opens at once
    assert problem(await asyncio.wait_for(pairing, 1)) == (403, "refused")
    assert chat.store.list_devices() == [] and not phone.cookies


async def test_a_request_that_waits_ends_too(chat, away, monkeypatch):
    phone = await away.paired()
    asked = asyncio.Event()

    async def never():
        asked.set()
        await asyncio.sleep(60)
    monkeypatch.setattr(chat.engine, "status", never)
    waiting = asyncio.create_task(phone.get("/api/status"))
    await asked.wait()
    remove_phone(chat)
    chat.locks.close_door()                 # ending it twice is harmless
    assert problem(await asyncio.wait_for(waiting, 1)) == (403, "refused")


async def test_nothing_more_is_sent_to_a_device_that_just_went(chat, away, monkeypatch):
    """Not even what was ready to go in that same moment."""
    phone = await away.paired()
    row = {"id": chat.store.create_chat()["id"], "title": SECRET}
    monkeypatch.setattr(chat.store, "list_chats", lambda: remove_from_elsewhere() or [row])

    def remove_from_elsewhere():
        for visit in chat.locks._visits:
            visit.end()
    reply = await phone.get("/api/chats")
    assert problem(reply) == (403, "refused") and SECRET not in reply.text


async def test_an_answer_the_network_holds_up_is_cut_and_not_left_half_done(chat, away):
    """The web server waits while the other side takes nothing. It must hear of the end, or it reports an error."""
    phone, waiting = await away.paired(), asyncio.Event()

    async def send(message):
        if message["type"] == "http.response.body":
            waiting.set()
            await asyncio.sleep(60)
    cookie = f"__Host-local_chat={phone.cookies['__Host-local_chat']}"
    headers = {"Host": DESK, **SERVE, PAGE: phone.headers[PAGE], "Cookie": cookie}
    scope = {"type": "http", "method": "GET", "path": "/api/chats", "query_string": b"",
             "headers": [(name.lower().encode(), value.encode()) for name, value in headers.items()]}
    answer = asyncio.create_task(chat.app(scope, None, send))
    await asyncio.wait_for(waiting.wait(), 1)
    remove_phone(chat)
    with pytest.raises(ConnectionAbortedError):
        await asyncio.wait_for(answer, 1)


@pytest.mark.parametrize("ending", [remove_phone, close_door])
async def test_a_large_answer_is_cut_between_its_parts(chat, away, browser, monkeypatch, ending):
    large = [{"id": chat.store.create_chat()["id"], "title": "x" * 1_000_000, "privacy": "private"}]
    monkeypatch.setattr(chat.store, "list_chats", lambda: large)
    phone, held, go_on = await away.paired(), asyncio.Event(), asyncio.Event()

    async def get(client, cookie, hold, **more):
        got = []

        async def send(message):
            got.append(message)
            if hold and len(got) == 4:
                held.set()
                await go_on.wait()
        headers = {"Cookie": f"{cookie}={client.cookies[cookie]}", PAGE: client.headers[PAGE], **more}
        scope = {"type": "http", "method": "GET", "path": "/api/chats", "query_string": b"",
                 "headers": [(name.lower().encode(), value.encode()) for name, value in headers.items()]}
        try:
            await chat.app(scope, None, send)
        except ConnectionAbortedError:
            got.append("cut")
        return got

    def whole(got):
        assert [message["more_body"] for message in got[1:]] == [True] * (len(got) - 2) + [False]
        assert int(dict(got[0]["headers"])[b"content-length"]) == sum(len(message["body"]) for message in got[1:])
        return json.loads(b"".join(message["body"] for message in got[1:]))
    outside = "__Host-local_chat"
    complete = await get(phone, outside, False, Host=DESK, **SERVE)
    assert whole(complete) == large and max(len(message["body"]) for message in complete[1:]) <= 65_536
    cut = asyncio.create_task(get(phone, outside, True, Host=DESK, **SERVE))
    await asyncio.wait_for(held.wait(), 1)
    ending(chat)
    got = await asyncio.wait_for(cut, 1)
    assert len(got) == 5 and got[-1] == "cut"
    at_home = await get(browser, "local_chat", False, Host=HOST)
    assert len(at_home) == 2 and json.loads(at_home[1]["body"]) == large        # in one piece, as before


async def test_the_desktop_removes_devices_and_itself(chat, away, browser):
    phone = await away.paired()
    devices = (await browser.get("/api/devices")).json()
    assert [(d["name"], d["kind"], d["this_device"]) for d in devices] == [
        ("Browser on this PC", "desktop", True), ("iPhone", "remote", False)]
    chat.hold.clear()
    reply = (await ask(browser, await new_chat(browser)))["reply"]
    streams = [asyncio.create_task(client.get(f"/api/messages/{reply['id']}/events")) for client in (phone, browser)]
    await asyncio.sleep(0.05)
    assert (await browser.change("DELETE", f"/api/devices/{devices[1]['id']}")).status_code == 204
    with pytest.raises(ConnectionAbortedError):
        await asyncio.wait_for(streams[0], 1)
    assert not streams[1].done() and problem(await phone.get("/api/me")) == (401, "not_paired")
    assert (await browser.change("DELETE", f"/api/devices/{devices[0]['id']}")).status_code == 204   # it is answered
    with pytest.raises(ConnectionAbortedError):
        await asyncio.wait_for(streams[1], 1)
    assert problem(await browser.get("/api/me")) == (401, "signed_out")


async def test_a_device_that_cannot_be_removed_still_loses_its_open_requests(chat, away):
    phone = await away.paired()
    chat.hold.clear()
    reply = (await ask(phone, await new_chat(phone)))["reply"]
    stream = asyncio.create_task(phone.get(f"/api/messages/{reply['id']}/events"))
    await asyncio.sleep(0.05)
    chat.store._db.execute("PRAGMA query_only = ON")
    with pytest.raises(sqlite3.OperationalError):
        chat.locks.end_device(device_id(chat))
    with pytest.raises(ConnectionAbortedError):
        await asyncio.wait_for(stream, 1)
    chat.store._db.execute("PRAGMA query_only = OFF")


async def test_a_closing_app_opens_no_door(chat):
    """Serve can be up a moment after the app was asked to stop."""
    chat.locks.close()
    chat.locks.open_door(DESK, LOGIN)
    assert chat.locks.door is None


# -- the whole app -------------------------------------------------------------------------


@pytest.fixture
def made(monkeypatch):
    """The Locks of the app that `started` starts."""
    made = []

    class Kept(Locks):
        def __init__(self, *args):
            super().__init__(*args)
            made.append(self)
    monkeypatch.setattr(chat_locks, "Locks", Kept)
    return made


async def pair_at(app, locks):
    """What a paired device sends to the app on its port."""
    locks.open_door(DESK, LOGIN)
    headers = {**SERVE, "Host": DESK, **AWAY_CHANGE}
    reply = await app.client.post("/api/pair", headers=headers, json={"code": locks.new_code().code, "name": "iPhone"})
    assert reply.status_code == 201
    return {**headers, PAGE: reply.json()["page_key"], "Cookie": reply.headers["set-cookie"].partition(";")[0]}


async def test_on_a_real_port_a_large_answer_is_cut(started, made, monkeypatch, capfd):
    async with started() as app:
        locks = made[0]
        headers = await pair_at(app, locks)
        row = {"id": locks.store.create_chat()["id"], "title": "x" * 30_000_000}
        monkeypatch.setattr(locks.store, "list_chats", lambda: [row])
        arrived = 0
        with pytest.raises(httpx.RemoteProtocolError):
            async with app.client.stream("GET", "/api/chats", headers=headers) as stream:
                await asyncio.sleep(0.1)        # it takes nothing for a moment, as a slow phone
                locks.close_door()
                async for part in stream.aiter_bytes():
                    arrived += len(part)
        assert arrived < 15_000_000
    assert capfd.readouterr().err == ""


async def test_on_a_real_port_a_stream_is_cut_and_the_terminal_stays_quiet(started, made, caplog, capfd):
    async with started() as app:
        locks = made[0]
        phone = SimpleNamespace(headers=await pair_at(app, locks))
        chat_id = (await app.client.post("/api/chats", headers=phone.headers)).json()["id"]
        sent = await app.client.post(f"/api/chats/{chat_id}/messages", headers=phone.headers,
                                     json=question("slow one " + SECRET))
        path = f"/api/messages/{sent.json()['reply']['id']}/events"
        phone_id = locks.store.list_devices()[-1]["id"]
        with pytest.raises(httpx.RemoteProtocolError):
            async with app.client.stream("GET", path, headers=phone.headers) as stream:
                async for _ in stream.aiter_text():
                    locks.end_device(phone_id)      # again with an event that was on its way already
        assert problem(await app.client.get("/api/chats", headers=phone.headers)) == (401, "not_paired")
        await until(lambda: locks.store.get_chat(chat_id)["messages"][1]["state"] == "done")
        locks.open_door(DESK, LOGIN)
    assert locks.door is None               # closing the app closes it
    assert caplog.messages == [message for message in caplog.messages if message.startswith("HTTP Request")]
    assert capfd.readouterr().err == ""
