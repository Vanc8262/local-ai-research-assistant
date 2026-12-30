"""Chat presets in Open WebUI: one per agent profile with front_end = "chat".

Open WebUI 0.14.3's models API, checked against its source (routers/models.py):
  GET  /api/v1/models/model?id=<id>   the preset, or 404 when there is none
  POST /api/v1/models/create          body ModelForm: id, base_model_id, name, params, meta
  POST /api/v1/models/model/update    body ModelForm; leaves the access grants, and is_active
                                      when it is left out
An update replaces params and meta whole, so it starts from the preset as it is now and changes
only what comes from the profile. What was set in Open WebUI beside that stays.

Open WebUI's own tools are turned off in every preset. They are on by default, an admin passes every
permission check, and one of them (manage_tool) runs model-written Python on the server. The tool
servers a preset lists do not depend on that setting.

Web search is never given to a preset. A tool server connected to Open WebUI is global, so a
private chat could switch it on.
"""
from __future__ import annotations

import httpx

from .profiles import TOOL_PORTS, Profile, system_prompt

CHAT_TOOLS = tuple(tool for tool in TOOL_PORTS if tool != "web-search")


class WebUIError(RuntimeError):
    """A preset that could not be saved, in words for the user. Never holds the API key."""


def preset_id(name: str) -> str:
    return f"agent-{name}"


def preset_payload(profile: Profile) -> dict:
    """The ModelForm for one profile: what `chat sync` owns in Open WebUI."""
    tools = [tool for tool in profile.tools if tool in CHAT_TOOLS]
    with_tools = f"tools: {', '.join(tools)}" if tools else "no tools"
    return {"id": preset_id(profile.name), "name": f"{profile.name} ({profile.served_model})",
            "base_model_id": profile.served_model, "params": {"system": system_prompt(profile)},
            "meta": {"description": f"The {profile.name} agent ({profile.privacy}), {with_tools}.",
                     "toolIds": [f"server:mcp:{tool}" for tool in tools],
                     # Without file_context, attached documents never reach the model.
                     "capabilities": {"builtin_tools": False, "file_context": True}}}


def web_search_note(profiles: list[Profile]) -> str | None:
    """One line for the chat profiles that list web-search and do not get it here."""
    names = [p.name for p in profiles
             if p.front_end == "chat" and p.privacy == "public" and "web-search" in p.tools]
    if not names:
        return None
    return (f"No web search in the chat page for {', '.join(names)}: it works in OpenCode agents "
            "and `python -m assistant research --public`.")


def sync_presets(base_url: str, api_key: str, profiles: list[Profile], client: httpx.Client) -> list[str]:
    """Create or update the preset of each chat profile; one line about each."""
    if not (api_key.isascii() and api_key.isprintable()):
        # httpx would quote the whole header in its error.
        raise WebUIError("OPENWEBUI_API_KEY holds characters a key cannot have; copy it again")
    headers = {"Authorization": f"Bearer {api_key}"}
    api = f"{base_url.rstrip('/')}/api/v1/models"
    return [_sync(api, headers, profile, client) for profile in profiles if profile.front_end == "chat"]


def _sync(api: str, headers: dict, profile: Profile, client: httpx.Client) -> str:
    wanted = preset_payload(profile)
    name = wanted["id"]
    found = _send(client, "GET", f"{api}/model", name, headers=headers, params={"id": name})
    if found is None:
        _send(client, "POST", f"{api}/create", name, headers=headers, json=wanted)
        return f"created {name}"
    if found.get("write_access") is False:
        # Open WebUI hides the params from a reader, so merging would start from nothing.
        raise WebUIError(f"{name}: this API key's user may not change the preset; use the admin account's key")
    meta = found.get("meta") or {}
    # file_context is only a default: the user's own value stays.
    capabilities = {"file_context": True, **(meta.get("capabilities") or {}), "builtin_tools": False}
    body = {**wanted, "params": {**(found.get("params") or {}), **wanted["params"]},
            "meta": {**meta, **wanted["meta"], "capabilities": capabilities}}
    _send(client, "POST", f"{api}/model/update", name, headers=headers, json=body)
    return f"updated {name}"


def _send(client: httpx.Client, method: str, url: str, name: str, **request) -> dict | None:
    """The preset in the answer; None when a GET finds none. Only the status is reported:
    error texts and answers can hold the key."""
    try:
        response = client.request(method, url, timeout=30, **request)
    except httpx.HTTPError as exc:
        raise WebUIError(f"{name}: Open WebUI did not answer ({type(exc).__name__}). "
                         "Is it running? python -m assistant up") from None
    if method == "GET" and response.status_code == 404:
        return None
    if response.status_code != 200:
        hint = "; check OPENWEBUI_API_KEY" if response.status_code in (401, 403) else ""
        raise WebUIError(f"{name}: Open WebUI refused the preset (HTTP {response.status_code}){hint}")
    try:
        data = response.json()
    except ValueError:
        data = None
    if not isinstance(data, dict):
        raise WebUIError(f"{name}: the answer was not Open WebUI's. Is something else on that port?")
    return data


def bench_model_loaded(running: list[str]) -> str | None:
    """The first loaded model that is not from the vault: a bench or research model."""
    return next((model for model in running if not model.startswith("vault/")), None)
