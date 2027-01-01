"""Keeps each project's word index up to date and searches it, for the engine and the routes.

The event loop's side decides what is done; the reading and searching is done on one thread for each project,
which is given all it needs and never uses the store. No question, passage, name or path goes into a log.
"""
from __future__ import annotations

import asyncio
import logging
import re
import sqlite3
import threading
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from queue import SimpleQueue

from .catch_up import commits_since, files_since
from .grounding import PASSAGES, number
from .places import PlaceRefused, list_files, trouble
from .project_index import UNREADABLE, ProjectIndex, _delete
from .store import Store

PROGRESS_S = 0.5        # how often progress is told: the engine saves each step
END_S = 2.0             # how long deleting a project, or closing, waits for a thread to end
THREAD = "project files"
BESIDE = ("-journal", "-wal", "-shm")       # what SQLite may leave beside a database
INDEX_FILE = re.compile(rf"([0-9a-f]{{32}})\.db(?:{'|'.join(BESIDE)})?")
DAMAGE = (sqlite3.DatabaseError, UnicodeDecodeError)        # what a damaged index raises

log = logging.getLogger(__name__)

Progress = Callable[[int, int], None]       # files read, and of how many


class Ended(RuntimeError):
    """The project is deleted, or the app closes: its files are not read any more."""


class PicksGone(RuntimeError):
    """None of the picked places and files is in the project any more, so there was nothing to search."""


class _Worker:
    """The one thread that reads a project's files and uses its index.

    A daemon: it can sit in a PDF for a minute, which nothing can cancel and the end of the app must not wait for.
    An index cut off in that way is as it was before.
    """

    def __init__(self, file: Path, data_dir: Path) -> None:
        self.ended = asyncio.Event()
        self._file = file
        self._data_dir = data_dir
        self._loop = asyncio.get_running_loop()
        self._jobs: SimpleQueue = SimpleQueue()
        self._waiting: set[asyncio.Future] = set()
        self._stopping = threading.Event()
        self._delete_file = False
        self._index: ProjectIndex | None = None         # used on the thread only
        threading.Thread(target=self._work, name=THREAD, daemon=True).start()

    # -- on the event loop -------------------------------------------------------------

    def run(self, job: Callable[[], object]) -> asyncio.Future:
        """What the job gives, once the thread has come to it. Ended if it no longer will."""
        answer = self._loop.create_future()
        if self._stopping.is_set():
            answer.set_exception(Ended())
        else:
            self._waiting.add(answer)
            answer.add_done_callback(self._waiting.discard)
            self._jobs.put((job, answer))
        return answer

    def end(self, delete_file: bool = False) -> None:
        """Those who wait are told at once. The thread ends after the file it is at, and then deletes the index
        if asked, so that it cannot bring the file back."""
        self._delete_file = delete_file
        self._stopping.set()
        for answer in self._waiting:
            if not answer.done():
                answer.set_exception(Ended())
        self._jobs.put(None)

    # -- on the thread -----------------------------------------------------------------

    def _work(self) -> None:
        while item := self._jobs.get():
            job, answer = item
            result = problem = None
            if not self._stopping.is_set():
                try:
                    result = job()
                except Exception as exc:
                    problem = exc
            self._tell(_settle, answer, result, problem)
        if self._index:
            with suppress(sqlite3.Error):
                self._index.close()
        if self._delete_file:
            for ending in (*BESIDE, ""):
                with suppress(OSError):         # still held by another program: the next start deletes it
                    _delete(self._file.with_name(self._file.name + ending))
        self._tell(self.ended.set)

    def _tell(self, call: Callable, *args: object) -> None:
        with suppress(RuntimeError):            # the app has ended meanwhile
            self._loop.call_soon_threadsafe(call, *args)

    def refresh(self, places: list[dict], again: bool, stop: threading.Event, progress: Progress) -> dict | None:
        """The index's answer, with the files it holds as `held` and the places' `problems`. None when stopped."""
        told = float("-inf")

        def tell(done: int, of: int) -> None:
            nonlocal told
            if time.monotonic() - told >= PROGRESS_S:
                told = time.monotonic()
                self._tell(progress, done, of)

        def stopped() -> bool:
            return stop.is_set() or self._stopping.is_set()

        listing = list_files(places, self._data_dir)
        if stopped():
            return None
        if self._index is None:         # not in __init__: it can fail, and is then tried again
            self._index = ProjectIndex(self._file)
        found = self._index.refresh(listing, tell, stopped, again)
        return None if stopped() else {**found, "held": self._index.files(), "problems": listing.problems}

    def search(self, texts: list[str], only: set[tuple[str, str]], places: set[str],
               names: dict[str, str]) -> tuple[list[dict], bool]:
        """The sources, and whether they are all there is."""
        if hits := self._index.everything(only, places):
            sources = number(hits, names)
            if len(sources) == len(hits):       # their headers can be too much where the text alone is not
                return sources, True
        return number(self._index.search(texts, PASSAGES, only, places), names), False


@dataclass(eq=False)
class _Project:
    """What is known of a project that was used since the app started."""
    worker: _Worker
    refresh: asyncio.Task | None = None         # the one that runs, which all who need one share
    reading: list[tuple] = field(default_factory=list)          # the places it reads, as _to_read gives them
    stop: threading.Event = field(default_factory=threading.Event)      # makes it begin again
    again: bool = False         # whether it was asked to try the PDFs that gave nothing
    done: int = 0
    of: int = 0
    found: dict | None = None   # what the last refresh gave
    failed: bool = False        # whether the last one gave nothing
    watchers: list[Progress] = field(default_factory=list)


class Projects:
    """Used from the app's event loop. A project that does not exist is a KeyError."""

    def __init__(self, store: Store, data_dir: Path) -> None:
        self._store = store
        self._data_dir = Path(data_dir)
        self._folder = self._data_dir / "projects"
        self._projects: dict[str, _Project] = {}
        self._closing = False
        self._delete_left_over()

    async def search(self, project_id: str, texts: list[str], scope: dict,
                     progress: Progress) -> tuple[list[dict], dict]:
        """The numbered sources for the question, texts[0], and what was searched. The index is brought up to date
        first. Who stops waiting leaves that running. PicksGone when files were picked and none is there any more;
        of those that are gone beside others, `missing` in what was searched is the number."""
        for last in (False, True):
            try:
                project = await self._refreshed(project_id, progress)
                names = self._names(project_id)
                only, places = _chosen(scope, names)
                used = [file for file in project.found["held"]
                        if file["place_id"] in places or (file["place_id"], file["path"]) in only]
                wanted = places | {place_id for place_id, _ in only}
                problems = [one for one in project.found["problems"] if one["place_id"] in wanted]
                if scope["use"] == "picked" and not used and not problems:
                    raise PicksGone
                sources, whole = await project.worker.run(
                    partial(project.worker.search, texts, only, places, names))
                break
            except DAMAGE:              # the next refresh builds the index again
                if last:
                    raise
        # A place that could not be read, or not all of it, was searched if it still gave some files.
        searched = wanted - {one["place_id"] for one in problems} | {file["place_id"] for file in used}
        missing = _missing(scope, names, used, problems)
        return sources, {
            "files": len(used), "places": [name for place_id, name in names.items() if place_id in searched],
            "problems": _problems(problems, names), "whole": whole, "scope": scope,
            **({"missing": missing} if missing else {})}

    def refresh_soon(self, project_id: str, again: bool = False) -> None:
        """In the background, after making or changing a project. `again` also tries the PDFs that gave no text,
        for when the person asks for a refresh."""
        if self._closing:
            return
        project = self._project(project_id)
        project.again = project.again or again
        self._start_refresh(project_id, project)

    def state(self, project_id: str) -> dict:
        """What the page shows of the index. The first look at a project since the app started has it read.
        A "problem" without `problems` is one with the index itself."""
        names = self._names(project_id)
        if project_id not in self._projects:
            self.refresh_soon(project_id)
        project = self._projects.get(project_id)
        found = project and project.found or {"files": 0, "skipped": [], "problems": []}
        state, done, of = "ready", 0, 0
        if project is None or project.refresh:
            state = "reading"
            if project:
                done, of = project.done, project.of
        elif project.failed or found["problems"]:
            state = "problem"
        return {"state": state, "done": done, "of": of, "files": found["files"],
                "skipped": _with_place(found["skipped"], names), "problems": _problems(found["problems"], names)}

    async def files(self, project_id: str) -> list[dict]:
        """The files a question can use, each {"place_id", "place", "path"}, as the last refresh left them. Only
        the first refresh is waited for. None if that fails, and state() then says so."""
        project = self._project(project_id)
        if project.found is None:
            with suppress(Exception):       # the refresh has logged it
                await self._refreshed(project_id)
        held = project.found["held"] if project.found else []
        return _with_place([{"place_id": file["place_id"], "path": file["path"]} for file in held],
                           self._names(project_id))

    async def changes(self, project_id: str, since: str) -> list[dict]:
        """What changed in each place since then, after a refresh. A place that cannot be read says so as its
        "problem", and the others are still looked at."""
        project, failed = self._project(project_id), False
        try:
            await self._refreshed(project_id)
        except Ended:
            self._places(project_id)        # a KeyError if that is because it was deleted
            raise
        except Exception:                   # the refresh has logged it. Git can still be asked
            failed = True
        found = project.found or {"held": [], "problems": []}
        problems = {one["place_id"]: one["why"] for one in reversed(found["problems"])}       # the first of each
        shown, places = {}, self._places(project_id)
        for place in places:
            commits, more, why = [], 0, problems.get(place["id"])
            if place["kind"] == "repo" and not why:
                try:        # not on the project's own thread, where a slow git would hold up every search
                    commits, more = await asyncio.to_thread(commits_since, place, self._data_dir, since)
                except PlaceRefused as refused:
                    why = trouble(refused)
                if self._closing:
                    raise Ended
            files, more_files = files_since(found["held"], place["id"], since)
            shown[place["id"]] = {"id": place["id"], "name": place["name"], "kind": place["kind"],
                                  "commits": commits, "more_commits": more, "files": files, "more_files": more_files,
                                  "problem": why or (UNREADABLE if failed else None)}
        # While git runs, places can go, get another name, or get another folder, of which nothing has been read.
        now = {(place["id"], place["kind"], place["path"]): place["name"] for place in self._places(project_id)}
        return [{**shown[place["id"]], "name": now[key]} for place in places
                if (key := (place["id"], place["kind"], place["path"])) in now]

    async def delete(self, project_id: str) -> None:
        """Deletes the project and its index. The project goes first, so that nothing can start to read it again.
        What cannot be deleted of the index now goes when its thread ends, or else at the next start."""
        self._names(project_id)         # only a real id may become a file's name
        try:
            self._store.delete_project(project_id)
        finally:                        # it also raises when the project is gone, but not yet cleared from disk
            if self._store.project(project_id) is None:
                project = self._projects.pop(project_id, None)
                worker = project.worker if project else self._new_worker(project_id)
                worker.end(delete_file=True)
                await _ended([worker])

    async def close(self) -> None:
        """Ends all reading. The store is not used after this."""
        self._closing = True
        tasks = {project.refresh for project in self._projects.values() if project.refresh}
        workers = [project.worker for project in self._projects.values()]
        for worker in workers:
            worker.end()
        if tasks:
            await asyncio.wait(tasks)
        await _ended(workers)

    # -- inside ------------------------------------------------------------------------

    def _names(self, project_id: str) -> dict[str, str]:
        """The project's places as they are now: each name by its id, in order."""
        return {place["id"]: place["name"] for place in self._places(project_id)}

    def _places(self, project_id: str) -> list[dict]:
        project = self._store.project(project_id)
        if project is None:
            raise KeyError(project_id)
        return project["places"]

    def _project(self, project_id: str) -> _Project:
        if self._closing:
            raise Ended
        self._places(project_id)
        if project_id not in self._projects:
            self._projects[project_id] = _Project(self._new_worker(project_id))
        return self._projects[project_id]

    def _new_worker(self, project_id: str) -> _Worker:
        return _Worker(self._folder / f"{project_id}.db", self._data_dir)

    async def _refreshed(self, project_id: str, progress: Progress | None = None) -> _Project:
        """Returns once the index is up to date, by the refresh that runs or a new one. Until the caller next waits,
        `found` and the index are then of the same pass, and a job given to the worker comes before the next pass."""
        while True:
            project = self._project(project_id)
            task = self._start_refresh(project_id, project)
            if progress:
                project.watchers.append(progress)
                if project.of:
                    progress(project.done, project.of)
            try:
                await asyncio.wait({task})      # not the task itself: who stops waiting leaves it alone
            finally:
                if progress:
                    project.watchers.remove(progress)
            task.result()
            try:
                places = self._places(project_id)
            except KeyError:                    # deleted just now
                raise Ended from None
            # Between the task's end and this line, the places can change and another refresh can begin.
            if project.refresh is None and project.reading == _to_read(places):
                return project

    def _start_refresh(self, project_id: str, project: _Project) -> asyncio.Task:
        """Or the one that runs. What that reads of places that have changed since is of no use, so it begins
        again."""
        if project.refresh is None:
            project.reading, project.done, project.of = [], 0, 0
            project.refresh = asyncio.create_task(self._refresh(project_id, project))
            # Taken, so asyncio does not report it as lost when nobody waits.
            project.refresh.add_done_callback(lambda task: task.cancelled() or task.exception())
        elif project.reading and project.reading != _to_read(self._places(project_id)):
            project.stop.set()
        return project.refresh

    async def _refresh(self, project_id: str, project: _Project) -> None:
        def progress(done: int, of: int) -> None:
            project.done, project.of = done, of
            for watcher in list(project.watchers):
                watcher(done, of)

        def places_now() -> list[dict]:
            try:
                return self._places(project_id)
            except KeyError:            # deleted just now
                raise Ended from None

        try:
            while True:
                places, again = places_now(), project.again
                project.reading, project.stop = _to_read(places), threading.Event()
                project.done = project.of = 0
                found = await project.worker.run(
                    partial(project.worker.refresh, places, again, project.stop, progress))
                if found is None:       # stopped
                    continue
                project.found = found
                # Changed, or asked for by hand, meanwhile: those who share this one need that too.
                if (project.reading, again) == (_to_read(places_now()), project.again):
                    break
            project.failed = False
        except Exception as exc:
            project.failed = True
            if not isinstance(exc, Ended):
                log.error("%s while a project's files were read", type(exc).__name__)     # its text can hold a path
            raise
        finally:
            project.again = False
            project.refresh = None

    def _delete_left_over(self) -> None:
        """Index files whose project is gone. Not what stands beside another's: SQLite may need it."""
        known = {project["id"] for project in self._store.list_projects()}
        with suppress(OSError):         # there is no such folder yet
            for file in list(self._folder.iterdir()):
                found = INDEX_FILE.fullmatch(file.name)
                if found and found[1] not in known:
                    with suppress(OSError):     # still in use: the next start tries again
                        file.unlink()


def _settle(answer: asyncio.Future, result: object, problem: Exception | None) -> None:
    if answer.done():           # nobody waits any more
        return
    if problem:
        answer.set_exception(problem)
    else:
        answer.set_result(result)


async def _ended(workers: list[_Worker]) -> None:
    with suppress(TimeoutError):
        async with asyncio.timeout(END_S):
            for worker in workers:
                await worker.ended.wait()


def _to_read(places: list[dict]) -> list[tuple]:
    """What of the places decides which files are read. Not their names."""
    return [(place["id"], place["kind"], place["path"], place["data_files"]) for place in places]


def _chosen(scope: dict, names: dict[str, str]) -> tuple[set[tuple[str, str]], set[str]]:
    """The files and the whole places that may be used, of this project's places only."""
    if scope["use"] == "all":
        return set(), set(names)
    if scope["use"] == "picked":
        return {(place_id, path) for place_id, path in scope["files"] if place_id in names}, {
            place_id for place_id in scope["places"] if place_id in names}
    raise ValueError("there is no such scope")


def _missing(scope: dict, names: dict[str, str], used: list[dict], problems: list[dict]) -> int:
    """How many of the picked places and files are gone, without those that a place's problem explains."""
    if scope["use"] != "picked":
        return 0
    held = {(file["place_id"], file["path"]) for file in used}
    explained = {one["place_id"] for one in problems}
    return (sum(place_id not in names for place_id in set(scope["places"]))
            + sum((place_id, path) not in held and place_id not in explained
                  for place_id, path in {tuple(file) for file in scope["files"]}))


def _with_place(entries: list[dict], names: dict[str, str]) -> list[dict]:
    """With each place's name. A place that was taken out since is left out."""
    return [{**one, "place": names[one["place_id"]]} for one in entries if one["place_id"] in names]


def _problems(entries: list[dict], names: dict[str, str]) -> list[dict]:
    return [{"place": one["place"], "why": one["why"]} for one in _with_place(entries, names)]
