"""An agent profile as an OpenCode config: the local model only, and no more than the profile grants."""
from __future__ import annotations

from pathlib import Path

from .profiles import TOOL_PORTS, Profile


def render_opencode(profile: Profile, instructions: list[Path],
                    llama_url: str = "http://127.0.0.1:1234/v1", context: int | None = None) -> dict:
    """The opencode.json for one session. `files` and `shell` are built into OpenCode and allowed
    unless denied here, so a profile without them gets a deny; only the other tools are MCP servers.
    `context` is the server's context size: told it, OpenCode compacts before the context is full."""
    model = profile.served_model
    entry: dict = {"name": model}
    if context is not None:
        entry["limit"] = {"context": context, "output": min(8192, context // 4)}
    public = profile.privacy == "public"     # anything else is private: no web, whatever the rest says
    web = profile.web if public else "deny"
    mcp = {}
    for tool in profile.tools:
        if tool not in TOOL_PORTS or (tool == "web-search" and not public):
            continue
        mcp[tool] = {"type": "remote", "url": f"http://127.0.0.1:{TOOL_PORTS[tool]}/mcp", "enabled": True}
        if tool == "web-search":
            mcp[tool]["headers"] = {"X-Assistant-Privacy": "public"}
    return {
        "$schema": "https://opencode.ai/config.json",
        "share": "disabled",
        "autoupdate": False,
        "provider": {"local": {"npm": "@ai-sdk/openai-compatible", "name": "llama-swap (local)",
                               "options": {"baseURL": llama_url},
                               "models": {model: entry}}},
        "enabled_providers": ["local"],
        "model": f"local/{model}",
        "small_model": f"local/{model}",
        "instructions": [Path(path).as_posix() for path in instructions],
        "permission": {"edit": profile.edit if "files" in profile.tools else "deny",
                       "webfetch": web, "websearch": web, "external_directory": "ask",
                       "bash": dict(profile.bash) if "shell" in profile.tools else {"*": "deny"}},
        "mcp": mcp,
    }
