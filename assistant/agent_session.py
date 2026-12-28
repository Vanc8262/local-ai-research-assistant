"""A coding session: a new branch for one task, a commit guard, and OpenCode with our config.

Every check comes before the first change, so a refusal leaves the repo as it was. The config is
written outside the repo, where the agent's edits cannot reach it by accident.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .opencode_cfg import render_opencode
from .profiles import Profile

TASK_RE = re.compile(r"[a-z0-9][a-z0-9-]{1,40}")
FETCH_TIMEOUT_S = 60
HOOK_MARKER = "# assistant agent-session guard"
HOOK = f"""#!/bin/sh
{HOOK_MARKER}
# Holds agent sessions to their own branches. Your own commits pass.
[ "$ASSISTANT_AGENT_SESSION" = "1" ] || exit 0
ref=$(git symbolic-ref --quiet HEAD) || ref="a detached HEAD"
case "$ref" in
  refs/heads/agent/*) exit 0 ;;
esac
echo "agent sessions may not commit on ${{ref#refs/heads/}}" >&2
exit 1
"""
# These would add to or override the session's config from outside it.
DROPPED_ENV = ("OPENCODE_PERMISSION", "OPENCODE_CONFIG_DIR")


class SessionError(RuntimeError):
    """A coding session that cannot be started, in words for the user."""


@dataclass
class Session:
    repo: Path
    branch: str
    config_path: Path


def _run_git(repo: Path, *args: str, **options) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", **options)
    except FileNotFoundError:
        raise SessionError("git is not installed or not on PATH") from None


def _git_out(repo: Path, *args: str) -> str:
    done = _run_git(repo, *args)
    if done.returncode:
        raise SessionError(f"git {args[0]} failed in {repo}: {done.stderr.strip()}")
    return done.stdout.strip()


def _has_ref(repo: Path, ref: str) -> bool:
    return _run_git(repo, "show-ref", "--verify", "--quiet", ref).returncode == 0


def _work_tree(path: Path) -> Path:
    """The top folder of the work tree holding `path`."""
    if not path.is_dir():
        raise SessionError(f"the folder {path} does not exist")
    inside = _run_git(path, "rev-parse", "--is-inside-work-tree")
    if inside.returncode or inside.stdout.strip() != "true":
        raise SessionError(f"{path} is not a git work tree. {inside.stderr.strip()}".strip())
    return Path(_git_out(path, "rev-parse", "--show-toplevel")).resolve()


def _hook_path(repo: Path) -> Path:
    """Where git looks for pre-commit here (worktrees and core.hooksPath included), if we may write it."""
    hook = repo / _git_out(repo, "rev-parse", "--git-path", "hooks/pre-commit")
    git_dir = (repo / _git_out(repo, "rev-parse", "--git-common-dir")).resolve()
    real = hook.parent.resolve() / hook.name
    if real.is_relative_to(repo) and not real.is_relative_to(git_dir):
        raise SessionError(f"this repo keeps its git hooks in its own files ({real.parent}); "
                           "not writing a hook there")
    if real.is_symlink() or (real.exists() and not (real.is_file() and HOOK_MARKER.encode() in real.read_bytes())):
        raise SessionError("a pre-commit hook already exists; not replacing it")
    return real


def _start_point(repo: Path, main: str) -> str:
    """The commit a new branch starts from: origin's `main` if it can be fetched, else the local one."""
    local, remote = f"refs/heads/{main}", f"refs/remotes/origin/{main}"
    fetched = False
    if "origin" in _git_out(repo, "remote").split():
        try:
            done = _run_git(repo, "fetch", "origin", f"+{local}:{remote}", timeout=FETCH_TIMEOUT_S,
                            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
            fetched = done.returncode == 0
            problem = done.stderr.strip()
        except subprocess.TimeoutExpired:
            problem = f"no answer after {FETCH_TIMEOUT_S} s"
        if not fetched:
            print(f"warning: could not fetch {main} from origin, using the local {main}: {problem}")
    if not fetched:
        if not _has_ref(repo, local):
            raise SessionError(f"there is no branch {main!r} in {repo}; name yours with --main")
        return local
    if _has_ref(repo, local):
        ahead = _git_out(repo, "rev-list", "--count", f"{remote}..{local}")
        if ahead != "0":
            print(f"warning: {main} has {ahead} commit(s) that origin/{main} lacks; "
                  "the new branch will not have them")
    return remote


def start_session(repo: Path, profile: Profile, task: str, runs_dir: Path, main: str = "main") -> Session:
    """Make branch agent/<profile>/<task> from `main`, install the commit guard, write the config."""
    repo = _work_tree(Path(repo).resolve())
    if _run_git(repo, "rev-parse", "--verify", "--quiet", "HEAD").returncode:
        raise SessionError(f"{repo} has no commits yet; make a first commit, then start again")
    # --untracked-files: a repo's own settings must not hide new files from this check.
    if _git_out(repo, "status", "--porcelain", "--untracked-files=normal"):
        raise SessionError(f"{repo} has uncommitted changes; commit or stash them first")
    if not TASK_RE.fullmatch(task):
        raise SessionError(f"task {task!r} must be 2 to 41 of a-z, 0-9 and '-', starting with a letter or digit")
    branch = f"agent/{profile.name}/{task}"
    if _has_ref(repo, f"refs/heads/{branch}"):
        raise SessionError(f"branch {branch} already exists; pick another task name")
    hook = _hook_path(repo)
    # With refs/heads/ in front, a name starting with '-' or holding '~' or '^' cannot pass as a branch.
    if main.startswith("-") or _run_git(repo, "check-ref-format", f"refs/heads/{main}").returncode:
        raise SessionError(f"{main!r} is not a branch name")
    runs_dir = Path(runs_dir).resolve()
    if runs_dir.is_relative_to(repo):
        raise SessionError(f"the runs folder {runs_dir} is inside {repo}; the session config must be outside "
                           "the repo (set runs_dir in assistant.toml to another folder)")
    start = _start_point(repo, main)

    switched = _run_git(repo, "switch", "--no-track", "-c", branch, start)
    if switched.returncode:
        made = f" The branch {branch} was made; nothing was deleted." if _has_ref(repo, f"refs/heads/{branch}") else ""
        raise SessionError(f"git switch failed: {switched.stderr.strip()}{made}")
    try:
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_bytes(HOOK.encode("utf-8"))     # bytes: sh needs LF line ends, on Windows too
        hook.chmod(0o755)
        # Looked for after the switch: the new branch's copy is the one that counts.
        notes = [repo / "AGENTS.md"] if (repo / "AGENTS.md").is_file() else []
        config = render_opencode(profile, [profile.prompt, *profile.rules, *notes])
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        config_path = runs_dir / "sessions" / f"{stamp}-{profile.name}-{task}" / "opencode.json"
        config_path.parent.mkdir(parents=True)
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        raise SessionError(f"the branch {branch} was made and is checked out, but the session could not be "
                           f"set up: {exc}. Nothing was deleted.") from None
    return Session(repo, branch, config_path)


def session_env(session: Session) -> dict[str, str]:
    """The environment OpenCode runs in. A repo's own opencode.json is merged last and could allow
    `git push*` or turn sharing on, so project config is off and our config is also passed inline.
    The user's global config is shut out too: keys it shares with ours keep its order, and the last
    matching bash pattern wins, so even a global `git push*` deny could end up before our `*`."""
    env = {name: value for name, value in os.environ.items() if name.upper() not in DROPPED_ENV}
    env.update({
        "XDG_CONFIG_HOME": (session.config_path.parent / "xdg").as_posix(),    # empty: no global config
        "OPENCODE_CONFIG": session.config_path.as_posix(),
        "OPENCODE_CONFIG_CONTENT": session.config_path.read_text(encoding="utf-8"),
        "OPENCODE_DISABLE_PROJECT_CONFIG": "1",
        "OPENCODE_DISABLE_MODELS_FETCH": "1",
        "OPENCODE_DISABLE_CLAUDE_CODE": "1",          # its skills would eat a small context
        "OPENCODE_DISABLE_LSP_DOWNLOAD": "1",
        "ASSISTANT_AGENT_SESSION": "1",               # switches the commit guard on
    })
    return env


def find_opencode() -> str:
    """The opencode command. npm installs it as opencode.cmd on Windows, so PATH is searched for it."""
    command = shutil.which("opencode")
    if not command:
        raise SessionError("opencode is not installed or not on PATH; install it with: npm i -g opencode-ai")
    return command


def launch_opencode(session: Session) -> int:
    return subprocess.run([find_opencode()], cwd=session.repo, env=session_env(session)).returncode
