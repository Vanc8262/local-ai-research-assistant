"""Which files a project's folders and repos offer, and what is never offered."""
import hashlib
import os
import shlex
import subprocess
from pathlib import Path, PureWindowsPath
from types import SimpleNamespace

import pytest

from assistant.chat import places as chat_places
from assistant.chat.places import PlaceRefused, check_place, list_files

KEYS = "may hold a password or key"


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """A home of its own, so that this PC's git settings change nothing."""
    home = tmp_path / "home"
    home.mkdir()
    empty = tmp_path / "gitconfig"
    empty.touch()
    for name in ("HOME", "USERPROFILE", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return home


@pytest.fixture
def data(tmp_path):
    data = tmp_path / "app-data"
    data.mkdir()
    return data


def git(folder, *args):
    # core.longpaths: without it git on Windows cannot add a path of 260 signs
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    "-c", "protocol.file.allow=always", "-c", "core.longpaths=true", *args],
                   check=True, capture_output=True)


def write(folder, *names, text="text\n"):
    for name in names:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def repo(folder, *tracked):
    folder.mkdir(parents=True, exist_ok=True)
    git(folder, "init", "-q")
    write(folder, *tracked)
    git(folder, "add", "-f", "--", *tracked)
    git(folder, "commit", "-q", "--allow-empty", "-m", "first")
    return folder


def place(folder, kind="folder", place_id="p1", data_files=False):
    return {"id": place_id, "kind": kind, "name": folder.name, "path": str(folder), "data_files": data_files}


def link(path, target):
    try:
        path.symlink_to(target, target_is_directory=target.is_dir())
    except OSError:
        pytest.skip("this account may not make links")


def paths(listing):
    return sorted(found.path for found in listing.files)


def starts(script, marker):
    """A program for a git setting. It leaves the marker when git starts it."""
    script.write_text(f"#!/bin/sh\necho started > {shlex.quote(marker.as_posix())}\n", encoding="utf-8")
    script.chmod(0o755)
    return script.as_posix()


# -- what is offered -------------------------------------------------------------

def test_a_repo_offers_only_tracked_files(tmp_path, data):
    folder = repo(tmp_path / "app", "src/main.py", "README", "Makefile", "photo.png", ".github/workflows/ci.yml")
    write(folder, "new.py")
    listing = list_files([place(folder, "repo")], data)
    assert paths(listing) == [".github/workflows/ci.yml", "Makefile", "README", "src/main.py"]
    assert listing.skipped == [] and listing.problems == []
    found = next(found for found in listing.files if found.path == "src/main.py")
    info = (folder / "src" / "main.py").stat()
    assert (found.place_id, found.full) == ("p1", folder / "src" / "main.py")
    assert (found.size, found.changed_ns) == (info.st_size, info.st_mtime_ns)


def test_a_tracked_file_that_was_deleted_is_left_out(tmp_path, data):
    folder = repo(tmp_path / "app", "a.py", "b.py")
    (folder / "b.py").unlink()
    listing = list_files([place(folder, "repo")], data)
    assert paths(listing) == ["a.py"] and listing.skipped == []


@pytest.mark.parametrize("windows, length, said", [(True, 260, True), (True, 259, False), (False, 260, False)])
def test_a_path_too_long_for_windows_is_said(tmp_path, data, monkeypatch, windows, length, said):
    """Without long-path support Windows says "not found" of such a file, as of one that was deleted."""
    folder = tmp_path / "app"
    room = length - len(str(folder / "x")) + 1          # for the name inside the folder
    name = "d" * 100 + "/" + "f" * (room - 101 - len(".py")) + ".py"
    assert len(str(folder / name)) == length
    repo(folder, "a.py", name)
    (folder / name).unlink()                            # stands in for what such a Windows cannot see
    monkeypatch.setattr(chat_places, "WINDOWS", windows)
    listing = list_files([place(folder, "repo")], data)
    assert paths(listing) == ["a.py"]
    why = {"place_id": "p1", "path": name, "why": "has a path that is too long for Windows"}
    assert listing.skipped == ([why] if said else [])


def test_a_folder_is_walked_without_packages_and_hidden_names(tmp_path, data):
    folder = tmp_path / "notes"
    write(folder, "a.md", "deep/er/B.TXT", "node_modules/x.js", "deep/.venv/x.py", "venv/x.py", "__pycache__/x.py",
          ".obsidian/x.md", ".hidden.md", "photo.png")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["a.md", "deep/er/B.TXT"]
    assert listing.skipped == [] and listing.problems == []


@pytest.mark.parametrize("inside", ["", "work/app/"])
def test_a_folder_leaves_out_what_its_repo_ignores(tmp_path, data, inside):
    folder = tmp_path / "notes"
    tree = repo(folder / inside, "main.py", ".gitignore")
    write(tree, ".gitignore", text="private/\n*.log.txt\n")
    write(tree, "new.py", "private/diary.md", "run.log.txt")
    assert paths(list_files([place(folder)], data)) == [inside + "main.py", inside + "new.py"]


def test_a_folder_inside_a_repo_leaves_out_what_that_repo_ignores(tmp_path, data):
    tree = repo(tmp_path / "app", "docs/a.md", "main.py")
    write(tree, ".gitignore", text="diary.md\n")
    write(tree, "docs/diary.md", "docs/new.md")
    assert paths(list_files([place(tree / "docs")], data)) == ["a.md", "new.md"]


@pytest.mark.parametrize("rule", ["notes/", "notes/*", "work/"])
def test_a_folder_that_its_repo_ignores_says_so(tmp_path, data, rule):
    tree = repo(tmp_path / "app", "main.py")
    write(tree, ".gitignore", text=rule + "\n")
    write(tree, "work/notes/diary.md", "notes/diary.md")
    folder = tree / "work" / "notes" if rule == "work/" else tree / "notes"
    listing = list_files([place(folder)], data)
    assert listing.files == []
    assert listing.problems == [
        {"place_id": "p1", "why": "is ignored by the git repo around it, so nothing in it is read"}]


@pytest.mark.parametrize("rules, inside, offered", [
    ("*\n!*.md\n", "", ["keep.md"]),
    ("*\n!*/\n!*.md\n", "", ["docs/pub/a.md", "keep.md", "notes/keep.md"]),
    ("notes/*\n!notes/keep.md\n", "notes", ["keep.md"]),
    ("docs/*\n!docs/pub/\n", "docs", ["pub/a.md"])])
def test_an_ignore_file_that_lets_some_through_offers_those(tmp_path, data, rules, inside, offered):
    tree = repo(tmp_path / "app")
    write(tree, ".gitignore", text=rules)
    write(tree, "keep.md", "drop.txt", "notes/keep.md", "notes/drop.txt", "docs/pub/a.md", "docs/drop.txt")
    listing = list_files([place(tree / inside)], data)
    assert paths(listing) == offered
    assert listing.problems == []


def test_new_files_among_packages_are_left_out_and_tracked_ones_stay(tmp_path, data):
    folder = repo(tmp_path / "app", "main.py", "node_modules/kept.js", ".github/ci.yml")
    repo(folder / "node_modules" / "package", "inner.js")
    write(folder, "new.md", "node_modules/new.js", "sub/venv/new.py", ".venv/new.py", "sub/__pycache__/new.py")
    assert paths(list_files([place(folder)], data)) == [".github/ci.yml", "main.py", "new.md", "node_modules/kept.js"]


def test_a_repo_in_a_repo_follows_its_own_ignore_rules(tmp_path, data):
    outer = repo(tmp_path / "outer", "a.md")
    inner = repo(outer / "inner", "b.md")
    write(inner, ".gitignore", text="diary.md\n")
    write(inner, "diary.md", "new.md")
    assert paths(list_files([place(outer)], data)) == ["a.md", "inner/b.md", "inner/new.md"]


def test_a_submodule_of_a_repo_is_named_and_left_out(tmp_path, data):
    library = repo(tmp_path / "library", "lib.py")
    outer = repo(tmp_path / "outer", "a.md")
    git(outer, "submodule", "add", "-q", str(library), "lib")
    listing = list_files([place(outer, "repo")], data)
    assert paths(listing) == ["a.md"]
    assert listing.skipped == [{"place_id": "p1", "path": "lib", "why": "is a repo of its own"}]
    assert paths(list_files([place(outer)], data)) == ["a.md", "lib/lib.py"]
    git(outer, "submodule", "deinit", "-q", "-f", "lib")
    assert paths(list_files([place(outer)], data)) == ["a.md"]


@pytest.mark.parametrize("inside", ["", "app"])
def test_a_file_under_folder_and_repo_counts_once_for_the_repo(tmp_path, data, inside):
    folder = tmp_path / "work"
    tree = repo(folder / inside, "main.py")
    write(folder, "plan.md")
    listing = list_files([place(folder, place_id="folder"), place(tree, "repo", "repo")], data)
    assert sorted((found.place_id, found.path) for found in listing.files) == [
        ("folder", "plan.md"), ("repo", "main.py")]


def test_two_repos_with_the_same_file_name_keep_both(tmp_path, data):
    one, two = repo(tmp_path / "one", "README.md"), repo(tmp_path / "two", "README.md")
    listing = list_files([place(one, "repo", "1"), place(two, "repo", "2")], data)
    assert [(found.place_id, found.path) for found in listing.files] == [("1", "README.md"), ("2", "README.md")]


def test_data_files_only_when_asked(tmp_path, data):
    folder = tmp_path / "notes"
    write(folder, "a.md", "b.csv", "c.tsv", "d.json", "e.jsonl")
    assert paths(list_files([place(folder)], data)) == ["a.md"]
    assert paths(list_files([place(folder, data_files=True)], data)) == ["a.md", "b.csv", "c.tsv", "d.json",
                                                                        "e.jsonl"]


# -- what never is ---------------------------------------------------------------

@pytest.mark.parametrize("kind", ["folder", "repo"])
def test_a_link_that_leads_outside_is_skipped(tmp_path, data, kind):
    write(tmp_path / "private", "diary.md")
    folder = repo(tmp_path / "app", "a.md") if kind == "repo" else tmp_path / "notes"
    write(folder, "a.md")
    link(folder / "file.md", tmp_path / "private" / "diary.md")
    link(folder / "more", tmp_path / "private")
    if kind == "repo":
        git(folder, "add", ".")
    listing = list_files([place(folder, kind)], data)
    assert paths(listing) == ["a.md"]
    assert listing.skipped == [{"place_id": "p1", "path": name, "why": "is a link"} for name in ("file.md", "more")]


def test_a_tracked_folder_that_became_a_link_is_not_followed(tmp_path, data):
    write(tmp_path / "private", "a.md")
    folder = repo(tmp_path / "app", "docs/a.md")
    (folder / "docs" / "a.md").unlink()
    (folder / "docs").rmdir()
    link(folder / "docs", tmp_path / "private")
    assert list_files([place(folder, "repo")], data).files == []


def test_a_made_up_git_index_leads_nowhere_else(tmp_path, data, monkeypatch):
    write(tmp_path / "private", "diary.md", "letter.md")
    folder = repo(tmp_path / "app", "a.md")
    names = ["a.md", "../private/diary.md", str(tmp_path / "private" / "letter.md")]
    monkeypatch.setattr(chat_places, "_is_top", lambda folder: True)
    monkeypatch.setattr(chat_places, "_git", lambda *args: "\0".join(names).encode() + b"\0")
    looked, lstat = [], os.lstat
    monkeypatch.setattr(chat_places.os, "lstat", lambda path, **kw: looked.append(str(path)) or lstat(path, **kw))
    assert paths(list_files([place(folder, "repo")], data)) == ["a.md"]
    assert names[2] not in looked


def test_a_link_to_an_ignored_file_does_not_offer_it(tmp_path, data):
    folder = repo(tmp_path / "app", ".gitignore")
    write(folder, ".gitignore", text="diary.md\n")
    write(folder, "diary.md")
    link(folder / "open.md", folder / "diary.md")
    git(folder, "add", "open.md")
    assert list_files([place(folder, "repo")], data).files == []
    assert paths(list_files([place(folder)], data)) == []


def test_a_place_that_became_a_link_is_not_read(tmp_path, data):
    write(tmp_path / "private", "diary.md")
    link(tmp_path / "notes", tmp_path / "private")
    listing = list_files([place(tmp_path / "notes")], data)
    assert listing.files == []
    assert listing.problems == [{"place_id": "p1", "why": "now leads to another folder"}]


@pytest.mark.parametrize("kind", ["folder", "repo"])
@pytest.mark.parametrize("name", [
    ".env", ".env.local", ".ENV.txt", "server.key", "server.PEM", "a.pfx", "a.p12", "a.kdbx", "id_rsa", "id_rsa.txt",
    "ID_ED25519.md", "my-Key-1.txt", "hf_token.txt", "client_SECRET.yaml", "Credentials.toml", "secrets/db.yaml"])
def test_names_that_may_hold_keys_are_never_read_nor_named(tmp_path, data, name, kind):
    folder = tmp_path / "app"
    write(folder, "a.md", name)
    if kind == "repo":
        repo(folder, "a.md", name)
    listing = list_files([place(folder, kind, data_files=True)], data)
    assert paths(listing) == ["a.md"]
    assert listing.skipped == [{"place_id": "p1", "path": "", "why": KEYS, "count": 1}]
    assert name.lower() not in repr(listing).lower()


def test_names_that_may_hold_keys_are_counted_in_one_entry(tmp_path, data):
    folder = tmp_path / "notes"
    write(folder, ".env", "sub/server.key", "sub/token.txt", "keyboard.md")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["keyboard.md"]
    assert listing.skipped == [{"place_id": "p1", "path": "", "why": KEYS, "count": 3}]


@pytest.mark.parametrize("kind", ["folder", "repo"])
def test_the_apps_own_data_is_never_offered(tmp_path, kind):
    folder = repo(tmp_path / "app", "a.md", "data/chat.md")
    if kind == "folder":
        folder = tmp_path / "notes"
        write(folder, "a.md", "data/chat.md")
    assert paths(list_files([place(folder, kind)], folder / "data")) == ["a.md"]


@pytest.mark.parametrize("kind", ["folder", "repo"])
def test_the_apps_own_data_is_known_under_a_second_name(tmp_path, monkeypatch, kind):
    """As \\\\localhost\\C$\\... is for C:\\..., which no comparison of text can tell."""
    folder = tmp_path / "notes"
    write(folder, "a.md", "data/chat.md", "data/deep/er/chat.md")
    if kind == "repo":
        repo(folder, "a.md", "data/chat.md", "data/deep/er/chat.md")
    second_name, samefile = tmp_path / "second-name", os.path.samefile
    monkeypatch.setattr(chat_places.os.path, "samefile", lambda one, other: samefile(
        *(folder / "data" if Path(path) == second_name else path for path in (one, other))))
    assert paths(list_files([place(folder, kind)], second_name)) == ["a.md"]


def test_a_key_name_is_seen_behind_a_windows_separator():
    """Git for Windows makes no such entry, but a made-up index can hold it."""
    assert chat_places._may_hold_key(PureWindowsPath("sub\\id_rsa.txt"))
    assert not chat_places._may_hold_key(PureWindowsPath("sub\\notes.txt"))


def test_too_large_files_are_named(tmp_path, data, monkeypatch):
    monkeypatch.setattr(chat_places, "MAX_TEXT", 10)
    monkeypatch.setattr(chat_places, "MAX_PDF", 20)
    folder = tmp_path / "notes"
    write(folder, "ok.md", "ok.pdf", text="x" * 10)
    write(folder, "big.md", text="x" * 11)
    write(folder, "big.pdf", text="x" * 21)
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["ok.md", "ok.pdf"]
    assert listing.skipped == [{"place_id": "p1", "path": "big.md", "why": "is larger than 1 MB"},
                               {"place_id": "p1", "path": "big.pdf", "why": "is larger than 50 MB"}]


def test_no_more_files_than_a_project_may_have(tmp_path, data, monkeypatch):
    assert chat_places.MAX_FILES == 5000
    monkeypatch.setattr(chat_places, "MAX_FILES", 2)
    folder = tmp_path / "notes"
    write(folder, "a.md", "b.md", "c.md", "d.md")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["a.md", "b.md"]
    assert listing.skipped == [{"place_id": "p1", "path": "", "why": "more than 2 files"}]
    (folder / "c.md").unlink()
    (folder / "d.md").unlink()
    assert list_files([place(folder)], data).skipped == []


@pytest.mark.parametrize("attributes, away", [(0x1000, True), (0x400000, True), (0x20, False)])
def test_what_windows_says_of_a_file_in_the_cloud(attributes, away):
    assert chat_places._only_in_the_cloud(SimpleNamespace(st_file_attributes=attributes)) is away


def test_a_file_only_in_the_cloud_is_skipped(tmp_path, data, monkeypatch):
    folder = tmp_path / "notes"
    write(folder, "a.md")
    monkeypatch.setattr(chat_places, "_only_in_the_cloud", lambda info: True)
    listing = list_files([place(folder)], data)
    assert listing.files == []
    assert listing.skipped == [{"place_id": "p1", "path": "a.md", "why": "is not on this PC"}]


def test_a_name_that_is_not_text_is_skipped(tmp_path, data):
    folder = tmp_path / "notes"
    folder.mkdir()
    try:
        with open(os.fsencode(folder) + b"/bad\xff.md", "w"):
            pass
    except (OSError, UnicodeError):
        pytest.skip("this disk takes no such name")
    listing = list_files([place(folder)], data)
    assert listing.files == []
    assert listing.skipped == [{"place_id": "p1", "path": "bad?.md", "why": "has a name that cannot be read"}]


@pytest.mark.parametrize("kind", ["folder", "repo"])
def test_a_tracked_name_that_is_not_text_spoils_no_place(tmp_path, data, monkeypatch, kind):
    folder, healthy = repo(tmp_path / "app", "a.md"), repo(tmp_path / "other", "b.md")
    try:
        with open(os.fsencode(folder) + b"/caf\xe9.md", "w"):
            pass
    except (OSError, UnicodeError):
        pytest.skip("this disk takes no such name")
    git(folder, "add", ".")
    monkeypatch.setattr(chat_places.os, "fsdecode",         # as on Windows
                        lambda name: name if isinstance(name, str) else name.decode("utf-8", "surrogatepass"))
    listing = list_files([place(folder, kind, "1"), place(healthy, kind, "2")], data)
    assert paths(listing) == ["a.md", "b.md"] and listing.problems == []
    assert listing.skipped == [{"place_id": "1", "path": "caf?.md", "why": "has a name that cannot be read"}]


def test_a_name_the_system_refuses_is_no_error(tmp_path, data, monkeypatch):
    folder = repo(tmp_path / "app", "a.md")
    monkeypatch.setattr(chat_places, "_is_top", lambda folder: True)
    names = b"a.md\0bad\xed\xa0\x80.md\0" + b"x" * 300 + b".md\0"        # half a sign, and a name that is too long
    monkeypatch.setattr(chat_places, "_git", lambda *args, **kwargs: names)
    monkeypatch.setattr(chat_places.os, "lstat", refuse_bad_names(os.lstat))
    listing = list_files([place(folder, "repo")], data)
    assert paths(listing) == ["a.md"]
    assert listing.skipped[0]["why"] == "has a name that cannot be read"


def refuse_bad_names(lstat):
    def look(path, **kwargs):
        str(path).encode("utf-8")       # raises UnicodeEncodeError, a ValueError
        return lstat(path, **kwargs)
    return look


# -- git starts nothing ----------------------------------------------------------

@pytest.mark.parametrize("kind, nested", [("repo", False), ("folder", False), ("folder", True)])
def test_a_repos_fsmonitor_setting_starts_nothing(tmp_path, data, kind, nested):
    folder = tmp_path / "work"
    tree = repo(folder / "app" if nested else folder, "a.md")
    marker = tmp_path / "started"
    git(tree, "config", "core.fsmonitor", starts(tmp_path / "monitor", marker))
    assert len(list_files([place(folder, kind)], data).files) == 1
    assert check_place(kind, str(folder), data) == folder
    assert not marker.exists()
    git(tree, "status")
    if not marker.exists():
        pytest.skip("the git here never starts this program, so its absence shows nothing")


LACKS_PARTS = [{"place_id": "p1", "why": "lacks parts that git would have to download first"}]


@pytest.mark.parametrize("silent", [False, True])
@pytest.mark.parametrize("rules, inside", [(".gitignore", ""), (".gitignore", "docs/deep"), ("docs/.gitignore", ""),
                                           ("docs/.gitignore", "docs/deep")])
def test_a_repo_that_lacks_its_ignore_rules_is_not_read_and_fetches_nothing(tmp_path, data, home, monkeypatch, rules,
                                                                            inside, silent):
    """A partial clone gets missing files when git needs them, by a program that its settings can name."""
    folder = partial_clone(tmp_path, home, "a.md", "docs/deep/b.md", rules)
    lose(folder, rules)
    write(folder, "docs/deep/new.md")       # git reads the ignore rules only for a file it does not track
    if silent:
        say_nothing(monkeypatch)
    before = objects(folder)
    listing = list_files([place(folder / inside)], data)
    assert objects(folder) == before
    assert listing.files == []
    assert listing.problems == LACKS_PARTS
    git(folder, "ls-files", "-co", "--exclude-standard")
    assert objects(folder) != before, "git no longer fetches here, so the test shows nothing"


def test_a_real_partial_clone_that_lacks_its_ignore_rules_says_so(tmp_path, data):
    """Some versions of git then fail as they do where there is no repo at all."""
    origin = repo(tmp_path / "origin", "keep/a.md", "docs/b.md")
    write(origin, "docs/.gitignore", text="private.md\n")
    git(origin, "add", ".")
    git(origin, "commit", "-q", "-m", "second")
    git(origin, "config", "uploadpack.allowFilter", "true")
    folder = tmp_path / "app"
    git(tmp_path, "clone", "-q", "--filter=blob:none", "--sparse", origin.as_uri(), str(folder))
    git(folder, "sparse-checkout", "set", "keep")
    assert paths(list_files([place(folder)], data)) == ["keep/a.md"]
    write(folder, "docs/new.md")
    before = objects(folder)
    listing = list_files([place(folder)], data)
    assert listing.files == [] and listing.problems == LACKS_PARTS
    assert objects(folder) == before


def test_lost_ignore_rules_count_in_a_working_tree_that_starts_further_up(tmp_path, data, home):
    """A setting can put the top of the working tree above the folder that holds .git."""
    folder = partial_clone(tmp_path, home, "a.md", "docs/b.md", ".gitignore")
    lose(folder, ".gitignore")
    (folder / ".git").rename(folder / "docs" / ".git")
    git(folder / "docs", "config", "core.worktree", str(folder))
    write(folder, "docs/new.md")
    listing = list_files([place(folder / "docs")], data)
    assert listing.files == [] and listing.problems == LACKS_PARTS


def test_a_made_up_ignore_file_above_the_repo_is_not_looked_at(tmp_path, data, monkeypatch):
    """Also where a second repo lies around the first."""
    folder = repo(repo(tmp_path / "outer", "o.md") / "app", "a.md", "xx/.gitignore")
    git(folder, "update-index", "--skip-worktree", "xx/.gitignore")
    write(folder, "new.md")
    index = folder / ".git" / "index"
    made_up = index.read_bytes()[:-20].replace(b"xx/.gitignore", b"../.gitignore")
    index.write_bytes(made_up + hashlib.sha1(made_up).digest())
    looked, lstat = [], os.lstat
    monkeypatch.setattr(chat_places.os, "lstat", lambda path, **kw: looked.append(str(path)) or lstat(path, **kw))
    listing = list_files([place(folder)], data)
    assert listing.problems == [] and paths(listing) == ["a.md", "new.md"]
    assert not [path for path in looked if ".." in path]


def test_a_new_repo_in_a_repo_that_lacks_its_ignore_rules_is_not_read(tmp_path, data, home):
    """The lost rules may leave out the whole inner repo."""
    folder = partial_clone(tmp_path, home, "a.md", "work/b.md", "work/.gitignore")
    lose(folder, "work/.gitignore")
    repo(folder / "work" / "inner", "c.md")
    listing = list_files([place(folder)], data)
    assert listing.files == [] and listing.problems == LACKS_PARTS


def test_lost_ignore_rules_that_git_marks_twice_are_seen(tmp_path, data, home):
    """Git writes the mark for skip-worktree as a small letter when the file also counts as unchanged."""
    folder = partial_clone(tmp_path, home, "a.md", ".gitignore")
    git(folder, "update-index", "--assume-unchanged", ".gitignore")
    lose(folder, ".gitignore")
    write(folder, "new.md")
    listing = list_files([place(folder)], data)
    assert listing.files == [] and listing.problems == LACKS_PARTS


@pytest.mark.parametrize("inside", ["", "docs"])
def test_lost_ignore_rules_that_git_does_not_need_are_no_problem(tmp_path, data, home, inside):
    """As in a partial clone with a sparse checkout: most of its folders are neither on disk nor downloaded."""
    folder = partial_clone(tmp_path, home, "docs/a.md", "gone/.gitignore", "tracked/.gitignore", "tracked/b.md")
    lose(folder, "gone/.gitignore")
    (folder / "gone").rmdir()
    lose(folder, "tracked/.gitignore")
    write(folder, "docs/new.md")
    listing = list_files([place(folder / inside)], data)
    assert paths(listing) == (["a.md", "new.md"] if inside else ["docs/a.md", "docs/new.md", "tracked/b.md"])
    assert listing.problems == []


def test_ignore_rules_on_disk_count_though_git_lacks_its_copy(tmp_path, data, home):
    folder = partial_clone(tmp_path, home, "a.md", ".gitignore")
    lose(folder, ".gitignore")
    write(folder, ".gitignore", text="private.md\n")
    write(folder, "new.md", "private.md")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["a.md", "new.md"] and listing.problems == []


def test_ignore_rules_the_person_deleted_are_no_problem(tmp_path, data, home):
    """Git then goes by no rules, and does not look for its own copy."""
    folder = partial_clone(tmp_path, home, "a.md", ".gitignore")
    lose(folder, ".gitignore", skip=False)
    write(folder, "new.md")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["a.md", "new.md"] and listing.problems == []


@pytest.mark.parametrize("inside", ["", "docs"])
def test_ignore_rules_left_out_of_a_sparse_checkout_still_count(tmp_path, data, inside):
    folder = repo(tmp_path / "app", "docs/a.md")
    write(folder, ".gitignore", text="private.md\n")
    git(folder, "add", ".gitignore")
    git(folder, "update-index", "--skip-worktree", ".gitignore")
    (folder / ".gitignore").unlink()
    write(folder, "docs/new.md", "docs/private.md")
    listing = list_files([place(folder / inside)], data)
    assert [Path(path).name for path in paths(listing)] == ["a.md", "new.md"] and listing.problems == []


def test_git_is_asked_no_more_while_the_ignore_rules_are_on_disk(tmp_path, data, monkeypatch):
    folder = repo(tmp_path / "app", "a.md", ".gitignore", "docs/.gitignore")
    git(folder, "update-index", "--skip-worktree", "docs/.gitignore")
    write(folder, "docs/new.md")
    runs, run = [], subprocess.run
    monkeypatch.setattr(chat_places.subprocess, "run",
                        lambda command, **kwargs: runs.append(command[8]) or run(command, **kwargs))
    assert paths(list_files([place(folder)], data)) == ["a.md", "docs/new.md"]
    assert runs == ["ls-files", "ls-files"]


def partial_clone(tmp_path, home, *tracked):
    """A repo that git may fetch missing files for, from a copy beside it."""
    folder = repo(tmp_path / "app")
    for name in tracked:
        write(folder, name, text=f"# {name}\n")         # each its own object, so that one can be lost alone
    git(folder, "add", "-f", "--", *tracked)
    git(folder, "commit", "-q", "-m", "second")
    origin = tmp_path / "origin"
    write(home, ".gitconfig", text='[protocol "file"]\n    allow = always\n')
    git(tmp_path, "clone", "-q", "--bare", "--no-hardlinks", str(folder), str(origin))
    for name, value in {"core.repositoryFormatVersion": "1", "extensions.partialClone": "origin",
                        "remote.origin.url": str(origin), "remote.origin.promisor": "true",
                        "protocol.file.allow": "always"}.items():
        git(folder, "config", name, value)
    return folder


def lose(folder, name, skip=True):
    """Takes a tracked file off the disk and out of git's objects. With skip, git knows that it is not on disk."""
    blob = subprocess.run(["git", "-C", str(folder), "rev-parse", f":{name}"], check=True, capture_output=True,
                          text=True).stdout.strip()
    if skip:
        git(folder, "update-index", "--skip-worktree", name)
    (folder / name).unlink()
    lost = folder / ".git" / "objects" / blob[:2] / blob[2:]
    lost.chmod(0o600)
    lost.unlink()


def say_nothing(monkeypatch):
    """Newer versions of git (seen with 2.55) do not say that they went on without an ignore file."""
    run = subprocess.run

    def silent(*args, **kwargs):
        done = run(*args, **kwargs)
        done.stderr = b""
        return done
    monkeypatch.setattr(chat_places, "subprocess", SimpleNamespace(**{**vars(subprocess), "run": silent}))


def objects(folder):
    return {path for path in (folder / ".git" / "objects").rglob("*") if path.is_file()}


@pytest.mark.parametrize("found", ["{tmp}/git.exe", "./git.exe"])
def test_a_git_in_the_current_folder_is_refused_on_windows(tmp_path, data, monkeypatch, found):
    """Windows looks there first, so a file named git.exe in a downloaded folder would be run."""
    folder = repo(tmp_path / "app", "a.md")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(chat_places, "WINDOWS", True)
    monkeypatch.setattr(chat_places.shutil, "which", lambda name: found.replace("{tmp}", str(tmp_path)))
    runs = []
    monkeypatch.setattr(chat_places.subprocess, "run", lambda *args, **kwargs: runs.append(args))
    with pytest.raises(PlaceRefused, match="^no_git$"):
        check_place("repo", str(folder), data)
    assert runs == []


def test_how_git_is_run(tmp_path, data, monkeypatch):
    """Holds also where the git at hand starts nothing by itself."""
    folder = repo(tmp_path / "app", "a.md")
    repo(folder / "inner", "b.md")
    runs, run = [], subprocess.run
    monkeypatch.setattr(chat_places.subprocess, "run",
                        lambda command, **kwargs: runs.append((command, kwargs)) or run(command, **kwargs))
    monkeypatch.setenv("GIT_SSH_COMMAND", "something")
    check_place("repo", str(folder), data)
    (folder / "empty").mkdir()
    list_files([place(folder, "repo", "1"), place(folder, "folder", "2"), place(folder / "empty")], data)
    assert {"rev-parse", "check-ignore", "ls-files"} == {command[command.index(f"core.hooksPath={os.devnull}") + 1]
                                         for command, _ in runs}
    assert any(command[2] == str(folder / "inner") for command, _ in runs)
    for command, kwargs in runs:
        assert command[4:8] == ["-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}"]
        assert not kwargs.get("shell") and kwargs["timeout"] == 20
        assert {name: value for name, value in kwargs["env"].items() if name.startswith("GIT_")} == {
            "GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0"}


def test_git_settings_in_the_environment_change_nothing(tmp_path, data, monkeypatch):
    folder, other = repo(tmp_path / "app", "a.md"), repo(tmp_path / "other", "b.md")
    marker, trace = tmp_path / "started", tmp_path / "trace"
    for name, value in {"GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(other),
                        "GIT_INDEX_FILE": str(other / ".git" / "index"), "GIT_TRACE": str(trace),
                        "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor",
                        "GIT_CONFIG_VALUE_0": starts(tmp_path / "monitor", marker)}.items():
        monkeypatch.setenv(name, value)
    assert check_place("repo", str(folder), data) == folder
    assert paths(list_files([place(folder, "repo")], data)) == ["a.md"]
    assert not marker.exists() and not trace.exists()


# -- places that cannot be read --------------------------------------------------

def test_a_place_that_is_gone_is_a_problem_not_an_error(tmp_path, data):
    folder = tmp_path / "notes"
    write(folder, "a.md")
    listing = list_files([place(tmp_path / "gone", "repo", "1"), place(tmp_path / "off", "folder", "2"),
                          place(folder, place_id="3")], data)
    assert listing.problems == [{"place_id": "1", "why": "was not found"}, {"place_id": "2", "why": "was not found"}]
    assert paths(listing) == ["a.md"]


def test_a_repo_that_is_no_longer_one_is_a_problem(tmp_path, data):
    folder = tmp_path / "app"
    write(folder, "a.md")
    listing = list_files([place(folder, "repo")], data)
    assert listing.files == []
    assert listing.problems == [{"place_id": "p1", "why": "is not a repo that git can read"}]


def test_a_damaged_repo_in_a_folder_is_left_out_and_said(tmp_path, data):
    folder = tmp_path / "work"
    write(folder, "a.md", "broken/diary.md", "broken/.git/HEAD")
    listing = list_files([place(folder)], data)
    assert paths(listing) == ["a.md"]
    assert listing.problems == [{"place_id": "p1", "why": "is not a repo that git can read"}]


def broken_git(monkeypatch, problem):
    def run(command, **kwargs):
        if problem == "slow":
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        return subprocess.CompletedProcess(command, 128, b"", b"fatal: detected dubious ownership in repository")
    if problem == "no_git":
        monkeypatch.setattr(chat_places.shutil, "which", lambda name: None)
    else:
        monkeypatch.setattr(chat_places.subprocess, "run", run)


@pytest.mark.parametrize("problem, why", [
    ("no_git", "needs git, which was not found on this PC"),
    ("owner", "belongs to another user of this PC, so git does not open it"),
    ("slow", "took git too long to read")])
def test_git_that_does_not_help_is_a_problem_not_an_error(tmp_path, data, monkeypatch, problem, why):
    folder, notes = repo(tmp_path / "app", "a.md"), tmp_path / "notes"
    write(notes, "b.md")
    broken_git(monkeypatch, problem)
    listing = list_files([place(folder, "repo", "1"), place(folder, "folder", "2"), place(notes, place_id="3")], data)
    assert listing.problems == [{"place_id": "1", "why": why}, {"place_id": "2", "why": why}]
    assert paths(listing) == ["b.md"]
    with pytest.raises(PlaceRefused) as refused:
        check_place("repo", str(folder), data)
    assert refused.value.code == problem


# -- choosing a place ------------------------------------------------------------

@pytest.mark.parametrize("kind, path, code", [
    ("folder", "", "not_absolute"),
    ("folder", "notes", "not_absolute"),
    ("folder", "{tmp}/bad\0name", "not_found"),
    ("folder", "{tmp}/gone", "not_found"),
    ("folder", "{tmp}/file.md", "not_found"),
    ("folder", "{root}", "drive"),
    ("folder", "{tmp}/home", "home"),
    ("folder", "{tmp}", "home"),
    ("folder", "{tmp}/app-data", "app_data"),
    ("folder", "{tmp}/app-data/projects", "app_data"),
    ("repo", "{tmp}/notes", "not_repo"),
    ("repo", "{tmp}/app/src", "not_repo"),
    ("repo", "{tmp}/app/.git", "not_repo")])
def test_refused_places(tmp_path, data, kind, path, code):
    write(tmp_path, "file.md", "notes/a.md", "app-data/projects/x.db")
    repo(tmp_path / "app", "src/a.py")
    path = path.replace("{tmp}", str(tmp_path)).replace("{root}", tmp_path.anchor)
    with pytest.raises(PlaceRefused) as refused:
        check_place(kind, path, data)
    assert refused.value.code == str(refused.value) == code
    assert refused.value.message.endswith(".") and str(tmp_path) not in refused.value.message


@pytest.mark.parametrize("path", [
    "\\\\server\\share", "//server/share/notes", "/\\server\\share", ' "\\\\server\\share" ',
    "\\\\?\\UNC\\server\\share",
    "//?/UNC/server/share", "\\\\?\\C:\\Users", "\\\\.\\C:\\Users", "\\\\.\\pipe\\x", "\\\\localhost\\C$\\Users"])
def test_network_folders_are_refused_by_their_text(data, monkeypatch, path):
    """Even to look at one would sign this PC in at the server it names."""
    monkeypatch.setattr(Path, "resolve", lambda *args, **how: pytest.fail("touched it"))
    monkeypatch.setattr(os.path, "isdir", lambda *args: pytest.fail("touched it"))
    for kind in ("folder", "repo"):
        with pytest.raises(PlaceRefused) as refused:
            check_place(kind, path, data)
        assert refused.value.code == "network"
        assert refused.value.message == "Network folders are not supported. Choose a folder on this PC."


def test_a_link_to_a_refused_folder_is_refused(tmp_path, data, home):
    link(tmp_path / "short", home)
    with pytest.raises(PlaceRefused, match="^home$"):
        check_place("folder", str(tmp_path / "short"), data)


def test_a_quoted_path_from_windows_works(tmp_path, data):
    folder = tmp_path / "my notes"
    folder.mkdir()
    assert check_place("folder", f'  "{folder}" ', data) == folder
    assert check_place("folder", str(folder) + os.sep, data) == folder
    assert check_place("repo", f'"{repo(tmp_path / "app")}"', data) == Path(tmp_path / "app")
