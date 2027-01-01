import asyncio
import json

import anyio
import httpx
import pytest

import fake_model
from assistant.client import UNSENDABLE, AsyncChatClient, ChatClient, ChatResult, Delta, assistant_message


def client_for(handler):
    return ChatClient("http://test/v1", "key", transport=httpx.MockTransport(handler))


def stream(*events, status=200):
    body = "".join(f"data: {e if isinstance(e, str) else json.dumps(e)}\n\n" for e in events)
    return lambda request: httpx.Response(status, content=body.encode())


def delta(**fields):
    return {"choices": [{"index": 0, "delta": fields, "finish_reason": None}]}


def test_text_reasoning_and_usage():
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        seen["auth"] = request.headers["authorization"]
        return httpx.Response(200, content=fake_model.sse({"content": "Hello there"}, reasoning="Thinking."))

    result = client_for(handler).chat("m", [{"role": "user", "content": "hi"}], temperature=0.2,
                                      max_tokens=50, seed=7, extra_body={"reasoning_effort": "low"})
    assert result.content == "Hello there" and result.reasoning == "Thinking."
    assert result.finish_reason == "stop" and not result.error and not result.tool_calls
    assert (result.prompt_tokens, result.completion_tokens, result.tokens_estimated) == (120, 40, False)
    assert result.ttft_s is not None and result.ttfa_s >= result.ttft_s and result.total_s >= result.ttfa_s
    body = seen["body"]
    assert body["stream"] is True and body["stream_options"] == {"include_usage": True}
    assert (body["model"], body["temperature"], body["max_tokens"], body["seed"]) == ("m", 0.2, 50, 7)
    assert body["reasoning_effort"] == "low" and "tools" not in body
    assert seen["auth"] == "Bearer key"


def test_tool_calls_are_reassembled_from_fragments():
    answer = {"tool_calls": [("get_weather", '{"city": "Paris"}'), ("get_stock_price", '{"ticker": "ACME"}')]}
    result = client_for(lambda r: httpx.Response(200, content=fake_model.sse(answer))).chat(
        "m", [], tools=[{"type": "function"}])
    assert [(c.name, json.loads(c.arguments)) for c in result.tool_calls] == [
        ("get_weather", {"city": "Paris"}), ("get_stock_price", {"ticker": "ACME"})]
    assert result.finish_reason == "tool_calls" and result.content == ""
    message = assistant_message(result)
    assert message["tool_calls"][1]["function"]["name"] == "get_stock_price"
    assert message["tool_calls"][0]["id"] == "call_0" and "reasoning" not in message


def test_inline_think_tags_are_split_out():
    result = client_for(stream(delta(content="<think>step one</think>"), delta(content=" Answer."), "[DONE]")).chat("m", [])
    assert result.content == "Answer." and result.reasoning == "step one"


def test_tokens_are_estimated_when_the_server_sends_no_usage():
    result = client_for(stream(delta(content="x" * 400), "[DONE]")).chat("m", [])
    assert result.tokens_estimated and result.completion_tokens == 100 and result.gen_tps is not None


def test_garbage_lines_are_ignored():
    result = client_for(stream("not json", ": comment", delta(content="ok"), "[DONE]")).chat("m", [])
    assert result.content == "ok" and not result.error


def test_http_error_and_connection_error():
    result = client_for(lambda r: httpx.Response(400, text="model not found")).chat("m", [])
    assert "HTTP 400" in result.error and "model not found" in result.error

    def refuse(request):
        raise httpx.ConnectError("refused")
    result = client_for(refuse).chat("m", [])
    assert "ConnectError" in result.error and result.completion_tokens is None


def test_error_event_in_stream():
    result = client_for(stream({"error": {"message": "context overflow"}})).chat("m", [])
    assert "context overflow" in result.error


def test_models_and_native_chat():
    client = ChatClient("http://test/v1", transport=fake_model.transport())
    assert client.server_root == "http://test"
    assert client.model_info("fake-model")["loaded_context_length"] == 8192
    assert client.model_info("other") == {}
    outcome = client.native_chat("fake-model", "q", reasoning="off")
    assert outcome["answer"] == "17:05" and outcome["stats"]["tokens_per_second"] == 30.0


def test_native_chat_reports_unsupported_setting():
    outcome = client_for(lambda r: httpx.Response(400, text="reasoning not supported")).native_chat(
        "m", "q", reasoning="off")
    assert "HTTP 400" in outcome["error"]


def test_native_chat_falls_back_to_chat_template_switch():
    seen = []

    def handler(request):
        if request.url.path == "/api/v1/chat":
            return httpx.Response(404)
        seen.append(json.loads(request.content))
        return httpx.Response(200, content=fake_model.sse({"content": "17:05"}))

    client = client_for(handler)
    on, off = (client.native_chat("m", "q", reasoning=r) for r in ("on", "off"))
    assert [b["chat_template_kwargs"] for b in seen] == [{"enable_thinking": True}, {"enable_thinking": False}]
    assert off["answer"] == "17:05" and off["stats"]["total_output_tokens"] == 40 and "error" not in on


def test_models_fall_back_to_openai_list():
    def handler(request):
        if request.url.path == "/v1/models":
            return httpx.Response(200, json={"data": [{"id": "plain"}]})
        return httpx.Response(404)
    assert client_for(handler).list_models() == [{"id": "plain"}]


def test_cut_off_reply_keeps_reasoning_tail_and_flags_a_loop():
    from assistant.client import REASONING_TAIL_CHARS, ChatResult
    looping = ChatResult(reasoning="Let me check the edge case again. " * 200, finish_reason="length")
    record = looping.timing()
    assert record["loop_suspected"] is True
    assert len(record["reasoning_tail"]) == REASONING_TAIL_CHARS

    progressing = ChatResult(reasoning="".join(f"step {i}: try value {i * 7}. " for i in range(400)),
                             finish_reason="length")
    assert progressing.timing()["loop_suspected"] is False

    answered = ChatResult(content="done", reasoning="thinking " * 50, finish_reason="stop")
    assert "reasoning_tail" not in answered.timing()

    empty = ChatResult(reasoning="The answer is 20 percent.", finish_reason="stop")
    assert empty.timing()["reasoning_tail"] == "The answer is 20 percent."


def test_bench_config_refuses_a_key_in_the_file(tmp_path, monkeypatch):
    import pytest
    from bench.config import load_config
    monkeypatch.delenv("BENCH_API_KEY", raising=False)
    path = tmp_path / "bench.toml"
    path.write_text('[server]\nbase_url = "http://127.0.0.1:1234/v1"\napi_key = "sk-oops"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="BENCH_API_KEY"):
        load_config(path)
    path.write_text('[server]\nbase_url = "http://127.0.0.1:1234/v1"\n', encoding="utf-8")
    monkeypatch.setenv("BENCH_API_KEY", "from-env")
    assert load_config(path).api_key == "from-env"


def test_shipped_bench_toml_loads_and_holds_no_key(monkeypatch):
    from pathlib import Path
    from bench.config import load_config
    monkeypatch.delenv("BENCH_BASE_URL", raising=False)
    shipped = Path(__file__).resolve().parent.parent / "bench.toml"
    assert load_config(shipped).base_url.startswith("http://127.0.0.1")   # load_config refuses a key in it


def test_streamed_logprobs_are_kept():
    first = {"choices": [{"index": 0, "delta": {"content": "Yes"}, "finish_reason": None,
                          "logprobs": {"content": [{"token": "Yes", "logprob": -0.1,
                                                    "top_logprobs": [{"token": "Yes", "logprob": -0.1},
                                                                     {"token": "No", "logprob": -2.4}]}]}}]}
    last = {"choices": [{"index": 0, "delta": {}, "finish_reason": "length", "logprobs": None}]}
    result = client_for(stream(first, last, "[DONE]")).chat("m", [{"role": "user", "content": "x"}], max_tokens=1)
    assert result.content == "Yes" and len(result.logprobs) == 1
    assert [t["token"] for t in result.logprobs[0]["top_logprobs"]] == ["Yes", "No"]


def test_draft_counts_are_read_from_timings_on_any_chunk():
    timings = {"draft_n": 30, "draft_n_accepted": 21, "predicted_n": 40}
    result = client_for(stream(delta(content="Hi"), {"choices": [], "usage": {"prompt_tokens": 5, "completion_tokens": 2},
                                                     "timings": timings}, "[DONE]")).chat("m", [])
    assert (result.draft_n, result.draft_n_accepted) == (30, 21)
    record = result.timing()
    assert (record["draft_n"], record["draft_n_accepted"]) == (30, 21)


def test_draft_counts_stay_none_without_timings():
    result = client_for(lambda r: httpx.Response(200, content=fake_model.sse({"content": "x"}))).chat("m", [])
    assert result.draft_n is None and result.draft_n_accepted is None
    assert result.timing()["draft_n"] is None


@pytest.mark.parametrize("payload", ["7", "null", '"text"', "[1]"])
def test_chat_raises_on_a_chunk_that_is_not_an_object(payload):
    with pytest.raises(AttributeError):                 # frozen: the benchmark runs on this behaviour
        client_for(stream(payload, "[DONE]")).chat("m", [])


def test_chat_request_keys_keep_their_order():
    seen = []

    def handler(request):
        seen.append(list(json.loads(request.content)))
        return httpx.Response(200, content=fake_model.sse({"content": "ok"}))

    client_for(handler).chat("m", [], seed=1, tools=[{"type": "function"}], extra_body={"top_k": 1})
    assert seen == [["model", "messages", "temperature", "max_tokens", "stream", "stream_options",
                     "seed", "tools", "top_k"]]


# -- AsyncChatClient --------------------------------------------------------------


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def streamed(handler, extra_body=None):
    client = AsyncChatClient("http://test/v1", "key", transport=httpx.MockTransport(handler))
    result = ChatResult()
    deltas = [d async for d in client.stream("m", [{"role": "user", "content": "hi"}], max_tokens=50,
                                             extra_body=extra_body or {}, result=result)]
    await client.close()
    return deltas, result


def joined(deltas):
    return "".join(d.text for d in deltas), "".join(d.reasoning for d in deltas)


@pytest.mark.anyio
async def test_stream_sends_only_what_it_is_given():
    seen = []

    def handler(request):
        seen.append((json.loads(request.content), request.headers["authorization"]))
        return httpx.Response(200, content=fake_model.sse({"content": "ok"}))

    await streamed(handler)
    await streamed(handler, {"temperature": 1.0, "top_k": 20})
    (plain, auth), (extra, _) = seen
    assert set(plain) == {"model", "messages", "max_tokens", "stream", "stream_options"}
    assert plain["stream"] is True and plain["stream_options"] == {"include_usage": True} and auth == "Bearer key"
    assert (extra["temperature"], extra["top_k"]) == (1.0, 20)


@pytest.mark.anyio
@pytest.mark.parametrize("size", [1, 2, 3, 5, 100])
async def test_inline_think_tags_go_to_reasoning(size):
    raw = "<think>a < b</thin></think>\n\nif x<3: <thing></th"
    pieces = [raw[i:i + size] for i in range(0, len(raw), size)]
    deltas, result = await streamed(stream(*[delta(content=p) for p in pieces], "[DONE]"))
    assert joined(deltas) == ("if x<3: <thing></th", "a < b</thin>")
    assert (result.content, result.reasoning) == ("if x<3: <thing></th", "a < b</thin>")


@pytest.mark.anyio
async def test_only_a_possible_tag_start_is_held_back():
    deltas, _ = await streamed(stream(delta(content="<thi"), delta(content="s> two <"), "[DONE]"))
    assert deltas == [Delta("<this> two <")]
    deltas, _ = await streamed(stream(delta(content="<think>a </thi"), delta(content="s> b"), "[DONE]"))
    assert deltas == [Delta(reasoning="a "), Delta(reasoning="</this> b")]


@pytest.mark.anyio
@pytest.mark.parametrize("size", [1, 2, 3, 7, 100])
@pytest.mark.parametrize("lead, thought", [("", ""), ("<think>hm</think>\n\n", "hm")])
async def test_a_tag_the_answer_talks_about_stays_in_the_answer(size, lead, thought):
    said = "The `<think>` tag marks reasoning."
    raw = lead + said
    pieces = [raw[i:i + size] for i in range(0, len(raw), size)]
    deltas, result = await streamed(stream(*[delta(content=p) for p in pieces], "[DONE]"))
    assert joined(deltas) == (said, thought)
    assert (result.content, result.reasoning) == (said, thought)


@pytest.mark.anyio
@pytest.mark.parametrize("bad", [{"choices": ["x"]}, {"choices": 5}, {"choices": [{"delta": "x"}]},
                                 {"choices": [{"delta": {"content": 5}}]}, {"usage": "x"}])
async def test_unreadable_chunk_keeps_the_text_so_far(bad):
    deltas, result = await streamed(stream(delta(content="so far <"), bad, delta(content="no"), "[DONE]"))
    assert result.content == joined(deltas)[0] == "so far <"
    assert result.error == "the model server sent something unreadable"


class Pieces(httpx.AsyncByteStream):
    def __init__(self, data, size):
        self.data, self.size = data, size

    async def __aiter__(self):
        for i in range(0, len(self.data), self.size):
            yield self.data[i:i + self.size]


@pytest.mark.anyio
@pytest.mark.parametrize("size", [1, 3, 1000])
@pytest.mark.parametrize("end", ["\n", "\r\n"])
async def test_lines_are_split_on_newlines_only(size, end):
    said = "a\u2028b\u2029c\x85d é 🙂"
    events = [json.dumps(delta(content=said), ensure_ascii=False), "[DONE]"]
    body = "".join(f"data: {e}{end}{end}" for e in events).encode()
    deltas, result = await streamed(lambda r: httpx.Response(200, stream=Pieces(body, size)))
    assert result.content == joined(deltas)[0] == said and result.error is None


@pytest.mark.anyio
async def test_reply_cut_off_while_thinking_is_all_reasoning():
    deltas, result = await streamed(stream(delta(content="<think>half a thou</thi"), "[DONE]"))
    assert joined(deltas) == ("", "half a thou</thi") and result.content == ""


@pytest.mark.anyio
async def test_stream_that_ends_early_is_an_error():
    deltas, result = await streamed(stream(delta(content="half")))
    assert joined(deltas)[0] == "half" and result.error == "the connection closed early"
    finished = {"choices": [{"index": 0, "delta": {"content": "x"}, "finish_reason": "stop"}]}
    assert (await streamed(stream(finished)))[1].error is None
    assert (await streamed(stream(delta(content="x"), "[DONE]")))[1].error is None


@pytest.mark.anyio
async def test_stream_errors_carry_no_server_text():
    _, result = await streamed(lambda r: httpx.Response(500, text="secret prompt"))
    assert result.error == "HTTP 500" and result.completion_tokens is None

    def refuse(request):
        raise httpx.ConnectError("secret")
    assert (await streamed(refuse))[1].error == "ConnectError"

    deltas, result = await streamed(stream("not json", "7", delta(content="a"),
                                           {"error": {"message": "secret"}}, delta(content="b"), "[DONE]"))
    assert joined(deltas)[0] == "a" and result.content == "a"
    assert result.error == "the model server reported an error"


class Stalled(httpx.AsyncByteStream):
    """One piece of an answer, then silence, as from a model that is still writing."""

    closed = False

    async def __aiter__(self):
        yield f"data: {json.dumps(delta(content='first'))}\n\n".encode()
        await anyio.sleep_forever()

    async def aclose(self):
        self.closed = True


@pytest.mark.anyio
async def test_cancelling_the_stream_closes_the_response():
    body, got = Stalled(), asyncio.Event()
    client = AsyncChatClient("http://test/v1", transport=httpx.MockTransport(
        lambda r: httpx.Response(200, stream=body)))
    result = ChatResult()

    async def read():
        async for _ in client.stream("m", [], max_tokens=5, extra_body={}, result=result):
            got.set()

    task = asyncio.create_task(read())
    with anyio.fail_after(2):
        await got.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    assert body.closed and result.content == "first" and result.total_s > 0
    await client.close()


def quota_error(*ids):
    violations = [{"quotaMetric": "zebrafinch", "quotaId": quota, "quotaValue": "20"} for quota in ids]
    return json.dumps([{"error": {"code": 429, "message": "zebrafinch", "status": "RESOURCE_EXHAUSTED", "details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": violations}]}}], indent=2)


DAY, MINUTE = "GenerateRequestsPerDayPerProjectPerModel-FreeTier", "GenerateContentInputTokensPerModelPerMinute-FreeTier"


@pytest.mark.anyio
@pytest.mark.parametrize("status, body, limit", [
    (429, quota_error(DAY), "day"), (429, quota_error(MINUTE), "minute"),
    (429, quota_error(MINUTE, DAY), "day"),             # the one that lasts longer
    (429, quota_error("zebrafinch"), ""), (429, quota_error(), ""), (429, "zebrafinch PerDay", ""), (429, "", ""),
    (429, json.dumps({"message": f'"quotaId": "{DAY}"'}), ""),      # a text that is quoted, such as the question
    (503, quota_error(DAY), ""),
])
async def test_a_429_says_which_limit_and_nothing_else(status, body, limit):
    _, result = await streamed(lambda r: httpx.Response(status, text=body))
    assert (result.error, result.limit) == (f"HTTP {status}", limit)
    assert "zebrafinch" not in repr(result)


@pytest.mark.anyio
async def test_a_429_whose_body_breaks_off_or_never_ends_is_still_a_429(monkeypatch):
    class Broken(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield quota_error(MINUTE).encode()
            raise httpx.ReadError("zebrafinch")

    class Endless(httpx.AsyncByteStream):
        async def __aiter__(self):
            while True:
                yield b" " * 10_000

    monkeypatch.setattr("assistant.client.ERROR_BODY_S", 0.05)
    for body in (Broken(), Endless(), Stalled()):
        with anyio.fail_after(2):
            _, result = await streamed(lambda r: httpx.Response(429, stream=body))
        assert (result.error, result.limit) == ("HTTP 429", "")


@pytest.mark.anyio
async def test_a_text_that_cannot_be_sent_is_a_plain_error():
    seen = []
    client = AsyncChatClient("http://test/v1", transport=httpx.MockTransport(seen.append))
    result = ChatResult()
    async for _ in client.stream("m", [{"role": "user", "content": "zebrafinch \ud800"}], max_tokens=5, extra_body={},
                                 result=result):
        pass
    await client.close()
    assert result.error == UNSENDABLE and seen == [] and "zebrafinch" not in repr(result)
