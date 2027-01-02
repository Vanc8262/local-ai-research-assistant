"""The one door to the internet: what may go through, and what is said when it does not work."""
import asyncio
import json
import logging
import socket
import sqlite3
import threading
from contextlib import asynccontextmanager

import anyio
import httpx
import pytest

import fake_model
from assistant.chat import outside as door
from assistant.chat.outside import CLOUD_MODELS, GEMINI_HOST, GITHUB_HOST, Blocked, Outside, Part
from assistant.chat.store import Store
from assistant.client import ChatResult

KEY = "AIza" + "k3Y" * 12               # put together here, so that no scanner trips over this file
LITE = "gemini-3.5-flash-lite"
MARKER = "zebrafinch"
ASKED = [Part("system", "Be brief.", "cloud"), Part("user", MARKER, "cloud")]

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def store(tmp_path):
    opened = Store(tmp_path / "chat.db")
    yield opened
    opened.close()


@pytest.fixture
def project(store):
    made = store.create_project("Notes", "", "", [])
    return store.set_project_privacy(made["id"], True)["id"]


@pytest.fixture
def chat(store, project):
    return store.create_chat(project, public=True)["id"]


class Site:
    """Stands in for Google or GitHub, and keeps what it was sent."""

    def __init__(self, *answers):
        self.answers, self.seen = list(answers), []
        self.transport = httpx.MockTransport(self.answer)

    async def answer(self, request):
        self.seen.append(request)
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if not isinstance(answer, (httpx.ConnectError, httpx.ConnectTimeout)):
            await fake_model.start(request)
        if isinstance(answer, Exception):
            raise answer
        if callable(answer):
            answer = await answer()
        return httpx.Response(answer.status_code, headers=answer.headers, content=answer.content)


def says(text="ok"):
    return httpx.Response(200, content=fake_model.sse({"content": text}))


def calls(store):
    return [(row["model"], row["destination"], row["outcome"])
            for row in store._db.execute("SELECT * FROM calls ORDER BY rowid")]


async def ask(outside, chat, parts=ASKED, model=LITE, think=False, message_id="m1"):
    result = ChatResult()
    async for _ in outside.stream(chat, model, parts, think, 500, result, message_id):
        pass
    return result


# -- Gemini ----------------------------------------------------------------------


async def test_a_public_chat_reaches_google_with_the_key_in_the_header_only(store, chat):
    google = Site(says())
    outside = Outside(store, {"GEMINI_API_KEY": f" {KEY}\n"}, google.transport)
    assert outside.ready and outside.models() == list(CLOUD_MODELS.values())
    assert (await ask(outside, chat)).content == "ok"
    await ask(outside, chat, think=True)
    plain, think = google.seen
    assert str(plain.url) == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    assert [name for name, value in plain.headers.items() if KEY in value] == ["authorization"]
    assert plain.headers["authorization"] == f"Bearer {KEY}" and KEY not in plain.content.decode()
    assert json.loads(plain.content) == {
        "model": LITE, "max_tokens": 500, "stream": True, "stream_options": {"include_usage": True},
        "reasoning_effort": "low",
        "messages": [{"role": "system", "content": "Be brief."}, {"role": "user", "content": MARKER}]}
    assert json.loads(think.content)["reasoning_effort"] == "high"
    assert calls(store) == [(LITE, GEMINI_HOST, "ok")] * 2 and store.sent_out("m1") == 2
    await outside.close()


def private_project(store, project, chat):
    store.set_project_privacy(project, False)


def private_chat(store, project, chat):
    store.make_chat_private(chat)


def moved_out(store, project, chat):
    store.move_chat(chat, None)


def deleted(store, project, chat):
    store.delete_chat(chat)


BLOCKS = [
    (private_project, ASKED, "private_project"), (private_chat, ASKED, "private_chat"),
    (moved_out, ASKED, "private_project"), (deleted, ASKED, "private_project"),
    (None, [], "held_back"), (None, [*ASKED, Part("user", "x", "local")], "held_back"),
    (None, [Part("user", "x", "Cloud")], "held_back"), (None, [Part("user", "x", None)], "held_back"),
    (None, [*ASKED, Part("user", "AKIA" + "A" * 16, "cloud")], "key_found"),
    (None, [Part("system", f"it is {KEY}", "cloud"), *ASKED], "key_found"),
    (None, [*ASKED, Part("user", "said: plain words only", "cloud")], "key_found"),
]


@pytest.mark.parametrize("change, parts, code", BLOCKS)
async def test_blocked_before_anything_is_sent(store, project, chat, change, parts, code):
    google = Site(says())
    outside = Outside(store, {"GEMINI_API_KEY": KEY, "MY_TOKEN": "plain words only"}, google.transport)
    if change:
        outside.check(chat, parts)          # it was fine when it was asked for
        change(store, project, chat)
    with pytest.raises(Blocked) as early:
        outside.check(chat, parts)
    assert calls(store) == []
    with pytest.raises(Blocked) as blocked:
        await ask(outside, chat, parts)
    assert early.value.code == blocked.value.code == str(blocked.value) == code
    assert google.seen == [] and calls(store) == [(LITE, GEMINI_HOST, "blocked")] and store.sent_out("m1") == 0
    await outside.close()


@pytest.mark.parametrize("env", [{}, {"GEMINI_API_KEY": " "}, {"GEMINI_API_KEY": f"{KEY}\n{KEY}"},
                                 {"GEMINI_API_KEY": KEY + "é"}])
async def test_without_a_key_that_can_be_sent(store, chat, env):
    google = Site(says())
    outside = Outside(store, env, google.transport)
    assert not outside.ready
    with pytest.raises(Blocked, match="^no_key$"):
        await ask(outside, chat)
    assert google.seen == [] and calls(store) == [(LITE, GEMINI_HOST, "blocked")]
    await outside.close()


async def test_the_gateway_is_a_second_lock(store, chat, monkeypatch):
    google = Site(says())
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, google.transport)
    monkeypatch.setattr(outside, "check", lambda chat_id, parts: None)
    with pytest.raises(Blocked, match="^held_back$"):
        await ask(outside, chat, [Part("user", MARKER, "local")])
    assert google.seen == [] and calls(store) == [(LITE, GEMINI_HOST, "blocked")]
    await outside.close()


async def test_an_unknown_model_is_not_asked(store, chat):
    google = Site(says())
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, google.transport)
    with pytest.raises(KeyError):
        await ask(outside, chat, model="gemma-4-e4b")
    assert google.seen == []
    await outside.close()


async def test_the_scan_leaves_the_app_free_and_all_else_is_checked_after_it(store, project, chat, monkeypatch):
    google, threads, parts = Site(says()), [], list(ASKED)
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, google.transport)
    loop = asyncio.get_running_loop()

    def scan(text, also):
        threads.append(threading.current_thread())
        if meanwhile:
            asyncio.run_coroutine_threadsafe(meanwhile(), loop).result(2)
        return False

    async def add():
        parts.append(Part("user", "not scanned", "cloud"))

    async def turn_private():
        store.set_project_privacy(project, False)

    monkeypatch.setattr(door, "holds_key", scan)
    meanwhile = add
    await ask(outside, chat, parts)
    assert threading.main_thread() not in threads and "not scanned" not in google.seen[0].content.decode()
    meanwhile = turn_private
    with pytest.raises(Blocked, match="^private_project$"):
        await ask(outside, chat)
    assert len(google.seen) == 1 and [outcome for *_, outcome in calls(store)] == ["ok", "blocked"]
    await outside.close()


@pytest.mark.parametrize("role", ["tool", "", None, MARKER, ["user"]])
async def test_a_part_has_one_of_three_roles(role):
    with pytest.raises(ValueError) as wrong:
        Part(role, "x", "cloud")
    assert MARKER not in str(wrong.value)


async def test_a_text_that_cannot_be_sent(store, chat):
    google = Site(says())
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, google.transport)
    result = await ask(outside, chat, [Part("user", MARKER + "\ud800", "cloud")])
    assert google.seen == [] and outside.trouble(result, LITE) == "The text holds a character that cannot be sent."
    await outside.close()


@asynccontextmanager
async def real_server(monkeypatch, body, on_connect):
    """A server on this PC in place of Google and GitHub. `on_connect` runs when the connection is just up."""
    from httpcore._backends.auto import AutoBackend

    received, over = bytearray(), asyncio.Event()

    async def serve(reader, writer):
        while part := await reader.read(65_536):
            received.extend(part)
            if b"\r\n\r\n" in received and not writer.is_closing():
                writer.write(b"HTTP/1.1 200 OK\r\nconnection: close\r\ncontent-length: %d\r\n\r\n" % len(body) + body)
                break
        await writer.drain()
        writer.close()
        over.set()

    connect = AutoBackend.connect_tcp

    async def connect_tcp(*args, **kwargs):
        connection = await connect(*args, **kwargs)
        on_connect()
        return connection

    server = await asyncio.start_server(serve, "127.0.0.1", 0)
    address = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
    monkeypatch.setattr(AutoBackend, "connect_tcp", connect_tcp)
    monkeypatch.setattr(door, "GEMINI_URL", address)
    monkeypatch.setattr(door, "GITHUB_URL", address)
    try:
        yield received, over
    finally:
        server.close()


@pytest.mark.parametrize("change, code", [(None, None), (private_project, "private_project"),
                                          (private_chat, "private_chat"), (moved_out, "private_project")])
async def test_what_changes_while_connecting_to_google(store, project, chat, monkeypatch, change, code):
    def on_connect():
        if change:
            change(store, project, chat)

    async with real_server(monkeypatch, fake_model.sse({"content": "ok"}), on_connect) as (received, over):
        outside = Outside(store, {"GEMINI_API_KEY": KEY})
        with anyio.fail_after(5):
            if change:
                with pytest.raises(Blocked, match=f"^{code}$"):
                    await ask(outside, chat)
            else:
                assert (await ask(outside, chat)).content == "ok"
            await over.wait()
        assert bool(received) is (change is None)
        assert [outcome for *_, outcome in calls(store)] == ["blocked" if change else "ok"]
        assert store.sent_out("m1") == (0 if change else 1)
        await outside.close()


@pytest.mark.parametrize("turns_private", [False, True])
async def test_what_changes_while_connecting_to_github(store, project, monkeypatch, turns_private):
    def on_connect():
        if turns_private:
            store.set_project_privacy(project, False)

    async with real_server(monkeypatch, b"{}", on_connect) as (received, over):
        outside = Outside(store, {})
        with anyio.fail_after(5):
            if turns_private:
                with pytest.raises(Blocked, match="^private_project$"):
                    await outside.repo_tree(project, "somebody", "repo")
            else:
                assert await outside.repo_tree(project, "somebody", "repo") is None
            await over.wait()
        assert bool(received) is not turns_private
        assert calls(store) == [(None, GITHUB_HOST, "blocked" if turns_private else "ok")]
        await outside.close()


async def test_closing_the_stream_ends_the_request(store, chat):
    class Stalled(httpx.AsyncByteStream):
        closed = False

        async def __aiter__(self):
            yield b'data: {"choices": [{"delta": {"content": "first"}}]}\n\n'
            await anyio.sleep_forever()

        async def aclose(self):
            self.closed = True

    async def answer(request):
        await fake_model.start(request)
        return httpx.Response(200, stream=body)

    body, result = Stalled(), ChatResult()
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, httpx.MockTransport(answer))
    deltas = outside.stream(chat, LITE, ASKED, False, 500, result, "m1")
    assert (await anext(deltas)).text == "first"
    await deltas.aclose()
    assert body.closed and calls(store) == [(LITE, GEMINI_HOST, "stopped")]
    await outside.close()


def limit(quota):
    return httpx.Response(429, json=[{"error": {"message": MARKER, "details": [{"violations": [{"quotaId": quota}]}]}}])


LABEL = "Gemini 3.5 Flash-Lite"
KEY_REFUSED = "Google refused the request. Check the key in GEMINI_API_KEY."
BUSY = f"{LABEL} is busy. Try again later, or pick another model."
NO_CONNECTION = "Google could not be reached. Check the internet connection."
UNFINISHED = f"{LABEL} did not finish its answer. Try again, or pick another model."


@pytest.mark.parametrize("answer, words", [
    (limit("RequestsPerDayPerModel"), f"The free limit of {LABEL} for today is used up. It starts again at midnight "
                                      "Pacific time. You can pick another model."),
    (limit("RequestsPerMinutePerModel"), f"{LABEL} takes only a few questions a minute for free. "
                                         "Try again in a minute."),
    (limit("Other"), f"The free limit of {LABEL} is reached for now. Try again later, or pick another model."),
    (httpx.Response(400, text=MARKER), "Google refused the request. The chat may be too long, or the key in "
                                       "GEMINI_API_KEY is wrong."),
    *((httpx.Response(status, text=MARKER), KEY_REFUSED) for status in (401, 403)),
    (httpx.Response(404, text=MARKER), f"{LABEL} is not offered by Google any more."),
    *((httpx.Response(status, text=MARKER), BUSY) for status in (500, 503)),
    (httpx.ConnectError(MARKER), NO_CONNECTION), (httpx.ConnectTimeout(MARKER), NO_CONNECTION),
    (httpx.ReadTimeout(MARKER), UNFINISHED), (httpx.Response(200, text=""), UNFINISHED),
    (httpx.Response(302, headers={"location": "https://elsewhere.example/"}), UNFINISHED),
    (says(), ""),
])
async def test_what_went_wrong_in_plain_words(store, chat, answer, words):
    google = Site(answer)
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, google.transport)
    result = await ask(outside, chat)
    assert outside.trouble(result, LITE) == words
    assert MARKER not in repr(result) and len(google.seen) == 1
    outcome = "ok" if not words else "not_sent" if words == NO_CONNECTION else "error"
    assert calls(store) == [(LITE, GEMINI_HOST, outcome)] and store.sent_out("m1") == (outcome != "not_sent")
    await outside.close()


async def test_nothing_shows_the_key_or_a_text(store, chat, caplog):
    caplog.set_level(logging.DEBUG)
    outside = Outside(store, {"GEMINI_API_KEY": KEY}, Site(says()).transport, Site(httpx.Response(404)).transport)
    await ask(outside, chat)
    await outside.repo_tree(store.chat_row(chat)["project_id"], MARKER, MARKER)
    for shown in (repr(outside), repr(vars(outside)["_gemini"]), repr(ASKED), caplog.text):
        assert KEY not in shown and MARKER not in shown
    await outside.close()


# -- GitHub ----------------------------------------------------------------------


ABOUT = {"private": False, "visibility": "public", "default_branch": "main"}
TREE = {"truncated": False, "tree": [{"path": "a.md", "type": "blob", "sha": "1"},
                                     {"path": "b", "type": "tree", "sha": "2"},
                                     {"path": "b/c.py", "type": "blob", "sha": "3"},
                                     {"path": "sub", "type": "commit", "sha": "4"}]}


def answers(*bodies):
    return [httpx.Response(200, text=json.dumps(body)) for body in bodies]


def without(row, name):
    return {key: value for key, value in row.items() if key != name}


async def test_the_files_of_a_public_repo(store, project):
    github = Site(*answers({**ABOUT, "default_branch": "work/new"}, TREE))
    outside = Outside(store, {"GEMINI_API_KEY": KEY, "GITHUB_TOKEN": KEY}, github_transport=github.transport)
    assert await outside.repo_tree(project, "Somebody", "a.repo") == {"a.md": "1", "b/c.py": "3"}
    with pytest.raises(TypeError):          # every project gets this same one
        (await outside.repo_tree(project, "somebody", "a.repo"))["secret.txt"] = "5"
    assert [str(request.url) for request in github.seen] == [
        "https://api.github.com/repos/Somebody/a.repo",
        "https://api.github.com/repos/Somebody/a.repo/git/trees/work%2Fnew?recursive=1"]
    for request in github.seen:
        assert "authorization" not in request.headers and KEY not in repr(request.headers.raw)
    assert calls(store) == [(None, GITHUB_HOST, "ok")] * 2
    await outside.close()


@pytest.mark.parametrize("replies", [
    answers({**ABOUT, "private": True}), answers({**ABOUT, "visibility": "private"}),
    answers({**ABOUT, "visibility": "internal"}), answers({**ABOUT, "private": 0}), answers([ABOUT]), answers({}),
    *(answers(without(ABOUT, name), TREE) for name in ABOUT), answers({**ABOUT, "default_branch": ""}, TREE),
    answers(ABOUT, {**TREE, "truncated": True}), *(answers(ABOUT, without(TREE, name)) for name in TREE),
    answers(ABOUT, {**TREE, "tree": [{"path": "a.md", "type": "blob"}]}), answers(ABOUT, {**TREE, "tree": ["a.md"]}),
    answers(ABOUT, {**TREE, "tree": [{"path": "a.md", "type": "blob", "sha": None}]}),
    [httpx.Response(404, json=ABOUT)], [httpx.Response(200, text="<html>")],
    [httpx.Response(301, headers={"location": "https://api.github.com/repositories/1"}, json=ABOUT)],
    [httpx.Response(403, json={"message": "API rate limit exceeded"})], [httpx.Response(429)],
    *(answers({**ABOUT, "default_branch": name}, TREE) for name in (".", "..", "x" * 256, "\ud800", 5)),
    [*answers(ABOUT), httpx.Response(404)], [httpx.ConnectError("x")], [httpx.ReadTimeout("x")],
])
async def test_not_surely_public_is_none(store, project, replies):
    github = Site(*replies)
    outside = Outside(store, {}, github_transport=github.transport)
    assert await outside.repo_tree(project, "somebody", "repo") is None
    assert len(github.seen) <= 2 and all(request.url.host == GITHUB_HOST for request in github.seen)
    await outside.close()


@pytest.mark.parametrize("owner, name", [("..", "x"), ("x", ".."), ("x/y", "z"), ("x", "y?z"), ("", "x"), ("x", "y\n"),
                                         ("x", "%2e%2e")])
async def test_a_name_that_leads_elsewhere_is_not_asked(store, project, owner, name):
    github = Site(*answers(ABOUT, TREE))
    outside = Outside(store, {}, github_transport=github.transport)
    assert await outside.repo_tree(project, owner, name) is None and github.seen == []
    await outside.close()


async def test_github_gets_ten_seconds(store, project, monkeypatch):
    monkeypatch.setattr(door, "GITHUB_S", 0.05)

    async def never():
        await anyio.sleep_forever()

    outside = Outside(store, {}, github_transport=Site(never).transport)
    with anyio.fail_after(2):
        assert await outside.repo_tree(project, "somebody", "repo") is None
    assert calls(store) == [(None, GITHUB_HOST, "stopped")]
    await outside.close()


async def test_an_answer_is_kept_for_a_while(store, project, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(door.time, "monotonic", lambda: now[0])
    github = Site(*answers(ABOUT, TREE), httpx.Response(404), *answers(ABOUT, TREE))
    outside = Outside(store, {}, github_transport=github.transport)
    first, second = await asyncio.gather(outside.repo_tree(project, "somebody", "repo"),
                                         outside.repo_tree(project, "Somebody", "Repo"))
    assert first == second == {"a.md": "1", "b/c.py": "3"} and len(github.seen) == 2
    now[0] += 299
    assert await outside.repo_tree(project, "somebody", "repo") == first and len(github.seen) == 2
    now[0] += 2
    assert await outside.repo_tree(project, "somebody", "repo") is None and len(github.seen) == 3
    now[0] += 59
    assert await outside.repo_tree(project, "somebody", "repo") is None and len(github.seen) == 3
    now[0] += 2
    assert await outside.repo_tree(project, "somebody", "repo") == first and len(github.seen) == 5
    await outside.close()


async def test_github_is_not_asked_for_a_private_project(store, project):
    github = Site(*answers(ABOUT, TREE))
    outside = Outside(store, {}, github_transport=github.transport)
    await outside.repo_tree(project, "somebody", "repo")
    store.set_project_privacy(project, False)
    for private in (project, "no such project", None):
        with pytest.raises(Blocked, match="^private_project$"):
            await outside.repo_tree(private, "somebody", "repo")        # also when the answer is still kept
    assert len(github.seen) == 2 and calls(store)[2:] == [(None, GITHUB_HOST, "blocked")] * 3
    await outside.close()


async def test_a_project_that_turns_private_between_two_requests(store, project):
    async def turns_private():
        store.set_project_privacy(project, False)
        return httpx.Response(200, json=ABOUT)

    github = Site(turns_private, *answers(TREE))
    outside = Outside(store, {}, github_transport=github.transport)
    with pytest.raises(Blocked, match="^private_project$"):
        await outside.repo_tree(project, "somebody", "repo")
    assert len(github.seen) == 1 and [outcome for *_, outcome in calls(store)] == ["ok", "blocked"]
    await outside.close()


async def test_without_a_mock_no_test_reaches_the_internet(store, project, chat):
    outside = Outside(store, {"GEMINI_API_KEY": KEY})
    with pytest.raises(pytest.fail.Exception):
        await ask(outside, chat)
    with pytest.raises(pytest.fail.Exception):
        await outside.repo_tree(project, "somebody", "repo")
    await outside.close()


async def test_a_request_is_counted_before_its_first_byte(store, project, chat, monkeypatch):
    """So that it is also counted when the app is killed while Google answers."""
    async with real_server(monkeypatch, fake_model.sse({"content": "ok"}), lambda: seen.append(store.sent_out("m1"))
                           ) as (received, over):
        seen, outside = [], Outside(store, {"GEMINI_API_KEY": KEY})
        start_call = store.start_call

        def start(**call):
            assert not received
            number = start_call(**call)
            seen.append(store.sent_out(call["message_id"]))
            return number
        monkeypatch.setattr(store, "start_call", start)
        with anyio.fail_after(5):
            await ask(outside, chat)
        assert seen == [0, 1] and store.sent_out("m1") == 1
        assert [outcome for *_, outcome in calls(store)] == ["ok"]      # one row, completed
        await outside.close()


async def test_what_cannot_be_counted_is_not_sent(store, project, chat, monkeypatch):
    def full(**call):
        raise sqlite3.OperationalError("database or disk is full")

    async with real_server(monkeypatch, fake_model.sse({"content": "ok"}), lambda: None) as (received, over):
        monkeypatch.setattr(store, "start_call", full)
        outside = Outside(store, {"GEMINI_API_KEY": KEY})
        with anyio.fail_after(5):
            with pytest.raises(sqlite3.OperationalError):
                await ask(outside, chat)
            with pytest.raises(sqlite3.OperationalError):
                await outside.repo_tree(project, "somebody", "repo")
            await over.wait()
        assert not received
        await outside.close()


async def test_a_request_that_never_connected_was_not_sent(store, project, chat, monkeypatch):
    with socket.socket() as taken:          # bound but not listening, so a connection is refused
        taken.bind(("127.0.0.1", 0))
        for name in ("GEMINI_URL", "GITHUB_URL"):
            monkeypatch.setattr(door, name, f"http://127.0.0.1:{taken.getsockname()[1]}")
        outside = Outside(store, {"GEMINI_API_KEY": KEY})
        assert (await ask(outside, chat)).error == "ConnectError"
        assert await outside.repo_tree(project, "somebody", "repo") is None
    assert calls(store) == [(LITE, "127.0.0.1", "not_sent"),
                            (None, GITHUB_HOST, "not_sent")]
    assert store.sent_out("m1") == 0
    await outside.close()


async def test_a_request_that_is_stopped_while_it_connects_was_not_sent(store, project, chat, monkeypatch):
    from httpcore._backends.auto import AutoBackend

    connecting = asyncio.Event()

    async def never(*args, **kwargs):
        connecting.set()
        await asyncio.Event().wait()
    monkeypatch.setattr(AutoBackend, "connect_tcp", never)
    for name in ("GEMINI_URL", "GITHUB_URL"):
        monkeypatch.setattr(door, name, "http://127.0.0.1:9")
    outside = Outside(store, {"GEMINI_API_KEY": KEY})
    for asking in (ask(outside, chat), outside.repo_tree(project, "somebody", "repo")):
        connecting.clear()
        task = asyncio.create_task(asking)
        with anyio.fail_after(5):
            await connecting.wait()
        task.cancel()
        await asyncio.wait({task})
    assert [outcome for *_, outcome in calls(store)] == ["not_sent"] * 2 and store.sent_out("m1") == 0
    await outside.close()


async def test_a_request_that_fails_once_it_has_started_counts(store, project, chat, monkeypatch):
    """Google hangs up without a word: the text may have arrived."""
    async def hang_up(reader, writer):
        await reader.read(10)
        writer.close()
    server = await asyncio.start_server(hang_up, "127.0.0.1", 0)
    monkeypatch.setattr(door, "GEMINI_URL", f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}")
    outside = Outside(store, {"GEMINI_API_KEY": KEY})
    with anyio.fail_after(5):
        assert (await ask(outside, chat)).error
    assert [outcome for *_, outcome in calls(store)] == ["error"] and store.sent_out("m1") == 1
    await outside.close()
    server.close()
