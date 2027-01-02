"""Runs one model load, one reply or one job at a time, as tasks of the server. A job is a draft of notes or a recap.

A page only watches: it can leave, come back or be two tabs, and the reply goes on. Everything is used from
the app's event loop. What must not interleave (check, store, start) therefore has no await in it.

In a public chat a model reads only what may leave the PC, also one that runs here: its answer can be sent out later as
part of the chat. What is sent goes through outside.py, which looks at all of it again.
"""
from __future__ import annotations

import asyncio
import logging
import math
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Coroutine
from contextlib import aclosing, contextmanager
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Literal

from ..client import AsyncChatClient, ChatResult, Delta
from ..config import ChatSettings, Tier
from ..gateway import stream
from ..sysmon import gpu_snapshot
from .grounding import (
    NOT_FOUND,
    NOTES_PLACE,
    PASSAGE_CHARS,
    cloud_prompt,
    label,
    notes_source,
    question_with_sources,
    sent_chars,
    system_prompt,
    without_numbers,
)
from .models import Catalog, ChatModel
from .outside import CLOUD_MODELS, Blocked, CloudModel, Outside, Part
from .projects import Ended, PicksGone, Projects
from .secrets_scan import holds_key
from .server import LOAD_S, ModelServer, ServerError
from .store import FINISHED, RUNNING, Store

PROMPT = Path(__file__).with_name("prompt.md")
REPLY_TOKENS = 4096
THINK_TOKENS = 8192         # with Think, whose reasoning counts too
CLOUD_TOKENS, CLOUD_THINK_TOKENS = 8192, 32_768     # Google's models also think without Think, and it counts
SCAN_CHARS = 50_000         # a longer question is searched for keys on a thread: see scan()
CHARS_PER_TOKEN = 3         # low on purpose: better refused early than cut by the server
SENT_CHARS_PER_TOKEN = 5    # high on purpose: what an earlier question's passages took at the least
GROUP_S = 0.05              # text that arrives within this time is saved and shown together
GPU_S = 5.0                 # how long a reading of the graphics card is shown
GPU_WAIT_S = 1.0            # how long status() waits for a new one
SERVER_WAIT_S = 2.0         # how long status() waits for the model server
AFTER_ANY_EVENT = 10**9     # more events than a reply can have
WENT_WRONG = "Something went wrong in the app."
NOT_SEARCHED = "The project's files could not be searched."
PICKS_GONE = "The chosen files are no longer in this project."
REFUSALS = {
    "answering": '{label} is still answering in "{title}". Wait for it, or stop it.',
    "working": "{label} is still writing {what}. Wait for it, or stop it.",
    "loading": "{label} is still loading.",
    "too_long": "This chat is too long for {label}. Start a new chat, or edit an earlier message.",
    "moved_on": "This chat has moved on in another window. It is up to date now, and your text is still in the box.",
    "needs_retry": "Retry the last answer first.",
    "empty": "Write a message first.",
    "unknown_model": "That model is not installed.",
    "closing": "The app is closing.",
    "cloud_private": "{label} can only be used in a public chat of a public project.",
    "cloud_held_back": "This chat holds messages that stay on this PC. Start a new public chat to ask {label}.",
    "cloud_no_key": "Set GEMINI_API_KEY on the desktop, then start the chat again, to use {label}.",
    "cloud_key_found": "This looks like it holds a key or a password, so it was not sent. Take it out and ask again.",
    "local_only": "Pick a model on your PC for this.",
    "restarting": "The model server is starting again with the new model. Try again in a few seconds.",
}
# What the answer says when outside.py sent nothing, by its code.
BLOCKED = {
    "private_project": REFUSALS["cloud_private"],
    "private_chat": REFUSALS["cloud_private"],
    "held_back": REFUSALS["cloud_held_back"],
    "changed": "Something was taken back meanwhile, so nothing was sent. Ask again.",
    "no_key": REFUSALS["cloud_no_key"],
    "key_found": "Something in this chat, in the project's own text or in its notes looks like a key or a password, so "
                 "nothing was sent to {label}.",
}

JOBS = {"draft": "notes", "recap": "a recap"}       # what each kind of job writes
Ask = Callable[[list[dict], int, dict | None], Awaitable[str]]      # messages, max_tokens, and a schema for the answer

log = logging.getLogger(__name__)


class Refused(RuntimeError):
    """The request cannot be taken now, and nothing was stored. `message` is for the page only: it can hold
    a chat's title, which is the start of a prompt, so the exception's own text is just the code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.message = message


@dataclass(eq=False)
class _Reply:
    """A reply that runs. Readers keep this object, so they get the last events after it has ended too."""
    id: str
    chat_id: str
    model: ChatModel | CloudModel
    think: bool
    project: dict | None = None     # the one whose files and notes it answers from
    project_id: str | None = None   # the one its chat was in when it began
    public: bool = False            # whether the chat was public then
    mark: str = "local"             # "cloud" while all that it is made from may leave the PC
    scope: dict | None = None       # which of them
    path: list[str] = field(default_factory=list)           # the ids of the messages that it answers
    notes: list[dict] = field(default_factory=list)         # the lines that it was given
    sources: list[dict] = field(default_factory=list)
    searched: dict | None = None    # once the search has ended
    result: ChatResult = field(default_factory=ChatResult)
    started: float = field(default_factory=time.perf_counter)
    task: asyncio.Task | None = None
    loading_since: float | None = None      # while its model loads
    load_s: float | None = None
    read_s: float | None = None
    events: list[dict] = field(default_factory=list)        # as stored: number n is at n - 1
    end: dict | None = None                 # the last event, which is not stored
    over: bool = False
    group: tuple[str, str] = ("", "")       # kind and text not yet saved
    timer: asyncio.TimerHandle | None = None        # saves the group
    changed: asyncio.Event = field(default_factory=asyncio.Event)

    def wake_readers(self) -> None:
        # A new event each time: a reader that takes `changed` before it waits cannot miss a change.
        changed, self.changed = self.changed, asyncio.Event()
        changed.set()


@dataclass(eq=False)
class _Load:
    """A load that was asked for by itself."""
    model: ChatModel
    started: float = field(default_factory=time.perf_counter)
    task: asyncio.Task | None = None
    error: Exception | None = None


@dataclass(eq=False)
class _Job:
    """A draft or a recap that runs."""
    kind: str
    project_id: str
    chat_id: str | None
    model: ChatModel
    task: asyncio.Task | None = None
    loading_since: float | None = None      # while its model loads


class Engine:
    def __init__(self, store: Store, server: ModelServer, catalog: Catalog, chat: ChatSettings,
                 projects: Projects | None = None, outside: Outside | None = None) -> None:
        self.store = store
        self.server = server
        self.catalog = catalog
        self.chat = chat
        self.projects = projects
        self.outside = outside
        self._prompt = PROMPT.read_text(encoding="utf-8")
        self._client = AsyncChatClient(server.base_url, server.key)
        self._reply: _Reply | None = None
        self._load: _Load | None = None
        self._job: _Job | None = None
        self._ending: set[asyncio.Task] = set()     # cancelled work and unloads: the next load waits for them
        self._unloading: asyncio.Task | None = None
        self._closing = False
        self._restarting = False
        self._last_error: dict | None = None
        self._gpu: dict | None = None
        self._gpu_task: asyncio.Task | None = None
        self._gpu_asked = 0.0

    # -- asking ------------------------------------------------------------------

    def send(self, chat_id: str, parent_id: str | None, text: str, model_id: str, think: bool,
             request_id: str, follow: bool = False, scope: dict | None = None, has_key: bool = False) -> dict:
        """Stores the question and starts its answer. KeyError for a chat or parent that does not exist.
        With `follow`, only if nothing comes after the parent yet: a page that is out of date must not fork.
        In a project, `scope` says which files it may use: all, unless it says otherwise. `has_key` is what
        scan() says."""
        self._refuse_if_unavailable()
        if stored := self.store.by_request(request_id):
            return {"user": self._message(stored["parent_id"]), "reply": stored}
        if not text.strip():
            raise _refusal("empty")
        model = self._model(model_id, or_cloud=True)
        chat = self.store.chat_row(chat_id)
        if chat is None:
            raise KeyError(chat_id)
        path = self._path_to(parent_id) if parent_id is not None else []
        if path and path[-1]["chat_id"] != chat_id:
            raise KeyError(parent_id)
        if follow and self.store.has_child(chat_id, parent_id):
            raise _refusal("moved_on")
        if path:
            parent = path[-1]
            if parent["state"] in RUNNING:
                parent = path[-1] = self._settled(parent_id)
            if parent["state"] in RUNNING:
                self._refuse_if_answering()         # it says what to wait for
            answered = parent["role"] == "assistant" and parent["state"] in FINISHED
            if not answered or not parent["content"].strip():
                raise _refusal("needs_retry")
        self._refuse_if_busy(model)
        path.append({"role": "user", "content": text, "mark": "cloud" if chat["privacy"] == "public" else "local"})
        self._refuse_if_held_back(model, chat, path, has_key)
        project, scope = self._files_for(chat, scope)
        self._refuse_if_too_long(path, model, think, project)
        user, reply = self.store.add_turn(chat_id, parent_id, text, _reply_columns(model, think, scope), request_id,
                                          path[-1]["mark"])
        path[-1] = user             # with the mark it has in the store
        self._start_reply(reply, path, model, think, project, scope, chat)
        return {"user": user, "reply": reply}

    def retry(self, message_id: str, model_id: str, think: bool, request_id: str,
              scope: dict | None = None, has_key: bool = False) -> dict:
        """Starts another answer to the same question, beside the first and from the same files unless `scope` names
        others. KeyError if that is no answer. `has_key` is what scan() says."""
        self._refuse_if_unavailable()
        if stored := self.store.by_request(request_id):
            return stored
        model = self._model(model_id, or_cloud=True)
        *path, old = self._path_to(message_id)
        if old["role"] != "assistant":
            raise KeyError(message_id)
        if old["state"] in RUNNING:
            self._settled(message_id)
        self._refuse_if_busy(model)
        # An answer without a scope was made without files, and stays so: beside it, only then can models be compared.
        scope = scope or old["settings"].get("scope") or {"use": "none"}
        chat = self.store.chat_row(old["chat_id"])
        self._refuse_if_held_back(model, chat, path, has_key)
        project, scope = self._files_for(chat, scope)
        if project and _is_gone(scope, project):        # the chat was moved, or the project changed
            scope = {"use": "all"}
        self._refuse_if_too_long(path, model, think, project)
        reply = self.store.add_retry(message_id, _reply_columns(model, think, scope), request_id)
        self._start_reply(reply, path, model, think, project, scope, chat)
        return reply

    async def scan(self, model_id: str, text: str | None = None, *, message_id: str | None = None) -> bool:
        """Whether a long question to a cloud model holds a key: this text, or the one that `message_id` answers. Await
        it before send() and retry(), and give them the answer: they scan only a short question themselves, as a long
        one would hold up the event loop. Without it the gate still finds the key, but then the question is stored."""
        if model_id in self.catalog.models or model_id not in CLOUD_MODELS:
            return False
        if text is None:
            text = self._path_to(message_id)[-2:][0]["content"]
        return len(text) > SCAN_CHARS and await asyncio.to_thread(holds_key, text)

    def load(self, model_id: str) -> None:
        """Returns at once. A failure shows in status()."""
        self._refuse_if_unavailable()
        model = self._model(model_id)
        self._refuse_if_answering()
        self._refuse_if_busy(model)
        if self._load:
            return
        self._last_error = None
        load = self._load = _Load(model)
        load.task = self._start_task(self._run_load(load))
        load.task.add_done_callback(lambda task: self._forget_load(load))

    async def stop(self, message_id: str) -> dict:
        """Ends the reply at once, keeping its text. Harmless when it has already ended."""
        if self._reply and self._reply.id == message_id:
            self._abandon(self._reply, "stopped")
        return self._settled(message_id)

    def stop_outside(self, project_id: str | None = None, chat_id: str | None = None) -> None:
        """Ends the cloud answer that runs in this project or chat, at once and keeping its text. For when that became
        private, was moved or deleted, or a line or file of it was taken back. An answer by a model on this PC goes on,
        but stays here."""
        reply = self._reply
        if reply is None or (reply.chat_id != chat_id and (project_id is None or reply.project_id != project_id)):
            return
        reply.mark = "local"
        if isinstance(reply.model, CloudModel):
            self._abandon(reply, "stopped")

    def start_job(self, kind: Literal["draft", "recap"], project_id: str, chat_id: str | None, model_id: str,
                  work: Callable[[Ask], Awaitable[None]]) -> asyncio.Task:
        """Loads the model, then runs work(ask). Refused like a question. What goes wrong is the task's exception:
        nothing else tells of it."""
        self._refuse_if_unavailable()
        model = self._model(model_id)
        self._refuse_if_busy(model)
        self._last_error = None
        job = self._job = _Job(kind, project_id, chat_id, model)
        job.task = self._start_task(self._run_job(job, work))
        job.task.add_done_callback(lambda task: self._forget_job(job))
        return job.task

    async def stop_job(self) -> None:
        """Ends the job at once. Harmless when none runs."""
        self._give_up_job()

    async def free(self) -> None:
        """Takes the model off the graphics card. A load under way is given up."""
        self._refuse_if_unavailable()
        self._refuse_if_answering()
        self._give_up_load()
        if self._unloading is None or self._unloading.done():   # one at a time: two would wait for each other
            self._unloading = self._start_task(self._unload())
            self._ending.add(self._unloading)
        await asyncio.shield(self._unloading)       # it goes on if the page that asked leaves

    async def idle(self) -> None:
        """Returns once no load, reply, job or unload is under way. Look at `busy` again then: a new one can start
        before the caller goes on."""
        while busy := self.busy:
            await asyncio.wait(busy)
            await asyncio.sleep(0)          # for what still has to run after a task that has just ended

    @property
    def busy(self) -> set[asyncio.Task]:
        """The loads, replies, jobs and unloads under way."""
        return {work.task for work in (self._reply, self._load, self._job) if work} | self._ending

    async def change_models(self, catalog: Catalog) -> None:
        """Starts the model server again with these models. Call it when idle: it takes no load or question
        meanwhile. ServerError when it does not start; the models before are then offered again."""
        self._restarting = True
        try:
            await self.server.change_models(catalog.models)
            self.catalog = catalog
        finally:
            self._restarting = False

    async def close(self) -> None:
        """Ends all work and takes no more. The caller then stops the model server and closes the store."""
        self._closing = True
        if self._reply:
            self._abandon(self._reply, "interrupted")
        self._give_up_job()
        self._give_up_load()
        if self._gpu_task:
            self._gpu_task.cancel()
        ending = set(self._ending)
        for task in ending:                 # also an unload that hangs: the server is stopped next
            task.cancel()
        if ending:
            await asyncio.wait(ending)
        await self._client.close()

    # -- watching ----------------------------------------------------------------

    def follow(self, message_id: str, after: int) -> AsyncIterator[dict]:
        """The reply's events with a number above `after`, then its end. KeyError for an unknown message.
        Without an end the reply could not be saved as ended yet: ask again."""
        if self._reply and self._reply.id == message_id:
            return self._events(self._reply, after)
        return self._only_end(self._settled(message_id), after)

    async def _events(self, reply: _Reply, after: int) -> AsyncIterator[dict]:
        after = max(after, 0)
        while True:
            changed = reply.changed
            for event in reply.events[after:]:
                after = event["seq"]
                yield event
            if len(reply.events) > after:       # more came while the reader was busy with those
                continue
            if reply.over:
                if reply.end:                   # none when its chat was deleted, or the end could not be saved
                    yield reply.end
                return
            await changed.wait()

    async def _only_end(self, message: dict, after: int) -> AsyncIterator[dict]:
        if message["state"] in FINISHED:
            yield {"seq": max(after, AFTER_ANY_EVENT) + 1, "kind": "end", "data": message}

    async def status(self) -> dict:
        """What the model bar shows. Never raises: a server that is down is part of the answer."""
        gpu = await self.read_gpu()
        ready, error = None, self._last_error
        try:
            async with asyncio.timeout(SERVER_WAIT_S):
                ready = await self.server.loaded()
            down = False
        except TimeoutError:
            down, error = True, problem(ServerError("server_down"))
        except Exception as exc:
            down, error = True, problem(exc)
        if self._restarting:                # it is down on purpose
            down, error = False, self._last_error
        # No await from here on, so the parts belong together.
        loading, since = None, None
        if self._load:
            loading, since = self._load.model.id, self._load.started
        elif self._reply and self._reply.loading_since is not None:
            loading, since = self._reply.model.id, self._reply.loading_since
        elif self._job and self._job.loading_since is not None:
            loading, since = self._job.model.id, self._job.loading_since
        if down or loading == ready:        # a load of the model that is already there has nothing to do
            loading = since = None
        last_used = {}
        with _logged():
            last_used = self.store.last_used()
        models = sorted(self.catalog.models.values(),
                        key=lambda m: (m.id != self.chat.default_model, m.chat.label.casefold(), m.id))
        return {
            "models": [{"id": m.id, "label": m.chat.label, "leans": list(m.chat.leans), "basis": m.chat.basis,
                        "note": m.chat.note, "can_think": bool(m.chat.think), "context": m.card.context,
                        "state": "ready" if m.id == ready else "loading" if m.id == loading else "off",
                        "estimate_s": self._estimate(m), "last_used": last_used.get(m.id)} for m in models],
            "cloud": [{"id": m.id, "label": m.label, "note": m.note, "can_think": m.think != m.plain,
                       "ready": self.outside.ready} for m in (self.outside.models() if self.outside else ())],
            "missing": [{"id": card_id, "label": self.catalog.labels.get(card_id, card_id), "reason": reason}
                        for card_id, reason in self.catalog.missing.items()],
            "default_model": self.chat.default_model,
            "running": {"message_id": self._reply.id, "chat_id": self._reply.chat_id,
                        "model": self._reply.model.id} if self._reply else None,
            "working": {"kind": self._job.kind, "project_id": self._job.project_id, "chat_id": self._job.chat_id,
                        "model": self._job.model.id} if self._job else None,
            "loading": loading,
            "loading_for_s": round(time.perf_counter() - since, 3) if since is not None else None,
            "last_error": error,
            "gpu": gpu,
            "idle_s": self.chat.idle_s,
            "revision": self.store.revision,
        }

    async def read_gpu(self) -> dict | None:
        """The last reading, renewed when it is old. A driver that hangs only makes it older."""
        async def read() -> None:
            try:
                found = await asyncio.to_thread(gpu_snapshot)
            except Exception as exc:
                _log(exc)
                found = None
            self._gpu = found and {"used_mb": found["vram_used_mb"], "total_mb": found["vram_total_mb"]}

        if self._gpu_task is None or (self._gpu_task.done() and time.monotonic() - self._gpu_asked >= GPU_S):
            self._gpu_asked = time.monotonic()
            self._gpu_task = asyncio.create_task(read())
        await asyncio.wait({self._gpu_task}, timeout=GPU_WAIT_S)
        return self._gpu

    # -- checks ------------------------------------------------------------------

    def _model(self, model_id: str, or_cloud: bool = False) -> ChatModel | CloudModel:
        """One on this PC comes first, so that no name can turn it into one that is not."""
        if model_id in self.catalog.models:
            return self.catalog.models[model_id]
        if model_id in CLOUD_MODELS and not or_cloud:
            raise _refusal("local_only")
        if model_id not in CLOUD_MODELS or self.outside is None:
            raise _refusal("unknown_model")
        return CLOUD_MODELS[model_id]

    def _path_to(self, message_id: str) -> list[dict]:
        try:
            return self.store.path_to(message_id)
        except ValueError:
            raise KeyError(message_id) from None

    def _message(self, message_id: str) -> dict:
        return self._path_to(message_id)[-1]

    def _settled(self, message_id: str) -> dict:
        """The message, ended if nothing writes it any more: saving its end failed, for example on a full disk.
        It is still running in the answer when that fails again."""
        message = self._message(message_id)
        if message["state"] in RUNNING and not (self._reply and self._reply.id == message_id):
            with _logged():
                return self.store.finish(message_id, "interrupted", mark="local")
        return message

    def _refuse_if_unavailable(self) -> None:
        if self._closing:
            raise _refusal("closing")
        if self._restarting:
            raise _refusal("restarting")

    def _refuse_if_answering(self) -> None:
        """Or while a job runs: then the model has no time for anything else either."""
        if self._reply:
            chat = self.store.chat_row(self._reply.chat_id)
            raise _refusal("answering", label=_label(self._reply.model),
                           title=chat["title"] if chat else "a deleted chat")
        if self._job:
            raise _refusal("working", label=self._job.model.chat.label, what=JOBS[self._job.kind])

    def _refuse_if_busy(self, model: ChatModel | CloudModel) -> None:
        """A load of this same model is no obstacle: the reply or job waits for it. Nor is any for a cloud model."""
        self._refuse_if_answering()
        if self._load and self._load.model.id != model.id and not isinstance(model, CloudModel):
            raise _refusal("loading", label=self._load.model.chat.label)

    def _refuse_if_held_back(self, model: ChatModel | CloudModel, chat: dict, path: list[dict], has_key: bool) -> None:
        """What outside.py would refuse anyway, as far as it is quick to see, before anything is stored."""
        if not isinstance(model, CloudModel):
            return
        if chat["privacy"] != "public":
            raise _refusal("cloud_private", label=model.label)
        if any(message["mark"] != "cloud" for message in path):
            raise _refusal("cloud_held_back", label=model.label)
        if not self.outside.ready:
            raise _refusal("cloud_no_key", label=model.label)
        if has_key or len(path[-1]["content"]) <= SCAN_CHARS and holds_key(path[-1]["content"]):
            raise _refusal("cloud_key_found")

    def _files_for(self, chat: dict, scope: dict | None) -> tuple[dict | None, dict | None]:
        """The project to answer from, if any, with its notes as they are now, and the scope to keep, which only a chat
        in a project has. A public chat gets only the lines that may leave the PC."""
        project_id = chat["project_id"]
        project = self.store.project(project_id) if self.projects and project_id else None
        if project is None:
            return None, None
        scope = scope or {"use": "all"}
        if scope["use"] == "none":
            return None, scope
        return {**project, "notes": self._notes(project_id, chat["privacy"] == "public")}, scope

    def _notes(self, project_id: str, public: bool) -> list[dict]:
        lines = self.store.notes(project_id)["lines"]
        return [line for line in lines if line["mark"] == "cloud"] if public else lines

    def _refuse_if_too_long(self, path: list[dict], model: ChatModel | CloudModel, think: bool,
                            project: dict | None) -> None:
        context = model.context if isinstance(model, CloudModel) else model.card.context
        if self._tokens(path, project) + _limit(model, think) > context:
            raise _refusal("too_long", label=_label(model))

    def _tokens(self, path: list[dict], project: dict | None) -> int:
        """An estimate: what the server counted for the last measured reply, plus the text after it. The
        reply's own count includes its reasoning, which is not sent back, and the server's its passages. With a
        project, room is kept for its notes, for the passages that are not found yet, and for what the project adds to
        the prompt: the measured reply can be from before it had that."""
        chars = 0
        passages = math.ceil(PASSAGE_CHARS / CHARS_PER_TOKEN) if project else 0
        if project and project["notes"]:
            passages += math.ceil(sent_chars(notes_source(project["notes"], 1)) / CHARS_PER_TOKEN)
        added = math.ceil((len(self._system_prompt(project)) - len(self._prompt)) / CHARS_PER_TOKEN)
        for message in reversed(path):
            if message["role"] == "assistant" and None not in (message["prompt_tokens"],
                                                               message["completion_tokens"]):
                answer = min(message["completion_tokens"], math.ceil(len(message["content"]) / CHARS_PER_TOKEN))
                gone = sum(len(source["text"]) for source in message["sources"]) // SENT_CHARS_PER_TOKEN
                return (max(0, message["prompt_tokens"] - gone) + answer + passages + added
                        + math.ceil(chars / CHARS_PER_TOKEN))
            chars += len(message["content"])
        return passages + math.ceil((chars + len(self._system_prompt(project))) / CHARS_PER_TOKEN)

    def _system_prompt(self, project: dict | None, cloud: bool = False) -> str:
        usual = cloud_prompt(self._prompt) if cloud else self._prompt
        return system_prompt(usual, project) if project else usual

    def _estimate(self, model: ChatModel) -> float | None:
        """Seconds a load of this model usually takes."""
        measured = None
        with _logged():
            measured = self.store.load_estimate(model.id)
        return model.chat.load_s if measured is None else measured

    # -- loading -----------------------------------------------------------------

    async def _run_load(self, load: _Load) -> None:
        try:
            await self._wait_for_ending()
            await self._ensure(load.model)
        except Exception as exc:
            load.error = exc
            self._last_error = problem(exc)

    async def _ensure(self, model: ChatModel) -> float:
        seconds = await self.server.ensure(model.id)
        # A load that failed or was given up never gets here. One above the limit: the PC slept meanwhile.
        if 0 < seconds <= LOAD_S:
            self.store.add_load(model.id, seconds)
        return seconds

    async def _load_for(self, reply: _Reply) -> None:
        """Returns when the reply's model is ready, waiting for a load of it that is under way."""
        await self._wait_for_ending()
        waited = 0.0
        if await self.server.loaded() != reply.model.id:
            reply.loading_since = time.perf_counter()
            self._add_event(reply, "state", {"state": "loading", "model": reply.model.id,
                                             "estimate_s": self._estimate(reply.model)})
            if load := self._load:
                await asyncio.wait({load.task})     # not the task itself: a stopped reply leaves the load alone
                if load.error:
                    raise load.error
                waited = time.perf_counter() - reply.loading_since
        reply.load_s = waited + await self._ensure(reply.model)
        reply.loading_since = None
        # The server may unload the idle model between that check and our request. Nothing to guard against:
        # llama-swap then loads the same model again by itself, and the reply only starts later.

    async def _unload(self) -> None:
        await self._wait_for_ending()
        await self.server.unload()

    async def _wait_for_ending(self) -> None:
        """An unload still under way would take away the model that is loaded next."""
        if ending := self._ending - {asyncio.current_task()}:
            await asyncio.wait(ending)

    def _give_up_load(self) -> None:
        if load := self._load:
            self._load = None
            self._cancel(load.task)

    def _forget_load(self, load: _Load) -> None:
        if self._load is load:
            self._load = None

    # -- a job -------------------------------------------------------------------

    async def _run_job(self, job: _Job, work: Callable[[Ask], Awaitable[None]]) -> None:
        await self._wait_for_ending()
        if load := self._load:              # of this model, or the job would have been refused
            await asyncio.wait({load.task})
            if load.error:
                raise load.error
        job.loading_since = time.perf_counter()
        await self._ensure(job.model)
        job.loading_since = None
        await work(partial(self._ask, job.model))

    async def _ask(self, model: ChatModel, messages: list[dict], max_tokens: int, schema: dict | None) -> str:
        """The model's answer, without thinking. With a schema, the server holds the model to that form of JSON."""
        extra = model.body(False)
        if schema:
            extra["response_format"] = {"type": "json_schema", "json_schema": {"name": "notes", "schema": schema}}
        tier, result = Tier("chat", "local", self.server.base_url, model.id), ChatResult()
        async with aclosing(stream(self._client, tier, messages, marks=["local"], max_tokens=max_tokens,
                                   extra_body=extra, result=result, log_call=self.store.log_call)) as deltas:
            async for _ in deltas:
                pass
        if result.error:
            log.error("A job's request ended early: %s", result.error)      # AsyncChatClient keeps text out of it
            raise ServerError("model_stopped")
        return result.content

    def _give_up_job(self) -> None:
        if job := self._job:
            self._job = None
            self._cancel(job.task)

    def _forget_job(self, job: _Job) -> None:
        if self._job is job:
            self._job = None

    # -- a reply -----------------------------------------------------------------

    def _start_reply(self, stored: dict, path: list[dict], model: ChatModel | CloudModel, think: bool,
                     project: dict | None, scope: dict | None, chat: dict) -> None:
        self._last_error = None
        public = chat["privacy"] == "public"
        mark = "cloud" if public and all(message["mark"] == "cloud" for message in path) else "local"
        reply = self._reply = _Reply(stored["id"], chat["id"], model, think, project, chat["project_id"], public, mark,
                                     scope, [message["id"] for message in path])
        reply.task = self._start_task(self._run_reply(reply, path))
        # Whatever ends the task, even before its first step, the message must not stay "running".
        reply.task.add_done_callback(lambda task: self._finish(reply, "interrupted"))

    async def _run_reply(self, reply: _Reply, path: list[dict]) -> None:
        try:
            if reply.project:
                # On a thread, as a cloud model can be given a very long chat. And before the search, so that what may
                # leave is looked up as late as can be.
                path = await asyncio.to_thread(_without_old_numbers, path)
                await self._search(reply, path)
                if reply.over:
                    return
            if not isinstance(reply.model, CloudModel):
                await self._load_for(reply)
            await self._stream(reply, path)
        except Blocked as blocked:          # outside.py has logged it
            self._finish(reply, "error", BLOCKED[blocked.code].format(label=_label(reply.model)))
            return
        except Exception as exc:
            self._finish(reply, "error", problem(exc)["message"])
            return
        if reply.result.error:
            log.error("A reply ended early: %s", reply.result.error)       # AsyncChatClient keeps text out of it
            if isinstance(reply.model, CloudModel):
                error = self.outside.trouble(reply.result, reply.model.id)
            elif reply.result.error == "HTTP 400":      # our estimate was too low
                error = REFUSALS["too_long"].format(label=_label(reply.model))
            else:
                error = "The model stopped answering."
            self._finish(reply, "error", error)
        elif not reply.result.content.strip():
            self._finish(reply, "error", "The model gave no answer.")
        else:
            self._finish(reply, "done")

    async def _search(self, reply: _Reply, path: list[dict]) -> None:
        """Finds the passages for the question, and adds the project's notes. When there is neither, or the search
        fails, that is the end of the reply."""
        def add(**progress: int) -> None:
            self._add_event(reply, "state", {"state": "searching", "model": reply.model.id, **progress})

        def show(done: int, of: int) -> None:
            """From the event loop, where no caller would see an error."""
            if reply.over:
                return
            try:
                add(done=done, of=of)
            except Exception as exc:        # the chat was deleted, or the disk is full
                self._abandon(reply, "error", problem(exc)["message"])

        add()
        # With the question before it, or "make that shorter" would find nothing.
        texts = [message["content"] for message in reversed(path) if message["role"] == "user"][:2]
        try:
            reply.sources, reply.searched = await self.projects.search(reply.project["id"], texts, reply.scope, show,
                                                                       outside=reply.public)
        except PicksGone:
            self._finish(reply, "error", PICKS_GONE)
            return
        except Exception as exc:
            if not isinstance(exc, Ended):      # deleted meanwhile, which is no fault
                _log(exc)
            self._finish(reply, "error", NOT_SEARCHED)
            return
        if "held_back" not in reply.searched:       # only a search of what may leave says this
            reply.mark = "local"
        notes = reply.project["notes"]
        if reply.public:            # a line that was taken back or changed during the search is left out
            now = self._notes(reply.project["id"], public=True)
            notes = [line for line in notes if line in now]
        reply.notes = notes
        if notes:
            reply.sources = [*reply.sources, notes_source(notes, len(reply.sources) + 1, words_only=reply.public)]
        if not reply.sources:
            self._add_event(reply, "text", {"text": NOT_FOUND})
            self._finish(reply, "done")

    async def _stream(self, reply: _Reply, path: list[dict]) -> None:
        parts = self._parts(reply, path)
        ready = time.perf_counter()
        self._add_event(reply, "state", {"state": "reading", "model": reply.model.id})
        async with aclosing(self._ask_for(reply, parts)) as deltas:
            async for delta in deltas:
                if reply.read_s is None:
                    reply.read_s = time.perf_counter() - ready
                    self._add_event(reply, "state", {"state": "writing", "model": reply.model.id})
                self._add_text(reply, "reasoning", delta.reasoning)
                self._add_text(reply, "text", delta.text)

    def _parts(self, reply: _Reply, path: list[dict]) -> list[Part]:
        """What the model reads, each part with where it may go: a message as the store marks it, and with passages only
        as far as those may go too. Never the reasoning."""
        *earlier, question = path
        content, mark = question["content"], question["mark"]
        if reply.project:
            content = question_with_sources(content, reply.sources, name_places=not reply.public)
            if reply.mark != "cloud":
                mark = "local"
        # The app's own words, with those of the project that making it public released.
        about = "cloud" if reply.project is None or reply.project["privacy"] == "public" else "local"
        cloud = isinstance(reply.model, CloudModel)
        return [Part("system", self._system_prompt(reply.project, cloud), about),
                *(Part(m["role"], m["content"], m["mark"]) for m in earlier
                  if m["role"] == "user" or m["content"].strip()),
                Part("user", content, mark)]

    def _ask_for(self, reply: _Reply, parts: list[Part]) -> AsyncIterator[Delta]:
        most = _limit(reply.model, reply.think)
        if isinstance(reply.model, CloudModel):
            return self.outside.stream(reply.chat_id, reply.model.id, parts, reply.think, most, reply.result, reply.id,
                                       partial(self._may_still_leave, reply))
        return stream(self._client, Tier("chat", "local", self.server.base_url, reply.model.id),
                      [{"role": part.role, "content": part.content} for part in parts],
                      marks=[part.mark for part in parts], max_tokens=most, extra_body=reply.model.body(reply.think),
                      result=reply.result, log_call=partial(self.store.log_call, message_id=reply.id))

    def _add_text(self, reply: _Reply, kind: str, text: str) -> None:
        """Holds text back for up to GROUP_S, so a fast model does not write the database for every token."""
        if not text:
            return
        if reply.group[0] != kind:
            self._save_group(reply)
        reply.group = (kind, reply.group[1] + text)
        if reply.timer is None:
            reply.timer = asyncio.get_running_loop().call_later(GROUP_S, self._save_group_late, reply)

    def _save_group(self, reply: _Reply) -> None:
        if reply.timer:
            reply.timer.cancel()
            reply.timer = None
        (kind, text), reply.group = reply.group, ("", "")
        if text:
            self._add_event(reply, kind, {"text": text})

    def _save_group_late(self, reply: _Reply) -> None:
        """From the timer, where no caller would see an error."""
        try:
            self._save_group(reply)
        except Exception as exc:            # the chat was deleted, or the disk is full
            self._abandon(reply, "error", problem(exc)["message"])

    def _add_event(self, reply: _Reply, kind: str, data: dict) -> None:
        """Saved first, then shown."""
        seq = self.store.add_event(reply.id, kind, data)
        reply.events.append({"seq": seq, "kind": kind, "data": data})
        reply.wake_readers()

    def _abandon(self, reply: _Reply, state: str, error: str | None = None) -> None:
        """Ends the reply now. Its task winds down by itself, and the next load waits for that."""
        self._finish(reply, state, error)
        self._cancel(reply.task)

    def _finish(self, reply: _Reply, state: str, error: str | None = None) -> None:
        """Only the first call counts. Never raises: a full disk must not keep the engine busy for good."""
        if reply.over:
            return
        result = reply.result
        with _logged():
            self._save_group(reply)
        with _logged():
            found = {}
            if reply.searched is not None:
                text = "".join(event["data"]["text"] for event in reply.events if event["kind"] == "text")
                found = {"sources": reply.sources, "searched": reply.searched,
                         "source_label": label(text, reply.sources)}
            message = self.store.finish(
                reply.id, state, error=error, finish_reason=result.finish_reason,
                prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                load_s=_round(reply.load_s), read_s=_round(reply.read_s),
                total_s=_round(time.perf_counter() - reply.started), mark=self._mark_of(reply), **found)
            reply.end = {"seq": len(reply.events) + 1, "kind": "end", "data": message}
        reply.over = True
        if self._reply is reply:
            self._reply = None
        reply.wake_readers()

    def _mark_of(self, reply: _Reply) -> str:
        """Of an answer that ends. Until then the store has "local", so one that is cut off stays here."""
        return "cloud" if reply.mark == "cloud" and self._may_still_leave(reply) else "local"

    def _may_still_leave(self, reply: _Reply) -> bool:
        """Whether nothing of what a public chat's answer is made from was taken back or changed since it was read."""
        chat = self.store.chat_row(reply.chat_id)
        if chat is None or chat["privacy"] != "public" or chat["project_id"] != reply.project_id:
            return False
        if not self.store.may_all_leave(reply.path):
            return False
        if (before := reply.project) is None:
            return True
        now = self.store.project(before["id"])
        # Not its places: another name for one, or one more, changes nothing of what was read, and still_leave()
        # refuses a file whose place is gone.
        if now is None or any(now[name] != before[name] for name in ("name", "topic", "instructions", "privacy")):
            return False
        lines = self._notes(before["id"], public=True)
        files = {(source["place_id"], source["path"]) for source in reply.sources if source["place_id"] != NOTES_PLACE}
        return all(line in lines for line in reply.notes) and self.projects.still_leave(before["id"], files)

    # -- tasks -------------------------------------------------------------------

    def _start_task(self, work: Coroutine) -> asyncio.Task:
        def ended(task: asyncio.Task) -> None:
            self._ending.discard(task)
            if not task.cancelled():
                task.exception()            # taken, so asyncio does not report it as lost

        task = asyncio.create_task(work)
        task.add_done_callback(ended)
        return task

    def _cancel(self, task: asyncio.Task) -> None:
        if not task.done():
            self._ending.add(task)
            task.cancel()


def _refusal(reason: str, **names: str) -> Refused:
    code = "busy" if reason in ("answering", "working", "loading") else reason
    return Refused(code, REFUSALS[reason].format(**names))


def _is_gone(scope: dict, project: dict) -> bool:
    """Whether files were picked, but only in places the project does not have."""
    if scope["use"] != "picked":
        return False
    picked = {*scope["places"], *(place_id for place_id, _ in scope["files"])}
    return bool(picked) and picked.isdisjoint(place["id"] for place in project["places"])


def _without_old_numbers(path: list[dict]) -> list[dict]:
    """The numbers in earlier answers were for other passages."""
    return [{**m, "content": without_numbers(m["content"])} if m["role"] == "assistant" else m for m in path]


def _reply_columns(model: ChatModel | CloudModel, think: bool, scope: dict | None) -> dict:
    """What the message remembers about how it was asked for."""
    if isinstance(model, CloudModel):
        body, thinking = model.think if think else model.plain, think and model.think != model.plain
    else:
        body, thinking = model.body(think), model.mode(think).thinking
    settings = {**body, "max_tokens": _limit(model, think)}
    if scope:
        settings["scope"] = scope
    return {"model": model.id, "thinking": thinking, "source_label": "memory", "settings": settings}


def _label(model: ChatModel | CloudModel) -> str:
    return model.label if isinstance(model, CloudModel) else model.chat.label


def _limit(model: ChatModel | CloudModel, think: bool) -> int:
    if isinstance(model, CloudModel):
        return CLOUD_THINK_TOKENS if think else CLOUD_TOKENS
    return THINK_TOKENS if model.mode(think).thinking else REPLY_TOKENS


def problem(exc: Exception) -> dict:
    """An error as the page shows it. Only a ServerError's text is known to hold nothing private."""
    if isinstance(exc, ServerError):
        return {"code": exc.code, "message": str(exc)}
    _log(exc)
    return {"code": "app_error", "message": WENT_WRONG}


def _log(exc: Exception) -> None:
    log.error("%s in the chat engine", type(exc).__name__)      # never its text: that can quote a prompt


@contextmanager
def _logged():
    try:
        yield
    except Exception as exc:
        _log(exc)


def _round(seconds: float | None) -> float | None:
    return None if seconds is None else round(seconds, 3)
