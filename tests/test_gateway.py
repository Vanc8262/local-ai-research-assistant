import asyncio
import json
from contextlib import asynccontextmanager

import anyio
import httpx
import pytest

import fake_model
from assistant.client import AsyncChatClient, ChatClient, ChatResult
from assistant.config import Settings, Tier
from assistant.gateway import Gateway, PrivacyError, stream
from assistant.runlog import RunLog, read_run


def test_model_step_logs_sent_settings(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1",
                                   model="gemma", extra_body={"top_k": 20})
    transport = httpx.MockTransport(lambda r: httpx.Response(200, content=fake_model.sse({"content": "ok"})))
    log = RunLog(tmp_path)
    Gateway(settings, log, transport=transport).ask(
        "local", [{"role": "user", "content": "hi"}], temperature=0.0, max_tokens=1500, extra_body={"x": 1})
    (step,) = [r for r in read_run(log.path) if r["event"] == "step"]
    assert step["sent"] == {"temperature": 0.0, "max_tokens": 1500,
                            "extra_body": {"top_k": 20, "x": 1}, "seed": None, "step": None}


def test_gateway_ask_uses_step(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(
        name="local", kind="local", base_url="http://localhost/v1", model="gemma",
        steps={"check": {"temperature": 0.7, "max_tokens": 2000, "thinking": False}})
    transport = httpx.MockTransport(lambda r: httpx.Response(200, content=fake_model.sse({"content": "ok"})))
    log = RunLog(tmp_path)
    gw = Gateway(settings, log, transport=transport)
    msgs = [{"role": "user", "content": "hi"}]
    gw.ask("local", msgs, step="check")
    gw.ask("local", msgs, step="check", max_tokens=3000)
    first, second = [r["sent"] for r in read_run(log.path) if r["event"] == "step"]
    assert first == {"temperature": 0.7, "max_tokens": 2000, "step": "check", "seed": None,
                     "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}
    assert second["max_tokens"] == 3000 and second["temperature"] == 0.7


def _seen_bodies(tmp_path, settings, **asks):
    bodies = []

    def handler(request):
        bodies.append(json.loads(request.content))
        return httpx.Response(200, content=fake_model.sse({"content": "ok"}))
    log = RunLog(tmp_path)
    gw = Gateway(settings, log, transport=httpx.MockTransport(handler))
    for tier, kw in asks.items():
        gw.ask(tier, [{"role": "user", "content": "hi"}], private=(tier == "local"), **kw)
    return bodies, [r["sent"] for r in read_run(log.path) if r["event"] == "step"]


def test_local_tier_gets_the_run_seed_and_cloud_tier_does_not(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_CLOUD_KEY", "k")
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["cloud"] = Tier(name="cloud", kind="cloud", base_url="http://cloud/v1", model="g",
                                   api_key_env="TEST_CLOUD_KEY")
    bodies, sent = _seen_bodies(tmp_path, settings, local={}, cloud={})
    assert bodies[0]["seed"] == 20261221 and "seed" not in bodies[1]
    assert sent[0]["seed"] == 20261221 and sent[1]["seed"] is None
    assert "seed" not in sent[0]["extra_body"]


def test_no_run_seed_sends_none(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    bodies, sent = _seen_bodies(tmp_path, settings, local={})
    assert "seed" not in bodies[0] and sent[0]["seed"] is None


def test_a_tier_seed_wins_and_is_sent_once(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma",
                                   extra_body={"seed": 20261115, "top_k": 20})
    bodies, sent = _seen_bodies(tmp_path, settings, local={})
    assert bodies[0]["seed"] == 20261115 and bodies[0]["top_k"] == 20
    assert sent[0]["seed"] == 20261115 and sent[0]["extra_body"] == {"top_k": 20}


def test_cloud_tier_sends_no_seed_even_from_its_extra_body(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_CLOUD_KEY", "k")
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["cloud"] = Tier(name="cloud", kind="cloud", base_url="http://cloud/v1", model="g",
                                   api_key_env="TEST_CLOUD_KEY", extra_body={"seed": 5, "top_k": 3})
    bodies, sent = _seen_bodies(tmp_path, settings, cloud={})
    assert "seed" not in bodies[0] and bodies[0]["top_k"] == 3
    assert sent[0]["seed"] is None and "seed" not in sent[0]["extra_body"]


# -- stream() ---------------------------------------------------------------------


@pytest.fixture
def anyio_backend():
    return "asyncio"


LOCAL = Tier(name="chat", kind="local", base_url="http://127.0.0.1:1235/v1", model="gemma")
CLOUD = Tier(name="cloud", kind="cloud", base_url="https://api.example.com/v1", model="g")


class Calls:
    """log_call, keeping the fields of each call."""

    def __init__(self):
        self.seen = []

    def __call__(self, **fields):
        self.seen.append(fields)


async def run_stream(tier, handler, marks=("local",), text="hi"):
    """(result, log calls, requests that reached the server)."""
    requests, calls, result = [], Calls(), ChatResult()

    def transport(request):
        requests.append(request)
        return handler(request)

    client = AsyncChatClient(tier.base_url, transport=httpx.MockTransport(transport))
    try:
        async for _ in stream(client, tier, [{"role": "user", "content": text}], marks=list(marks),
                              max_tokens=50, extra_body={}, result=result, log_call=calls):
            pass
    finally:
        await client.close()
    return result, calls.seen, requests


def says(*events):
    body = "".join(f"data: {e if isinstance(e, str) else json.dumps(e)}\n\n" for e in events)
    return lambda request: httpx.Response(200, content=body.encode())


OK = says({"choices": [{"delta": {"content": "ok"}, "finish_reason": "stop"}]},
          {"choices": [], "usage": {"prompt_tokens": 3, "completion_tokens": 1}}, "[DONE]")


@pytest.mark.anyio
async def test_stream_matches_chat():
    chunks = [{"choices": [{"delta": delta, "finish_reason": None}]} for delta in (
        {"reasoning_content": "Hm. "}, {"content": "<thi"}, {"content": "nk>aside</think>\n\nThe "},
        {"content": "answer."}, {"content": "\n"})]
    handler = says(*chunks, {"choices": [{"delta": {}, "finish_reason": "stop"}]},
                   {"choices": [], "usage": {"prompt_tokens": 9, "completion_tokens": 7}}, "[DONE]")
    whole = ChatClient("http://127.0.0.1:1235/v1", transport=httpx.MockTransport(handler)).chat("gemma", [])
    result, calls, _ = await run_stream(LOCAL, handler)
    for name in ("content", "reasoning", "finish_reason", "prompt_tokens", "completion_tokens",
                 "tokens_estimated", "error"):
        assert getattr(result, name) == getattr(whole, name), name
    assert (result.content, result.reasoning) == ("The answer.", "Hm. aside")
    assert result.ttft_s is not None and result.total_s >= result.ttft_s
    assert calls == [{"model": "gemma", "destination": "this PC", "outcome": "ok", "prompt_tokens": 9,
                      "completion_tokens": 7, "seconds": result.total_s}]


@pytest.mark.anyio
@pytest.mark.parametrize("marks", [["local"], ["cloud", "local"], ["cloud", "x"], ["cloud", None], []])
async def test_cloud_tier_refused_unless_every_mark_is_cloud(marks):
    calls, requests = Calls(), []
    client = AsyncChatClient(CLOUD.base_url, transport=httpx.MockTransport(requests.append))
    with pytest.raises(PrivacyError) as refusal:
        async for _ in stream(client, CLOUD, [{"role": "user", "content": "zebrafinch"}], marks=marks,
                              max_tokens=5, extra_body={}, result=ChatResult(), log_call=calls):
            pass
    await client.close()
    assert requests == [] and "zebrafinch" not in str(refusal.value)
    assert calls.seen == [{"model": "g", "destination": "api.example.com", "outcome": "blocked",
                           "prompt_tokens": None, "completion_tokens": None, "seconds": 0.0}]


@pytest.mark.anyio
async def test_cloud_tier_takes_cloud_marks():
    result, calls, requests = await run_stream(CLOUD, OK, marks=["cloud", "cloud"])
    assert result.content == "ok" and len(requests) == 1
    assert (calls[0]["outcome"], calls[0]["destination"]) == ("ok", "api.example.com")


@pytest.mark.anyio
async def test_log_has_no_text():
    marker = "zebrafinch"
    answer = says({"choices": [{"delta": {"content": marker, "reasoning": marker}}]},
                  {"error": {"message": marker}})
    for handler in (answer, lambda r: httpx.Response(500, text=marker)):
        result, calls, _ = await run_stream(LOCAL, handler, text=marker)
        assert result.error and marker not in result.error
        assert len(calls) == 1 and calls[0]["outcome"] == "error" and marker not in repr(calls)


@pytest.mark.anyio
async def test_error_names_the_status_only():
    result, _, _ = await run_stream(LOCAL, lambda r: httpx.Response(500, text="out of memory"))
    assert result.error == "HTTP 500"


@pytest.mark.anyio
async def test_unexpected_failure_is_logged_once():
    def broken(request):
        raise RuntimeError("boom")

    calls = Calls()
    client = AsyncChatClient(LOCAL.base_url, transport=httpx.MockTransport(broken))
    with pytest.raises(RuntimeError):
        async for _ in stream(client, LOCAL, [], marks=["local"], max_tokens=5, extra_body={},
                              result=ChatResult(), log_call=calls):
            pass
    await client.close()
    assert [c["outcome"] for c in calls.seen] == ["error"]


@asynccontextmanager
async def stalled_server():
    """A real server that sends one piece of an answer and then waits for the client to hang up."""
    hung_up = asyncio.Event()

    async def serve(reader, writer):
        head = await reader.readuntil(b"\r\n\r\n")
        length = int(head.lower().split(b"content-length:")[1].split()[0])
        await reader.readexactly(length)
        data = b'data: {"choices": [{"delta": {"content": "first"}}]}\n\n'
        writer.write(b"HTTP/1.1 200 OK\r\ntransfer-encoding: chunked\r\n\r\n"
                     + f"{len(data):x}".encode() + b"\r\n" + data + b"\r\n")
        await reader.read()          # returns at end of file: the client closed the connection
        hung_up.set()
        writer.close()

    server = await asyncio.start_server(serve, "127.0.0.1", 0)
    try:
        url = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}/v1"
        yield Tier(name="chat", kind="local", base_url=url, model="gemma"), hung_up
    finally:
        server.close()


@pytest.mark.anyio
async def test_closing_the_stream_closes_the_connection():
    async with stalled_server() as (tier, hung_up):
        client, calls, result = AsyncChatClient(tier.base_url), Calls(), ChatResult()
        deltas = stream(client, tier, [], marks=["local"], max_tokens=5, extra_body={}, result=result,
                        log_call=calls)
        with anyio.fail_after(2):
            assert (await anext(deltas)).text == "first"
            await deltas.aclose()
            await hung_up.wait()          # before the client itself is closed
        assert [c["outcome"] for c in calls.seen] == ["stopped"] and result.content == "first"
        await client.close()


class Stalled(httpx.AsyncByteStream):
    closed = False

    async def __aiter__(self):
        yield b'data: {"choices": [{"delta": {"content": "first"}}]}\n\n'
        await anyio.sleep_forever()

    async def aclose(self):
        self.closed = True


@pytest.mark.anyio
async def test_the_response_is_closed_before_aclose_returns():
    body = Stalled()                # not left to the garbage collector, which would close it some time later
    client = AsyncChatClient(LOCAL.base_url, transport=httpx.MockTransport(
        lambda r: httpx.Response(200, stream=body)))
    deltas = stream(client, LOCAL, [], marks=["local"], max_tokens=5, extra_body={}, result=ChatResult(),
                    log_call=Calls())
    await anext(deltas)
    await deltas.aclose()
    assert body.closed
    await client.close()


@pytest.mark.anyio
async def test_cancelling_the_reader_is_logged_as_stopped():
    async with stalled_server() as (tier, hung_up):
        client, calls, got = AsyncChatClient(tier.base_url), Calls(), asyncio.Event()

        async def read():
            async for _ in stream(client, tier, [], marks=["local"], max_tokens=5, extra_body={},
                                  result=ChatResult(), log_call=calls):
                got.set()

        task = asyncio.create_task(read())
        with anyio.fail_after(2):
            await got.wait()
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            await hung_up.wait()
        assert [c["outcome"] for c in calls.seen] == ["stopped"]
        await client.close()


@pytest.mark.anyio
async def test_client_ignores_proxy_settings(monkeypatch):
    for name in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.setenv(name, "http://127.0.0.1:9")       # nothing listens there
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.delenv(name, raising=False)
    async with stalled_server() as (tier, _):
        client = AsyncChatClient(tier.base_url)
        deltas = stream(client, tier, [], marks=["local"], max_tokens=5, extra_body={}, result=ChatResult(),
                        log_call=Calls())
        with anyio.fail_after(2):
            assert (await anext(deltas)).text == "first"
        await deltas.aclose()
        await client.close()
