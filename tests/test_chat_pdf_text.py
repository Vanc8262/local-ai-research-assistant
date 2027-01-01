"""PDFs are read in a process of their own, which a damaged or hostile file cannot make the app pay for."""
import builtins
import io
import json
import subprocess
import sys
import time
import zlib
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from assistant.chat import pdf_text, places, server
from assistant.chat.passages import cut_pages
from assistant.chat.pdf_text import PdfProblem, read_pdf

pypdf = pytest.importorskip("pypdf")

LOCKED, UNREADABLE = "is locked with a password", "could not be read"
WAYS_TO_LOCK = ["RC4-128", "AES-128", "AES-256"]
SECRET = "Quarterly-Secret"


def a_pdf(*contents: bytes, packed: bool = False) -> bytes:
    """A PDF with one page for each content stream."""
    kids = b" ".join(b"%d 0 R" % (4 + 2 * i) for i in range(len(contents)))
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Count %d /Kids [%s] >>" % (len(contents), kids),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, content in enumerate(contents):
        objects.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents %d 0 R "
                       b"/Resources << /Font << /F1 3 0 R >> >> >>" % (5 + 2 * i))
        content = zlib.compress(content) if packed else content
        objects.append(b"<< /Length %d %s >>\nstream\n%s\nendstream" % (
            len(content), b"/Filter /FlateDecode" if packed else b"", content))
    pdf, places = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        places.append(len(pdf))
        pdf += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    table = b"".join(b"%010d 00000 n \n" % place for place in places)
    return pdf + (b"xref\n0 %d\n0000000000 65535 f \n%strailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF"
                  % (len(objects) + 1, table, len(objects) + 1, len(pdf)))


def shows(text: str) -> bytes:
    return b"BT /F1 12 Tf 72 720 Td (%s) Tj ET" % text.encode("ascii")


def encrypted(data: bytes, user: str, algorithm: str) -> bytes:
    writer = pypdf.PdfWriter(clone_from=io.BytesIO(data))
    writer.encrypt(user, "owner", algorithm=algorithm)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


@pytest.fixture
def saved(tmp_path):
    def save(data: bytes):
        path = tmp_path / f"{SECRET}.pdf"
        path.write_bytes(data)
        return path
    return save


@pytest.fixture
def worker(tmp_path, monkeypatch):
    """Puts other code in the place of the child's."""
    def put(code: str) -> None:
        path = tmp_path / "worker.py"
        path.write_text(code, encoding="utf-8")
        monkeypatch.setattr(pdf_text, "WORKER", path)
    return put


@pytest.fixture
def children(monkeypatch):
    """Every child started, to see that none is left."""
    started, real = [], subprocess.Popen

    def popen(*args, **options):
        started.append(real(*args, **options))
        return started[-1]
    monkeypatch.setattr(pdf_text.subprocess, "Popen", popen)
    return started


def why(path, **options) -> str:
    with pytest.raises(PdfProblem) as problem:
        read_pdf(path, **options)
    assert SECRET not in str(problem.value)
    return problem.value.why


# -- what a PDF gives ------------------------------------------------------------------


def test_text_of_each_page(saved, children):
    pages, cut = read_pdf(saved(a_pdf(shows("The first page"), shows("The second page"))))
    assert not cut
    assert [page.strip() for page in pages] == ["The first page", "The second page"]
    assert [passage.page for passage in cut_pages(pages)] == [1, 2]
    assert children[0].poll() is not None and children[0].stdout.closed


def test_an_empty_page_keeps_its_number(saved):
    pages, _ = read_pdf(saved(a_pdf(b"", shows("On page two"))))
    assert [passage.page for passage in cut_pages(pages)] == [2]


@pytest.mark.parametrize("algorithm", WAYS_TO_LOCK)
def test_a_locked_pdf(saved, algorithm):
    assert why(saved(encrypted(a_pdf(shows("Hidden")), "a password", algorithm))) == LOCKED


@pytest.mark.parametrize("algorithm", WAYS_TO_LOCK)
def test_a_pdf_that_opens_without_its_password_is_read(saved, algorithm):
    """Many only forbid printing or copying."""
    pages, _ = read_pdf(saved(encrypted(a_pdf(shows("Open to all")), "", algorithm)))
    assert "Open to all" in pages[0]


@pytest.mark.parametrize("data", [b"", b"not a PDF at all", a_pdf(shows("Cut off"))[:60]])
def test_a_damaged_pdf(saved, data):
    assert why(saved(data)) == UNREADABLE


def test_a_pdf_that_is_gone(tmp_path, children):
    assert why(tmp_path / f"{SECRET}.pdf") == UNREADABLE and children == []


def broken(data: bytes, pages: int) -> bytes:
    """The first pages of a packed PDF in a packing that pypdf does not know."""
    return data.replace(b"/FlateDecode", b"/FlateDecodX", pages)


def test_a_page_that_cannot_be_read_costs_only_itself(saved):
    data = a_pdf(shows("One"), shows("Two"), packed=True)
    pages, cut = read_pdf(saved(broken(data, 1)))
    assert [page.strip() for page in pages] == ["", "Two"] and not cut
    assert why(saved(broken(data, 2))) == UNREADABLE


def test_a_broken_page_beside_empty_ones_is_not_called_a_scan(saved):
    assert why(saved(broken(a_pdf(shows("One"), b" ", packed=True), 1))) == UNREADABLE


def test_a_scan_without_text(saved):
    assert why(saved(a_pdf(b"0 0 100 100 re f", b""))) == "has no text (it may be a scan)"


# -- limits ----------------------------------------------------------------------------


def test_a_child_that_hangs_is_ended(saved, worker, children):
    worker("import time\ntime.sleep(60)")
    started = time.monotonic()
    # More than a pipe holds, so that the app is still sending when the time is over.
    assert why(saved(b"x" * 1_000_000), timeout_s=0.5) == "took too long"
    assert time.monotonic() - started < 10
    assert not psutil.pid_exists(children[0].pid) and children[0].stdin.closed and children[0].stdout.closed


def test_too_much_memory_is_a_problem_not_a_crash(saved):
    path = saved(a_pdf(b" " * 70_000_000 + shows("After much space"), packed=True))
    assert path.stat().st_size < 100_000
    assert "After much space" in read_pdf(path)[0][0]
    assert why(path, memory_mb=100) == UNREADABLE


def test_no_more_pages_than_the_limit(monkeypatch):
    monkeypatch.setattr(pdf_text, "MAX_PAGES", 2)
    for count, cut in ((2, False), (3, True)):
        answer = json.loads(pdf_text._answer(a_pdf(*[shows("One"), shows("Two"), shows("Three")][:count])))
        assert [page.strip() for page in answer["pages"]] == ["One", "Two"] and answer["cut"] is cut


def test_no_more_text_than_the_limit(monkeypatch):
    monkeypatch.setattr(pdf_text, "MAX_OUTPUT", 100)
    answer = pdf_text._answer(a_pdf(shows("a" * 40), shows("b" * 40), shows("c" * 40)))
    found = json.loads(answer)
    assert len(answer) <= 100 and [page.strip()[0] for page in found["pages"]] == ["a"] and found["cut"]


def test_empty_pages_before_the_limit_are_not_called_a_scan(monkeypatch):
    monkeypatch.setattr(pdf_text, "MAX_PAGES", 2)
    assert json.loads(pdf_text._answer(a_pdf(b"", b"", shows("Three")))) == {"pages": ["", ""], "cut": True}


def test_the_app_hears_that_pages_were_left_out(saved, worker):
    worker("""print('{"pages": ["", ""], "cut": true}')""")
    assert read_pdf(saved(b"x")) == (["", ""], True)


def test_a_file_that_grew_too_large(saved, monkeypatch, children):
    data = a_pdf(shows("Large"))
    monkeypatch.setattr(places, "MAX_PDF", len(data))
    assert "Large" in read_pdf(saved(data))[0][0]
    assert why(saved(data + b" ")) == UNREADABLE and len(children) == 1


@pytest.mark.filterwarnings("error")        # as pytest reports an error that ends a thread
@pytest.mark.parametrize("at", ["file", "answer", "json"])
def test_the_app_runs_out_of_memory(saved, monkeypatch, children, capfd, at):
    path = saved(a_pdf(shows("Text")))

    def full(*args, **options):
        raise MemoryError

    if at == "file":
        monkeypatch.setattr(Path, "open", full)
        monkeypatch.setattr(builtins, "open", full)
    elif at == "json":
        monkeypatch.setattr(pdf_text.json, "loads", full)
    else:
        real = pdf_text.subprocess.Popen

        def popen(*args, **options):
            child = real(*args, **options)
            pipe = child.stdout
            child.stdout = type("Pipe", (), {"read": full, "close": lambda self: pipe.close(),
                                             "__enter__": lambda self: self,
                                             "__exit__": lambda self, *_: pipe.close()})()
            return child
        monkeypatch.setattr(pdf_text.subprocess, "Popen", popen)
    assert why(path) == UNREADABLE and capfd.readouterr() == ("", "")
    assert all(child.poll() is not None for child in children)


GRANDCHILD = """import subprocess, sys
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session={apart})
open({file!r}, "w").write(str(child.pid))
"""


@pytest.mark.parametrize("apart", [False, True])
def test_a_grandchild_that_holds_the_pipe_does_not_hold_the_app(saved, worker, tmp_path, monkeypatch, apart):
    """One apart, in a group of its own, is not ended outside Windows. The app must not wait for it either."""
    monkeypatch.setattr(pdf_text, "PIPE_S", 0.2)
    file = tmp_path / "pid"
    worker(GRANDCHILD.format(apart=apart, file=str(file)))
    started = time.monotonic()
    try:
        assert why(saved(b"x"), timeout_s=2) == "took too long"
        assert time.monotonic() - started < 8
        if not apart:
            _, left = psutil.wait_procs([psutil.Process(int(file.read_text()))]
                                        if psutil.pid_exists(int(file.read_text())) else [], timeout=5)
            assert left == [] or left[0].status() == psutil.STATUS_ZOMBIE
    finally:
        if psutil.pid_exists(int(file.read_text())):
            psutil.Process(int(file.read_text())).kill()


def test_the_time_counts_from_before_the_start(saved, worker, monkeypatch):
    real = subprocess.Popen

    def slow(*args, **options):
        time.sleep(0.5)
        return real(*args, **options)
    monkeypatch.setattr(pdf_text.subprocess, "Popen", slow)
    worker("import time\ntime.sleep(0.6)\nprint('{\"pages\": [\"text\"], \"cut\": false}')")
    assert why(saved(b"x"), timeout_s=0.9) == "took too long"


def test_half_a_character_pair_is_replaced(monkeypatch):
    """The database would not take it."""
    monkeypatch.setattr(pypdf.PageObject, "extract_text", lambda page: "half \ud800 of a pair")
    assert json.loads(pdf_text._answer(a_pdf(b"")))["pages"] == ["half ? of a pair"]


@pytest.mark.parametrize("code", [
    "import json\nprint(json.dumps({'pages': ['too long' * 500], 'cut': False}))",
    "import os\nos._exit(3)", "print('[]')", "print('{}')", """print('{"why": "a text of its own"}')""",
    """print('{"pages": [1], "cut": false}')""", """print('{"pages": "text", "cut": false}')""",
    """print('{"pages": [], "cut": false}')""", """print('{"pages": ["text"]}')""",
    "print('[' * 900)",
])
def test_an_answer_that_is_none(saved, worker, monkeypatch, code):
    monkeypatch.setattr(pdf_text, "MAX_OUTPUT", 1000)
    worker(code)
    assert why(saved(b"x")) == UNREADABLE


# -- what the child is given -----------------------------------------------------------


def test_the_child_gets_no_path_and_no_keys_from_the_environment(saved, worker, monkeypatch):
    monkeypatch.setenv("SOME_API_KEY", "sk-of-the-user")
    monkeypatch.setenv("PYTHONPATH", SECRET)
    worker("import json, os, sys\n"
           "seen = [json.dumps(dict(os.environ)), json.dumps(sys.argv), sys.stdin.buffer.read().decode()]\n"
           "print(json.dumps({'pages': seen, 'cut': False}), file=sys.stdout)\n"
           f"print('{SECRET}', file=sys.stderr)")
    (environment, arguments, data), _ = read_pdf(saved(b"the bytes"))
    # The last two are Python's and macOS's own.
    assert {name.upper() for name in json.loads(environment)} <= {
        "SYSTEMROOT", "__PYVENV_LAUNCHER__", "LC_CTYPE", "__CF_USER_TEXT_ENCODING"}
    assert SECRET not in environment + arguments and data == "the bytes"


def test_the_childs_errors_reach_no_terminal(saved, worker, capfd):
    worker(f"raise SystemExit('{SECRET}')")
    assert why(saved(b"x")) == UNREADABLE
    assert capfd.readouterr() == ("", "")


# -- Windows ---------------------------------------------------------------------------


@pytest.mark.parametrize("memory_mb, flags, limit", [(None, 0x2000, 0), (1024, 0x2100, 1024**3)])
def test_the_job_holds_the_memory_limit(monkeypatch, memory_mb, flags, limit):
    seen = []

    def set_information(job, kind, limits, size):
        seen.append((limits._obj.LimitFlags, limits._obj.ProcessMemoryLimit))
        return 1
    dll = SimpleNamespace(CreateJobObjectW=lambda *_: 7, SetInformationJobObject=set_information,
                          AssignProcessToJobObject=lambda *_: 1)
    monkeypatch.setattr(server, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(server, "_kernel32", lambda: dll)
    assert server._end_with_this_process(SimpleNamespace(_handle=3), memory_mb) == 7
    assert seen == [(flags, limit)]


def test_a_child_that_cannot_join_the_job_reads_nothing(saved, worker, children, monkeypatch, tmp_path):
    def refuse(child, memory_mb):
        raise OSError("no job")
    monkeypatch.setattr(server, "_end_with_this_process", refuse)
    worker(f"import sys\nif sys.stdin.buffer.read(1): open({str(tmp_path / 'read')!r}, 'w')")
    assert why(saved(b"x")) == UNREADABLE
    assert children[0].poll() is not None and not (tmp_path / "read").exists()


def test_a_venv_on_windows_starts_its_real_python(monkeypatch):
    """Its python.exe only starts another one, which could be running before the job holds it."""
    monkeypatch.setattr(pdf_text, "sys", SimpleNamespace(
        platform="win32", executable="venv/python.exe", _base_executable="base/python.exe"))
    program, env = pdf_text._python()
    assert program == "base/python.exe" and env["__PYVENV_LAUNCHER__"] == "venv/python.exe"
