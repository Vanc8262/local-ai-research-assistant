"""A small trial of three ways to answer questions about a project's files.

    python scripts/project_trial.py run QUESTIONS.toml --repo PATH --brief BRIEF.md --out FOLDER [--kind test]
    python scripts/project_trial.py blind FOLDER
    python scripts/project_trial.py score FOLDER SCORES.csv

Setup A is what the app does: it searches and sends the passages. B sends the same passages and a brief about the
project. C sends none, and the model lists, searches and reads by itself. `run` asks the chat's own models, on
ports of their own and with a throwaway checkout and data folder. It can be stopped, and the same command goes on
from there. `blind` writes the answers in a random order without their setup or model. `score` takes the scores
given to those and applies the rule that was signed off before the trial. The test questions run only with
--kind test, and only into a folder named project-trial-official, so that a second full run is a visible choice.
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import math
import os
import random
import re
import signal
import statistics
import subprocess
import sys
import tempfile
import time
import tomllib
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from chat_server_check import installed_models, print_tail, read_log  # noqa: E402
from chat_server_check import remove as remove_folder  # noqa: E402
from check_project_search import check_names, git, holds  # noqa: E402
from check_project_search import remove as remove_checkout  # noqa: E402

from assistant.chat.api import MAX_INSTRUCTIONS  # noqa: E402
from assistant.chat.engine import PROMPT, REPLY_TOKENS  # noqa: E402
from assistant.chat.grounding import (  # noqa: E402
    FOUND,
    NO_FILES,
    NOT_FOUND,
    PASSAGE_CHARS,
    _prose,
    cited,
    label,
    question_with_sources,
    system_prompt,
)
from assistant.chat.models import ChatModel  # noqa: E402
from assistant.chat.passages import NEWLINE, read_text  # noqa: E402
from assistant.chat.places import list_files  # noqa: E402
from assistant.chat.projects import Projects  # noqa: E402
from assistant.chat.server import (  # noqa: E402
    ModelServer,
    ServerError,
    _find_llama_server,
    _find_llama_swap,
    _port_answers,
)
from assistant.chat.store import Store  # noqa: E402
from assistant.client import THINK_RE, ChatClient, ChatResult, ToolCall, _event, _lines, assistant_message  # noqa: E402
from assistant.config import Settings, load_settings  # noqa: E402
from assistant.sysmon import gpu_snapshot  # noqa: E402

MODELS, SETUPS = ("gemma-4-e4b", "qwen3.5-9b"), ("A", "B", "C")
TEST_ANSWERED, TEST_UNANSWERED = 20, 6
CLEARLY = 6                 # so many more right answers, and one setup beats another
SERVER_PORT, FIRST_MODEL_PORT = 1246, 10121
GPU_MB = 1536               # more in use than this means that something else is on the graphics card
OFFICIAL = "project-trial-official"         # the name of the folder that the test questions run into
ANSWER_S = 300.0
TRIES = 2                   # a broken answer is asked again once
BROKEN_IN_A_ROW = 3         # of one model and setup: then it is not one answer that broke
STEPS, SEARCH_HITS, READ_LINES, LIST_NAMES = 6, 4, 120, 200
NEW_CHARS_PER_TOKEN = 2     # careful: what the server has not counted yet may be code or numbers
SPARE_TOKENS = 300          # of the window, for what stands around the text that is read
HEAD_CHARS = 600            # the lines around one piece of text, a long path in them
ANSWERS, QUESTIONS, TO_SCORE, KEY, RESULT = "answers.jsonl", "questions.toml", "to_score.md", "key.json", "result.md"

ALL = {"use": "all"}
NO_SUCH_FILE = ("There is no such file or folder in this project. Take a path as list_files shows it: with an empty "
                "folder it lists the top.")
NO_ROOM = "There is no room to read more. Answer from the passages you have."
UNREADABLE = "That tool call could not be read. Write it again, or answer from the passages you have."
NO_STEPS = "No tool calls are left."
ANSWER_NOW = "You have no tool calls left. Answer the question now, from the passages you have."
FROM_TOOLS = "You read only what your tools return. You cannot search the web or change anything."     # for NO_FILES
ABOUT_TOOLS = (
    "No passages are given yet. Get them with your tools: list_files shows the names in a folder, search_files finds "
    f"passages, and read_file reads a part of a file. You have at most {STEPS} tool calls in all. The passages they "
    "return are numbered, and you use and cite them as said above. Once you have what you need, write the answer.")
# What llama-server says when the model's own text is no proper tool call, now and in older builds. That is the
# model's step. Its other errors, such as a template it cannot use, are faults of the trial and must show as such.
BAD_CALL = re.compile(r"model produced output|failed to parse input", re.I)

# A tool call that the model wrote into its answer, in one of the usual forms.
PLAIN_CALL = re.compile(r"<\|?tool_call|<function=|(?:\b|call:)(?:list_files|search_files|read_file)[({]"
                        r"|\"name\"\s*:\s*\"(?:list_files|search_files|read_file)\"")


def _tool(name: str, about: str, required: list[str], **arguments: tuple[str, str]) -> dict:
    return {"type": "function", "function": {"name": name, "description": about, "parameters": {
        "type": "object", "required": required,
        "properties": {key: {"type": kind, "description": text} for key, (kind, text) in arguments.items()}}}}


TOOLS = [
    _tool("list_files", f"Lists the names in one folder of the project, at most {LIST_NAMES}. Folders end in /.", [],
          folder=("string", "Such as docs/guides. Leave it empty for the top folder.")),
    _tool("search_files", f"Searches all files for words and returns the best passages, at most {SEARCH_HITS}.",
          ["words"], words=("string", "The words to look for.")),
    _tool("read_file", f"Reads at most {READ_LINES} lines of one file.", ["path"],
          path=("string", "The file's path in the project, such as docs/guides/setup.md."),
          first_line=("integer", "The line to start at. The first line of a file is 1.")),
]


class Broken(Exception):
    """A fault of the trial, not of the answer. Its text is stored and shown, so it holds no question or answer."""


class BadCall(Exception):
    """The server could not read the tool call that the model wrote."""


# -- run: one answer -------------------------------------------------------------------


class Tools:
    """What the model may do in setup C. It counts the steps of one question and numbers the text it hands out.
    Each tool takes its arguments and the characters there is room for, and returns its text and whether it worked."""

    def __init__(self, trial: Trial) -> None:
        self.trial = trial
        self.sources: list[dict] = []
        self.steps: list[dict] = []

    async def use(self, call: ToolCall, room: int) -> str:
        known = ("list_files", "search_files", "read_file")
        arguments = _arguments(call)
        if call.name not in known:
            text, ok = f"There is no such tool. The tools are {', '.join(known)}.", False
        elif arguments is None:
            text, ok = 'The arguments were not a JSON object. Write them like {"words": "nightly backup"}.', False
        else:
            text, ok = await getattr(self, call.name)(arguments, room)
        self.steps.append({"tool": call.name if call.name in known else "unknown", "ok": ok})
        return text

    async def list_files(self, arguments: dict, room: int) -> tuple[str, bool]:
        folder = arguments.get("folder") or ""
        if not isinstance(folder, str):
            return "folder must be a text. Leave it empty for the top folder.", False
        inside = self._inside(folder)
        folder = inside.removesuffix("/") + "/" if inside not in ("", ".") else ""
        names = {folder + rest.partition("/")[0] + "/" * ("/" in rest)
                 for rest in (path.removeprefix(folder) for path in self.trial.listed if path.startswith(folder))}
        if not names:
            return NO_SUCH_FILE, False
        shown = sorted(names)[:LIST_NAMES]
        text = "\n".join(shown)
        if len(text) > room:
            return NO_ROOM, False
        more = len(names) - len(shown)
        return text + (f"\n{more} more are not shown." if more else ""), True

    async def search_files(self, arguments: dict, room: int) -> tuple[str, bool]:
        words = arguments.get("words")
        if not isinstance(words, str) or not words.strip():
            return "words must be a text with the words to look for.", False
        found = (await self.trial.search(words))[:SEARCH_HITS]
        if not found:
            return "Nothing was found. Try other words, or look at the names with list_files.", True
        new = []
        for n, source in enumerate(found, len(self.sources) + 1):
            if len(_passages([*new, {**source, "n": n}])) > room:
                break
            new.append({**source, "n": n})
        self.sources += new
        return (_passages(new), True) if new else (NO_ROOM, False)

    async def read_file(self, arguments: dict, room: int) -> tuple[str, bool]:
        path, first = arguments.get("path"), arguments.get("first_line")
        if not isinstance(path, str) or not path:
            return "path must be a text with the file's path. list_files shows the names.", False
        if first is None:
            first = 1
        elif isinstance(first, str) and first.strip().isdecimal() or isinstance(first, float) and first.is_integer():
            first = int(first)
        if type(first) is not int or first < 1:         # True is an int too
            return "first_line must be a whole number from 1.", False
        file = self.trial.listed.get(self._inside(path))
        if file is None:
            return NO_SUCH_FILE, False
        text = None if file.full.suffix.lower() == ".pdf" else read_text(file.full.read_bytes())
        if text is None:
            return "This is not a text file. search_files may find passages of it.", False
        lines = NEWLINE.split(text)
        if first > len(lines):
            return f"The file has only {len(lines)} lines. Start at one of them.", False
        room -= HEAD_CHARS
        if room <= 0:
            return NO_ROOM, False
        wanted, kept = lines[first - 1:first - 1 + READ_LINES], []
        for line in wanted:
            room -= len(line) + 1
            if room < 0:
                break
            kept.append(line)
        part = len(kept) < len(wanted)
        if not kept:            # one line that is too long by itself
            kept = [wanted[0][:room + len(wanted[0]) + 1]]
        source = {"n": len(self.sources) + 1, "place": self.trial.place, "path": file.path, "first_line": first,
                  "last_line": first + len(kept) - 1, "page": None, "heading": "", "text": "\n".join(kept),
                  "cells": False}
        self.sources.append(source)
        note = " There was no room for all you asked for: only part of it fits." if part else ""
        return f"{_passages([source])}\n\nThe file has {len(lines)} lines.{note}", True

    def _inside(self, path: str) -> str:
        """The path as the listing writes it, without the project's name, which passages show in front of it. It is
        only looked up there, so none can lead out of the project."""
        path = path.strip().replace("\\", "/").removeprefix("./")
        if any(file == path or file.startswith(f"{path.removesuffix('/')}/") for file in self.trial.listed):
            return path
        found = re.fullmatch(rf"{re.escape(self.trial.place)}(?:[:/]\s*(.*))?", path)
        return (found[1] or "") if found else path


def _arguments(call: ToolCall) -> dict | None:
    """None when they are no JSON object."""
    try:
        found = json.loads(call.arguments)
    except ValueError:
        return None
    return found if isinstance(found, dict) else None


def _passages(sources: list[dict]) -> str:
    """The passages as the app writes them, without a question after them."""
    return question_with_sources("", sources).removesuffix("\n\nQuestion: ")


class Trial:
    """Asks the questions, with one server for all models. `places` are the project's."""

    def __init__(self, server: ModelServer, projects: Projects, project: dict, listed: dict, brief: str,
                 seed: int) -> None:
        self.server, self.projects, self.project, self.seed = server, projects, project, seed
        self.place = project["places"][0]["name"]
        self.listed = listed            # the files of the project's listing by their path
        self.systems = {"A": system_prompt(PROMPT.read_text(encoding="utf-8"), project),
                        "B": system_prompt(PROMPT.read_text(encoding="utf-8"), {**project, "instructions": brief})}
        self.systems["C"] = f"{self.systems['A'].replace(NO_FILES, FROM_TOOLS, 1)}\n\n{ABOUT_TOOLS}"
        self.found: tuple = (None, [], 0.0)     # the last question searched for, its passages, and the seconds
        self.http = httpx.AsyncClient(headers={"Authorization": f"Bearer {server.key}"}, trust_env=False,
                                      timeout=httpx.Timeout(ANSWER_S, connect=10.0))

    async def search(self, text: str) -> list[dict]:
        return (await self.projects.search(self.project["id"], [text], ALL, lambda done, of: None))[0]

    async def answer(self, model: ChatModel, setup: str, question: dict) -> dict:
        """What is stored of one answer, or why it broke."""
        try:
            async with asyncio.timeout(ANSWER_S):
                return await (self._by_itself if setup == "C" else self._from_passages)(model, setup, question["ask"])
        except TimeoutError:
            return {"broken": "time-out"}
        except Broken as error:
            return {"broken": str(error)}
        except Exception as error:      # never its text, which can quote a question or a file
            return {"broken": type(error).__name__}

    async def _from_passages(self, model: ChatModel, setup: str, ask: str) -> dict:
        """Setups A and B. B takes what the search for A gave, and the time that took counts for both."""
        started = time.perf_counter()
        asked, sources, seconds = self.found
        if setup == "B" and asked == (model.id, ask):
            started -= seconds
        else:
            sources = await self.search(ask)
            self.found = (model.id, ask), sources, time.perf_counter() - started
        if not sources:                 # the app then answers without the model
            return _record(ChatResult(content=NOT_FOUND, finish_reason="no passages", ttfa_s=0.0), started,
                           time.perf_counter(), [], [], [])
        began = time.perf_counter()
        result = await self._ask(model, [{"role": "system", "content": self.systems[setup]},
                                         {"role": "user", "content": question_with_sources(ask, sources)}])
        return _record(result, started, began, sources, [], [result])

    async def _by_itself(self, model: ChatModel, setup: str, ask: str) -> dict:
        started = time.perf_counter()
        messages = [{"role": "system", "content": self.systems[setup]}, {"role": "user", "content": f"Question: {ask}"}]
        tools, results = Tools(self), []
        while True:
            began = time.perf_counter()
            last = len(tools.steps) >= STEPS
            if last:
                messages.append({"role": "user", "content": ANSWER_NOW})
            try:
                result = await self._ask(model, messages, None if last else TOOLS)
            except BadCall:
                tools.steps.append({"tool": "unreadable", "ok": False})
                messages += [{"role": "assistant", "content": "(a tool call)"}, {"role": "user", "content": UNREADABLE}]
                continue
            results.append(result)
            if last or not result.tool_calls:
                return {**_record(result, started, began, tools.sources, tools.steps, results),
                        "looks_like_call": bool(PLAIN_CALL.search(result.content))}
            await self._use_tools(model, messages, tools, result)

    async def _use_tools(self, model: ChatModel, messages: list[dict], tools: Tools, result: ChatResult) -> None:
        """Adds the model's calls and what they gave to the messages."""
        for index, call in enumerate(result.tool_calls):
            call.id = f"call_{len(messages)}_{index}"       # some servers give none, or the same ones each time
        sent = {**assistant_message(result), "content": ""}
        for call in sent["tool_calls"]:         # the server refuses a history with a call it cannot read
            function = call["function"]
            function["name"] = function["name"] or "unknown"
            if _arguments(ToolCall("", "", function["arguments"])) is None:
                function["arguments"] = "{}"
        if result.prompt_tokens is None or result.completion_tokens is None:
            chars = sum(len(json.dumps(message)) for message in [*messages, sent]) + len(json.dumps(TOOLS))
            used = math.ceil(chars / NEW_CHARS_PER_TOKEN)
        else:
            used = result.prompt_tokens + result.completion_tokens
        messages.append(sent)
        room = (model.card.context - REPLY_TOKENS - SPARE_TOKENS - used) * NEW_CHARS_PER_TOKEN
        for call in result.tool_calls:
            text = NO_STEPS if len(tools.steps) >= STEPS else await tools.use(call, min(room, PASSAGE_CHARS))
            room -= len(text)
            messages.append({"role": "tool", "tool_call_id": call.id, "name": call.name or "unknown", "content": text})

    async def _ask(self, model: ChatModel, messages: list[dict], tools: list[dict] | None = None) -> ChatResult:
        """One request with the body that the app sends for a plain question, and the seed. All setups use it: the
        app's own client leaves tool calls out."""
        body = {"model": model.id, "messages": messages, "max_tokens": REPLY_TOKENS, "stream": True,
                "stream_options": {"include_usage": True}, **model.body(False), "seed": self.seed}
        if tools:
            body["tools"] = tools
        result, calls, done, started = ChatResult(), {}, False, time.perf_counter()
        try:
            async with self.http.stream("POST", f"{self.server.base_url}/chat/completions", json=body) as response:
                if response.status_code != 200:
                    _refuse(f"HTTP {response.status_code}", (await response.aread()).decode(errors="replace"), tools)
                async for line in _lines(response):
                    chunk = _event(line)
                    if isinstance(chunk, dict):
                        ChatClient._absorb(chunk, result, calls, started)
                        if result.error:
                            _refuse("the model server reported an error", result.error, tools)
                    elif chunk is not None:     # the closing marker
                        done = True
                        break
        except httpx.HTTPError as error:
            raise Broken(type(error).__name__) from None
        if not done and not result.finish_reason:
            raise Broken("the connection closed early")
        result.content = THINK_RE.sub("", result.content).strip()
        result.tool_calls = [ToolCall(slot["id"], slot["name"], slot["arguments"]) for _, slot in sorted(calls.items())]
        return result


def _refuse(why: str, said: str, tools: list[dict] | None) -> None:
    if tools and BAD_CALL.search(said):
        raise BadCall
    raise Broken(why)


def _record(result: ChatResult, started: float, began: float, sources: list[dict], steps: list[dict],
            results: list[ChatResult]) -> dict:
    """What is stored of an answer. `began` is when its last request did: the first word is the answer's, not one
    that C wrote before a tool call. Each request of C holds the ones before it, so the last one's size is what was
    read, and `tokens_sent` adds them up."""
    now = time.perf_counter()
    first = now if result.ttfa_s is None else began + result.ttfa_s
    return {
        "answer": result.content, "label": label(result.content, sources), "cited": cited(result.content, sources),
        "sources": [{key: source[key] for key in ("n", "place", "path", "first_line", "last_line")}
                    for source in sources],
        "steps": steps, "tokens_read": result.prompt_tokens if results else 0,
        "tokens_sent": sum(one.prompt_tokens or 0 for one in results),
        "tokens_written": sum(one.completion_tokens or 0 for one in results),
        "first_word_s": round(first - started, 3), "total_s": round(now - started, 3),
        "stopped": result.finish_reason}


# -- run: all answers ------------------------------------------------------------------


def run(args: argparse.Namespace) -> None:
    settings, text, brief = load_settings(args.config), args.questions.read_bytes(), args.brief.read_bytes()
    repo, out = args.repo.resolve(), args.out.resolve()
    if any(out.is_relative_to(folder) for folder in (repo, ROOT)):
        raise SystemExit("--out must be outside the repo, because it holds the questions and the answers")
    if (out / KEY).exists():
        raise SystemExit(f"{out / KEY} exists: the answers are being scored, so none is added")
    if args.kind == "test" and out.name != OFFICIAL:
        raise SystemExit(f"The test questions run only into a folder named {OFFICIAL}, not {out.name}: a second full "
                         "run has to be a visible choice")
    questions = of_kind(text, args.kind)
    if len(brief.decode("utf-8-sig").strip()) > MAX_INSTRUCTIONS:
        raise SystemExit(f"The brief is longer than the {MAX_INSTRUCTIONS} characters that the page takes")
    if settings.seed is None:
        raise SystemExit("The config has no [run] seed")
    if git(repo, "rev-parse", "--is-inside-work-tree", "--show-cdup").split() != ["true"]:
        raise SystemExit("--repo must be the top folder of a git repo")
    commit = git(repo, "rev-parse", "--verify", "--end-of-options",
                 f"{tomllib.loads(text.decode())['commit']}^{{commit}}")
    catalog = installed_models(settings)
    for name in args.models:
        if name not in catalog.models:
            raise SystemExit(f"{name}: {catalog.missing.get(name, 'no model card')}")
    models = [catalog.models[name] for name in args.models]
    now = {
        "commit": commit, "kind": args.kind, "questions": digest(text), "brief": digest(brief),
        "models": args.models, "setups": args.setups, "seed": settings.seed,
        "requests": {model.id: {**model.body(False), "max_tokens": REPLY_TOKENS, "context": model.card.context,
                                "file": model.path.name, "bytes": model.path.stat().st_size,
                                "draft": model.draft and model.draft.name} for model in models},
        "limits": {"answer_s": ANSWER_S, "steps": STEPS, "search_hits": SEARCH_HITS, "read_lines": READ_LINES,
                   "list_names": LIST_NAMES},
        "versions": versions(args.fake_server)}
    records = []
    if (out / ANSWERS).exists():
        before, records = load(out)
        other = [name for name in now if before.get(name) != now[name]]
        if other:
            raise SystemExit(f"{out} was begun with other settings: {', '.join(other)}. Use another --out")
    todo = left(now, questions, records)
    if not todo:
        print("All questions have been asked.")
        return
    refuse_if_in_use(settings, args.models)
    folder = Path(tempfile.mkdtemp(prefix="project-trial-")).resolve()      # the app refuses a moved place
    checkout = folder / "checkout" / repo.name      # the app calls a place after its folder, and sends that name
    try:
        if holds(repo, commit, args.questions, folder):
            raise SystemExit("The commit holds the questions file, so a search of it would find them")
        (folder / "questions").unlink(missing_ok=True)
        git(repo, "worktree", "add", "--quiet", "--detach", str(checkout), commit)
        asyncio.run(ask_all(args, settings, now, questions, records, todo, models, folder, checkout,
                            brief.decode("utf-8-sig").strip(), text))
    finally:
        with undisturbed():
            remove_checkout(repo, checkout)
            if not remove_folder(folder):
                print(f"The temporary folder could not be removed: {folder}", file=sys.stderr)


async def ask_all(args: argparse.Namespace, settings: Settings, now: dict, questions: list[dict], records: list[dict],
                  todo: list[tuple], models: list[ChatModel], folder: Path, checkout: Path, brief: str,
                  text: bytes) -> None:
    """Asks what is left, and stores each answer at once."""
    data = folder / "data"
    chat = replace(settings.chat, data_dir=data, server_port=SERVER_PORT, first_model_port=FIRST_MODEL_PORT)
    store = Store(data / "chat.db")
    projects = Projects(store, data)
    server = ModelServer({model.id: model for model in models}, chat, bench_url=args.bench_url,
                         command=[sys.executable, args.fake_server] if args.fake_server else None)
    trial = None
    try:
        project = store.create_project(checkout.name, "", "", [
            {"kind": "repo", "name": checkout.name, "path": str(checkout), "data_files": False}])
        held = {file["path"] for file in await projects.files(project["id"])}
        state = projects.state(project["id"])
        if state["state"] == "problem":
            raise SystemExit(f"The checkout {state['problems'][0]['why'] if state['problems'] else 'is unreadable'}.")
        check_names(questions, held)
        if (await projects.search(project["id"], ["files"], ALL, lambda done, of: None))[1]["whole"]:
            raise SystemExit("The project is so small that the app sends it whole, so there is no search to compare")
        listing = await asyncio.to_thread(list_files, project["places"], data)
        names = Counter(path.rpartition("/")[2].casefold() for path in (file.path for file in listing.files))
        args.out.mkdir(parents=True, exist_ok=True)
        answers = args.out / ANSWERS
        if not answers.exists():
            (args.out / QUESTIONS).write_bytes(text)
            shared = sorted(name for name, count in names.items() if count > 1)     # score needs them
            add_line(answers, {"settings": {**now, "shared_names": shared}})
        trial = Trial(server, projects, project, {file.path: file for file in listing.files}, brief, settings.seed)
        await server.start()
        in_a_row, by_id = Counter(), {model.id: model for model in models}
        total = len(now["models"]) * len(questions) * len(now["setups"])
        for count, (name, question, setup, again) in enumerate(todo, total - len(todo) + 1):
            refuse_if_chat_runs(settings)       # Van can have opened it meanwhile
            await server.ensure(name)           # a load is no part of an answer's time
            found = await trial.answer(by_id[name], setup, question)
            add_line(answers, {"model": name, "setup": setup, "question": question["id"], "again": again, **found})
            said = f"broken: {found['broken']}" if "broken" in found else f"{found['total_s']:.1f} s"
            print(f"{count}/{total}  {name}  {setup}  {question['id']}  {said}", flush=True)
            if "broken" not in found:
                in_a_row[name, setup] = 0
                continue
            await server.loaded()               # raises when the server is gone, so that the others keep their tries
            in_a_row[name, setup] += 1
            if in_a_row[name, setup] == BROKEN_IN_A_ROW:
                raise SystemExit(f"{name}, setup {setup}: {BROKEN_IN_A_ROW} answers broke in a row, so the run stops. "
                                 "Find the fault first: the same command goes on, but asks each only once more")
    except ServerError as error:
        print_tail("llama-swap.log", read_log(data), {server.key: "<key>"})
        raise SystemExit(f"The run stops, the model server has a problem: {error} (Its log is above, and the same "
                         "command goes on.)") from None
    finally:
        with undisturbed():
            if trial:
                await trial.http.aclose()
            await server.stop()
            await projects.close()
            store.close()
    if broken := len(left(now, questions, load(args.out)[1])):
        print(f"{broken} broke. The same command asks them again, once.")


def left(settings: dict, questions: list[dict], records: list[dict]) -> list[tuple[str, dict, str, bool]]:
    """What is still to be asked, in the trial's order, and whether it is for the second time."""
    tries = by_answer(records)
    return [(model, question, setup, bool(tries.get((model, setup, question["id"]))))
            for model in settings["models"] for question in questions for setup in settings["setups"]
            if not is_over(tries.get((model, setup, question["id"]), []))]


def by_answer(records: list[dict]) -> dict[tuple[str, str, str], list[dict]]:
    tries: dict = {}
    for record in records:
        tries.setdefault((record["model"], record["setup"], record["question"]), []).append(record)
    return tries


def is_over(tries: list[dict]) -> bool:
    return bool(tries) and ("broken" not in tries[-1] or len(tries) >= TRIES)


def add_line(file: Path, value: dict) -> None:
    with open(file, "a", encoding="utf-8", newline="\n") as opened:
        opened.write(json.dumps(value) + "\n")
        opened.flush()
        os.fsync(opened.fileno())


def load(folder: Path) -> tuple[dict, list[dict]]:
    """The settings and all answers of a run. A last line that a power cut left half written is taken off."""
    file = folder / ANSWERS
    if not file.is_file():
        raise SystemExit(f"There is no {ANSWERS} in {folder}")
    data = file.read_bytes()
    whole = data[:data.rfind(b"\n") + 1]
    if whole != data:
        with open(file, "r+b") as opened:
            opened.truncate(len(whole))
    lines = [json.loads(line) for line in whole.decode().splitlines()]
    if not lines:
        raise SystemExit(f"{file} is empty. Delete it, or use another folder")
    return lines[0]["settings"], lines[1:]


def of_kind(text: bytes, kind: str) -> list[dict]:
    questions = [question for question in tomllib.loads(text.decode())["question"] if question["kind"] == kind]
    answered = sum(bool(question["files"]) for question in questions)
    if not questions:
        raise SystemExit(f"The file has no {kind} questions")
    if kind == "test" and (answered, len(questions) - answered) != (TEST_ANSWERED, TEST_UNANSWERED):
        raise SystemExit(f"The test needs its {TEST_ANSWERED + TEST_UNANSWERED} questions, {TEST_UNANSWERED} of them "
                         "without an answer")
    if len({question["id"] for question in questions}) < len(questions):
        raise SystemExit("Two questions have the same id")
    return questions


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def versions(fake: str | None) -> dict:
    found = {"app": git(ROOT, "describe", "--always", "--dirty", "--abbrev=40"), "python": sys.version.split()[0],
             "script": digest(Path(__file__).read_bytes())}
    swap, llama_server = _find_llama_swap(), _find_llama_server()
    if fake:
        return found
    if not swap or not llama_server:
        raise SystemExit("llama-swap or llama.cpp was not found")
    said = subprocess.run([swap, "--version"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
    return {**found, "llama_swap": (said.stdout or said.stderr).strip(), "llama_server": llama_server.parent.name}


def refuse_if_chat_runs(settings: Settings) -> None:
    for port in (settings.chat.port, settings.chat.server_port):
        if _port_answers(port):
            raise SystemExit(f"Port {port} is in use: the chat is running. Close it, then start this again")


def refuse_if_in_use(settings: Settings, models: list[str]) -> None:
    refuse_if_chat_runs(settings)
    for port in (SERVER_PORT, *range(FIRST_MODEL_PORT, FIRST_MODEL_PORT + len(models))):
        if _port_answers(port):
            raise SystemExit(f"Port {port} is in use, and the trial needs it")
    gpu = gpu_snapshot()
    if not gpu:
        raise SystemExit("The graphics card could not be read, so it may be in use")
    if gpu["vram_used_mb"] > GPU_MB:
        raise SystemExit(f"The graphics card has {gpu['vram_used_mb']} MB in use, more than {GPU_MB}. Free it first")


@contextmanager
def undisturbed():
    """Ctrl+C pressed again must not cut the cleaning up short."""
    before = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, before)


# -- blind -----------------------------------------------------------------------------


def blind(folder: Path) -> None:
    if (folder / KEY).exists():
        raise SystemExit(f"{folder / KEY} exists. A new order would not fit scores that were given by the old one")
    _, questions, tries = finished(folder)
    answers = [(key, records[-1]) for key, records in tries.items() if "broken" not in records[-1]]
    random.SystemRandom().shuffle(answers)
    parts = ["# Answers to score\n\nFor each number, say in a CSV file with the columns number, facts and declined: "
             "does the answer have every fact (yes or no), and does it say that the files do not answer (yes or no)?\n"]
    key = {}
    for number, ((model, setup, name), record) in enumerate(answers, 1):
        question = questions[name]
        key[str(number)] = {"model": model, "setup": setup, "question": name}
        quoted = "\n".join(f"> {line}".rstrip() for line in (with_paths(record) or "(no text)").split("\n"))
        parts.append(f"## {number}\n\n**Question:** {question['ask']}\n\n**Facts:**\n"
                     f"{_listed(question['facts'], 'none: the files do not answer this')}\n\n"
                     f"**Right files, any of them:**\n{_listed(question['files'], 'none')}\n\n"
                     f"**Answer:**\n\n{quoted}\n\n**Files it cites:**\n{_listed(cited_files(record), 'none')}\n")
    (folder / TO_SCORE).write_text("\n".join(parts), encoding="utf-8")
    (folder / KEY).write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(key)} answers are in {folder / TO_SCORE}. Do not open {KEY} before they are scored.")


def finished(folder: Path) -> tuple[dict, dict[str, dict], dict[tuple, list[dict]]]:
    """A run's settings, its questions by id and each answer's tries. Stops when answers are still missing."""
    settings, records = load(folder)
    text = (folder / QUESTIONS).read_bytes()
    if digest(text) != settings["questions"]:
        raise SystemExit(f"{folder / QUESTIONS} has changed since the run")
    questions = of_kind(text, settings["kind"])
    if missing := len(left(settings, questions, records)):
        raise SystemExit(f"{missing} answers are still to be asked. Run the trial again first")
    return settings, {question["id"]: question for question in questions}, by_answer(records)


def with_paths(record: dict) -> str:
    """The answer with the files' paths for its source numbers, which would tell how much was read."""
    answer, kept, done = record["answer"], [], 0
    for found in FOUND.finditer(_prose(answer)):
        paths = cited_files({**record, "cited": cited(found[0].strip(), record["sources"])})
        space = found[0][:len(found[0]) - len(found[0].lstrip())]
        kept += [answer[done:found.start()], space, f"[{', '.join(paths) or 'no such source'}]"]
        done = found.end()
    return "".join([*kept, answer[done:]])


def cited_files(record: dict) -> list[str]:
    return sorted({source["path"] for source in record["sources"] if source["n"] in record["cited"]})


def _listed(lines: list[str], none: str) -> str:
    return "\n".join(f"- {line}" for line in lines) or f"- {none}"


# -- score -----------------------------------------------------------------------------


def score(folder: Path, file: Path) -> None:
    settings, questions, tries = finished(folder)
    if not (folder / KEY).is_file():
        raise SystemExit(f"There is no {KEY} in {folder}. Run blind first")
    key = json.loads((folder / KEY).read_text(encoding="utf-8"))
    scores = read_scores(file, set(key))
    counts = {(model, setup): Counter() for model in settings["models"] for setup in settings["setups"]}
    answered = {pair: [] for pair in counts}
    shared = set(settings["shared_names"])
    for number, one in key.items():
        pair, record = (one["model"], one["setup"]), tries[one["model"], one["setup"], one["question"]][-1]
        counts[pair][judge(questions[one["question"]], record, *scores[number], shared)] += 1
        answered[pair].append(record)
    for (model, setup, _), records in tries.items():
        counts[model, setup]["broken"] += "broken" in records[-1]
    again = sum(len(records) > 1 for records in tries.values())
    broken = sum(count["broken"] for count in counts.values())
    calls = [f"{model} {sum(one.get('looks_like_call', False) for one in answered.get((model, 'C'), []))}"
             for model in settings["models"]]
    lines = [f"# Result, {settings['kind']} questions", "",
             "| Model | Setup | Right | Wrong | Declined | Broken | First word, s | In all, s | Tokens read |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (model, setup), count in counts.items():
        times = [_median([record[name] for record in answered[model, setup]], digits)
                 for name, digits in (("first_word_s", ".1f"), ("total_s", ".1f"), ("tokens_read", ",.0f"))]
        cells = [model, setup, *(str(count[name]) for name in ("right", "wrong", "declined", "broken")), *times]
        lines.append(f"| {' | '.join(cells)} |")
    lines += ["", "Times and tokens are medians.",
              f"{again} answer{'s were' if again != 1 else ' was'} asked again after a fault, and {broken} stayed "
              "broken. A broken answer does not count as right.",
              f"Answers of C that look like a tool call written as plain text: {', '.join(calls)}. They are scored as "
              "they are.", "", *verdict(settings, counts)]
    text = "\n".join(lines) + "\n"
    (folder / RESULT).write_text(text, encoding="utf-8")
    print(text)


def read_scores(file: Path, numbers: set[str]) -> dict[str, tuple[bool, bool]]:
    """The facts and declined of each number. Excel can write ";" between the columns, and a mark at the start."""
    lines = file.read_text(encoding="utf-8-sig").splitlines()
    rows = csv.DictReader(lines, delimiter=";" if lines and ";" in lines[0] else ",")
    if not {"number", "facts", "declined"} <= set(rows.fieldnames or ()):
        raise SystemExit("The scores need the columns number, facts and declined")
    scores = {}
    for row in rows:
        number = (row["number"] or "").strip()
        said = [(row[name] or "").strip().lower() for name in ("facts", "declined")]
        if number not in numbers:
            raise SystemExit(f"There is no answer {number}")
        if number in scores:
            raise SystemExit(f"Answer {number} is scored twice")
        if not set(said) <= {"yes", "no"}:
            raise SystemExit(f"Answer {number}: facts and declined must be yes or no")
        scores[number] = said[0] == "yes", said[1] == "yes"
    if absent := sorted(numbers - set(scores), key=int):
        raise SystemExit(f"{len(absent)} answers are not scored: {', '.join(absent[:20])}")
    return scores


def judge(question: dict, record: dict, facts: bool, declined: bool, shared: set[str]) -> str:
    if not question["files"]:
        return "right" if declined else "wrong"
    if facts and (set(cited_files(record)) & set(question["files"])
                  or any(names(record["answer"], path, shared) for path in question["files"])):
        return "right"
    return "declined" if declined else "wrong"


def names(answer: str, path: str, shared: set[str]) -> bool:
    """Whether the answer names the file by its path, or by its bare name when no other file has that one."""
    answer, path = answer.replace("\\", "/").casefold(), path.casefold()
    bare = path.rpartition("/")[2]
    for name in {path} if bare in shared else {path, bare}:
        before = r"[\w.-]" if "/" in name else r"[\w./-]"       # README.md is not the one in docs/README.md
        if re.search(rf"(?<!{before})(?:\./)?{re.escape(name)}(?![\w/-]|\.\w)", answer):
            return True
    return False


def verdict(settings: dict, counts: dict[tuple, Counter]) -> list[str]:
    """The rule as it was signed off: with fewer than CLEARLY more right answers there is no clear difference."""
    if settings["kind"] != "test":
        return ["These are practice questions, so there is no verdict."]

    def leads(model: str, one: str, other: str) -> tuple[int, int]:
        """How many more `one` has right, at the least and at the most: a broken answer could have been right."""
        lead = counts[model, one]["right"] - counts[model, other]["right"]
        return lead - counts[model, other]["broken"], lead + counts[model, one]["broken"]

    models = settings["models"]
    beaten = [model for model in models if leads(model, "C", "A")[0] >= CLEARLY]
    lines = [f"One setup beats another on a model only with at least {CLEARLY} more right answers.", ""]
    if beaten:
        lines.append(f"**H is rejected: C beats A on {' and '.join(beaten)}.**")
    elif all(leads(model, "C", "A")[1] < CLEARLY for model in models):
        lines.append("**H holds: C does not beat A on either model, so the plain search stays.**")
    else:
        lines.append("**There is no verdict on H: the broken answers could change it.**")
    for title, one, other, better in (("A against C", "A", "C", "was clearly better"),
                                      ("B against A, for which nothing was expected", "B", "A", "beats")):
        lines += ["", f"{title}:"]
        for model in models:
            least, most = leads(model, one, other)
            missing = [counts[model, setup]["broken"] for setup in (one, other)]
            if (least >= CLEARLY, least > -CLEARLY) != (most >= CLEARLY, most > -CLEARLY):
                said = (f"no verdict, {sum(missing)} answer{'s are' if sum(missing) != 1 else ' is'} missing "
                        f"({one} {missing[0]}, {other} {missing[1]})")
            elif -CLEARLY < least < CLEARLY:
                said = "no clear difference"
            else:
                ahead, behind = (one, other) if least > 0 else (other, one)
                said = f"{ahead} beats {behind}" if better == "beats" else f"{ahead} {better}"
            lines.append(f"- {model}: {said} ({one} {counts[model, one]['right']}, "
                         f"{other} {counts[model, other]['right']} right)")
    return lines


def _median(values: list, digits: str) -> str:
    values = [value for value in values if value is not None]
    return format(statistics.median(values), digits) if values else "-"


# -- the command -----------------------------------------------------------------------


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("run", help="ask the questions, or go on with them")
    one.add_argument("questions", type=Path)
    one.add_argument("--repo", type=Path, metavar="PATH", required=True)
    one.add_argument("--brief", type=Path, metavar="BRIEF.md", required=True)
    one.add_argument("--out", type=Path, metavar="FOLDER", required=True)
    one.add_argument("--kind", choices=("practice", "test"), default="practice")
    one.add_argument("--models", nargs="+", choices=MODELS, default=MODELS)
    one.add_argument("--setups", nargs="+", choices=SETUPS, default=SETUPS)
    one.add_argument("--config", type=Path, default=ROOT / "assistant.toml")
    # For the tests: tests/fake_llama_swap_tools.py, and a port where no benchmark runs.
    one.add_argument("--fake-server", help=argparse.SUPPRESS)
    one.add_argument("--bench-url", default="http://127.0.0.1:1234", help=argparse.SUPPRESS)
    two = commands.add_parser("blind", help="write the answers without their setup and model")
    three = commands.add_parser("score", help="count the scored answers")
    for command in (two, three):
        command.add_argument("folder", type=Path)
    three.add_argument("scores", type=Path)
    args = parser.parse_args(argv)
    if args.command == "run":
        args.models = [name for name in MODELS if name in args.models]       # always in the same order
        args.setups = [name for name in SETUPS if name in args.setups]
        if args.kind == "test" and (len(args.models), len(args.setups)) != (len(MODELS), len(SETUPS)):
            one.error("--kind test always runs all setups and both models")
        if not args.repo.is_dir():
            one.error(f"no such folder: {args.repo}")
    for file in [args.questions, args.brief, args.config] if args.command == "run" else \
            [args.scores] if args.command == "score" else []:
        if not file.is_file():
            parser.error(f"no such file: {file}")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "run":
        run(args)
    elif args.command == "blind":
        blind(args.folder)
    else:
        score(args.folder, args.scores)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")        # a file name the console cannot show must not end the run
    signal.signal(signal.SIGINT, signal.default_int_handler)        # a shell can have started this with it ignored
    for other in ("SIGTERM", "SIGBREAK"):           # Ctrl+Break, and closing the window, clean up as Ctrl+C does
        if hasattr(signal, other):
            signal.signal(getattr(signal, other), lambda *_: signal.raise_signal(signal.SIGINT))
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("Stopped and cleaned up. The same command goes on from here.")
