"""The model vault: one folder of verified, licensed open-weight models that this PC owns.

Layout: <vault_dir>/<publisher>/<repo>/<files>, the layout LM Studio reads, so LM
Studio's models directory can point at the vault and each file is stored once.
<vault_dir>/manifest.json records, per model, where it came from (repo and the
exact commit, or a local import), its license, and every file's size and SHA-256.

Only the models picked in vault.toml go in. Picking is a decision made after
benchmarking, so the vault never adds a model on its own: `vault plan` shows what
the picks would change and `vault sync` stores exactly those picks, nothing else.
`vault add` and `vault import` write a pick only after a typed yes at the keyboard,
and the chat page only after Van has seen the files, size and license there and
pressed "Add to vault" (chat/add_model.py).

Rules the vault enforces:
- Weights are safetensors or GGUF only. Pickle-based formats (.bin, .pt, .pth,
  .ckpt, .pkl) can run code when loaded, and so can a repo's .py files; those are
  refused, never downloaded.
- A weight file's first bytes must match its format, so a pickle renamed to
  .safetensors is refused too.
- Downloads are pinned to a commit and every file is checked against the SHA-256
  Hugging Face publishes for it. A mismatch is deleted, not kept.
- A GGUF file's chat template is a Jinja program; one that reaches for Python
  internals (CVE-2024-34359) is flagged and the model is not recorded.
- Files are made read-only once verified, and `verify` re-hashes them later.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import math
import os
import queue
import re
import shutil
import stat
import struct
import sys
import tempfile
import threading
import time
import tomllib
import unicodedata
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from functools import partial
from pathlib import Path, PurePosixPath

import httpx

from .runlog import RunLog

HF = "https://huggingface.co"
USER_AGENT = "local-ai-research-assistant/0.1 (model vault)"
WEIGHT_SUFFIXES = (".safetensors", ".gguf")
PICKLE_SUFFIXES = (".bin", ".pt", ".pth", ".ckpt", ".pkl", ".pickle", ".npy", ".npz", ".joblib", ".h5", ".msgpack")
CODE_SUFFIXES = (".py", ".pyc", ".so", ".dll", ".exe", ".sh", ".bat", ".ps1")
SIDE_SUFFIXES = (".json", ".txt", ".md", ".jinja", ".model", ".tiktoken", ".yaml", ".yml", ".png", ".jpg")
SIDE_NAMES = ("LICENSE", "NOTICE", "USE_POLICY", "COPYING", ".gitattributes")
# Jinja reaching into Python objects; normal chat templates never need any of these.
TEMPLATE_RED_FLAGS = re.compile(
    r"__class__|__globals__|__builtins__|__import__|__subclasses__|__mro__|__base__|__init__|"
    r"\bos\.|\bsubprocess\b|\bpopen\b|\beval\s*\(|\bexec\s*\(|\bimport\s+\w|\bopen\s*\(")


class VaultError(ValueError):
    """Something the vault refuses to store or cannot do."""


class NoWeights(VaultError):
    """A folder to import that yields no weight file."""


class HubError(VaultError):
    """Hugging Face did not give what was asked for. `status` is its HTTP status, 0 when it was not reached."""

    def __init__(self, text: str, status: int = 0) -> None:
        super().__init__(text)
        self.status = status


class Stopped(Exception):
    """Raised by a `watch` to end the work it watches. What was half written is removed."""


# Called for every block of a long job with what is being done ("copying", "downloading" or "checking") and
# the bytes done since the last call, and at least every WATCH_S with 0 while a download waits.
Watch = Callable[[str, int], None]
BLOCK = 8 * 2**20
WATCH_S = 0.2
MAX_HEADER = 256 * 2**20    # a GGUF's metadata; real ones hold some 10 MB
RETRY_S = (0.05, 0.1, 0.2, 0.4)     # pauses before a refused rename or delete is tried again
WINDOWS_DEVICES = re.compile(r"(con|prn|aux|nul|conin\$|conout\$|(com|lpt)[0-9\u00b9\u00b2\u00b3]) *(\..*)?",
                             re.IGNORECASE)


@dataclass
class FileCheck:
    path: str                       # relative to the model's folder
    outcome: str                    # ok, missing, changed, writable, refused, ...
    detail: str = ""


@dataclass
class AddResult:
    name: str
    revision: str = ""
    license: str = ""
    files: list[FileCheck] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        kept = ("downloaded", "present", "imported")
        passed = kept + ("skipped", "not_allowed")
        return all(f.outcome in passed for f in self.files) and any(f.outcome in kept for f in self.files)


# ---------- file kinds and checks ----------

def classify(name: str) -> str:
    """"weight", "side" (config, tokenizer, license...), or "refused"."""
    path = PurePosixPath(name)
    suffix = path.suffix.lower()
    if suffix in WEIGHT_SUFFIXES:
        return "weight"
    if suffix in PICKLE_SUFFIXES or suffix in CODE_SUFFIXES:
        return "refused"
    if suffix in SIDE_SUFFIXES or path.name.split(".")[0].upper() in SIDE_NAMES:
        return "side"
    return "refused"   # unknown kinds are not stored: the vault is a whitelist


def windows_problem(name: str) -> str:
    """Why Windows cannot store a file under this relative path, or would store it as something else. Or ""."""
    if set(name) & set("\\:"):          # read as another folder, drive or stream
        return "'\\' or ':' in the file name"
    if set(name) & set('<>"|?*'):
        return "a character in the file name that Windows does not allow"
    for part in name.split("/"):
        if WINDOWS_DEVICES.fullmatch(part):
            return "the file name is a device's on Windows"
        if part.endswith((".", " ")):       # it drops these, so two names become one
            return "a name that ends in a dot or a space"
    return ""


def check_format(path: Path, suffix: str = "") -> str:
    """Empty if the file's bytes match its suffix (or `suffix`, for a .part download), else why not."""
    suffix = (suffix or path.suffix).lower()
    with path.open("rb") as handle:
        head = handle.read(8)
        if suffix == ".gguf":
            return "" if head[:4] == b"GGUF" else "not a GGUF file (bad magic)"
        if suffix == ".safetensors":
            if len(head) < 8:
                return "not a safetensors file (too short)"
            (size,) = struct.unpack("<Q", head)
            if size <= 1 or size > 100 * 2**20 or size > path.stat().st_size - 8:
                return "not a safetensors file (bad header length)"
            try:
                header = json.loads(handle.read(size))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return "not a safetensors file (header is not JSON)"
            return "" if isinstance(header, dict) else "not a safetensors file (header is not an object)"
    return ""


def gguf_metadata(path: Path, wanted: tuple[str, ...] = ("tokenizer.chat_template", "general.name",
                                                         "general.license", "general.architecture")) -> dict:
    """The values of `wanted` keys from a GGUF header (v2/v3): text as text, numbers as raw bytes. Arrays are
    skipped. A wanted key that starts with "*" stands for every key with that ending."""
    with Path(path).open("rb") as handle:
        return _gguf_keys(handle, Path(path).name, wanted)[0]


def gguf_metadata_and_size(path: Path, wanted: tuple[str, ...]) -> tuple[dict, int]:
    """gguf_metadata, and how many bytes the file needs for all the tensors it lists."""
    with Path(path).open("rb") as handle:
        found, tensors = _gguf_keys(handle, Path(path).name, (*wanted, "general.alignment"))
        return found, _gguf_size(handle, tensors, found.get("general.alignment"))


def _gguf_keys(handle, name: str, wanted: tuple[str, ...]) -> tuple[dict, int]:
    """The wanted values and the number of tensors. The tensor table comes next in the file."""
    endings = tuple(key[1:] for key in wanted if key.startswith("*"))
    found: dict = {}
    if handle.read(4) != b"GGUF":
        raise VaultError(f"{name}: not a GGUF file")
    (version,) = struct.unpack("<I", handle.read(4))
    if version < 2:
        raise VaultError(f"{name}: GGUF v{version} is too old to read")
    tensors, kv_count = struct.unpack("<QQ", handle.read(16))
    for _ in range(kv_count):
        key = _gguf_string(handle)
        (kind,) = struct.unpack("<I", handle.read(4))
        keep = key in wanted or key.endswith(endings)
        value = _gguf_value(handle, kind, keep)
        if keep:
            found[key] = value
        _check_header(handle)
    return found, tensors


# Tensor type -> (values in a block, bytes of a block): GGML_QUANT_SIZES in llama.cpp's gguf-py/gguf/constants.py.
_BLOCKS = {0: (1, 4), 1: (1, 2), 2: (32, 18), 3: (32, 20), 6: (32, 22), 7: (32, 24), 8: (32, 34), 9: (32, 36),
           10: (256, 84), 11: (256, 110), 12: (256, 144), 13: (256, 176), 14: (256, 210), 15: (256, 292),
           16: (256, 66), 17: (256, 74), 18: (256, 98), 19: (256, 50), 20: (32, 18), 21: (256, 110), 22: (256, 82),
           23: (256, 136), 24: (1, 1), 25: (1, 2), 26: (1, 4), 27: (1, 8), 28: (1, 8), 29: (256, 56), 30: (1, 2),
           34: (256, 54), 35: (256, 66), 39: (32, 17), 40: (64, 36), 41: (128, 18), 42: (64, 18), 43: (1, 1)}


def _gguf_size(handle, tensors: int, alignment: object) -> int:
    """Reads the tensor table. A tensor of a type not known here counts only up to where it starts, so a
    newer type never makes a whole file look cut short."""
    end = 0
    for _ in range(tensors):
        _gguf_string(handle, keep=False)
        (dimensions,) = struct.unpack("<I", handle.read(4))
        if dimensions > 8:              # llama.cpp takes 4
            raise VaultError("GGUF tensor with too many dimensions; file is corrupt or hostile")
        *shape, kind, offset = struct.unpack(f"<{dimensions}QIQ", handle.read(8 * dimensions + 12))
        values, size = _BLOCKS.get(kind, (1, 0))
        end = max(end, offset + math.prod(shape) // values * size)
        _check_header(handle)
    step = int.from_bytes(alignment, "little") if isinstance(alignment, bytes) else 0
    step = step or 32
    return -(-handle.tell() // step) * step + end if tensors else handle.tell()


_FIXED = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def _check_header(handle, ahead: int = 0) -> None:
    """The counts in a file are its own claim: without a limit, a made-up one keeps the reader busy for hours."""
    if handle.tell() + ahead > MAX_HEADER:
        raise VaultError("GGUF metadata longer than 256 MB; file is corrupt or hostile")


def _gguf_string(handle, keep: bool = True):
    (size,) = struct.unpack("<Q", handle.read(8))
    if size > 64 * 2**20:
        raise VaultError("GGUF string longer than 64 MB; file is corrupt or hostile")
    if not keep:
        handle.seek(size, os.SEEK_CUR)
        return None
    return handle.read(size).decode("utf-8", errors="replace")


def _gguf_value(handle, kind: int, keep: bool):
    if kind in _FIXED:
        raw = handle.read(_FIXED[kind])
        return raw if keep else None
    if kind == 8:
        return _gguf_string(handle, keep)
    if kind == 9:
        (inner,) = struct.unpack("<I", handle.read(4))
        (count,) = struct.unpack("<Q", handle.read(8))
        if inner in _FIXED:
            _check_header(handle, _FIXED[inner] * count)
            handle.seek(_FIXED[inner] * count, os.SEEK_CUR)
        elif inner == 8:
            _check_header(handle, 8 * count)        # a string is at least its length
            for _ in range(count):
                _gguf_string(handle, keep=False)
        else:
            raise VaultError(f"GGUF array of type {inner}, which llama.cpp does not read either")
        return None
    raise VaultError(f"unknown GGUF value type {kind}")


def template_flags(template: str | None) -> list[str]:
    """The suspicious constructs in a chat template, if any."""
    return sorted({m.group(0).strip() for m in TEMPLATE_RED_FLAGS.finditer(template or "")})


def sha256_of(path: Path, watch: Watch | None = None) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(BLOCK), b""):
            if watch:
                watch("checking", len(block))
            digest.update(block)
    return digest.hexdigest()


def scan_file(path: Path, suffix: str = "") -> str:
    """Empty if a file passes the format and template checks, else why not."""
    suffix = (suffix or path.suffix).lower()
    problem = check_format(path, suffix)
    if problem or suffix != ".gguf":
        return problem
    template = gguf_metadata(path).get("tokenizer.chat_template", "")
    if not isinstance(template, str):
        return "chat template is not text"
    flags = template_flags(template)
    return f"chat template uses {', '.join(flags)}" if flags else ""


# ---------- manifest ----------

def read_manifest(vault_dir: Path) -> dict:
    path = Path(vault_dir) / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"models": {}}


def write_manifest(vault_dir: Path, manifest: dict) -> None:
    path = Path(vault_dir) / "manifest.json"
    temp = path.with_suffix(".json.part")
    temp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    patiently(lambda: temp.replace(path))


def model_dir(vault_dir: Path, name: str) -> Path:
    publisher, _, repo = name.partition("/")
    if not publisher or not repo or "/" in repo or ".." in (publisher, repo):
        raise VaultError(f"model name must be <publisher>/<repo>, not {name!r}")
    return Path(vault_dir) / publisher / repo


def _make_read_only(path: Path) -> None:
    path.chmod(stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)


def patiently(work: Callable[[], object]) -> None:
    """A rename or delete. Windows refuses one while another program, often the virus scanner, has the file
    open, which is mostly over in a moment."""
    for pause in RETRY_S:
        try:
            work()
            return
        except PermissionError:
            time.sleep(pause)
    work()


def remove_file(path: Path) -> None:
    """Also a read-only one, which Windows otherwise keeps. Harmless when it is not there."""
    if path.exists():
        path.chmod(stat.S_IWUSR | stat.S_IRUSR)
    patiently(lambda: path.unlink(missing_ok=True))


def _is_writable(path: Path) -> bool:
    return bool(path.stat().st_mode & stat.S_IWUSR)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------- add from Hugging Face ----------

def add(vault_dir: str | Path, repo: str, log: RunLog, *, revision: str = "main",
        include: list[str] | None = None, transport=None, watch: Watch | None = None,
        overwrite: bool = True) -> AddResult:
    """Download a Hugging Face repo, pinned to one commit, into the vault.

    `include` globs pick files (e.g. "*Q4_K_M.gguf"); side files such as LICENSE
    and config.json come along whenever weights are picked. Pickle, code and unknown
    files are listed as "not_allowed" and never requested. Without `overwrite`, a file that is
    there already with other content is kept, and the add fails with "in_the_way".
    """
    vault_dir = Path(vault_dir)
    target = model_dir(vault_dir, repo)
    client = _client(transport)
    try:
        info = _watched_call(partial(_repo_info, client, repo, revision), "downloading", watch)
        commit = info["sha"]
        if COMMIT_RE.match(revision) and commit != revision:
            raise VaultError(f"{repo}: asked for commit {revision[:12]}, Hugging Face returned {commit[:12]}")
        license_ = _license_of(info)
        files, left_out = _select_files(info, repo, commit, include)
        result = AddResult(name=repo, revision=commit, license=license_, files=left_out)
        entry = {"source": "huggingface", "repo": repo, "revision": commit, "license": license_,
                 "added_at": _now(), "files": {}}
        for sibling in files:
            check, record = _fetch_file(client, repo, commit, sibling, target, watch, overwrite)
            result.files.append(check)
            log.step("vault", action="download", model=repo, revision=commit, file=check.path,
                     outcome=check.outcome, detail=check.detail, bytes=record.get("bytes"),
                     sha256=record.get("sha256"))
            if record:
                entry["files"][check.path] = record
        if result.ok:
            manifest = read_manifest(vault_dir)     # now: a download takes long enough for another add to end
            manifest["models"][repo] = entry
            write_manifest(vault_dir, manifest)
        return result
    finally:
        client.close()


def _client(transport=None) -> httpx.Client:
    headers = {"User-Agent": USER_AGENT}
    if os.environ.get("HF_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['HF_TOKEN']}"   # gated repos only
    return httpx.Client(headers=headers, follow_redirects=True, transport=transport,
                        timeout=httpx.Timeout(300.0, connect=20.0))


def _select_files(info: dict, repo: str, commit: str, include: list[str] | None) -> tuple[list[dict], list[FileCheck]]:
    """(the files of a repo that `add` downloads, what it leaves out and why)."""
    files, left_out = [], []
    for sibling in info.get("siblings", []):
        name = sibling["rfilename"]
        kind = classify(name)
        if kind == "refused":
            left_out.append(FileCheck(name, "not_allowed", "pickle, code or unknown file type; not downloaded"))
        elif not name.isprintable():
            left_out.append(FileCheck(name, "not_allowed", "control character in the file name; not downloaded"))
        elif problem := windows_problem(name):
            left_out.append(FileCheck(name, "not_allowed", f"{problem}; not downloaded"))
        elif include and kind == "weight" and not any(fnmatch.fnmatch(name, g) for g in include):
            left_out.append(FileCheck(name, "skipped"))
        elif PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts:
            left_out.append(FileCheck(name, "refused", "path escapes the model folder"))
        else:
            files.append(sibling)
    if not any(classify(s["rfilename"]) == "weight" for s in files):
        raise VaultError(f"{repo}@{commit[:12]}: no safetensors or GGUF weights to download"
                         + (" (check include)" if include else ""))
    return files, left_out


@dataclass
class Preview:
    """What a pick would store, shown before the yes."""
    revision: str
    license: str
    files: list[tuple[str, int]]        # (path, bytes)
    hashes: dict[str, str]              # path -> SHA-256, where Hugging Face publishes one
    task: str = ""                      # what Hugging Face says the model is for, such as "text-generation"


def preview_repo(repo: str, revision: str = "", include: list[str] | None = None, *, transport=None) -> Preview:
    """The commit, license and files `add` would store. Downloads nothing."""
    client = _client(transport)
    try:
        info = _repo_info(client, repo, revision or "main")
    finally:
        client.close()
    commit = str(info.get("sha", ""))
    if not COMMIT_RE.fullmatch(commit):
        raise VaultError(f"{repo}: Hugging Face did not return a commit hash")
    if COMMIT_RE.match(revision) and commit != revision:
        raise VaultError(f"{repo}: asked for commit {revision[:12]}, Hugging Face returned {commit[:12]}")
    files, _ = _select_files(info, repo, commit, include)
    return Preview(commit, _license_of(info),
                   [(s["rfilename"], s.get("size") or (s.get("lfs") or {}).get("size") or 0) for s in files],
                   {s["rfilename"]: s["lfs"]["sha256"] for s in files if (s.get("lfs") or {}).get("sha256")},
                   str(info.get("pipeline_tag") or ""))


def preview_folder(source: str | Path, include: list[str] | None = None) -> list[tuple[str, int]]:
    """(path, bytes) of the files `import_local` would take from a folder."""
    source = Path(source)
    if not source.is_dir():
        raise VaultError(f"{source} is not a folder")
    return [(rel, path.stat().st_size) for rel, path in _select_folder(source, include)[0]]


def _select_folder(source: Path, include: list[str] | None = None,
                   ) -> tuple[list[tuple[str, Path]], list[FileCheck]]:
    """((name, path) of the files `import_local` takes from a folder, what it leaves there and why).

    With `include`, the weight files it matches and the side files in the same folders as those: the
    folder can hold other models, whose files are not this one's."""
    files, left_out = [], []
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        rel = path.relative_to(source).as_posix()
        if classify(rel) == "refused":
            left_out.append(FileCheck(rel, "not_allowed", "pickle, code or unknown file type; left where it is"))
        elif problem := windows_problem(rel):
            left_out.append(FileCheck(rel, "not_allowed", f"{problem}; left where it is"))
        elif include and classify(rel) == "weight" and not any(fnmatch.fnmatch(rel, g) for g in include):
            left_out.append(FileCheck(rel, "skipped"))
        else:
            files.append((rel, path))
    folders = {path.parent for rel, path in files if classify(rel) == "weight"}
    if not folders:
        raise NoWeights(f"{source}: no safetensors or GGUF weights to import"
                        + (" (check include)" if include else ""))
    if include:
        left_out += [FileCheck(rel, "skipped") for rel, path in files if path.parent not in folders]
        files = [(rel, path) for rel, path in files if path.parent in folders]
    return files, left_out


def spelled(name: str, names: Iterable[str]) -> str:
    """`name` as `names` spells it, or "" if it is not there. Case does not matter, as on Windows, but
    an exact match comes first."""
    names = sorted(names)
    return name if name in names else next((n for n in names if n.casefold() == name.casefold()), "")


def stored_as(vault_dir: str | Path, name: str, files: list[tuple[str, int]], *, revision: str = "",
              hash_of: Callable[[str], str] = lambda path: "") -> str:
    """The name the vault already stores exactly these files under, or "" if it has no such model.

    `sync` skips a stored model, so a pick that differs from it would be recorded and never
    downloaded. That is a VaultError here. `revision` is "" for an import, which has no commit;
    a size of 0 or an empty hash means it is not known.
    """
    models = read_manifest(vault_dir)["models"]
    key = spelled(name, models)
    if not key:
        return ""
    entry = models[key]
    stored = {path.casefold(): record for path, record in entry["files"].items()}
    new = {path.casefold(): (path, size) for path, size in files}
    same = set(stored) == set(new) and (not revision or entry.get("revision") == revision)
    for folded, (path, size) in new.items() if same else ():
        record = stored[folded]
        if size and size != record["bytes"]:
            same = False
            break
        digest = hash_of(path)
        if digest and digest != record["sha256"]:
            same = False
            break
    if same:
        return key
    now = [f"commit {entry['revision']}" if entry.get("revision") else "imported from a folder"]
    now += [f"  {record['bytes'] / 1e9:>7.2f} GB  {path}" for path, record in sorted(entry["files"].items())]
    raise VaultError("\n".join([f"{key} is already in the vault with other files or another commit, and the vault "
                                "keeps one entry per repo. Stored now:", *now]))


def printable(text: object) -> str:
    """Text from a model repo or folder, safe to show on a terminal."""
    return "".join(c for c in str(text) if c.isprintable())


def _repo_info(client: httpx.Client, repo: str, revision: str) -> dict:
    try:
        resp = client.get(f"{HF}/api/models/{repo}/revision/{revision}", params={"blobs": "true"})
    except httpx.HTTPError as exc:
        raise HubError(f"cannot reach Hugging Face ({type(exc).__name__}: {exc})") from None
    if resp.status_code in (401, 403):
        raise HubError(f"{repo}: access denied (gated? accept its terms on Hugging Face and set HF_TOKEN)",
                       resp.status_code)
    if resp.status_code != 200:
        raise HubError(f"{repo}@{revision}: Hugging Face answered HTTP {resp.status_code}", resp.status_code)
    return resp.json()


def _license_of(info: dict) -> str:
    card = info.get("cardData") or {}
    if card.get("license"):
        return str(card["license"])
    tags = [t for t in info.get("tags", []) if t.startswith("license:")]
    return tags[0].split(":", 1)[1] if tags else "unknown"


def _fetch_file(client, repo: str, commit: str, sibling: dict, target: Path,
                watch: Watch | None = None, overwrite: bool = True) -> tuple[FileCheck, dict]:
    name = sibling["rfilename"]
    expected = (sibling.get("lfs") or {}).get("sha256", "")
    size = sibling.get("size") or (sibling.get("lfs") or {}).get("size")
    path = target / name
    if path.exists() and expected and sha256_of(path, watch) == expected:
        return FileCheck(name, "present"), {"bytes": path.stat().st_size, "sha256": expected}
    if classify(name) == "weight" and not expected:
        return FileCheck(name, "refused", "Hugging Face lists no SHA-256 for this weight file"), {}
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    remove_file(part)                   # left by a run that was killed
    try:
        try:
            blocks = _watched(_download(client, f"{HF}/{repo}/resolve/{commit}/{name}"), "downloading", watch)
            status = next(blocks)
            if status != 200:
                return FileCheck(name, f"http_{status}"), {}
            with part.open("wb") as handle:
                for block in blocks:
                    handle.write(block)
        except httpx.HTTPError as exc:
            return FileCheck(name, "error", type(exc).__name__), {}
        actual = sha256_of(part, watch)
        if expected and actual != expected:
            return FileCheck(name, "hash_mismatch", f"expected {expected[:12]}, got {actual[:12]}"), {}
        if size and part.stat().st_size != size:
            return FileCheck(name, "size_mismatch", f"expected {size} bytes"), {}
        problem = scan_file(part, path.suffix)
        if problem:
            return FileCheck(name, "refused", problem), {}
        if path.exists() and not overwrite:
            # Only now, because Hugging Face publishes no hash for most side files.
            if sha256_of(path, watch) != actual:
                return FileCheck(name, "in_the_way", "there already with other content"), {}
            return FileCheck(name, "present"), {"bytes": path.stat().st_size, "sha256": actual}
        _put_in_place(part, path)
    finally:
        remove_file(part)               # gone already when all went well
    return FileCheck(name, "downloaded"), {"bytes": path.stat().st_size, "sha256": actual}


def _put_in_place(part: Path, path: Path) -> None:
    if path.exists():
        path.chmod(stat.S_IWUSR | stat.S_IRUSR)
    patiently(lambda: part.replace(path))
    _make_read_only(path)


def _download(client, url: str) -> Iterator:
    """The answer's status, then the file in blocks."""
    with client.stream("GET", url) as resp:
        yield resp.status_code
        if resp.status_code == 200:
            yield from resp.iter_bytes(2**20)


def _watched(items: Iterator, step: str, watch: Watch | None) -> Iterator:
    """`items`, which come from the network. With a `watch` they are read on another thread, because a read can
    wait for minutes: when the watch ends the work, that thread is left behind and ends by itself."""
    if watch is None:
        yield from items
        return
    ready: queue.Queue = queue.Queue(4)
    left = threading.Event()

    def give(item: tuple) -> bool:
        while not left.is_set():
            try:
                ready.put(item, timeout=WATCH_S)
                return True
            except queue.Full:
                pass
        return False

    def read() -> None:
        try:
            for item in items:
                if not give((item, None)):
                    return
            give((None, StopIteration()))
        except BaseException as exc:        # raised again on the thread that waits, or lost with nobody waiting
            give((None, exc))

    threading.Thread(target=read, daemon=True).start()
    try:
        while True:
            watch(step, 0)
            try:
                item, problem = ready.get(timeout=WATCH_S)
            except queue.Empty:
                continue
            if isinstance(problem, StopIteration):
                return
            if problem:
                raise problem
            if isinstance(item, bytes):
                watch(step, len(item))
            yield item
    finally:
        left.set()


def _watched_call(work: Callable[[], dict], step: str, watch: Watch | None) -> dict:
    """_watched for one answer."""
    def answer() -> Iterator[dict]:
        yield work()

    return next(_watched(answer(), step, watch))


# ---------- import local files ----------

def import_local(vault_dir: str | Path, source: str | Path, name: str, log: RunLog, *,
                 license_: str = "unknown", origin: str = "", move: bool = False,
                 include: list[str] | None = None, files: list[str] | None = None,
                 watch: Watch | None = None) -> AddResult:
    """Copy (or move) a model folder already on this PC, such as an LM Studio download, into the vault.
    `include` globs pick weight files, as for `add`; see _select_folder. `files` are the names preview_folder
    gave, when those were checked: exactly they are taken, whatever the folder holds by now."""
    vault_dir, source = Path(vault_dir), Path(source)
    if not source.is_dir():
        raise VaultError(f"{source} is not a folder")
    target = model_dir(vault_dir, name)
    if files is None:
        chosen, left_out = _select_folder(source, include)
    else:
        chosen, left_out = [(rel, source / rel) for rel in files], []
    result = AddResult(name=name, license=license_, files=left_out)
    entry = {"source": "import", "origin": origin or str(source), "license": license_,
             "added_at": _now(), "files": {}}
    for rel, path in chosen:
        problem = scan_file(path)
        if problem:
            result.files.append(FileCheck(rel, "refused", problem))
            continue
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if move:
            if dest.exists():
                dest.chmod(stat.S_IWUSR | stat.S_IRUSR)
            shutil.move(path, dest)
            _make_read_only(dest)
            digest = sha256_of(dest, watch)
        else:
            digest = _copy(path, dest, watch)
        entry["files"][rel] = {"bytes": dest.stat().st_size, "sha256": digest}
        result.files.append(FileCheck(rel, "imported"))
        log.step("vault", action="import", model=name, file=rel, outcome="imported",
                 bytes=dest.stat().st_size, sha256=digest)
    if not any(classify(f.path) == "weight" and f.outcome == "imported" for f in result.files):
        raise NoWeights(f"{source}: no safetensors or GGUF weights to import")
    if result.ok:
        manifest = read_manifest(vault_dir)
        manifest["models"][name] = entry
        write_manifest(vault_dir, manifest)
    return result


def _copy(path: Path, dest: Path, watch: Watch | None) -> str:
    """Copies a file into the vault under another name first, so a stopped copy never looks like a model.
    Returns the copy's SHA-256."""
    part = dest.with_name(dest.name + ".part")
    remove_file(part)                   # left by a run that was killed
    try:
        with path.open("rb") as source, part.open("wb") as copy:
            for block in iter(lambda: source.read(BLOCK), b""):
                if watch:
                    watch("copying", len(block))
                copy.write(block)
        times = path.stat()
        os.utime(part, ns=(times.st_atime_ns, times.st_mtime_ns))
        digest = sha256_of(part, watch)
        _put_in_place(part, dest)
    finally:
        remove_file(part)               # gone already when all went well
    return digest


# ---------- verify ----------

def verify(vault_dir: str | Path, names: list[str] | None = None) -> dict[str, list[FileCheck]]:
    """Re-hash every recorded file. Anything other than "ok" needs attention."""
    vault_dir = Path(vault_dir)
    manifest = read_manifest(vault_dir)["models"]
    unknown = set(names or ()) - set(manifest)
    if unknown:
        raise VaultError(f"not in the vault: {', '.join(sorted(unknown))}")
    report: dict[str, list[FileCheck]] = {}
    for name, entry in sorted(manifest.items()):
        if names and name not in names:
            continue
        folder = model_dir(vault_dir, name)
        checks = []
        for rel, record in sorted(entry["files"].items()):
            path = folder / rel
            if not path.exists():
                checks.append(FileCheck(rel, "missing"))
            elif sha256_of(path) != record["sha256"]:
                checks.append(FileCheck(rel, "changed", "SHA-256 no longer matches the manifest"))
            elif _is_writable(path):
                checks.append(FileCheck(rel, "writable", "intact, but not read-only"))
            else:
                checks.append(FileCheck(rel, "ok"))
        recorded = set(entry["files"])
        for path in sorted(p for p in folder.rglob("*") if p.is_file()) if folder.exists() else []:
            rel = path.relative_to(folder).as_posix()
            if rel not in recorded:
                checks.append(FileCheck(rel, "unrecorded", "file in the folder but not in the manifest"))
        report[name] = checks
    return report


# ---------- picks: the models chosen for the vault ----------

SOURCES = ("huggingface", "import")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


@dataclass
class Pick:
    name: str                       # <publisher>/<repo>, also the Hugging Face repo for source = huggingface
    why: str                        # the decision: which bench run or reason chose it
    source: str = "huggingface"
    revision: str = ""              # huggingface: the full 40-character commit, so the pick is exact
    include: list[str] = field(default_factory=list)   # weight files to keep, e.g. "*Q4_K_M.gguf"
    path: str = ""                  # import: the folder on this PC, e.g. an LM Studio model folder
    license: str = ""               # import: the base model's license

    def __post_init__(self) -> None:
        model_dir(Path("."), self.name)
        if self.source not in SOURCES:
            raise VaultError(f"{self.name}: source must be one of {SOURCES}, not {self.source!r}")
        if not self.why.strip():
            raise VaultError(f"{self.name}: say why it was picked (why = \"...\")")
        if self.source == "huggingface" and not COMMIT_RE.match(self.revision):
            raise VaultError(f"{self.name}: revision must be a full 40-character commit hash, not {self.revision!r}")
        if self.source == "import" and not (self.path and self.license):
            raise VaultError(f"{self.name}: an import needs path and license")


def load_picks(path: str | Path) -> list[Pick]:
    path = Path(path)
    if not path.exists():
        raise VaultError(f"{path} not found; the vault only stores models picked there")
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    picks = [Pick(**entry) for entry in raw.get("model", [])]
    names = [p.name for p in picks]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        raise VaultError(f"picked twice: {', '.join(duplicates)}")
    return picks


def check_not_picked(picks_path: str | Path, name: str) -> None:
    """VaultError if `name` is already picked, or the picks file cannot be read."""
    try:
        picks = load_picks(picks_path)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, TypeError) as exc:
        raise VaultError(f"{picks_path} cannot be read ({exc})") from None
    # Case is ignored because Windows would put both spellings in the same folder.
    if name.casefold() in {p.name.casefold() for p in picks}:
        raise VaultError(f"{name} is already picked in {picks_path}")


def pick_block(pick: Pick) -> str:
    """The [[model]] lines for a pick added by hand. VaultError for control characters."""
    def string(value: str) -> str:
        if any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in value):
            raise VaultError(f"a value holds a control character or line break: {value!r}")
        # A JSON string is then a valid TOML basic string.
        return json.dumps(value, ensure_ascii=False)

    lines = [f"# added by hand {datetime.now(timezone.utc):%Y-%m-%d}", "[[model]]", f"name = {string(pick.name)}"]
    if pick.source != "huggingface":
        lines.append(f"source = {string(pick.source)}")
    if pick.revision:
        lines.append(f"revision = {string(pick.revision)}")
    if pick.include:
        lines.append(f"include = [{', '.join(map(string, pick.include))}]")
    if pick.path:
        lines.append(f"path = {string(pick.path)}")
    if pick.license:
        lines.append(f"license = {string(pick.license)}")
    lines.append(f"why = {string(pick.why)}")
    return "\n".join(lines) + "\n"


def settle_pick(vault_dir: str | Path, pick: Pick, files: list[tuple[str, int]],
                hash_of: Callable[[str], str] = lambda path: "") -> tuple[Pick, bool]:
    """The last checks before a pick is asked about or written, for the command line and the chat page.
    Returns it under the name the vault stores it as, and whether these very files are stored already."""
    stored = stored_as(vault_dir, pick.name, files, revision=pick.revision, hash_of=hash_of)
    pick = replace(pick, name=stored or pick.name)      # the vault's spelling, so sync sees it as stored
    pick_block(pick)                                    # refuses control characters
    return pick, bool(stored)


def append_pick(picks_path: Path, pick: Pick) -> tuple[bytes, bytes]:
    """Add a pick to vault.toml, keeping every byte already there. The new file replaces
    the old one in one step, and only after it loads. Returns the file before and after, for take_back_pick."""
    picks_path = Path(picks_path).resolve()
    check_not_picked(picks_path, pick.name)
    before = picks_path.read_bytes()
    newline = "\r\n" if b"\r\n" in before else "\n"
    gap = ""
    if before:
        gap = newline if before.endswith(b"\n") else newline * 2
    after = before + (gap + pick_block(pick).replace("\n", newline)).encode("utf-8")

    def check(temp: Path) -> None:
        try:
            loaded = load_picks(temp)
        except (ValueError, TypeError) as exc:      # TOMLDecodeError is a ValueError
            raise VaultError(f"{picks_path} would not load with this pick, so it was not changed ({exc})") from None
        if loaded[-1] != pick:
            raise VaultError(f"{picks_path} would not load this pick as given, so it was not changed")

    _replace_bytes(picks_path, after, check)
    return before, after


def take_back_pick(picks_path: Path, before: bytes, after: bytes) -> bool:
    """Undoes append_pick, unless the file was changed since. Returns whether the pick is out."""
    picks_path = Path(picks_path).resolve()
    if picks_path.read_bytes() != after:
        return False
    _replace_bytes(picks_path, before)
    return True


def _replace_bytes(path: Path, data: bytes, check: Callable[[Path], None] = lambda temp: None) -> None:
    """In one step, and only if `check` accepts the new file."""
    handle, temp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".part")
    temp = Path(temp_name)
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        check(temp)
        shutil.copymode(path, temp)
        patiently(lambda: temp.replace(path))
    finally:
        patiently(lambda: temp.unlink(missing_ok=True))


def confirm_pick(summary: str, *, stdin=sys.stdin, ask=input, stdout=None) -> bool:
    """Show what would be added and take a typed yes. Only a person at the keyboard can pick,
    and only one who can see the question."""
    stdout = sys.stdout if stdout is None else stdout
    print(summary, file=stdout)
    if stdin is None or not stdin.isatty():
        print("vault add needs you at the keyboard", file=stdout)
        return False
    if stdout is None or not stdout.isatty():
        # On stderr, because stdout goes somewhere the person is not looking.
        print("vault add needs you at the keyboard, with its output on the screen", file=sys.stderr)
        return False
    try:
        return ask("Add this pick to vault.toml and download it? [y/N] ").strip().lower() in {"y", "yes"}
    except EOFError:
        return False


def card_slug(repo: str) -> str:
    """A model card id from <publisher>/<repo>, or "" if the repo part has nothing usable."""
    name = repo.partition("/")[2].lower().removesuffix("-gguf")
    return re.sub(r"[^a-z0-9.\-]", "-", name).lstrip(".-")[:48]


def plan(vault_dir: str | Path, picks: list[Pick]) -> list[tuple[str, str]]:
    """(name, state) for every pick and every stored model.

    States: "stored" (picked and in the vault at that revision), "to add",
    "to update" (stored at another revision), "not picked" (in the vault, not in
    vault.toml; the vault never deletes it, you decide).
    """
    stored = read_manifest(vault_dir)["models"]
    rows = []
    for pick in picks:
        entry = stored.get(pick.name)
        if not entry:
            rows.append((pick.name, "to add"))
        elif pick.source == "huggingface" and entry.get("revision") != pick.revision:
            rows.append((pick.name, "to update"))
        else:
            rows.append((pick.name, "stored"))
    picked = {p.name for p in picks}
    rows += [(name, "not picked") for name in sorted(stored) if name not in picked]
    return rows


def record_why(vault_dir: str | Path, pick: Pick) -> None:
    """Puts the reason of a stored pick in the manifest."""
    manifest = read_manifest(vault_dir)
    manifest["models"][pick.name]["why"] = pick.why
    write_manifest(vault_dir, manifest)


def sync(vault_dir: str | Path, picks: list[Pick], log: RunLog, *, only: list[str] | None = None,
         transport=None, on_stored: Callable[[str], None] | None = None) -> list[AddResult]:
    """Store each pick that is not in the vault yet. Never removes anything.

    `on_stored` gets each name as soon as it is stored, so a later pick that fails does not skip it."""
    unknown = set(only or ()) - {p.name for p in picks}
    if unknown:
        raise VaultError(f"not picked in vault.toml: {', '.join(sorted(unknown))}")
    states = dict(plan(vault_dir, picks))
    results = []
    for pick in picks:
        if (only and pick.name not in only) or states[pick.name] == "stored":
            continue
        if pick.source == "huggingface":
            result = add(vault_dir, pick.name, log, revision=pick.revision, include=pick.include or None,
                         transport=transport)
        else:
            try:
                result = import_local(vault_dir, pick.path, pick.name, log, license_=pick.license,
                                      include=pick.include or None)
            except NoWeights as exc:     # a failed pick, so the ones after it are still stored
                log.step("vault", action="import", model=pick.name, outcome="refused", detail=str(exc))
                result = AddResult(name=pick.name, license=pick.license,
                                   files=[FileCheck(pick.path, "refused", str(exc))])
        if result.ok:
            record_why(vault_dir, pick)
            if on_stored:
                on_stored(pick.name)
        results.append(result)
    return results
