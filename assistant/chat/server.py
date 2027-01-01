"""The chat's own llama-swap: starts it, asks it to load models, and stops it.

It runs apart from the bench's server, behind a key made for this start. The key travels by environment
only. Nothing here may put it in a file, a command line or an error.
"""
from __future__ import annotations

import asyncio
import ctypes
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
from contextlib import suppress
from pathlib import Path
from urllib.parse import quote

import httpx
import psutil

from .. import vault
from ..config import ChatSettings
from .models import ChatModel, server_config

LLAMA_CPP = Path.home() / "tools" / "llama.cpp"     # where scripts/install_llama_cpp.ps1 puts llama-server
SECRET_ENDINGS = ("_API_KEY", "_TOKEN", "_KEY")     # environment names the model server has no use for
# llama-server reads these as flags. Set for another use, they could write prompts to a log or add tools.
FLAG_PREFIXES = ("LLAMA_ARG_", "LLAMA_LOG_")
LOCAL_ADDRESSES = ("127.0.0.1", "0.0.0.0", "::1", "::")     # where a listener can be reached from this PC
PORT_WAIT_S = 10.0      # an app that is closing frees its page's port before its llama-swap has ended
START_S = 30.0          # for llama-swap itself; it loads no model at start
LOAD_S = 300.0          # as healthCheckTimeout in its config
STOP_S = 10.0
LOG, FAILED_LOG = "llama-swap.log", "llama-swap-failed.log"
GIVE_UP_S = 1.0         # how long a cancelled load waits to hear that it was given up
MESSAGES = {
    "bench_busy": "The benchmark's server has a model loaded. Close it, then try again.",
    "bench_unknown": "Could not tell whether the benchmark is using the graphics card. Close its server window, "
                     "then try again.",
    "port_taken": "Another program is using port {port}. Close it, then start the app again.",
    "not_installed": "llama-swap or llama.cpp was not found. The README's \"Model server\" section shows how to "
                     "install them.",
    "load_failed": "{label} did not load. Details are in llama-swap.log.",
    "model_stopped": "The model stopped answering.",
    "server_down": "The model server is not running. Details are in llama-swap.log. Start the app again.",
}


# For the model server's own port, whose likely holder is ours: only Windows ends it with a killed app.
LEFT_BEHIND = ("The model server's port {port} is in use, perhaps by a llama-swap left from the last run. "
               "End llama-swap, then start the chat again.")


class ServerError(RuntimeError):
    """Something the page tells the user. `code` is a key of MESSAGES."""

    def __init__(self, code: str, text: str | None = None, **names: object) -> None:
        super().__init__((text or MESSAGES[code]).format(**names))
        self.code = code


class ModelsNotChanged(ServerError):
    """change_models() failed: the first error's code and text, and what that leaves."""

    def __init__(self, error: ServerError, works: bool, log: str) -> None:
        super().__init__(error.code, "{error}", error=error)
        self.works = works          # the models before are offered again
        self.log = log              # the file that says why, "" when there is none


class ModelServer:
    """One llama-swap child. The caller runs one load or reply at a time."""

    def __init__(self, models: dict[str, ChatModel], chat: ChatSettings, *, command: list[str] | None = None,
                 bench_url: str = "http://127.0.0.1:1234", transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.models = models
        self.chat = chat
        self.key = secrets.token_urlsafe(32)
        self._command = command         # what to run instead of the installed llama-swap
        self._bench_url = bench_url
        self._transport = transport
        self._child: subprocess.Popen | None = None
        self._job: int | None = None    # Windows: see _end_with_this_process
        self._changing = asyncio.Lock()     # held while the child is started or ended
        self._giving_up: asyncio.Task | None = None     # the unload after a load that was not waited for

    @property
    def base_url(self) -> str:
        return f"{self._root}/v1"

    @property
    def _root(self) -> str:
        return f"http://127.0.0.1:{self.chat.server_port}"

    # -- starting and stopping ---------------------------------------------------

    async def start(self) -> None:
        """Returns once the server answers. Loads no model."""
        async with self._changing:
            if self._child:
                raise RuntimeError("the model server was already started")
            deadline = time.monotonic() + PORT_WAIT_S
            while await asyncio.to_thread(_port_answers, self.chat.server_port):
                if time.monotonic() >= deadline:
                    raise ServerError("port_taken", LEFT_BEHIND, port=self.chat.server_port)
                await asyncio.sleep(0.1)
            try:
                child = self._child = self._launch()
            except OSError as error:
                raise ServerError("server_down") from error
        try:
            try:
                self._job = _end_with_this_process(child)
            except OSError as error:
                raise ServerError("server_down") from error
            await self._wait_until_up(child)
        except BaseException:
            with suppress(Exception):       # the reason start() failed matters more
                await self._stop(child)
            raise

    async def stop(self) -> None:
        """Ends the server and its model, and returns when they are gone. Harmless when nothing runs.
        During start(), that one then fails."""
        await self._stop()

    async def change_models(self, models: dict[str, ChatModel]) -> None:
        """Starts again with other models, which takes the loaded one off the graphics card. When that fails, it
        starts again with the ones before, and raises ModelsNotChanged."""
        before = self.models
        await self.stop()
        self.models = models
        try:
            await self.start()
        except Exception as exc:
            error = exc if isinstance(exc, ServerError) else ServerError("server_down")
            self.models = before
            log = await asyncio.to_thread(self._keep_log) if error.code == "server_down" else ""
            works = False
            with suppress(ServerError):
                await self.start()
                works = True
            raise ModelsNotChanged(error, works, log) from exc
        except BaseException:           # the app closes
            self.models = before
            raise

    def _keep_log(self) -> str:
        """Puts the log of a failed start aside, because the next start empties it. Returns the file it is in."""
        folder = self.chat.data_dir
        try:
            vault.patiently(lambda: (folder / LOG).replace(folder / FAILED_LOG))
        except OSError:
            return ""
        return FAILED_LOG

    async def _stop(self, only: subprocess.Popen | None = None) -> None:
        """Ends the child, or nothing if it is no longer `only`. Cancelling this does not stop the work, and
        the next call waits for it."""
        async def end() -> None:
            async with self._changing:
                if self._child and only in (None, self._child):
                    job, self._job = self._job, None        # a job can be closed only once
                    await asyncio.to_thread(_stop_tree, self._child, job)
                    self._child = None

        await asyncio.shield(asyncio.create_task(end()))

    def _launch(self) -> subprocess.Popen:
        command, env = self._program()
        config = server_config(self.models, self.chat)
        self.chat.data_dir.mkdir(parents=True, exist_ok=True)
        config_path = self.chat.data_dir / "llama-swap.yaml"
        config_path.write_text(config, encoding="utf-8")
        command += ["-config", str(config_path), "-listen", f"127.0.0.1:{self.chat.server_port}"]
        with open(self.chat.data_dir / LOG, "wb") as log:
            # A console of its own (hidden), so Ctrl+C in the app's window reaches only the app, which
            # then stops this child in order.
            return subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=log,
                                    stderr=subprocess.STDOUT, start_new_session=True,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def _program(self) -> tuple[list[str], dict[str, str]]:
        """What to run and its environment: this one without secrets, plus the key and llama-server's path."""
        env = {name: value for name, value in os.environ.items()
               if not name.upper().endswith(SECRET_ENDINGS) and not name.upper().startswith(FLAG_PREFIXES)}
        env["LLAMA_API_KEY"] = self.key
        if self._command:
            env.setdefault("LLAMA_SERVER", "llama-server")      # the config does not load without a value
            return list(self._command), env
        swap, llama_server = _find_llama_swap(), _find_llama_server()
        if not swap or not llama_server:
            raise ServerError("not_installed")
        env["LLAMA_SERVER"] = str(llama_server)
        env["PATH"] = os.pathsep.join([str(llama_server.parent), env.get("PATH", "")])     # its CUDA DLLs
        return [swap], env

    async def _wait_until_up(self, child: subprocess.Popen) -> None:
        deadline = time.monotonic() + START_S
        async with self._client() as client:
            while time.monotonic() < deadline:
                try:
                    up = (await client.get("/health")).status_code == 200
                except httpx.HTTPError:
                    up = False
                if up:
                    async with self._changing:      # a stop() under way ends first
                        pass
                if child.poll() is not None:        # also when another program answered in its place
                    break
                if up:
                    return
                await asyncio.sleep(0.05)
        raise ServerError("server_down")

    # -- models --------------------------------------------------------------------

    async def loaded(self) -> str | None:
        """The id of the model that is ready to answer."""
        async with self._client() as client:
            try:
                rows = await _running(client)
            except (httpx.HTTPError, ValueError):
                raise ServerError("server_down") from None
        return next((row["model"] for row in rows if row.get("state") == "ready"), None)

    async def ensure(self, model_id: str) -> float:
        """Loads the model unless it is loaded. Returns the seconds that took. When it is cancelled or
        fails, the load is given up."""
        label = self.models[model_id].chat.label
        if self._giving_up:
            await asyncio.shield(self._giving_up)       # or it would unload the model asked for now
        if await self.loaded() == model_id:
            return 0.0
        await self._refuse_if_bench_is_busy()
        started = time.perf_counter()
        async with self._client() as client:
            try:
                response = await client.get(f"/upstream/{quote(model_id, safe='')}/health",
                                            timeout=httpx.Timeout(LOAD_S, connect=10.0))
                ok = response.status_code == 200
            except (httpx.HTTPError, asyncio.CancelledError) as error:
                # llama-swap goes on loading when the request ends, so it has to be told.
                self._giving_up = asyncio.create_task(self._give_up_load())
                if isinstance(error, asyncio.CancelledError):
                    # Stop must feel immediate. The unload goes on, and the next ensure() waits for it.
                    await asyncio.wait({self._giving_up}, timeout=GIVE_UP_S)
                    raise
                await asyncio.shield(self._giving_up)
                ok = False
        if not ok:
            async with self._changing:      # a stop() under way ends first
                pass
            await self.loaded()             # "server_down" when the server is gone: not the model's fault
            raise ServerError("load_failed", label=label)
        return time.perf_counter() - started

    async def unload(self) -> None:
        async with self._client() as client:
            try:
                ok = (await client.post("/api/models/unload", timeout=60.0)).status_code == 200
            except httpx.HTTPError:
                ok = False
        if not ok:
            raise ServerError("server_down")

    async def _give_up_load(self) -> None:
        with suppress(ServerError):
            await self.unload()

    async def _refuse_if_bench_is_busy(self) -> None:
        """Two models do not fit the graphics card, and a benchmark run must not be disturbed."""
        if await asyncio.to_thread(_listens, httpx.URL(self._bench_url).port) is False:
            return                          # the bench's server is off
        async with httpx.AsyncClient(base_url=self._bench_url, trust_env=False, timeout=10.0,
                                     transport=self._transport) as client:      # without our key
            try:
                rows = await _running(client)
            except httpx.ConnectError:
                return                      # refused: the bench's server is off after all
            except (httpx.HTTPError, ValueError):
                raise ServerError("bench_unknown") from None
        if rows:
            raise ServerError("bench_busy")

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self._root, headers={"Authorization": f"Bearer {self.key}"},
                                 trust_env=False, timeout=10.0, transport=self._transport)


async def _running(client: httpx.AsyncClient) -> list[dict]:
    """The models a llama-swap holds, in any state. ValueError when the answer is not that list."""
    response = await client.get("/running")
    body = response.json() if response.status_code == 200 else None
    rows = body.get("running") if isinstance(body, dict) else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) and isinstance(row.get("model"), str)
                                             for row in rows):
        raise ValueError("not a list of running models")
    return rows


def _listens(port: int) -> bool | None:
    """Whether a program on this PC listens on the port, found without connecting: Windows takes 2 seconds to
    refuse a connection. None when the system does not say. Can take some milliseconds."""
    try:
        return any(c.status == psutil.CONN_LISTEN and c.laddr.port == port and c.laddr.ip in LOCAL_ADDRESSES
                   for c in psutil.net_connections(kind="tcp"))
    except Exception:       # AccessDenied, or whatever else psutil meets: the caller then connects instead
        return None


def _port_answers(port: int) -> bool:
    if _listens(port) is False:
        return False
    try:
        socket.create_connection(("127.0.0.1", port), timeout=5).close()
    except OSError:
        return False
    return True


# -- finding the programs: the places scripts/start_llama_swap.ps1 looks ---------------


def _find_llama_swap() -> str | None:
    found = shutil.which("llama-swap")
    if found or not os.environ.get("LOCALAPPDATA"):
        return found
    packages = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "WinGet" / "Packages"
    return next((str(path) for path in sorted(packages.rglob("llama-swap.exe"))), None)


def _find_llama_server() -> Path | None:
    try:
        folder = (LLAMA_CPP / "current.txt").read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError):
        return None
    path = Path(folder) / "llama-server.exe"
    return path if folder and path.is_file() else None


# -- ending the child ---------------------------------------------------------------


def _stop_tree(child: subprocess.Popen, job: int | None) -> None:
    """Ends the child, and any model process it leaves behind."""
    try:
        models = psutil.Process(child.pid).children(recursive=True)
    except psutil.Error:
        models = []
    # Windows denies ending a process that is already ending, hence the suppressed errors.
    if job:
        _close_job(job)         # ends them all
    else:
        with suppress(OSError):
            child.terminate()
    try:
        child.wait(STOP_S)
    except subprocess.TimeoutExpired:
        with suppress(OSError):
            child.kill()
        child.wait()
    _, left = psutil.wait_procs(models, timeout=STOP_S if job else 0)
    for process in left:
        with suppress(psutil.Error):
            process.kill()
    psutil.wait_procs(left, timeout=STOP_S)


class _JobLimits(ctypes.Structure):
    """JOBOBJECT_EXTENDED_LIMIT_INFORMATION, in fixed-size types so its layout can be tested anywhere."""
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", ctypes.c_uint32),
        ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", ctypes.c_uint32), ("Affinity", ctypes.c_size_t),
        ("PriorityClass", ctypes.c_uint32), ("SchedulingClass", ctypes.c_uint32),
        ("IoInfo", ctypes.c_uint64 * 6),
        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


KILL_ON_JOB_CLOSE = 0x2000          # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
PROCESS_MEMORY = 0x100              # JOB_OBJECT_LIMIT_PROCESS_MEMORY
EXTENDED_LIMITS = 9                 # JobObjectExtendedLimitInformation


def _kernel32():
    """kernel32 with 64-bit handles declared; ctypes would otherwise cut them to 32 bits."""
    dll = ctypes.WinDLL("kernel32", use_last_error=True)
    handle, flag = ctypes.c_void_p, ctypes.c_int
    for name, arguments, result in (
        ("CreateJobObjectW", (ctypes.c_void_p, ctypes.c_wchar_p), handle),
        ("SetInformationJobObject", (handle, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32), flag),
        ("AssignProcessToJobObject", (handle, handle), flag),
        ("CloseHandle", (handle,), flag),
    ):
        function = getattr(dll, name)
        function.argtypes, function.restype = arguments, result
    return dll


def _end_with_this_process(child: subprocess.Popen, memory_mb: int | None = None) -> int | None:
    """On Windows, puts the child in a job that Windows ends when this process does, even in a crash, so
    the model leaves the graphics card. With `memory_mb`, the child can also have no more memory than that.
    Returns the job's handle. OSError when that fails."""
    if sys.platform != "win32":
        return None
    dll = _kernel32()
    job = dll.CreateJobObjectW(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    limits = _JobLimits(LimitFlags=KILL_ON_JOB_CLOSE)
    if memory_mb:
        limits.LimitFlags |= PROCESS_MEMORY
        limits.ProcessMemoryLimit = memory_mb * 1024**2
    if not (dll.SetInformationJobObject(job, EXTENDED_LIMITS, ctypes.byref(limits), ctypes.sizeof(limits))
            and dll.AssignProcessToJobObject(job, int(child._handle))):
        error = ctypes.WinError(ctypes.get_last_error())
        dll.CloseHandle(job)
        raise error
    return job


def _close_job(job: int) -> None:
    """Closing the only handle ends every process in the job."""
    _kernel32().CloseHandle(job)
