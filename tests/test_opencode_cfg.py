"""The OpenCode config made from a profile: local model only, and no more than the profile grants."""
from dataclasses import replace
from pathlib import Path

import pytest

from assistant.cards import load_cards
from assistant.opencode_cfg import render_opencode
from assistant.profiles import FORCED_DENY, load_profiles

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def coder():
    return load_profiles(ROOT / "agents", load_cards(ROOT / "model_cards"))["coder"]


def test_render_local_provider_only(coder):
    config = render_opencode(coder, [coder.prompt, *coder.rules])
    assert config["enabled_providers"] == ["local"] and list(config["provider"]) == ["local"]
    assert config["share"] == "disabled" and config["autoupdate"] is False
    assert config["model"] == config["small_model"] == "local/vault/qwen3.5-9b@coding"
    assert list(config["provider"]["local"]["models"]) == ["vault/qwen3.5-9b@coding"]
    assert config["provider"]["local"]["options"]["baseURL"] == "http://127.0.0.1:1234/v1"
    assert config["instructions"] == [p.as_posix() for p in (coder.prompt, *coder.rules)]


def test_render_permissions_include_forced_denies(coder):
    permission = render_opencode(coder, [])["permission"]
    assert list(permission["bash"])[-len(FORCED_DENY):] == list(FORCED_DENY)
    assert all(permission["bash"][pattern] == "deny" for pattern in FORCED_DENY)
    assert (permission["edit"], permission["webfetch"], permission["websearch"]) == ("ask", "deny", "deny")
    assert permission["external_directory"] == "ask"


def test_render_grants_only_the_listed_tools(coder):
    bare = replace(coder, tools=(), edit="allow")
    config = render_opencode(bare, [])
    assert config["permission"]["bash"] == {"*": "deny"} and config["permission"]["edit"] == "deny"
    assert config["mcp"] == {}


def test_render_private_profile_has_no_web_search(coder):
    assert sorted(render_opencode(coder, [])["mcp"]) == ["codex", "offline-docs"]
    assert render_opencode(coder, [])["mcp"]["codex"] == {
        "type": "remote", "url": "http://127.0.0.1:8771/mcp", "enabled": True}
    # Loading already refuses this; rendering refuses it again, so no URL can slip through.
    forced = replace(coder, tools=("web-search",), web="allow")
    config = render_opencode(forced, [])
    assert config["mcp"] == {} and "8773" not in str(config)
    assert config["permission"]["webfetch"] == config["permission"]["websearch"] == "deny"


def test_render_public_web_search_has_privacy_header(coder):
    public = replace(coder, privacy="public", tools=("web-search",), web="ask")
    config = render_opencode(public, [])
    assert config["mcp"]["web-search"]["headers"] == {"X-Assistant-Privacy": "public"}
    assert config["mcp"]["web-search"]["url"] == "http://127.0.0.1:8773/mcp"
    assert config["permission"]["webfetch"] == config["permission"]["websearch"] == "ask"


@pytest.mark.parametrize("context, output", [(32768, 8192), (131072, 8192), (8192, 2048)])
def test_render_context_limit(coder, context, output):
    models = render_opencode(coder, [], context=context)["provider"]["local"]["models"]
    assert models[coder.served_model]["limit"] == {"context": context, "output": output}
    assert "limit" not in render_opencode(coder, [])["provider"]["local"]["models"][coder.served_model]
