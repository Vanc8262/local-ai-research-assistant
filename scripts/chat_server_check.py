"""Checks the chat's model server on this PC: its locks, its settings and that it leaves nothing behind.

    python scripts/chat_server_check.py [--config assistant.toml] [--out FILE.md] [--only 5,8]

It loads the installed chat models and sends them a few short, harmless prompts. It takes a few minutes,
prints one line per check and exits 1 if any failed. Its config and logs go in a temporary folder that is
removed at the end. The benchmark's server is only asked whether it has a model loaded.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import random
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from collections.abc import Awaitable, Callable
from contextlib import suppress
from dataclasses import dataclass, field, replace
from pathlib import Path

import httpx
import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant import vault  # noqa: E402
from assistant.cards import load_cards  # noqa: E402
from assistant.chat.models import Catalog, ChatModel, find_models  # noqa: E402
from assistant.chat.server import ModelServer, ServerError  # noqa: E402
from assistant.config import ChatSettings, Settings, load_settings  # noqa: E402
from assistant.sysmon import gpu_snapshot, ram_snapshot  # noqa: E402

GEMMA, QWEN = "gemma-4-e4b", "qwen3.5-9b"
PASS, FAIL, INFO, SKIP = "PASS", "FAIL", "INFO", "SKIP"
FOREIGN = "http://example.test"
THINKING_TAGS = ("<think", "</think", "<|channel", "<channel|")     # reasoning that leaked into the answer
LONG_TOKENS = 16_000
CANCEL_AFTER_S = 1.5
NEXT_REPLY_S = 3.0
CLEARLY = 1.5               # how much longer a full read must take than check 7 allows the cancelled one
TAIL_LINES = 20             # of a log, shown when a model does not load
GONE_S = 15.0
GPU_SLACK_MB = 500
HOLD_READY_S = 360.0        # a server start and a model load in the second process
WORDS = """
time year people way day man thing woman life child world school state family student group country
problem hand part place case week company system program question work government number night point home
water room mother area money story fact month lot right study book eye job word business issue side kind
head house service friend father power hour game line end member law car city community name president
team minute idea body information back parent face others level office door health person art war history
party result change morning reason research girl guy moment air teacher force education
""".split()

Outcome = tuple[str, str] | None        # status and measured value; None adds no line


class Problem(Exception):
    """Something a check found. Its text is shown, so it never holds the key or a server's reply."""


class Results:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str, str]] = []

    def add(self, number: int | str, name: str, status: str, value: str) -> None:
        self.rows.append((str(number), name, status, value))
        print(f"{status}  {number:>2}  {name}: {value}", flush=True)

    async def attempt(self, number: int, name: str, check: Callable[[], Awaitable[Outcome]]) -> None:
        """Runs one check. One that raises has failed, and the rest still run."""
        try:
            outcome = await check()
        except Exception as error:
            outcome = FAIL, describe(error)
        if outcome:
            self.add(number, name, *outcome)

    @property
    def exit_code(self) -> int:
        return int(any(status == FAIL for _, _, status, _ in self.rows))

    def table(self) -> str:
        rows = sorted(self.rows, key=lambda row: int(row[0]) if row[0].isdigit() else 99)
        lines = ["| # | Check | Result | Measured |", "| --- | --- | --- | --- |"]
        lines += ["| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in rows]
        return "\n".join(lines) + "\n"


def describe(error: BaseException) -> str:
    """The error's type, and its text only where that is known to hold nothing private."""
    name = type(error).__name__
    return f"{name}: {error}" if isinstance(error, (Problem, ServerError)) else name


@dataclass
class Reply:
    content: str = ""
    reasoning: str = ""
    first_at: float | None = None       # perf_counter at the first text
    timings: dict = field(default_factory=dict)
    settings: dict = field(default_factory=dict)


class Check:
    def __init__(self, args: argparse.Namespace, settings: Settings, folder: Path, results: Results) -> None:
        self.args, self.settings, self.folder, self.results = args, settings, folder, results
        self.only: set[int] = args.only
        self.marker = f"marker{secrets.token_hex(4)}"
        self.marker_sent = False        # true once a prompt holding it was answered
        self.marker_error = ""
        self.logged: set[str] = set()   # models whose failed load has been shown
        self.catalog = Catalog({}, {})
        self.server: ModelServer | None = None
        self.keys: list[str] = []
        self.gpu_at_start: int | None = None

    # -- the run -------------------------------------------------------------------

    async def run(self) -> None:
        await self.check(0, "Node.js", self.node)
        self.catalog = installed_models(self.settings)
        await self.check(1, "Installed models", self.installed)
        if not self.only & set(range(2, 11)):
            return
        self.memory()
        if not self.models:
            self.results.add("-", "Before loading", FAIL, "neither chat model is installed")
            return
        if not await self.bench_is_idle():
            return
        first, last = self.models[0], self.models[-1]       # one after the other, so each loads once here
        phase = [(2, "No key on the server's port", self.no_key),
                 (3, "No key on the model's port", lambda: self.no_key_on_model(first)),
                 (4, "Foreign origin", lambda: self.foreign_origin(first)),
                 (5, f"Think on and off, {first.chat.label}", lambda: self.think(first)),
                 (6, "Settings per message", lambda: self.temperature(first))]
        if last is not first:
            phase.append((5, f"Think on and off, {last.chat.label}", lambda: self.think(last)))
        phase += [(7, "Cancel while reading a long prompt", lambda: self.cancel_reading(last)),
                  (9, "Marker word", lambda: self.send_marker(last))]
        await self.phase("main", self.settings.chat.idle_s, phase)
        await self.phase("idle", self.args.idle, [(8, "Unloads while being asked", self.unloads_when_idle)])
        await self.check(9, "Marker word", self.search_files)
        await self.check(10, "Kill the Python process", self.kill_the_app)

    async def check(self, number: int, name: str, check: Callable[[], Awaitable[Outcome]]) -> None:
        if number in self.only:
            await self.results.attempt(number, name, check)

    async def phase(self, name: str, idle_s: int, checks: list) -> None:
        """Runs the wanted checks with one server, which is stopped at the end."""
        checks = [check for check in checks if check[0] in self.only]
        if not checks:
            return
        self.server = self.new_server(self.folder / name, idle_s)
        self.keys.append(self.server.key)
        started = time.perf_counter()
        try:
            await self.server.start()       # one that fails or is interrupted has already cleaned up
        except Exception as error:
            self.results.add("-", "Server start", FAIL, describe(error))
            for number, label, _ in checks:
                if number != 9:             # search_files gives that line
                    self.results.add(number, label, SKIP, "the server did not start")
            return
        try:
            self.results.add("-", "Server start", INFO, seconds(started))
            for number, label, check in checks:
                await self.results.attempt(number, label, check)
        finally:
            await self.stop()

    def new_server(self, data_dir: Path, idle_s: int) -> ModelServer:
        return new_server(self.args, self.settings, self.catalog, data_dir, idle_s)

    async def stop(self) -> None:
        try:
            loaded = await self.server.loaded()
        except Exception:
            loaded = None                   # a dead server has nothing loaded
        started = time.perf_counter()
        try:
            await self.server.stop()
        except Exception as error:
            self.results.add("-", "Server stop", FAIL, describe(error))
            return
        self.results.add("-", "Server stop", INFO, f"{seconds(started)}, with {loaded or 'no model'} loaded")

    # -- before loading ----------------------------------------------------------------

    @property
    def models(self) -> list[ChatModel]:
        return [self.catalog.models[name] for name in (GEMMA, QWEN) if name in self.catalog.models]

    @property
    def smaller(self) -> ChatModel:
        return min(self.models, key=lambda model: model.path.stat().st_size)

    async def node(self) -> Outcome:
        node = shutil.which("node")
        if not node:
            return INFO, "not installed"
        done = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=20)
        return INFO, done.stdout.strip() or "installed, but it did not say its version"

    async def installed(self) -> Outcome:
        found = []
        for name in (GEMMA, QWEN):
            model = self.catalog.models.get(name)
            if not model:
                found.append(f"{name}: {self.catalog.missing.get(name, 'no model card')}")
                continue
            source = "the vault" if model.path.is_relative_to(self.settings.vault_dir) else \
                str(self.settings.chat.models_dir)
            draft = "" if not (model.chat.draft or model.card.draft) else \
                ", draft found" if model.draft else ", draft NOT found"
            found.append(f"{name}: from {source}{draft}")
        return PASS if len(self.models) == 2 else FAIL, "; ".join(found)

    def memory(self) -> None:
        gpu = gpu_snapshot()
        self.gpu_at_start = gpu and gpu["vram_used_mb"]
        card = "not readable"
        if gpu:
            card = f"{gpu['vram_free_mb']} MB of {gpu['vram_total_mb']} MB ({gpu['gpu']})"
        self.results.add("-", "Free memory before loading", INFO,
                         f"RAM {ram_snapshot()['ram_available_mb']} MB; graphics card {card}")

    async def bench_is_idle(self) -> bool:
        """The rule the app itself uses before a load, asked once up front."""
        url = httpx.URL(self.args.bench_url)
        started = time.perf_counter()
        try:
            socket.create_connection((url.host, url.port), timeout=10).close()
            self.results.add("-", f"Connection to {url.host}:{url.port}", INFO, "something listens there")
        except OSError as error:
            self.results.add("-", f"Connection to {url.host}:{url.port}", INFO,
                             f"{type(error).__name__} after {seconds(started)}")
        try:
            await self.new_server(self.folder / "main", 60)._refuse_if_bench_is_busy()
        except ServerError as error:
            self.results.add("-", "Before loading", FAIL, f"Stopped, nothing was loaded. {error}")
            return False
        return True

    # -- asking --------------------------------------------------------------------------

    def client(self, base_url: str, key: bool = True) -> httpx.AsyncClient:
        headers = {"Authorization": f"Bearer {self.server.key}"} if key else {}
        return httpx.AsyncClient(base_url=base_url, headers=headers, trust_env=False,
                                 timeout=httpx.Timeout(120.0, connect=10.0))

    @property
    def root(self) -> str:
        return self.server.base_url.removesuffix("/v1")

    async def load(self, model: ChatModel) -> None:
        try:
            took = await self.server.ensure(model.id)
        except ServerError as error:
            if error.code in ("load_failed", "server_down") and model.id not in self.logged:
                self.logged.add(model.id)
                await self.show_logs()
            raise
        if took:
            self.results.add("-", f"Load {model.chat.label}", INFO, f"{took:.1f} s")

    async def show_logs(self) -> None:
        """Printed now, because the folder is removed. llama-server's own output, which says why a model did
        not load, is also in the file, but between llama-swap's lines, which can push it out of the tail."""
        hidden = {**dict.fromkeys(self.keys, "<key>"), self.marker: "<marker>"}
        print_tail("llama-swap.log", read_log(self.server.chat.data_dir), hidden)
        text = ""
        with suppress(httpx.HTTPError):     # the stream stays open, so it is read until it falls quiet
            async with self.client(self.root) as client, \
                    client.stream("GET", "/logs/stream/upstream", timeout=2.0) as response:
                if response.status_code == 200:
                    async for part in response.aiter_text():
                        text += part
        print_tail("the model server's output", text, hidden)

    async def ask(self, model: ChatModel, text: str, *, think: bool = False, max_tokens: int = 48,
                  on_first: Callable[[], Awaitable[None]] | None = None, **sampling: float) -> Reply:
        """One streamed reply, asked for as the app will."""
        body = {"model": model.id, "messages": [{"role": "user", "content": text}], "stream": True,
                "stream_options": {"include_usage": True}, "max_tokens": max_tokens,
                **model.body(think), **sampling}
        reply = Reply()
        async with self.client(self.root) as client, \
                client.stream("POST", "/v1/chat/completions", json=body) as response:
            if response.status_code != 200:
                raise Problem(f"a chat request was answered with HTTP {response.status_code}")
            async for line in response.aiter_lines():
                if not line.startswith("data: {"):
                    continue
                chunk = json.loads(line[6:])
                if "error" in chunk:
                    raise Problem("the reply ended in an error")
                for choice in chunk.get("choices", []):
                    content = choice["delta"].get("content") or ""
                    reasoning = choice["delta"].get("reasoning_content") or ""
                    reply.content += content
                    reply.reasoning += reasoning
                    if (content or reasoning) and reply.first_at is None:
                        reply.first_at = time.perf_counter()
                        if on_first:
                            await on_first()
                reply.timings = chunk.get("timings") or reply.timings
                reply.settings = chunk.get("generation_settings") or \
                    (chunk.get("__verbose") or {}).get("generation_settings") or reply.settings
        if reply.first_at is None:
            raise Problem("the reply was empty")
        self.marker_sent |= self.marker in text
        return reply

    def model_process(self) -> tuple[psutil.Process, int]:
        """The llama-server that runs now and its port, from the ports this run's programs listen on."""
        first = self.settings.chat.first_model_port
        ours = range(first, first + len(self.catalog.models))
        found = []
        for process in psutil.Process().children(recursive=True):
            with suppress(psutil.Error):
                # psutil renamed this in 6.0
                connections = getattr(process, "net_connections", None) or process.connections
                ports = {c.laddr.port for c in connections(kind="tcp") if c.status == psutil.CONN_LISTEN}
                found += [(process, port) for port in ports if port in ours]
        if len(found) != 1:
            raise Problem(f"expected one model process listening from port {first} on, found {len(found)}")
        return found[0]

    # -- the checks ------------------------------------------------------------------------

    async def no_key(self) -> Outcome:
        return await self.locked(self.root, [("GET", "/v1/models"), ("GET", "/running")], "/running")

    async def no_key_on_model(self, model: ChatModel) -> Outcome:
        await self.load(model)
        _, port = self.model_process()
        status, value = await self.locked(f"http://127.0.0.1:{port}",
                                          [("GET", "/props"), ("POST", "/v1/chat/completions")], "/props")
        return status, f"port {port}: {value}"

    async def locked(self, url: str, doors: list[tuple[str, str]], open_with_key: str) -> tuple[str, str]:
        """401 on every door without the key. One is also opened with it, or a 401 would prove little."""
        body = {"messages": [{"role": "user", "content": "Say hello."}], "max_tokens": 1}
        said = {}
        async with self.client(url, key=False) as client:
            for method, path in doors:
                response = await client.request(method, path, json=body if method == "POST" else None)
                said[path] = response.status_code
        async with self.client(url) as client:
            with_key = (await client.get(open_with_key)).status_code
        ok = set(said.values()) == {401} and with_key == 200
        return PASS if ok else FAIL, ", ".join(f"{path} {code}" for path, code in said.items()) + \
            f"; with the key {open_with_key} {with_key}"

    async def foreign_origin(self, model: ChatModel) -> Outcome:
        """The header is what would let another site's page read an answer. llama-server allows every origin
        by itself, so this asks once a model is loaded, also for replies that come from llama-server."""
        await self.load(model)
        _, port = self.model_process()
        header = "access-control-allow-origin"
        own = f"http://127.0.0.1:{self.settings.chat.port}"
        preflight = {"Access-Control-Request-Method": "POST",
                     "Access-Control-Request-Headers": "authorization, content-type"}
        body = {"model": model.id, "messages": [{"role": "user", "content": "Say hello."}], "stream": True,
                "max_tokens": 8, **model.body(False)}
        chat, props = "/v1/chat/completions", f"/upstream/{model.id}/props"
        asks = [("GET", "/v1/models", {200}, {}, None), ("OPTIONS", chat, {200, 204}, preflight, None),
                ("POST", chat, {200}, {}, body), ("GET", props, {200}, {}, None)]
        said, problems = [], []
        async with self.client(self.root) as client:
            for method, path, expected, extra, sent in asks:
                response = await client.request(method, path, json=sent, headers={"Origin": FOREIGN, **extra})
                name, value = f"{method} {path}", response.headers.get(header)
                said.append(f"{name} {response.status_code}")
                if response.status_code not in expected:
                    problems.append(f"{name} was answered with HTTP {response.status_code}")
                if value is not None:
                    problems.append(f"{name} allows {value}")
            ours = (await client.get("/v1/models", headers={"Origin": own})).headers.get(header)
        if ours != own:
            problems.append("the app's own origin did not get its header")
        async with self.client(f"http://127.0.0.1:{port}", key=False) as client:
            direct = await client.get("/props", headers={"Origin": FOREIGN})
        if direct.status_code != 401:
            problems.append("llama-server's port answered without the key")
        value = (f"asked as {FOREIGN}: {', '.join(said)}; the app's own origin gets {ours or 'none'}; "
                 f"llama-server's port {port} without the key: {direct.status_code}, "
                 f"allow-origin {direct.headers.get(header) or 'none'}")
        if problems:
            return FAIL, f"{', '.join(problems)}; {value}"
        return PASS, f"no allow-origin header for the foreign origin; {value}"

    async def think(self, model: ChatModel) -> Outcome:
        await self.load(model)
        process, _ = self.model_process()
        question = ("Pens cost 2 euros for 3. What do 12 pens and a 5 euro notebook cost together? "
                    f"Answer in one short sentence that ends with the word {self.marker}.")
        on = await self.ask(model, question, think=True, max_tokens=300)
        off = await self.ask(model, question, max_tokens=60)
        after, _ = self.model_process()
        problems = []
        if not on.reasoning:
            problems.append("no reasoning with Think on")
        if off.reasoning:
            problems.append("reasoning with Think off")
        if not off.content.strip():
            problems.append("no answer with Think off")
        if any(tag in reply.content for reply in (on, off) for tag in THINKING_TAGS):
            problems.append("thinking tags in the answer")
        if after != process:
            problems.append("the model process changed")
        draft_ok, draft = self.draft(model, process, [on, off])
        if not draft_ok:
            problems.append("the draft model was not passed on")
        value = (f"reasoning {len(on.reasoning)} characters on, {len(off.reasoning)} off; "
                 f"process {process.pid} before, {after.pid} after{draft}")
        return (FAIL, f"{', '.join(problems)}; {value}") if problems else (PASS, value)

    def draft(self, model: ChatModel, process: psutil.Process, replies: list[Reply]) -> tuple[bool, str]:
        """Whether llama-server was given the draft file itself, not its path with quotes around it."""
        if not model.draft:
            wanted = model.chat.draft or model.card.draft
            return True, "; draft file NOT found, so none in use" if wanted else ""
        arguments = process.cmdline()
        given = arguments[arguments.index("--model-draft") + 1] if "--model-draft" in arguments[:-1] else ""
        counts = [reply.timings.get("draft_n") for reply in replies]
        drafted = "not reported" if counts == [None, None] else f"{counts[0]} on, {counts[1]} off"
        return bool(given) and Path(given) == model.draft and Path(given).is_file(), \
            f"; draft argument {given or 'missing'}, draft_n {drafted}"

    async def temperature(self, model: ChatModel) -> Outcome:
        await self.load(model)
        _, port = self.model_process()
        seen: dict[float, list[float]] = {}
        for sent in (0.37, 0.83):           # two values that no model card uses
            values = seen[sent] = []

            async def look() -> None:
                values.extend(await self.slot_temperatures(port))

            reply = await self.ask(model, f"Name three colours, then write {self.marker}.", on_first=look,
                                   temperature=sent)
            if not values:
                await look()                # some builds show a slot's settings only after the reply
            if isinstance(reply.settings.get("temperature"), (int, float)):
                values.append(reply.settings["temperature"])
        value = "; ".join(f"sent {sent}, saw {', '.join(f'{v:.2f}' for v in values) or 'nothing'}"
                          for sent, values in seen.items())
        if any(not math.isclose(v, sent, abs_tol=0.005) for sent, values in seen.items() for v in values):
            return FAIL, value              # one wrong value counts, whatever else could not be seen
        if not all(seen.values()):
            return INFO, f"not visible ({value})"
        return PASS, value

    async def slot_temperatures(self, port: int) -> list[float]:
        async with self.client(f"http://127.0.0.1:{port}") as client:
            response = await client.get("/slots")
        slots = response.json() if response.status_code == 200 else []
        found = [(slot.get("params") or slot).get("temperature") for slot in slots]
        return [value for value in found if isinstance(value, (int, float))]

    async def cancel_reading(self, model: ChatModel) -> Outcome:
        await self.load(model)
        _, port = self.model_process()
        prompt, size = await self.long_prompt(port, "cancelled")
        answered = asyncio.Event()

        async def on_first() -> None:
            answered.set()

        reading = asyncio.create_task(self.ask(model, prompt, on_first=on_first))
        await asyncio.wait({reading}, timeout=CANCEL_AFTER_S)
        if reading.done() and reading.exception():
            raise reading.exception()
        cancelled = time.perf_counter()
        reading.cancel()
        await asyncio.wait({reading})
        reply = await self.ask(model, f"Say hello, then write {self.marker}.", max_tokens=16)
        took = reply.first_at - cancelled
        value = f"{size}, cancelled after {CANCEL_AFTER_S} s, the next reply began {took:.2f} s later"
        if answered.is_set():
            return INFO, f"inconclusive, the answer had begun before the cancel; {value}"
        if took > NEXT_REPLY_S:
            return FAIL, value
        # A quick next reply only shows the cancel worked if reading to the end would have held it up.
        prompt, _ = await self.long_prompt(port, "uncancelled")
        started = time.perf_counter()
        full = (await self.ask(model, prompt, max_tokens=16)).first_at - started
        value += f"; a similar prompt left to finish took {full:.2f} s"
        if full < CLEARLY * (CANCEL_AFTER_S + NEXT_REPLY_S):
            return INFO, f"inconclusive, reading takes too little time to tell; {value}"
        return PASS, value

    async def long_prompt(self, port: int, which: str) -> tuple[str, str]:
        """About LONG_TOKENS of varied words, cut to size by the model's own count where it gives one."""
        rng = random.Random(f"{self.marker} {which}")     # other words, so nothing is cached
        words = [rng.choice(WORDS) for _ in range(LONG_TOKENS)]
        async with self.client(f"http://127.0.0.1:{port}") as client:
            response = await client.post("/tokenize", json={"content": " ".join(words)})
        count = len(response.json().get("tokens", [])) if response.status_code == 200 else 0
        if count:
            words = words[:LONG_TOKENS * len(words) // count]
        text = f"{self.marker} {' '.join(words)}\n\nHow many different words are above?"
        return text, f"about {min(count, LONG_TOKENS)} tokens" if count else f"{len(words)} words"

    async def unloads_when_idle(self) -> Outcome:
        model, idle = self.smaller, self.args.idle
        await self.load(model)
        process, _ = self.model_process()
        await self.ask(model, f"Say hello, then write {self.marker}.", max_tokens=16)
        since, asked = time.perf_counter(), 0
        while (waited := time.perf_counter() - since) < 3 * idle:
            await asyncio.sleep(idle / 12)
            asked += 1
            if await self.server.loaded() is None:
                waited = time.perf_counter() - since
                break
        else:
            return FAIL, f"still loaded {waited:.0f} s after the last request, asked {asked} times"
        gone = await wait_until(lambda: not process.is_running(), 10)
        ok = gone and 0.95 * idle <= waited <= 1.5 * idle
        return PASS if ok else FAIL, (f"unloaded {waited:.1f} s after the last request (idle time {idle} s), "
                                      f"asked {asked} times; its process {'ended' if gone else 'is still there'}")

    async def send_marker(self, model: ChatModel) -> Outcome:
        """Only when no other check has sent it. The line comes from search_files."""
        if not self.marker_sent:
            try:
                await self.load(model)
                await self.ask(model, f"Repeat this word: {self.marker}", max_tokens=16)
            except Exception as error:
                self.marker_error = describe(error)
        return None

    async def search_files(self) -> Outcome:
        """After the servers have stopped, so their logs are complete."""
        if not self.marker_sent:
            why = f" ({self.marker_error})" if self.marker_error else ""
            raise Problem(f"no prompt with the marker word was answered{why}")
        files = [path for path in sorted(self.folder.rglob("*")) if path.is_file()]
        logs = [path for path in files if path.name == "llama-swap.log"]
        if not logs:
            raise Problem("there is no llama-swap.log to search")
        found = []
        for path in files:
            data = path.read_bytes()
            found += [f"{what} in {path.name}" for what, words in (("the marker word", [self.marker]),
                                                                    ("the key", self.keys))
                      if any(word.encode() in data for word in words)]
        sizes = [path.stat().st_size for path in logs]
        if not all(sizes):
            found.append("a llama-swap.log is empty")
        return FAIL if found else PASS, (", ".join(found) or "neither the marker word nor the key found") + \
            f"; searched {len(files)} files, the logs hold {sum(sizes)} bytes"

    async def kill_the_app(self) -> Outcome:
        """A second Python process stands in for the app, and is ended with no chance to clean up."""
        command = [sys.executable, str(Path(__file__).resolve()), "--config", str(self.args.config),
                   "--bench-url", self.args.bench_url, "--hold", str(self.folder / "killed"),
                   "--hold-model", self.smaller.id]
        if self.args.fake_server:
            command += ["--fake-server", self.args.fake_server]
        app = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, text=True)
        family = [psutil.Process(app.pid)]
        try:
            try:
                said = await asyncio.wait_for(asyncio.to_thread(app.stdout.readline), HOLD_READY_S)
            finally:
                with suppress(psutil.Error):
                    family += family[0].children(recursive=True)
            word, _, rest = said.strip().partition(" ")
            if word != "ready":
                with suppress(asyncio.TimeoutError):
                    print(await asyncio.wait_for(asyncio.to_thread(app.stdout.read), 30), end="", flush=True)
                raise Problem(f"the second process did not load the model: {rest or 'it said nothing'}")
            # In a venv on Windows, sys.executable only starts the real Python, so it says its own id.
            python = next(process for process in family if process.pid == int(rest))
            models = len(family) - family.index(python) - 1
            started = time.perf_counter()
            python.kill()
            gone = await wait_until(lambda: not self.left(family), GONE_S)
            took = seconds(started)
            left = len(self.left(family))
            remaining = max(0.0, GONE_S - (time.perf_counter() - started))
            freed = await wait_until(self.gpu_is_back, remaining)
        finally:
            app.kill()
            for process in family:          # all from the process started above; psutil spares a reused id
                with suppress(psutil.Error):
                    process.kill()
            await asyncio.to_thread(app.wait)
            app.stdin.close()
            app.stdout.close()
            psutil.wait_procs(family[1:], timeout=10)
        used = (gpu_snapshot() or {}).get("vram_used_mb")
        card = "graphics memory not readable" if used is None or self.gpu_at_start is None else \
            f"graphics memory in use {self.gpu_at_start} MB at the start, {used} MB now"
        ending = f"all gone after {took}" if gone else f"{left} left after {GONE_S:.0f} s, ended by this script"
        value = f"{models} processes under it, {ending}; {card}"
        if sys.platform != "win32":
            return INFO, f"only Windows ends them with the app; {value}"
        return PASS if gone and freed else FAIL, value

    def left(self, family: list[psutil.Process]) -> list[psutil.Process]:
        """What still runs of the killed process's family, or with this run's ports on its command line."""
        chat = self.settings.chat
        ports = {str(chat.first_model_port + n) for n in range(len(self.catalog.models))}
        found = {process for process in family if alive(process)}
        for process in psutil.process_iter():
            with suppress(psutil.Error):
                name = process.name().lower()
                if not name.startswith(("llama-swap", "llama-server")):
                    continue
                words = process.cmdline()
                if f"127.0.0.1:{chat.server_port}" in words or \
                        any(flag == "--port" and port in ports for flag, port in zip(words, words[1:])):
                    found.add(process)
        return list(found)

    def gpu_is_back(self) -> bool:
        used = (gpu_snapshot() or {}).get("vram_used_mb")
        return used is not None and self.gpu_at_start is not None and used <= self.gpu_at_start + GPU_SLACK_MB


def alive(process: psutil.Process) -> bool:
    try:
        return process.is_running() and process.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def seconds(started: float) -> str:
    return f"{time.perf_counter() - started:.2f} s"


async def wait_until(condition: Callable[[], bool], limit_s: float) -> bool:
    deadline = time.monotonic() + limit_s
    while not condition():
        if time.monotonic() >= deadline:
            return False
        await asyncio.sleep(0.25)
    return True


def read_log(data_dir: Path) -> str:
    try:
        return (data_dir / "llama-swap.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def print_tail(name: str, text: str, hidden: dict[str, str]) -> None:
    """The last lines of a log, with the words that must not be shown replaced."""
    for word, shown in hidden.items():
        text = text.replace(word, shown)
    print(f"--- {name}, last {TAIL_LINES} lines ---")
    for line in text.splitlines()[-TAIL_LINES:]:
        print(f"    {line}")
    print("---", flush=True)


def installed_models(settings: Settings) -> Catalog:
    return find_models(load_cards(ROOT / "model_cards"), settings.vault_dir,
                       vault.read_manifest(settings.vault_dir), settings.chat.models_dir)


def new_server(args: argparse.Namespace, settings: Settings, catalog: Catalog, data_dir: Path,
               idle_s: int) -> ModelServer:
    chat: ChatSettings = replace(settings.chat, data_dir=data_dir, idle_s=idle_s)
    command = [sys.executable, args.fake_server] if args.fake_server else None
    return ModelServer(catalog.models, chat, command=command, bench_url=args.bench_url)


async def hold(args: argparse.Namespace, settings: Settings) -> None:
    """The process that check 10 kills: loads one model, says so and waits. Ends when its parent does."""
    server = new_server(args, settings, installed_models(settings), args.hold, settings.chat.idle_s)
    try:
        await server.start()
        await server.ensure(args.hold_model)
        print(f"ready {psutil.Process().pid}", flush=True)
        await asyncio.to_thread(sys.stdin.read)
    except Exception as error:
        print(f"failed {describe(error)}", flush=True)
        print_tail("llama-swap.log", read_log(args.hold), {server.key: "<key>"})
    finally:
        await server.stop()


def remove(folder: Path) -> bool:
    """Windows can hold a log for a moment after its program has ended."""
    for _ in range(20):
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            return True
        time.sleep(0.5)
    return False


def parse_only(text: str) -> set[int]:
    numbers = {int(part) for part in text.split(",")}
    if not numbers <= set(range(11)):
        raise ValueError
    return numbers


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=ROOT / "assistant.toml")
    parser.add_argument("--out", type=Path, help="also write the results here, as a Markdown table")
    parser.add_argument("--only", type=parse_only, default=set(range(11)), metavar="5,8",
                        help="run only these checks, 0 to 10")
    # For trying the script with no model: tests/fake_llama_swap_full.py, and a shorter wait in check 8.
    parser.add_argument("--fake-server", help=argparse.SUPPRESS)
    parser.add_argument("--bench-url", default="http://127.0.0.1:1234", help=argparse.SUPPRESS)
    parser.add_argument("--idle", type=int, default=60, help=argparse.SUPPRESS)
    # Used by check 10 to start its second process.
    parser.add_argument("--hold", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--hold-model", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not args.config.is_file():
        parser.error(f"no such file: {args.config}")
    if args.out and not args.out.resolve().parent.is_dir():
        parser.error(f"no such folder: {args.out.resolve().parent}")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    settings = load_settings(args.config)
    if args.hold:
        asyncio.run(hold(args, settings))
        return 0
    results = Results()
    folder = Path(tempfile.mkdtemp(prefix="chat-server-check-"))
    try:
        try:
            asyncio.run(Check(args, settings, folder, results).run())
        except Exception as error:
            results.add("-", "The script itself", FAIL, describe(error))
        except BaseException:       # Ctrl+C: what is missing from the table must not pass for checked
            results.add("-", "The run", FAIL, "interrupted before it finished; checks not listed did not run")
            raise
    finally:
        if not remove(folder):
            results.add("-", "Temporary folder", FAIL, f"could not be removed: {folder}")
        if args.out:
            args.out.write_text(results.table(), encoding="utf-8")
    return results.exit_code


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")        # a folder name the console cannot show must not end the run
    sys.exit(main())
