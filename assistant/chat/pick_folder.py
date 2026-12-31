"""Windows' own window for choosing a folder, opened in a separate process: tkinter wants the main
thread, which the app's event loop has.

The child is this same file, run as a script. It answers with the folder's path, or with nothing.
"""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

OPEN_S = 600.0          # how long the window waits for the person


class FolderWindow:
    """One window at a time. Used from the app's event loop."""

    def __init__(self, command: list[str] | None = None) -> None:
        self._command = command         # what to run instead of this file
        self._child: subprocess.Popen | None = None
        self._closing = False

    async def ask(self) -> str | None:
        """The folder the person chose. None if they chose none in time, or this PC can show no window. When this is
        cancelled, the window closes."""
        from . import server            # here, because the child runs this file outside the package
        from .engine import Refused
        from .locks import CLOSING

        if self._closing:
            raise Refused("closing", CLOSING)
        if self._child:
            raise Refused("window_open", "The window for choosing a folder is already open.")
        child = self._child = self._start()
        job = None
        try:
            job = server._end_with_this_process(child)
            answer = await asyncio.to_thread(_answer_of, child)
        finally:
            with suppress(OSError):
                child.kill()            # nothing happens when it has ended
            child.wait()
            if job:
                server._close_job(job)
            self._child = None
        try:
            return answer.decode() or None
        except UnicodeDecodeError:
            return None

    def close(self) -> None:
        """The app closes: so does the window, and ask() then gives None."""
        self._closing = True
        if self._child:
            with suppress(OSError):
                self._child.kill()

    def _start(self) -> subprocess.Popen:
        from .pdf_text import _python
        from .server import SECRET_ENDINGS

        program, extra = _python()
        env = {name: value for name, value in os.environ.items() if not name.upper().endswith(SECRET_ENDINGS)}
        command = self._command or [sys.executable, "-I", __file__]
        return subprocess.Popen(command, executable=None if self._command else program, env=env | extra,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                start_new_session=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def _answer_of(child: subprocess.Popen) -> bytes:
    """On a thread of its own. The child has ended when this returns."""
    try:
        return child.communicate(timeout=OPEN_S)[0]
    except subprocess.TimeoutExpired:
        with suppress(OSError):
            child.kill()
        child.communicate()
        return b""


# -- in the child ----------------------------------------------------------------------


def _main() -> None:
    try:
        import tkinter
        from tkinter import filedialog

        root = tkinter.Tk()
    except Exception:           # no tkinter, or no window system
        return
    root.withdraw()             # only the folder window shows
    root.attributes("-topmost", True)       # or it could open behind the browser
    if path := filedialog.askdirectory(parent=root, title="Choose a folder", mustexist=True):
        sys.stdout.buffer.write(str(Path(path)).encode())


if __name__ == "__main__":
    _main()
