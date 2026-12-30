"""Adds a model to the vault from the page: finds or looks up its files, stores one, and offers it in the chat.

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
import os
import re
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
from urllib.parse import urlsplit

from .. import vault
from ..cards import (ID_RE, MAX_LABEL, QUANT_RE, VAULT_RE, CardError, cards_for, is_gguf_name, is_side_model,
                     load_cards, suggest_label, write_draft)
from ..runlog import RunLog
from .engine import WENT_WRONG, Engine, Refused
from .models import Catalog
from .server import ServerError

SPARE = 5 * 10**9           # bytes left free on the vault's disk
MAX_WHY, MAX_LICENSE = 300, 100
CLOSE_S = 5.0               # how long a closing app waits for an add to take its files away
LOOKED = 20                 # how many looked-up repos are remembered
SPLIT_RE = re.compile(r"-(\d{5})-of-\d{5}\.gguf$", re.IGNORECASE)
WINDOWS_NAMES = re.compile(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", re.IGNORECASE)      # devices, not files
# What a GGUF or a repo says it is when it does not write text.
NO_CHAT_KINDS = {"bert", "nomic-bert", "nomic-bert-moe", "jina-bert-v2", "jina-bert-v3", "modern-bert", "neo-bert",
                 "eurobert", "gemma-embedding", "t5encoder", "wavtokenizer-dec"}
NO_CHAT_TASKS = {"feature-extraction", "sentence-similarity", "text-ranking", "text-classification",
                 "automatic-speech-recognition", "text-to-speech", "text-to-image", "image-to-image",
                 "text-to-video"}
NO_CHAT = "It is not a chat model: it compares, scores or converts, and does not answer."
SPLIT = "It is split into parts, and the chat takes models in one file."
DAMAGED = "It is damaged, or not a whole GGUF file."
BAD_NAME = "Its file name has a character that cannot be used. Letters, digits, dots, dashes and spaces work."
BAD_REPO = "Type a model name such as publisher/model, or paste its huggingface.co address."

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Places:
    vault_dir: Path
    picks: Path             # vault.toml
    cards_dir: Path
    models_dir: Path        # searched for files that are on this PC already
    runs_dir: Path          # for the vault's own log


@dataclass(frozen=True)
class _Found:
    """A GGUF under models_dir."""
    path: Path
    name: str               # what the vault would file it under
    bytes: int
    license: str
    problem: str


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
        self.entry = False                          # in the manifest
        self.card: tuple[Path, str] | None = None
        self.pick: tuple[bytes, bytes] | None = None        # vault.toml before and after

    def expect(self, name: str, files: list[tuple[str, int]]) -> None:
        """The files that are about to be written. One that is there already is not ours to delete."""
        folder = vault.model_dir(self.places.vault_dir, name)
        self.name = name
        self.files = [folder / rel for rel, _ in files if not (folder / rel).exists()]

    def run(self) -> str:
        """Returns what is left, as text to add to a message."""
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
        return "".join(f" {sentence}" for sentence in left)

    def _remove_card(self) -> bool:
        path, text = self.card
        if path.exists() and path.read_text(encoding="utf-8") != text:
            return False
        path.unlink(missing_ok=True)
        return True

    def _remove_entry(self) -> None:
        manifest = vault.read_manifest(self.places.vault_dir)
        if manifest["models"].pop(self.name, None):
            vault.write_manifest(self.places.vault_dir, manifest)


class Adder:
    """One add at a time. Everything but the threads' own work is used from the app's event loop."""

    def __init__(self, engine: Engine, places: Places, read_catalog: Callable[[], Catalog], *,
                 transport=None) -> None:
        self.engine = engine
        self.places = places
        self._read_catalog = read_catalog
        self._transport = transport             # in place of the network, for tests
        self._ids: dict[Path, str] = {}         # kept, so a list open in another tab still works
        self._found: dict[str, _Found] = {}     # the last list
        self._looked: dict[tuple[str, str], vault.Preview] = {}     # repo and commit
        self._insides: dict[tuple[Path, int, int], tuple[str, str]] = {}    # reading a header takes a while
        self._job: _Job | None = None
        self._planning = False
        self._closing = False
        self._asking: set[asyncio.Future] = set()       # requests that wait for a thread

    # -- what can be added ---------------------------------------------------------

    async def found(self) -> dict:
        """The model files under models_dir that the chat does not use yet."""
        self._refuse_if_closing()
        memory = await self._card_bytes()
        found = await self._ask(self._find)
        self._found = {self._ids.setdefault(file.path, secrets.token_urlsafe(12)): file for file in found}
        root, taken = self._models_root(), self._labels()
        files = [{"id": key, "file": file.path.name, "folder": _shown(file.path.parent.relative_to(root)),
                  "bytes": file.bytes, "label": _free_label(file.path.name, taken), "license": file.license,
                  "fits": _fits(file.bytes, memory), "problem": file.problem} for key, file in self._found.items()]
        return {"models_dir": str(self.places.models_dir),
                "files": sorted(files, key=lambda file: (file["label"].casefold(), file["file"]))}

    async def look(self, text: str) -> dict:
        """The GGUF files of a repo on Hugging Face. Sends its name, and nothing else."""
        self._refuse_if_closing()
        repo = _repo_name(text)
        memory = await self._card_bytes()
        preview = await self._ask(partial(self._preview, repo))
        shelf = await self._ask(self._shelf)
        self._looked.pop((repo, preview.revision), None)
        self._looked[repo, preview.revision] = preview
        while len(self._looked) > LOOKED:
            del self._looked[next(iter(self._looked))]
        taken = self._labels()
        files = [{"file": file, "bytes": size, "label": _free_label(PurePosixPath(file).name, taken),
                  "fits": _fits(size, memory), "problem": _hub_problem(preview, repo, file, size, shelf)}
                 for file, size in preview.files if _is_offered(file)]
        if not files:
            raise Refused("no_gguf", f"{repo} has no GGUF model files. Look for a repo whose name ends in -GGUF.")
        return {"repo": repo, "revision": preview.revision, "license": _clean(preview.license), "files": files}

    def _find(self) -> list[_Found]:
        root, vault_root, shelf = self._models_root(), self.places.vault_dir.resolve(), self._shelf()
        used = {_like(path) for model in self.engine.catalog.models.values()
                for path in (model.path, model.draft) if path and path.is_file()}
        found = []
        for folder, _, names in os.walk(root):
            for name in filter(_is_offered, names):
                path = Path(folder) / name
                with suppress(OSError):         # it went away, or may not be read
                    if not _is_inside(path, root) or _is_inside(path, vault_root) or _like(path) in used:
                        continue
                    license_, problem = self._inside(path)
                    if problem is None:         # a vision part under another name
                        continue
                    size, target = path.stat().st_size, _local_name(path.relative_to(root))
                    problem = _name_problem(name, target) or problem or shelf.problem(target, name, size)
                    found.append(_Found(path, target, size, license_, problem))
        return found

    def _inside(self, path: Path) -> tuple[str, str | None]:
        """The license a GGUF states and why it cannot be used, or None when it is only a part."""
        about = path.stat()
        key = (path, about.st_size, about.st_mtime_ns)
        if key not in self._insides:
            self._insides[key] = _read_inside(path)
        return self._insides[key]

    def _preview(self, repo: str) -> vault.Preview:
        try:
            return vault.preview_repo(repo, transport=self._transport)
        except (vault.VaultError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise Refused("hub", _reason(exc, repo)) from None

    def _shelf(self) -> _Shelf:
        try:
            return _Shelf.read(self.places)
        except (OSError, ValueError, KeyError, TypeError) as exc:       # ValueError: also TOML, JSON and VaultError
            raise Refused("vault", f"The vault's records could not be read: {_clean(exc, 200)}.") from None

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
                        "message": job.message, "model_id": job.model_id}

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

    def _plan_pc(self, found: _Found | None, label: str, why: str, license_: str) -> _Plan:
        root = self._models_root()
        try:
            if found is None or not _is_inside(found.path, root) or found.path.stat().st_size != found.bytes:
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
            if not _is_inside(folder / rel, root):
                _refuse(f"{_clean(rel)}, next to the model, is a link that leads out of {self.places.models_dir}. "
                        "Move it away first.")
        return self._plan(pick, found.path.name, files, {}, label)

    def _plan_hub(self, repo: str, revision: str, file: str, label: str, why: str) -> _Plan:
        preview = self._looked.get((repo, revision))
        sizes = dict(preview.files) if preview else {}
        if file not in sizes or not _is_offered(file):
            raise Refused("look_again", "Look the model up again, then choose the file.")
        _refuse(_hub_problem(preview, repo, file, sizes[file], self._shelf()))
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
        except (vault.VaultError, CardError, OSError) as exc:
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
        if not ID_RE.fullmatch(slug) or WINDOWS_NAMES.fullmatch(slug):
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
            raise Refused("disk_full", f"The vault's disk has {free / 1e9:.1f} GB free. This model needs "
                                       f"{needed / 1e9:.1f} GB, and {SPARE / 1e9:.0f} GB should stay free.")

    # -- the add itself ----------------------------------------------------------------

    async def _run(self, job: _Job, plan: _Plan) -> None:
        undo = _Undo(self.places)

        async def take_back(state: str, message: str) -> None:
            job.end(state, message + await self._on_thread(undo.run))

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
            return await take_back("cancelled", "Nothing was added.")
        except Exception as exc:
            return await take_back("failed", _reason(exc, plan.pick.name))
        job.restarting = True
        job.message = "Starting the model server with the new model."
        try:
            await self.engine.change_models(catalog)
        except Exception as exc:
            if not isinstance(exc, ServerError):
                _log(exc)
            return job.end("failed", f"{job.label} is in your vault, but the model server did not start with it. "
                                     f"Details are in llama-swap.log. {await self._what_works()}")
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

    async def _what_works(self) -> str:
        try:
            await self.engine.server.loaded()
        except ServerError:
            return "Start the app again."
        return "Your other models still work. Start the app again to use the new one."

    def _store(self, job: _Job, plan: _Plan, undo: _Undo) -> str:
        """The files, the card, then the pick. Returns the card's id. On the add's own thread."""
        places, pick, watch = self.places, plan.pick, job.watch

        def hash_of(rel: str) -> str:
            return vault.sha256_of(Path(pick.path) / rel, watch) if pick.path else plan.hashes.get(rel, "")

        vault.check_not_picked(places.picks, pick.name)
        try:
            pick, stored = vault.settle_pick(places.vault_dir, pick, plan.files, hash_of)
        except vault.VaultError:
            raise _Failed(_other_files(pick.name)) from None
        if not stored:
            self._refuse_other_content(pick.name, plan.files, hash_of, watch)
            undo.expect(pick.name, plan.files)
            job.counts.clear()
            self._store_files(pick, watch)
            undo.entry = True
            vault.record_why(places.vault_dir, pick)
        undo.name = pick.name
        files = vault.read_manifest(places.vault_dir)["models"][pick.name]["files"]
        file = vault.spelled(plan.file, files)
        # Only now can a download be opened: its name and its repo said nothing against it.
        _, problem = _read_inside(vault.model_dir(places.vault_dir, pick.name) / file)
        if problem != "":
            raise _Failed(problem or NO_CHAT)
        watch(job.state, 0)
        drafted = write_draft(places.cards_dir, places.vault_dir, pick.name, file=file, card_id=plan.card_id,
                              label=plan.label)
        if drafted.text:
            undo.card = (drafted.path, drafted.text)
        if not drafted.served:
            raise _Failed(_clean(drafted.message, 400))
        watch(job.state, 0)
        undo.pick = vault.append_pick(places.picks, pick)
        return drafted.path.stem

    def _store_files(self, pick: vault.Pick, watch: vault.Watch) -> None:
        run_log = RunLog(self.places.runs_dir, task=f"vault add into {self.places.vault_dir}")
        if pick.source == "import":
            result = vault.import_local(self.places.vault_dir, pick.path, pick.name, run_log, license_=pick.license,
                                        include=pick.include, watch=watch)
        else:
            result = vault.add(self.places.vault_dir, pick.name, run_log, revision=pick.revision,
                               include=pick.include, transport=self._transport, watch=watch)
        if not result.ok:
            raise _Failed(_why_not_stored(result))

    def _refuse_other_content(self, name: str, files: list[tuple[str, int]], hash_of: Callable[[str], str],
                              watch: vault.Watch) -> None:
        """A file the manifest does not know may be Van's own. The same content is what a killed run left."""
        folder = vault.model_dir(self.places.vault_dir, name)
        for rel, size in files:
            path = folder / rel
            if not path.exists():
                continue
            same = path.is_file() and path.stat().st_size == size
            if same and (wanted := hash_of(rel)):
                same = vault.sha256_of(path, watch) == wanted
            if not same:
                raise _Failed(f"{path} is there already with other content, and the vault did not put it there. "
                              "Move it away first.")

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


@dataclass(frozen=True)
class _Shelf:
    """What the vault, vault.toml and the cards hold at one moment."""
    models: dict
    picked: set[str]
    places: Places

    @classmethod
    def read(cls, places: Places) -> _Shelf:
        return cls(vault.read_manifest(places.vault_dir)["models"],
                   {pick.name.casefold() for pick in vault.load_picks(places.picks)}, places)

    def problem(self, name: str, file: str, size: int) -> str:
        """Why this file cannot be added under this name, or "". The vault keeps one entry per repo."""
        cards = cards_for(self.places.cards_dir, name)
        other = next(((path, named) for path, named in cards if named.casefold() != file.casefold()), None)
        if key := vault.spelled(name, self.models):
            files = self.models[key]["files"]
            record = files.get(vault.spelled(file, files))
            if record is None or record["bytes"] != size:
                return _other_files(key)
            if cards and not other:
                return "It is in your vault already."
        if other:
            return (f"The card {other[0].name} in {self.places.cards_dir} already describes {name} with another "
                    f"file, {_clean(other[1]) or 'none'}. The vault keeps one file per model.")
        if name.casefold() in self.picked:
            return f"{name} is in {self.places.picks.name} already. Run: python -m assistant vault sync"
        return ""


def _other_files(name: str) -> str:
    return f"The vault already holds another version of {name}, and keeps one per model."


def _read_inside(path: Path) -> tuple[str, str | None]:
    """The license a GGUF states and why it is no chat model. None: it is only a part of one. The file is
    untrusted, so nothing in it is taken as it is."""
    try:
        meta = vault.gguf_metadata(path, ("general.architecture", "general.license", "tokenizer.chat_template",
                                          "split.count", "*.pooling_type"))
    except (vault.VaultError, OSError, struct.error):
        return "", DAMAGED
    kind, template = meta.get("general.architecture"), meta.get("tokenizer.chat_template", "")
    stated = meta.get("general.license")
    license_ = _clean(stated, MAX_LICENSE) if isinstance(stated, str) else ""
    if not isinstance(kind, str) or not isinstance(template, str):
        return license_, DAMAGED
    if kind == "clip":
        return license_, None
    if _number(meta.get("split.count")) > 1:
        return license_, SPLIT
    if kind in NO_CHAT_KINDS or any(key.endswith(".pooling_type") and _number(value) for key, value in meta.items()):
        return license_, NO_CHAT
    if vault.template_flags(template):
        return license_, "Its chat template reaches for Python internals, which can run code. The vault refuses it."
    return license_, ""


def _number(raw: object) -> int:
    return int.from_bytes(raw, "little") if isinstance(raw, bytes) else 0


def _is_offered(file: str) -> bool:
    """A GGUF that is a model: no vision part or draft head, and of a split one only the first part."""
    name = PurePosixPath(file).name
    part = SPLIT_RE.search(name)
    return (name.lower().endswith(".gguf") and not is_side_model(name) and "mmproj" not in name.lower()
            and not name.lower().startswith("mtp-") and (part is None or int(part[1]) == 1))


def _name_problem(file: str, vault_name: str) -> str:
    if SPLIT_RE.search(file):
        return SPLIT
    # A card takes no other name, and Windows reads some characters as a folder, a stream or a pattern.
    if not is_gguf_name(file) or set(file) & set('<>:|?*') or not vault_name:
        return BAD_NAME if file.endswith(".gguf") else "Its name has to end in .gguf, in small letters."
    return ""


def _hub_problem(preview: vault.Preview, repo: str, file: str, size: int, shelf: _Shelf) -> str:
    if "/" in file and not SPLIT_RE.search(file):
        return "It is in a subfolder of the repo, and the chat takes only files at the top."
    if problem := _name_problem(PurePosixPath(file).name, repo):
        return problem
    if preview.task in NO_CHAT_TASKS:
        return NO_CHAT
    if file not in preview.hashes or not size:
        return "Hugging Face gives no checksum or size for it, so it could not be checked."
    return shelf.problem(repo, file, size)


def _repo_name(text: str) -> str:
    """publisher/repo from what was typed: that name, or an address on huggingface.co."""
    text = text.strip()
    if re.match(r"(https?://)?(www\.)?huggingface\.co/", text, re.IGNORECASE):
        try:
            path = urlsplit(text if "://" in text else f"https://{text}").path
        except ValueError:
            path = ""
        text = "/".join(path.strip("/").split("/")[:2])
        if text.split("/")[0] in ("datasets", "spaces", "collections", "docs", "papers"):
            raise Refused("bad_repo", "That address is not a model's. " + BAD_REPO)
    if not _is_vault_name(text):
        raise Refused("bad_repo", BAD_REPO)
    return text


def _is_vault_name(name: str) -> bool:
    """Narrower than VAULT_RE: each part must also be a folder name that means itself on Windows."""
    return bool(VAULT_RE.fullmatch(name)) and all(
        len(part) <= 96 and part.strip(".") == part and not WINDOWS_NAMES.fullmatch(part) for part in name.split("/"))


def _local_name(rel: Path) -> str:
    """What the vault files a found GGUF under: its <publisher>/<repo> folders, or "local/" and its own name."""
    if len(rel.parts) == 3 and _is_vault_name("/".join(rel.parts[:2])):
        return "/".join(rel.parts[:2])
    name = "local/" + re.sub(r"[^A-Za-z0-9._-]+", "-", rel.stem)[:96].strip(".-")
    return name if _is_vault_name(name) else ""


def _is_inside(path: Path, root: Path) -> bool:
    return path.resolve().is_relative_to(root)


def _like(path: Path) -> tuple[str, int]:
    """A copy of a file has the same. Comparing content would read 10 GB for each."""
    return path.name.casefold(), path.stat().st_size


def _shown(folder: Path) -> str:
    return "" if folder == Path(".") else _clean(folder.as_posix(), 300)


def _free_label(file: str, taken: set[str]) -> str:
    label = suggest_label(file)
    quant = QUANT_RE.search(file[:-len(".gguf")])
    return f"{label[:MAX_LABEL - 12]} {quant[1]}"[:MAX_LABEL] if label.casefold() in taken and quant else label


def _fits(size: int, memory: int | None) -> bool | None:
    return None if memory is None else size <= memory


def _clean(text: object, limit: int = 100) -> str:
    return vault.printable(" ".join(str(text).split()))[:limit].strip()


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
    file = _clean(bad.path)
    if bad.outcome in ("hash_mismatch", "size_mismatch"):
        return f"{file} did not arrive as Hugging Face describes it, so it was thrown away. Try again."
    if bad.outcome == "error":
        return "The connection to Hugging Face broke off. Try again."
    if bad.outcome.startswith("http_"):
        return f"Hugging Face did not give {file} (HTTP {bad.outcome.removeprefix('http_')})."
    return f"The vault refused {file}: {_clean(bad.detail, 200)}."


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
        return _clean(exc, 300).rstrip(".") + "."
    if isinstance(exc, OSError):
        if exc.errno == errno.ENOSPC:
            return "The disk is full."
        where = f" ({_clean(exc.filename, 200)})" if exc.filename else ""
        return f"A file could not be read or written{where}: {_clean(exc.strerror or 'no reason given')}."
    if isinstance(exc, (struct.error, ValueError, KeyError, TypeError, AttributeError)):
        _log(exc)
        return "The answer or the file could not be read."
    _log(exc)
    return WENT_WRONG


def _log(exc: Exception) -> None:
    log.error("%s while adding a model", type(exc).__name__)       # not its text: it can quote what was typed
