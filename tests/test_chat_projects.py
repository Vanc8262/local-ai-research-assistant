"""One project's files, kept ready on a thread of its own and searched for the engine."""
import asyncio
import gc
import json
import logging
import sqlite3
import subprocess
import sys
import threading
import time

import anyio
import pytest

from assistant.chat import project_index, projects as chat_projects
from assistant.chat.projects import Ended, PicksGone, Projects
from assistant.chat.store import Store, StoreError

ALL = {"use": "all"}
pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
async def nothing_unretrieved(anyio_backend):
    problems = []
    asyncio.get_running_loop().set_exception_handler(lambda loop, context: problems.append(context))
    yield
    gc.collect()
    await asyncio.sleep(0)
    assert problems == []


@pytest.fixture
def data(tmp_path):
    return tmp_path / "data"


@pytest.fixture
def store(data):
    opened = Store(data / "chat.db")
    yield opened
    opened.close()


@pytest.fixture
async def projects(store, data, nothing_unretrieved):
    opened = Projects(store, data)
    yield opened
    await opened.close()


@pytest.fixture
def gate(monkeypatch):
    """Holds the reading of files, as a PDF does that cannot be cancelled, until it is set. `gate.reads` are the
    texts asked for."""
    gate = threading.Event()
    gate.reads = []
    read_text = project_index.read_text

    def held(data):
        gate.reads.append(data.decode())
        assert gate.wait(10)
        return read_text(data)

    monkeypatch.setattr(project_index, "read_text", held)
    yield gate
    gate.set()


def write(folder, **texts):
    """Files named by the keywords, with "_" for "."."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in texts.items():
        (folder / name.replace("_", ".")).write_text(text, encoding="utf-8")
    return folder.resolve()


def place(folder, kind="folder"):
    return {"kind": kind, "name": folder.name, "path": str(folder), "data_files": False}


def make(store, *folders, name="Garden"):
    return store.create_project(name, "", "", [place(folder) for folder in folders])["id"]


def ids(store, project_id):
    return {one["name"]: one["id"] for one in store.project(project_id)["places"]}


async def until(condition):
    with anyio.fail_after(10):
        while not condition():
            await asyncio.sleep(0.005)


async def look(projects, project_id, *texts, scope=ALL, progress=lambda done, of: None):
    with anyio.fail_after(10):
        return await projects.search(project_id, list(texts), scope, progress)


async def ready(projects, project_id):
    await until(lambda: projects.state(project_id)["state"] != "reading")
    return projects.state(project_id)


def index_files(data):
    return sorted(path.name for path in (data / "projects").glob("*"))


def paths(sources):
    return [source["path"] for source in sources]


LONG = "\n\n".join(f"Paragraph {n} is about nothing much at all, only to fill the page." for n in range(600))


# -- searching ---------------------------------------------------------------------


async def test_a_small_project_is_given_whole(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="Apples are red.", b_md="Bananas are yellow."))
    sources, searched = await look(projects, project, "apples")
    assert paths(sources) == ["a.md", "b.md"]
    assert (sources[0]["n"], sources[0]["place"], sources[0]["text"]) == (1, "notes", "Apples are red.")
    assert searched == {"files": 2, "places": ["notes"], "problems": [], "whole": True, "scope": ALL}


async def test_a_large_project_gives_what_the_question_finds(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="Apples are red.", long_md=LONG))
    sources, searched = await look(projects, project, "apples")
    assert paths(sources) == ["a.md"] and not searched["whole"]
    sources, searched = await look(projects, project, "xylophone")
    assert (sources, searched["files"], searched["whole"]) == ([], 2, False)
    sources, _ = await look(projects, project, "make it shorter", "apples")
    assert "a.md" in paths(sources)


async def test_headers_that_do_not_fit_make_it_a_search(projects, store, tmp_path):
    """everything() counts the text only, so what is left out must not be called whole."""
    texts = {f"file{n}_md": "x" * 40 for n in range(400)}
    project = make(store, write(tmp_path / "notes", **texts, a_md="Apples are red."))
    sources, searched = await look(projects, project, "apples")
    assert paths(sources) == ["a.md"] and not searched["whole"]


async def test_a_change_is_seen_by_the_next_question(projects, store, tmp_path):
    folder = write(tmp_path / "notes", a_md="Apples are red.")
    project = make(store, folder)
    await look(projects, project, "apples")
    write(folder, a_md="Apples can be green too.", b_md="Pears.")
    sources, _ = await look(projects, project, "apples")
    assert [source["text"] for source in sources] == ["Apples can be green too.", "Pears."]


async def test_picked_places_and_files(projects, store, tmp_path):
    app, docs = write(tmp_path / "app", a_md="one", b_md="two"), write(tmp_path / "docs", c_md="three")
    project = store.create_project("P", "", "", [place(app), place(docs), place(tmp_path / "gone")])["id"]
    place_ids = ids(store, project)
    scope = {"use": "picked", "places": [place_ids["docs"]], "files": [[place_ids["app"], "b.md"]]}
    sources, searched = await look(projects, project, "one", scope=scope)
    assert sorted(paths(sources)) == ["b.md", "c.md"]
    assert searched == {"files": 2, "places": ["app", "docs"], "problems": [], "whole": True, "scope": scope}
    with pytest.raises(ValueError):
        await look(projects, project, "one", scope={"use": "whatever"})


async def test_picks_that_are_gone(projects, store, tmp_path):
    app, docs = write(tmp_path / "app", a_md="one", b_md="two"), write(tmp_path / "docs", c_md="three")
    project = make(store, app, docs, tmp_path / "off")
    old = ids(store, project)

    def picked(*places, files=()):
        return {"use": "picked", "places": list(places), "files": [list(file) for file in files]}

    both = picked(files=[(old["app"], "a.md"), (old["app"], "b.md")])
    assert "missing" not in (await look(projects, project, "one", scope=both))[1]
    (app / "a.md").unlink()
    sources, searched = await look(projects, project, "one", scope=both)
    assert (paths(sources), searched) == (["b.md"], {
        "files": 1, "places": ["app"], "problems": [], "whole": True, "scope": both, "missing": 1})
    with pytest.raises(PicksGone):
        await look(projects, project, "one", scope=picked(files=[(old["app"], "a.md")]))
    # A place that is off explains why its files are not there.
    sources, searched = await look(projects, project, "one", scope=picked(files=[(old["off"], "x.md")]))
    assert (sources, len(searched["problems"]), "missing" in searched) == ([], 1, False)

    def change(*folders):
        store.change_project(project, name="P", topic="", instructions="", places=[
            {**place(folder), "id": old["app"] if folder == app else None} for folder in folders])

    change(app)
    change(app, docs)               # docs was taken out and added again, so it has another id
    with pytest.raises(PicksGone):
        await look(projects, project, "one", scope=picked(old["docs"]))
    sources, searched = await look(projects, project, "one", scope=picked(old["docs"], old["app"]))
    assert (paths(sources), searched["missing"]) == (["b.md"], 1)


async def test_a_place_with_a_problem_is_named(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="one"), tmp_path / "gone")
    problem = {"place": "gone", "why": "was not found"}
    sources, searched = await look(projects, project, "one")
    assert paths(sources) == ["a.md"]
    assert (searched["places"], searched["problems"]) == (["notes"], [problem])
    assert await ready(projects, project) == {"state": "problem", "done": 0, "of": 0, "files": 1, "skipped": [],
                                              "problems": [problem]}


async def test_a_damaged_index_is_built_again_during_the_question(projects, store, data, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="Apples are red.", long_md=LONG))
    await look(projects, project, "apples")
    with sqlite3.connect(data / "projects" / f"{project}.db") as other:
        other.execute("DROP TABLE words")
    other.close()
    sources, _ = await look(projects, project, "apples")
    assert paths(sources) == ["a.md"]


async def test_a_search_that_keeps_failing_is_tried_twice(projects, store, tmp_path, monkeypatch):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    tries = []

    def fail(*args, **kwargs):
        tries.append(1)
        raise sqlite3.DatabaseError("malformed")

    monkeypatch.setattr(project_index.ProjectIndex, "everything", fail)
    with pytest.raises(sqlite3.DatabaseError):
        await look(projects, project, "one")
    assert len(tries) == 2


# -- sharing the work ---------------------------------------------------------------


async def test_questions_share_the_refresh_that_runs(projects, store, tmp_path, gate, monkeypatch):
    project = make(store, write(tmp_path / "notes", a_md="one", b_md="two"))
    listings = []
    list_files = chat_projects.list_files
    monkeypatch.setattr(chat_projects, "list_files", lambda *args: listings.append(1) or list_files(*args))
    monkeypatch.setattr(chat_projects, "PROGRESS_S", 0)
    projects.refresh_soon(project)
    await until(lambda: gate.reads)
    await until(lambda: projects.state(project)["of"])
    steps = []
    questions = [asyncio.create_task(look(projects, project, "one", progress=lambda *step: steps.append(step)))
                 for _ in range(2)]
    projects.refresh_soon(project)
    await asyncio.sleep(0.05)
    assert steps == [(0, 2), (0, 2)]            # one that joins is told at once how far it is
    state = projects.state(project)
    assert (state["state"], state["done"], state["of"]) == ("reading", 0, 2)
    gate.set()
    for question in questions:
        assert paths((await question)[0]) == ["a.md", "b.md"]
    assert (listings, gate.reads) == ([1], ["one", "two"]) and steps[-1] == (2, 2)


async def test_who_stops_waiting_leaves_the_refresh_running(projects, store, tmp_path, gate):
    project = make(store, write(tmp_path / "notes", a_md="one", b_md="two"))
    steps = []
    question = asyncio.create_task(look(projects, project, "one", progress=lambda *step: steps.append(step)))
    await until(lambda: steps)
    question.cancel()
    await asyncio.wait({question})
    told = len(steps)
    gate.set()
    assert (await ready(projects, project))["files"] == 2
    assert gate.reads == ["one", "two"] and len(steps) == told


async def test_places_changed_during_a_refresh_are_read_after_it(projects, store, tmp_path, gate):
    first, second = write(tmp_path / "first", a_md="one"), write(tmp_path / "second", b_md="two")
    project = make(store, first)
    projects.refresh_soon(project)
    await until(lambda: gate.reads)
    store.change_project(project, name="P", topic="", instructions="", places=[place(second)])
    projects.refresh_soon(project)
    question = asyncio.create_task(look(projects, project, "one"))
    gate.set()
    sources, searched = await question
    assert (paths(sources), searched["places"]) == (["b.md"], ["second"])


async def test_a_change_of_places_stops_the_reading_of_the_old_ones(projects, store, tmp_path, gate):
    first, second = write(tmp_path / "first", a_md="one", b_md="more"), write(tmp_path / "second", c_md="two")
    project = make(store, first)
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)

    def change(name, *folders):
        store.change_project(project, name="P", topic="", instructions="", places=[
            {**place(folder), "id": ids(store, project).get("first") if folder == first else None, "name": name}
            for folder in folders])
        projects.refresh_soon(project)

    change("second", second)
    gate.set()
    sources, searched = await question
    assert (paths(sources), searched["places"]) == (["c.md"], ["second"])
    assert gate.reads == ["one", "two"]             # not the rest of the old place


@pytest.mark.parametrize("told", [True, False])
async def test_places_changed_just_as_the_refresh_ends_are_read_before_the_search(projects, store, tmp_path, gate, told):
    """After the refresh has ended, and before the question that waited for it goes on."""
    first, second = write(tmp_path / "first", a_md="one"), write(tmp_path / "second", b_md="two", c_md="three")
    project = make(store, first)
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)

    def change(task):
        store.change_project(project, name="P", topic="", instructions="", places=[place(second)])
        if told:                # as the route does, right after the change
            projects.refresh_soon(project)

    projects._projects[project].refresh.add_done_callback(change)
    gate.set()
    sources, searched = await question
    assert paths(sources) == ["b.md", "c.md"]
    assert (searched["files"], searched["places"], searched["whole"]) == (2, ["second"], True)


async def test_a_refresh_begun_just_as_another_ends_is_waited_for(projects, store, tmp_path, gate):
    """It may change the index before the search, which would then not fit the list of files."""
    folder = write(tmp_path / "notes", a_md="one")
    project = make(store, folder)
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)

    def change(task):
        write(folder, b_md="two")
        projects.refresh_soon(project)

    projects._projects[project].refresh.add_done_callback(change)
    gate.set()
    sources, searched = await question
    assert (paths(sources), searched["files"]) == (["a.md", "b.md"], 2)


async def test_a_new_name_or_another_question_does_not_stop_the_reading(projects, store, tmp_path, gate):
    folder = write(tmp_path / "notes", a_md="one", b_md="two")
    project = make(store, folder)
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)
    store.change_project(project, name="P", topic="", instructions="", places=[
        {**place(folder), "id": ids(store, project)["notes"], "name": "renamed"}])
    projects.refresh_soon(project)
    other = asyncio.create_task(look(projects, project, "two"))
    await asyncio.sleep(0.05)
    gate.set()
    assert (await question)[1]["places"] == (await other)[1]["places"] == ["renamed"]
    assert gate.reads == ["one", "two"]


async def test_a_refresh_by_hand_also_reads_what_failed(projects, store, tmp_path, monkeypatch, gate):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    asked = []
    refresh = project_index.ProjectIndex.refresh
    monkeypatch.setattr(project_index.ProjectIndex, "refresh", lambda self, listing, progress, stopped, again=False:
                        asked.append(again) or refresh(self, listing, progress, stopped, again))
    projects.refresh_soon(project)
    await until(lambda: gate.reads)
    projects.refresh_soon(project, again=True)      # not lost in the one that runs
    projects.refresh_soon(project, again=True)
    gate.set()
    await ready(projects, project)
    await look(projects, project, "one")
    assert asked == [False, True, False]


async def test_the_steps_of_an_earlier_refresh_are_not_told_again(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    await look(projects, project, "one")
    steps = []
    await look(projects, project, "one", progress=lambda *step: steps.append(step))
    assert steps == []


async def test_progress_is_told_now_and_then_only(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", **{f"file{n}_md": "x" for n in range(200)}))
    steps = []
    await look(projects, project, "x", progress=lambda *step: steps.append(step))
    assert steps[0] == (0, 200) and len(steps) < 50


# -- what the page asks ---------------------------------------------------------------


async def test_state_and_files(projects, store, tmp_path):
    folder = write(tmp_path / "notes", a_md="one", b_md="two")
    (folder / "bad.md").write_bytes(b"\0\1\2")
    project = make(store, folder)
    place_id = ids(store, project)["notes"]
    assert projects.state(project)["state"] == "reading"        # asking is enough to have it read
    assert await ready(projects, project) == {
        "state": "ready", "done": 0, "of": 0, "files": 2, "problems": [],
        "skipped": [{"place_id": place_id, "place": "notes", "path": "bad.md", "why": "is not text"}]}
    assert await projects.files(project) == [{"place_id": place_id, "place": "notes", "path": "a.md"},
                                             {"place_id": place_id, "place": "notes", "path": "b.md"}]
    for call in (projects.state, projects.refresh_soon):
        with pytest.raises(KeyError):
            call("nope")
    for call in (projects.files, projects.delete):
        with pytest.raises(KeyError):
            await call("nope")


async def test_files_waits_for_the_first_reading_only(projects, store, tmp_path, gate):
    folder = write(tmp_path / "notes", a_md="one")
    project = make(store, folder)
    asked = asyncio.create_task(projects.files(project))
    await until(lambda: gate.reads)
    assert not asked.done()
    gate.set()
    assert paths(await asked) == ["a.md"]
    gate.clear()
    write(folder, b_md="two")
    projects.refresh_soon(project)
    await until(lambda: len(gate.reads) == 2)
    with anyio.fail_after(1):
        assert paths(await projects.files(project)) == ["a.md"]


async def test_trouble_with_the_index_shows_and_logs_no_detail(projects, store, tmp_path, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    project = make(store, write(tmp_path / "notes", a_md="one"))

    def fail(*args):
        raise OSError(f"cannot delete {tmp_path}")

    monkeypatch.setattr(chat_projects, "ProjectIndex", fail)
    projects.refresh_soon(project)
    assert (await ready(projects, project))["state"] == "problem"
    assert await projects.files(project) == []
    with pytest.raises(OSError):
        await look(projects, project, "one")
    assert "OSError" in caplog.text and str(tmp_path) not in caplog.text
    monkeypatch.undo()
    assert paths((await look(projects, project, "one"))[0]) == ["a.md"]
    assert projects.state(project)["state"] == "ready"


# -- the end ---------------------------------------------------------------------------


async def test_deleting_a_project_removes_its_index_only(projects, store, data, tmp_path):
    folder = write(tmp_path / "notes", a_md="one")
    kept, gone = make(store, folder), make(store, folder)
    for project in (kept, gone):
        await look(projects, project, "one")
    for ending in ("-journal", "-wal", "-shm"):
        (data / "projects" / f"{gone}.db{ending}").touch()
    chat = store.create_chat(gone)["id"]
    await projects.delete(gone)
    assert index_files(data) == [f"{kept}.db"]
    assert store.project(gone) is None and store.chat_row(chat)["project_id"] is None
    assert (folder / "a.md").read_text() == "one"
    assert paths((await look(projects, kept, "one"))[0]) == ["a.md"]


async def test_a_project_not_used_since_the_start_is_deleted_too(store, data, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    before = Projects(store, data)
    await look(before, project, "one")
    await before.close()
    after = Projects(store, data)
    assert index_files(data) == [f"{project}.db"]
    await after.delete(project)
    assert index_files(data) == [] and store.list_projects() == []
    await after.close()


async def test_deleting_a_project_that_is_being_read(projects, store, data, tmp_path, gate, monkeypatch):
    monkeypatch.setattr(chat_projects, "END_S", 0.1)
    project = make(store, write(tmp_path / "notes", a_md="one", b_md="two"))
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)
    with anyio.fail_after(2):
        await projects.delete(project)          # does not wait for a PDF of a minute
        with pytest.raises(RuntimeError):
            await question
    assert store.project(project) is None
    gate.set()
    await until(lambda: index_files(data) == [])        # the thread deletes it once it is free
    await asyncio.sleep(0.05)
    assert index_files(data) == [] and gate.reads == ["one"]


async def test_a_project_deleted_as_its_refresh_ends_is_no_error(projects, store, tmp_path, monkeypatch, caplog):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    settle = chat_projects._settle

    def settle_and_delete(*args):
        settle(*args)
        store.delete_project(project)       # before the refresh takes the answer

    monkeypatch.setattr(chat_projects, "_settle", settle_and_delete)
    with pytest.raises(Ended):
        await look(projects, project, "one")
    assert caplog.text == ""


async def test_an_index_that_cannot_be_deleted_goes_at_the_next_start(projects, store, data, tmp_path, monkeypatch):
    folder = write(tmp_path / "notes", a_md="one")
    kept, gone = make(store, folder), make(store, folder)
    for project in (kept, gone):
        await look(projects, project, "one")

    def held(file):
        raise PermissionError("in use")

    with monkeypatch.context() as patch:
        patch.setattr(chat_projects, "_delete", held)
        await projects.delete(gone)
    assert store.project(gone) is None and f"{gone}.db" in index_files(data)
    (data / "projects" / f"{gone}.db-journal").touch()
    (data / "projects" / f"{kept}.db-journal").touch()      # SQLite may need it
    (data / "projects" / "mine.txt").touch()
    Projects(store, data)
    assert index_files(data) == sorted([f"{kept}.db", f"{kept}.db-journal", "mine.txt"])


async def test_a_project_the_store_cannot_delete_goes_on(projects, store, tmp_path, monkeypatch):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    await look(projects, project, "one")

    def full(project_id):
        raise sqlite3.OperationalError("database or disk is full")

    with monkeypatch.context() as patch:
        patch.setattr(store, "delete_project", full)
        with pytest.raises(sqlite3.OperationalError):
            await projects.delete(project)
    assert paths((await look(projects, project, "one"))[0]) == ["a.md"]


async def test_a_project_not_yet_cleared_from_disk_still_loses_its_index(projects, store, data, tmp_path, monkeypatch):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    await look(projects, project, "one")
    monkeypatch.setattr(store, "_checkpoint", lambda: False)
    with pytest.raises(StoreError):
        await projects.delete(project)
    assert index_files(data) == [] and store.project(project) is None


async def test_closing_does_not_wait_for_a_long_read(store, data, tmp_path, gate, monkeypatch):
    monkeypatch.setattr(chat_projects, "END_S", 0.1)
    projects = Projects(store, data)
    project = make(store, write(tmp_path / "notes", a_md="one", b_md="two"))
    question = asyncio.create_task(look(projects, project, "one"))
    await until(lambda: gate.reads)
    with anyio.fail_after(2):
        await projects.close()
        with pytest.raises(RuntimeError):
            await question
    monkeypatch.setattr(store, "project", lambda project_id: pytest.fail("uses the store"))
    projects.refresh_soon(project)
    with pytest.raises(RuntimeError):
        await look(projects, project, "one")
    gate.set()
    await until(lambda: not any(thread.name == chat_projects.THREAD for thread in threading.enumerate()))
    assert gate.reads == ["one"]        # stopped after the file it was at


async def test_a_thread_that_still_reads_does_not_hold_up_the_end_of_the_program(tmp_path):
    """The real end of a process, where an ordinary thread would be waited for."""
    folder = write(tmp_path / "notes", a_md="one")
    script = f"""
import asyncio, time
from pathlib import Path
from assistant.chat import project_index, projects
from assistant.chat.store import Store
project_index.read_text = lambda data: time.sleep(30)
projects.END_S = 0.1
async def main():
    store = Store(Path({str(tmp_path / "data" / "chat.db")!r}))
    place = {place(folder)!r}
    project = store.create_project("P", "", "", [place])["id"]
    opened = projects.Projects(store, Path({str(tmp_path / "data")!r}))
    opened.refresh_soon(project)
    while not opened.state(project)["of"]:
        await asyncio.sleep(0.01)
    await opened.close()
    store.close()
asyncio.run(main())
"""
    started = time.monotonic()
    done = await asyncio.to_thread(subprocess.run, [sys.executable, "-c", script], capture_output=True, text=True,
                                   timeout=25)
    assert (done.returncode, done.stderr) == (0, "") and time.monotonic() - started < 20


async def test_what_is_saved_with_an_answer_is_plain_json(projects, store, tmp_path):
    project = make(store, write(tmp_path / "notes", a_md="one"))
    found = await look(projects, project, "one")
    assert json.loads(json.dumps(found)) == list(found)
