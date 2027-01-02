"""`python -m assistant app`: starts the model server and the page, and ends both in order."""
from __future__ import annotations

import asyncio
import ctypes
import importlib.util
import json
import logging
import os
import re
import signal
import socket
import sqlite3
import sys
import threading
import time
import webbrowser
from collections.abc import Callable, Coroutine, Iterator
from contextlib import AsyncExitStack, contextmanager, suppress
from functools import partial
from pathlib import Path

import httpx
import psutil

from .. import vault
from ..cards import load_cards
from ..config import ChatSettings
from ..manifest import REPO_ROOT
from .add_model import Adder, Places
from .drafter import Drafter
from .engine import Engine
from .models import Catalog, find_models
from .outside import Outside
from .pick_folder import FolderWindow
from .projects import Projects
from .server import ModelServer, ServerError
from .store import Store, StoreError

PAGE_DIR = REPO_ROOT / "chat_ui" / "dist"
PACKAGES = ("fastapi", "uvicorn", "pypdf", "cryptography")
CLOSE_S = 5         # how long open connections get to end
STARTING_S = 10     # how long a second start waits for the first one's answer before it says that it waits
WAIT_S = 90         # and how long in all, which is more than the model server's start may take
PORT_WAIT_S = 10    # for a taken port: how long a first start gets to write app.json, or an ending app to free it
WAITING = "The chat is still starting. Its page opens when it is ready."
STILL_STARTING = "The chat is still starting, and takes longer than it should. Try again in a minute."
NO_BROWSER = "Your browser did not open. To sign in, run the same command again in another window."

log = logging.getLogger(__name__)


def cmd_app(settings, args) -> int:
    from_shortcut = getattr(args, "from_shortcut", False)
    try:
        problem = _start_and_run(settings, from_shortcut, open_page=not getattr(args, "no_page", False))
    except Exception as exc:
        if from_shortcut:       # the type only: the text can quote a chat
            message_box(f"The chat stopped with an unexpected error ({type(exc).__name__}).")
        raise
    if problem is None:
        return 0
    print(problem)
    if from_shortcut:           # its window closes at once, taking the text with it
        text = problem.removeprefix("app: ")
        if re.match(r"[a-z]+ ", text):      # a sentence, not a file's name
            text = text[0].upper() + text[1:]
        message_box(text, information=problem == STILL_STARTING)
    return 1


def message_box(text: str, information: bool = False) -> None:
    """Returns once the box is closed. Nothing outside Windows."""
    if sys.platform == "win32":
        icon = 0x40 if information else 0x10        # MB_ICONINFORMATION or MB_ICONERROR
        flags = icon | 0x10000                      # MB_SETFOREGROUND: our own window is minimised
        ctypes.windll.user32.MessageBoxW(None, text, "Local chat", flags)


def _start_and_run(settings, from_shortcut: bool, open_page: bool) -> str | None:
    """Runs until Ctrl+C. Returns why it could not, or None. Without `open_page` no browser opens, also when the
    app runs already."""
    if any(importlib.util.find_spec(name) is None for name in PACKAGES):
        return 'app: packages are missing. Run: pip install -e ".[app]"'
    chat = settings.chat
    try:
        if link := _wait_for_link(chat, open_page):
            return _open_running_app(link, open_page)
        if from_shortcut and not (PAGE_DIR / "index.html").is_file():     # nothing to open
            from .api import BUILD
            return f"app: the page is not built yet. In the project folder, run: {BUILD}"
        taken = _take_port(chat, open_page)            # before the store: opening that ends another app's replies
        if isinstance(taken, str):
            return _open_running_app(taken, open_page)
        with taken as sock:
            asyncio.run(_run(chat, _catalog(settings), sock, partial(_adder, settings), open_page))
    except _StillStarting:
        return STILL_STARTING if open_page else None
    except (ServerError, StoreError, _BadModels) as exc:
        return f"app: {exc}"
    except sqlite3.Error as exc:            # SQLite's own words, such as "file is not a database"
        return f"app: the chats in {chat.data_dir} could not be opened: {exc}."
    except OSError as exc:
        reason = exc.strerror or "the system gave no reason"
        return (f"app: {exc.filename or chat.data_dir} could not be opened or written: {reason}. "
                "If it is on an encrypted drive, open that drive first.")
    return None


def _open_running_app(link: str, open_page: bool) -> None:
    if not open_page:
        print("Chat is already running.")
        return
    print("Chat is already running. Opening it in your browser.")
    if not _browser_opens(link):
        print(NO_BROWSER)


def _browser_opens(link: str) -> bool:
    """May take as long as the browser runs, depending on the system."""
    try:
        return webbrowser.open(link)
    except (webbrowser.Error, OSError):
        return False


class _BadModels(Exception):
    """The vault's manifest or the model cards' folder cannot be read."""


class _StillStarting(Exception):
    """Another start of this app holds the port and does not answer yet."""


def _catalog(settings) -> Catalog:
    broken: dict[str, str] = {}
    try:
        catalog = find_models(load_cards(REPO_ROOT / "model_cards", broken), settings.vault_dir,
                              vault.read_manifest(settings.vault_dir), settings.chat.models_dir)
    except (OSError, ValueError, KeyError) as exc:
        raise _BadModels(vault.printable(exc)) from None
    for name, problem in broken.items():        # one broken card must not stop the other models
        name = vault.printable(name)
        catalog.missing[name] = f"its card cannot be used: {vault.printable(problem)}"
        catalog.labels[name] = name
    return catalog


def _adder(settings, engine: Engine) -> Adder:
    places = Places(settings.vault_dir, REPO_ROOT / "vault.toml", REPO_ROOT / "model_cards",
                    settings.chat.models_dir, settings.runs_dir)
    return Adder(engine, places, partial(_catalog, settings))


async def _run(chat: ChatSettings, catalog: Catalog, sock: socket.socket,
               make_adder: Callable[[Engine], Adder], open_page: bool = True) -> None:
    """Runs until Ctrl+C."""
    from .api import BUILD, create_app      # here, because they need the optional packages
    from .locks import Locks
    from .remote import Remote

    address = f"127.0.0.1:{chat.port}"
    app_file = _app_file(chat)
    stop = asyncio.Event()
    with _set_on_signal(stop), _errors_without_text(stop):
        async with AsyncExitStack() as ending:      # runs what it holds from the last to the first, whatever fails
            store = Store(chat.data_dir / "chat.db")
            ending.callback(store.close)
            outside = Outside(store)        # one for both, so that what it knows of GitHub is the same for both
            ending.push_async_callback(outside.close)
            server = ModelServer(catalog.models, chat)
            projects = Projects(store, chat.data_dir, outside)
            engine = Engine(store, server, catalog, chat, projects, outside)
            locks = Locks(store, frozenset({address}), frozenset({f"http://{address}"}))
            adder = make_adder(engine)
            remote = Remote(chat, store, locks)
            window = FolderWindow()
            web = _web_server(create_app(engine, store, locks, adder, remote, projects, Drafter(engine, store), window,
                                         PAGE_DIR))
            serving: asyncio.Task | None = None

            async def web_ended() -> None:
                if serving:
                    await asyncio.wait({serving})

            ending.push_async_callback(web_ended)
            ending.push_async_callback(projects.close)  # ends the requests that wait for a project's files
            ending.push_async_callback(server.stop)
            ending.push_async_callback(engine.close)    # ends the replies, and with them the open streams
            ending.push_async_callback(adder.close)     # first: it can be starting the model server again
            ending.callback(locks.close)
            ending.callback(window.close)
            ending.callback(setattr, web, "should_exit", True)
            ending.push_async_callback(remote.close)    # Tailscale stops sending before nobody answers

            # Before the slow part, so a second start finds this one. It waits at the port, which is open already.
            # Removed first at the end: once the port is free, the file can be the next app's.
            ending.callback(app_file.unlink, missing_ok=True)
            _write_app_file(app_file, f"http://{address}", locks.control)
            await _unless(stop, server.start())
            if stop.is_set():
                return
            serving = asyncio.create_task(web.serve(sockets=[sock]))
            while not web.started and not serving.done():
                await asyncio.sleep(0.02)
            if not serving.done():
                remote.start()      # waits for nothing
                print(f"Chat is running. Press Ctrl+C to stop it.\nhttp://{address}", flush=True)
                if not (PAGE_DIR / "index.html").is_file():
                    print(f"The page is not built yet. Run this, then start the app again:\n{BUILD}", flush=True)
                if open_page:       # the link is never printed: terminals are logged
                    opening = asyncio.create_task(_open_browser(locks.new_link()))
                    ending.callback(opening.cancel)
                await _unless(stop, asyncio.wait({serving}))
            if serving.done():
                serving.result()


async def _open_browser(link: str) -> None:
    """On a daemon thread, which can block without holding up the end of the app."""
    loop, opened = asyncio.get_running_loop(), asyncio.Event()
    result = []

    def work() -> None:
        result.append(_browser_opens(link))
        with suppress(RuntimeError):        # the app has ended meanwhile
            loop.call_soon_threadsafe(opened.set)

    threading.Thread(target=work, daemon=True).start()
    await opened.wait()
    if not result[0]:
        print(NO_BROWSER, flush=True)


def _web_server(app):
    import uvicorn

    class WebServer(uvicorn.Server):
        @contextmanager
        def capture_signals(self) -> Iterator[None]:
            """uvicorn's own version repeats the signal when it ends, which would cut our way out short."""
            yield

    return WebServer(uvicorn.Config(
        app, access_log=False,          # it would hold the link's token
        log_config=None, log_level="warning", lifespan="off", ws="none", http="h11", workers=1,
        proxy_headers=False, server_header=False, timeout_graceful_shutdown=CLOSE_S))


@contextmanager
def _errors_without_text(stop: asyncio.Event) -> Iterator[None]:
    """What uvicorn and asyncio report goes to the terminal as the error's name only: its text can quote a
    prompt. uvicorn's warnings are dropped, because any website can cause them with a WebSocket or a malformed
    request, and so is all it says about connections it cuts at the end."""
    def report(exc: BaseException | None) -> None:
        if not isinstance(exc, (ConnectionError, asyncio.CancelledError)):      # a browser left, or we are closing
            log.error("%s in the app", type(exc).__name__ if exc else "An error")

    def from_uvicorn(record: logging.LogRecord) -> bool:
        if record.levelno >= logging.ERROR and not stop.is_set():
            report(record.exc_info[1] if record.exc_info else None)
        return False

    loop, logger = asyncio.get_running_loop(), logging.getLogger("uvicorn.error")
    before = loop.get_exception_handler()
    loop.set_exception_handler(lambda _, context: report(context.get("exception")))
    logger.addFilter(from_uvicorn)
    try:
        yield
    finally:
        logger.removeFilter(from_uvicorn)
        loop.set_exception_handler(before)


@contextmanager
def _set_on_signal(stop: asyncio.Event) -> Iterator[None]:
    """Ctrl+C only asks to stop, also when pressed again, so the model never stays on the graphics card. So does
    Ctrl+Break (SIGBREAK). Closing the console window raises SIGBREAK too, but Windows can end us before we are
    done: then the job in server.py ends the model server, and the next start tidies the rest."""
    loop = asyncio.get_running_loop()
    names = [name for name in ("SIGINT", "SIGTERM", "SIGBREAK") if hasattr(signal, name)]
    before = {name: signal.signal(getattr(signal, name), lambda *_: loop.call_soon_threadsafe(stop.set))
              for name in names}
    try:
        yield
    finally:
        for name, handler in before.items():
            signal.signal(getattr(signal, name), handler)


async def _unless(stop: asyncio.Event, work: Coroutine) -> None:
    """Waits for the work, or cancels it once `stop` is set."""
    task, asked = asyncio.create_task(work), asyncio.create_task(stop.wait())
    try:
        await asyncio.wait({task, asked}, return_when=asyncio.FIRST_COMPLETED)
    finally:
        asked.cancel()
        task.cancel()           # nothing happens when it is done
    await asyncio.wait({task})
    if not task.cancelled():
        task.result()


def _listen(port: int) -> socket.socket:
    """Takes the port now, so two starts at the same moment cannot both go on."""
    # asyncio sends answers at once (TCP_NODELAY) only when a socket says that it is TCP.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP)
    try:
        # On Windows SO_REUSEADDR lets another program take the port over, and this option forbids that.
        exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR if exclusive is None else exclusive, 1)
        sock.bind(("127.0.0.1", port))
        sock.listen()
    except OSError:
        sock.close()
        raise ServerError("port_taken", port=port) from None
    return sock


def _take_port(chat: ChatSettings, open_page: bool) -> socket.socket | str:
    """The port's socket, or a link from the app that holds it. A port that is taken is waited for: its app may
    be about to write app.json, or be ending and about to free it."""
    deadline = time.monotonic() + PORT_WAIT_S
    while True:
        try:
            return _listen(chat.port)
        except ServerError:
            if link := _wait_for_link(chat, open_page):
                return link
            if time.monotonic() >= deadline:
                raise
        time.sleep(0.1)


# -- app.json: how a second start finds the first ------------------------------------


def _app_file(chat: ChatSettings) -> Path:
    return chat.data_dir / "app.json"


def _write_app_file(path: Path, url: str, control: str) -> None:
    part = path.with_suffix(".json.part")
    part.unlink(missing_ok=True)        # so that the permissions below are the new file's
    with open(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as file:
        json.dump({"url": url, "pid": os.getpid(), "control": control}, file)
    part.replace(path)


def _wait_for_link(chat: ChatSettings, open_page: bool) -> str | None:
    """As below, but patient when there is a page to open: the first start can be the one that Windows made, which
    opens none."""
    deadline, told = time.monotonic() + WAIT_S, False
    while True:
        try:
            return _link_from_running_app(_app_file(chat))
        except _StillStarting:
            if not open_page or time.monotonic() >= deadline:
                raise
        if not told:
            print(WAITING, flush=True)
            told = True


def _link_from_running_app(path: Path) -> str | None:
    """A fresh link from the app that wrote app.json, or None when it is gone. An app that is still starting
    answers once it is up: until then the request waits at its port. _StillStarting when that takes long."""
    pid = None
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        url, control, pid = found["url"], found["control"], found.get("pid")
        if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}", url):
            return None
        reply = httpx.post(f"{url}/local/link", headers={"X-Local-Control": control},
                           timeout=httpx.Timeout(STARTING_S, connect=5.0), trust_env=False)
        link = reply.json()["url"] if reply.status_code == 200 else ""
        return link if link.startswith(f"{url}/start?t=") else None
    except httpx.ReadTimeout:
        if _is_running(pid):
            raise _StillStarting from None
        return None
    except Exception:       # no file, a damaged one in whatever way, or another program at that address
        return None


def _is_running(pid: object) -> bool:
    try:
        return psutil.pid_exists(pid)
    except Exception:       # not a process number
        return False
