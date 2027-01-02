"""Which files of a project may leave the PC: with real git repos, and a GitHub that is not the real one."""
import asyncio
import hashlib
import json
import os
import sqlite3
import subprocess
import threading

import anyio
import httpx
import pytest

from assistant.chat import outside as door, project_index, projects as chat_projects, published, secrets_scan
from assistant.chat.outside import Outside
from assistant.chat.pdf_text import PdfProblem
from assistant.chat.project_index import blob_sha
from assistant.chat.projects import Projects
from assistant.chat.published import blob_shas, github_name
from assistant.chat.store import Store

ALL = {"use": "all"}
ORIGIN = "https://github.com/vera/app.git"
KEY = "AKIA" + "ABCDEFGH23456789"           # put together here, so that no scanner trips over this file
pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """A home of its own, so that this PC's settings change nothing: neither git's, nor what counts as a secret."""
    home = tmp_path / "home"
    home.mkdir()
    for name in [name for name in os.environ if name.upper().startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setattr(secrets_scan, "_OF_THIS_APP", ())
    for name in ("HOME", "USERPROFILE", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return home


class GitHub:
    """Stands in for GitHub: the trees of its public repos, by "owner/name". Any other repo is not found."""

    def __init__(self):
        self.trees, self.asked, self.meanwhile = {}, [], None

    def push(self, folder, name="vera/app"):
        """What is committed in the folder now."""
        rows = git(folder, "ls-tree", "-r", "HEAD").splitlines()
        self.trees[name] = {path: facts.split()[2] for facts, path in (row.split("\t") for row in rows)}

    async def answer(self, request):
        self.asked.append(request.url.path)
        if self.meanwhile:
            await self.meanwhile()
        _, _, owner, name, *rest = request.url.path.split("/")
        tree = self.trees.get(f"{owner}/{name}")
        if tree is None:
            return httpx.Response(404)
        if not rest:
            return httpx.Response(200, json={"private": False, "visibility": "public", "default_branch": "main"})
        return httpx.Response(200, json={"truncated": False, "tree": [
            {"path": path, "type": "blob", "sha": sha} for path, sha in tree.items()]})


@pytest.fixture
def github():
    return GitHub()


@pytest.fixture
def store(tmp_path):
    opened = Store(tmp_path / "data" / "chat.db")
    yield opened
    opened.close()


@pytest.fixture
async def projects(store, tmp_path, github):
    outside = Outside(store, {}, github_transport=httpx.MockTransport(github.answer))
    opened = Projects(store, tmp_path / "data", outside)
    yield opened
    await opened.close()
    await outside.close()


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                           "-c", "core.autocrlf=false", *args], check=True, capture_output=True, text=True).stdout


def write(folder, files):
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode())
    return folder.resolve()


def commit(folder, files):
    write(folder, files)
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", "a change")
    return folder


def repo(folder, files, origin=ORIGIN):
    folder.mkdir(parents=True)
    git(folder, "init", "-q")
    if origin:
        git(folder, "config", "remote.origin.url", origin)
    return commit(folder.resolve(), files)


def make(store, *folders, public=True):
    """A project with these folders, a repo where there is a .git."""
    made = store.create_project("Garden", "", "", [
        {"kind": "repo" if (folder / ".git").exists() else "folder", "name": folder.name, "path": str(folder),
         "data_files": False} for folder in folders])
    if public:
        store.set_project_privacy(made["id"], True)
    return made["id"]


def ids(store, project):
    return {one["name"]: one["id"] for one in store.project(project)["places"]}


async def leaves(projects, project):
    """The paths of the files that may leave."""
    with anyio.fail_after(10):
        return sorted(path for _, path in await projects.may_leave(project))


async def ask(projects, project, *texts, scope=ALL):
    with anyio.fail_after(10):
        sources, searched = await projects.search(project, list(texts) or ["apples"], scope,
                                                  lambda done, of: None, outside=True)
    return [source["text"] for source in sources], searched


async def rows_of(projects, project):
    """Of both lists."""
    found = await projects.leaving(project)
    assert not any(row["released"] for row in found["held"]) and all(row["released"] for row in found["released"])
    return found["held"] + found["released"]


async def release(projects, project, *files):
    """As the page does, with the hash it was given for each."""
    shas = {(row["place_id"], row["path"]): row["sha"] for row in await rows_of(projects, project)}
    return await projects.release(project, [
        {"place_id": place_id, "path": path, "sha": shas.get((place_id, path))} for place_id, path in files])


async def held(projects, project):
    """Why each file is held back, and whether it is released."""
    return {row["path"]: (row["why"], row["released"]) for row in await rows_of(projects, project)}


def put_aside(folder, name, text):
    """Another content with the same size and time."""
    info = (folder / name).stat()
    assert len(text) == info.st_size
    (folder / name).write_text(text)
    os.utime(folder / name, ns=(info.st_atime_ns, info.st_mtime_ns))


# -- the address of a repo ---------------------------------------------------------


@pytest.mark.parametrize("address, name", [
    ("https://github.com/vera/app", ("vera", "app")),
    ("https://github.com/vera/app.git", ("vera", "app")),
    ("git@github.com:vera/My_app-2.x.git", ("vera", "My_app-2.x")),
    ("git@github.com:vera/app", ("vera", "app")),
    ("ssh://git@github.com/vera/app.git", ("vera", "app")),
    ("https://vera:secret@github.com/vera/app", None),
    ("https://vera@github.com/vera/app", None),
    ("http://github.com/vera/app", None),
    ("https://gitlab.com/vera/app", None),
    ("https://github.com.evil.example/vera/app", None),
    ("https://evil.example/github.com/vera/app", None),
    ("git@gitlab.com:vera/app.git", None),
    ("https://github.com/vera/app/more", None),
    ("https://github.com/vera", None),
    ("https://github.com/vera/..", None),
    ("https://github.com/vera/.git", None),
    ("https://github.com/vera/a%2Fb", None),
    ("https://github.com/vera/app?x=1", None),
    ("https://github.com/vera/app\n", None),
    ("https://github.com/véra/app", None),
    ("/srv/app", None),
    ("", None),
])
def test_only_a_plain_address_on_github_counts(tmp_path, address, name):
    assert github_name(repo(tmp_path / "app", {"a.md": "a"}, address)) == name


def test_a_repo_without_one_origin_has_no_name(tmp_path):
    folder = repo(tmp_path / "app", {"a.md": "a"}, None)
    assert github_name(folder) is None
    git(folder, "config", "remote.upstream.url", ORIGIN)
    assert github_name(folder) is None
    git(folder, "config", "remote.origin.url", ORIGIN)
    assert github_name(folder) == ("vera", "app")
    git(folder, "config", "--add", "remote.origin.url", "https://github.com/vera/other")
    assert github_name(folder) is None
    assert github_name(tmp_path / "gone") is None


def test_the_address_is_the_one_that_was_set_not_a_rewritten_one(tmp_path):
    folder = repo(tmp_path / "app", {"a.md": "a"}, "work:vera/app")
    git(folder, "config", "url.https://github.com/.insteadOf", "work:")
    assert git(folder, "remote", "get-url", "origin").strip() == "https://github.com/vera/app"
    assert github_name(folder) is None
    git(folder, "config", "remote.origin.url", ORIGIN)
    git(folder, "config", "url.https://evil.example/.insteadOf", "https://github.com/")
    assert github_name(folder) == ("vera", "app")


# -- the hash ----------------------------------------------------------------------


def test_the_hash_is_gits(tmp_path):
    folder = repo(tmp_path / "app", {"a.md": "one\ntwo\n"})
    sha = git(folder, "rev-parse", "HEAD:a.md").strip()
    assert blob_shas(b"one\ntwo\n") == {sha}
    assert sha in blob_shas(b"one\r\ntwo\r\n") and len(blob_shas(b"one\r\ntwo\r\n")) == 2
    assert sha not in blob_shas(b"one\rtwo\n") | blob_shas(b"one\ntwo") | blob_shas(b"one\n\ntwo\n")
    assert len(blob_shas(b"\0one\r\n")) == 1


# -- what is on GitHub --------------------------------------------------------------


async def test_a_file_as_it_is_on_github_may_leave(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n", "src/b.py": "pears = 1\n"})
    github.push(folder)
    project = make(store, folder)
    assert await projects.may_leave(project) == {(ids(store, project)["app"], "a.md"),
                                                 (ids(store, project)["app"], "src/b.py")}
    texts, searched = await ask(projects, project)
    assert sorted(texts) == ["apples", "pears = 1"]
    assert searched == {"files": 2, "places": ["app"], "problems": [], "whole": True, "scope": ALL, "held_back": 0}


async def test_windows_line_endings_are_no_change(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\npears\n", "b.md": "plums\n"})
    github.push(folder)
    write(folder, {"a.md": "apples\r\npears\r\n", "b.md": "plums \r\n"})
    assert await leaves(projects, make(store, folder)) == ["a.md"]


async def test_what_is_not_on_github_stays(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"same.md": "apples\n", "edited.md": "apples\n", "moved.md": "apples\n"})
    github.push(folder)
    git(folder, "mv", "moved.md", "elsewhere.md")
    commit(folder, {"not_pushed.md": "apples secret\n"})
    write(folder, {"edited.md": "applez\n", "added.md": "apples secret\n", "untracked.md": "apples secret\n"})
    git(folder, "add", "added.md")
    project = make(store, folder)
    assert await leaves(projects, project) == ["same.md"]
    texts, searched = await ask(projects, project)
    assert (texts, searched["files"], searched["held_back"], searched["whole"]) == (["apples"], 1, 4, False)
    # A file that git does not track is not even offered by a repo.
    assert await held(projects, project) == {
        "edited.md": ("changed", False), "added.md": ("not_on_github", False),
        "elsewhere.md": ("not_on_github", False), "not_pushed.md": ("not_on_github", False)}


@pytest.mark.parametrize("origin, state", [(None, "no"), ("https://gitlab.com/vera/app", "no"),
                                           ("https://github.com/vera/other", "unknown")])
async def test_a_repo_that_is_not_surely_public_stays(projects, store, tmp_path, github, origin, state):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"}, origin)
    github.push(folder)
    project = make(store, folder)
    assert await leaves(projects, project) == []
    assert (await ask(projects, project))[0] == []
    found = await projects.leaving(project)
    place = ids(store, project)["app"]
    assert found == {
        "places": [{"id": place, "name": "app", "kind": "repo", "github": state, "may_leave": 0, "held_back": 1}],
        "held": [{"place_id": place, "path": "a.md", "why": "not_on_github", "released": False,
                  "sha": blob_shas(b"apples\n").pop()}], "more": 0, "released": [], "more_released": 0}
    assert bool(github.asked) == (state == "unknown")


async def test_one_repo_says_nothing_of_another(projects, store, tmp_path, github):
    """The same file at the same path, public in one repo only."""
    first = repo(tmp_path / "app", {"a.md": "apples\n"})
    second = repo(tmp_path / "other", {"a.md": "apples\n"}, "https://github.com/vera/other")
    github.push(first)
    project = make(store, first, second)
    assert await projects.may_leave(project) == {(ids(store, project)["app"], "a.md")}


async def test_a_private_project_asks_github_nothing(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder, public=False)
    assert await leaves(projects, project) == []
    texts, searched = await ask(projects, project)
    assert (texts, searched["files"], searched["held_back"]) == ([], 0, 1)
    found = await projects.leaving(project)
    assert (found["places"][0]["github"], found["places"][0]["may_leave"]) == ("unknown", 0)
    assert github.asked == [] and store._db.execute("SELECT count(*) FROM calls").fetchone()[0] == 0


async def test_without_the_door_nothing_may_leave(store, tmp_path):
    folder = write(tmp_path / "notes", {"a.md": "apples"})
    project = make(store, folder)
    projects = Projects(store, tmp_path / "data")
    await release(projects, project, (ids(store, project)["notes"], "a.md"))
    assert await leaves(projects, project) == [] and (await ask(projects, project))[0] == []
    await projects.close()


async def test_a_repo_in_a_folder_counts_as_the_folder(projects, store, tmp_path, github):
    github.push(repo(tmp_path / "work" / "app", {"a.md": "apples\n"}))
    project = make(store, (tmp_path / "work").resolve())
    assert await leaves(projects, project) == [] and github.asked == []
    assert await held(projects, project) == {"app/a.md": ("folder", False)}


# -- what was released -------------------------------------------------------------


async def test_a_folder_file_leaves_once_it_is_released(projects, store, tmp_path, github):
    folder = write(tmp_path / "notes", {"a.md": "apples", "b.md": "apples too"})
    project = make(store, folder)
    place = ids(store, project)["notes"]
    assert await leaves(projects, project) == []
    assert await release(projects, project, (place, "a.md")) == []
    assert await leaves(projects, project) == ["a.md"]
    assert (await ask(projects, project))[0] == ["apples"]
    assert await held(projects, project) == {"a.md": ("folder", True), "b.md": ("folder", False)}
    found = (await projects.leaving(project))["places"]
    assert found == [{"id": place, "name": "notes", "kind": "folder", "github": "no", "may_leave": 1, "held_back": 1}]

    write(folder, {"a.md": "apples\r\n"})               # a release is for these bytes alone
    assert await leaves(projects, project) == []
    assert (await held(projects, project))["a.md"] == ("changed", False)
    write(folder, {"a.md": "apples"})
    assert await leaves(projects, project) == ["a.md"]
    projects.unrelease(project, [(place, "a.md")])
    assert await leaves(projects, project) == [] and store.released(project) == set()
    assert github.asked == []


async def test_a_later_release_takes_the_place_of_the_earlier_one(projects, store, tmp_path):
    folder = write(tmp_path / "notes", {"a.md": "apples", "b.md": "pears"})
    project = make(store, folder)
    place = ids(store, project)["notes"]
    await release(projects, project, (place, "a.md"), (place, "b.md"))
    write(folder, {"a.md": "plums"})
    await release(projects, project, (place, "a.md"))
    assert await leaves(projects, project) == ["a.md", "b.md"]
    write(folder, {"a.md": "apples"})
    assert await leaves(projects, project) == ["b.md"]


async def test_what_cannot_be_released_is_said(projects, store, tmp_path):
    folder = write(tmp_path / "notes", {"a.md": "apples", "key.md": f"text\n\nid: {KEY}"})
    project = make(store, folder)
    place = ids(store, project)["notes"]
    refused = [(place, "gone.md"), (place, "key.md"), ("nope", "a.md")]
    assert await release(projects, project, (place, "a.md"), *refused) == sorted(refused)
    assert {row[1] for row in store.released(project)} == {"a.md"}
    store.set_project_privacy(project, False)
    with pytest.raises(ValueError):
        await projects.release(project, [])
    for call in (projects.may_leave, projects.leaving):
        with pytest.raises(KeyError):
            await call("nope")
    with pytest.raises(KeyError):
        await projects.release("nope", [])
    with pytest.raises(KeyError):
        projects.unrelease("nope", [])
    with pytest.raises(KeyError):
        projects.make_private("nope")


async def test_a_release_is_for_one_project(projects, store, tmp_path, github):
    folder = write(tmp_path / "notes", {"a.md": "apples"})
    first, second, private = make(store, folder), make(store, folder), make(store, folder, public=False)
    await release(projects, first, (ids(store, first)["notes"], "a.md"))
    assert [await leaves(projects, one) for one in (first, second, private)] == [["a.md"], [], []]


async def test_a_place_that_has_another_folder_by_now_releases_nothing(projects, store, tmp_path, monkeypatch):
    first, second = write(tmp_path / "one", {"a.md": "apples"}), write(tmp_path / "two", {"a.md": "apples"})
    project = make(store, first)
    place = store.project(project)["places"][0]
    look = published.look

    def change(*args):
        found = look(*args)
        loop.call_soon_threadsafe(lambda: store.change_project(
            project, name="Garden", topic="", instructions="", places=[{**place, "path": str(second)}]))
        return found

    loop = asyncio.get_running_loop()
    monkeypatch.setattr(published, "look", change)
    shown = {"place_id": place["id"], "path": "a.md", "sha": blob_shas(b"apples").pop()}
    assert await projects.release(project, [shown]) == [(place["id"], "a.md")]
    assert store.released(project) == set()


async def test_a_release_is_for_what_the_person_saw(projects, store, tmp_path):
    folder = write(tmp_path / "notes", {"a.md": "apples", "b.md": "pears"})
    project = make(store, folder)
    rows = (await projects.leaving(project))["held"]
    write(folder, {"a.md": "secret"})
    rows[1].pop("released")
    assert await projects.release(project, rows) == [(rows[0]["place_id"], "a.md")]
    assert await leaves(projects, project) == ["b.md"]
    assert await projects.release(project, [{**rows[0], "sha": None}]) == [(rows[0]["place_id"], "a.md")]


@pytest.fixture
def held_up(monkeypatch):
    """Stops the next look at the files until it is set. `held_up.entered` tells when it has come to one."""
    gate = threading.Event()
    gate.entered = threading.Event()
    look = chat_projects._Worker.look

    def slow(self, *args):
        gate.entered.set()
        assert gate.wait(10)
        return look(self, *args)

    monkeypatch.setattr(chat_projects._Worker, "look", slow)
    yield gate
    gate.set()


@pytest.mark.parametrize("change", ["unrelease", "private", "private and public"])
async def test_taking_back_wins_over_a_release_that_still_runs(projects, store, tmp_path, held_up, change):
    project = make(store, write(tmp_path / "notes", {"a.md": "apples", "b.md": "pears"}))
    place = ids(store, project)["notes"]
    rows = [{"place_id": place, "path": path, "sha": blob_shas(data).pop()}
            for path, data in (("a.md", b"apples"), ("b.md", b"pears"))]
    running = asyncio.create_task(projects.release(project, rows))
    while not held_up.entered.is_set():
        await asyncio.sleep(0.005)
    if change == "unrelease":
        projects.unrelease(project, [(place, "a.md")])
    else:
        projects.make_private(project)
        if "public" in change:
            store.set_project_privacy(project, True)
    held_up.set()
    left = ["a.md"] if change == "unrelease" else ["a.md", "b.md"]
    assert await running == [(place, path) for path in left]
    assert {path for _, path, _ in store.released(project)} == {"a.md", "b.md"} - set(left)
    store.set_project_privacy(project, True)
    assert await projects.release(project, rows) == []          # asked for again, later


# -- keys ----------------------------------------------------------------------------


async def test_a_file_with_a_key_stays_though_it_is_public(projects, store, tmp_path, github):
    """Also where only another passage of it is asked for."""
    filler = "\n\n".join(f"Paragraph {n} is about nothing much at all, only to fill the page." for n in range(600))
    folder = repo(tmp_path / "app", {"a.md": f"apples\n\n{filler}\n\nid: {KEY}\n", "b.md": "pears\n"})
    github.push(folder)
    project = make(store, folder)
    assert await leaves(projects, project) == ["b.md"]
    texts, searched = await ask(projects, project, "apples")
    assert (texts, searched["held_back"]) == (["pears"], 1)
    assert await held(projects, project) == {"a.md": ("key", False)}


async def test_a_key_that_shows_only_in_the_text_of_a_page_is_found(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.html": f"<p>&#65;{KEY[1:]}</p>", "b.html": f"<script>'{KEY}'</script><p>x</p>"})
    github.push(folder)
    assert await held(projects, make(store, folder)) == {"a.html": ("key", False), "b.html": ("key", False)}


async def test_a_pdf_is_scanned_by_the_text_the_index_holds(projects, store, tmp_path, github, monkeypatch):
    pages = {b"%PDF one": ["apples"], b"%PDF two": ["x" * 1490 + KEY + "x" * 200]}       # cut within the key
    reads = []

    def read_pdf(path):
        reads.append(path.name)
        return pages[path.read_bytes()], False

    monkeypatch.setattr(project_index, "read_pdf", read_pdf)
    folder = repo(tmp_path / "app", {"one.pdf": b"%PDF one", "two.pdf": b"%PDF two"})
    github.push(folder)
    monkeypatch.setattr(published, "holds_key", lambda text: KEY in text)       # it stands within a word here
    project = make(store, folder)
    assert await leaves(projects, project) == ["one.pdf"]
    assert (await ask(projects, project))[0] == ["apples"]
    assert await held(projects, project) == {"two.pdf": ("key", False)}
    assert reads == ["one.pdf", "two.pdf"]


async def test_a_pdf_that_was_read_in_part_stays(projects, store, tmp_path, github, monkeypatch):
    """Nobody has looked for a key in the rest of it."""
    monkeypatch.setattr(project_index, "read_pdf", lambda path: (["apples"], True))
    folder = repo(tmp_path / "app", {"one.pdf": b"%PDF one"})
    github.push(folder)
    project = make(store, folder)
    assert await leaves(projects, project) == []
    assert await release(projects, project, (ids(store, project)["app"], "one.pdf")) != []
    assert await held(projects, project) == {"one.pdf": ("partly", False)}


async def test_a_pdf_without_text_is_no_file_of_a_question(projects, store, tmp_path, github, monkeypatch):
    def read_pdf(path):
        raise PdfProblem("has no text")

    monkeypatch.setattr(project_index, "read_pdf", read_pdf)
    folder = repo(tmp_path / "app", {"one.pdf": b"%PDF one"})
    github.push(folder)
    assert (await ask(projects, make(store, folder)))[1]["held_back"] == 0


# -- what is there by now ------------------------------------------------------------


async def test_the_index_and_the_file_must_be_the_same(projects, store, tmp_path, github, monkeypatch):
    """The index has read a local edit, and the file is as on GitHub again when it is hashed."""
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    write(folder, {"a.md": "secret\n"})
    project = make(store, folder)
    look = published.look

    def back(*args):
        write(folder, {"a.md": "apples\n"})
        return look(*args)

    monkeypatch.setattr(published, "look", back)
    assert (await ask(projects, project, "secret"))[0] == []


async def test_also_when_size_and_time_are_the_same(projects, store, tmp_path, github, monkeypatch):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    write(folder, {"a.md": "secret\n"})
    project = make(store, folder)
    look = published.look

    def back(*args):
        put_aside(folder, "a.md", "apples\n")
        return look(*args)

    monkeypatch.setattr(published, "look", back)
    assert (await ask(projects, project, "secret"))[0] == []


@pytest.fixture
def two_pdfs(monkeypatch):
    """The text of each, by its bytes."""
    texts = {b"%PDF 1": "apples", b"%PDF 2": "secret"}
    monkeypatch.setattr(project_index, "read_pdf", lambda path: ([texts[path.read_bytes()]], False))


async def test_also_for_a_pdf(projects, store, tmp_path, github, two_pdfs):
    """Its own text is indexed, and the public one then takes its place."""
    folder = repo(tmp_path / "app", {"a.pdf": b"%PDF 1"})
    github.push(folder)
    write(folder, {"a.pdf": b"%PDF 2"})
    project = make(store, folder)
    await projects.files(project)
    put_aside(folder, "a.pdf", "%PDF 1")
    assert (await ask(projects, project))[0] == []
    os.utime(folder / "a.pdf", ns=(1, 1))               # so that the index reads it again
    assert (await ask(projects, project))[0] == ["apples"]


async def test_an_older_index_is_read_again_before_anything_leaves(store, tmp_path, github, two_pdfs):
    """It does not say from which bytes its text came."""
    folder = repo(tmp_path / "app", {"a.pdf": b"%PDF 1"})
    github.push(folder)
    write(folder, {"a.pdf": b"%PDF 2"})
    project = make(store, folder)
    before = Projects(store, tmp_path / "data")
    await before.files(project)
    await before.close()
    db = sqlite3.connect(tmp_path / "data" / "projects" / f"{project}.db")
    db.executescript("ALTER TABLE files DROP COLUMN sha; PRAGMA user_version = 2")
    db.close()
    put_aside(folder, "a.pdf", "%PDF 1")
    outside = Outside(store, {}, github_transport=httpx.MockTransport(github.answer))
    after = Projects(store, tmp_path / "data", outside)
    assert (await ask(after, project))[0] == ["apples"]
    await after.close()
    await outside.close()


async def test_a_change_while_github_is_asked_is_held_back(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n", "b.md": "pears\n"})
    github.push(folder)
    project = make(store, folder)

    async def change():
        github.meanwhile = None
        write(folder, {"a.md": "apples secret\n"})
        projects.refresh_soon(project)
        while projects.state(project)["state"] == "reading":
            await asyncio.sleep(0.005)

    github.meanwhile = change
    texts, searched = await ask(projects, project)
    assert (texts, searched["held_back"]) == (["pears"], 1)


async def test_a_project_that_becomes_private_while_github_is_asked(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)

    async def change():
        store.set_project_privacy(project, False)

    github.meanwhile = change
    texts, searched = await ask(projects, project)
    assert (texts, searched["held_back"], len(github.asked)) == ([], 1, 1)


async def test_a_place_that_gets_another_folder_while_github_is_asked(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    place = store.project(project)["places"][0]

    async def change():
        store.change_project(project, name="Garden", topic="", instructions="", places=[
            {**place, "path": str(write(tmp_path / "other", {"a.md": "apples\n"}))}])

    github.meanwhile = change
    assert (await ask(projects, project))[0] == []


@pytest.mark.parametrize("change", ["private", "unrelease", "places"])
async def test_what_changes_during_the_search_counts(projects, store, tmp_path, monkeypatch, change):
    folder, other = write(tmp_path / "notes", {"a.md": "apples"}), write(tmp_path / "other", {"a.md": "apples"})
    project = make(store, folder)
    place = store.project(project)["places"][0]
    await release(projects, project, (place["id"], "a.md"))
    gate, entered = threading.Event(), threading.Event()
    search = chat_projects._Worker.search_allowed

    def slow(self, *args):
        entered.set()
        assert gate.wait(10)
        return search(self, *args)

    monkeypatch.setattr(chat_projects._Worker, "search_allowed", slow)
    question = asyncio.create_task(ask(projects, project))
    while not entered.is_set():
        await asyncio.sleep(0.005)
    if change == "private":
        store.set_project_privacy(project, False)
    elif change == "unrelease":
        projects.unrelease(project, [(place["id"], "a.md")])
    else:
        store.change_project(project, name="Garden", topic="", instructions="", places=[
            {**place, "path": str(other)}])
    gate.set()
    texts, searched = await question
    assert (texts, searched["held_back"]) == ([], 1)


@pytest.mark.parametrize("way", ["gone", "link", "folder link"])
async def test_a_file_that_is_gone_or_a_link_by_now_stays(projects, store, tmp_path, github, monkeypatch, way):
    folder = repo(tmp_path / "app", {"docs/a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    look = published.look

    def swap(*args):
        aside = tmp_path / "aside"
        if way == "folder link":
            (folder / "docs").rename(aside)
            (folder / "docs").symlink_to(aside, target_is_directory=True)
        else:
            (folder / "docs" / "a.md").rename(aside)        # with its size and time
            if way == "link":
                (folder / "docs" / "a.md").symlink_to(aside)
        return look(*args)

    monkeypatch.setattr(published, "look", swap)
    try:
        assert (await ask(projects, project))[0] == []
    except OSError:
        pytest.skip("this account may not make links")


@pytest.fixture
def as_on_windows(monkeypatch):
    """There the time of the last change is the time the file was made."""
    facts = published.facts

    def without_change_time(full):
        found = facts(full)
        return found and (*found[:2], 0, *found[3:])

    monkeypatch.setattr(published, "facts", without_change_time)


async def test_what_the_index_reads_again_is_looked_at_again(projects, store, tmp_path, github, as_on_windows):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    assert (await ask(projects, project))[0] == ["apples"]
    info = (folder / "a.md").stat()
    write(folder, {"a.md": "an edit\n"})
    await projects.search(project, ["edit"], ALL, lambda done, of: None)
    write(folder, {"a.md": "secret\n"})
    os.utime(folder / "a.md", ns=(info.st_atime_ns, info.st_mtime_ns))
    assert (await ask(projects, project))[0] == []


async def test_also_when_a_place_was_taken_out_and_added_again(projects, store, tmp_path, github, as_on_windows):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    place = {**store.project(project)["places"][0], "id": None}
    assert (await ask(projects, project))[0] == ["apples"]
    put_aside(folder, "a.md", "secret\n")
    # Not read again so far: what leaves is the text from before, which was public.
    assert (await ask(projects, project))[0] == ["apples"]
    for places in ([], [place]):
        store.change_project(project, name="Garden", topic="", instructions="", places=places)
        assert (await ask(projects, project))[0] == []


async def test_a_link_is_noticed_also_after_a_look(projects, store, tmp_path, github, monkeypatch):
    """The file behind it is the same one, with the same facts."""
    folder = repo(tmp_path / "app", {"docs/a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    assert (await ask(projects, project))[0] == ["apples"]
    look = chat_projects._Worker.look

    def swap(self, *args):
        if not (tmp_path / "aside").exists():
            (folder / "docs").rename(tmp_path / "aside")
            try:
                (folder / "docs").symlink_to(tmp_path / "aside", target_is_directory=True)
            except OSError:
                pytest.skip("this account may not make links")
        return look(self, *args)

    monkeypatch.setattr(chat_projects._Worker, "look", swap)
    assert (await ask(projects, project))[0] == []


async def test_a_second_question_reads_no_file_again(projects, store, tmp_path, github, monkeypatch):
    folder = repo(tmp_path / "app", {"a.md": "apples\n", "b.md": "pears\n"})
    github.push(folder)
    project = make(store, folder)
    scanned = []
    monkeypatch.setattr(published, "holds_key", lambda text: bool(scanned.append(text)))
    await ask(projects, project)
    assert len(scanned) == 2
    await ask(projects, project)
    await leaves(projects, project)
    assert len(scanned) == 2 and len(github.asked) == 2
    put_aside(folder, "b.md", "plums\n")            # which the index itself cannot see
    assert "plums" not in (await ask(projects, project))[0]


async def test_the_first_look_says_how_far_it_is(projects, store, tmp_path, github, monkeypatch):
    monkeypatch.setattr(chat_projects, "PROGRESS_S", 0)
    folder = repo(tmp_path / "app", {"a.md": "apples\n", "b.md": "pears\n"})
    github.push(folder)
    project = make(store, folder)
    await projects.files(project)
    steps = []
    for _ in range(2):
        await projects.search(project, ["apples"], ALL, lambda done, of: steps.append((done, of)), outside=True)
        assert steps == [(0, 2), (1, 2)]


async def test_a_place_that_cannot_be_used_any_more_lets_nothing_leave(projects, store, tmp_path, github, monkeypatch):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"})
    github.push(folder)
    project = make(store, folder)
    assert await leaves(projects, project) == ["a.md"]

    def refuse(*args):
        raise chat_projects.PlaceRefused("moved")

    monkeypatch.setattr(chat_projects, "place_root", refuse)
    assert await leaves(projects, project) == []


async def test_only_picked_files_count(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n", "b.md": "apples\n"})
    github.push(folder)
    write(folder, {"b.md": "apples secret\n"})
    notes = write(tmp_path / "notes", {"c.md": "apples"})
    project = make(store, folder, notes)
    place = ids(store, project)["app"]
    scope = {"use": "picked", "places": [], "files": [[place, "a.md"], [place, "b.md"]]}
    texts, searched = await ask(projects, project, scope=scope)
    assert (texts, searched["files"], searched["held_back"]) == (["apples"], 1, 1)
    # Picked files that are all held back are there, though none is read.
    texts, searched = await ask(projects, project, scope={**scope, "files": [[place, "b.md"]]})
    assert (texts, searched["files"], searched["held_back"]) == ([], 0, 1)


async def test_held_files_move_up_when_others_are_released(projects, store, tmp_path, monkeypatch):
    """Each list has its own end, so every file can be released in the end, and taken back."""
    folder = write(tmp_path / "notes", {f"{name}.md": name for name in "cdefg"} | {"a.md": KEY, "b.md": KEY})
    project = make(store, folder)
    monkeypatch.setattr(chat_projects, "MAX_HELD", 2)

    async def shown():
        found = await projects.leaving(project)
        assert json.loads(json.dumps(found)) == found
        return [row["path"][0] for row in found["held"]], found["more"], [
            row["path"][0] for row in found["released"]], found["more_released"]
    assert await shown() == (["c", "d"], 5, [], 0)      # those that hold a key cannot be released, so they wait
    for after in ((["e", "f"], 3, ["c", "d"], 0), (["g", "a"], 1, ["c", "d"], 2), (["a", "b"], 0, ["c", "d"], 3)):
        await projects.release(project, (await projects.leaving(project))["held"])
        assert await shown() == after
    place = ids(store, project)["notes"]
    projects.unrelease(project, [(place, "c.md"), (place, "d.md")])
    assert await shown() == (["c", "d"], 2, ["e", "f"], 1)


async def test_no_folder_path_is_in_what_the_page_gets(projects, store, tmp_path, github):
    folder = repo(tmp_path / "app", {"a.md": "apples\n"}, None)
    found = await projects.leaving(make(store, folder))
    assert str(tmp_path) not in json.dumps(found)
    assert hashlib.sha1(b"blob 7\0apples\n").hexdigest() in blob_shas(b"apples\n")


async def test_whether_what_was_found_may_still_leave_is_told_at_once(store, projects, github, tmp_path, monkeypatch):
    for name in ("PUBLIC_S", "NOT_PUBLIC_S"):       # GitHub's answer is kept, but asked for again each time
        monkeypatch.setattr(door, name, 0)
    app, notes = repo(tmp_path / "app", {"a.md": "apples"}), write(tmp_path / "notes", {"b.md": "apples"})
    github.push(app)
    project = make(store, app, notes)
    place = ids(store, project)
    on_github, by_hand = {(place["app"], "a.md")}, {(place["notes"], "b.md")}
    assert projects.still_leave(project, set()) and not projects.still_leave(project, on_github)    # not looked at yet
    sha = blob_sha(b"apples")
    assert await projects.release(project, [{"place_id": place["notes"], "path": "b.md", "sha": sha}]) == []
    sources, _ = await projects.search(project, ["apples"], ALL, lambda done, of: None, outside=True)
    assert {(source["place_id"], source["path"]) for source in sources} == on_github | by_hand
    asked = len(github.asked)
    assert projects.still_leave(project, on_github | by_hand)
    assert not projects.still_leave(project, {*on_github, (place["app"], "other.md")})
    projects.unrelease(project, by_hand)
    assert projects.still_leave(project, on_github) and not projects.still_leave(project, on_github | by_hand)
    assert len(github.asked) == asked
    github.trees.clear()
    await projects.may_leave(project)               # where the app learns that the repo is private now
    assert not projects.still_leave(project, on_github)
    github.push(app)
    await projects.search(project, ["apples"], ALL, lambda done, of: None, outside=True)
    assert projects.still_leave(project, on_github)
    projects.make_private(project)
    assert not projects.still_leave(project, on_github)
    await projects.delete(project)
    assert not projects.still_leave(project, on_github)
