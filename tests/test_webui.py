"""Open WebUI presets, the bench-model check and the compose service. No server or Docker needed."""
import json
import re
from pathlib import Path

import httpx
import pytest

from assistant import webui
from assistant.profiles import TOOL_PORTS, Profile
from assistant.swapgen import EMBED_ID

ROOT = Path(__file__).resolve().parent.parent
KEY = "sk-secret-123"


def profile(tmp_path, name="chat", front_end="chat", privacy="private", tools=()):
    prompt, rule = tmp_path / f"{name}.md", tmp_path / "core.md"
    prompt.write_text(f"You are {name}.", encoding="utf-8")
    rule.write_text("Say what you do not know.", encoding="utf-8")
    return Profile(name, front_end, "gemma-4-e4b", "general", prompt, (rule,), privacy, tuple(tools),
                   "deny", "deny", {"*": "ask"})


class Server:
    """Open WebUI's models API as 0.14.3 answers it."""

    def __init__(self, existing=None, refuse=None):
        self.models, self.refuse, self.requests = dict(existing or {}), refuse, []

    def __call__(self, request):
        self.requests.append(request)
        if self.refuse:
            return httpx.Response(self.refuse, json={"detail": f"no {KEY}"})
        if request.method == "GET":
            found = self.models.get(request.url.params["id"])
            return httpx.Response(200, json=found) if found else httpx.Response(404, json={"detail": "not found"})
        body = json.loads(request.content)
        self.models[body["id"]] = body
        return httpx.Response(200, json=body)

    def sync(self, profiles, key=KEY):
        with httpx.Client(transport=httpx.MockTransport(self)) as client:
            return webui.sync_presets("http://127.0.0.1:3000", key, profiles, client)

    def posted(self):
        return [(r.url.path, json.loads(r.content)) for r in self.requests if r.method == "POST"]


def test_preset_private_has_no_web_search(tmp_path):
    made = webui.preset_payload(profile(tmp_path, tools=("files", "codex", "web-search", "offline-docs")))
    assert made["meta"]["toolIds"] == ["server:mcp:codex", "server:mcp:offline-docs"]


def test_preset_public_has_no_web_search_either(tmp_path):
    public = profile(tmp_path, privacy="public", tools=("web-search",))
    assert webui.preset_payload(public)["meta"]["toolIds"] == []
    note = webui.web_search_note([public])
    assert "OpenCode" in note and "research --public" in note and "chat" in note and "\n" not in note


def test_preset_turns_open_webuis_own_tools_off(tmp_path):
    """They are on when nothing is said, and one of them runs model-written Python on the server."""
    assert webui.preset_payload(profile(tmp_path))["meta"]["capabilities"] == {
        "builtin_tools": False, "file_context": True}


@pytest.mark.parametrize("before, after", [
    ({"vision": True, "builtin_tools": True, "citations": False},
     {"vision": True, "builtin_tools": False, "citations": False, "file_context": True}),
    ({"vision": False}, {"vision": False, "builtin_tools": False, "file_context": True}),
    ({"file_context": False}, {"file_context": False, "builtin_tools": False}),     # the user's own choice
    (None, {"builtin_tools": False, "file_context": True}),
])
def test_an_update_turns_them_off_and_keeps_the_other_capabilities(tmp_path, before, after):
    server = Server({"agent-chat": {"id": "agent-chat", "params": {}, "meta": {"capabilities": before}}})
    server.sync([profile(tmp_path)])
    [(_, body)] = server.posted()
    assert body["meta"]["capabilities"] == after


def test_no_web_search_note_without_a_public_chat_profile_that_lists_it(tmp_path):
    assert webui.web_search_note([profile(tmp_path, tools=("codex",)),
                                  profile(tmp_path, "coder", "opencode", "public", ("web-search",))]) is None


def test_preset_system_prompt_includes_rules(tmp_path):
    made = webui.preset_payload(profile(tmp_path))
    assert made["id"] == "agent-chat" and made["name"] == "chat (vault/gemma-4-e4b@general)"
    assert made["base_model_id"] == "vault/gemma-4-e4b@general"
    assert "You are chat." in made["params"]["system"]
    assert "Say what you do not know." in made["params"]["system"]
    assert made["meta"]["description"]


def test_sync_presets_posts_each_chat_profile(tmp_path):
    server = Server()
    done = server.sync([profile(tmp_path), profile(tmp_path, "coder", "opencode"),
                        profile(tmp_path, "researcher", tools=("codex",))])
    assert done == ["created agent-chat", "created agent-researcher"]
    assert [(path, body["id"]) for path, body in server.posted()] == [
        ("/api/v1/models/create", "agent-chat"), ("/api/v1/models/create", "agent-researcher")]
    assert all(r.headers["Authorization"] == f"Bearer {KEY}" for r in server.requests)


def test_sync_presets_keeps_what_the_user_changed_in_open_webui(tmp_path):
    old = {"id": "agent-chat", "name": "old", "base_model_id": "vault/old@general", "write_access": True,
           "params": {"system": "old", "temperature": 0.2},
           "meta": {"description": "old", "toolIds": ["x"], "profile_image_url": "/me.png", "tags": [{"name": "t"}]},
           "access_grants": [], "is_active": False}
    server = Server({"agent-chat": old})
    assert server.sync([profile(tmp_path)]) == ["updated agent-chat"]
    [(path, body)] = server.posted()
    assert path == "/api/v1/models/model/update"
    assert body["params"]["temperature"] == 0.2 and "You are chat." in body["params"]["system"]
    assert body["meta"]["profile_image_url"] == "/me.png" and body["meta"]["tags"] == [{"name": "t"}]
    assert body["meta"]["toolIds"] == [] and body["base_model_id"] == "vault/gemma-4-e4b@general"
    # left out, so Open WebUI keeps its own: a preset the user turned off stays off
    assert "is_active" not in body and "access_grants" not in body


def test_sync_presets_leaves_a_preset_it_may_not_change(tmp_path):
    server = Server({"agent-chat": {"id": "agent-chat", "write_access": False, "params": {}, "meta": {}}})
    with pytest.raises(webui.WebUIError, match="agent-chat"):
        server.sync([profile(tmp_path)])
    assert not server.posted()


@pytest.mark.parametrize("status", [401, 403, 500])
def test_refused_preset_names_the_status_and_never_the_key(tmp_path, status):
    with pytest.raises(webui.WebUIError) as caught:
        Server(refuse=status).sync([profile(tmp_path)])
    assert str(status) in str(caught.value) and KEY not in str(caught.value)


@pytest.mark.parametrize("key", [KEY + "\nX: y", KEY + "é"])
def test_an_impossible_key_is_refused_without_showing_it(tmp_path, key):
    with pytest.raises(webui.WebUIError) as caught:
        Server().sync([profile(tmp_path)], key=key)
    assert KEY not in str(caught.value)


def test_a_server_that_is_not_open_webui_gives_a_plain_error(tmp_path):
    def down(request):
        raise httpx.ConnectError(f"boom {KEY}")
    for handler in (down, lambda request: httpx.Response(200, text="<html>")):
        with httpx.Client(transport=httpx.MockTransport(handler)) as client, \
                pytest.raises(webui.WebUIError) as caught:
            webui.sync_presets("http://127.0.0.1:3000", KEY, [profile(tmp_path)], client)
        assert KEY not in str(caught.value)


def test_bench_model_loaded():
    assert webui.bench_model_loaded(["gemma-4-e4b-qat"]) == "gemma-4-e4b-qat"
    assert webui.bench_model_loaded(["vault/x@general"]) is None
    assert webui.bench_model_loaded(["vault/tools-embed", "qwen3.5-9b"]) == "qwen3.5-9b"
    assert webui.bench_model_loaded([]) is None


def services() -> dict[str, str]:
    text = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    body = text.split("\nservices:\n", 1)[1].split("\nvolumes:\n", 1)[0]
    parts = re.split(r"^  ([a-z][a-z-]*):\n", body, flags=re.MULTILINE)
    return dict(zip(parts[1::2], parts[2::2]))


def test_compose_chat_profile_only():
    found = services()
    assert 'profiles: ["chat"]' in found["open-webui"] and "127.0.0.1:3000:8080" in found["open-webui"]
    assert "profiles" not in found["searxng"] and "profiles" not in found["kiwix"]
    assert "WEBUI_SECRET_KEY:" not in found["open-webui"]


def test_compose_connects_the_local_tool_servers_and_never_web_search():
    line = re.search(r"TOOL_SERVER_CONNECTIONS: '(.*)'", services()["open-webui"]).group(1)
    connections = json.loads(line)
    assert {c["info"]["id"]: c["url"] for c in connections} == {
        name: f"http://host.docker.internal:{port}/mcp"
        for name, port in TOOL_PORTS.items() if name != "web-search"}
    for c in connections:
        assert c["type"] == "mcp" and c["auth_type"] == "none" and c["config"]["enable"] is True
        assert c["config"]["access_grants"] == [{"principal_type": "user", "principal_id": "*",
                                                 "permission": "read"}]


def setting(name: str) -> str:
    """One environment value of the chat page, without its quotes."""
    [value] = re.findall(rf"^      {name}: (.*)$", services()["open-webui"], flags=re.MULTILINE)
    return re.sub(r"\s+#.*$", "", value).strip("'\"")


def test_compose_turns_off_what_runs_code_on_the_server():
    assert json.loads(setting("DEFAULT_MODEL_METADATA")) == {
        "capabilities": {"builtin_tools": False, "file_context": True}}
    for name in ("ENABLE_TOOLS", "ENABLE_FUNCTIONS", "ENABLE_AUTOMATIONS"):
        assert setting(name) == "false"
    # Either would take the codex and offline-docs servers away too.
    assert not re.search(r"^ +ENABLE_(PLUGINS|TOOL_SERVERS):", services()["open-webui"], flags=re.MULTILINE)


def test_compose_embeds_through_llama_swap():
    """Otherwise Open WebUI downloads an embedding model and loads it inside its 1 GB."""
    # These names win over the RAG_ ones, which the image may set.
    assert setting("EMBEDDING_ENGINE") == "openai"
    assert setting("EMBEDDING_MODEL") == EMBED_ID
    assert "RAG_EMBEDDING" not in services()["open-webui"]
