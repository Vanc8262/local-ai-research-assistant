"""`python -m assistant app`: starts the model server and the page, and ends both in order."""
from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import re
import signal
import socket
import sqlite3
import webbrowser
from collections.abc import Coroutine, Iterator
from contextlib import AsyncExitStack, contextmanager, suppress
from pathlib import Path

import httpx

from .. import vault
from ..cards import load_cards
from ..config import ChatSettings
from ..manifest import REPO_ROOT
from .engine import Engine
from .models import Catalog, find_models
from .server import ModelServer, ServerError
from .store import Store, StoreError

PAGE_DIR = REPO_ROOT / "chat_ui" / "dist"
PACKAGES = ("fastapi", "uvicorn")
CLOSE_S = 5         # how long open connections get to end


def cmd_app(settings, args) -> int:
    if any(importlib.util.find_spec(name) is None for name in PACKAGES):
        print('app: two packages are missing. Run: pip install -e ".[app]"')
        return 1
    chat = settings.chat
    if link := _link_from_running_app(_app_file(chat)):
        print("Chat is already running. Opening it in your browser.")
        webbrowser.open(link)
        return 0
    try:
        with _listen(chat.port) as sock:        # before the store: opening that ends another app's replies
            asyncio.run(_run(chat, _catalog(settings), sock))
    except (ServerError, StoreError, _BadModels) as exc:
        print(f"app: {exc}")
        return 1
    except sqlite3.Error as exc:
        print(f"app: the chats in {chat.data_dir} could not be opened ({type(exc).__name__}).")
        return 1
    return 0


class _BadModels(Exception):
    """A model card or the vault's manifest cannot be read."""


def _catalog(settings) -> Catalog:
    try:
        return find_models(load_cards(REPO_ROOT / "model_cards"), settings.vault_dir,
                           vault.read_manifest(settings.vault_dir), settings.chat.models_dir)
    except (OSError, ValueError, KeyError) as exc:
        raise _BadModels(vault.printable(exc)) from None


async def _run(chat: ChatSettings, catalog: Catalog, sock: socket.socket) -> None:
    """Runs until Ctrl+C."""
    from .api import BUILD, create_app      # here, because they need the optional packages
    from .locks import Locks

    address = f"127.0.0.1:{chat.port}"
    app_file = _app_file(chat)
    stop = asyncio.Event()
    with _set_on_signal(stop):
        async with AsyncExitStack() as ending:      # runs what it holds from the last to the first, whatever fails
            store = Store(chat.data_dir / "chat.db")
            ending.callback(store.close)
            ending.callback(app_file.unlink, missing_ok=True)
            server = ModelServer(catalog.models, chat)
            engine = Engine(store, server, catalog, chat)
            locks = Locks(store, frozenset({address}), frozenset({f"http://{address}"}))
            web = _web_server(create_app(engine, store, locks, PAGE_DIR))
            serving: asyncio.Task | None = None

            async def web_ended() -> None:
                if serving:
                    await asyncio.wait({serving})

            ending.push_async_callback(web_ended)
            ending.push_async_callback(server.stop)
            ending.push_async_callback(engine.close)    # ends the replies, and with them the open streams
            ending.callback(setattr, web, "should_exit", True)

            await _unless(stop, server.start())
            if stop.is_set():
                return
            serving = asyncio.create_task(web.serve(sockets=[sock]))
            while not web.started and not serving.done():
                await asyncio.sleep(0.02)
            if not serving.done():
                _write_app_file(app_file, f"http://{address}", locks.control)
                print(f"Chat is running. Press Ctrl+C to stop it.\nhttp://{address}", flush=True)
                if not (PAGE_DIR / "index.html").is_file():
                    print(f"The page is not built yet. Run this, then start the app again:\n{BUILD}", flush=True)
                with suppress(webbrowser.Error):
                    await asyncio.to_thread(webbrowser.open, locks.new_link())     # never printed: terminals are logged
                await _unless(stop, asyncio.wait({serving}))
            if serving.done():
                serving.result()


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
def _set_on_signal(stop: asyncio.Event) -> Iterator[None]:
    """Ctrl+C only asks to stop, also when pressed again, so the model never stays on the graphics card."""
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
    sock = socket.socket()
    try:
        if os.name == "posix":          # on Windows this option would let two programs share the port
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", port))
        sock.listen()
    except OSError:
        sock.close()
        raise ServerError("port_taken", port=port) from None
    return sock


# -- app.json: how a second start finds the first ------------------------------------


def _app_file(chat: ChatSettings) -> Path:
    return chat.data_dir / "app.json"


def _write_app_file(path: Path, url: str, control: str) -> None:
    part = path.with_suffix(".json.part")
    part.unlink(missing_ok=True)        # so that the permissions below are the new file's
    with open(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as file:
        json.dump({"url": url, "pid": os.getpid(), "control": control}, file)
    part.replace(path)


def _link_from_running_app(path: Path) -> str | None:
    """A fresh link from the app that wrote app.json, or None when it is gone."""
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        url, control = found["url"], found["control"]
        if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}", url):
            return None
        reply = httpx.post(f"{url}/local/link", headers={"X-Local-Control": control}, timeout=5.0,
                           trust_env=False)
        link = reply.json()["url"] if reply.status_code == 200 else ""
        return link if link.startswith(f"{url}/start?t=") else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, httpx.HTTPError, httpx.InvalidURL):
        return None         # no file, a damaged one, or another program at that address
