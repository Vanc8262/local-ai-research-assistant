"""Adds a model to the vault from the page: stores one of the files that model_files.py lists, and offers it in
the chat.

The page never names a path. A file on this PC goes by an id from the last list, and a download by a repo, a
commit and a file that were looked up first. All slow work is on threads of its own, which look every block, or
every 0.2 s while the network is quiet, whether they should stop. What a stopped or failed add has written is
taken away again: the files, then the card, and the pick, which comes last.
"""
from __future__ import annotations

import asyncio
import errno
import glob
import logging
import secrets
import shutil
import struct
import threading
import unicodedata
from collections import Counter
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path, PurePosixPath

from .. import vault
from ..cards import ID_RE, MAX_LABEL, CardError, cards_for, load_cards, write_draft
from ..runlog import RunLog
from .engine import WENT_WRONG, Engine, Refused
from .model_files import (MAX_LICENSE, NO_CHAT, Found, Headers, Places, Shelf, clean, find_files, fits, free_label,
                          hub_problem, is_inside, is_offered, other_files, read_inside, repo_name, shown)
from .models import Catalog
from .server import ModelsNotChanged

SPARE = 5 * 2**30           # bytes left free on the vault's disk
MAX_WHY = 300
CLOSE_S = 5.0               # how long a closing app waits for an add to take its files away
LOOKED = 20                 # how many looked-up repos are remembered

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class _Plan:
    """An add that was accepted."""
    pick: vault.Pick
    file: str
    files: list[tuple[str, int]]        # that file and the side files that come along
    hashes: dict[str, str]              # of a download, where Hugging Face publishes them
    label: str
    card_id: str


@dataclass(eq=False)
class _Job:
    """An add that runs, or how it ended. Its thread writes here, and the event loop reads."""
    label: str
    total: int
    state: str
    done: int = 0
    message: str = ""
    model_id: str | None = None
    counts: Counter = field(default_factory=Counter)        # bytes for each kind of step
    stop: threading.Event = field(default_factory=threading.Event)
    task: asyncio.Task | None = None
    waiting: asyncio.Future | None = None       # for a reply or load to end
    restarting: bool = False                    # too late to cancel
    stored: bool = False                        # the vault has the model, from now or before

    def watch(self, step: str, count: int) -> None:
        if self.stop.is_set():
            raise vault.Stopped
        self.counts[step] += count
        self.state, self.done = step, min(self.counts[step], self.total)

    def end(self, state: str, message: str) -> None:
        self.state, self.message = state, message

    @property
    def over(self) -> bool:
        return self.state in ("done", "failed", "cancelled")


class _Failed(Exception):
    """Why an add ended, as a sentence for the page."""


class _Undo:
    """What an add has written so far, and how to take it away again."""

    def __init__(self, places: Places) -> None:
        self.places = places
        self.name = ""
        self.files: list[Path] = []
        self.unrecorded: list[Path] = []            # what a killed run can have left there
        self.entry = False                          # in the manifest
        self.card: tuple[Path, str] | None = None
        self.pick: tuple[bytes, bytes] | None = None        # vault.toml before and after

    def look(self, name: str, file: str) -> None:
        """Notes a model file, or half of one, that is there but not in the vault's records."""
        path = vault.model_dir(self.places.vault_dir, name) / file
        self.unrecorded = [p for p in (path, path.with_name(path.name + ".part")) if p.exists()]

    def expect(self, name: str, files: list[tuple[str, int]]) -> None:
        """The files that are about to be written. One that is there already is not ours to delete."""
        folder = vault.model_dir(self.places.vault_dir, name)
        self.files = [folder / rel for rel, _ in files if not (folder / rel).exists()]

    def run(self, message: str) -> str:
        """Returns the message, with what is left added to it."""
        left = []

        def step(work: Callable[[], object], otherwise: str) -> None:
            try:
                if work() is False:
                    left.append(otherwise)
            except (OSError, ValueError, KeyError):
                left.append(otherwise)

        if self.pick:
            step(partial(vault.take_back_pick, self.places.picks, *self.pick),
                 f"{self.name} is still in {self.places.picks}. Take it out by hand.")
        if self.card:
            step(self._remove_card, f"Its card is still there: {self.card[0]}. Delete it by hand.")
        if self.entry:
            step(self._remove_entry, f"{self.name} is still in the vault's manifest.json.")
        for path in self.files:
            step(partial(vault.remove_file, path), f"This file is still there: {path}. Delete it by hand.")
        for folder in sorted({path.parent for path in self.files}, key=lambda f: -len(f.parts)):
            with suppress(OSError):     # not empty, so not ours alone
                while folder != self.places.vault_dir:
                    folder.rmdir()
                    folder = folder.parent
        left += [f"This file was there before, and is not in the vault's records: {path}. Delete it by hand if you "
                 "do not need it." for path in self.unrecorded if path.exists() and str(path) not in message]
        return " ".join([message, *left])

    def _remove_card(self) -> bool:
        path, text = self.card
        if path.exists() and path.read_text(encoding="utf-8") != text:
            return False
        vault.remove_file(path)
        return True

    def _remove_entry(self) -> None:
        manifest = vault.read_manifest(self.places.vault_dir)
        if manifest["models"].pop(self.name, None):
            vault.write_manifest(self.places.vault_dir, manifest)
        self.entry = False


class Adder:
    """One add at a time. Everything but the threads' own work is used from the app's event loop."""

    def __init__(self, engine: Engine, places: Places, read_catalog: Callable[[], Catalog], *,
                 transport=None) -> None:
        self.engine = engine
        self.places = places
        self._read_catalog = read_catalog
        self._transport = transport             # in place of the network, for tests
        self._ids: dict[Path, str] = {}         # kept, so a list open in another tab still works
        self._found: dict[str, Found] = {}     # the last list
        self._looked: dict[tuple[str, str], vault.Preview] = {}     # repo and commit
        self._headers = Headers()
        self._job: _Job | None = None
        self._planning = False
        self._closing = False
        self._asking: set[asyncio.Future] = set()       # requests that wait for a thread

    # -- what can be added ---------------------------------------------------------

    async def found(self) -> dict:
        """The model files under models_dir that the chat does not use yet."""
        self._refuse_if_closing()
        memory = await self._card_bytes()
        found = await self._ask(self._find_files)
        self._found = {self._ids.setdefault(file.path, secrets.token_urlsafe(12)): file for file in found}
        root, taken = self._models_root(), self._labels()
        files = [{"id": key, "file": file.path.name, "folder": shown(file.path.parent.relative_to(root)),
                  "bytes": file.bytes, "label": free_label(file.path.name, taken), "license": file.license,
                  "fits": fits(file.bytes, memory), "problem": file.problem} for key, file in self._found.items()]
        return {"models_dir": str(self.places.models_dir),
                "files": sorted(files, key=lambda file: (file["label"].casefold(), file["file"]))}

    async def look(self, text: str) -> dict:
        """The GGUF files of a repo on Hugging Face. Sends its name, and nothing else."""
        self._refuse_if_closing()
        repo = repo_name(text)
        memory = await self._card_bytes()
        preview = await self._ask(partial(self._preview, repo))
        shelf = await self._ask(self._shelf)
        self._looked.pop((repo, preview.revision), None)
        self._looked[repo, preview.revision] = preview
        while len(self._looked) > LOOKED:
            del self._looked[next(iter(self._looked))]
        taken = self._labels()
        files = [{"file": file, "bytes": size, "label": free_label(PurePosixPath(file).name, taken),
                  "fits": fits(size, memory),
                  "problem": hub_problem(preview, repo, file, size) or shelf.problem(repo, file, size)}
                 for file, size in preview.files if is_offered(file)]
        if not files:
            raise Refused("no_gguf", f"{repo} has no GGUF model files. Look for a repo whose name ends in -GGUF.")
        return {"repo": repo, "revision": preview.revision, "license": clean(preview.license), "files": files}

    def _find_files(self) -> list[Found]:
        return find_files(self.places, self.engine.catalog.models.values(), self._shelf(), self._headers)

    def _preview(self, repo: str) -> vault.Preview:
        try:
            return vault.preview_repo(repo, transport=self._transport)
        except (vault.VaultError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise Refused("hub", _reason(exc, repo)) from None

    def _shelf(self) -> Shelf:
        try:
            return Shelf.read(self.places)
        except (OSError, ValueError, KeyError, TypeError) as exc:       # ValueError: also TOML, JSON and VaultError
            raise Refused("vault", f"The vault's records could not be read: {clean(exc, 200)}.") from None

    # -- adding --------------------------------------------------------------------

    async def add_from_pc(self, file_id: str, label: str, why: str, license_: str) -> None:
        await self._start(partial(self._plan_pc, self._found.get(file_id), label, why, license_))

    async def add_from_hub(self, repo: str, revision: str, file: str, label: str, why: str) -> None:
        await self._start(partial(self._plan_hub, repo, revision, file, label, why))

    async def _start(self, make_plan: Callable[[], _Plan]) -> None:
        """Returns once the add is accepted. How it goes on shows in status()."""
        self._refuse_if_closing()
        self._refuse_if_adding()
        self._planning = True
        try:
            plan = await self._ask(make_plan)
        finally:
            self._planning = False
        self._refuse_if_closing()
        job = self._job = _Job(plan.label, sum(size for _, size in plan.files),
                               "copying" if plan.pick.source == "import" else "downloading")
        job.task = asyncio.create_task(self._run(job, plan))

    def cancel(self) -> None:
        """Harmless when nothing is being added."""
        if job := self._active():
            if job.restarting:
                raise Refused("too_late", f"{job.label} is in your vault already, and the model server is starting "
                                          "with it.")
            job.message = "Stopping."
            job.stop.set()
            if job.waiting:
                job.waiting.cancel()

    def dismiss(self) -> None:
        self._refuse_if_adding()
        self._job = None

    def status(self) -> dict | None:
        job = self._job
        return job and {"label": job.label, "state": job.state, "done_bytes": job.done, "total_bytes": job.total,
                        "message": job.message, "model_id": job.model_id,
                        "can_cancel": not (job.over or job.restarting), "stored": job.stored}

    async def close(self) -> None:
        """Ends an add and takes no more. Before the engine and the model server end, which it may be using."""
        self._closing = True
        for asked in self._asking:
            if not asked.done():
                asked.set_exception(_closing())
        if job := self._active():
            job.stop.set()
            if job.waiting:
                job.waiting.cancel()
            if job.restarting:
                job.task.cancel()
            await asyncio.wait({job.task}, timeout=CLOSE_S)

    def _active(self) -> _Job | None:
        return self._job if self._job and not self._job.over else None

    def _refuse_if_closing(self) -> None:
        if self._closing:
            raise _closing()

    def _refuse_if_adding(self) -> None:
        if job := self._active():
            raise Refused("adding", f"{job.label} is still being added. Wait for it, or cancel it.")
        if self._planning:
            raise Refused("adding", "Another model is being added. Wait for it, or cancel it.")

    # -- checks before an add --------------------------------------------------------

    def _plan_pc(self, found: Found | None, label: str, why: str, license_: str) -> _Plan:
        root = self._models_root()
        try:
            if found is None or not is_inside(found.path, root) or found.path.stat().st_size != found.bytes:
                raise FileNotFoundError
        except OSError:
            raise Refused("gone", "That file is not there any more, or has changed. Open the list again.") from None
        _refuse(found.problem)
        folder, include = found.path.parent, [glob.escape(found.path.name)]
        license_ = _typed(license_, "license", MAX_LICENSE, needed=False) or "unknown"
        why = _typed(why, "reason", MAX_WHY)
        try:
            pick = vault.Pick(found.name, why, "import", include=include, path=folder.as_posix(), license=license_)
            files = vault.preview_folder(folder, include)
        except (vault.VaultError, OSError) as exc:
            raise Refused("cannot_add", _reason(exc, found.name)) from None
        for rel, _ in files:
            if not is_inside(folder / rel, root):
                _refuse(f"{clean(rel)}, next to the model, is a link that leads out of {self.places.models_dir}. "
                        "Move it away first.")
        return self._plan(pick, found.path.name, files, {}, label)

    def _plan_hub(self, repo: str, revision: str, file: str, label: str, why: str) -> _Plan:
        preview = self._looked.get((repo, revision))
        sizes = dict(preview.files) if preview else {}
        if file not in sizes or not is_offered(file):
            raise Refused("look_again", "Look the model up again, then choose the file.")
        _refuse(hub_problem(preview, repo, file, sizes[file]))
        pick = vault.Pick(repo, _typed(why, "reason", MAX_WHY), revision=revision, include=[glob.escape(file)])
        files = [(name, size) for name, size in preview.files if name == file or vault.classify(name) != "weight"]
        return self._plan(pick, file, files, preview.hashes, label)

    def _plan(self, pick: vault.Pick, file: str, files: list[tuple[str, int]], hashes: dict[str, str],
              label: str) -> _Plan:
        label = _typed(label, "name", MAX_LABEL)
        shelf = self._shelf()
        _refuse(shelf.problem(pick.name, file, dict(files)[file]))
        try:
            vault.pick_block(pick)      # a folder's name can hold what vault.toml cannot
            cards = load_cards(self.places.cards_dir)
        except CardError as exc:
            card, _, why = str(exc).partition(": ")
            raise Refused("cannot_add", f"The card {clean(card)} has to be fixed or removed before a model can be "
                                        f"added: {clean(why, 300).rstrip('.')}.") from None
        except (vault.VaultError, OSError) as exc:
            raise Refused("cannot_add", _reason(exc, pick.name)) from None
        if known := cards_for(self.places.cards_dir, pick.name):        # of the same file: the shelf has checked
            card_id = known[0][0].stem
            chat = cards[card_id].chat
            label = chat.label if chat else card_id
        else:
            card_id = self._free_id(pick.name)
            if label.casefold() in self._labels():
                raise Refused("taken", f"Another model is called {label} already. Choose another name.")
        if not vault.spelled(pick.name, shelf.models):
            self._refuse_if_full(pick.name, files)
        return _Plan(pick, file, files, hashes, label, card_id)

    def _free_id(self, name: str) -> str:
        """A card id that no file has, so an existing card is never in the way."""
        slug = vault.card_slug(name)[:44]
        if not ID_RE.fullmatch(slug) or vault.windows_problem(slug):
            slug = "model"
        tries = (slug if n == 1 else f"{slug}-{n}" for n in range(1, 1000))
        return next(i for i in tries if not (self.places.cards_dir / f"{i}.toml").exists())

    def _refuse_if_full(self, name: str, files: list[tuple[str, int]]) -> None:
        folder, disk = vault.model_dir(self.places.vault_dir, name), self.places.vault_dir
        while not disk.exists() and disk != disk.parent:
            disk = disk.parent
        try:
            free = shutil.disk_usage(disk).free
            for rel, _ in files:        # left by a run that was killed, and removed before the new one is written
                part = folder / f"{rel}.part"
                free += part.stat().st_size if part.is_file() else 0
        except OSError:
            raise Refused("no_vault", f"The vault's folder, {self.places.vault_dir}, cannot be reached.") from None
        needed = sum(size for _, size in files)
        if needed + SPARE > free:
            raise Refused("disk_full", f"The vault's disk has {_size(free)} free. This model needs {_size(needed)}, "
                                       f"and {_size(SPARE)} should stay free.")

    # -- the add itself ----------------------------------------------------------------

    async def _run(self, job: _Job, plan: _Plan) -> None:
        undo = _Undo(self.places)

        async def take_back(state: str, message: str) -> None:
            ours = undo.entry
            message = await self._on_thread(partial(undo.run, message))
            if ours:
                job.stored = undo.entry
            elif job.stored:
                message += " Its files are still in your vault, as before."
            job.end(state, message)

        try:
            model_id = await self._on_thread(partial(self._store, job, plan, undo))
            if self._closing:           # the next start finds it
                return job.end("done", "")
            job.state, job.message = "starting", ""
            catalog = await self._on_thread(self._read_catalog)
            if model_id not in catalog.models:
                raise _Failed(f"The chat cannot use it: {catalog.missing.get(model_id, 'its card is gone')}.")
            if not await self._wait_until_idle(job):
                if self._closing:
                    return job.end("done", "")
                raise vault.Stopped
        except vault.Stopped:
            return await take_back("cancelled", f"Adding {job.label} was cancelled.")
        except Exception as exc:
            return await take_back("failed", f"{job.label} was not added. {_reason(exc, plan.pick.name)}")
        job.restarting = True
        job.message = "Starting the model server with the new model."
        try:
            await self.engine.change_models(catalog)
        except ModelsNotChanged as exc:
            why = str(exc)
            if exc.code == "server_down":       # its own text names the log that the next start has emptied
                why = (f"Details are in {exc.log}." if exc.log else
                       "Its log could not be kept, so the reason is not known.")
            then = ("Your other models still work. Start the app again to use the new one." if exc.works else
                    "Start the app again.")
            return job.end("failed", f"{job.label} is in your vault, but the model server did not start with it. "
                                     f"{why} {then}")
        except Exception as exc:        # or the add would never end
            _log(exc)
            return job.end("failed", f"{job.label} is in your vault. {WENT_WRONG} Start it again.")
        job.model_id = model_id
        job.end("done", f"{job.label} is ready to choose.")

    async def _wait_until_idle(self, job: _Job) -> bool:
        """Whether the restart may go on: False when the add was cancelled, or the app closes."""
        while self.engine.busy and not job.stop.is_set():
            job.message = "Waiting for the answer or the loading model to finish."
            job.waiting = asyncio.ensure_future(self.engine.idle())
            await asyncio.wait({job.waiting})
            job.waiting = None
        return not job.stop.is_set()

    def _store(self, job: _Job, plan: _Plan, undo: _Undo) -> str:
        """The files, the card, then the pick. Returns the card's id. On the add's own thread."""
        places, pick, watch = self.places, plan.pick, job.watch

        def hash_of(rel: str) -> str:
            return vault.sha256_of(Path(pick.path) / rel, watch) if pick.path else plan.hashes.get(rel, "")

        try:
            pick, stored = vault.settle_pick(places.vault_dir, pick, plan.files, hash_of)
        except vault.VaultError:
            raise _Failed(other_files(pick.name)) from None
        job.stored, undo.name = stored, pick.name
        if not stored:
            undo.look(pick.name, plan.file)
            self._refuse_other_content(pick.name, plan.files, hash_of, watch)
            undo.expect(pick.name, plan.files)
            job.counts.clear()
            self._store_files(pick, plan.files, watch)
            job.stored = undo.entry = True
            vault.record_why(places.vault_dir, pick)
        files = vault.read_manifest(places.vault_dir)["models"][pick.name]["files"]
        file = vault.spelled(plan.file, files)
        # Only now can a download be opened: its name and its repo said nothing against it.
        _, problem = read_inside(vault.model_dir(places.vault_dir, pick.name) / file)
        if problem != "":
            raise _Failed(problem or NO_CHAT)
        watch(job.state, 0)
        drafted = write_draft(places.cards_dir, places.vault_dir, pick.name, file=file, card_id=plan.card_id,
                              label=plan.label)
        if drafted.text:
            undo.card = (drafted.path, drafted.text)
        if not drafted.served:
            raise _Failed(clean(drafted.message, 400))
        watch(job.state, 0)
        undo.pick = vault.append_pick(places.picks, pick)
        return drafted.path.stem

    def _store_files(self, pick: vault.Pick, files: list[tuple[str, int]], watch: vault.Watch) -> None:
        run_log = RunLog(self.places.runs_dir, task=f"vault add into {self.places.vault_dir}")
        if pick.source == "import":
            result = vault.import_local(self.places.vault_dir, pick.path, pick.name, run_log, license_=pick.license,
                                        files=[rel for rel, _ in files], watch=watch)
        else:
            result = vault.add(self.places.vault_dir, pick.name, run_log, revision=pick.revision,
                               include=pick.include, transport=self._transport, watch=watch, overwrite=False)
        if taken := next((check.path for check in result.files if check.outcome == "in_the_way"), None):
            raise _Failed(self._in_the_way(pick.name, taken))
        if not result.ok:
            raise _Failed(_why_not_stored(result))

    def _in_the_way(self, name: str, rel: str) -> str:
        return (f"{vault.model_dir(self.places.vault_dir, name) / rel} is there already with other content, and the "
                "vault did not put it there. Move it away first.")

    def _refuse_other_content(self, name: str, files: list[tuple[str, int]], hash_of: Callable[[str], str],
                              watch: vault.Watch) -> None:
        """A file the manifest does not know may be Van's own. The same content is what a killed run left. Without
        a hash only the size is compared here, and the content after the download."""
        folder = vault.model_dir(self.places.vault_dir, name)
        for rel, size in files:
            path = folder / rel
            if not path.exists():
                continue
            same = path.is_file() and path.stat().st_size == size
            if same and (wanted := hash_of(rel)):
                same = vault.sha256_of(path, watch) == wanted
            if not same:
                raise _Failed(self._in_the_way(name, rel))

    # -- small things ------------------------------------------------------------------

    def _models_root(self) -> Path:
        return self.places.models_dir.resolve()

    def _labels(self) -> set[str]:
        return {label.casefold() for label in self.engine.catalog.labels.values()}

    async def _card_bytes(self) -> int | None:
        """The graphics card's memory."""
        gpu = await self.engine.read_gpu()
        return gpu and gpu["total_mb"] * 2**20

    async def _ask(self, work: Callable):
        """For a request: it is answered at once when the app closes, whatever the thread still waits for."""
        asked = self._on_thread(work)
        self._asking.add(asked)
        try:
            return await asked
        finally:
            self._asking.discard(asked)

    def _on_thread(self, work: Callable) -> asyncio.Future:
        """On a daemon thread, so that one stuck on a disk or the network cannot keep the app from ending."""
        loop = asyncio.get_running_loop()
        future = loop.create_future()

        def settle(result: object, problem: BaseException | None) -> None:
            if future.done():
                return
            if problem is None:
                future.set_result(result)
            else:
                future.set_exception(problem)

        def run() -> None:
            result, problem = None, None
            try:
                result = work()
            except BaseException as exc:
                problem = exc
            with suppress(RuntimeError):        # the app has ended meanwhile
                loop.call_soon_threadsafe(settle, result, problem)

        threading.Thread(target=run, daemon=True).start()
        return future


def _size(count: int) -> str:
    """As the page shows sizes: 1 GB is 1024^3 bytes."""
    if count < 2**20:
        return "under 1 MB"
    return f"{count / 2**30:.1f} GB" if count >= 2**30 else f"{count / 2**20:.0f} MB"


def _typed(text: str, what: str, limit: int, needed: bool = True) -> str:
    """What was typed in the dialog, on one line. It goes into vault.toml, a card or the manifest."""
    if any(unicodedata.category(c) in ("Cc", "Cf", "Cs", "Co", "Zl", "Zp") for c in text):
        raise Refused("bad_text", f"The {what} has a line break or an invisible character in it. Type it again.")
    text = " ".join(text.split())
    if needed and not text:
        raise Refused("bad_text", f"Write a {what} first.")
    if len(text) > limit:
        raise Refused("bad_text", f"The {what} is too long. Use at most {limit} characters.")
    return text


def _refuse(problem: str) -> None:
    if problem:
        raise Refused("cannot_add", problem)


def _closing() -> Refused:
    return Refused("closing", "The app is closing.")


def _why_not_stored(result: vault.AddResult) -> str:
    bad = next((check for check in result.files
                if check.outcome not in ("downloaded", "present", "imported", "skipped", "not_allowed")), None)
    if bad is None:
        return "There was no model file to store."
    file = clean(bad.path)
    if bad.outcome in ("hash_mismatch", "size_mismatch"):
        return f"{file} did not arrive as Hugging Face describes it, so it was thrown away. Try again."
    if bad.outcome == "error":
        return "The connection to Hugging Face broke off. Try again."
    if bad.outcome.startswith("http_"):
        return f"Hugging Face did not give {file} (HTTP {bad.outcome.removeprefix('http_')})."
    return f"The vault refused {file}: {clean(bad.detail, 200)}."


def _reason(exc: Exception, name: str) -> str:
    """An error as a sentence for the page."""
    if isinstance(exc, _Failed):
        return str(exc)
    if isinstance(exc, vault.HubError):
        if exc.status in (401, 403, 404):       # it answers 401 for a name it does not know, too
            return (f"Hugging Face does not show {name}. Check the name. If its page asks you to accept terms, do "
                    "that, set HF_TOKEN and start the app again.")
        if exc.status:
            return f"Hugging Face has a problem now (HTTP {exc.status}). Try again later."
        return "Hugging Face could not be reached. Check the internet connection."
    if isinstance(exc, (vault.VaultError, CardError)):
        return clean(exc, 300).rstrip(".") + "."
    if isinstance(exc, OSError):
        if exc.errno == errno.ENOSPC:
            return "The disk is full."
        where = f" ({clean(exc.filename, 200)})" if exc.filename else ""
        return f"A file could not be read or written{where}: {clean(exc.strerror or 'no reason given')}."
    if isinstance(exc, (struct.error, ValueError, KeyError, TypeError, AttributeError)):
        _log(exc)
        return "The answer or the file could not be read."
    _log(exc)
    return WENT_WRONG


def _log(exc: Exception) -> None:
    log.error("%s while adding a model", type(exc).__name__)       # not its text: it can quote what was typed
