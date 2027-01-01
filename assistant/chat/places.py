"""Which files a project's folders and repos offer to be read, and which are refused.

The files are only listed here, never opened. A cloned repo is other people's work, so neither its links nor
its git settings are trusted. Names and paths never go into an exception's text.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass
from fnmatch import fnmatchcase
from itertools import takewhile
from pathlib import Path, PurePath

MAX_FILES = 5000        # in one project
MAX_TEXT, MAX_PDF = 1024**2, 50 * 1024**2
LONG_PATH = 260         # from this length Windows without long-path support does not find a file
GIT_S = 20.0
WINDOWS = os.name == "nt"
GIT = "git.exe" if WINDOWS else "git"       # by its full name, so that no git.bat runs through a shell
TEXT_ENDINGS = set(
    ".txt .md .markdown .rst .tex .py .pyi .js .jsx .ts .tsx .css .html .htm .ipynb .ps1 .sh .bat .cmd .toml .yaml "
    ".yml .ini .cfg .xml .sql .r .java .c .h .cpp .hpp .cs .go .rs .rb .php .swift .kt".split())
DATA_ENDINGS = {".csv", ".tsv", ".json", ".jsonl"}
TEXT_NAMES = {"dockerfile", "makefile", "license", "readme"}
KEY_NAMES = (".env*", "*.key", "*.pem", "*.pfx", "*.p12", "*.kdbx", "id_rsa*", "id_ed25519*", "*key*.txt",
             "*token*.txt", "*secret*", "credentials*")
NOT_WALKED = {"node_modules", "venv", "__pycache__"}        # beside the names that start with a dot
KEYS = "may hold a password or key"
# Why a place cannot be read, after its name.
TROUBLE = {
    "not_found": "was not found",
    "unreadable": "could not be read",
    "moved": "now leads to another folder",
    "no_git": "needs git, which was not found on this PC",
    "owner": "belongs to another user of this PC, so git does not open it",
    "slow": "took git too long to read",
    "ignored": "is ignored by the git repo around it, so nothing in it is read",
    "partial": "lacks parts that git would have to download first",
    "not_repo": "is not a repo that git can read",
    "drive": "is a whole drive",
    "home": "holds your whole home folder",
    "app_data": "holds this app's own data",
}
MESSAGES = {
    **{code: f"This folder {why}." for code, why in TROUBLE.items()},
    "not_absolute": "Give the folder's full path, such as C:\\Users\\you\\Documents\\Notes.",
    "not_repo": "This is not the top folder of a git repo.",
    "drive": "This is a whole drive. Choose a folder on it.",
    "home": "This holds your whole home folder. Choose a folder inside your home folder.",
    "app_data": "This app keeps its own data here. Choose another folder.",
    "network": "Network folders are not supported. Choose a folder on this PC.",
}


class PlaceRefused(ValueError):
    """A folder that cannot be used. Its text is only the code, so a path cannot reach a log."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code
        self.message = MESSAGES[code]       # for the page


@dataclass(frozen=True)
class FoundFile:
    place_id: str
    path: str               # inside the place, with "/"
    full: Path
    size: int
    changed_ns: int


@dataclass(frozen=True)
class Listing:
    files: list[FoundFile]
    skipped: list[dict]     # {"place_id", "path", "why"}; the entry for KEYS has no path, but a "count"
    problems: list[dict]    # {"place_id", "why"}: a place that could not be read, or not all of it


def check_place(kind: str, path: str, data_dir: Path) -> Path:
    """The folder the person typed or pasted, resolved. Raises PlaceRefused when a project may not have it."""
    path = path.strip()
    if len(path) > 1 and path[0] == path[-1] == '"':        # Windows' "Copy as path" adds them
        path = path[1:-1].strip()
    # By the text alone, because Windows signs in at a server it is only asked about. This also takes the \\?\ and
    # \\.\ names. Not in _folder: a mapped drive is stored by the \\server\share it resolves to.
    if path.replace("/", "\\").startswith("\\\\"):
        raise PlaceRefused("network")
    folder = _folder(path, data_dir)
    if kind == "repo" and not _is_top(folder):
        raise PlaceRefused("not_repo")
    return folder


def list_files(places: list[dict], data_dir: Path) -> Listing:
    """What the places of one project offer. Repos go first, so a file that a folder holds too is the repo's."""
    listing = Listing([], [], [])
    seen: set[str] = set()
    for place in sorted(places, key=lambda place: place["kind"] != "repo"):
        try:
            root = place_root(place, data_dir)
        except PlaceRefused as refused:
            listing.problems.append({"place_id": place["id"], "why": trouble(refused)})
            continue
        _Reader(place, root, data_dir.resolve(), listing, seen).read()
    return listing


def place_root(place: dict, data_dir: Path) -> Path:
    """The folder of a place the project has. Raises PlaceRefused when it may not be used, or is another by now."""
    root = _folder(place["path"], data_dir)
    if _key(root) != _key(Path(place["path"])):
        raise PlaceRefused("moved")
    return root


def trouble(refused: PlaceRefused) -> str:
    """Why a place of the project cannot be read, after its name."""
    return TROUBLE.get(refused.code, "was not found")


class _Reader:
    """Adds one place's files to the listing."""

    def __init__(self, place: dict, root: Path, data: Path, listing: Listing, seen: set[str]) -> None:
        self.place = place
        self.root = root
        self.data = data
        self.in_data: dict[Path, bool] = {}     # folders already compared with it
        self.listing = listing
        self.seen = seen            # the keys of all files looked at, in every place
        self.keys: dict | None = None       # the one entry that counts names which may hold keys

    def read(self) -> None:
        """Goes through the place's folders. Git lists a working tree at once, with only the repos in it left."""
        repo = self.place["kind"] == "repo"
        folders = [("", repo or _in_a_working_tree(self.root))]
        while folders:
            inside, by_git = folders.pop()
            found = []
            try:
                if by_git and (repo or inside) and not _is_top(self.root / inside):
                    raise PlaceRefused("not_repo")
                for path in self._listed(inside) if by_git else self._walked(inside):
                    if self._is_folder(path):
                        has_git = os.path.lexists(self.root / path / ".git")
                        if repo:
                            self._skip(path, "is a repo of its own")
                        elif has_git or not by_git:     # else a submodule that was never fetched
                            found.append((path + "/", has_git))
                    elif not self._offer(path):
                        return
            except PlaceRefused as refused:
                problem = {"place_id": self.place["id"], "why": TROUBLE[refused.code]}
                if problem not in self.listing.problems:
                    self.listing.problems.append(problem)
                if refused.code == "slow":      # the next repo would keep the person waiting as long again
                    return
            folders += reversed(found)

    def _listed(self, inside: str) -> Iterator[str]:
        """What git tracks, and for a folder also what is new and not ignored, outside the folders no walk enters."""
        folder = self.root / inside
        if self.place["kind"] == "repo":
            names = _names(_git(folder, "ls-files", "-z", "-c"))
        else:
            # Both also ask for a name at the top of the repo. Otherwise git looks at this folder's part of its index
            # alone, and misses rules of the folders around it that are in the index but not on disk.
            tracked = _names(_git(folder, "ls-files", "-z", "-s", "-v", "--", ".", ":(top,glob)**/.gitignore"))
            new = _names(_git(folder, "ls-files", "-z", "-o", "--exclude-standard", "--", ".", ":(top).gitignore"))
            about = [(*facts.split(), name) for facts, _, name in (line.partition("\t") for line in tracked)]
            names = [name for *_, name in about if not name.startswith("../")]
            new = [name for name in new if not name.startswith("../")]
            if not names and not new and not inside and _is_ignored(self.root):
                raise PlaceRefused("ignored")
            new = [name for name in new if all(map(_is_walked, name.split("/")[:-1]))]
            _check_ignore_rules(folder, about, new)
            names += new
        for name in sorted({name.rstrip("/") for name in names}):
            if not self._refused(inside + name):
                yield inside + name

    def _walked(self, inside: str) -> Iterator[str]:
        try:
            names = sorted(os.listdir(self.root / inside))
        except OSError:
            if not inside:
                raise PlaceRefused("unreadable") from None
            self._skip(inside.rstrip("/"), "could not be read")
            return
        for name in names:
            if not self._refused(inside + name) and _is_walked(name):
                yield inside + name

    def _refused(self, path: str) -> bool:
        """Names never offered, as a file or as a folder around it. Those that may hold keys are only counted."""
        full = self.root / path
        if not full.is_relative_to(self.root):      # a made-up git index: even to look there could reach a server
            return True
        key = _key(full)
        data = _key(self.data)
        if key == data or key.startswith(data + os.sep) or any(
                map(self._is_data, takewhile(lambda folder: folder != self.root, full.parents))):
            return True
        if not _may_hold_key(full.relative_to(self.root)):
            return False
        if key not in self.seen:
            self.seen.add(key)
            if self.keys is None:
                self.keys = {"place_id": self.place["id"], "path": "", "why": KEYS, "count": 0}
                self.listing.skipped.append(self.keys)
            self.keys["count"] += 1
        return True

    def _is_data(self, folder: Path) -> bool:
        """Finds the data folder also under a second name, such as \\\\localhost\\C$\\... for C:\\..."""
        if folder not in self.in_data:
            self.in_data[folder] = _same(folder, self.data)
        return self.in_data[folder]

    def _is_folder(self, path: str) -> bool:
        """A real folder. A link to one, or a junction on Windows, is left to _offer, which skips it."""
        try:
            return stat.S_ISDIR(os.lstat(self.root / path).st_mode) and self._is_itself(path)
        except (OSError, ValueError):       # ValueError: a name the system cannot take
            return False

    def _is_itself(self, path: str) -> bool:
        """Whether no link stands on the way. What a link leads to is offered under its own name, if at all: git
        may ignore it, or it may lie outside."""
        full = self.root / path
        try:
            return _key(full.resolve(strict=True)) == _key(full)
        except (OSError, RuntimeError, ValueError):     # RuntimeError: links in a circle
            return False

    def _offer(self, path: str) -> bool:
        """Adds the file, or says why not. False when the project has all the files it may have."""
        full = self.root / path
        key = _key(full)
        ending = full.suffix.lower()
        readable = (ending in TEXT_ENDINGS or ending == ".pdf" or full.name.lower() in TEXT_NAMES
                    or ending in DATA_ENDINGS and self.place["data_files"])
        if not _is_text(path):      # before the system is asked: Windows does not find the file by this name
            if readable and key not in self.seen:
                self.seen.add(key)
                self._skip(path, "has a name that cannot be read")
            return True
        try:
            info = os.lstat(full)
        except (FileNotFoundError, NotADirectoryError):     # tracked, but deleted here, or too long for Windows
            if WINDOWS and len(str(full)) >= LONG_PATH and key not in self.seen:
                self.seen.add(key)
                self._skip(path, "has a path that is too long for Windows")
            return True
        except OSError:
            self._skip(path, "could not be read")
            return True
        is_file = stat.S_ISREG(info.st_mode)
        if key in self.seen or is_file and not readable:
            return True
        self.seen.add(key)
        limit, size = (MAX_PDF, "50 MB") if ending == ".pdf" else (MAX_TEXT, "1 MB")
        if not self._is_itself(path):
            self._skip(path, "is a link")
        elif not is_file:       # a pipe or a device: opening one could wait for ever
            pass
        elif _only_in_the_cloud(info):
            self._skip(path, "is not on this PC")
        elif info.st_size > limit:
            self._skip(path, f"is larger than {size}")
        elif len(self.listing.files) >= MAX_FILES:
            self._skip("", f"more than {MAX_FILES:,} files")
            return False
        else:
            self.listing.files.append(FoundFile(self.place["id"], path, full, info.st_size, info.st_mtime_ns))
        return True

    def _skip(self, path: str, why: str) -> None:
        path = path.encode("utf-8", "replace").decode("utf-8")      # the page and the database take only text
        self.listing.skipped.append({"place_id": self.place["id"], "path": path, "why": why})


def _folder(path: str, data_dir: Path) -> Path:
    """The folder with its links resolved, unless no project may have it."""
    # \\?\C:\ and \\.\C:\ are second names for a drive, which the comparisons here and in _Reader would miss.
    if not Path(path).is_absolute() or path.replace("/", "\\").startswith(("\\\\?\\", "\\\\.\\")):
        raise PlaceRefused("not_absolute")
    try:
        folder = Path(path).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):     # ValueError: a sign no path can have
        raise PlaceRefused("not_found") from None
    if not os.path.isdir(folder):
        raise PlaceRefused("not_found")
    if folder.parent == folder:
        raise PlaceRefused("drive")
    home = Path.home().resolve()
    if any(_same(folder, parent) for parent in (home, *home.parents)):
        raise PlaceRefused("home")
    if any(_same(parent, data_dir) for parent in (folder, *folder.parents)):
        raise PlaceRefused("app_data")
    return folder


def _same(one: Path, other: Path) -> bool:
    """Whether both are one folder, whatever names lead to it."""
    try:
        return os.path.samefile(one, other)
    except (OSError, ValueError):
        return False


def _key(path: Path) -> str:
    """A path to compare by: Windows takes any case of letters."""
    return os.path.normcase(path)


def _names(output: bytes) -> list[str]:
    """Git's names, which need not be UTF-8. os.fsdecode would raise for those on Windows."""
    return [name.decode("utf-8", "surrogateescape") for name in output.split(b"\0") if name]


def _may_hold_key(inside: PurePath) -> bool:
    """By the parts the system sees: on Windows "\\" in a name from git parts it too."""
    return any(fnmatchcase(part.casefold(), name) for part in inside.parts for name in KEY_NAMES)


def _is_walked(name: str) -> bool:
    return not name.startswith(".") and name.lower() not in NOT_WALKED


def _is_text(path: str) -> bool:
    try:
        path.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _only_in_the_cloud(info: os.stat_result) -> bool:
    """Whether reading the file would download it first (OneDrive). Only Windows says so."""
    return bool(getattr(info, "st_file_attributes", 0) & (0x1000 | 0x400000))


def _in_a_working_tree(folder: Path) -> bool:
    return any(os.path.lexists(parent / ".git") for parent in (folder, *folder.parents))


def _is_top(folder: Path) -> bool:
    """Whether the folder is the top of a git working tree: the way up to the top is then empty."""
    return _git(folder, "rev-parse", "--is-inside-work-tree", "--show-cdup").split() == [b"true"]


def _is_ignored(folder: Path) -> bool:
    """Whether the repo around the folder ignores it. Git exits with 1 when it does not. It also says so of a
    folder whose rules let some files through, so this is asked only when git lists nothing in it."""
    return bool(_git(folder, "check-ignore", ".", fine=(0, 1)))


def _check_ignore_rules(folder: Path, tracked: list[tuple[str, ...]], new: list[str]) -> None:
    """Raises PlaceRefused when git lacks an ignore file that could leave out one of the new files. Git takes its own
    copy of one that a sparse checkout left off the disk. Without that copy it goes on, and newer versions do not say
    so. "tracked" has git's mark, mode, object, stage and name of each file."""
    if not new:
        return
    around = {""}       # the folders whose rules count. An ignore file elsewhere may well be missing.
    for name in new:
        while name := name.rpartition("/")[0]:
            around.add(name)
    # "S" or "s" is skip-worktree. Git goes by no rules when the person deleted the file.
    rules = [(name.rpartition("/")[0], git_object) for mark, _, git_object, _, name in tracked
             if mark in ("S", "s") and name.rpartition("/")[2] == ".gitignore"]
    if any(inside.startswith("..") for inside, _ in rules):
        # Git says how far up its top is: a made-up index can name files above it, where nothing may be looked at.
        up = _git(folder, "rev-parse", "--show-cdup").decode("ascii", "replace").count("../")
        around.update("/".join([".."] * steps) for steps in range(1, up + 1))
    away = {git_object for inside, git_object in rules
            if inside in around and not _is_file(folder / inside / ".gitignore")}
    if away:
        found = _git(folder, "cat-file", "--batch-check", given="\n".join(sorted(away)).encode() + b"\n")
        if any(line.endswith(b" missing") for line in found.splitlines()):
            raise PlaceRefused("partial")


def _is_file(path: Path) -> bool:
    """A file itself, not a link: git reads no rules through one."""
    try:
        return stat.S_ISREG(os.lstat(path).st_mode)
    except (OSError, ValueError):
        return False


def _git(folder: Path, *args: str, fine: tuple[int, ...] = (0,), given: bytes = b"") -> bytes:
    """Runs git so that neither the repo's settings nor this app's environment can make it start a program,
    fetch anything or write. Raises PlaceRefused when it does not help."""
    program = shutil.which(GIT)
    # Windows looks in the current folder first, where a git.exe could be anyone's.
    if not program or WINDOWS and _same(Path(program).parent, Path(os.curdir)):
        raise PlaceRefused("no_git")
    env = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
    # A partial clone fetches what it lacks, by a program its settings can name. GIT_ALLOW_PROTOCOL goes before
    # those settings, and works in versions of git that do not know GIT_NO_LAZY_FETCH.
    env |= {"GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    command = [program, "-C", str(folder), "--no-pager", "-c", "core.fsmonitor=false",
               "-c", f"core.hooksPath={os.devnull}", *args]
    try:
        done = subprocess.run(command, env=env, input=given, capture_output=True, timeout=GIT_S,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        raise PlaceRefused("slow") from None
    except OSError:
        raise PlaceRefused("no_git") from None
    failed = done.returncode not in fine
    if failed and b"dubious ownership" in done.stderr:
        raise PlaceRefused("owner")
    # Without an ignore file it could not fetch, git fails, or goes on and would then offer what that file leaves
    # out. Newer versions do not say so, which is why _check_ignore_rules looks as well.
    if any(words in done.stderr for words in (b"lazy fetching disabled", b"from promisor remote")):
        raise PlaceRefused("partial")
    if failed:
        raise PlaceRefused("not_repo")
    if b"fatal:" in done.stderr:
        raise PlaceRefused("partial")
    return done.stdout
