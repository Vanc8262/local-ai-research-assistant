"""A small client for OpenAI-compatible chat servers (LM Studio, llama.cpp,
and hosted APIs that speak the same protocol).

Requests are streamed so the client can time the first token itself instead of
trusting server-reported numbers, which differ between servers.
"""
from __future__ import annotations

import asyncio
import json
import re
import time
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field

import httpx

THINK_RE = re.compile(r"<think>(.*?)</think>", re.DOTALL)
REASONING_TAIL_CHARS = 1500   # reasoning kept in the results for cut-off or empty replies
ERROR_BODY = 65_536           # bytes of a 429's body that are looked at
ERROR_BODY_S = 5.0            # and how long it may take to arrive
# The name of the limit, in Google's words. A quote inside a text is written \", so a question cannot pass for it.
QUOTA_RE = re.compile(rb'"quotaId"\s{0,9}:\s{0,9}"[\w-]{0,200}?Per(Minute|Day)')
UNSENDABLE = "the text holds a character that cannot be sent"
REPEAT_PROBE_CHARS = 200      # a repeat of this much text at the end counts as a loop


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: str  # raw JSON text exactly as the model produced it


@dataclass
class ChatResult:
    content: str = ""
    reasoning: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    finish_reason: str | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    tokens_estimated: bool = False
    ttft_s: float | None = None   # time to the first token of any kind
    ttfa_s: float | None = None   # time to the first answer token (after reasoning)
    total_s: float = 0.0
    error: str | None = None
    limit: str = ""               # the limit that a 429 names: "minute", "day", or "" when it names none
    # per-token logprobs when the request asked for them (OpenAI format: token, logprob, top_logprobs)
    logprobs: list[dict] = field(default_factory=list)
    # speculative decoding (MTP or a draft model): llama-server's `timings` on a streamed chunk
    draft_n: int | None = None
    draft_n_accepted: int | None = None

    @property
    def gen_tps(self) -> float | None:
        """Generated tokens per second, measured after the first token."""
        if not self.completion_tokens or self.ttft_s is None:
            return None
        span = self.total_s - self.ttft_s
        return self.completion_tokens / span if span > 0 else None

    @property
    def prompt_tps(self) -> float | None:
        """Prompt tokens per second. Approximate: includes network and queue time."""
        if not self.prompt_tokens or not self.ttft_s:
            return None
        return self.prompt_tokens / self.ttft_s

    @property
    def no_answer(self) -> bool:
        """True when the model produced neither answer text nor a tool call."""
        return not self.content.strip() and not self.tool_calls

    @property
    def loop_suspected(self) -> bool:
        """True when the end of the reasoning repeats a passage seen earlier in it."""
        probe = self.reasoning[-REPEAT_PROBE_CHARS:].strip()
        return len(probe) >= REPEAT_PROBE_CHARS // 2 and probe in self.reasoning[:-REPEAT_PROBE_CHARS]

    def timing(self) -> dict:
        record = {
            "ttft_s": _round(self.ttft_s),
            "ttfa_s": _round(self.ttfa_s),
            "total_s": _round(self.total_s),
            "gen_tps": _round(self.gen_tps),
            "prompt_tps": _round(self.prompt_tps),
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "tokens_estimated": self.tokens_estimated,
            "reasoning_chars": len(self.reasoning),
            "finish_reason": self.finish_reason,
            "draft_n": self.draft_n,
            "draft_n_accepted": self.draft_n_accepted,
        }
        # When a reply is cut off or empty, keep the end of the reasoning so you can
        # see whether the model was looping or still making progress.
        if self.reasoning and (self.finish_reason == "length" or self.no_answer):
            record["loop_suspected"] = self.loop_suspected
            record["reasoning_tail"] = self.reasoning[-REASONING_TAIL_CHARS:]
        return record


def _round(value: float | None, digits: int = 3) -> float | None:
    return None if value is None else round(value, digits)


def assistant_message(result: ChatResult) -> dict:
    """The assistant turn to append to a conversation. Reasoning is not sent back."""
    message: dict = {"role": "assistant", "content": result.content or ""}
    if result.tool_calls:
        message["tool_calls"] = [
            {"id": call.id, "type": "function",
             "function": {"name": call.name, "arguments": call.arguments}}
            for call in result.tool_calls
        ]
    return message


class ChatClient:
    def __init__(self, base_url: str, api_key: str = "", timeout_s: float = 900.0,
                 transport: httpx.BaseTransport | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        timeout = httpx.Timeout(timeout_s, connect=10.0)
        self.http = httpx.Client(headers=headers, timeout=timeout, transport=transport)

    @property
    def server_root(self) -> str:
        """Server address without the /v1 suffix, for LM Studio's own REST API."""
        return re.sub(r"/v1$", "", self.base_url)

    def close(self) -> None:
        self.http.close()

    # -- OpenAI-compatible chat ------------------------------------------------

    def chat(self, model: str, messages: list[dict], *, tools: list[dict] | None = None,
             temperature: float = 0.0, max_tokens: int = 3000, seed: int | None = None,
             extra_body: dict | None = None) -> ChatResult:
        body: dict = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        if seed is not None:
            body["seed"] = seed
        if tools:
            body["tools"] = tools
        body.update(extra_body or {})

        result = ChatResult()
        calls: dict[int, dict] = {}
        started = time.perf_counter()
        try:
            with self.http.stream("POST", f"{self.base_url}/chat/completions", json=body) as resp:
                if resp.status_code >= 400:
                    resp.read()
                    result.error = f"HTTP {resp.status_code}: {resp.text[:500]}"
                else:
                    for line in resp.iter_lines():
                        if not line.startswith("data:"):
                            continue
                        payload = line[5:].strip()
                        if payload == "[DONE]":
                            break
                        try:
                            chunk = json.loads(payload)
                        except json.JSONDecodeError:
                            continue
                        self._absorb(chunk, result, calls, started)
        except httpx.HTTPError as exc:
            result.error = f"{type(exc).__name__}: {exc}"
        result.total_s = time.perf_counter() - started

        result.tool_calls = [
            ToolCall(id=slot["id"] or f"call_{index}", name=slot["name"], arguments=slot["arguments"])
            for index, slot in sorted(calls.items())
        ]
        # Some servers leave reasoning inline as <think>...</think>; split it out.
        inline = THINK_RE.findall(result.content)
        if inline:
            result.reasoning += "".join(inline)
            result.content = THINK_RE.sub("", result.content)
        result.content = result.content.strip()
        if result.completion_tokens is None and not result.error:
            produced = result.content + result.reasoning + "".join(c.arguments for c in result.tool_calls)
            result.completion_tokens = max(1, len(produced) // 4)
            result.tokens_estimated = True
        return result

    @staticmethod
    def _absorb(chunk: dict, result: ChatResult, calls: dict[int, dict], started: float) -> None:
        if chunk.get("error"):
            result.error = json.dumps(chunk["error"])[:500]
            return
        timings = chunk.get("timings")
        if isinstance(timings, dict):
            result.draft_n = timings.get("draft_n", result.draft_n)
            result.draft_n_accepted = timings.get("draft_n_accepted", result.draft_n_accepted)
        usage = chunk.get("usage")
        if usage:
            result.prompt_tokens = usage.get("prompt_tokens", result.prompt_tokens)
            result.completion_tokens = usage.get("completion_tokens", result.completion_tokens)
        for choice in chunk.get("choices") or []:
            delta = choice.get("delta") or {}
            text = delta.get("content") or ""
            thought = delta.get("reasoning_content") or delta.get("reasoning") or ""
            if not isinstance(thought, str):
                thought = ""
            tool_deltas = delta.get("tool_calls") or []
            if (text or thought or tool_deltas) and result.ttft_s is None:
                result.ttft_s = time.perf_counter() - started
            if (text or tool_deltas) and result.ttfa_s is None:
                result.ttfa_s = time.perf_counter() - started
            result.content += text
            result.reasoning += thought
            for part in tool_deltas:
                slot = calls.setdefault(part.get("index", 0), {"id": "", "name": "", "arguments": ""})
                function = part.get("function") or {}
                if part.get("id"):
                    slot["id"] = part["id"]
                if function.get("name") and not slot["name"]:
                    slot["name"] = function["name"]
                slot["arguments"] += function.get("arguments") or ""
            content_probs = (choice.get("logprobs") or {}).get("content")
            if isinstance(content_probs, list):
                result.logprobs += [p for p in content_probs if isinstance(p, dict)]
            if choice.get("finish_reason"):
                result.finish_reason = choice["finish_reason"]

    # -- LM Studio's own REST API (best effort; other servers fall back) ---------

    def list_models(self) -> list[dict]:
        """Model details from LM Studio if available, else the plain OpenAI list."""
        for url in (f"{self.server_root}/api/v0/models", f"{self.base_url}/models"):
            try:
                resp = self.http.get(url, timeout=15.0)
                if resp.status_code == 200:
                    data = resp.json().get("data")
                    if isinstance(data, list):
                        return data
            except (httpx.HTTPError, ValueError):
                continue
        return []

    def model_info(self, model: str) -> dict:
        for entry in self.list_models():
            if entry.get("id") == model:
                return entry
        return {}

    def native_chat(self, model: str, prompt: str, *, reasoning: str,
                    temperature: float = 0.0, max_output_tokens: int = 2000) -> dict:
        """One request with reasoning on or off. LM Studio's /api/v1/chat has a `reasoning`
        setting ("off", "low", "medium", "high", "on") and returns its own stats; other
        servers (404 there) get the chat template's enable_thinking switch instead."""
        body = {
            "model": model, "input": prompt, "reasoning": reasoning,
            "temperature": temperature, "max_output_tokens": max_output_tokens,
            "stream": False, "store": False,
        }
        started = time.perf_counter()
        try:
            resp = self.http.post(f"{self.server_root}/api/v1/chat", json=body)
        except httpx.HTTPError as exc:
            return {"error": f"{type(exc).__name__}: {exc}"}
        wall = round(time.perf_counter() - started, 3)
        if resp.status_code == 404:   # not LM Studio (llama-server): use the chat template's switch
            return self._template_reasoning(model, prompt, reasoning=reasoning, temperature=temperature,
                                            max_output_tokens=max_output_tokens)
        if resp.status_code >= 400:
            return {"error": f"HTTP {resp.status_code}: {resp.text[:300]}", "wall_s": wall}
        try:
            data = resp.json()
        except ValueError:
            return {"error": "response was not JSON", "wall_s": wall}
        text = ""
        for item in data.get("output") or []:
            if isinstance(item, dict) and item.get("type") == "message":
                content = item.get("content")
                text += content if isinstance(content, str) else json.dumps(content)
        return {"wall_s": wall, "stats": data.get("stats") or {}, "answer": text.strip()}

    def _template_reasoning(self, model: str, prompt: str, *, reasoning: str, temperature: float,
                            max_output_tokens: int) -> dict:
        """Reasoning on/off for servers without LM Studio's /api/v1/chat. llama-server passes
        chat_template_kwargs to the model's chat template; Qwen3.5 and Gemma 4 read
        enable_thinking from it."""
        result = self.chat(model, [{"role": "user", "content": prompt}], temperature=temperature,
                           max_tokens=max_output_tokens,
                           extra_body={"chat_template_kwargs": {"enable_thinking": reasoning != "off"}})
        if result.error:
            return {"error": result.error, "wall_s": _round(result.total_s)}
        timing = result.timing()
        stats = {"tokens_per_second": timing["gen_tps"], "time_to_first_token": timing["ttft_s"],
                 "total_output_tokens": timing["completion_tokens"], "reasoning_chars": timing["reasoning_chars"]}
        return {"wall_s": timing["total_s"], "stats": stats, "answer": result.content.strip()}


# -- Streaming for the chat app ------------------------------------------------


@dataclass
class Delta:
    """A new piece of a streamed reply."""
    text: str = ""
    reasoning: str = ""


_DONE = object()


def _event(line: str) -> object:
    """A streamed line's chunk, _DONE for the closing marker, or None for a line to skip."""
    if not line.startswith("data:"):
        return None
    payload = line[5:].strip()
    if payload == "[DONE]":
        return _DONE
    try:
        chunk = json.loads(payload)
    except json.JSONDecodeError:
        return None
    return chunk if isinstance(chunk, dict) else None


async def _lines(resp: httpx.Response) -> AsyncIterator[str]:
    """Lines split on newlines only: aiter_lines also splits on U+2028, which JSON may hold unescaped."""
    resp.encoding = "utf-8"
    held = ""
    async for text in resp.aiter_text():
        *lines, held = (held + text).split("\n")
        for line in lines:
            yield line.removesuffix("\r")
    if held:
        yield held.removesuffix("\r")


def once_connected(check: Callable[[], None]) -> dict:
    """What a request takes as `extensions` to run `check` when its connection is up and nothing of it has been sent.
    What `check` raises ends the request and comes through as it is."""
    async def trace(event: str, info: dict) -> None:
        if event.endswith(".send_request_headers.started"):         # http11 or http2
            check()

    return {"trace": trace}


async def _limit(resp: httpx.Response) -> str:
    """Which limit a 429 is about. The longer one if it names both, and none if its body does not arrive well."""
    body = b""
    try:
        async with asyncio.timeout(ERROR_BODY_S):
            async for part in resp.aiter_bytes():
                body += part
                if len(body) > ERROR_BODY:
                    break
    except (httpx.HTTPError, TimeoutError):
        return ""
    named = set(QUOTA_RE.findall(body))
    return "day" if b"Day" in named else "minute" if named else ""


class _ThinkSplitter:
    """Sends inline <think>...</think> text to reasoning as it arrives, even when a tag is cut between chunks."""

    def __init__(self) -> None:
        self.inside = False
        self.answered = False   # answer text has been shown: a later <think> is the answer talking about it
        self.held = ""          # the end of the last chunk, which may be the start of a tag

    def feed(self, text: str) -> tuple[str, str]:
        """(answer, reasoning) that can be shown now."""
        parts = ["", ""]
        rest = self.held + text
        while True:
            tag = "</think>" if self.inside else "<think>"
            before, found, after = rest.partition(tag)
            if not found or (not self.inside and (self.answered or before.strip())):
                break
            parts[self.inside] += before
            self.inside, rest = not self.inside, after
        keep = next((n for n in range(len(tag) - 1, 0, -1) if rest.endswith(tag[:n])), 0)
        shown = rest[:len(rest) - keep]
        if not self.inside and (self.answered or shown.strip()):
            self.answered, keep, shown = True, 0, rest
        parts[self.inside] += shown
        self.held = rest[len(rest) - keep:] if keep else ""
        return parts[0], parts[1]

    def flush(self) -> tuple[str, str]:
        """What was held back, once no more text can complete a tag."""
        held, self.held = self.held, ""
        return ("", held) if self.inside else (held, "")


class AsyncChatClient:
    """Streams a reply piece by piece. Closing or cancelling the stream hangs up, which stops the model."""

    def __init__(self, base_url: str, api_key: str = "", timeout_s: float = 900.0,
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        timeout = httpx.Timeout(timeout_s, connect=10.0)
        # trust_env off: a proxy set in the environment must never see a prompt.
        self.http = httpx.AsyncClient(headers=headers, timeout=timeout, transport=transport, trust_env=False)

    async def close(self) -> None:
        await self.http.aclose()

    async def stream(self, model: str, messages: list[dict], *, max_tokens: int, extra_body: dict,
                     result: ChatResult, before_send: Callable[[], None] | None = None) -> AsyncIterator[Delta]:
        """Yield the reply as it arrives and fill `result`. Errors go to result.error, without server text.
        `before_send` runs once connected, which can take seconds, and can still stop the request by raising."""
        body = {"model": model, "messages": messages, "max_tokens": max_tokens,
                "stream": True, "stream_options": {"include_usage": True}, **extra_body}
        think = _ThinkSplitter()

        def take(answer: str, reasoning: str) -> Delta:
            if not result.content:
                answer = answer.lstrip()
            result.content += answer
            result.reasoning += reasoning
            return Delta(answer, reasoning)

        started = time.perf_counter()
        done = False
        extensions = once_connected(before_send) if before_send else None
        try:
            try:
                async with self.http.stream("POST", f"{self.base_url}/chat/completions", json=body,
                                            extensions=extensions) as resp:
                    if resp.status_code >= 300:
                        result.error = f"HTTP {resp.status_code}"      # never the body: it can quote the prompt
                        if resp.status_code == 429:
                            result.limit = await _limit(resp)
                    else:
                        async for line in _lines(resp):
                            chunk = _event(line)
                            if chunk is _DONE:
                                done = True
                                break
                            if chunk is None:
                                continue
                            # _absorb appends to the result; take back the new text so it can be split first.
                            content, reasoning = result.content, result.reasoning
                            result.content = result.reasoning = ""
                            try:
                                ChatClient._absorb(chunk, result, {}, started)
                            except (AttributeError, TypeError):      # not the shape the protocol says
                                result.content, result.reasoning = content, reasoning
                                result.error = "the model server sent something unreadable"
                                break
                            answer, inline = think.feed(result.content)
                            thought = result.reasoning + inline
                            result.content, result.reasoning = content, reasoning
                            delta = take(answer, thought)
                            if delta.text or delta.reasoning:
                                yield delta
                            if result.error:
                                result.error = "the model server reported an error"
                                break
                        if not (done or result.finish_reason or result.error):
                            result.error = "the connection closed early"
            except httpx.HTTPError as exc:
                result.error = type(exc).__name__
            except UnicodeEncodeError:          # half of a surrogate pair. The error holds the whole request
                result.error = UNSENDABLE
            delta = take(*think.flush())
            if delta.text or delta.reasoning:
                yield delta
        finally:
            result.total_s = time.perf_counter() - started
            result.content = result.content.strip()
            if result.completion_tokens is None and not result.error:     # no usage: about 4 characters a token
                result.completion_tokens = max(1, len(result.content + result.reasoning) // 4)
                result.tokens_estimated = True
