"""One branch per task: what a session start changes, and everything it refuses to touch."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from assistant import __main__ as cli
from assistant import agent_session
from assistant.agent_session import (HOOK_MARKER, SessionError, launch_opencode, session_env,
                                     start_session)
from assistant.cards import load_cards
from assistant.profiles import load_profiles

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


@pytest.fixture(autouse=True)
def own_git_config(monkeypatch):
    """The user's git settings (a global hooks folder, signing) must not reach the temp repos."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "test@example.invalid")
    monkeypatch.delenv("ASSISTANT_AGENT_SESSION", raising=False)


@pytest.fixture(scope="module")
def coder():
    return load_profiles(ROOT / "agents", load_cards(ROOT / "model_cards"))["coder"]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def commit(repo: Path, name: str, text: str = "x\n") -> None:
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-m", name)


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "my repo"
    path.mkdir()
    git(path, "init", "-b", "main")
    commit(path, "a.txt")
    return path


@pytest.fixture
def runs(tmp_path):
    return tmp_path / "runs"


def branches(repo: Path) -> str:
    return git(repo, "branch", "--format=%(refname:short)")


def test_start_session_makes_branch_from_main(repo, runs, coder):
    main = git(repo, "rev-parse", "main")
    git(repo, "switch", "-c", "feature")
    commit(repo, "b.txt")
    session = start_session(repo, coder, "fix-dates", runs)
    assert session.branch == git(repo, "branch", "--show-current") == "agent/coder/fix-dates"
    assert git(repo, "rev-parse", "HEAD") == main
    assert session.repo == repo.resolve()


def test_a_folder_inside_the_repo_means_the_repo(repo, runs, coder):
    (repo / "src").mkdir()
    assert start_session(repo / "src", coder, "fix-dates", runs).repo == repo.resolve()


def test_refuses_dirty_repo(repo, runs, coder):
    git(repo, "config", "status.showUntrackedFiles", "no")      # must not hide the file from the check
    (repo / "new.txt").write_text("x", encoding="utf-8")
    before = branches(repo)
    with pytest.raises(SessionError, match="uncommitted"):
        start_session(repo, coder, "fix-dates", runs)
    assert branches(repo) == before and not runs.exists()
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()


def test_refuses_existing_branch(repo, runs, coder):
    git(repo, "branch", "agent/coder/fix-dates")
    with pytest.raises(SessionError, match="already exists"):
        start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "branch", "--show-current") == "main" and not runs.exists()


@pytest.mark.parametrize("task", ["", "a", "-rf", "Fix", "a b", "a/b", "ab\n", "a" * 42])
def test_refuses_bad_task_name(repo, runs, coder, task):
    with pytest.raises(SessionError, match="task"):
        start_session(repo, coder, task, runs)
    assert branches(repo) == "main"


def test_refuses_what_is_not_a_repo(tmp_path, runs, coder):
    with pytest.raises(SessionError, match="does not exist"):
        start_session(tmp_path / "nowhere", coder, "fix-dates", runs)
    plain = tmp_path / "plain"
    plain.mkdir()
    with pytest.raises(SessionError, match="not a git"):
        start_session(plain, coder, "fix-dates", runs)


def test_refuses_repo_without_commits(tmp_path, runs, coder):
    empty = tmp_path / "empty"
    empty.mkdir()
    git(empty, "init", "-b", "main")
    with pytest.raises(SessionError, match="no commits"):
        start_session(empty, coder, "fix-dates", runs)
    assert not (empty / ".git" / "hooks" / "pre-commit").exists()


@pytest.mark.parametrize("main", ["trunk", "-f", "--orphan", "main~0", ""])
def test_refuses_missing_or_odd_main(repo, runs, coder, main):
    with pytest.raises(SessionError, match="branch"):
        start_session(repo, coder, "fix-dates", runs, main=main)
    assert branches(repo) == "main" and not runs.exists()
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()


def test_keeps_existing_foreign_hook(repo, runs, coder):
    hook = repo / ".git" / "hooks" / "pre-commit"
    hook.write_bytes(b"#!/bin/sh\necho mine\n")
    with pytest.raises(SessionError, match="a pre-commit hook already exists; not replacing it"):
        start_session(repo, coder, "fix-dates", runs)
    assert hook.read_bytes() == b"#!/bin/sh\necho mine\n" and branches(repo) == "main"


def test_refuses_hooks_kept_in_the_work_tree(repo, runs, coder):
    git(repo, "config", "core.hooksPath", ".githooks")
    with pytest.raises(SessionError, match="hooks"):
        start_session(repo, coder, "fix-dates", runs)
    assert branches(repo) == "main" and not (repo / ".githooks").exists()


def test_second_session_reuses_its_own_hook(repo, runs, coder):
    start_session(repo, coder, "one-task", runs)
    start_session(repo, coder, "two-task", runs)
    assert HOOK_MARKER in (repo / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")


@pytest.mark.skipif(shutil.which("sh") is None, reason="needs sh to run the hook")
def test_hook_blocks_commit_on_main_in_session(repo, runs, coder, monkeypatch):
    start_session(repo, coder, "fix-dates", runs)
    commit(repo, "on-branch.txt")                     # your own commit
    monkeypatch.setenv("ASSISTANT_AGENT_SESSION", "1")
    commit(repo, "by-agent.txt")                      # the agent, on its branch
    for where, switch in (("main", ["main"]), ("a detached HEAD", ["--detach"])):
        git(repo, "switch", *switch)
        (repo / "c.txt").write_text("x", encoding="utf-8")
        git(repo, "add", "c.txt")
        done = subprocess.run(["git", "commit", "-m", "c"], cwd=repo, capture_output=True, text=True)
        assert done.returncode != 0 and f"agent sessions may not commit on {where}" in done.stderr
        git(repo, "rm", "--cached", "-q", "c.txt")
        (repo / "c.txt").unlink()
    git(repo, "switch", "main")
    monkeypatch.delenv("ASSISTANT_AGENT_SESSION")
    commit(repo, "c.txt")


def test_config_written_outside_repo(repo, runs, coder):
    session = start_session(repo, coder, "fix-dates", runs)
    assert session.config_path.is_relative_to(runs.resolve() / "sessions")
    assert session.config_path.name == "opencode.json"
    assert session.config_path.parent.name.endswith("-coder-fix-dates")
    assert git(repo, "status", "--porcelain") == ""


def test_refuses_a_runs_folder_inside_the_repo(repo, coder):
    with pytest.raises(SessionError, match="inside"):
        start_session(repo, coder, "fix-dates", repo / "runs")
    assert branches(repo) == "main" and not (repo / "runs").exists()


def test_session_env_blocks_repo_config(repo, runs, coder, monkeypatch):
    monkeypatch.setenv("OPENCODE_PERMISSION", '{"bash": "allow"}')      # would override the config
    session = start_session(repo, coder, "fix-dates", runs)
    env = session_env(session)
    assert env["OPENCODE_DISABLE_PROJECT_CONFIG"] == "1" and env["ASSISTANT_AGENT_SESSION"] == "1"
    for name in ("MODELS_FETCH", "CLAUDE_CODE", "LSP_DOWNLOAD"):
        assert env[f"OPENCODE_DISABLE_{name}"] == "1"
    assert env["OPENCODE_CONFIG"] == session.config_path.as_posix()
    assert json.loads(env["OPENCODE_CONFIG_CONTENT"]) == json.loads(session.config_path.read_text(encoding="utf-8"))
    assert "OPENCODE_PERMISSION" not in env and env["PATH"] == os.environ["PATH"]
    # An empty folder of the session's own, so the user's global opencode.json is not merged in.
    assert Path(env["XDG_CONFIG_HOME"]) == session.config_path.parent / "xdg"
    assert not Path(env["XDG_CONFIG_HOME"]).exists()


def test_repo_agents_md_is_loaded_by_absolute_path(repo, runs, coder):
    def instructions(task):
        session = start_session(repo, coder, task, runs)
        return json.loads(session.config_path.read_text(encoding="utf-8"))["instructions"]

    own = [path.as_posix() for path in (coder.prompt, *coder.rules)]
    assert instructions("no-notes") == own
    git(repo, "switch", "main")
    commit(repo, "AGENTS.md", "Use tabs.\n")
    assert instructions("with-notes") == own + [(repo.resolve() / "AGENTS.md").as_posix()]


@pytest.fixture
def origin(repo, tmp_path):
    """`repo` cloned from a bare origin that is one commit ahead of the local main."""
    bare, other = tmp_path / "origin.git", tmp_path / "other"
    git(tmp_path, "clone", "--bare", "-q", str(repo), str(bare))
    git(repo, "remote", "add", "origin", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(other))
    commit(other, "theirs.txt")
    git(other, "push", "-q", "origin", "main")
    return git(other, "rev-parse", "HEAD")


def test_starts_from_the_fetched_origin(repo, runs, coder, origin, capsys):
    start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "rev-parse", "HEAD") == origin
    assert "warning" not in capsys.readouterr().out


def test_warns_about_local_commits_origin_lacks(repo, runs, coder, origin, capsys):
    commit(repo, "mine.txt")
    start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "rev-parse", "HEAD") == origin
    assert "warning: main has 1 commit(s) that origin/main lacks" in capsys.readouterr().out


def test_failed_fetch_uses_local_main(repo, runs, coder, tmp_path, capsys):
    git(repo, "remote", "add", "origin", str(tmp_path / "gone.git"))
    start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "rev-parse", "HEAD") == git(repo, "rev-parse", "main")
    assert "warning: could not fetch" in capsys.readouterr().out


def test_a_failure_after_the_switch_names_the_branch(repo, runs, coder):
    runs.write_text("a file, not a folder", encoding="utf-8")
    with pytest.raises(SessionError, match="branch agent/coder/fix-dates was made"):
        start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "branch", "--show-current") == "agent/coder/fix-dates"


def test_launch_runs_opencode_in_the_repo(repo, runs, coder, monkeypatch):
    session = start_session(repo, coder, "fix-dates", runs)
    seen = {}

    def run(command, cwd, env):
        seen.update(command=command, cwd=cwd, env=env)
        return subprocess.CompletedProcess(command, 7)

    monkeypatch.setattr(agent_session.shutil, "which", lambda name: f"/bin/{name}.cmd")
    monkeypatch.setattr(agent_session.subprocess, "run", run)
    assert launch_opencode(session) == 7
    assert seen["command"] == ["/bin/opencode.cmd"] and seen["cwd"] == repo.resolve()
    assert seen["env"]["ASSISTANT_AGENT_SESSION"] == "1"


def test_launch_says_how_to_install_opencode(repo, runs, coder, monkeypatch):
    session = start_session(repo, coder, "fix-dates", runs)
    monkeypatch.setattr(agent_session.shutil, "which", lambda name: None)
    with pytest.raises(SessionError, match="npm i -g opencode-ai"):
        launch_opencode(session)


def run_code(tmp_path: Path, repo: Path, profile: str = "coder") -> int:
    config = tmp_path / "assistant.toml"
    config.write_text(f"[assistant]\nruns_dir = '{tmp_path / 'runs'}'\n"
                      '[tiers.local]\nkind = "local"\nbase_url = "http://127.0.0.1:1234/v1"\n'
                      'model = "gemma"\n', encoding="utf-8")
    return cli.main(["--config", str(config), "code", profile, str(repo), "--task", "fix-dates"])


def test_cli_code_starts_a_session(tmp_path, repo, monkeypatch, capsys):
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode")
    monkeypatch.setattr(cli, "launch_opencode", lambda session: 3)
    assert run_code(tmp_path, repo) == 3
    out = capsys.readouterr().out
    assert "agent/coder/fix-dates" in out and "opencode.json" in out and "Merging is your step" in out


def test_cli_code_without_opencode_makes_no_branch(tmp_path, repo, monkeypatch, capsys):
    monkeypatch.setattr(agent_session.shutil, "which", lambda name: None)
    assert run_code(tmp_path, repo) == 1
    assert "npm i -g opencode-ai" in capsys.readouterr().out and branches(repo) == "main"


@pytest.mark.parametrize("profile", ["chat", "nobody"])
def test_cli_code_takes_only_opencode_profiles(tmp_path, repo, profile, capsys):
    assert run_code(tmp_path, repo, profile) == 1
    assert "coder, reviewer" in capsys.readouterr().out and branches(repo) == "main"
