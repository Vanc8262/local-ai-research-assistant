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


def git(repo: Path, *args: str) -> str:
    """Runs git on the repo so that its settings cannot start a program."""
    env = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}", *args],
        env=env, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=GIT_S)
    if done.returncode:
        raise SystemExit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout.strip()


async def check(questions: list[dict], checkout: Path, data: Path) -> str:
    """Prints a line for each question and returns the id of the project that was searched."""
    store = Store(data / "chat.db")
    try:
        project = store.create_project("Search check", "", "", [
            {"kind": "repo", "name": checkout.name, "path": str(checkout), "data_files": False}])
        projects = Projects(store, data)
        try:
            right = answerable = 0
            for question in questions:
                sources, searched = await projects.search(
                    project["id"], [question["ask"]], {"use": "all"}, lambda done, of: None)
                if searched["problems"]:        # a count of no would then say nothing about the search
                    raise SystemExit(f"The checkout {searched['problems'][0]['why']}.")
                if not question["files"]:
                    print(f"{question['id']}  no answer in the files, {len(sources)} passages came back")
                    continue
                answerable += 1
                rank = next((source["n"] for source in sources if source["path"] in question["files"]), None)
                if rank:
                    right += 1
                    print(f"{question['id']}  yes  {rank}")
                else:
                    sent = ", ".join(dict.fromkeys(source["path"] for source in sources)) or "nothing"
                    print(f"{question['id']}  no  -  sent: {sent}")
            print(f"{right} of {answerable} questions have the right file")
        finally:
            await projects.close()
    finally:
        store.close()
    return project["id"]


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
        if (checkout / ".git").exists():    # not there when git could not add it
            git(repo, "worktree", "remove", "--force", str(checkout))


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
    repo = args.repo.resolve()
    commit = git(repo, "rev-parse", "--verify", "--end-of-options", f"{args.commit or data['commit']}^{{commit}}")
    folder = Path(tempfile.mkdtemp(prefix="project-search-check-")).resolve()    # the app refuses a moved place
    try:
        run(questions, repo, commit, folder)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        if folder.exists():
            print(f"The temporary folder could not be removed: {folder}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")        # a file name the console cannot show must not end the run
    sys.exit(main())
