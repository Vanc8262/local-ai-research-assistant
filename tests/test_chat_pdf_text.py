"""PDFs are read in a process of their own, which a damaged or hostile file cannot make the app pay for."""
import io
import json
import subprocess
import sys
import time
import zlib
from types import SimpleNamespace

import psutil
import pytest

from assistant.chat import pdf_text, server
from assistant.chat.passages import cut_pages
from assistant.chat.pdf_text import PdfProblem, read_pdf

pypdf = pytest.importorskip("pypdf")

LOCKED, UNREADABLE = "is locked with a password", "could not be read"
SECRET = "Quarterly-Secret"


def a_pdf(*contents: bytes, trailer: bytes = b"", more: tuple[bytes, ...] = (), packed: bool = False) -> bytes:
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
    objects += more
    pdf, places = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        places.append(len(pdf))
        pdf += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    table = b"".join(b"%010d 00000 n \n" % place for place in places)
    return pdf + (b"xref\n0 %d\n0000000000 65535 f \n%strailer\n<< /Size %d /Root 1 0 R %s >>\nstartxref\n%d\n%%%%EOF"
                  % (len(objects) + 1, table, len(objects) + 1, trailer, len(pdf)))


def shows(text: str) -> bytes:
    return b"BT /F1 12 Tf 72 720 Td (%s) Tj ET" % text.encode("ascii")


def encrypted(data: bytes, user: str) -> bytes:
    writer = pypdf.PdfWriter(clone_from=io.BytesIO(data))
    writer.encrypt(user, "owner", algorithm="RC4-128")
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
    pages = read_pdf(saved(a_pdf(shows("The first page"), shows("The second page"))))
    assert [page.strip() for page in pages] == ["The first page", "The second page"]
    assert [passage.page for passage in cut_pages(pages)] == [1, 2]
    assert children[0].poll() is not None and children[0].stdout.closed


def test_an_empty_page_keeps_its_number(saved):
    pages = read_pdf(saved(a_pdf(b"", shows("On page two"))))
    assert [passage.page for passage in cut_pages(pages)] == [2]


def test_a_locked_pdf(saved):
    assert why(saved(encrypted(a_pdf(shows("Hidden")), "a password"))) == LOCKED


def test_a_pdf_that_opens_without_its_password_is_read(saved):
    """Many only forbid printing or copying."""
    assert "Open to all" in read_pdf(saved(encrypted(a_pdf(shows("Open to all")), "")))[0]


def test_a_pdf_locked_in_a_way_pypdf_cannot_open_alone(saved):
    """AES-256, for which pypdf needs another package even to try a password."""
    lock = (b"<< /Filter /Standard /V 5 /R 6 /Length 256 /P -4 /O <%s> /U <%s> /OE <%s> /UE <%s> /Perms <%s> "
            b"/CF << /StdCF << /CFM /AESV3 /Length 32 >> >> /StmF /StdCF /StrF /StdCF >>"
            % (b"11" * 48, b"22" * 48, b"33" * 32, b"44" * 32, b"55" * 16))
    data = a_pdf(shows("Hidden"), more=(lock,), trailer=b"/Encrypt 6 0 R /ID [<00> <00>]")
    assert why(saved(data)) == LOCKED


@pytest.mark.parametrize("data", [b"", b"not a PDF at all", a_pdf(shows("Cut off"))[:60]])
def test_a_damaged_pdf(saved, data):
    assert why(saved(data)) == UNREADABLE


def test_a_pdf_that_is_gone(tmp_path, children):
    assert why(tmp_path / f"{SECRET}.pdf") == UNREADABLE and children == []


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
    assert "After much space" in read_pdf(path)[0]
    assert why(path, memory_mb=100) == UNREADABLE


def test_no_more_pages_than_the_limit(monkeypatch):
    monkeypatch.setattr(pdf_text, "MAX_PAGES", 2)
    pages = json.loads(pdf_text._answer(a_pdf(shows("One"), shows("Two"), shows("Three"))))["pages"]
    assert [page.strip() for page in pages] == ["One", "Two"]


def test_no_more_text_than_the_limit(monkeypatch):
    monkeypatch.setattr(pdf_text, "MAX_OUTPUT", 100)
    answer = pdf_text._answer(a_pdf(shows("a" * 40), shows("b" * 40), shows("c" * 40)))
    assert len(answer) <= 100 and [page.strip()[0] for page in json.loads(answer)["pages"]] == ["a"]


def test_half_a_character_pair_is_replaced(monkeypatch):
    """The database would not take it."""
    monkeypatch.setattr(pypdf.PageObject, "extract_text", lambda page: "half \ud800 of a pair")
    assert json.loads(pdf_text._answer(a_pdf(b"")))["pages"] == ["half ? of a pair"]


@pytest.mark.parametrize("code", [
    "import json\nprint(json.dumps({'pages': ['too long' * 500]}))", "import os\nos._exit(3)", "print('[]')", "print('{}')",
    """print('{"why": "a text of its own"}')""", """print('{"pages": [1]}')""", """print('{"pages": "text"}')""",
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
           "print(json.dumps({'pages': seen}), file=sys.stdout)\n"
           f"print('{SECRET}', file=sys.stderr)")
    environment, arguments, data = read_pdf(saved(b"the bytes"))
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
