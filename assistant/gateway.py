"""One interface to every model tier, with every call logged.

Gateway.ask writes the whole exchange to the run log. stream() is for the chat app and logs no text.

Privacy is default-deny: a request counts as private unless the caller says
otherwise, and a private request is never sent to a cloud tier. Stage 4 will
replace the caller's flag with a check of where the content came from.
"""
from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import aclosing
from urllib.parse import urlparse

from .client import AsyncChatClient, ChatClient, ChatResult, Delta

from .config import Settings, Tier
from .runlog import RunLog


class PrivacyError(RuntimeError):
    """A private request was addressed to a tier that leaves this PC."""


class TierNotReady(RuntimeError):
    """The tier needs an API key that is not set."""


class Gateway:
    def __init__(self, settings: Settings, log: RunLog, transport=None) -> None:
        self.settings = settings
        self.log = log
        self._transport = transport   # tests pass an httpx.MockTransport
        self._clients: dict[str, ChatClient] = {}

    def close(self) -> None:
        for client in self._clients.values():
            client.close()

    def _client(self, tier: Tier) -> ChatClient:
        if tier.name not in self._clients:
            self._clients[tier.name] = ChatClient(tier.base_url, tier.api_key, transport=self._transport)
        return self._clients[tier.name]

    def ask(self, tier_name: str, messages: list[dict], *, purpose: str = "",
            private: bool = True, max_tokens: int | None = None,
            tools: list[dict] | None = None, temperature: float | None = None,
            extra_body: dict | None = None, step: str | None = None) -> ChatResult:
        """Send one chat request to a tier and log it as a step. `extra_body` adds to the tier's own.

        With a `step`, anything not passed explicitly comes from the tier's profile for that step.
        """
        tier = self.settings.tier(tier_name)
        base = {"tier": tier.name, "tier_kind": tier.kind, "model": tier.model,
                "purpose": purpose, "private": private}
        if private and tier.kind != "local":
            self.log.step("model", **base, outcome="blocked",
                          error="private request refused by a cloud tier")
            raise PrivacyError(f"tier {tier.name!r} leaves this PC; private requests stay local")
        if not tier.ready:
            self.log.step("model", **base, outcome="not_ready", error=f"{tier.api_key_env} is not set")
            raise TierNotReady(f"tier {tier.name!r} needs the {tier.api_key_env} environment variable")

        if step:
            step_temp, step_max, step_extra = tier.for_step(step)
        else:
            step_temp, step_max, step_extra = tier.temperature, tier.max_tokens, tier.extra_body
        body_extra = {**step_extra, **(extra_body or {})}
        # Every local call carries a seed (a tier's own extra_body seed wins); it goes out once, as `seed`.
        # A cloud tier gets none: a seed in its extra_body is dropped too.
        seed = body_extra.pop("seed", self.settings.seed)
        if tier.kind != "local":
            seed = None
        sent = {"temperature": step_temp if temperature is None else temperature,
                "max_tokens": max_tokens or step_max,
                "extra_body": body_extra,
                "seed": seed,
                "step": step}
        result = self._client(tier).chat(
            tier.model, messages, tools=tools, temperature=sent["temperature"],
            max_tokens=sent["max_tokens"], seed=seed, extra_body=sent["extra_body"])
        # gen_tps counts from the first streamed token. Cloud tiers that think without
        # streaming it send the whole answer at the end, so overall_tps is the fair comparison.
        overall_tps = (round(result.completion_tokens / result.total_s, 3)
                       if result.completion_tokens and result.total_s > 0 else None)
        self.log.step("model", **base, outcome="error" if result.error else "ok",
                      **result.timing(), overall_tps=overall_tps, error=result.error,
                      sent=sent, prompt=messages, answer=result.content)
        return result


async def stream(client: AsyncChatClient, tier: Tier, messages: list[dict], *, marks: list[str],
                 max_tokens: int, extra_body: dict, result: ChatResult,
                 log_call: Callable[..., None], before_send: Callable[[], None] | None = None
                 ) -> AsyncIterator[Delta]:
    """Stream one reply from a tier and log the call, never its text.

    `marks` says where the content in `messages` may go. A tier that leaves this PC needs all of them
    to be "cloud"; anything else, including none, counts as private. `before_send` runs once connected, right
    before the first byte, and raises PrivacyError if the request may not go after all.
    """
    outcome = "stopped"           # what stays if the caller closes or cancels before the end
    try:
        if tier.kind != "local" and not (marks and all(mark == "cloud" for mark in marks)):
            outcome = "blocked"
            raise PrivacyError(f"tier {tier.name!r} leaves this PC; only content marked cloud may go there")
        try:
            # aclosing: closing this generator must close the response now, not when it is collected.
            async with aclosing(client.stream(tier.model, messages, max_tokens=max_tokens,
                                              extra_body=extra_body, result=result,
                                              before_send=before_send)) as deltas:
                async for delta in deltas:
                    yield delta
        except Exception as exc:
            outcome = "blocked" if isinstance(exc, PrivacyError) else "error"
            raise
        outcome = "error" if result.error else "ok"
    finally:
        destination = "this PC" if tier.kind == "local" else urlparse(tier.base_url).hostname
        log_call(model=tier.model, destination=destination,
                 outcome=outcome, prompt_tokens=result.prompt_tokens,
                 completion_tokens=result.completion_tokens, seconds=result.total_s)
