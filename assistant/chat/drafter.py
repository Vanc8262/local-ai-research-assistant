"""Drafts notes from a chat: the model proposes lines, part by part, and the person picks which of them are saved. And
makes the recap of a project, which is stored nowhere.

What the model gives never reaches the notes page by itself. A draft is a record of its own, and while it is made its
chat can be deleted or moved at any wait. So each step is saved only if the same draft is still there.
"""
from __future__ import annotations

import asyncio
import logging
import uuid
from functools import partial

from .catch_up import RECAP_TOKENS, recap_messages, recap_text
from .engine import WENT_WRONG, Ask, Engine, Refused, problem
from .grounding import without_numbers
from .notes import (
    COMPARE_SCHEMA,
    COMPARE_TOKENS,
    DRAFT_SCHEMA,
    MAX_DRAFT,
    PART_TOKENS,
    SAID,
    checked,
    compare_messages,
    compared,
    draft_messages,
    line_text,
    parts_of,
    silent,
    without_repeats,
)
from .projects import Ended
from .store import DRAFT_CUT_SHORT, Store

STOPPED_EARLY = "The model stopped before the end of the chat."
REFUSALS = {
    "no_project": "Only a chat in a project has notes.",
    "nothing_to_draft": "There is nothing to draft from yet.",
    "not_ready": "This draft has no lines to save.",
    "changed": "This draft was changed meanwhile. Look at it again.",
    "nothing_to_recap": "There is no question to go back to yet.",
    "stopped": "The recap was stopped.",
    "no_answer": "The model gave no answer.",
}

log = logging.getLogger(__name__)


class Drafter:
    def __init__(self, engine: Engine, store: Store) -> None:
        self.engine = engine
        self.store = store
        self._running: tuple[dict, asyncio.Task] | None = None      # the draft as it was stored, and its job
        self._recap: tuple[str, str, asyncio.Task] | None = None        # the newest one's project, chat and job

    def start(self, chat_id: str, model_id: str) -> dict:
        """Starts a draft of the shown branch and returns it as stored. It takes the place of the chat's draft from
        before, unless it is refused. KeyError for a chat that does not exist."""
        chat = self.store.chat_row(chat_id)
        if chat is None:
            raise KeyError(chat_id)
        if chat["project_id"] is None:
            raise _refusal("no_project")
        leaf = self.store.shown_leaf(chat_id)
        path = [_as_said(message) for message in self.store.path_to(leaf)] if leaf else []
        if not any(message["role"] == "assistant" and message["content"].strip() for message in path):
            raise _refusal("nothing_to_draft")
        parts = parts_of(path)
        public = chat["privacy"] == "public"
        mark = "cloud" if public and all(message["mark"] == "cloud" for message in path) else "local"
        task = self.engine.start_job("draft", chat["project_id"], chat_id, model_id,
                                     lambda ask: self._make(draft, path, parts, ask, public, mark))
        try:            # the job takes its first step only after this
            draft = self.store.add_draft(chat_id, leaf, model_id, len(parts))
        except BaseException:
            task.cancel()
            raise
        self._running = draft, task
        task.add_done_callback(partial(self._ended, draft))
        return draft

    def shown(self, chat_id: str) -> dict | None:
        """The chat's draft. One that nothing makes any more has failed, also when that could not be saved."""
        draft = self.store.draft(chat_id)
        if draft and draft["state"] == "running" and not self._is_running(draft):
            self._fail(draft, WENT_WRONG)
            draft.update(state="failed", problem=WENT_WRONG)
        return draft

    async def stop(self, chat_id: str, at: str | None = None) -> None:
        """Ends the chat's draft at once if it is being made, and throws it away. Harmless when there is none, and with
        `at` when the chat has another draft by now than the one of that time."""
        if at is not None:
            draft = self.store.draft(chat_id)
            if draft is None or draft["at"] != at:
                return
        if self._running and self._running[0]["chat_id"] == chat_id:
            await self._stop_job()
        self.store.delete_draft(chat_id)

    async def stop_if_gone(self) -> None:
        """Call it after a chat or project was deleted, or a chat moved: the store has then dropped the draft. A recap
        of it ends too."""
        if self._recap and not self._is_in(*self._recap[:2]):
            await self._stop_recap()
        if self._running:
            draft = self.store.draft(self._running[0]["chat_id"])
            if draft is None or not self._is_running(draft):
                await self._stop_job()

    def save(self, chat_id: str, picked: list[dict]) -> tuple[int, int]:
        """Puts the picked lines {"id", "heading", "text"} on the page in one version, and ends the draft. Returns how
        many lines came to the page and how many went. Only a "remove" takes one away, and never one that the person
        wrote. Everything else about a line comes from the draft. It may leave the PC if its draft was made from a
        public chat that still is one. KeyError when there is none."""
        draft = self.store.draft(chat_id)
        if draft is None:
            raise KeyError(chat_id)
        if draft["state"] != "ready":
            raise _refusal("not_ready")
        drafted = {line["id"]: line for line in draft["lines"]}
        if any(pick["id"] not in drafted for pick in picked):       # of a draft from before
            raise _refusal("changed")
        page = self.store.notes(draft["project_id"])["lines"]
        models = {line["id"]: line["text"] for line in page if line["by"] != "you"}
        going = [line["old"] for line in (drafted[pick["id"]] for pick in picked) if line["action"] == "remove"]
        removed = {old["id"] for old in going if models.get(old["id"]) == old["text"]}      # not one changed since
        standing = {(line["heading"], line["text"]) for line in page if line["id"] not in removed}
        public = self.store.chat_row(chat_id)["privacy"] == "public"
        added, saved = [], 0
        for pick in picked:
            line = drafted[pick["id"]]
            if line["action"] == "remove":
                continue
            text = line_text(pick["text"])
            added.append({"heading": pick["heading"], "text": text, "chat_id": chat_id,
                          "by": "model" if text == line["text"] else "both", "said": SAID[line["role"]],
                          "message_id": line["message_id"], "quote": line["quote"],
                          "mark": "cloud" if public and line.get("mark") == "cloud" else "local"})
            saved += (pick["heading"], text) not in standing        # the page holds the same line once
            standing.add((pick["heading"], text))
        self.store.save_draft(draft, added, removed)
        return saved, len(removed)

    async def recap(self, project_id: str, model_id: str) -> str:
        """At most two sentences on where the person left off. Waits for them. Who stops waiting leaves the job
        running, and then nobody gets them. KeyError when the project or the chat is gone by the end."""
        question = self.store.last_question(project_id)
        if question is None:
            raise _refusal("nothing_to_recap")
        chat_id, answer = question["chat_id"], self.store.last_answer(question["id"])
        said = [_as_said(message) for message in (*self.store.path_to(question["id"])[-3:], answer)
                if message and message["content"].strip()]
        lines = [line for line in self.store.notes(project_id)["lines"] if line["heading"] in ("state", "steps")]
        answers = []

        async def work(ask: Ask) -> None:
            answers.append(await ask(recap_messages(said, lines), RECAP_TOKENS, None))

        task = self.engine.start_job("recap", project_id, chat_id, model_id, work)
        recap = self._recap = project_id, chat_id, task
        await asyncio.wait({task})
        if not self._is_in(project_id, chat_id):
            raise KeyError(project_id)
        if task.cancelled():
            if self._recap is recap:        # not by a stop, so the app is closing
                raise Ended
            raise _refusal("stopped")
        task.result()
        # Without a next step to name, a model makes one up or says that there is none.
        text = recap_text(answers[0], 2 if any(line["heading"] == "steps" for line in lines) else 1)
        if not text:
            raise _refusal("no_answer")
        return text

    async def stop_recap(self, project_id: str) -> None:
        """Harmless when none of this project runs."""
        if self._recap and self._recap[0] == project_id:
            await self._stop_recap()

    # -- the job -----------------------------------------------------------------

    async def _make(self, draft: dict, path: list[dict], parts: list[list[dict]], ask: Ask,
                    public: bool, mark: str) -> None:
        """`public` and `mark` are of the chat as it was when the draft began."""
        lines, dropped, problem = [], 0, None
        for done, part in enumerate(parts, 1):
            try:
                answer = await ask(draft_messages(part, self._known(draft, public)), PART_TOKENS, DRAFT_SCHEMA)
            except Exception as exc:
                if not lines:
                    raise
                _log(exc)
                problem = STOPPED_EARLY
                path = path[:parts[done - 2][-1]["n"]]      # nobody has read the rest, so it is not silent
                break
            found, bad = checked(answer, part)
            lines += found
            dropped += bad
            if not self.store.change_draft(draft, done=done):       # deleted or moved meanwhile
                return
        known = self._known(draft, public)          # as it is now: the person can have saved a line since
        lines, repeated = without_repeats(lines, known)
        kept = lines[-MAX_DRAFT:]           # later decisions overrule earlier ones
        dropped += repeated + len(lines) - len(kept)
        open_to_change = [line for line in known if line["by"] != "you"]       # never one that the person wrote
        if open_to_change and kept and problem is None:
            kept = await self._compare(open_to_change, kept, ask)
            surplus = max(0, len(kept) - MAX_DRAFT)         # removals came with it, and they give way to new lines
            for row in [line for line in reversed(kept) if line["action"] == "remove"][:surplus]:
                kept.remove(row)
            dropped += surplus
        self.store.change_draft(draft, state="ready", problem=problem, dropped=dropped, silent=silent(path, kept),
                                lines=[{"id": uuid.uuid4().hex, **line, "mark": mark} for line in kept])

    async def _compare(self, known: list[dict], lines: list[dict], ask: Ask) -> list[dict]:
        """The lines with the removals of known ones that they bring. Without an answer there are none."""
        try:
            answer = await ask(compare_messages(known, lines), COMPARE_TOKENS, COMPARE_SCHEMA)
            return compared(answer, known, lines)
        except Exception as exc:
            _log(exc)
            return lines

    def _known(self, draft: dict, public: bool) -> list[dict]:
        """The lines the model is shown. What it writes in a public chat's draft may leave the PC, so there only those
        that may leave too."""
        lines = self.store.notes(draft["project_id"])["lines"]
        return [line for line in lines if line["mark"] == "cloud"] if public else lines

    def _ended(self, draft: dict, task: asyncio.Task) -> None:
        if self._running and self._running[1] is task:
            self._running = None
        if task.cancelled():            # a stop has deleted the draft, so this is for the app closing
            self._fail(draft, DRAFT_CUT_SHORT)
        elif exc := task.exception():
            self._fail(draft, problem(exc)["message"])

    def _fail(self, draft: dict, problem: str) -> None:
        """Never raises: shown() tries again."""
        try:
            self.store.change_draft(draft, state="failed", problem=problem)
        except Exception as exc:
            _log(exc)

    def _is_running(self, draft: dict) -> bool:
        return self._running is not None and self._running[0]["at"] == draft["at"]

    def _is_in(self, project_id: str, chat_id: str) -> bool:
        chat = self.store.chat_row(chat_id)
        return chat is not None and chat["project_id"] == project_id

    async def _stop_recap(self) -> None:
        *_, task = self._recap
        self._recap = None
        await self._end(task)

    async def _stop_job(self) -> None:
        _, task = self._running
        self._running = None
        await self._end(task)

    async def _end(self, task: asyncio.Task) -> None:
        """Only while it runs: the engine has one job at a time, and the next can be another's."""
        if not task.done():
            await self.engine.stop_job()


def _as_said(message: dict) -> dict:
    """An answer without the numbers of its sources, which mean nothing outside it."""
    return {**message, "content": without_numbers(message["content"])} if message["sources"] else message


def _refusal(code: str) -> Refused:
    return Refused(code, REFUSALS[code])


def _log(exc: Exception) -> None:
    log.error("%s while drafting notes", type(exc).__name__)        # never its text: that can quote the chat
