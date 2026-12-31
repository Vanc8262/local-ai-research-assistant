"""The text of a PDF, read in a separate process with limits on its time and memory.

A PDF can be damaged, or made to harm, so the app itself never parses one. The child is this same file, run as
a script: it is given the PDF's bytes but not its path, and what it reports as an error is dropped, because
that can quote the text.
"""
from __future__ import annotations

import io
import json
import os
import signal
import subprocess
import sys
import threading
import time
from contextlib import suppress
from pathlib import Path

WORKER = Path(__file__)             # what the child runs
MAX_PAGES = 2000
MAX_OUTPUT = 20 * 1000**2           # the bytes the child may answer
PIPE_S = 1.0                        # how long an ended child's pipe gets to close
SLOW = "took too long"
LOCKED = "is locked with a password"
UNREADABLE = "could not be read"
NO_TEXT = "has no text (it may be a scan)"


class PdfProblem(RuntimeError):
    """Why a PDF gives no text. `why` follows the file's name on the page."""

    def __init__(self, why: str) -> None:
        super().__init__(why)
        self.why = why


def read_pdf(path: Path, timeout_s: float = 60, memory_mb: int = 1024) -> tuple[list[str], bool]:
    """The text of each page, "" for one that could not be read, and whether pages past MAX_PAGES or MAX_OUTPUT
    were left out. Raises PdfProblem."""
    from .places import MAX_PDF     # here, because the child runs this file outside the package

    try:
        with open(path, "rb") as file:
            data = file.read(MAX_PDF + 1)
        if len(data) > MAX_PDF:         # it grew since it was listed
            raise PdfProblem(UNREADABLE)
        answer = json.loads(_ask_child(data, timeout_s, memory_mb))
    except (OSError, ValueError, RecursionError, MemoryError):  # their text can hold the path, or the PDF's text
        raise PdfProblem(UNREADABLE) from None
    if not isinstance(answer, dict):
        raise PdfProblem(UNREADABLE)
    pages, cut = answer.get("pages"), answer.get("cut")
    if (isinstance(pages, list) and all(isinstance(page, str) for page in pages) and isinstance(cut, bool)
            and (pages or cut)):
        return pages, cut
    raise PdfProblem(answer["why"] if answer.get("why") in (LOCKED, NO_TEXT) else UNREADABLE)


def _ask_child(data: bytes, timeout_s: float, memory_mb: int) -> bytes:
    """What the child answers. It has ended when this returns."""
    from . import server

    program, env = _python()
    deadline = time.monotonic() + timeout_s
    child = subprocess.Popen([sys.executable, "-I", str(WORKER), str(memory_mb)], executable=program, env=env,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    output = []

    def talk() -> None:
        with suppress(OSError, MemoryError), child.stdout:
            with suppress(OSError), child.stdin:        # it can end without reading all
                child.stdin.write(data)
            output.append(child.stdout.read(MAX_OUTPUT + 1))

    talking = threading.Thread(target=talk, daemon=True)
    job, slow = None, False
    try:
        job = server._end_with_this_process(child, memory_mb)
        talking.start()         # only now, so that the limits hold before the child has anything to parse
        talking.join(max(0.0, deadline - time.monotonic()))
        slow = talking.is_alive()
    finally:
        if hasattr(os, "killpg"):       # with all it started; on Windows the job does that
            with suppress(OSError):
                os.killpg(child.pid, signal.SIGKILL)
        server._stop_tree(child, job)
        if talking.ident:       # it closes the pipes, however long another process may hold them
            talking.join(PIPE_S)
        else:
            child.stdin.close()
            child.stdout.close()
    if slow:
        raise PdfProblem(SLOW)
    if not output or len(output[0]) > MAX_OUTPUT:
        raise PdfProblem(UNREADABLE)
    return output[0]


def _python() -> tuple[str, dict[str, str]]:
    """The program to run and its whole environment, which holds nothing of the user's."""
    env = {name: os.environ[name] for name in ("SYSTEMROOT",) if name in os.environ}     # Windows' Python needs it
    if sys.platform != "win32" or sys._base_executable == sys.executable:
        return sys.executable, env
    # A venv's python.exe there only starts the real one, which could be running before the job holds it, and so
    # without a memory limit. multiprocessing starts the real one in this way too.
    return sys._base_executable, env | {"__PYVENV_LAUNCHER__": sys.executable}


# -- in the child ----------------------------------------------------------------------


def _main() -> None:
    try:
        import resource
    except ImportError:         # Windows, where the job holds the limit
        pass
    else:
        most = int(sys.argv[1]) * 1024**2
        resource.setrlimit(resource.RLIMIT_AS, (most, most))
    try:
        answer = _answer(sys.stdin.buffer.read())
    except Exception:           # whatever a damaged file makes pypdf raise, and MemoryError
        answer = _json({"why": UNREADABLE})
    sys.stdout.buffer.write(answer)


def _answer(data: bytes) -> bytes:
    from pypdf import PdfReader     # here, so that the app never loads it

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        return _json({"why": LOCKED})
    count = len(reader.pages)
    pages, broken, size = [], 0, len(_json({"pages": [], "cut": False}))
    for number in range(min(count, MAX_PAGES)):
        try:
            text = reader.pages[number].extract_text()
        except Exception:       # the other pages are still of use
            text = ""
            broken += 1
        size += len(_json(text)) + len(", ")
        if size > MAX_OUTPUT:
            break
        pages.append(text)
    cut = len(pages) < count
    if broken and broken == len(pages):
        return _json({"why": UNREADABLE})
    if pages and not cut and not any(text.strip() for text in pages):
        return _json({"why": UNREADABLE if broken else NO_TEXT})
    return _json({"pages": pages, "cut": cut})


def _json(value: object) -> bytes:
    """In UTF-8. A PDF can name half of a character pair, which the database would not take."""
    return json.dumps(value, ensure_ascii=False).encode("utf-8", "replace")


if __name__ == "__main__":
    _main()
