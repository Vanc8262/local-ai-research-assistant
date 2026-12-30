"""Which carded models are installed, and the llama-swap config the chat serves them with.

One entry per model, not per mode: sampling and thinking travel with each request, so switching
Think on or off does not reload the model.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from pathlib import Path

from .. import vault
from ..cards import ChatCard, Mode, ModelCard
from ..config import ChatSettings
from ..swapgen import find_stored

# The flags the switch times were measured with (`lean` in services/llama-swap/config.yaml).
SERVE_FLAGS = "-ngl 99 -lm none -cram 0 -np 1 -kvu -fa auto -t 4 --no-mmproj"


@dataclass(frozen=True)
class ChatModel:
    id: str
    card: ModelCard
    chat: ChatCard
    path: Path
    draft: Path | None

    def mode(self, think: bool) -> Mode:
        """The card's thinking mode when asked for and there is one, else its plain mode."""
        return self.card.modes[self.chat.think if think and self.chat.think else self.chat.plain]

    def body(self, think: bool) -> dict:
        """What a chat request adds for this model."""
        mode = self.mode(think)
        return {**mode.sampling, "chat_template_kwargs": {"enable_thinking": mode.thinking}}


@dataclass
class Catalog:
    models: dict[str, ChatModel]
    missing: dict[str, str]     # card id -> reason
    labels: dict[str, str] = field(default_factory=dict)    # card id -> label, the missing ones too


def find_models(cards: dict[str, ModelCard], vault_dir: Path, manifest: dict, models_dir: Path) -> Catalog:
    """Each card's files: the vault's copy first, then the same file name anywhere under `models_dir`."""
    loose = _files_under(models_dir)
    stored_models = manifest.get("models", {})

    def locate(card: ModelCard, name: str, key: str) -> Path | None:
        stored = find_stored(card, stored_models)
        spelled = getattr(stored, key)
        if spelled:
            path = vault.model_dir(vault_dir, stored.name) / spelled
            if path.is_file():
                return path
        return loose.get(name.casefold())

    catalog = Catalog({}, {})
    for card_id, card in sorted(cards.items()):
        chat = card.chat or _default_chat(card)
        catalog.labels[card_id] = chat.label
        draft = chat.draft or card.draft
        lookup = replace(card, draft=draft)
        path = locate(lookup, card.file, "file")
        if path is None:
            catalog.missing[card_id] = "model file not found"
            continue
        try:
            _quoted(path)
        except ValueError as exc:       # one odd folder name must not stop the other models
            catalog.missing[card_id] = str(exc)
            continue
        draft_path = locate(lookup, draft, "draft") if draft else None
        catalog.models[card_id] = ChatModel(card_id, card, chat, path, _usable(draft_path))
    return catalog


def _default_chat(card: ModelCard) -> ChatCard:
    """For a card with no [chat] table: untested, under its own id."""
    plain = next((m.name for m in card.modes.values() if not m.thinking), next(iter(card.modes)))
    think = next((m.name for m in card.modes.values() if m.thinking), "")
    return ChatCard(card.id, (), "untested", "", plain, think, card.draft, None)


def _files_under(folder: Path) -> dict[str, Path]:
    """Every file below `folder` by lower-case name, the first in path order where a name repeats."""
    paths = sorted(Path(root) / name for root, _, names in os.walk(folder) for name in names)
    found: dict[str, Path] = {}
    for path in paths:
        found.setdefault(path.name.casefold(), path)
    return found


def server_config(models: dict[str, ChatModel], chat: ChatSettings) -> str:
    """The chat llama-swap's config. LLAMA_SERVER and LLAMA_API_KEY come from its environment."""
    lines = [
        "healthCheckTimeout: 300",
        f"startPort: {chat.first_model_port}",
        "captureBuffer: 0",             # llama-swap otherwise keeps recent prompts and replies in memory
        # A failed load's reason comes from llama-server's own output, so its log has to be kept.
        'logToStdout: "proxy,upstream"',
        "apiKeys:",
        '  - "${env.LLAMA_API_KEY}"',
        "security:",
        "  cors:",
        "    allowedOrigins:",
        f'      - "http://127.0.0.1:{chat.port}"',
        "",
    ]
    if not models:
        return "\n".join(lines + ["models: {}"]) + "\n"
    lines.append("models:")
    for model_id, model in sorted(models.items()):
        lines += [f'  "{model_id}":', f"    ttl: {chat.idle_s}", "    cmd: |", f"      {_command(model)}"]
    members = ", ".join(f'"{model_id}"' for model_id in sorted(models))
    lines += ["", "groups:", '  "chat":', "    swap: true", "    exclusive: true", f"    members: [{members}]"]
    return "\n".join(lines) + "\n"


def _command(model: ChatModel) -> str:
    parts = ['"${env.LLAMA_SERVER}" --host 127.0.0.1 --port ${PORT}', "-m", _quoted(model.path),
             "-c", str(model.card.context), "--jinja", SERVE_FLAGS]
    if model.draft:
        parts += ["--model-draft", _quoted(model.draft), "--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]
    if model.card.extra_flags:
        parts.append(model.card.extra_flags)
    return " ".join(parts)


def _usable(draft: Path | None) -> Path | None:
    """The draft, or None when its path cannot go in a command: like a missing draft, it only costs speed."""
    try:
        return draft if draft and _quoted(draft) else None
    except ValueError:
        return None


def _quoted(path: Path) -> str:
    """A path as one quoted argument. Folder names come from this PC, so cards have not checked them."""
    text = str(path).replace("\\", "/")
    if not text.isprintable() or '"' in text or "$" in text:
        raise ValueError(f"a model path cannot hold a double quote, '$' or control characters: {text!r}")
    return f'"{text}"'
