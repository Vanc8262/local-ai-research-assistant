"""Measures how often the search of a project has the right file among the passages it would send.

    python scripts/check_project_search.py QUESTIONS.toml --repo PATH [--commit HASH] [--kind practice|test]

It reads a throwaway checkout of one commit, so that nothing added later can be found, and searches it for each
question as the app does. It needs no model. The checkout and the index go in a temporary folder that is removed
at the end. The test questions run only with --kind test.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant.chat.project_index import ProjectIndex  # noqa: E402
from assistant.chat.projects import Projects  # noqa: E402
from assistant.chat.store import Store  # noqa: E402

GIT_S = 300.0


def git(repo: Path, *args: str, apart: bool = False) -> str:
    """Runs git on the repo so that its settings cannot start a program or download anything. With `apart`, Ctrl+C in
    this window does not reach it."""
    env = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
    env |= {"GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1", "LC_ALL": "C"}
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}", *args],
        env=env, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=GIT_S,
        start_new_session=apart, creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) if apart else 0)
    if done.returncode:
        raise SystemExit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def check_names(questions: list[dict], held: set[str]) -> None:
    """A misspelt or unindexed name would count as a failure of the search, so it is told apart here."""
    for question in questions:
        absent = [name for name in question["files"] if name not in held]
        if absent and len(absent) == len(question["files"]):
            raise SystemExit(f"{question['id']}: none of its files is in the index: {', '.join(absent)}")
        if absent:
            print(f"warning: {question['id']}: not in the index: {', '.join(absent)}", file=sys.stderr)


async def check(questions: list[dict], checkout: Path, data: Path) -> str:
    """Prints a line for each question and returns the id of the project that was searched."""
    store = Store(data / "chat.db")
    try:
        project = store.create_project("Search check", "", "", [
            {"kind": "repo", "name": checkout.name, "path": str(checkout), "data_files": False}])
        projects = Projects(store, data)
        try:
            held = {file["path"] for file in await projects.files(project["id"])}
            state = projects.state(project["id"])
            if state["state"] == "problem":     # a count of no would then say nothing about the search
                why = state["problems"][0]["why"] if state["problems"] else "could not be indexed"
                raise SystemExit(f"The checkout {why}.")
            check_names(questions, held)
            right = answerable = 0
            whole = False
            for question in questions:
                sources, searched = await projects.search(
                    project["id"], [question["ask"]], {"use": "all"}, lambda done, of: None)
                if not question["files"]:
                    print(f"{question['id']}  no answer in the files, {len(sources)} passages came back")
                    continue
                answerable += 1
                whole = whole or searched["whole"]
                rank = next((source["n"] for source in sources if source["path"] in question["files"]), None)
                if rank:
                    right += 1
                    print(f"{question['id']}  yes  {rank}")
                else:
                    sent = ", ".join(dict.fromkeys(source["path"] for source in sources)) or "nothing"
                    print(f"{question['id']}  no  -  sent: {sent}")
            note = " (the whole project was sent, so this says nothing about the search)" if whole else ""
            print(f"{right} of {answerable} questions have the right file{note}")
        finally:
            await projects.close()
    finally:
        store.close()
    return project["id"]


def holds(repo: Path, commit: str, file: Path, folder: Path) -> bool:
    """Whether a file of the commit has this content, with either kind of line ending."""
    plain = file.read_bytes().replace(b"\r\n", b"\n")
    hashes = set()
    for content in (file.read_bytes(), plain, plain.replace(b"\n", b"\r\n")):
        copy = folder / "questions"
        copy.write_bytes(content)
        hashes.add(git(repo, "hash-object", "--no-filters", str(copy)))
    return any(line.split()[2] in hashes for line in git(repo, "ls-tree", "-r", commit).splitlines())


def remove(repo: Path, checkout: Path) -> None:
    """Takes the checkout and git's entry for it away, also what a killed `worktree add` left: a locked entry,
    which only a second -f removes. It does not raise, so that an earlier error is the one told."""
    shutil.rmtree(checkout, ignore_errors=True)     # git removes a missing folder's entry, not a half-made one
    try:
        git(repo, "worktree", "remove", "-f", "-f", str(checkout), apart=True)
    except (SystemExit, OSError, subprocess.SubprocessError) as error:
        if "is not a working tree" not in str(error):
            print(f"The checkout's worktree entry could not be removed: {error}", file=sys.stderr)


def run(questions: list[dict], repo: Path, commit: str, folder: Path) -> None:
    """Checks out the commit in the folder, searches it and takes the checkout away again."""
    started = time.monotonic()
    checkout = folder / "checkout" / repo.name      # the app calls a place after its folder, and sends that name
    data = folder / "data"
    data.mkdir()
    try:
        git(repo, "worktree", "add", "--quiet", "--detach", str(checkout), commit)
        project_id = asyncio.run(check(questions, checkout, data))
        index = ProjectIndex(data / "projects" / f"{project_id}.db")
        try:
            files, passages = len(index.files()), len(index.everything(max_chars=sys.maxsize))
        finally:
            index.close()
        print(f"{files} files and {passages} passages in the index, {time.monotonic() - started:.1f} seconds")
    finally:
        remove(repo, checkout)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("questions", type=Path)
    parser.add_argument("--repo", type=Path, metavar="PATH", required=True)
    parser.add_argument("--commit", metavar="HASH", help="instead of the one the questions file names")
    parser.add_argument("--kind", choices=("practice", "test"), default="practice")
    args = parser.parse_args(argv)
    if not args.questions.is_file():
        parser.error(f"no such file: {args.questions}")
    if not args.repo.is_dir():
        parser.error(f"no such folder: {args.repo}")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    data = tomllib.loads(args.questions.read_text(encoding="utf-8"))
    questions = [question for question in data["question"] if question["kind"] == args.kind]
    for question in questions:
        names = question["files"]
        if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
            raise SystemExit(f"{question['id']}: files must be a list of paths")
    repo = args.repo.resolve()
    if git(repo, "rev-parse", "--is-inside-work-tree", "--show-cdup").split() != ["true"]:
        raise SystemExit("--repo must be the top folder of a git repo")
    commit = git(repo, "rev-parse", "--verify", "--end-of-options", f"{args.commit or data['commit']}^{{commit}}")
    folder = Path(tempfile.mkdtemp(prefix="project-search-check-")).resolve()    # the app refuses a moved place
    try:
        if holds(repo, commit, args.questions, folder):
            raise SystemExit("The commit holds the questions file, so a search of it would find them")
        run(questions, repo, commit, folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        if folder.exists():
            print(f"The temporary folder could not be removed: {folder}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")        # a file name the console cannot show must not end the run
    sys.exit(main())
