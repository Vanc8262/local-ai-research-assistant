"""Which files of a project may leave the PC, told by what is in them.

A file may leave when its content is on GitHub in a public repo, at the same path, or when the person released exactly
that content. Here a file is read and hashed, and compared with what the index holds of it: a passage can only
be as public as the file it was cut from. Whatever is in doubt, or goes wrong, keeps the file here.
"""
from __future__ import annotations

import hashlib
import os
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from .passages import cut, read_text
from .places import MAX_PDF, MAX_TEXT, PlaceRefused, _git, _key
from .project_index import Hit, _storable
from .secrets_scan import holds_key

# Nothing else, so also no address with a user name or a password in it.
ADDRESS = re.compile(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                     r"(?P<owner>[A-Za-z0-9._-]+)/(?P<name>[A-Za-z0-9._-]+?)(?:\.git)?")


@dataclass(frozen=True)
class Look:
    """A file as it was when it was read."""
    sha: str                # of its bytes as they are: what a release is for
    shas: frozenset[str]    # and with the line endings that GitHub may have instead
    stays: str              # why it may not leave even if it is public: "key", "partly" read, or ""


def github_name(folder: Path) -> tuple[str, str] | None:
    """Owner and name of the repo on GitHub that this one came from. Git is asked for the address as it was set: the
    person's own rules can rewrite it to another one. With two addresses it is not clear which one counts."""
    try:
        addresses = _git(folder, "config", "-z", "--get-all", "remote.origin.url").decode().split("\0")[:-1]
    except (PlaceRefused, UnicodeDecodeError):      # also when there is none
        return None
    found = ADDRESS.fullmatch(addresses[0]) if len(addresses) == 1 else None
    if found is None or {found["owner"], found["name"]} & {".", "..", ".git"}:
        return None
    return found["owner"], found["name"]


def blob_shas(data: bytes) -> set[str]:
    """What git calls a file with these bytes, and with the line endings it turns into its own on Windows."""
    shas = {_sha(data)}
    if b"\0" not in data:
        shas.add(_sha(data.replace(b"\r\n", b"\n")))
    return shas


def facts(full: Path) -> tuple | None:
    """What changes when the file does, or when another takes its place. None if it is no file, or a link stands on the
    way to it. On Windows the third is when the file was made, so a change can leave all of them as they were."""
    try:
        itself = _key(full.resolve(strict=True)) == _key(full)
        info = os.lstat(full)
    except (OSError, RuntimeError, ValueError):     # RuntimeError: links in a circle
        return None
    if not itself or not stat.S_ISREG(info.st_mode):
        return None
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_dev


def look(full: Path, path: str, size: int, changed_ns: int, whole: bool, held: list[Hit]) -> Look | None:
    """Reads the file, of which the index holds the passages `held` from when it had this size and time, and whether
    those are the whole file. None when it is not surely that same file."""
    try:
        before = facts(full)
        if before is None or before[:2] != (size, changed_ns):
            return None
        pdf = full.suffix.lower() == ".pdf"
        with open(full, "rb") as opened:
            info = os.fstat(opened.fileno())
            data = opened.read((MAX_PDF if pdf else MAX_TEXT) + 1)
        if ((info.st_size, info.st_mtime_ns) != (size, changed_ns) or len(data) != size
                or facts(full) != before):
            return None
        shown = _joined(held)
        if pdf:             # reading it again can take a minute, so its text is what the index got from it
            text = shown
        else:
            text = read_text(data)
            # A change can leave size and time as they were. So the passages must be those of these very bytes.
            if text is None or [_facts_of(one) for one in cut(path, text)] != [_facts_of(one) for one in held]:
                return None
        # A web page or a notebook can write a key in a way that only shows in its passages.
        key = holds_key(f"{path}\n{text}") or not _stand_in(text, held) and holds_key(shown)
        # Of a PDF that was not read to its end nobody knows what is in the rest.
        return Look(_sha(data), frozenset(blob_shas(data)), "key" if key else "" if whole else "partly")
    except Exception:       # whatever one odd file causes, it stays here
        return None


def on_github(path: str, seen: Look | None, tree: Mapping[str, str] | None) -> bool:
    """Whether the public repo has this content at this path."""
    return seen is not None and tree is not None and tree.get(path) in seen.shas


def _sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def _facts_of(passage) -> tuple:
    return (_storable(passage.text), _storable(passage.heading), passage.first_line, passage.last_line)


def _stand_in(text: str, held: list[Hit]) -> bool:
    """Whether the passages are in the text letter by letter, one after the other."""
    at = 0
    for one in held:
        at = text.find(one.text, at)
        if at < 0:
            return False
        at += len(one.text)
    return True


def _joined(held: list[Hit]) -> str:
    """The text of the passages. One that goes on in the line where the last one ended was cut off there, maybe
    within a key."""
    parts, last = [], None
    for one in held:
        if last is not None and (last.page, last.last_line) != (one.page, one.first_line):
            parts.append("\n")
        parts.append(one.text)
        last = one
    return "".join(parts)
