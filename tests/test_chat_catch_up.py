"""Where the person left off in a project, what changed since in its repos and files, and the recap of it."""
import asyncio
import json
import logging
import os
import subprocess
import threading
from datetime import datetime
from pathlib import Path

import httpx
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")

import fake_model
from assistant.chat import catch_up, places as chat_places, projects as chat_projects
from assistant.chat.catch_up import MAX_READ, MAX_RECAP, commits_since, recap_messages, recap_text
from assistant.chat.notes import shortened
from assistant.chat.places import PlaceRefused
from assistant.chat.server import ServerError
from assistant.client import AsyncChatClient
from test_chat_api import (  # noqa: F401  (the fixtures: the app in this process)
    GEMMA, SECRET, anyio_backend, ask, browser, catalog, chat, events_of, files, make_project, new_chat, new_line,
    no_real_machine, page, place, problem, question, store, until)
from test_chat_places import home, link, starts  # noqa: F401  (home: this PC's git settings change nothing)
from test_chat_remote_door import away  # noqa: F401

pytestmark = pytest.mark.anyio

SINCE = "2027-01-01T12:00:00.500000+00:00"
OLD, BEFORE, AFTER = "2026-11-01T08:00:00+00:00", "2026-12-30T08:00:00+00:00", "2027-01-01T13:00:00+00:00"
SECONDS = datetime.fromisoformat


def git(folder, *args, at=BEFORE, given=None):
    env = {**os.environ, "GIT_COMMITTER_DATE": at, "GIT_AUTHOR_DATE": at}
    done = subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                           "-c", "protocol.file.allow=always", *args], env=env, input=given, check=True,
                          capture_output=True)
    return done.stdout.decode().strip()


def commit(folder, title, at=BEFORE, **texts):
    for name, text in texts.items():
        (folder / name.replace("_", ".")).write_text(text, encoding="utf-8")
    git(folder, "add", "-A", at=at)
    git(folder, "commit", "-q", "--allow-empty", "--allow-empty-message", "-m", title, at=at)


def repo(folder, *titles, at=BEFORE):
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "-b", "main")
    for title in titles:
        commit(folder, title, at)
    return folder.resolve()


def found(folder, tmp_path, since=SINCE):
    """The titles of the commits since then, and how many more there are."""
    commits, more = commits_since({"path": str(folder)}, tmp_path / "data", since)
    return [one["title"] for one in commits], more


@pytest.fixture
def pulled(tmp_path):
    """A repo cloned before the last question, which got a commit by a pull after it. That was made long before."""
    origin = repo(tmp_path / "origin", "first", at=OLD)
    git(tmp_path, "clone", "-q", str(origin), "app", at=BEFORE)
    commit(origin, "written long ago", OLD, b_md="two")
    git(tmp_path / "app", "pull", "-q", "--ff-only", at=AFTER)
    return (tmp_path / "app").resolve()


# -- the commits of a repo ----------------------------------------------------------------


def test_a_pull_shows_commits_older_than_the_last_question(pulled, tmp_path):
    commits, more = commits_since({"path": str(pulled)}, tmp_path / "data", SINCE)
    assert (commits, more) == ([{"hash": git(pulled, "rev-parse", "HEAD")[:8], "at": OLD,
                                 "title": "written long ago"}], 0)


@pytest.mark.parametrize("lost", ["expired", "deleted"])
def test_without_a_reflog_dates_are_used(tmp_path, lost):
    folder = repo(tmp_path / "app", "before")
    commit(folder, "after", AFTER)
    if lost == "expired":
        git(folder, "reflog", "expire", "--expire=all", "--all")
    else:
        (folder / ".git" / "logs" / "HEAD").unlink()
    assert found(folder, tmp_path) == (["after"], 0)


def test_dates_are_used_when_the_reflog_does_not_go_back_that_far(tmp_path):
    """Cloned after the last question: nothing says where it was before, so old commits are not news."""
    origin = repo(tmp_path / "origin", "long ago", at=OLD)
    commit(origin, "after", AFTER)
    git(tmp_path, "clone", "-q", str(origin), "app", at="2027-01-01T14:00:00+00:00")
    assert found((tmp_path / "app").resolve(), tmp_path) == (["after"], 0)


@pytest.mark.parametrize("zone", ["Pacific/Auckland", "America/Los_Angeles"])
@pytest.mark.parametrize("reflog", [True, False])
def test_times_are_compared_in_the_same_zone(tmp_path, monkeypatch, zone, reflog):
    monkeypatch.setenv("TZ", zone)
    folder = repo(tmp_path / "app")
    commit(folder, "before", "2027-01-01T21:59:00+10:00")       # 11:59 UTC
    commit(folder, "after", "2027-01-01T04:01:00-08:00")        # 12:01 UTC
    if not reflog:
        (folder / ".git" / "logs" / "HEAD").unlink()
    assert found(folder, tmp_path) == (["after"], 0)
    assert commits_since({"path": str(folder)}, tmp_path / "data", SINCE)[0][0]["at"] == "2027-01-01T12:01:00+00:00"


def test_a_commit_in_the_second_of_the_question_is_shown(tmp_path):
    """Git counts whole seconds. One too many does less harm than one that is never shown."""
    folder = repo(tmp_path / "app", "before")
    commit(folder, "same second", "2027-01-01T12:00:00+00:00")
    assert found(folder, tmp_path) == (["same second"], 0)
    (folder / ".git" / "logs" / "HEAD").unlink()
    assert found(folder, tmp_path) == (["same second"], 0)


def test_a_repo_without_commits(tmp_path):
    assert found(repo(tmp_path / "app"), tmp_path) == ([], 0)


def test_a_repo_where_nothing_happened(tmp_path):
    assert found(repo(tmp_path / "app", "one", "two"), tmp_path) == ([], 0)


def test_the_newest_twenty_are_listed_and_the_rest_counted(tmp_path):
    folder = repo(tmp_path / "app", "before")
    for n in range(20):
        commit(folder, f"commit {n}", f"2027-01-01T13:00:{n:02}+00:00")
    assert found(folder, tmp_path) == ([f"commit {n}" for n in reversed(range(20))], 0)
    for n in range(20, 23):
        commit(folder, f"commit {n}", f"2027-01-01T13:00:{n:02}+00:00")
    assert found(folder, tmp_path) == ([f"commit {n}" for n in reversed(range(3, 23))], 3)
    (folder / ".git" / "logs" / "HEAD").unlink()
    assert found(folder, tmp_path)[1] == 3


def test_another_branch_and_a_rebase_are_read(tmp_path):
    folder = repo(tmp_path / "app", "base")
    git(folder, "checkout", "-q", "-b", "side")
    commit(folder, "on the side", OLD, a_md="a")
    git(folder, "checkout", "-q", "main")
    commit(folder, "on main", b_md="b")
    git(folder, "checkout", "-q", "side", at=AFTER)
    assert found(folder, tmp_path) == (["on the side"], 0)
    git(folder, "rebase", "-q", "main", at=AFTER)
    assert found(folder, tmp_path) == (["on the side"], 0)
    git(folder, "checkout", "-q", "--detach", at=AFTER)
    assert found(folder, tmp_path) == (["on the side"], 0)


def test_titles_are_one_line_without_what_cannot_be_seen(tmp_path):
    folder = repo(tmp_path / "app", "before")
    commit(folder, "safe\u202egnp.exe \x1b[31mred\tand\u200b more\n\nthe body", AFTER)
    commit(folder, "x" * 500, AFTER)
    commit(folder, "", AFTER)
    titles, _ = found(folder, tmp_path)
    assert titles == ["", "x" * 200, "safegnp.exe [31mred and more"]


def test_a_very_long_title_is_cut_before_it_is_tidied(tmp_path):
    """A title can be megabytes long, and tidying looks at each letter."""
    folder = repo(tmp_path / "app", "before")
    commit(folder, "start" + " " * 3000 + "end", AFTER)
    assert found(folder, tmp_path) == (["start"], 0)


def test_a_repo_that_loses_commits_meanwhile_has_no_fewer_than_none_more(tmp_path, monkeypatch):
    folder, run = repo(tmp_path / "app", "before"), catch_up._git
    for n in range(21):
        commit(folder, f"commit {n}", AFTER)

    def reset_before_counting(where, *args, **how):
        if args[0] == "rev-list":
            git(folder, "reset", "-q", "--hard", "HEAD~15")
        return run(where, *args, **how)
    monkeypatch.setattr(catch_up, "_git", reset_before_counting)
    titles, more = found(folder, tmp_path)
    assert len(titles) == 20 and more == 0


def raw_commit(folder, committer, *headers, title=b"odd"):
    """One that git itself would not write."""
    tree = git(folder, "write-tree").encode()
    parent = git(folder, "rev-parse", "HEAD").encode()
    text = b"\n".join([b"tree " + tree, b"parent " + parent, b"author A <a@b> 1 +0000", b"committer " + committer,
                       *headers, b"", title])
    made = git(folder, "hash-object", "-t", "commit", "-w", "--literally", "--stdin", given=text)
    git(folder, "update-ref", "HEAD", made, at=AFTER)


@pytest.mark.parametrize("committer", [b"A <a@b> 99999999999999 +0000", b"A <a@b> " + b"9" * 5000 + b" +0000",
                                       b"A <a@b>", b"nobody"])
def test_a_commit_with_an_odd_date_or_title_is_still_listed(tmp_path, committer):
    folder = repo(tmp_path / "app", "before")
    raw_commit(folder, committer, title=b"caf\xe9 \xff")
    [one], more = commits_since({"path": str(folder)}, tmp_path / "data", SINCE)
    assert one["title"] == "caf\ufffd \ufffd" and SECONDS(one["at"]).tzinfo and more == 0


def test_the_repos_settings_start_no_program(tmp_path):
    folder, marker = repo(tmp_path / "app", "before"), tmp_path / "started"
    raw_commit(folder, b"A <a@b> 1798812000 +0000",
               b"gpgsig -----BEGIN PGP SIGNATURE-----\n \n abc\n -----END PGP SIGNATURE-----", title="café".encode())
    program = starts(tmp_path / "program", marker)
    for name, value in {"log.showSignature": "true", "gpg.program": program, "core.pager": program,
                        "core.fsmonitor": program, "diff.external": program, "pager.log": "true",
                        "format.pretty": "%H only", "log.date": "iso", "i18n.logOutputEncoding": "latin1",
                        "core.abbrev": "no", "color.ui": "always"}.items():
        git(folder, "config", name, value)
    hooks = folder / ".git" / "hooks"
    hooks.mkdir(exist_ok=True)
    for name in ("post-checkout", "reference-transaction"):
        starts(hooks / name, marker)
    commits, _ = commits_since({"path": str(folder)}, tmp_path / "data", SINCE)
    assert [(one["title"], len(one["hash"])) for one in commits] == [("café", 8)] and not marker.exists()
    subprocess.run(["git", "-C", str(folder), "log", "-1"], capture_output=True)
    assert marker.exists()          # git by itself does start one


def test_a_folder_that_is_no_repo_any_more_is_refused(tmp_path):
    """Also when a repo stands around it: that one is not the project's."""
    outer = repo(tmp_path / "outer", "not ours", at=AFTER)
    inner = repo(outer / "app", "ours")
    (inner / ".git").rename(tmp_path / "away")
    for folder, code in ((inner, "not_repo"), (tmp_path / "nowhere", "not_found")):
        with pytest.raises(PlaceRefused) as refused:
            found(folder, tmp_path)
        assert refused.value.code == code


def test_a_place_that_is_a_link_by_now_is_refused(tmp_path):
    other = repo(tmp_path / "other", "not ours", at=AFTER)
    link(tmp_path / "app", other)
    with pytest.raises(PlaceRefused, match="moved"):
        found(tmp_path / "app", tmp_path)


# -- where the person left off ------------------------------------------------------------


@pytest.fixture
def asked(chat, browser):
    """Asks a question in a project, waits for the answer, and has both made at this time. Gives the chat's id."""
    numbers = iter(range(1000))

    async def asked(project_id, text="hello", at=SINCE, chat_id=None, parent=None):
        if chat_id is None:
            chat_id = (await browser.change("POST", "/api/chats", {"project_id": project_id})).json()["id"]
        sent = await ask(browser, chat_id, text, parent, request=f"asked{next(numbers)}")
        await events_of(browser, sent["reply"]["id"])
        chat.store._db.execute("UPDATE messages SET created_at = ? WHERE id IN (?, ?)",
                               (at, sent["user"]["id"], sent["reply"]["id"]))
        asked.last = sent
        return chat_id
    return asked


async def get(client, project_id, what):
    reply = await client.get(f"/api/projects/{project_id}/{what}")
    assert reply.status_code == 200, reply.text
    return reply.json()


def written(path, name, at=AFTER, text="text"):
    """A file that was changed at this time."""
    file = Path(path) / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8")
    os.utime(file, (SECONDS(at).timestamp(),) * 2)


async def test_a_new_project_has_nothing_to_catch_up_on(browser, files):
    made = await make_project(browser, place(files("notes", a_md="one")))
    await browser.change("POST", "/api/chats", {"project_id": made["id"]})
    nothing = {"since": None, "chat": None, "state": [], "steps": [], "drafts": []}
    assert await get(browser, made["id"], "catch-up") == nothing
    assert await get(browser, made["id"], "changes") == {"since": None, "places": []}
    await browser.change("POST", f"/api/projects/{made['id']}/notes", new_line("Plan it", heading="steps"))
    assert [line["text"] for line in (await get(browser, made["id"], "catch-up"))["steps"]] == ["Plan it"]


async def test_it_shows_the_last_question_of_the_project(chat, browser, files, asked):
    made = await make_project(browser, place(files("notes", a_md="one")))
    last = await asked(made["id"], "When do\n we plant?", AFTER)
    message = asked.last["user"]["id"]
    await asked(made["id"], "An older one", BEFORE)     # in a chat that was made later
    await asked(None, "Elsewhere", "2027-01-02T00:00:00+00:00")
    for heading in ("decisions", "steps", "state"):
        await browser.change("POST", f"/api/projects/{made['id']}/notes", new_line(f"A {heading}", heading=heading))
    chat.store.add_draft(last, asked.last["reply"]["id"], GEMMA, 1)
    chat.store.change_draft(chat.store.draft(last), state="ready", lines=[{"id": "a"}])
    shown = await get(browser, made["id"], "catch-up")
    assert (shown["since"], shown["chat"]) == (AFTER, {
        "id": last, "title": "When do we plant?", "message_id": message, "question": "When do we plant?", "at": AFTER})
    lines = (await get(browser, made["id"], "notes"))["lines"]
    assert shown["state"] == [line for line in lines if line["heading"] == "state"] and len(shown["state"]) == 1
    assert shown["steps"] == [line for line in lines if line["heading"] == "steps"] and len(shown["steps"]) == 1
    assert shown["drafts"] == [{"chat_id": last, "title": "When do we plant?", "lines": 1}]


def test_a_long_text_is_cut_at_a_word():
    assert shortened("a short one", 11) == "a short one"
    assert shortened("a short one", 10) == "a short…"
    assert shortened("one two\n" * 100, 200) == " ".join(["one two"] * 25) + "…"
    assert shortened("x" * 300, 200) == "x" * 199 + "…"
    assert shortened("  \u202e ", 200) == ""


async def test_unknown_projects_are_404(browser):
    for method, what, body in (("GET", "catch-up", None), ("GET", "changes", None), ("POST", "recap", {"model": GEMMA}),
                               ("DELETE", "recap", None)):
        assert problem(await browser.change(method, f"/api/projects/x/{what}", body)) == (404, "not_found")


# -- what changed -------------------------------------------------------------------------


async def test_looking_twice_shows_the_same(browser, files, pulled, asked):
    path = files("notes", a_md="one")
    written(path, "a.md", BEFORE)
    made = await make_project(browser, place(path), place(str(pulled), "repo"))
    await asked(made["id"])
    written(path, "sub/new.md")
    written(pulled, "b.md")
    first = await get(browser, made["id"], "changes")
    folder, app = made["places"]
    assert first == {"since": SINCE, "places": [
        {"id": folder["id"], "name": "notes", "kind": "folder", "commits": [], "more_commits": 0,
         "files": ["sub/new.md"], "more_files": 0, "problem": None},
        {"id": app["id"], "name": "app", "kind": "repo", "commits": first["places"][1]["commits"], "more_commits": 0,
         "files": ["b.md"], "more_files": 0, "problem": None}]}
    assert [one["title"] for one in first["places"][1]["commits"]] == ["written long ago"]
    left = await get(browser, made["id"], "catch-up")
    assert await get(browser, made["id"], "changes") == first and await get(browser, made["id"], "catch-up") == left


async def test_a_question_starts_it_afresh(browser, files, pulled, asked):
    made = await make_project(browser, place(str(pulled), "repo"))
    await asked(made["id"])
    written(pulled, "b.md")
    [before] = (await get(browser, made["id"], "changes"))["places"]
    assert before["commits"] and before["files"]
    now = "2027-01-01T15:00:00.000000+00:00"
    await asked(made["id"], at=now)
    shown = await get(browser, made["id"], "changes")
    assert shown["since"] == now and (shown["places"][0]["commits"], shown["places"][0]["files"]) == ([], [])


async def test_only_files_the_project_reads_are_named(browser, files, asked):
    path, app = files("notes"), files("app", repo=True, a_md="one")
    made = await make_project(browser, place(path), place(app, "repo"))
    await asked(made["id"])
    for name in ("read.md", "table.csv", "photo.png", "my-secret.md", ".hidden/x.md", "large.md"):
        written(path, name, text="x" * (1024**2 + 1) if name == "large.md" else "x")
    (Path(path) / "broken.md").write_bytes(b"\0\xff\0")
    written(app, "a.md")
    written(app, "untracked.md")
    first, second = (await get(browser, made["id"], "changes"))["places"]
    assert (first["files"], second["files"]) == (["read.md"], ["a.md"])


async def test_the_newest_twenty_files_are_named_and_the_rest_counted(browser, files, asked):
    path = files("notes")
    made = await make_project(browser, place(path))
    await asked(made["id"])
    for n in range(23):
        written(path, f"{n}.md", f"2027-01-01T13:00:{n:02}+00:00")
    [shown] = (await get(browser, made["id"], "changes"))["places"]
    assert (shown["files"], shown["more_files"]) == ([f"{n}.md" for n in reversed(range(3, 23))], 3)


async def test_a_place_that_is_gone_is_named_and_the_rest_shown(chat, browser, files, pulled, tmp_path, asked):
    notes, gone = files("notes"), repo(tmp_path / "gone", "one")
    empty = repo(tmp_path / "empty")
    made = await make_project(browser, place(str(gone), "repo"), place(notes), place(str(pulled), "repo"),
                              place(str(empty), "repo"))
    await asked(made["id"])
    gone.rename(tmp_path / "renamed")
    written(notes, "new.md")
    shown = (await get(browser, made["id"], "changes"))["places"]
    assert [(one["name"], one["problem"]) for one in shown] == [
        ("gone", "was not found"), ("notes", None), ("app", None), ("empty", None)]
    assert shown[1]["files"] == ["new.md"] and shown[2]["commits"] and not shown[0]["commits"]
    state = (await browser.get(f"/api/projects/{made['id']}")).json()["index"]
    assert state["problems"] == [{"place": "gone", "why": "was not found"}]


async def test_commits_that_cannot_be_read_are_said_and_the_rest_shown(browser, pulled, tmp_path, asked, monkeypatch):
    other = repo(tmp_path / "other", "one")
    made = await make_project(browser, place(str(other), "repo"), place(str(pulled), "repo"))
    await asked(made["id"])
    written(pulled, "b.md")
    run = chat_places._git

    def slow(folder, *args, **how):
        if args[0] == "log" and folder == pulled:
            raise PlaceRefused("slow")
        return run(folder, *args, **how)
    monkeypatch.setattr(catch_up, "_git", slow)
    first, second = (await get(browser, made["id"], "changes"))["places"]
    assert first["problem"] is None
    assert (second["problem"], second["commits"], second["files"]) == ("took git too long to read", [], ["b.md"])


async def test_commits_are_shown_when_the_index_fails(chat, browser, pulled, asked, monkeypatch):
    made = await make_project(browser, place(str(pulled), "repo"))
    await asked(made["id"])

    def full(*args):
        raise OSError("No space left on device")
    monkeypatch.setattr(chat_projects, "list_files", full)
    [shown] = (await get(browser, made["id"], "changes"))["places"]
    assert shown["commits"] and shown["problem"] == "could not be read"


@pytest.fixture
def held(monkeypatch):
    """Holds git back while the commits are listed, until `go_on` is set."""
    run = chat_places._git

    def wait(folder, *args, **how):
        wait.reached.set()
        assert wait.go_on.wait(10)
        return run(folder, *args, **how)
    wait.reached, wait.go_on = threading.Event(), threading.Event()
    monkeypatch.setattr(catch_up, "_git", wait)
    yield wait
    wait.go_on.set()


async def test_the_app_and_the_projects_files_answer_while_git_runs(chat, browser, files, pulled, asked, held):
    made = await make_project(browser, place(files("notes", a_md="Beans")), place(str(pulled), "repo"))
    await asked(made["id"])
    looking = asyncio.create_task(get(browser, made["id"], "changes"))
    await until(held.reached.is_set)
    async with asyncio.timeout(5):
        assert await get(browser, made["id"], "catch-up")
        sources, _ = await chat.projects.search(made["id"], ["beans"], {"use": "all"}, lambda done, of: None)
    assert sources and not looking.done()
    held.go_on.set()
    assert (await looking)["places"][1]["commits"]


@pytest.mark.parametrize("what", ["project", "place", "app"])
async def test_what_is_deleted_while_git_runs(chat, browser, files, pulled, asked, held, what):
    made = await make_project(browser, place(files("notes", a_md="Beans")), place(str(pulled), "repo"))
    await asked(made["id"])
    address = f"/api/projects/{made['id']}"
    looking = asyncio.create_task(browser.get(f"{address}/changes"))
    await until(held.reached.is_set)
    if what == "project":
        assert (await browser.change("DELETE", address)).status_code == 204
    elif what == "place":
        body = {"name": "Garden", "topic": "", "instructions": "", "places": [{**made["places"][0], "name": "New"}]}
        assert (await browser.change("PUT", address, body)).status_code == 200
    else:
        await chat.projects.close()
    held.go_on.set()
    reply = await looking
    if what == "place":
        assert [one["name"] for one in reply.json()["places"]] == ["New"]
    else:
        assert problem(reply) == ((404, "not_found") if what == "project" else (503, "closing"))


async def test_a_place_with_another_folder_by_now_is_left_out(browser, files, pulled, tmp_path, asked, held):
    """What was read of the old folder is not said of the new one, which has the same id."""
    made = await make_project(browser, place(files("notes", a_md="Beans")), place(str(pulled), "repo"))
    await asked(made["id"])
    looking = asyncio.create_task(get(browser, made["id"], "changes"))
    await until(held.reached.is_set)
    folder, app = made["places"]
    body = {"name": "Garden", "topic": "", "instructions": "",
            "places": [folder, {**app, "path": str(repo(tmp_path / "other", "not seen"))}]}
    assert (await browser.change("PUT", f"/api/projects/{made['id']}", body)).status_code == 200
    held.go_on.set()
    assert [one["id"] for one in (await looking)["places"]] == [folder["id"]]


async def test_a_project_deleted_while_its_files_are_read_is_404(chat, browser, files, asked, monkeypatch):
    made = await make_project(browser, place(files("notes", a_md="Beans")))
    await asked(made["id"])
    listing, go_on, list_files = threading.Event(), threading.Event(), chat_projects.list_files

    def slow(*args):
        listing.set()
        assert go_on.wait(10)
        return list_files(*args)
    monkeypatch.setattr(chat_projects, "list_files", slow)
    monkeypatch.setattr(chat_projects, "END_S", 0.05)
    looking = asyncio.create_task(browser.get(f"/api/projects/{made['id']}/changes"))
    await until(listing.is_set)
    await browser.change("DELETE", f"/api/projects/{made['id']}")
    go_on.set()
    assert problem(await looking) == (404, "not_found")


async def test_no_full_path_reaches_a_phone(chat, away, browser, files, pulled, tmp_path, asked):
    notes, gone = files("notes"), repo(tmp_path / "gone", "one")
    made = await make_project(browser, place(notes), place(str(pulled), "repo"), place(str(gone), "repo"),
                              instructions=SECRET)
    await asked(made["id"])
    gone.rename(tmp_path / "renamed")
    written(notes, "new.md")
    phone = await away.paired()
    for what in ("catch-up", "changes"):
        shown = await phone.get(f"/api/projects/{made['id']}/{what}")
        assert shown.status_code == 200 and shown.json() == await get(browser, made["id"], what)
        assert tmp_path.name not in shown.text and SECRET not in shown.text
    assert "was not found" in shown.text and "new.md" in shown.text
    recap = await phone.change("POST", f"/api/projects/{made['id']}/recap", {"model": GEMMA})
    assert recap.json() == {"text": "Hello you", "model": GEMMA}
    assert (await phone.change("DELETE", f"/api/projects/{made['id']}/recap")).status_code == 204


async def test_commit_titles_never_reach_the_log(chat, browser, tmp_path, asked, caplog, capfd, monkeypatch):
    caplog.set_level(logging.DEBUG)
    folder = repo(tmp_path / SECRET, "before")
    made = await make_project(browser, place(str(folder), "repo", name="app"))
    await asked(made["id"], SECRET)
    commit(folder, SECRET, AFTER, **{f"{SECRET}_md": SECRET})
    shown = await browser.get(f"/api/projects/{made['id']}/changes")
    assert shown.json()["places"][0]["commits"][0]["title"] == SECRET
    await browser.get(f"/api/projects/{made['id']}/catch-up")
    await browser.change("POST", f"/api/projects/{made['id']}/recap", {"model": GEMMA})

    def fail(text, limit):
        raise RuntimeError(text)
    monkeypatch.setattr(catch_up, "tidy", fail)
    monkeypatch.setattr(catch_up, "shortened", fail)
    for what in ("changes", "catch-up"):
        assert problem(await browser.get(f"/api/projects/{made['id']}/{what}")) == (500, "failed")
    assert problem(await browser.change("POST", f"/api/projects/{made['id']}/recap", {"model": GEMMA})) == (
        500, "failed")
    (folder / ".git" / "HEAD").write_text(SECRET, encoding="utf-8")
    await browser.get(f"/api/projects/{made['id']}/changes")
    said = "".join(capfd.readouterr()) + caplog.text
    assert "RuntimeError in the chat app" in said and SECRET not in said


# -- the recap ----------------------------------------------------------------------------


@pytest.mark.parametrize("answer, kept", [
    ("You were planting beans. Next, buy seeds. Good luck!", "You were planting beans. Next, buy seeds."),
    ("One only", "One only"),
    ("You set it to 3.5 in notes.py, e.g. for Gemma. Next: run it! Then rest.",
     "You set it to 3.5 in notes.py, e.g. for Gemma. Next: run it!"),
    ("- You planted beans\n- Next, buy seeds\n- And more", "- You planted beans - Next, buy seeds"),
    ('You asked "why?" Then you left. Bye.', 'You asked "why?" Then you left.'),
    ("你在种豆子。下一步买种子。再见。", "你在种豆子。下一步买种子。"),
    ("You planted beans.\n\nNext, buy seeds.\n\nBye.", "You planted beans. Next, buy seeds."),
    ("1. You planted beans.\n2. Buy seeds.\n3. Rest.", "1. You planted beans. 2. Buy seeds."),
    ("You fixed it. notes.py needs tests. Good luck! Rest.", "You fixed it. notes.py needs tests."),
    ("You fixed it. docs/how-to.md is next. Rest.", "You fixed it. docs/how-to.md is next."),
    ("You compared Gemma vs. Qwen for Dr. Reed and Mrs. Holm. Next, ask Mr. Lund. Rest.",
     "You compared Gemma vs. Qwen for Dr. Reed and Mrs. Holm. Next, ask Mr. Lund."),
    ("You sorted seeds, pots, etc. Then you read No. 7, i.e. Roses. Rest. More.",
     "You sorted seeds, pots, etc. Then you read No. 7, i.e. Roses. Rest."),
    ("The answer was no. You stopped. Rest.", "The answer was no. You stopped."),
    ("You planted beans. There are no next steps listed in the notes.", "You planted beans."),
    ("You planted beans. There are no further steps listed in the notes.", "You planted beans."),
    ("You planted beans.\n\n2. There is no next step in your notes. Bye.", "You planted beans."),
    ("You planted beans. No next steps are listed in the notes", "You planted beans."),
    ("You planted beans. No next steps.", "You planted beans."),
    ("You planted beans. **There are no next steps listed in the notes.**", "You planted beans."),
    ("You planted beans.\n- **No further steps**.", "You planted beans."),
    ("You planted beans. **No next steps** before May.", "You planted beans. **No next steps** before May."),
    ("You planted beans. There are no blockers, so the next step is to ship.",
     "You planted beans. There are no blockers, so the next step is to ship."),
    ("You planted beans. There are no next steps listed in the notes, so buy seeds.",
     "You planted beans. There are no next steps listed in the notes, so buy seeds."),
    ("You planted beans. There is no next step until you buy seeds.",
     "You planted beans. There is no next step until you buy seeds."),
    ("You planted beans. No further steps are needed for them.",
     "You planted beans. No further steps are needed for them."),
    ("\n\n You\u202e stopped.\x07 \n\n", "You stopped."),
    (" \n ", ""),
])
def test_the_recap_is_two_sentences_at_most(answer, kept):
    assert recap_text(answer) == kept


def test_the_recap_has_at_most_400_characters():
    text = recap_text("word " * 200)
    assert MAX_RECAP == 400 and 390 < len(text) <= 400 and text.endswith("word…")


def turn(text, role="user"):
    return {"role": role, "content": text}


def test_the_model_reads_the_last_two_turns_and_the_steps():
    notes = [{"heading": "steps", "text": "Buy seeds", "by": "you", "said": None, "at": SINCE}]
    system, asked = recap_messages([turn("When?"), turn("In May.", "assistant")], notes)
    assert system["role"] == "system" and "two sentences" in system["content"]
    mark = asked["content"].split("marked ")[1].split(":")[0]
    assert asked["content"].count(mark) == 7 and len(mark) == 8
    assert "the person ===\nWhen?\n" in asked["content"] and "the model ===\nIn May.\n" in asked["content"]
    assert "Next steps\n- Buy seeds" in asked["content"]
    assert mark not in recap_messages([turn("When?")], [])[1]["content"]
    assert "notes" not in recap_messages([turn("When?")], [])[1]["content"]


def test_long_messages_share_the_room_and_keep_both_ends():
    said = ["short", "a" + "x" * 50_000 + "b", "c" + "y" * 50_000 + "d", "e" + "z" * 1000 + "f"]
    asked = recap_messages([turn(text) for text in said], [])[1]["content"]
    assert MAX_READ == 6000 and sum(asked.count(letter) for letter in "xyz") > 5800
    assert sum(len(part.split(" ===\n")[1].rsplit("\n===", 1)[0]) for part in asked.split("\n\n")[1:-1]) <= 6000
    assert "short" in asked and said[3] in asked
    for first, last in ("ab", "cd"):
        assert f"===\n{first}" in asked and f"{last}\n===" in asked


@pytest.fixture
async def talking(chat):
    """What the model was asked, with `talking.says` as its answer. An answer waits for `chat.hold`."""
    async def model(request):
        talking.asked.append(json.loads(request.content))
        await chat.hold.wait()
        if talking.says is None:
            return httpx.Response(500)
        return httpx.Response(200, content=fake_model.sse({"content": talking.says}))

    class talking:
        asked, says = [], "You planted. Buy seeds next. Bye."
    await chat.engine._client.close()
    chat.engine._client = AsyncChatClient(chat.engine.server.base_url, "", transport=httpx.MockTransport(model))
    return talking


@pytest.fixture
async def garden(browser, files, asked, talking):
    """A project with three questions in one chat, and what was asked of the model for them forgotten."""
    made = await make_project(browser, place(files("notes", a_md="FILE TEXT")))
    talking.says = "An answer [1]."
    chat_id, parent = None, None
    for n in range(3):
        chat_id = await asked(made["id"], f"Question {n}", f"2027-01-01T12:00:0{n}+00:00", chat_id, parent)
        parent = asked.last["reply"]["id"]
    for heading, text in (("state", "Beds are dug"), ("steps", "Buy seeds"), ("decisions", "Only beans")):
        await browser.change("POST", f"/api/projects/{made['id']}/notes", new_line(text, heading=heading))
    talking.asked.clear()
    talking.says = "You planted. Buy seeds next. Bye."
    return {"id": made["id"], "chat": chat_id, "last": parent, "recap": f"/api/projects/{made['id']}/recap"}


async def recap(browser, garden, **changes):
    return await browser.change("POST", garden["recap"], {"model": GEMMA, **changes})


async def test_a_recap_is_made_and_not_stored(chat, browser, garden, talking):
    def stored():
        return [line for line in chat.store._db.iterdump() if 'INTO "calls"' not in line]
    before, seen = stored(), chat.store.revision
    reply = await recap(browser, garden)
    assert (reply.status_code, reply.json()) == (200, {"text": "You planted. Buy seeds next.", "model": GEMMA})
    [body] = talking.asked
    text = body["messages"][1]["content"]
    assert all(words in text for words in ("Question 1", "Question 2", "An answer.", "Beds are dug", "Buy seeds"))
    assert not any(words in text for words in ("Question 0", "Only beans", "FILE TEXT", "a.md", "[1]"))
    assert body["model"] == GEMMA and "response_format" not in body
    strip = [line for line in before if "devices" not in line]
    assert [line for line in stored() if "devices" not in line] == strip and chat.store.revision == seen
    assert (await browser.get("/api/status")).json()["working"] is None


async def test_the_newest_answer_that_says_something_is_read(chat, browser, garden, talking):
    talking.says = "A second answer."
    again = {name: value for name, value in question(request="again").items() if name not in ("text", "parent_id")}
    retried = (await browser.change("POST", f"/api/messages/{garden['last']}/retry", again)).json()
    await events_of(browser, retried["id"])
    talking.says = None             # and a third that failed
    failed = (await browser.change("POST", f"/api/messages/{garden['last']}/retry",
                                   {**again, "request_id": "third"})).json()
    await events_of(browser, failed["id"])
    talking.says = "Fine."
    assert (await recap(browser, garden)).json()["text"] == "Fine."
    assert "A second answer." in talking.asked[-1]["messages"][1]["content"]


async def test_a_recap_waits_for_no_one(chat, browser, garden, talking):
    chat.hold.clear()
    running = await ask(browser, garden["chat"], "And now?", garden["last"], request="running")
    reply = await recap(browser, garden)
    assert problem(reply) == (409, "busy") and "is still answering" in reply.json()["message"]
    await browser.change("POST", f"/api/messages/{running['reply']['id']}/stop")
    await chat.engine.idle()
    before = len(talking.asked)
    first = asyncio.create_task(recap(browser, garden))
    await until(lambda: len(talking.asked) > before)
    assert (await browser.get("/api/status")).json()["working"] == {
        "kind": "recap", "project_id": garden["id"], "chat_id": garden["chat"], "model": GEMMA}
    second = await recap(browser, garden)
    assert problem(second) == (409, "busy") and "a recap" in second.json()["message"]
    chat.hold.set()
    assert (await first).status_code == 200


async def test_recaps_that_are_refused(browser, garden, files):
    assert problem(await recap(browser, garden, model="x")) == (409, "unknown_model")
    for body in ({}, {"model": 1}, {"model": GEMMA, "text": "x"}):
        assert problem(await browser.change("POST", garden["recap"], body)) == (422, "bad_request")
    other = await make_project(browser, place(files("other")))
    reply = await browser.change("POST", f"/api/projects/{other['id']}/recap", {"model": GEMMA})
    assert (reply.status_code, reply.json()) == (409, {
        "code": "nothing_to_recap", "message": "There is no question to go back to yet."})


async def test_a_recap_can_be_stopped(chat, browser, garden, talking, files):
    assert (await browser.change("DELETE", garden["recap"])).status_code == 204       # without one
    chat.hold.clear()
    waiting = asyncio.create_task(recap(browser, garden))
    await until(lambda: talking.asked)
    other = await make_project(browser, place(files("other")))
    await browser.change("DELETE", f"/api/projects/{other['id']}/recap")
    assert (await browser.get("/api/status")).json()["working"]         # that was not this one
    assert (await browser.change("DELETE", garden["recap"])).status_code == 204
    reply = await waiting
    assert (reply.status_code, reply.json()) == (409, {"code": "stopped", "message": "The recap was stopped."})
    assert (await browser.get("/api/status")).json()["working"] is None
    chat.hold.set()
    assert (await recap(browser, garden)).status_code == 200


async def test_stopping_a_recap_leaves_a_draft_alone(chat, browser, garden, talking):
    await recap(browser, garden)
    chat.hold.clear()
    await browser.change("POST", f"/api/chats/{garden['chat']}/draft", {"model": GEMMA})
    await browser.change("DELETE", garden["recap"])
    assert (await browser.get("/api/status")).json()["working"]["kind"] == "draft"


@pytest.mark.parametrize("what", ["chat", "project", "move"])
async def test_a_recap_ends_with_what_it_is_of(chat, browser, garden, talking, what):
    chat.hold.clear()
    waiting = asyncio.create_task(recap(browser, garden))
    await until(lambda: talking.asked)
    spare = await new_chat(browser)
    await browser.change("DELETE", f"/api/chats/{spare}")
    assert (await browser.get("/api/status")).json()["working"]         # another chat is nothing to it
    address = f"/api/chats/{garden['chat']}"
    if what == "chat":
        await browser.change("DELETE", address)
    elif what == "project":
        await browser.change("DELETE", f"/api/projects/{garden['id']}")
    else:
        await browser.change("PATCH", address, {"project_id": None})
    assert problem(await waiting) == (404, "not_found")
    assert (await browser.get("/api/status")).json()["working"] is None


async def test_a_recap_goes_on_when_the_page_that_asked_leaves(chat, browser, garden, talking):
    chat.hold.clear()
    waiting = asyncio.create_task(recap(browser, garden))
    await until(lambda: talking.asked)
    waiting.cancel()
    await asyncio.wait({waiting})
    assert (await browser.get("/api/status")).json()["working"]
    await browser.change("DELETE", garden["recap"])         # another window can still stop it
    assert (await browser.get("/api/status")).json()["working"] is None
    waiting = asyncio.create_task(recap(browser, garden))
    await until(lambda: len(talking.asked) == 2)
    waiting.cancel()
    chat.hold.set()
    async with asyncio.timeout(5):
        await chat.engine.idle()
    assert (await browser.get("/api/status")).json()["working"] is None


async def test_a_recap_when_the_app_closes(chat, browser, garden, talking):
    chat.hold.clear()
    waiting = asyncio.create_task(recap(browser, garden))
    await until(lambda: talking.asked)
    await chat.engine.close()
    assert problem(await waiting) == (503, "closing")


@pytest.mark.parametrize("says, code, message", [
    (None, "model_stopped", "The model stopped answering."), (" \n", "no_answer", "The model gave no answer.")])
async def test_a_recap_that_fails_says_why(browser, garden, talking, says, code, message):
    talking.says = says
    reply = await recap(browser, garden)
    assert (reply.status_code, reply.json()) == (409, {"code": code, "message": message})


async def test_a_recap_whose_model_does_not_load_says_why(chat, browser, garden, monkeypatch):
    async def fail(model_id):
        raise ServerError("load_failed", label="Gemma 4 E4B")
    monkeypatch.setattr(chat.engine.server, "ensure", fail)
    reply = await recap(browser, garden)
    assert reply.status_code == 409 and reply.json() == {
        "code": "load_failed", "message": "Gemma 4 E4B did not load. Details are in llama-swap.log."}
