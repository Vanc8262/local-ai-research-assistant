"""The chat's own llama-swap: its key, its processes, and when it may load a model."""
import asyncio
import ctypes
import json
import socket
import subprocess
import sys
import threading
import time
from contextlib import suppress
from pathlib import Path
from types import SimpleNamespace

import anyio
import httpx
import psutil
import pytest

from assistant.cards import load_cards
from assistant.chat import server as chat_server
from assistant.chat.models import find_models
from assistant.chat.server import ModelServer, ServerError
from assistant.config import ChatSettings

ROOT = Path(__file__).resolve().parents[1]
# The real Python. In a venv on Windows, sys.executable only starts that one as a second process, which would
# be counted, asked for its environment and killed in its place. What runs here needs no installed package.
PYTHON = sys._base_executable
FAKE = [PYTHON, str(Path(__file__).with_name("fake_llama_swap.py"))]
BENCH = "http://127.0.0.1:1234"
GEMMA, QWEN = "gemma-4-e4b", "qwen3.5-9b"

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Network(httpx.AsyncBaseTransport):
    """The real loopback, except that `bench` answers for the bench's server. By default that is off."""

    def __init__(self):
        self.bench = self.bench_off
        self.bench_requests = []
        self.real = httpx.AsyncHTTPTransport()

    @staticmethod
    def bench_off(request):
        raise httpx.ConnectError("refused", request=request)

    async def handle_async_request(self, request):
        if request.url.port == 1234:
            self.bench_requests.append(request)
            return self.bench(request)
        return await self.real.handle_async_request(request)

    async def aclose(self):
        await self.real.aclose()


def listener(port, ip="127.0.0.1", status=psutil.CONN_LISTEN):
    """A row of psutil.net_connections()."""
    return SimpleNamespace(laddr=SimpleNamespace(ip=ip, port=port), status=status)


@pytest.fixture
def network(monkeypatch):
    """Something seems to listen on the bench's port, so that `bench` gets asked."""
    connections = psutil.net_connections
    monkeypatch.setattr(psutil, "net_connections", lambda kind: [*connections(kind), listener(1234)])
    return Network()


@pytest.fixture
def models(tmp_path):
    cards = load_cards(ROOT / "model_cards")
    folder = tmp_path / "models"
    folder.mkdir()
    for card in cards.values():
        (folder / card.file).write_bytes(b"x")
    return find_models(cards, tmp_path / "vault", {}, folder).models


@pytest.fixture
async def make(tmp_path, models, network):
    """Builds servers on free ports, and stops them all at the end."""
    servers = []

    def build(**kwargs):
        chat = ChatSettings(server_port=free_port(), data_dir=tmp_path / f"data{len(servers)}")
        servers.append(ModelServer(models, chat, **{"command": FAKE, "bench_url": BENCH, "transport": network,
                                                    **kwargs}))
        return servers[-1]

    yield build
    for server in servers:
        await server.stop()


def my_children():
    """Without conhost.exe, which Windows adds for each hidden console."""
    children = []
    for child in psutil.Process().children(recursive=True):
        with suppress(psutil.NoSuchProcess):
            if child.name().lower() != "conhost.exe":
                children.append(child)
    return children


async def until(condition):
    with anyio.fail_after(10):
        while not condition():
            await asyncio.sleep(0.01)


def answers(status, **kwargs):
    return lambda request: httpx.Response(status, **kwargs)


# -- the key ----------------------------------------------------------------------


async def test_starts_with_a_new_key_each_time(make):
    first, second = make(), make()
    await first.start()
    await second.start()
    assert first.key != second.key and min(len(first.key), len(second.key)) >= 43
    async with httpx.AsyncClient(trust_env=False) as client:
        url = first.base_url.removesuffix("/v1") + "/running"
        assert (await client.get(url)).status_code == 401
        assert (await client.get(url, headers={"Authorization": f"Bearer {second.key}"})).status_code == 401
        assert (await client.get(url, headers={"Authorization": f"Bearer {first.key}"})).status_code == 200


async def test_key_is_not_on_the_command_line_or_in_files(make):
    server = make()
    await server.start()
    await server.ensure(GEMMA)
    children = my_children()
    assert children and all(server.key not in " ".join(child.cmdline()) for child in children)
    files = [path for path in server.chat.data_dir.rglob("*") if path.is_file()]
    assert {path.name for path in files} == {"llama-swap.yaml", "llama-swap.log"}
    assert all(server.key.encode() not in path.read_bytes() for path in files)


async def test_key_is_not_sent_to_the_bench_or_in_errors(make, network, monkeypatch):
    monkeypatch.setenv("FAKE_LOAD_FAILS", "1")
    server = make()
    await server.start()
    with pytest.raises(ServerError) as failed:
        await server.ensure(GEMMA)
    [asked] = network.bench_requests
    assert "authorization" not in asked.headers
    assert server.key not in f"{failed.value!r} {failed.value} {server!r}"


async def test_child_gets_no_cloud_keys(make, monkeypatch):
    for name in ("GEMINI_API_KEY", "TAVILY_API_KEY", "GITHUB_TOKEN", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "secret")
    # llama-server reads these as flags: a prompt log, another key file, tools.
    for name in ("LLAMA_ARG_LOG_PROMPTS_DIR", "LLAMA_ARG_API_KEY_FILE", "llama_arg_tools", "LLAMA_LOG_FILE",
                 "Llama_Log_Verbosity"):
        monkeypatch.setenv(name, "secret")
    monkeypatch.setenv("LLAMA_API_KEY", "somebody else's")
    server = make()
    await server.start()
    [child] = my_children()
    env = child.environ()
    assert "secret" not in env.values()
    assert env["LLAMA_API_KEY"] == server.key and env["LLAMA_SERVER"]


# -- loading ----------------------------------------------------------------------


async def test_ensure_loads_once(make):
    server = make()
    await server.start()
    assert await server.loaded() is None
    assert await server.ensure(GEMMA) > 0
    assert await server.loaded() == GEMMA
    assert await server.ensure(GEMMA) == 0.0
    assert await server.ensure(QWEN) > 0
    assert await server.loaded() == QWEN


async def test_unload_leaves_nothing_loaded(make):
    server = make()
    await server.start()
    await server.ensure(GEMMA)
    await server.unload()
    assert await server.loaded() is None


async def test_load_refused_while_bench_has_a_model(make, network):
    server = make()
    await server.start()
    await server.ensure(GEMMA)
    network.bench = answers(200, json={"running": [{"model": "qwen3.5-9b", "state": "starting"}]})
    asked = len(network.bench_requests)
    assert await server.ensure(GEMMA) == 0.0            # loaded already, so the bench is not asked
    assert len(network.bench_requests) == asked
    await server.unload()
    with pytest.raises(ServerError, match="benchmark's server has a model loaded") as refused:
        await server.ensure(QWEN)
    assert refused.value.code == "bench_busy"
    assert await server.loaded() is None


async def test_bench_server_off_or_empty_is_fine(make, network):
    server = make()
    await server.start()
    assert await server.ensure(GEMMA) > 0
    network.bench = answers(200, json={"running": []})
    assert await server.ensure(QWEN) > 0
    assert [str(request.url) for request in network.bench_requests] == [f"{BENCH}/running"] * 2


def times_out(request):
    raise httpx.ReadTimeout("slow", request=request)


@pytest.mark.parametrize("bench", [
    answers(500), answers(200, text="not json"), answers(200, json={"error": "unexpected endpoint"}),
    answers(200, json=[]), answers(200, json={"running": None}), answers(200, json={"running": ["m1"]}), times_out,
])
async def test_unreadable_bench_answer_refuses(make, network, bench):
    server = make()
    await server.start()
    network.bench = bench
    with pytest.raises(ServerError) as refused:
        await server.ensure(GEMMA)
    assert refused.value.code == "bench_unknown"
    assert await server.loaded() is None


async def test_nothing_is_connected_to_when_nothing_listens(make, network, monkeypatch):
    """Windows takes 2 seconds to refuse a connection."""
    threads, rows = [], [listener(1234, ip="192.168.1.5"), listener(1234, status=psutil.CONN_ESTABLISHED)]

    def net_connections(kind):
        threads.append(threading.current_thread())
        return rows

    def connect(*args, **kwargs):
        raise AssertionError("connected")

    monkeypatch.setattr(psutil, "net_connections", net_connections)
    monkeypatch.setattr(chat_server.socket, "create_connection", connect)
    server = make()
    await server.start()
    assert await server.ensure(GEMMA) > 0
    assert not network.bench_requests
    assert len(threads) == 2 and threading.main_thread() not in threads     # the page stays responsive


@pytest.mark.parametrize("error", [psutil.AccessDenied(), OSError("no table"), RuntimeError("odd")])
async def test_connects_when_the_listeners_cannot_be_listed(make, network, monkeypatch, error):
    monkeypatch.setattr(chat_server, "PORT_WAIT_S", 0)

    def net_connections(kind):
        raise error

    monkeypatch.setattr(psutil, "net_connections", net_connections)
    server = make()
    with socket.create_server(("127.0.0.1", server.chat.server_port)):
        with pytest.raises(ServerError) as taken:
            await server.start()
    assert taken.value.code == "port_taken"
    server = make()
    await server.start()
    network.bench = answers(500)
    with pytest.raises(ServerError) as refused:
        await server.ensure(GEMMA)
    assert refused.value.code == "bench_unknown"
    network.bench = network.bench_off
    assert await server.ensure(GEMMA) > 0


@pytest.mark.parametrize("ip", ["127.0.0.1", "0.0.0.0", "::1", "::"])
def test_finds_a_listener_on_every_local_address(monkeypatch, ip):
    monkeypatch.setattr(psutil, "net_connections", lambda kind: [listener(80), listener(1234, ip=ip)])
    assert chat_server._listens(1234) is True and chat_server._listens(1235) is False


async def test_real_listener_that_does_not_speak_http_refuses(make):
    async def hang_up(reader, writer):
        writer.close()

    async with await asyncio.start_server(hang_up, "127.0.0.1", 0) as bench:
        server = make(transport=None, bench_url=f"http://127.0.0.1:{bench.sockets[0].getsockname()[1]}")
        await server.start()
        with pytest.raises(ServerError) as refused:
            await server.ensure(GEMMA)
    assert refused.value.code == "bench_unknown"
    assert await server.loaded() is None


async def test_failed_load_names_the_model(make, monkeypatch):
    monkeypatch.setenv("FAKE_LOAD_FAILS", "1")
    server = make()
    await server.start()
    with pytest.raises(ServerError) as failed:
        await server.ensure(QWEN)
    assert failed.value.code == "load_failed"
    assert str(failed.value) == "Qwen3.5 9B did not load. Details are in llama-swap.log."


@pytest.fixture
def make_loading(make, monkeypatch):
    """A server whose loads take a while. It has connections of its own, as in the app: closing one client
    of the shared `network` would cut off a load under way in another."""
    monkeypatch.setenv("FAKE_LOAD_S", "0.6")
    return lambda: make(transport=None, bench_url=f"http://127.0.0.1:{free_port()}")


async def start_loading(server):
    await server.start()
    load = asyncio.create_task(server.ensure(GEMMA))
    await until(lambda: len(my_children()) == 2)
    return load


async def test_cancelled_load_is_given_up(make_loading):
    server = make_loading()
    load = await start_loading(server)
    load.cancel()
    with pytest.raises(asyncio.CancelledError):
        await load
    assert len(my_children()) == 1
    await asyncio.sleep(0.7)                            # longer than the load would have taken
    assert await server.loaded() is None
    assert await server.ensure(QWEN) > 0
    assert await server.loaded() == QWEN


async def test_next_load_waits_until_the_last_one_is_given_up(make_loading, monkeypatch):
    server = make_loading()
    await server.start()
    unload = server.unload

    async def slow_unload():
        await asyncio.sleep(0.2)
        await unload()

    monkeypatch.setattr(server, "unload", slow_unload)
    scope = anyio.CancelScope()                         # cancels again at every await, so ensure() cannot wait

    async def cancel_the_load():
        await until(lambda: len(my_children()) == 2)
        scope.cancel()

    cancelling = asyncio.create_task(cancel_the_load())
    with scope:
        await server.ensure(GEMMA)
    await cancelling
    assert scope.cancelled_caught
    assert await server.ensure(QWEN) > 0
    await asyncio.sleep(0.3)
    assert await server.loaded() == QWEN


async def test_cancelled_load_does_not_wait_for_a_hanging_unload(make_loading, monkeypatch):
    server = make_loading()
    load = await start_loading(server)
    unload, answer = server.unload, asyncio.Event()

    async def hanging_unload():
        await answer.wait()
        await unload()

    monkeypatch.setattr(server, "unload", hanging_unload)
    started = time.perf_counter()
    load.cancel()
    with pytest.raises(asyncio.CancelledError):
        await load
    assert time.perf_counter() - started < 1.5
    following = asyncio.create_task(server.ensure(QWEN))
    await asyncio.sleep(0.1)
    assert not following.done() and await server.loaded() != QWEN
    answer.set()
    assert await following > 0
    assert await server.loaded() == QWEN


async def test_load_that_takes_too_long_is_given_up(make_loading, monkeypatch):
    monkeypatch.setattr(chat_server, "LOAD_S", 0.2)
    server = make_loading()
    await server.start()
    with pytest.raises(ServerError) as failed:
        await server.ensure(GEMMA)
    assert failed.value.code == "load_failed" and len(my_children()) == 1
    await asyncio.sleep(0.5)                            # with LOAD_S, longer than the load would have taken
    assert await server.loaded() is None
    monkeypatch.setattr(chat_server, "LOAD_S", 5)
    assert await server.ensure(GEMMA) > 0


async def test_failure_to_give_up_a_load_is_ignored(make_loading, monkeypatch):
    server = make_loading()
    load = await start_loading(server)

    async def fail():
        raise ServerError("server_down")

    monkeypatch.setattr(server, "unload", fail)
    load.cancel()
    with pytest.raises(asyncio.CancelledError):
        await load


@pytest.mark.parametrize("load_answers_first", [False, True])
async def test_stop_during_a_load_is_not_the_models_fault(make_loading, monkeypatch, load_answers_first):
    server = make_loading()
    load = await start_loading(server)
    stop_tree = chat_server._stop_tree

    def end_the_load_then_the_server(child, job):
        httpx.post(server.base_url.removesuffix("/v1") + "/api/models/unload", trust_env=False,
                   headers={"Authorization": f"Bearer {server.key}"})
        time.sleep(0.1)
        stop_tree(child, job)

    if load_answers_first:
        monkeypatch.setattr(chat_server, "_stop_tree", end_the_load_then_the_server)
    await server.stop()
    with pytest.raises(ServerError) as failed:
        await load
    assert failed.value.code == "server_down"


# -- starting and stopping ----------------------------------------------------------


async def test_taken_port_is_reported(make, monkeypatch):
    monkeypatch.setattr(chat_server, "PORT_WAIT_S", 0.2)
    server = make()
    with socket.create_server(("127.0.0.1", server.chat.server_port)) as other:
        with pytest.raises(ServerError, match=f"port {server.chat.server_port}") as taken:
            await server.start()
        assert taken.value.code == "port_taken"
        socket.create_connection(other.getsockname(), timeout=1).close()     # still there
    assert not my_children() and not server.chat.data_dir.exists()


async def test_a_port_that_comes_free_is_waited_for(make):
    """An app that is closing frees its page's port before its llama-swap has ended."""
    server = make()
    with socket.create_server(("127.0.0.1", server.chat.server_port)):
        start = asyncio.create_task(server.start())
        await asyncio.sleep(0.3)
        assert not start.done() and not my_children()
    await start
    assert await server.loaded() is None


async def test_a_start_that_waits_for_the_port_can_be_cancelled(make):
    server = make()
    with socket.create_server(("127.0.0.1", server.chat.server_port)):
        start = asyncio.create_task(server.start())
        await asyncio.sleep(0.2)
        start.cancel()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(start, 1)
        await asyncio.wait_for(server.stop(), 1)
    assert not my_children()


async def test_stop_ends_the_children(make):
    server = make()
    await server.start()
    await server.ensure(GEMMA)
    children = my_children()
    assert len(children) == 2                           # the server, and the model it runs
    await server.stop()
    assert not [child for child in children if child.is_running()]
    await server.stop()                                 # a second stop is harmless


async def test_starts_again_after_a_stop_with_an_empty_log(make):
    server = make()
    server.chat.data_dir.mkdir()
    log = server.chat.data_dir / "llama-swap.log"
    log.write_text("from last time")
    await server.start()
    await server.stop()
    assert "from last time" not in log.read_text()
    await server.start()
    assert await server.ensure(GEMMA) > 0


async def test_a_second_start_is_refused(make):
    server = make()
    await server.start()
    with pytest.raises(RuntimeError, match="already"):
        await server.start()
    assert await server.loaded() is None                # the first one is still up


async def test_server_that_exits_at_once_is_reported(make):
    server = make(command=[PYTHON, "-c", "print('bad config'); raise SystemExit(1)"])
    with pytest.raises(ServerError) as failed:
        await server.start()
    assert failed.value.code == "server_down"
    assert "bad config" in (server.chat.data_dir / "llama-swap.log").read_text()


async def test_server_that_never_answers_is_stopped(make, monkeypatch):
    monkeypatch.setattr(chat_server, "START_S", 0.3)
    server = make(command=[PYTHON, "-c", "import time; time.sleep(60)"])
    with pytest.raises(ServerError) as failed:
        await server.start()
    assert failed.value.code == "server_down" and not my_children()


async def test_stop_while_the_server_comes_up(make):
    server = make(command=[PYTHON, "-c", "import time; time.sleep(60)"])
    start = asyncio.create_task(server.start())
    await until(my_children)
    await server.stop()
    assert not my_children()
    with pytest.raises(ServerError) as failed:
        await start
    assert failed.value.code == "server_down"


async def test_stop_during_the_port_check(make, monkeypatch):
    checking, go_on = threading.Event(), threading.Event()

    def slow_check(port):
        checking.set()
        go_on.wait(5)
        return False

    monkeypatch.setattr(chat_server, "_port_answers", slow_check)
    server = make()
    start = asyncio.create_task(server.start())
    await until(checking.is_set)
    stop = asyncio.create_task(server.stop())
    await asyncio.sleep(0.05)
    go_on.set()
    await stop
    assert not my_children()
    with pytest.raises(ServerError) as failed:
        await start
    assert failed.value.code == "server_down" and not my_children()


async def test_start_that_was_stopped_leaves_the_next_one_alone(make):
    server = make()
    first = asyncio.create_task(server.start())
    await until(my_children)
    await server.stop()
    await server.start()                                # before the first has seen that its child is gone
    with pytest.raises(ServerError):
        await first
    assert await server.loaded() is None                # the second one is up


async def test_stop_after_a_cancelled_stop_waits_for_the_end(make, monkeypatch):
    go_on, calls, stop_tree = threading.Event(), [], chat_server._stop_tree

    def slow_stop(child, job):
        calls.append(child)
        go_on.wait(5)
        stop_tree(child, job)

    monkeypatch.setattr(chat_server, "_stop_tree", slow_stop)
    server = make()
    await server.start()
    first = asyncio.create_task(server.stop())
    await until(lambda: calls)
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
    second = asyncio.create_task(server.stop())
    await asyncio.sleep(0.05)
    assert not second.done() and my_children()
    go_on.set()
    await second
    assert not my_children() and len(calls) == 1        # a job must not be closed twice


async def test_program_that_cannot_run_is_reported(make, tmp_path):
    with pytest.raises(ServerError) as failed:
        await make(command=[str(tmp_path / "missing")]).start()
    assert failed.value.code == "server_down" and isinstance(failed.value.__cause__, OSError)


async def test_failed_cleanup_does_not_hide_why_start_failed(make, monkeypatch):
    stop_tree = chat_server._stop_tree

    def stop_then_fail(child, job):
        stop_tree(child, job)
        raise PermissionError("access denied")

    with monkeypatch.context() as patch, pytest.raises(ServerError) as failed:
        patch.setattr(chat_server, "_stop_tree", stop_then_fail)
        await make(command=[PYTHON, "-c", "raise SystemExit(1)"]).start()
    assert failed.value.code == "server_down"


async def test_dead_server_is_reported(make):
    server = make()
    await server.start()
    [child] = my_children()
    child.kill()
    child.wait()
    for call in (server.loaded(), server.ensure(GEMMA), server.unload()):
        with pytest.raises(ServerError) as failed:
            await call
        assert failed.value.code == "server_down"


async def test_missing_programs_are_reported(make, monkeypatch, tmp_path):
    monkeypatch.setattr(chat_server.shutil, "which", lambda name: None)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setattr(chat_server, "LLAMA_CPP", tmp_path / "llama.cpp")
    with pytest.raises(ServerError, match="README") as failed:
        await make(command=None).start()
    assert failed.value.code == "not_installed"


def test_finds_the_installed_programs(monkeypatch, tmp_path):
    monkeypatch.setattr(chat_server.shutil, "which", lambda name: None)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    swap = tmp_path / "Microsoft" / "WinGet" / "Packages" / "mostlygeek.llama-swap_x" / "llama-swap.exe"
    swap.parent.mkdir(parents=True)
    swap.write_bytes(b"x")
    assert chat_server._find_llama_swap() == str(swap)
    monkeypatch.setattr(chat_server.shutil, "which", lambda name: f"/bin/{name}")
    assert chat_server._find_llama_swap() == "/bin/llama-swap"

    monkeypatch.setattr(chat_server, "LLAMA_CPP", tmp_path / "llama.cpp")
    assert chat_server._find_llama_server() is None
    build = tmp_path / "llama.cpp" / "b1"
    build.mkdir(parents=True)
    (tmp_path / "llama.cpp" / "current.txt").write_text(f"{build}\r\n")
    assert chat_server._find_llama_server() is None     # the folder is named, but holds no server
    (build / "llama-server.exe").write_bytes(b"x")
    assert chat_server._find_llama_server() == build / "llama-server.exe"


# -- the stand-in itself, which later chat tests lean on -------------------------------


async def ask(server, text, timeout=5.0):
    """(answer, reasoning) as streamed."""
    body = {"model": GEMMA, "messages": [{"role": "user", "content": text}], "stream": True}
    said = {"content": "", "reasoning_content": ""}
    async with httpx.AsyncClient(trust_env=False, timeout=timeout,
                                 headers={"Authorization": f"Bearer {server.key}"}) as client:
        try:
            async with client.stream("POST", f"{server.base_url}/chat/completions", json=body) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: {"):
                        for choice in json.loads(line[6:])["choices"]:
                            for name in said:
                                said[name] += choice["delta"].get(name) or ""
        except httpx.RemoteProtocolError:
            said["content"] += "<dropped>"
        last = (await client.post(server.base_url.removesuffix("/v1") + "/fake/last")).json()
    assert last == body
    return said["content"], said["reasoning_content"]


async def test_stand_in_replies(make):
    server = make()
    await server.start()
    assert await ask(server, "hello there") == (f"{GEMMA}: hello there", "")
    assert await ask(server, "think hard") == (f"{GEMMA}: think hard", "Let me think.")
    assert await ask(server, "die now please") == (f"{GEMMA}: die <dropped>", "")
    started = time.perf_counter()
    assert await ask(server, "slow") == (f"{GEMMA}: slow", "")
    assert time.perf_counter() - started >= 0.4
    with pytest.raises(httpx.ReadTimeout):
        await ask(server, "hang", timeout=0.3)
    assert await server.loaded() == GEMMA               # a hanging reply does not block the rest


# -- Windows: the job that ends the model with the app ---------------------------------


async def test_child_that_cannot_join_the_job_is_stopped(make, monkeypatch):
    children = []

    def refuse(child):
        children.append(child)
        raise OSError("no job")

    monkeypatch.setattr(chat_server, "_end_with_this_process", refuse)
    server = make()
    with pytest.raises(ServerError) as failed:
        await server.start()
    assert failed.value.code == "server_down" and str(failed.value.__cause__) == "no job"
    assert children[0].poll() is not None


@pytest.mark.parametrize("job, job_ends_it", [(7, True), (7, False), (None, False)])
def test_stopping_copes_with_a_child_that_may_not_be_terminated(monkeypatch, job, job_ends_it):
    """Windows denies terminate() on a process that is already ending."""
    child = subprocess.Popen([PYTHON, "-c", "import time; time.sleep(60)"])
    closed, asked = [], []

    def close_job(handle):
        closed.append(handle)
        if job_ends_it:
            psutil.Process(child.pid).kill()

    def denied():
        asked.append("terminate")
        raise PermissionError("access denied")

    monkeypatch.setattr(chat_server, "_close_job", close_job)
    monkeypatch.setattr(chat_server, "STOP_S", 5 if job_ends_it else 0.1)
    monkeypatch.setattr(child, "terminate", denied)
    chat_server._stop_tree(child, job)
    assert child.poll() is not None
    assert closed == ([job] if job else []) and asked == ([] if job else ["terminate"])


@pytest.mark.skipif(ctypes.sizeof(ctypes.c_void_p) != 8, reason="64-bit layout")
def test_job_limits_have_the_size_windows_expects():
    assert ctypes.sizeof(chat_server._JobLimits) == 144


@pytest.mark.skipif(sys.platform != "win32", reason="Job Objects are Windows only")
def test_closing_the_job_ends_the_child():
    child = subprocess.Popen([PYTHON, "-c", "import time; time.sleep(60)"])
    chat_server._close_job(chat_server._end_with_this_process(child))
    child.wait(5)


# -- other models -----------------------------------------------------------------------


async def test_change_models_starts_again_with_the_same_key(make, models):
    server = make()
    server.models = {GEMMA: models[GEMMA]}
    await server.start()
    await server.ensure(GEMMA)
    key, before = server.key, my_children()
    await server.change_models(models)
    assert server.key == key and await server.loaded() is None
    assert not {child.pid for child in before} & {child.pid for child in my_children()}
    other = next(model_id for model_id in models if model_id != GEMMA)
    await server.ensure(other)
    assert await server.loaded() == other


async def test_change_models_that_fails_goes_back_to_the_ones_before(make, models, monkeypatch):
    server = make()
    await server.start()
    launch = server._launch

    def fail_with_the_new_ones():
        if server.models is not models:
            raise OSError("no")
        return launch()
    monkeypatch.setattr(server, "_launch", fail_with_the_new_ones)
    with pytest.raises(ServerError) as error:
        await server.change_models({})
    assert error.value.code == "server_down" and server.models is models
    await server.ensure(GEMMA)


@pytest.mark.parametrize("works", [True, False])
async def test_a_change_that_fails_keeps_its_log(make, models, monkeypatch, works):
    server = make()
    await server.start()
    good, launch = server._command, server._launch

    def bad_with_the_new_ones():
        text = "old models" if server.models is models else "bad model"
        bad = [PYTHON, "-c", f"print('{text}'); raise SystemExit(1)"]
        server._command = good if works and server.models is models else bad
        return launch()
    monkeypatch.setattr(server, "_launch", bad_with_the_new_ones)
    with pytest.raises(chat_server.ModelsNotChanged) as error:
        await server.change_models({})
    assert (error.value.code, error.value.works, error.value.log) == ("server_down", works, "llama-swap-failed.log")
    folder = server.chat.data_dir
    assert "bad model" in (folder / "llama-swap-failed.log").read_text()
    assert "bad model" not in (folder / "llama-swap.log").read_text()


async def test_a_change_that_fails_before_the_server_ran_names_no_log(make, models, monkeypatch):
    server = make()
    await server.start()
    launch = server._launch

    def fail():
        if server.models is not models:
            raise ServerError("not_installed")
        return launch()
    monkeypatch.setattr(server, "_launch", fail)
    with pytest.raises(chat_server.ModelsNotChanged) as error:
        await server.change_models({})
    assert (error.value.code, error.value.works, error.value.log) == ("not_installed", True, "")


async def test_change_models_can_be_cancelled(make, models, monkeypatch):
    server = make()
    await server.start()
    waiting = asyncio.Event()

    async def never(child):
        waiting.set()
        await asyncio.sleep(60)
    monkeypatch.setattr(server, "_wait_until_up", never)
    changing = asyncio.create_task(server.change_models({}))
    await waiting.wait()
    changing.cancel()
    await asyncio.wait({changing}, timeout=5)
    assert changing.cancelled() and server.models is models and my_children() == []
