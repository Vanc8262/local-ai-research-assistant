"""The text of a PDF, read in a separate process with limits on its time and memory.

A PDF can be damaged, or made to harm, so the app itself never parses one. The child is this same file, run as
a script: it is given the PDF's bytes but not its path, and what it reports as an error is dropped, because
that can quote the text.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import threading
from contextlib import suppress
from itertools import islice
from pathlib import Path

WORKER = Path(__file__)             # what the child runs
MAX_PAGES = 2000
MAX_OUTPUT = 20 * 1000**2           # the bytes the child may answer
SLOW = "took too long"
LOCKED = "is locked with a password"
UNREADABLE = "could not be read"
NO_TEXT = "has no text (it may be a scan)"


class PdfProblem(RuntimeError):
    """Why a PDF gives no text. `why` follows the file's name on the page."""

    def __init__(self, why: str) -> None:
        super().__init__(why)
        self.why = why


def read_pdf(path: Path, timeout_s: float = 60, memory_mb: int = 1024) -> list[str]:
    """The text of each page, up to MAX_PAGES and MAX_OUTPUT. Raises PdfProblem."""
    try:
        answer = json.loads(_ask_child(path.read_bytes(), timeout_s, memory_mb))
    except (OSError, ValueError, RecursionError):       # their text can hold the path, or the PDF's text
        raise PdfProblem(UNREADABLE) from None
    pages = answer.get("pages") if isinstance(answer, dict) else None
    if isinstance(pages, list) and pages and all(isinstance(page, str) for page in pages):
        return pages
    locked_or_empty = isinstance(answer, dict) and answer.get("why") in (LOCKED, NO_TEXT)
    raise PdfProblem(answer["why"] if locked_or_empty else UNREADABLE)


def _ask_child(data: bytes, timeout_s: float, memory_mb: int) -> bytes:
    """What the child answers. It has ended when this returns."""
    from . import server        # here, because the child runs this file outside the package

    program, env = _python()
    child = subprocess.Popen([sys.executable, "-I", str(WORKER), str(memory_mb)], executable=program, env=env,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    output = []

    def talk() -> None:
        with suppress(OSError), child.stdin:        # it can end without reading all
            child.stdin.write(data)
        output.append(child.stdout.read(MAX_OUTPUT + 1))

    talking = threading.Thread(target=talk, daemon=True)
    with child:         # closes the pipes
        job = None
        try:
            job = server._end_with_this_process(child, memory_mb)
            talking.start()         # only now, so that the limits hold before the child has anything to parse
            talking.join(timeout_s)
            slow = talking.is_alive()
        finally:
            server._stop_tree(child, job)
            if talking.ident:       # it was started
                talking.join()
    if slow:
        raise PdfProblem(SLOW)
    if len(output[0]) > MAX_OUTPUT:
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
    from pypdf.errors import DependencyError

    try:
        reader = PdfReader(io.BytesIO(data))        # tries the empty password itself
        locked = reader.is_encrypted and not reader.decrypt("")
    except DependencyError:         # AES-256, where pypdf alone cannot even try a password
        locked = True
    if locked:
        return _json({"why": LOCKED})
    pages, size = [], len(_json({"pages": []}))
    for page in islice(reader.pages, MAX_PAGES):
        text = page.extract_text()
        size += len(_json(text)) + len(", ")
        if size > MAX_OUTPUT:
            break
        pages.append(text)
    if pages and not any(text.strip() for text in pages):
        return _json({"why": NO_TEXT})
    return _json({"pages": pages})


def _json(value: object) -> bytes:
    """In UTF-8. A PDF can name half of a character pair, which the database would not take."""
    return json.dumps(value, ensure_ascii=False).encode("utf-8", "replace")


if __name__ == "__main__":
    _main()
