"""The desktop shortcut: scripts/make_shortcut.ps1, its icon, and `app --from-shortcut`."""
from __future__ import annotations

import socket
import subprocess
import sys
from types import SimpleNamespace

import pytest
from PIL import Image

from assistant import __main__ as cli
from assistant.chat import run
from assistant.chat.server import ServerError
from assistant.config import ChatSettings
from assistant.manifest import REPO_ROOT

SCRIPT = REPO_ROOT / "scripts" / "make_shortcut.ps1"


@pytest.fixture
def app(tmp_path, monkeypatch):
    """The command as the shortcut starts it, with the part that runs until Ctrl+C and the message box replaced."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    (tmp_path / "page").mkdir()
    (tmp_path / "page" / "index.html").write_text("", encoding="utf-8")
    settings = SimpleNamespace(chat=ChatSettings(port=port, data_dir=tmp_path, models_dir=tmp_path))
    boxes, kinds = [], []

    async def start(*args):
        pass
    monkeypatch.setattr(run, "_run", start)
    monkeypatch.setattr(run, "_catalog", lambda settings: None)
    monkeypatch.setattr(run, "message_box", lambda text, information=False: (boxes.append(text), kinds.append(information)))
    monkeypatch.setattr(run, "PAGE_DIR", tmp_path / "page")
    monkeypatch.setattr(run, "PORT_WAIT_S", 0.1)
    monkeypatch.setattr(run.importlib.util, "find_spec", lambda name: object())
    return SimpleNamespace(settings=settings, boxes=boxes, kinds=kinds, port=port, page=tmp_path / "page",
                           run=lambda flag=True: run.cmd_app(settings, SimpleNamespace(from_shortcut=flag)))


def test_a_start_that_works_shows_no_box(app):
    assert app.run() == 0 and app.boxes == []


def _fail(monkeypatch, error):
    async def start(*args):
        raise error
    monkeypatch.setattr(run, "_run", start)


def test_a_missing_package_shows_a_box(app, monkeypatch, capsys):
    monkeypatch.setattr(run.importlib.util, "find_spec", lambda name: None)
    assert app.run() == 1
    assert app.boxes == ['Packages are missing. Run: pip install -e ".[app]"'] and app.kinds == [False]
    assert capsys.readouterr().out == 'app: packages are missing. Run: pip install -e ".[app]"\n'


def test_a_page_that_is_not_built_shows_a_box(app, capsys):
    (app.page / "index.html").unlink()
    assert app.run() == 1
    assert app.boxes[0].startswith("The page is not built yet.") and "build_chat_ui.ps1" in app.boxes[0]
    assert capsys.readouterr().out.startswith("app: the page is not built yet.")
    assert app.run(False) == 0 and len(app.boxes) == 1     # from a terminal it starts as before


def test_a_busy_port_shows_a_box(app):
    with socket.socket() as other:
        other.bind(("127.0.0.1", app.port))
        other.listen()
        assert app.run() == 1
    assert f"Another program is using port {app.port}" in app.boxes[0]


def test_a_bad_model_card_shows_a_box(app, monkeypatch):
    def bad(settings):
        raise run._BadModels("small.toml: invalid value")
    monkeypatch.setattr(run, "_catalog", bad)
    assert app.run() == 1 and app.boxes == ["small.toml: invalid value"]


@pytest.mark.parametrize("error", [ServerError("not_installed"), run._StillStarting(), PermissionError(13, "no"),
                                   run.sqlite3.DatabaseError("file is not a database")])
def test_every_failed_start_shows_what_it_prints(app, monkeypatch, capsys, error):
    _fail(monkeypatch, error)
    assert app.run() == 1
    (box,), out = app.boxes, capsys.readouterr().out.strip()
    assert box[1:] == out.removeprefix("app: ")[1:] and not box.startswith("app:")
    assert app.kinds == [isinstance(error, run._StillStarting)]


def test_an_unexpected_error_shows_only_its_type(app, monkeypatch):
    _fail(monkeypatch, RuntimeError("words from a chat"))
    with pytest.raises(RuntimeError):
        app.run()
    assert "RuntimeError" in app.boxes[0] and "words from a chat" not in app.boxes[0]


def test_from_a_terminal_there_is_no_box(app, monkeypatch):
    _fail(monkeypatch, ServerError("not_installed"))
    assert app.run(False) == 1 and app.boxes == []
    assert run.cmd_app(app.settings, None) == 1 and app.boxes == []


@pytest.mark.parametrize("platform, shown", [("win32", True), ("linux", False)])
def test_the_box_is_windows_only(monkeypatch, platform, shown):
    calls = []
    monkeypatch.setattr(run.sys, "platform", platform)
    monkeypatch.setattr(run.ctypes, "windll", SimpleNamespace(user32=SimpleNamespace(
        MessageBoxW=lambda *a: calls.append(a))), raising=False)
    run.message_box("why")
    run.message_box("wait", information=True)
    assert [(a[1], a[3] & 0xF0) for a in calls] == [("why", 0x10), ("wait", 0x40)][:2 * shown]


@pytest.mark.parametrize("more, expected", [((), False), (("--from-shortcut",), True)])
def test_the_command_takes_the_flag(monkeypatch, more, expected):
    seen = []
    monkeypatch.setattr(cli, "load_settings", lambda path: None)
    monkeypatch.setattr(cli, "cmd_app", lambda settings, args: seen.append(args.from_shortcut) or 0)
    assert cli.main(["app", *more]) == 0 and seen == [expected]


def test_settings_that_cannot_be_read_show_a_box(monkeypatch):
    boxes = []

    def load(path):
        raise ValueError("line 3")
    monkeypatch.setattr(cli, "load_settings", load)
    monkeypatch.setattr(run, "message_box", boxes.append)
    with pytest.raises(ValueError):
        cli.main(["app", "--from-shortcut"])
    assert "ValueError" in boxes[0] and "assistant.toml" in boxes[0]


def test_a_broken_card_does_not_stop_the_start(tmp_path, monkeypatch):
    (tmp_path / "model_cards").mkdir()
    (tmp_path / "model_cards" / "half.toml").write_text("")
    monkeypatch.setattr(run, "REPO_ROOT", tmp_path)
    settings = SimpleNamespace(vault_dir=tmp_path / "v", chat=ChatSettings(data_dir=tmp_path, models_dir=tmp_path))
    catalog = run._catalog(settings)
    assert catalog.models == {} and catalog.missing["half"].startswith("its card cannot be used: ")
    assert catalog.labels["half"] == "half"


def test_the_command_loads_without_the_optional_packages():
    """So that a start with them missing gets far enough to say so."""
    code = ("import sys; sys.modules['fastapi'] = sys.modules['uvicorn'] = sys.modules['pypdf'] = None; "
            "import assistant.__main__")
    subprocess.run([sys.executable, "-c", code], cwd=REPO_ROOT, check=True, timeout=60)


def test_the_script_makes_the_shortcut_for_this_repo():
    text = SCRIPT.read_text(encoding="ascii")       # PowerShell 5.1 reads a file without a BOM as ANSI
    assert '$repo = Split-Path -Parent $PSScriptRoot' in text
    assert '$python = Join-Path $repo ".venv\\Scripts\\python.exe"' in text
    assert "$link.TargetPath = $python" in text
    assert '$link.Arguments = "-m assistant app --from-shortcut"' in text
    assert "$link.WorkingDirectory = $repo" in text and "$link.WindowStyle = 7" in text
    assert 'GetFolderPath("Desktop")' in text and 'GetFolderPath("Programs")' in text
    assert '"Local chat.lnk"' in text and r"scripts\local-chat.ico" in text
    assert r"chat_ui\dist\index.html" in text


def test_the_icon_has_the_sizes_windows_uses():
    with Image.open(REPO_ROOT / "scripts" / "local-chat.ico") as icon:
        assert icon.info["sizes"] == {(16, 16), (32, 32), (48, 48), (256, 256)}
