"""Model cards: model_cards/<id>.toml says how one vault model runs.

A card holds what is true of the model (which file, context size, sampling for each way of
running it), not of a task. It is strict on purpose: the values end up in a server command
line, so a typo should stop here with the card's name, not show up as odd model behaviour.
"""
from __future__ import annotations

import json
import os
import re
import struct
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from . import vault

ID_RE = re.compile(r"[a-z0-9][a-z0-9.\-]{0,47}")
MODE_RE = re.compile(r"[a-z][a-z-]{0,23}")
VAULT_RE = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")
SAMPLING_KEYS = ("temperature", "top_p", "top_k", "min_p", "presence_penalty", "repeat_penalty", "repeat_last_n")
CARD_KEYS = ("id", "vault", "file", "context", "draft", "extra_flags", "modes", "chat")
CHAT_KEYS = ("label", "leans", "basis", "note", "plain", "think", "draft", "load_s")
BASES = ("measured", "maker", "untested")   # what a role label rests on
MIN_CONTEXT, MAX_CONTEXT = 2048, 262144
# llama-server flags a card may not pass in extra_flags: the last one given wins, so each would undo what
# the generated command or the card's checked keys set. Names from llama.cpp's common/arg.cpp.
REFUSED_FLAGS = {
    **dict.fromkeys(("--host", "--port", "--connect"), "the server stays on this PC, on llama-swap's port"),
    **dict.fromkeys(("-m", "--model", "-mu", "--model-url", "-hf", "-hfr", "--hf-repo", "-hff", "--hf-file",
                     "-dr", "--docker-repo"), "the model is the card's file in the vault"),
    **dict.fromkeys(("-md", "--model-draft", "--spec-draft-model", "-hfd", "-hfrd", "--hf-repo-draft",
                     "--spec-draft-hf"), "use the card's draft key"),
    **dict.fromkeys(("-c", "--ctx-size"), "use the card's context key"),
    **dict.fromkeys(("--tools", "-ag", "--agent", "--mcp-servers-config", "--mcp-servers-json",
                     "--ui-mcp-proxy", "--webui-mcp-proxy"), "tools come from the agent profile"),
    **dict.fromkeys(("--api-key", "--api-key-file"), "the server's key comes from its environment"),
    **dict.fromkeys(("--log-file", "--log-prompts-dir", "-v", "--verbose", "--log-verbose", "-lv", "--verbosity",
                     "--log-verbosity"), "prompts must not reach a log"),
    "--rpc": "the model runs on this PC only",
    "--reasoning": "use the mode's thinking key",
}
# llama.cpp's presets download a model of their own and set a port.
PRESET_PREFIXES = ("--gpt-oss-", "--fim-qwen-", "--vision-gemma-", "--embd-gemma-")
MAX_LABEL = 60             # characters in a name the chat suggests or takes
QUANT_RE = re.compile(r"[-_. ]((i1-|UD-)?(IQ|TQ|Q)\d\w*|BF16|F16|F32|FP16)$", re.IGNORECASE)
DRAFT_CONTEXT = 32768      # what fits this PC's GPU for the models measured so far


class CardError(ValueError):
    """A model card that cannot be used."""


@dataclass(frozen=True)
class Mode:
    name: str
    thinking: bool
    sampling: dict[str, float]


@dataclass(frozen=True)
class ChatCard:
    """How the chat shows and runs a model: the [chat] table. A role label is advice; it picks nothing."""
    label: str
    leans: tuple[str, ...]      # jobs the model leans toward
    basis: str                  # one of BASES
    note: str
    plain: str                  # mode name for an ordinary reply
    think: str                  # mode name with thinking on; "" when there is none
    draft: str                  # draft GGUF name, in the card's vault folder or the models folder
    load_s: float | None        # load time to show before one has been measured here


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
    chat: ChatCard | None = None


def served_id(card_id: str, mode: str) -> str:
    """The model name front ends show and llama-swap serves."""
    return f"vault/{card_id}@{mode}"


def load_cards(folder: Path, broken: dict[str, str] | None = None) -> dict[str, ModelCard]:
    """Every card in `folder`, by id. One bad card raises CardError naming it, or goes into `broken`, when that
    is given, with what is wrong under its file's name."""
    cards = {}
    for path in sorted(Path(folder).glob("*.toml")):
        try:
            cards[path.stem] = _load(path)
        except (CardError, OSError) as exc:
            if broken is None:
                raise
            broken[path.stem] = str(exc)
    return cards


def _load(path: Path) -> ModelCard:
    try:
        # utf-8-sig: some Windows editors add a byte-order mark, which tomllib rejects.
        raw = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise CardError(f"{path.name}: not valid TOML ({exc})") from None
    return _parse(raw, path)            # which checks that the id is the file's name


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
    # vault, file, draft and extra_flags end up in a quoted command line in the server config.
    try:
        vault.model_dir(Path("."), name)
    except vault.VaultError as exc:
        raise CardError(f"{path.name}: {exc}") from None
    require(bool(VAULT_RE.fullmatch(name)),
            f"vault must be <publisher>/<repo> in letters, digits, '.', '_' and '-', not {name!r}")
    require(is_gguf_name(file),
            f"file must be a .gguf file name with no folder, quote or '$', not {file!r}")

    context = raw.get("context")
    require(type(context) is int and MIN_CONTEXT <= context <= MAX_CONTEXT,
            f"context must be a whole number from {MIN_CONTEXT} to {MAX_CONTEXT}, not {context!r}")
    draft, extra_flags = raw.get("draft", ""), raw.get("extra_flags", "")
    require(draft == "" or (isinstance(draft, str) and is_gguf_name(draft)),
            f"draft must be empty or a .gguf file name with no folder, quote or '$', not {draft!r}")
    require(isinstance(extra_flags, str) and extra_flags.isprintable()
            and '"' not in extra_flags and "${" not in extra_flags,
            f"extra_flags must be one line of text with no double quote or '${{', not {extra_flags!r}")
    for word in extra_flags.split():
        flag = word.strip("'").split("=")[0]
        if flag.startswith("--"):
            flag = flag.replace("_", "-")         # as llama-server reads it
        require(flag not in REFUSED_FLAGS, f"extra_flags may not hold {flag}: {REFUSED_FLAGS.get(flag)}")
        require(not flag.startswith(PRESET_PREFIXES),
                f"extra_flags may not hold {flag}: it downloads another model and sets a port")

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
            # A range test, because math.isfinite overflows on a huge whole number.
            require(type(value) in (int, float) and -sys.float_info.max <= value <= sys.float_info.max,
                    f"mode {mode_name!r}: {key} must be a number, not {value!r}")
        thinking = table.get("thinking", False)
        require(isinstance(thinking, bool), f"mode {mode_name!r}: thinking must be true or false")
        modes[mode_name] = Mode(mode_name, thinking, sampling)

    chat = _parse_chat(raw["chat"], modes, require) if "chat" in raw else None
    return ModelCard(card_id, name, file, context, draft, extra_flags, modes, path, chat)


def _parse_chat(table: object, modes: dict[str, Mode], require: Callable[[bool, str], None]) -> ChatCard:
    require(isinstance(table, dict), "chat must be a table")
    unknown = sorted(set(table) - set(CHAT_KEYS))
    require(not unknown, f"chat has unknown key(s) {', '.join(unknown)}")
    for key in ("label", "basis", "plain"):
        require(isinstance(table.get(key), str) and bool(table[key]), f"chat.{key} must be given as text")
    basis, plain = table["basis"], table["plain"]
    note, think, draft = table.get("note", ""), table.get("think", ""), table.get("draft", "")
    leans, load_s = table.get("leans", []), table.get("load_s")
    require(basis in BASES, f"chat.basis must be one of {', '.join(BASES)}, not {basis!r}")
    require(plain in modes, f"chat.plain names no mode of this card: {plain!r}")
    require(think == "" or (isinstance(think, str) and think in modes),
            f"chat.think names no mode of this card: {think!r}")
    require(think == "" or modes[think].thinking, f"chat.think must name a mode with thinking = true, not {think!r}")
    require(not modes[plain].thinking or all(mode.thinking for mode in modes.values()),
            f"chat.plain must name a mode with thinking = false, not {plain!r}")
    require(isinstance(leans, list) and all(isinstance(job, str) for job in leans),
            "chat.leans must be a list of text")
    require(isinstance(note, str), "chat.note must be text")
    require(draft == "" or (isinstance(draft, str) and is_gguf_name(draft)),
            f"chat.draft must be empty or a .gguf file name with no folder, quote or '$', not {draft!r}")
    require(load_s is None or (type(load_s) in (int, float) and 0 < load_s <= sys.float_info.max),
            f"chat.load_s must be a number of seconds above 0, not {load_s!r}")
    return ChatCard(table["label"], tuple(leans), basis, note, plain, think, draft, load_s)


def is_gguf_name(name: str) -> bool:
    """A bare GGUF file name, safe to put inside a quoted argument."""
    return name.endswith(".gguf") and name.isprintable() and not set('/\\"$') & set(name)


def draft_card(card_id: str, vault_name: str, gguf: Path, label: str = "") -> str:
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
    found = meta.get("tokenizer.chat_template")
    template = "has one" if found else "none found, so chat and tool calls may fail"
    thinks = isinstance(found, str) and "enable_thinking" in found
    lines = [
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
        "# How the chat shows it. leans (jobs it is good at) and note can be added here.",
        "[chat]",
        f"label = {_toml_string(label or suggest_label(vault_name.partition('/')[2]))}",
        'basis = "untested"',
        'plain = "general"',
        *(['think = "think-general"'] if thinks else []),
        "",
        "[modes.general]",
        "thinking = false",
        "temperature = 0.7",
        "",
        *(["[modes.think-general]", "thinking = true", "temperature = 0.7", ""] if thinks else []),
    ]
    text = "\n".join(lines)
    _parse(tomllib.loads(text), Path(f"{card_id}.toml"))     # never hand back a card that would not load
    return text


def suggest_label(name: str) -> str:
    """A readable name from a GGUF's file name or a repo's: "gemma-3-12b-it-Q4_K_M.gguf" is "Gemma 3 12B it"."""
    stem = re.sub(r"[-_. ]?gguf$", "", name, flags=re.IGNORECASE)
    words = QUANT_RE.sub("", stem).replace("-", " ").replace("_", " ").split()
    words = [word.upper() if re.fullmatch(r"[a-z]?\d+(\.\d+)?[bm]", word) else
             word.capitalize() if word.islower() and len(word) > 2 else word for word in words]
    return vault.printable(" ".join(words))[:MAX_LABEL].rstrip() or "New model"


@dataclass(frozen=True)
class Drafted:
    """What write_draft did. `text` is what it wrote, "" when it wrote nothing."""
    message: str
    path: Path | None = None    # the model's card, also one that was there already
    text: str = ""
    served: bool = False        # the card at `path` names a stored file


def read_raw(path: Path) -> dict:
    """A card's keys, or {} if it cannot be read, so one broken card stops nothing."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        return {}


def cards_for(folder: Path, name: str) -> list[tuple[Path, str]]:
    """(card, the file it names) for the cards of a vault model. By the model a card names, not its file
    name: a hand-written card can have any id."""
    found = []
    for path in sorted(Path(folder).glob("*.toml")):
        card = read_raw(path)
        if str(card.get("vault", "")).casefold() == name.casefold():
            found.append((path, str(card.get("file", ""))))
    return found


def is_side_model(name: str) -> bool:
    """Whether a GGUF only helps another model: a vision part (mmproj) or a draft head (mtp-only)."""
    name = name.lower()
    return name.startswith("mmproj") or "mtp-only" in name


def write_draft(folder: Path, vault_dir: Path, name: str, *, file: str = "", card_id: str = "",
                label: str = "") -> Drafted:
    """A draft model card for a stored model, unless a card already names it. An existing card is never
    touched. Without `file`, the card is for the first model file in the vault entry."""
    stored = vault.read_manifest(vault_dir)["models"].get(name, {}).get("files", {})
    if naming := cards_for(folder, name):
        path, named = next((c for c in naming if vault.spelled(c[1], stored)), naming[0])
        message = f"{path} is already the card for {name}, so no new card was written."
        served = bool(vault.spelled(named, stored))
        if not served:
            message += (f"\nIts file, {vault.printable(named) or '(none)'}, is not among the stored files, so the "
                        "model is not served until the card names a stored one.")
        return Drafted(message, path, served=served)
    gguf = file or next((f for f in sorted(stored) if f.endswith(".gguf") and "/" not in f
                         and not is_side_model(f)), None)
    card_id = card_id or vault.card_slug(name)
    if not gguf or not card_id:
        why = "no GGUF file at the top of the model folder" if not gguf else "no card id can be made from its name"
        return Drafted(f"No model card written for {name}: {why}.")
    path = Path(folder) / f"{card_id}.toml"
    if path.exists():
        other = str(read_raw(path).get("vault", ""))
        if other:
            return Drafted(f"{path} is the card for {vault.printable(other)}, so it was left as is. {name} has no "
                           "model card yet; write one under another file name.")
        return Drafted(f"{path} already exists, so it was left as is.")
    try:
        text = draft_card(card_id, name, vault.model_dir(vault_dir, name) / gguf, label)
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")      # half a card is of no use
        try:
            with part.open("w", encoding="utf-8") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            vault.patiently(lambda: part.replace(path))
        finally:
            vault.remove_file(part)
    except (ValueError, OSError, struct.error) as exc:
        return Drafted(f"No model card written for {name}: {vault.printable(exc)}")
    return Drafted(f"Draft model card: {path} (check it against the vendor's model page)", path, text, True)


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
