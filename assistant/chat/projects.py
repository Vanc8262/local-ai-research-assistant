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
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from contextlib import suppress
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from queue import SimpleQueue

from . import published
from .catch_up import commits_since, files_since
from .grounding import PASSAGES, number
from .outside import Blocked, Outside
from .places import PlaceRefused, list_files, place_root, trouble
from .project_index import UNREADABLE, ProjectIndex, _delete
from .published import Look, github_name
from .store import Store

PROGRESS_S = 0.5        # how often progress is told: the engine saves each step
END_S = 2.0             # how long deleting a project, or closing, waits for a thread to end
MAX_HELD = 500          # how many files that stay here are listed, and how many released ones. The rest is counted
THREAD = "project files"
BESIDE = ("-journal", "-wal", "-shm")       # what SQLite may leave beside a database
INDEX_FILE = re.compile(rf"([0-9a-f]{{32}})\.db(?:{'|'.join(BESIDE)})?")
DAMAGE = (sqlite3.DatabaseError, UnicodeDecodeError)        # what a damaged index raises

log = logging.getLogger(__name__)

Progress = Callable[[int, int], None]       # files read, and of how many
File = tuple[str, str]      # the id of its place, and its path in there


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
        self._index: ProjectIndex | None = None         # used on the thread only, as is the next one
        self._looks: dict[File, tuple[tuple, Look]] = {}        # each file's facts, and what was seen then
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

    def _now_and_then(self, progress: Progress) -> Progress:
        """Tells it on the event loop, though not of each file."""
        told = float("-inf")

        def tell(done: int, of: int) -> None:
            nonlocal told
            if time.monotonic() - told >= PROGRESS_S:
                told = time.monotonic()
                self._tell(progress, done, of)

        return tell

    def refresh(self, places: list[dict], again: bool, stop: threading.Event, progress: Progress) -> dict | None:
        """The index's answer, with the files it holds as `held` and the places' `problems`. None when stopped."""
        def stopped() -> bool:
            return stop.is_set() or self._stopping.is_set()

        listing = list_files(places, self._data_dir)
        if stopped():
            return None
        if self._index is None:         # not in __init__: it can fail, and is then tried again
            self._index = ProjectIndex(self._file)
        found = self._index.refresh(listing, self._now_and_then(progress), stopped, again)
        return None if stopped() else {**found, "held": self._index.files(), "problems": listing.problems}

    def search(self, texts: list[str], only: set[tuple[str, str]], places: set[str],
               names: dict[str, str]) -> tuple[list[dict], bool]:
        """The sources, and whether they are all there is."""
        if hits := self._index.everything(only, places):
            sources = number(hits, names)
            if len(sources) == len(hits):       # their headers can be too much where the text alone is not
                return sources, True
        return number(self._index.search(texts, PASSAGES, only, places), names), False

    def look(self, places: list[dict], files: Iterable[File], progress: Progress | None = None
             ) -> dict[File, Look | None]:
        """Each of the files as it is now, or None where that is not what the index holds. Only a file that
        changed since the last look is read: to scan one for keys takes longer than to put it into the index."""
        held = {(file["place_id"], file["path"]): (file["sha"], file["whole"]) for file in self._index.files()}
        roots, looks, unread = {}, {}, []
        for place in places:
            with suppress(PlaceRefused):
                roots[place["id"]] = place_root(place, self._data_dir)
        for file in files:
            looks[file] = None
            if file in held and file[0] in roots:
                full = roots[file[0]] / file[1]
                # Taken before the file is read, so that a change meanwhile has it read again. And with the hash of what
                # the index holds: on Windows the facts alone can be the same for other content.
                known = full, published.facts(full), *held[file]
                before, seen = self._looks.get(file, (None, None))
                if before == known:
                    looks[file] = seen
                else:
                    unread.append((file, full, known))
        tell = self._now_and_then(progress) if progress else lambda done, of: None
        for done, (file, full, known) in enumerate(unread):
            if self._stopping.is_set():
                raise Ended
            tell(done, len(unread))
            looks[file] = published.look(full, file[1], *held[file], self._index.passages(*file))
            if looks[file]:             # else it may only be in use just now, so it is tried again
                self._looks[file] = known, looks[file]
        return looks

    def look_with_names(self, places: list[dict], files: Iterable[File], progress: Progress | None
                        ) -> tuple[dict, dict]:
        """The same, and what each repo is called on GitHub."""
        return self.look(places, files, progress), {
            place["id"]: github_name(Path(place["path"])) for place in places if place["kind"] == "repo"}

    def search_allowed(self, texts: list[str], places: list[dict], allowed: dict[File, Look],
                       names: dict[str, str]) -> tuple[list[dict], bool, int]:
        """A search of the files that are still as they were when they were allowed, and how many those are. No
        refresh can come in between, as it would run on this same thread."""
        now = self.look(places, allowed)
        only = {file for file, seen in allowed.items() if now[file] == seen}
        return *self.search(texts, only, set(), names), len(only)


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
    seen: _Seen | None = None   # what the last search of files that may leave was decided by


@dataclass(frozen=True)
class _Seen:
    """What decides which files may leave, as far as it takes time to find out."""
    places: list[dict]                      # as they were when the files were looked at
    looks: dict[File, Look | None]
    names: dict[str, tuple[str, str] | None]            # each repo on GitHub, by its place's id
    trees: dict[str, Mapping[str, str] | None]          # and what is in it, if it is public


class Projects:
    """Used from the app's event loop. A project that does not exist is a KeyError."""

    def __init__(self, store: Store, data_dir: Path, outside: Outside | None = None) -> None:
        """Without `outside` nobody can say what is public, so no file may leave the PC."""
        self._store = store
        self._data_dir = Path(data_dir)
        self._outside = outside
        self._folder = self._data_dir / "projects"
        self._projects: dict[str, _Project] = {}
        # How often the person took back a file, or with None the whole project. A release takes a while, and what was
        # taken back since it was asked for stays so.
        self._taken_back: Counter[tuple[str, File | None]] = Counter()
        self._closing = False
        self._delete_left_over()

    async def search(self, project_id: str, texts: list[str], scope: dict, progress: Progress,
                     outside: bool = False) -> tuple[list[dict], dict]:
        """The numbered sources for the question, texts[0], and what was searched. The index is brought up to date
        first. Who stops waiting leaves that running. PicksGone when files were picked and none is there any more;
        of those that are gone beside others, `missing` in what was searched is the number. With `outside` only files
        that may leave the PC are searched, and `held_back` is how many more there are."""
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
                held_back = 0
                if outside:
                    sources, whole, count = await self._search_allowed(project_id, project, texts, used, progress)
                    held_back = len(used) - count
                else:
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
            "files": len(used) - held_back,
            "places": [name for place_id, name in names.items() if place_id in searched],
            "problems": _problems(problems, names), "whole": whole and not held_back, "scope": scope,
            **({"missing": missing} if missing else {}), **({"held_back": held_back} if outside else {})}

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

    async def may_leave(self, project_id: str) -> set[File]:
        """The files that may leave the PC, after a refresh. None of a private project."""
        self._places(project_id)
        if not self._is_open(project_id):
            return set()
        project = await self._refreshed(project_id)
        return set(self._allowed(project_id, await self._see(project_id, project, _files(project))))

    def still_leave(self, project_id: str, files: set[File]) -> bool:
        """Whether all of these, which the last search with `outside` found, may still leave the PC as they were then.
        At once: by what the store says now and the last answers of the disk and of GitHub."""
        project = self._projects.get(project_id)
        seen = project and project.seen
        if not files:
            return True
        if not seen:
            return False
        used = {place_id for place_id, _ in files}
        trees = {place_id: self._outside.kept_tree(*name) for place_id, name in seen.names.items()
                 if name and place_id in used}
        looks = {file: seen.looks.get(file) for file in files}
        return files == set(self._allowed(project_id, _Seen(seen.places, looks, seen.names, trees)))

    async def leaving(self, project_id: str) -> dict:
        """What the page shows of that: each place with how many files may leave, and the files that GitHub does not
        have: those that are held back, and those that were released. Each list has its own end, so releasing some or
        taking them back brings up the next. Held files that a release cannot help stand last."""
        project = await self._refreshed(project_id)
        seen = await self._see(project_id, project, _files(project), every_repo=True)
        allowed, released = self._allowed(project_id, seen), {}
        for *file, sha in self._store.released(project_id):
            released.setdefault(tuple(file), set()).add(sha)
        places, held = [], []
        for place in self._unchanged(project_id, seen):
            place_id, tree = place["id"], seen.trees.get(place["id"])
            files = [file for file in seen.looks if file[0] == place_id]
            count = sum(file in allowed for file in files)
            github = "public" if tree is not None else "unknown" if seen.names.get(place_id) else "no"
            places.append({"id": place_id, "name": place["name"], "kind": place["kind"], "github": github,
                           "may_leave": count, "held_back": len(files) - count})
            held += [{"place_id": place_id, "path": file[1], **about} for file in sorted(files)
                     if (about := _why_held(file, place["kind"], seen.looks[file], tree, released))]
        let_go = [row for row in held if row["released"]]
        held = sorted((row for row in held if not row["released"]), key=lambda row: row["sha"] is None)
        return {"places": places, "held": held[:MAX_HELD], "more": max(0, len(held) - MAX_HELD),
                "released": let_go[:MAX_HELD], "more_released": max(0, len(let_go) - MAX_HELD)}

    async def release(self, project_id: str, files: Iterable[dict]) -> list[File]:
        """Lets these files leave the PC with the content the person saw, and no later one: each has the place_id, path
        and sha of its row in leaving(). Gives those it did not release: with other content by now, with a key in
        them, or taken back meanwhile. ValueError for a private project."""
        self._places(project_id)
        if self._store.project(project_id)["privacy"] != "public":
            raise ValueError("the project is private")
        shown = {(file["place_id"], file["path"]): file["sha"] for file in files}
        asked, before = set(shown), self._taken_back.copy()
        project = await self._refreshed(project_id)
        seen = await self._see(project_id, project, asked & _files(project), ask=False)
        # No await from here on, so each place still has the folder that was looked at when this is stored.
        same = {place["id"] for place in self._unchanged(project_id, seen)}
        public = self._store.project(project_id)["privacy"] == "public"
        since = {file for name, file in self._taken_back - before if name == project_id}
        good = {file: look.sha for file, look in seen.looks.items()
                if public and not {file, None} & since and file[0] in same
                and look and not look.stays and look.sha == shown[file]}
        if good:
            others = {row for row in self._store.released(project_id) if row[:2] not in good}
            self._store.set_released(project_id, others | {(*file, sha) for file, sha in good.items()})
        return sorted(asked - set(good))

    def unrelease(self, project_id: str, files: Iterable[File]) -> None:
        """Takes that back, whatever the files hold by now. What is on GitHub may still leave."""
        self._places(project_id)
        asked = {(place_id, path) for place_id, path in files}
        self._taken_back.update((project_id, file) for file in asked)
        released = self._store.released(project_id)
        self._store.set_released(project_id, {row for row in released if row[:2] not in asked})

    def make_private(self, project_id: str) -> dict:
        """The project, which nothing may leave from now on. Its releases stay, but one that still runs is off. So
        this is to be used and not the store, which cannot tell of it."""
        self._places(project_id)
        self._taken_back[project_id, None] += 1
        return self._store.set_project_privacy(project_id, False)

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

    def _is_open(self, project_id: str) -> bool:
        """Whether anything of it may leave at all: it is public, and there is a way out."""
        project = self._store.project(project_id)
        return self._outside is not None and project is not None and project["privacy"] == "public"

    def _unchanged(self, project_id: str, seen: _Seen) -> list[dict]:
        """The places that still are what they were. One can get another folder and keep its id."""
        before = _to_read(seen.places)
        return [place for place in self._places(project_id) if _to_read([place])[0] in before]

    async def _see(self, project_id: str, project: _Project, files: set[File], *, every_repo: bool = False,
                   ask: bool = True, progress: Progress | None = None) -> _Seen:
        """Looks at the files on the project's thread, and then asks GitHub about the repos they are in. Not for a
        private project."""
        places = self._places(project_id)
        looks, names = await project.worker.run(
            partial(project.worker.look_with_names, places, files, progress))

        async def tree(name: tuple[str, str]) -> Mapping[str, str] | None:
            try:
                return await self._outside.repo_tree(project_id, *name)
            except Blocked:             # it became private just now
                return None

        trees = {}
        if ask and self._is_open(project_id):
            used = {place_id for place_id, _ in files}
            wanted = {place_id: name for place_id, name in names.items() if name and (every_repo or place_id in used)}
            trees = dict(zip(wanted, await asyncio.gather(*map(tree, wanted.values()))))
        return _Seen(places, looks, names, trees)

    def _allowed(self, project_id: str, seen: _Seen) -> dict[File, Look]:
        """The files that may leave by what the store says at this moment."""
        if not self._is_open(project_id):
            return {}
        same = {place["id"] for place in self._unchanged(project_id, seen)}
        released = self._store.released(project_id)
        return {(place_id, path): look for (place_id, path), look in seen.looks.items()
                if look and not look.stays and place_id in same
                and (published.on_github(path, look, seen.trees.get(place_id))
                     or (place_id, path, look.sha) in released)}

    async def _search_allowed(self, project_id: str, project: _Project, texts: list[str],
                              used: list[dict], progress: Progress) -> tuple[list[dict], bool, int]:
        """The sources from those of the files that may leave, whether that is all of them, and how many there are."""
        if not self._is_open(project_id):
            return [], False, 0
        seen = await self._see(project_id, project, {(file["place_id"], file["path"]) for file in used},
                               progress=progress)
        names = {place["id"]: place["name"] for place in seen.places}
        allowed = self._allowed(project_id, seen)
        while True:
            found = await project.worker.run(
                partial(project.worker.search_allowed, texts, seen.places, allowed, names))
            before, allowed = allowed, self._allowed(project_id, seen)
            if allowed == before:       # or it was taken back, or the project became private, during the search
                project.seen = seen
                return found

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


def _files(project: _Project) -> set[File]:
    """Those that the last refresh left."""
    return {(file["place_id"], file["path"]) for file in project.found["held"]}


def _why_held(file: File, kind: str, look: Look | None, tree: Mapping[str, str] | None,
              released: dict[File, set[str]]) -> dict | None:
    """Why the file is not public on GitHub, and whether it is released as it is now. None if it is public. `sha` says
    which content that is about, where a release can help."""
    _, path = file
    if look is None or look.stays:
        return {"why": look.stays if look else "changed", "released": False, "sha": None}
    if published.on_github(path, look, tree):
        return None
    now = look.sha in released.get(file, ())
    if tree and path in tree or file in released and not now:
        why = "changed"         # since it was pushed, or released
    else:
        why = "folder" if kind == "folder" else "not_on_github"
    return {"why": why, "released": now, "sha": look.sha}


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
