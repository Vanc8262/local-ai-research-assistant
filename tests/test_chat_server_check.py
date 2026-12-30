"""scripts/chat_server_check.py: how it reports, and a run of its quick checks against a stand-in server."""
import asyncio
import importlib.util
import socket
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import psutil
import pytest

from assistant.cards import load_cards
from assistant.chat.server import ServerError

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("chat_server_check", ROOT / "scripts" / "chat_server_check.py")
check = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = check          # its dataclasses look themselves up here
spec.loader.exec_module(check)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Runs the script with both models "installed". Returns its exit code and the table it wrote."""
    temp = tmp_path / "temp"
    temp.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(temp))
    models = tmp_path / "models"
    models.mkdir()
    for card in load_cards(ROOT / "model_cards").values():
        for name in filter(None, (card.file, card.chat.draft)):
            (models / name).write_bytes(b"x")
    config = tmp_path / "assistant.toml"
    config.write_text(f"""
[assistant]
vault_dir = '{tmp_path / "vault"}'
[chat]
models_dir = '{models}'
data_dir = '{tmp_path / "never"}'
server_port = {free_port()}
first_model_port = {free_port()}
[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "none"
""", encoding="utf-8")

    def start(only, server="fake_llama_swap_full.py", bench=None):
        out = tmp_path / "out.md"
        code = check.main(["--config", str(config), "--only", only, "--out", str(out), "--bench-url",
                           f"http://127.0.0.1:{bench or free_port()}", "--fake-server",
                           str(Path(__file__).with_name(server))])
        assert not list(temp.iterdir()) and not (tmp_path / "never").exists()
        assert not psutil.Process().children(recursive=True)
        return code, out.read_text(encoding="utf-8")

    return start


def test_a_check_that_raises_fails_and_the_rest_still_run(capsys):
    results = check.Results()

    async def private():
        raise ValueError("the key is hunter2")

    async def known():
        raise ServerError("bench_busy")

    async def fine():
        return check.PASS, "a | b"

    async def run_all():
        await results.attempt(1, "first", fine)
        assert results.exit_code == 0
        await results.attempt(3, "third", private)
        await results.attempt(4, "fourth", known)
        await results.attempt(2, "second", fine)

    asyncio.run(run_all())
    assert results.exit_code == 1
    printed = capsys.readouterr().out
    assert [line.split()[:2] for line in printed.splitlines()] == [
        ["PASS", "1"], ["FAIL", "3"], ["FAIL", "4"], ["PASS", "2"]]
    assert "third: ValueError\n" in printed and "hunter2" not in printed
    assert "ServerError: The benchmark's server has a model loaded" in printed
    assert results.table().splitlines()[3] == r"| 2 | second | PASS | a \| b |"


def test_quick_checks_pass_against_the_stand_in(run, monkeypatch, capsys):
    keys = []
    new_server = check.new_server

    def remember(*args):
        server = new_server(*args)
        keys.append(server.key)
        return server

    monkeypatch.setattr(check, "new_server", remember)
    code, table = run("2,3,4,5,6,9")
    assert code == 0, table
    for number, passes in {2: 1, 3: 1, 4: 1, 5: 2, 6: 1, 9: 1}.items():
        assert sum(line.startswith(f"| {number} |") and "| PASS |" in line
                   for line in table.splitlines()) == passes, table
    printed = capsys.readouterr().out
    assert keys and not any(key in table + printed for key in keys)


def test_a_server_without_a_model_port_fails_only_the_checks_that_need_it(run):
    code, table = run("2,3,9", server="fake_llama_swap.py")
    assert code == 1
    assert "| 2 | No key on the server's port | PASS |" in table
    assert "| FAIL | Problem: expected one model process" in table
    assert "| 9 | Marker word | PASS |" in table


def test_stops_before_loading_when_the_bench_has_a_model(run):
    class Bench(BaseHTTPRequestHandler):
        def do_GET(self):
            data = b'{"running": [{"model": "m", "state": "ready"}]}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Bench) as bench:
        threading.Thread(target=bench.serve_forever, daemon=True).start()
        code, table = run("2,5", bench=bench.server_port)
        bench.shutdown()
    assert code == 1 and "benchmark's server has a model loaded" in table
    assert "Server start" not in table
