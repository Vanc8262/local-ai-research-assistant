"""llama-swap config for the vault: the hand-written bench config plus one entry per card mode.

The bench part is only ever inserted around, never rewritten, so the frozen bench keeps
running the exact commands it was measured with.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import vault
from .cards import Mode, ModelCard, served_id

GENERATED_PATH = Path("services/llama-swap/config.generated.yaml")
EMBED_ID = "vault/tools-embed"
SAMPLING_FLAGS = {
    "temperature": "--temp", "top_p": "--top-p", "top_k": "--top-k", "min_p": "--min-p",
    "presence_penalty": "--presence-penalty", "repeat_penalty": "--repeat-penalty",
    "repeat_last_n": "--repeat-last-n",
}
# On the CPU and in a group of its own: the codex tool searches while a chat model is loaded,
# and the bench's embedding entry would unload that model.
EMBED_CMD = ('${server} -m "${env.NOMIC_GGUF}" --embedding --pooling mean -c 2048 -b 2048 -ub 2048 '
             "-ngl 0 -np 1 -lm mmap -cram 0")


@dataclass(frozen=True)
class Stored:
    """What the vault holds for a card, spelled as in the manifest. `missing` is empty when it is all there."""
    name: str
    files: dict
    file: str
    draft: str
    missing: str


@dataclass
class Generated:
    text: str
    served: list[str]
    skipped: list[tuple[str, str]]          # (card id, reason)


def generate(bench_text: str, cards: dict[str, ModelCard], vault_dir: Path, manifest: dict,
             ttl: int = 900) -> Generated:
    """`bench_text` with an entry for every mode of every card whose files are in the vault."""
    lines = bench_text.splitlines(keepends=True)
    marks = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == "groups:"]
    if len(marks) != 1:
        raise ValueError(f"the bench config needs exactly one 'groups:' line, found {len(marks)}")
    root = _command_path(vault_dir)

    served: list[str] = []
    skipped: list[tuple[str, str]] = []
    entries: list[str] = []
    for card_id, card in sorted(cards.items()):
        stored = find_stored(card, manifest.get("models", {}))
        if stored.missing:
            skipped.append((card_id, stored.missing))
            continue
        for mode in card.modes.values():
            model = served_id(card_id, mode.name)
            served.append(model)
            entries.append(_entry(model, _command(card, mode, stored, root), ttl))
    if not served:
        return Generated(bench_text, served, skipped)

    entries.append(_entry(EMBED_ID, EMBED_CMD, ttl))
    split = marks[0]
    head = "".join(lines[:split]) + "".join(entries) + "\n"
    tail = "".join(lines[split:])
    if not tail.endswith("\n"):
        tail += "\n"
    groups = (_group("vault", served, swap=True, exclusive=True)
              + _group("vault-tools", [EMBED_ID], swap=False, exclusive=False, persistent=True))
    return Generated(head + tail + groups, served, skipped)


def _command_path(vault_dir: Path) -> str:
    """The vault folder as it goes inside a quoted argument; cards do not check it."""
    path = str(vault_dir).replace("\\", "/")
    if not path.isprintable() or '"' in path or "$" in path:
        raise ValueError(f"the vault folder cannot hold a double quote, '$' or control characters: {path!r}")
    return path.rstrip("/")


def find_stored(card: ModelCard, models: dict) -> Stored:
    """The card's entry and files among the manifest's `models`, ignoring case."""
    name = vault.spelled(card.vault, models)
    if not name:
        return Stored("", {}, "", "", "not in the vault")
    files = models[name]["files"]
    file, draft = vault.spelled(card.file, files), vault.spelled(card.draft, files)
    missing = ("file not in the vault entry" if not file else
               "draft not in the vault entry" if card.draft and not draft else "")
    return Stored(name, files, file, draft, missing)


def _command(card: ModelCard, mode: Mode, stored: Stored, root: str) -> str:
    folder = f"{root}/{stored.name}"
    parts = ["${server}", "-m", f'"{folder}/{stored.file}"', "-c", str(card.context), "${lean}", "--jinja"]
    for key, flag in SAMPLING_FLAGS.items():
        if key in mode.sampling:
            parts += [flag, str(mode.sampling[key])]
    # Always explicit, so a template's own default never decides.
    parts += ["--reasoning", "on" if mode.thinking else "off"]
    if stored.draft:
        parts += ["--model-draft", f'"{folder}/{stored.draft}"', "--spec-type", "draft-mtp",
                  "--spec-draft-n-max", "2"]
    if card.extra_flags:
        parts.append(card.extra_flags)
    return " ".join(parts)


def _entry(model: str, command: str, ttl: int) -> str:
    return f'  "{model}":\n    ttl: {ttl}\n    cmd: |\n      {command}\n'


def _group(name: str, members: list[str], **settings: bool) -> str:
    lines = [f'  "{name}":'] + [f"    {key}: {str(value).lower()}" for key, value in settings.items()]
    lines.append("    members: [" + ", ".join(f'"{m}"' for m in members) + "]")
    return "\n".join(lines) + "\n"
