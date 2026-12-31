"""Which model files can be added to the vault: what a folder or a repo holds, what each file says it is, and
what the vault, vault.toml and the cards hold already. Adding one is in add_model.py.

File names and what is in a GGUF come from other people, so none of it is taken as it is.
"""
from __future__ import annotations

import os
import re
import struct
from collections.abc import Iterable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from .. import vault
from ..cards import MAX_LABEL, QUANT_RE, VAULT_RE, cards_for, is_gguf_name, is_side_model, suggest_label
from .engine import Refused
from .models import ChatModel

MAX_LICENSE = 100
CONTEXT_ROOM = 3 * 2**29       # 1.5 GB. In the README's table a 5.35 GB file, Granite 4.2 8B, takes 6.8 GB at 8K context
SPLIT_RE = re.compile(r"-(\d{5})-of-\d{5}\.gguf$", re.IGNORECASE)
# What a GGUF or a repo says it is when it does not write text.
NO_CHAT_KINDS = {"bert", "nomic-bert", "nomic-bert-moe", "jina-bert-v2", "jina-bert-v3", "modern-bert", "neo-bert",
                 "eurobert", "gemma-embedding", "t5encoder", "wavtokenizer-dec"}
NO_CHAT_TASKS = {"feature-extraction", "sentence-similarity", "text-ranking", "text-classification",
                 "automatic-speech-recognition", "text-to-speech", "text-to-image", "image-to-image",
                 "text-to-video"}
NO_CHAT = "It is not a chat model: it compares, scores or converts, and does not answer."
SPLIT = "It is split into parts, and the chat takes models in one file."
DAMAGED = "It is damaged, or not a whole GGUF file."
INCOMPLETE = "The file is not complete."
BAD_NAME = "Its file name cannot be used. Letters, digits, dots, dashes and spaces work, but not a name such as con."
BAD_REPO = "Type a model name such as publisher/model, or paste its huggingface.co address."


@dataclass(frozen=True)
class Places:
    vault_dir: Path
    picks: Path             # vault.toml
    cards_dir: Path
    models_dir: Path        # searched for files that are on this PC already
    runs_dir: Path          # for the vault's own log


@dataclass(frozen=True)
class Found:
    """A GGUF under models_dir."""
    path: Path
    name: str               # what the vault would file it under
    bytes: int
    license: str
    problem: str


@dataclass(frozen=True)
class Shelf:
    """What the vault, vault.toml and the cards hold at one moment."""
    models: dict
    picked: set[str]
    places: Places

    @classmethod
    def read(cls, places: Places) -> Shelf:
        return cls(vault.read_manifest(places.vault_dir)["models"],
                   {pick.name.casefold() for pick in vault.load_picks(places.picks)}, places)

    def unpicked(self, name: str) -> str | None:
        """The name, in lower case, of a stored model that vault.toml does not have: what is left of an add that
        was killed before it wrote its pick. Such a model can be added again."""
        name = name.casefold()
        return name if vault.spelled(name, self.models) and name not in self.picked else None

    def problem(self, name: str, file: str, size: int) -> str:
        """Why this file cannot be added under this name, or "". The vault keeps one entry per repo."""
        cards = cards_for(self.places.cards_dir, name)
        other = next(((path, named) for path, named in cards if named.casefold() != file.casefold()), None)
        if key := vault.spelled(name, self.models):
            files = self.models[key]["files"]
            record = files.get(vault.spelled(file, files))
            if record is None or record["bytes"] != size:
                return other_files(key)
            if cards and not other and name.casefold() in self.picked:
                return "It is in your vault already."
        if other:
            return (f"The card {other[0].name} already describes {name} with another file, "
                    f"{clean(other[1]) or 'none'}. The vault keeps one file per model.")
        if name.casefold() in self.picked:
            return f"{name} is in {self.places.picks.name} already. Run: python -m assistant vault sync"
        return ""


def other_files(name: str) -> str:
    return f"The vault already holds another version of {name}, and keeps one per model."


class Headers:
    """What each GGUF says it is. Kept, because reading a header takes a while."""

    def __init__(self) -> None:
        self._read: dict[tuple[Path, int, int], tuple[str, str | None]] = {}

    def read(self, path: Path) -> tuple[str, str | None]:
        """read_inside, once for each state of the file."""
        about = path.stat()
        key = (path, about.st_size, about.st_mtime_ns)
        if key not in self._read:
            self._read[key] = read_inside(path)
        return self._read[key]


def find_files(places: Places, models: Iterable[ChatModel], shelf: Shelf, headers: Headers) -> list[Found]:
    """The model files under models_dir that none of the chat's `models` uses yet."""
    root, vault_root = places.models_dir.resolve(), places.vault_dir.resolve()
    used = {_like(path): shelf.unpicked(model.card.vault) for model in models
            for path in (model.path, model.draft) if path and path.is_file()}
    found = []
    for folder, _, names in os.walk(root):
        for name in filter(is_offered, names):
            path = Path(folder) / name
            with suppress(OSError):         # it went away, or may not be read
                if not is_inside(path, root) or is_inside(path, vault_root):
                    continue
                target = _local_name(path.relative_to(root))
                if used.get(_like(path), target.casefold()) != target.casefold():
                    continue
                license_, problem = headers.read(path)
                if problem is None:         # a vision part under another name
                    continue
                size = path.stat().st_size
                problem = _name_problem(name, target) or problem or shelf.problem(target, name, size)
                found.append(Found(path, target, size, license_, problem))
    return found


def read_inside(path: Path) -> tuple[str, str | None]:
    """The license a GGUF states and why it is no chat model. None: it is only a part of one. The file is
    untrusted, so nothing in it is taken as it is."""
    try:
        meta, needed = vault.gguf_metadata_and_size(path, (
            "general.architecture", "general.license", "tokenizer.chat_template", "split.count", "*.pooling_type"))
        whole = path.stat().st_size >= needed
    except (vault.VaultError, OSError, struct.error):
        return "", DAMAGED
    kind, template = meta.get("general.architecture"), meta.get("tokenizer.chat_template", "")
    stated = meta.get("general.license")
    license_ = clean(stated, MAX_LICENSE) if isinstance(stated, str) else ""
    if not isinstance(kind, str) or not isinstance(template, str):
        return license_, DAMAGED
    if kind == "clip":
        return license_, None
    if _number(meta.get("split.count")) > 1:
        return license_, SPLIT
    if kind in NO_CHAT_KINDS or any(key.endswith(".pooling_type") and _number(value) for key, value in meta.items()):
        return license_, NO_CHAT
    if vault.template_flags(template):
        return license_, "Its chat template reaches for Python internals, which can run code. The vault refuses it."
    return license_, "" if whole else INCOMPLETE


def _number(raw: object) -> int:
    return int.from_bytes(raw, "little") if isinstance(raw, bytes) else 0


def is_offered(file: str) -> bool:
    """A GGUF that is a model: no vision part or draft head, and of a split one only the first part."""
    name = PurePosixPath(file).name
    part = SPLIT_RE.search(name)
    return (name.lower().endswith(".gguf") and not is_side_model(name) and "mmproj" not in name.lower()
            and not name.lower().startswith("mtp-") and (part is None or int(part[1]) == 1))


def _name_problem(file: str, vault_name: str) -> str:
    if SPLIT_RE.search(file):
        return SPLIT
    if not is_gguf_name(file) or vault.windows_problem(file) or not vault_name:     # a card takes no other name
        return BAD_NAME if file.endswith(".gguf") else "Its name has to end in .gguf, in small letters."
    return ""


def hub_problem(preview: vault.Preview, repo: str, file: str, size: int) -> str:
    if "/" in file and not SPLIT_RE.search(file):
        return "It is in a subfolder of the repo, and the chat takes only files at the top."
    if problem := _name_problem(PurePosixPath(file).name, repo):
        return problem
    if preview.task in NO_CHAT_TASKS:
        return NO_CHAT
    if file not in preview.hashes or not size:
        return "Hugging Face gives no checksum or size for it, so it could not be checked."
    return ""


def repo_name(text: str) -> str:
    """publisher/repo from what was typed: that name, or an address on huggingface.co."""
    text = text.strip()
    if re.match(r"(https?://)?(www\.)?huggingface\.co/", text, re.IGNORECASE):
        try:
            path = urlsplit(text if "://" in text else f"https://{text}").path
        except ValueError:
            path = ""
        text = "/".join(path.strip("/").split("/")[:2])
        if text.split("/")[0] in ("datasets", "spaces", "collections", "docs", "papers"):
            raise Refused("bad_repo", "That address is not a model's. " + BAD_REPO)
    if not _is_vault_name(text):
        raise Refused("bad_repo", BAD_REPO)
    return text


def _is_vault_name(name: str) -> bool:
    """Narrower than VAULT_RE: each part must also be a folder name that means itself on Windows."""
    return bool(VAULT_RE.fullmatch(name)) and all(
        len(part) <= 96 and not part.startswith(".") and not vault.windows_problem(part) for part in name.split("/"))


def _local_name(rel: Path) -> str:
    """What the vault files a found GGUF under: its <publisher>/<repo> folders, or "local/" and its own name."""
    if len(rel.parts) == 3 and _is_vault_name("/".join(rel.parts[:2])):
        return "/".join(rel.parts[:2])
    name = "local/" + re.sub(r"[^A-Za-z0-9._-]+", "-", rel.stem)[:96].strip(".-")
    return name if _is_vault_name(name) else ""


def is_inside(path: Path, root: Path) -> bool:
    return path.resolve().is_relative_to(root)


def _like(path: Path) -> tuple[str, int]:
    """A copy of a file has the same. Comparing content would read 10 GB for each."""
    return path.name.casefold(), path.stat().st_size


def shown(folder: Path) -> str:
    return "" if folder == Path(".") else clean(folder.as_posix(), 300)


def free_label(file: str, taken: set[str]) -> str:
    label = suggest_label(file)
    quant = QUANT_RE.search(file[:-len(".gguf")])
    return f"{label[:MAX_LABEL - 12]} {quant[1]}"[:MAX_LABEL] if label.casefold() in taken and quant else label


def fits(size: int, memory: int | None) -> bool | None:
    """Whether the graphics card holds a file of this size and its context."""
    return None if memory is None else size + CONTEXT_ROOM <= memory


def clean(text: object, limit: int = 100) -> str:
    return vault.printable(" ".join(str(text).split()))[:limit].strip()
