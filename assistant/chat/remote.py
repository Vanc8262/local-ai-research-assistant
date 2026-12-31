"""The switch for phone and laptop: runs Tailscale Serve while it is on, and opens the outside door in locks.py
only while Tailscale says that everything is as it should be.

Serve runs in the foreground as our child, so its setting ends with the child, and the child with the app. Other
Serve and Funnel settings are Van's: they are read, never changed. What Tailscale's program prints is not passed
on, because it holds the account and this PC's name; only an address it asks to open is.
"""
from __future__ import annotations

import asyncio
import ctypes
import hashlib
import json
import logging
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Coroutine
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TypeVar

from ..config import ChatSettings
from ..manifest import REPO_ROOT
from .engine import WENT_WRONG, Refused
from .locks import Locks
from .server import SECRET_ENDINGS, _end_with_this_process, _stop_tree
from .store import Store

INSTALLED = Path(r"C:\Program Files\Tailscale\tailscale.exe")
WISH, ACCOUNT = "remote", "remote_account"      # the names of our settings in the store
RETRY_S = (10.0, 30.0, 60.0)    # the last one again and again
CHECK_S = 30.0          # while on
POLL_S = 1.0            # while Serve starts
ASK_S = 10.0            # for one question to Tailscale's program
START_S = 30.0          # for Serve to show up
LINK_S = 600.0          # the same, once Tailscale has asked Van to open an address
LEAVE_S = 5.0           # for the Serve we ended just before to be gone from Tailscale's list
SHORTCUT_S = 60.0
SHORTCUT = "Local chat.lnk"
SCRIPT = REPO_ROOT / "scripts" / "make_shortcut.ps1"
# Whole only when something follows it: what is read can end in the middle.
LINK = re.compile(r"https://login\.tailscale\.com/[\w/?=&.%~+-]+(?=\s)", re.ASCII)
NAME = re.compile(r"(?:[a-z0-9-]+\.)+ts\.net")
AGAIN = " The app tries again by itself."
RENAMED = ("This PC's name in Tailscale changed, and its address with it. Open the new address on your devices and "
           "pair them again.")
MESSAGES = {
    "not_installed": "Tailscale is not installed on this PC. Install it from https://tailscale.com/download and "
                     "sign in." + AGAIN,
    "not_running": "Tailscale is not running. Open Tailscale from the Start menu." + AGAIN,
    "other_user": "Another Windows user on this PC is using Tailscale. Sign that user out of Windows first." + AGAIN,
    "disconnected": "Tailscale is disconnected on this PC. Open Tailscale and connect." + AGAIN,
    "connecting": "Tailscale is still connecting." + AGAIN,
    "signed_out": "This PC is signed out of Tailscale. Open Tailscale and sign in." + AGAIN,
    "not_approved": "This PC is waiting for approval in Tailscale. Approve it at "
                    "https://login.tailscale.com/admin/machines." + AGAIN,
    "tagged": "Tailscale lists this PC under a tag, not under your account. Sign in to Tailscale on this PC with "
              "your own account." + AGAIN,
    "no_certificates": "HTTPS certificates are off in Tailscale. Turn on MagicDNS and HTTPS Certificates at "
                       "https://login.tailscale.com/admin/dns." + AGAIN,
    "permission": "Tailscale asks for your permission first. Open {link} and allow it. The app then goes on by "
                  "itself.",
    "occupied": "Another Tailscale Serve setting already uses port 443 on this PC. Turn that one off first."
                + AGAIN + " To see it, run this in PowerShell: tailscale serve status",
    "funnel": "Tailscale Funnel is on for this PC, which can make a page public. Turn Funnel off first."
               + AGAIN + " To see it, run this in PowerShell: tailscale funnel status",
    "refused": "Tailscale did not start Serve. Check in Tailscale for an update." + AGAIN,
    "slow": "Tailscale took too long to start Serve. If this stays, restart Tailscale." + AGAIN,
    "ended": "Tailscale stopped Serve. If this stays, restart Tailscale." + AGAIN,
    "no_answer": "Tailscale did not answer. If this stays, restart Tailscale." + AGAIN,
    "unreadable": "The app could not read Tailscale's answer. Check in Tailscale for an update." + AGAIN,
    "renamed": RENAMED + AGAIN,
    "other_account": "This PC is now signed in to Tailscale with another account. If that is right, turn this off "
                     "and on again.",
    "failed": WENT_WRONG + AGAIN,
}
NOT_SAVED = ("Access is off now, but the app could not save that. It may turn on again the next time the chat "
             "starts.")
NOT_WINDOWS = "The app can only start by itself on Windows."
NO_SHORTCUT = "The app could not change what starts with Windows. Nothing else was changed."

T = TypeVar("T")

log = logging.getLogger(__name__)


class _Problem(Exception):
    """Why the door is closed. `code` is a key of MESSAGES, and the exception's own text is just that."""

    def __init__(self, code: str, link: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.message = MESSAGES[code].format(link=link)


@dataclass(frozen=True)
class _Found:
    """What Tailscale says when nothing is wrong with it."""
    host: str = field(repr=False)
    login: str = field(repr=False)
    key_expires: str | None
    certificates: bool
    serving: bool = False       # our Serve is there


Run = Callable[[list[str], int], subprocess.Popen]


class Remote:
    """The switch. Everything but close() returns at once; one task does the work while it is on."""

    def __init__(self, chat: ChatSettings, store: Store, locks: Locks, run: Run | None = None) -> None:
        self.store = store
        self.locks = locks
        self._target = f"http://127.0.0.1:{chat.port}"
        self._run = run or _tailscale       # starts Tailscale's program with these arguments and this stderr
        self._wanted = store.get_setting(WISH) == "on"
        self._state = "off"
        self._message: str | None = None
        self._found: _Found | None = None       # while on
        self._opened = ""           # the name the door last opened for since the switch was turned on
        self._awake: threading.Event | None = None      # while on: see _stay_awake
        self._keeping: asyncio.Task | None = None
        self._tasks: set[asyncio.Task] = set()      # that one, and all that still ends a Serve
        self._ending: asyncio.Task | None = None        # the last Serve's end
        self._one = asyncio.Lock()          # held while a Serve of ours can run
        self._try_now = asyncio.Event()
        self._shortcut = asyncio.Lock()     # held while the shortcut is made or removed
        self._closing = False

    def state(self) -> dict:
        """For the desktop's page only: it holds the address and the code."""
        found, code = self._found, self.locks.code
        return {"state": self._state, "wanted": self._wanted, "message": self._message,
                "address": f"https://{found.host}" if found else None,
                "key_expires": found.key_expires if found else None,
                "code": {"code": code.code, "expires_at": code.expires_at} if code else None,
                "starts_with_windows": starts_with_windows()}

    def start(self) -> None:
        """At the start of the app: on again if it was on."""
        if self._wanted and not self._keeping and not self._closing:
            self._show("starting")
            self._keeping = asyncio.create_task(self._keep())
            self._remember(self._keeping)

    def _remember(self, task: asyncio.Task) -> None:
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def turn_on(self) -> None:
        """Again while there is a problem: tries now."""
        self.store.set_setting(WISH, "on")
        self._wanted = True
        if self._state in ("off", "problem"):
            self.store.set_setting(ACCOUNT, "")     # Van's yes to the account of this moment
        if self._state == "problem":
            self._show("starting")
            self._try_now.set()
        self.start()

    def turn_off(self) -> None:
        """Ends every outside connection before it returns, also when it cannot save the wish: then it raises
        Refused. Serve ends a moment later."""
        self._wanted = False
        self._opened = ""
        self._end()
        try:
            self.store.set_setting(WISH, "off")
        except sqlite3.Error:
            raise Refused("not_saved", NOT_SAVED) from None

    async def close(self) -> None:
        """The app closes. Returns when Serve has ended. The next start turns it on again."""
        self._closing = True
        self._end()
        if self._tasks:
            await asyncio.wait(self._tasks)

    def _end(self) -> None:
        self._shut()
        self._show("off")
        if self._keeping:
            self._keeping.cancel()      # only once: a second time would cut its tidying short
            self._keeping = None

    def _show(self, state: str, message: str | None = None) -> None:
        self._state, self._message = state, message

    # The work

    async def _keep(self) -> None:
        async with self._one:
            if self._ending:        # a task that was cancelled leaves its Serve still ending
                await asyncio.wait({self._ending})
            tries = 0
            while True:
                began = time.monotonic()
                try:
                    await self._serve()
                except Exception as exc:
                    if not isinstance(exc, _Problem):
                        log.error("%s in phone and laptop access", type(exc).__name__)     # never its text
                    self._fail(exc)
                if time.monotonic() - began > CHECK_S + START_S:      # it ran for a while
                    tries = 0
                await self._pause(RETRY_S[min(tries, len(RETRY_S) - 1)])
                tries += 1

    async def _pause(self, seconds: float) -> None:
        with suppress(TimeoutError):
            async with asyncio.timeout(seconds):
                await self._try_now.wait()
        self._try_now.clear()

    async def _serve(self) -> None:
        """Runs Serve, with the door open while all is well. Ends only with an error."""
        deadline = time.monotonic() + LEAVE_S
        while (found := await self._look()).serving:        # ours of a moment ago, or somebody else's to the same port
            if time.monotonic() >= deadline:
                raise _Problem("occupied")
            await asyncio.sleep(POLL_S)
        try:
            serve = _Serve(self._run(["serve", "--https=443", self._target], subprocess.STDOUT))
        except OSError:
            raise _Problem("refused") from None
        try:
            found = await self._until_served(serve, found.certificates)
            self._open(found)
            while True:
                await serve.outlive(asyncio.sleep(CHECK_S), "ended")
                now = await serve.outlive(self._look(found.host), "ended")
                if not now.certificates:
                    raise _Problem("no_certificates")
                if not now.serving:
                    raise _Problem("ended")
                self._found = now
        except Exception as exc:
            self._fail(exc)         # before the wait below
            raise
        finally:
            self._ending = asyncio.create_task(asyncio.to_thread(serve.end))
            self._remember(self._ending)        # it goes on when we are cancelled here
            await asyncio.shield(self._ending)

    def _fail(self, exc: Exception) -> None:
        self._shut()
        self._show("problem", (exc if isinstance(exc, _Problem) else _Problem("failed")).message)

    async def _until_served(self, serve: _Serve, certificates: bool) -> _Found:
        """Tailscale's program can wait for Van to allow something, with or without saying so."""
        began = time.monotonic()
        while True:
            why = "refused" if certificates else "no_certificates"
            found = await serve.outlive(self._look(), why)
            if found.serving and found.certificates:
                return found
            certificates = found.certificates
            if serve.link:
                self._show("problem", _Problem("permission", serve.link).message)
            elif not certificates:
                self._show("problem", _Problem("no_certificates").message)
            if time.monotonic() - began > (LINK_S if serve.link else START_S):
                raise _Problem("slow" if certificates else "no_certificates")
            await serve.outlive(asyncio.sleep(POLL_S), why)

    def _open(self, found: _Found) -> None:
        if self._closing or not self._wanted:
            return
        self.store.set_setting(ACCOUNT, _hash(found.login))
        self.locks.open_door(found.host, found.login)
        self._found = found
        self._awake = threading.Event()
        threading.Thread(target=_stay_awake, args=(self._awake,), daemon=True).start()
        self._opened = self._opened or found.host
        self._show("on", RENAMED if found.host != self._opened else None)       # until the switch is turned off

    def _shut(self) -> None:
        self.locks.close_door()
        self._found = None
        if self._awake:
            self._awake.set()
            self._awake = None

    # Asking Tailscale

    async def _look(self, host: str | None = None) -> _Found:
        """Reads the account and the Serve settings. _Problem when one of them keeps the door closed, or when this
        PC's name is not `host` any more."""
        found = _read_status(await self._ask(["status", "--json"], "not_running"))
        if self.store.get_setting(ACCOUNT) not in (None, "", _hash(found.login)):
            raise _Problem("other_account")
        if host not in (None, found.host):
            raise _Problem("renamed")
        serving = _read_serve(await self._ask(["serve", "status", "--json"], "no_answer"), found.host, self._target)
        return _Found(found.host, found.login, found.key_expires, found.certificates, serving)

    async def _ask(self, args: list[str], failed: str) -> object:
        """The JSON that Tailscale's program prints. `failed` is the problem when it ends with an error."""
        try:
            child = self._run(args, subprocess.DEVNULL)
        except FileNotFoundError:
            raise _Problem("not_installed") from None
        except OSError:
            raise _Problem("no_answer") from None
        try:
            text = await _output(child, ASK_S)
        except subprocess.TimeoutExpired:
            raise _Problem("no_answer") from None
        try:
            return json.loads(text)
        except (ValueError, RecursionError):
            raise _Problem(failed if child.returncode else "unreadable") from None

    # Starting with Windows

    async def start_with_windows(self, on: bool) -> None:
        """Makes or removes the shortcut in the Startup folder. Refused when that does not work."""
        if starts_with_windows() is None:
            raise Refused("not_windows", NOT_WINDOWS)
        async with self._shortcut:
            try:
                if on:
                    script = _make_shortcut()
                    await _output(script, SHORTCUT_S)
                    done = script.returncode == 0
                else:
                    (_startup_folder() / SHORTCUT).unlink(missing_ok=True)
                    done = True
            except (OSError, subprocess.TimeoutExpired):
                done = False
        if not done:
            raise Refused("no_shortcut", NO_SHORTCUT)


class _Serve:
    """The running `tailscale serve`. Two threads wait for what it prints and for its end, so its pipe never
    fills up and its end is known at once."""

    def __init__(self, child: subprocess.Popen) -> None:
        self.link = ""          # the address Tailscale asks to open
        self._ended = asyncio.Event()
        self._child = child
        self._loop = asyncio.get_running_loop()
        try:
            # A job of its own: the model server's ends each time the models change.
            self._job = _end_with_this_process(child)
        except OSError:
            _stop_tree(child, None)
            raise
        reader = threading.Thread(target=self._read, daemon=True)
        reader.start()
        threading.Thread(target=self._wait, args=(reader,), daemon=True).start()

    def _read(self) -> None:
        text = ""
        with suppress(OSError, ValueError), self._child.stdout as pipe:
            while True:
                part = pipe.read1(4096)
                text = (text + (part.decode("utf-8", "replace") if part else "\n"))[-8192:]
                if links := LINK.findall(text):
                    self._tell(setattr, self, "link", links[-1])
                if not part:
                    return

    def _wait(self, reader: threading.Thread) -> None:
        self._child.wait()
        reader.join(1)          # its last words can hold the link
        self._tell(self._ended.set)

    def _tell(self, function: Callable, *args: object) -> None:
        with suppress(RuntimeError):        # the app has ended meanwhile
            self._loop.call_soon_threadsafe(function, *args)

    async def outlive(self, work: Coroutine[object, object, T], why: str) -> T:
        """The work's result. When Serve ends first, the work is cancelled and `why` is the problem."""
        task, ended = asyncio.create_task(work), asyncio.create_task(self._ended.wait())
        try:
            await asyncio.wait({task, ended}, return_when=asyncio.FIRST_COMPLETED)
        finally:
            ended.cancel()
            task.cancel()       # nothing happens when it is done
            await asyncio.wait({task})
        if self._ended.is_set():
            if not task.cancelled():
                task.exception()        # or asyncio reports it as lost
            raise _Problem("permission", self.link) if self.link and why != "ended" else _Problem(why)
        return task.result()

    def end(self) -> None:
        """Returns when it is gone, which can take some seconds. Call it once."""
        _stop_tree(self._child, self._job)


# -- Tailscale's program -------------------------------------------------------------


def _tailscale(args: list[str], stderr: int) -> subprocess.Popen:
    """Starts it without a window. FileNotFoundError when it is not installed."""
    program = INSTALLED if INSTALLED.is_file() else _on_path("tailscale")
    if program is None:
        raise FileNotFoundError
    return _launch([str(program), *args], stderr)


def _on_path(name: str) -> Path | None:
    """Not shutil.which: on Windows that looks in the current folder first, which can hold anything."""
    here = Path.cwd()
    folders = [Path(folder) for folder in os.environ.get("PATH", "").split(os.pathsep)]
    files = [folder / (f"{name}.exe" if sys.platform == "win32" else name) for folder in folders
             if folder.is_absolute() and folder != here]
    return next((file for file in files if file.is_file()), None)


def _launch(command: list[str], stderr: int) -> subprocess.Popen:
    """With a hidden console of its own, so Ctrl+C in the app's window reaches only the app."""
    # PSModulePath: PowerShell 7 puts its own modules there, which break the PowerShell 5.1 that Windows has.
    env = {name: value for name, value in os.environ.items()
           if not name.upper().endswith(SECRET_ENDINGS) and name.upper() != "PSMODULEPATH"}
    return subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=stderr,
                            start_new_session=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


async def _output(child: subprocess.Popen, limit: float) -> bytes:
    """What it prints until it ends. It never outlives this: TimeoutExpired after `limit` seconds."""
    def read() -> bytes:
        try:
            return child.communicate(timeout=limit)[0]
        except subprocess.TimeoutExpired:
            child.kill()
            with suppress(subprocess.TimeoutExpired):
                child.communicate(timeout=1)
            raise

    try:
        return await asyncio.to_thread(read)
    finally:
        if child.poll() is None:        # we were cancelled
            with suppress(OSError):
                child.kill()


def _hash(login: str) -> str:
    return hashlib.sha256(login.encode()).hexdigest()


# -- reading its JSON: only here. A key that is missing or of another kind never opens the door ---------


def _read_status(status: object) -> _Found:
    """From `tailscale status --json`."""
    status = _table(status)
    match status.get("BackendState"):
        case "Running":
            pass
        case "Stopped":
            raise _Problem("disconnected")
        case "Starting":
            raise _Problem("connecting")
        case "NeedsLogin":
            raise _Problem("signed_out")
        case "NeedsMachineAuth":
            raise _Problem("not_approved")
        case "NoState":
            raise _Problem("not_running")
        case "InUseOtherUser":
            raise _Problem("other_user")
        case _:
            raise _Problem("unreadable")
    me = _table(status.get("Self"))
    if me.get("Expired"):
        raise _Problem("signed_out")
    login = _table(_table(status.get("User")).get(str(me.get("UserID")))).get("LoginName")
    if me.get("Tags") or login == "tagged-devices":
        raise _Problem("tagged")
    host = me.get("DNSName")
    host = host.lower().removesuffix(".") if isinstance(host, str) else ""
    if not NAME.fullmatch(host) or not isinstance(login, str) or not re.fullmatch(r"[!-~]+", login):
        raise _Problem("unreadable")
    domains = status.get("CertDomains")
    certificates = isinstance(domains, list) and host in [str(name).lower().removesuffix(".") for name in domains]
    return _Found(host, login, _date(me.get("KeyExpiry")), certificates)


def _date(value: object) -> str | None:
    """None when the key never expires, which is a missing date or one in the year 1."""
    try:
        date = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return date.isoformat(timespec="seconds") if date.year > 1 and date.tzinfo else None


def _read_serve(config: object, host: str, target: str) -> bool:
    """From `tailscale serve status --json`: whether our Serve is there. _Problem when Funnel is on for this name,
    or when port 443 is somebody else's."""
    config = _table(config)
    sessions = [_table(session) for session in _table(config.get("Foreground")).values()]
    for part in (config, *sessions):
        for address, on in _table(part.get("AllowFunnel")).items():
            if on is not False and address.lower().rpartition(":")[0].removesuffix(".") == host:
                raise _Problem("funnel")
    if _uses_443(config):
        raise _Problem("occupied")
    users = [session for session in sessions if _uses_443(session)]
    if not users:
        return False
    if len(users) > 1 or not _is_ours(users[0], host, target):
        raise _Problem("occupied")
    return True


def _uses_443(part: dict) -> bool:
    return "443" in _table(part.get("TCP")) or any(address.endswith(":443") for address in _table(part.get("Web")))


def _is_ours(session: dict, host: str, target: str) -> bool:
    port = _table(_table(session.get("TCP")).get("443"))
    web = {address.lower(): site for address, site in _table(session.get("Web")).items()}
    handlers = _table(_table(web.get(f"{host}:443")).get("Handlers"))
    return (port.get("HTTPS") is True and list(web) == [f"{host}:443"] and list(handlers) == ["/"]
            and _table(handlers["/"]).get("Proxy") in (target, f"{target}/"))


def _table(value: object) -> dict:
    """Go leaves out what is empty, or writes null."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise _Problem("unreadable")
    return value


# -- Windows -------------------------------------------------------------------------

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001


def _stay_awake(done: threading.Event) -> None:
    """On a thread of its own: Windows keeps the wish only as long as the thread that made it. The screen may
    turn off."""
    if not _set_execution_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED):
        log.warning("Windows did not agree to keep this PC awake. It may go to sleep while access is on.")
    done.wait()
    _set_execution_state(ES_CONTINUOUS)


def _set_execution_state(flags: int) -> bool:
    """False when Windows refuses."""
    if sys.platform == "win32":
        function = ctypes.WinDLL("kernel32").SetThreadExecutionState
        function.argtypes, function.restype = (ctypes.c_uint32,), ctypes.c_uint32
        return function(flags) != 0
    return True


def _startup_folder() -> Path | None:
    """Asked of Windows, because it can be moved. None outside Windows."""
    if sys.platform != "win32":
        return None
    path = ctypes.create_unicode_buffer(260)
    failed = ctypes.WinDLL("shell32").SHGetFolderPathW(None, 7, None, 0, path)      # CSIDL_STARTUP
    return None if failed else Path(path.value)


def starts_with_windows() -> bool | None:
    """None where it cannot be set."""
    folder = _startup_folder()
    return (folder / SHORTCUT).is_file() if folder else None


def _make_shortcut() -> subprocess.Popen:
    program = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0",
                           "powershell.exe")
    return _launch([program, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), "-Startup"],
                   subprocess.DEVNULL)
