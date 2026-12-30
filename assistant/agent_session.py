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
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .opencode_cfg import render_opencode
from .profiles import Profile
from .research import is_secret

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
# Inherited OPENCODE_* settings can add to or override the session's config, so all are dropped but
# the one that says where Git Bash is on Windows.
KEPT_ENV = ("OPENCODE_GIT_BASH_PATH",)
# What OpenCode 1.19.6 reads from its global folders that changes what an agent may do. The plural
# keys are those of its newer config format. `config` is its old TOML file, which it still merges.
GLOBAL_FILES = ("config.json", "opencode.json", "opencode.jsonc")
GLOBAL_KEYS = ("permission", "permissions", "agent", "agents", "mode", "plugin", "plugins", "mcp", "tools")
GLOBAL_DIRS = ("agent", "agents", "mode", "modes", "plugin", "plugins", "tool", "tools")
# A string, or a comment, or a comma that only closes a list: strings are matched so they stay as they are.
JSONC_COMMENT = re.compile(r'("(?:\\.|[^"\\])*")|//[^\r\n]*|/\*.*?\*/', re.DOTALL)
JSONC_COMMA = re.compile(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])')


class SessionError(RuntimeError):
    """A coding session that cannot be started, in words for the user."""


@dataclass
class Session:
    repo: Path
    branch: str
    config_path: Path
    key_names: tuple[str, ...] = ()     # variables session_env drops beside the known keys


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


def _managed_folder() -> Path:
    """Where OpenCode reads a config set by the PC's administrator."""
    if sys.platform == "win32":
        return Path(os.environ.get("ProgramData") or "C:/ProgramData") / "opencode"
    if sys.platform == "darwin":
        return Path("/Library/Application Support/opencode")
    return Path("/etc/opencode")


def _global_folders() -> list[Path]:
    """The folders outside a repo whose OpenCode config is merged into every session."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg and not Path(xdg).is_absolute():
        raise SessionError(f"XDG_CONFIG_HOME is {xdg!r}, which OpenCode would read from inside the repo; "
                           "unset it or give a full path")
    config_home = Path(xdg) if xdg else Path.home() / ".config"
    return [config_home / "opencode", Path.home() / ".opencode", _managed_folder()]


def _read_jsonc(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    text = JSONC_COMMENT.sub(lambda found: found[1] or " ", text)
    text = JSONC_COMMA.sub(lambda found: found[1] or "", text)
    data = json.loads(text) if text.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("it is not a JSON object")
    return data


def _check_global_config() -> None:
    """Refuse while a global OpenCode config could loosen the session's permissions. Keys it shares
    with ours keep its order and new ones come after ours, and the last matching bash pattern wins."""
    for folder in _global_folders():
        old = folder / "config"
        if old.is_file():
            raise SessionError(f"OpenCode would merge the old config file {old} into the session; move it "
                               "away, then start again")
        for name in GLOBAL_FILES:
            path = folder / name
            if not os.path.lexists(path):
                continue
            try:
                keys = [key for key in GLOBAL_KEYS if key in _read_jsonc(path)]
            except (OSError, ValueError, RecursionError) as exc:
                raise SessionError(f"the global OpenCode config {path} could not be read ({exc}), so what it "
                                   "allows is unknown; fix it or move it away, then start again") from None
            if keys:
                raise SessionError(f"the global OpenCode config {path} sets {', '.join(keys)}, which could "
                                   "change what the agent may do; move it away or remove those keys, "
                                   "then start again")
        for name in GLOBAL_DIRS:
            path = folder / name
            try:
                filled = path.is_dir() and any(path.iterdir())
            except OSError:
                filled = True               # cannot tell, so treat it as holding something
            if filled:
                raise SessionError(f"the global OpenCode folder {path} adds to what the agent may do; "
                                   "move it away, then start again")


def _sessions_folder(repo: Path, runs_dir: Path) -> Path:
    """Where this session's config folder goes: under the runs folder, or under the home folder when
    the runs folder is inside the repo (a session on this project itself). Never inside the repo."""
    folder = (Path(runs_dir).resolve() / "sessions").resolve()
    if not folder.is_relative_to(repo):
        return folder
    fallback = (Path.home() / ".local-ai-assistant" / "sessions").resolve()
    if fallback.is_relative_to(repo):
        raise SessionError(f"both the runs folder and {fallback} are inside {repo}; the session config must "
                           "be outside the repo (set runs_dir in assistant.toml to another folder)")
    print(f"note: the runs folder is inside {repo}, so the session config goes under {fallback}")
    return fallback


def _hook_path(repo: Path) -> Path:
    """Where git looks for pre-commit here (worktrees and core.hooksPath included), if we may write it."""
    hook = repo / _git_out(repo, "rev-parse", "--git-path", "hooks/pre-commit")
    git_dir = (repo / _git_out(repo, "rev-parse", "--git-common-dir")).resolve()
    real = hook.parent.resolve() / hook.name
    configured = _run_git(repo, "config", "--path", "core.hooksPath").stdout.strip()
    # The nearest part of the path that exists: below a file or a device no folder can be made.
    existing = next((folder for folder in real.parents if folder.exists()), None)
    if configured.lower() in ("/dev/null", "nul") or existing is None or not existing.is_dir():
        raise SessionError(f"git's hooks folder {configured or real.parent} is not a folder, so the commit "
                           "guard cannot be installed; check core.hooksPath")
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


def start_session(repo: Path, profile: Profile, task: str, runs_dir: Path, main: str = "main", *,
                  context: int | None = None, key_names: Iterable[str] = ()) -> Session:
    """Make branch agent/<profile>/<task> from `main`, install the commit guard, write the config.
    `key_names`: variables that hold keys under names of their own, which OpenCode must not see."""
    repo, branch = _task_branch(repo, profile, task)
    if _has_ref(repo, f"refs/heads/{branch}"):
        raise SessionError(f"branch {branch} already exists; pick another task name, or go on with that "
                           f"branch: git switch {branch}, then add --continue to this command")
    # --untracked-files: a repo's own settings must not hide new files from this check.
    if _git_out(repo, "status", "--porcelain", "--untracked-files=normal"):
        raise SessionError(f"{repo} has uncommitted changes; commit or stash them first")
    hook = _hook_path(repo)
    _check_global_config()
    # With refs/heads/ in front, a name starting with '-' or holding '~' or '^' cannot pass as a branch.
    if main.startswith("-") or _run_git(repo, "check-ref-format", f"refs/heads/{main}").returncode:
        raise SessionError(f"{main!r} is not a branch name")
    sessions = _sessions_folder(repo, runs_dir)
    start = _start_point(repo, main)

    switched = _run_git(repo, "switch", "--no-track", "-c", branch, start)
    if switched.returncode:
        made = f" The branch {branch} was made; nothing was deleted." if _has_ref(repo, f"refs/heads/{branch}") else ""
        raise SessionError(f"git switch failed: {switched.stderr.strip()}{made}")
    try:
        config_path = _set_up(repo, profile, task, hook, sessions, context)
    except OSError as exc:
        raise SessionError(f"the branch {branch} was made and is checked out, but the session could not be "
                           f"set up: {exc}. Nothing was deleted.") from None
    return Session(repo, branch, config_path, tuple(key_names))


def continue_session(repo: Path, profile: Profile, task: str, runs_dir: Path, *,
                     context: int | None = None, key_names: Iterable[str] = ()) -> Session:
    """Another session on a task's branch, which must be checked out already. Unfinished work may be
    there; git is only read. The config is written again, so the profile's rules hold as they are now."""
    repo, branch = _task_branch(repo, profile, task)
    if not _has_ref(repo, f"refs/heads/{branch}"):
        raise SessionError(f"there is no branch {branch} in {repo}; start the task without --continue")
    if _run_git(repo, "symbolic-ref", "--quiet", "HEAD").stdout.strip() != f"refs/heads/{branch}":
        raise SessionError(f"{branch} is not checked out in {repo}; run git switch {branch} there, "
                           "then start again")
    hook = _hook_path(repo)
    _check_global_config()
    sessions = _sessions_folder(repo, runs_dir)
    try:
        config_path = _set_up(repo, profile, task, hook, sessions, context)
    except OSError as exc:
        raise SessionError(f"the session could not be set up: {exc}. The branch {branch} was not "
                           "changed.") from None
    return Session(repo, branch, config_path, tuple(key_names))


def _task_branch(repo: Path, profile: Profile, task: str) -> tuple[Path, str]:
    """The repo's top folder and the branch for `task`, which need not exist yet."""
    repo = _work_tree(Path(repo).resolve())
    if _run_git(repo, "rev-parse", "--verify", "--quiet", "HEAD").returncode:
        raise SessionError(f"{repo} has no commits yet; make a first commit, then start again")
    if not TASK_RE.fullmatch(task):
        raise SessionError(f"task {task!r} must be 2 to 41 of a-z, 0-9 and '-', starting with a letter or digit")
    return repo, f"agent/{profile.name}/{task}"


def _set_up(repo: Path, profile: Profile, task: str, hook: Path, sessions: Path, context: int | None) -> Path:
    """Install the commit guard and write this session's config; the config's path."""
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_bytes(HOOK.encode("utf-8"))     # bytes: sh needs LF line ends, on Windows too
    hook.chmod(0o755)
    # Looked for with the branch checked out: its copy is the one that counts.
    notes = [repo / "AGENTS.md"] if (repo / "AGENTS.md").is_file() else []
    config = render_opencode(profile, [profile.prompt, *profile.rules, *notes], context=context)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    config_path = sessions / f"{stamp}-{profile.name}-{task}" / "opencode.json"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return config_path


def session_env(session: Session) -> dict[str, str]:
    """The environment OpenCode runs in. A repo's own opencode.json is merged last and could allow
    `git push*` or turn sharing on, so project config is off and our config is also passed inline.
    XDG_CONFIG_HOME stays the user's: git reads its hooks path and ignore rules from there, so the
    global OpenCode config is checked at the start instead. No key goes in: the model is local, and the
    agent's shell commands could read it."""
    env = {name: value for name, value in os.environ.items()
           if name.upper() in KEPT_ENV
           or not (name.upper().startswith("OPENCODE_") or is_secret(name, session.key_names))}
    env.update({
        # OpenCode works in an inherited PWD (Git Bash, Linux), whatever folder it is started in.
        "PWD": str(session.repo),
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
    command = find_opencode()
    try:
        return subprocess.run([command], cwd=session.repo, env=session_env(session)).returncode
    except OSError as exc:
        raise SessionError(f"could not run opencode: {exc}. The branch {session.branch} was already made "
                           "and is checked out; nothing was deleted.") from None
