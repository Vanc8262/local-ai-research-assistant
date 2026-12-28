"""Model cards: model_cards/<id>.toml says how one vault model runs.

A card holds what is true of the model (which file, context size, sampling for each way of
running it), not of a task. It is strict on purpose: the values end up in a server command
line, so a typo should stop here with the card's name, not show up as odd model behaviour.
"""
from __future__ import annotations

import json
import math
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from . import vault

ID_RE = re.compile(r"[a-z0-9][a-z0-9.\-]{0,47}")
MODE_RE = re.compile(r"[a-z][a-z-]{0,23}")
SAMPLING_KEYS = ("temperature", "top_p", "top_k", "min_p", "presence_penalty", "repeat_penalty", "repeat_last_n")
CARD_KEYS = ("id", "vault", "file", "context", "draft", "extra_flags", "modes")
MIN_CONTEXT, MAX_CONTEXT = 2048, 262144
DRAFT_CONTEXT = 32768      # what fits this PC's GPU for the models measured so far


class CardError(ValueError):
    """A model card that cannot be used."""


@dataclass(frozen=True)
class Mode:
    name: str
    thinking: bool
    sampling: dict[str, float]


@dataclass(frozen=True)
class ModelCard:
    id: str
    vault: str                  # <publisher>/<repo> in the model vault
    file: str                   # the GGUF in that folder
    context: int
    draft: str                  # optional draft GGUF in the same folder
    extra_flags: str
    modes: dict[str, Mode]
    path: Path                  # the card file itself


def served_id(card_id: str, mode: str) -> str:
    """The model name front ends show and llama-swap serves."""
    return f"vault/{card_id}@{mode}"


def load_cards(folder: Path) -> dict[str, ModelCard]:
    """Every card in `folder`, by id. One bad card raises CardError naming it."""
    cards = {}
    for path in sorted(Path(folder).glob("*.toml")):
        try:
            # utf-8-sig: some Windows editors add a byte-order mark, which tomllib rejects.
            raw = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
            raise CardError(f"{path.name}: not valid TOML ({exc})") from None
        card = _parse(raw, path)
        cards[card.id] = card
    return cards


def _parse(raw: dict, path: Path) -> ModelCard:
    def require(ok: bool, problem: str) -> None:
        if not ok:
            raise CardError(f"{path.name}: {problem}")

    unknown = sorted(set(raw) - set(CARD_KEYS))
    require(not unknown, f"unknown key(s) {', '.join(unknown)}")
    for key in ("id", "vault", "file"):
        require(isinstance(raw.get(key), str), f"{key} must be given as text")
    card_id, name, file = raw["id"], raw["vault"], raw["file"]
    require(bool(ID_RE.fullmatch(card_id)),
            f"id {card_id!r} must be 1 to 48 of a-z, 0-9, '.' and '-', starting with a letter or digit")
    require(card_id == path.stem, f"id {card_id!r} must match the file name")
    try:
        vault.model_dir(Path("."), name)
    except vault.VaultError as exc:
        raise CardError(f"{path.name}: {exc}") from None
    require(file.endswith(".gguf") and not set('/\\"') & set(file),
            f"file must be a .gguf file name with no folder or quote, not {file!r}")

    context = raw.get("context")
    require(type(context) is int and MIN_CONTEXT <= context <= MAX_CONTEXT,
            f"context must be a whole number from {MIN_CONTEXT} to {MAX_CONTEXT}, not {context!r}")
    for key in ("draft", "extra_flags"):
        value = raw.get(key, "")
        require(isinstance(value, str) and '"' not in value, f"{key} must be text with no double quote")

    tables = raw.get("modes")
    require(isinstance(tables, dict) and bool(tables), "needs at least one [modes.<name>] table")
    modes = {}
    for mode_name, table in tables.items():
        require(bool(MODE_RE.fullmatch(mode_name)), f"mode name {mode_name!r} must be lowercase letters and '-'")
        require(isinstance(table, dict), f"modes.{mode_name} must be a table")
        sampling = {key: value for key, value in table.items() if key != "thinking"}
        unknown = sorted(set(sampling) - set(SAMPLING_KEYS))
        require(not unknown, f"mode {mode_name!r} has unknown key(s) {', '.join(map(repr, unknown))}")
        for key, value in sampling.items():
            require(type(value) in (int, float) and math.isfinite(value),
                    f"mode {mode_name!r}: {key} must be a number, not {value!r}")
        thinking = table.get("thinking", False)
        require(isinstance(thinking, bool), f"mode {mode_name!r}: thinking must be true or false")
        modes[mode_name] = Mode(mode_name, thinking, sampling)

    return ModelCard(card_id, name, file, context, raw.get("draft", ""), raw.get("extra_flags", ""), modes, path)


def draft_card(card_id: str, vault_name: str, gguf: Path) -> str:
    """A starting card for a newly added model, for Van to adjust from the vendor's model page.

    Metadata comes from a downloaded file, so it is untrusted: it only reaches comments,
    stripped of anything that could end a comment line.
    """
    gguf = Path(gguf)
    meta = vault.gguf_metadata(gguf)
    context = DRAFT_CONTEXT
    trained = _trained_context(gguf, meta.get("general.architecture"))
    if trained:
        context = max(MIN_CONTEXT, min(trained, DRAFT_CONTEXT))
    template = "has one" if meta.get("tokenizer.chat_template") else "none found, so chat and tool calls may fail"
    text = "\n".join([
        "# Draft: written from the GGUF's metadata. Check it against the vendor's model page.",
        f"# Model name in the file: {_comment(meta.get('general.name'))}",
        f"# Trained context: {trained or 'not stated'}. Chat template: {template}.",
        "# The sampling below is a general starting point, not measured for this model.",
        f"id = {_toml_string(card_id)}",
        f"vault = {_toml_string(vault_name)}",
        f"file = {_toml_string(gguf.name)}",
        f"context = {context}",
        'draft = ""',
        'extra_flags = ""',
        "",
        "[modes.general]",
        "thinking = false",
        "temperature = 0.7",
        "",
    ])
    _parse(tomllib.loads(text), Path(f"{card_id}.toml"))     # never hand back a card that would not load
    return text


def _trained_context(gguf: Path, architecture: object) -> int:
    """The context length the model was trained with, or 0 if the file does not say."""
    if not isinstance(architecture, str):
        return 0
    key = f"{architecture}.context_length"
    raw = vault.gguf_metadata(gguf, wanted=(key,)).get(key)
    return int.from_bytes(raw, "little") if isinstance(raw, bytes) else 0     # numbers come back as raw bytes


def _comment(value: object) -> str:
    if not isinstance(value, str) or not value:
        return "not stated"
    return "".join(c if c.isprintable() else " " for c in value)[:200]


def _toml_string(value: str) -> str:
    # A JSON string is a valid TOML basic string, except that TOML also forbids a raw DEL.
    return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")
