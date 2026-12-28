"""One branch per task: what a session start changes, and everything it refuses to touch."""
import json
import os
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from assistant import __main__ as cli
from assistant import agent_session
from assistant.agent_session import (HOOK_MARKER, SessionError, continue_session, launch_opencode,
                                     session_env, start_session)
from assistant.cards import load_cards
from assistant.profiles import load_profiles

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


@pytest.fixture(autouse=True)
def own_home(tmp_path, monkeypatch):
    """A home folder with no OpenCode or git settings, so the user's own are neither read nor needed."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))        # what Path.home() reads on Windows
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setattr(agent_session, "_managed_folder", lambda: tmp_path / "managed")
    return home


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
    with pytest.raises(SessionError, match="already exists.*--continue"):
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


def test_runs_folder_inside_the_repo_uses_the_home_folder(repo, coder, own_home, capsys):
    session = start_session(repo, coder, "fix-dates", repo / "runs")
    fallback = own_home.resolve() / ".local-ai-assistant" / "sessions"
    assert session.config_path.parent.parent == fallback and session.config_path.is_file()
    assert str(fallback) in capsys.readouterr().out
    assert not (repo / "runs").exists() and git(repo, "status", "--porcelain") == ""


def test_refuses_when_the_home_folder_is_inside_the_repo_too(repo, coder, monkeypatch):
    for name in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(name, str(repo))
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


def test_session_env_drops_inherited_opencode_settings(repo, runs, coder, monkeypatch, tmp_path):
    """Any of these could add to or override the session's config; only the Git Bash path stays."""
    dropped = ("OPENCODE_PERMISSION", "OPENCODE_CONFIG_DIR", "OPENCODE_AUTO_SHARE", "OPENCODE_AUTH_CONTENT",
               "OPENCODE_TEST_HOME", "OPENCODE_TEST_MANAGED_CONFIG_DIR", "OPENCODE_SOMETHING_NEW")
    for name in dropped:
        monkeypatch.setenv(name, "x")
    monkeypatch.setenv("OPENCODE_GIT_BASH_PATH", "bash.exe")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    env = session_env(start_session(repo, coder, "fix-dates", runs))
    assert not [name for name in dropped if name in env]
    assert env["OPENCODE_GIT_BASH_PATH"] == "bash.exe"
    assert env["XDG_CONFIG_HOME"] == str(tmp_path / "xdg")      # git and the agent's commands need it


def test_session_env_says_the_repo_is_the_working_folder(repo, runs, coder, monkeypatch, tmp_path):
    """OpenCode works in an inherited PWD, which is the folder the command was started from."""
    monkeypatch.setenv("PWD", str(tmp_path))
    assert session_env(start_session(repo, coder, "fix-dates", runs))["PWD"] == str(repo.resolve())


def test_session_env_passes_no_keys(repo, runs, coder, monkeypatch):
    secret = ("OPENWEBUI_API_KEY", "GEMINI_API_KEY", "TAVILY_API_KEY", "HF_TOKEN", "GITHUB_TOKEN",
              "SOME_OTHER_PASSWORD", "LDR_LLM_OPENAI_API_KEY", "MY_CLOUD_LOGIN")
    for name in secret:
        monkeypatch.setenv(name, "secret-value")
    monkeypatch.setenv("LDR_LANGUAGE", "en")
    env = session_env(start_session(repo, coder, "fix-dates", runs, key_names=["MY_CLOUD_LOGIN"]))
    assert not [name for name in secret if name in env] and "secret-value" not in env.values()
    assert env["LDR_LANGUAGE"] == "en" and env["PATH"] == os.environ["PATH"]


@pytest.mark.skipif(shutil.which("sh") is None, reason="needs sh to run the hook")
def test_session_keeps_the_users_xdg_git_config(repo, runs, coder, own_home, monkeypatch):
    """A hooks folder set in ~/.config/git/config must still be the one git uses inside the session."""
    monkeypatch.delenv("GIT_CONFIG_GLOBAL")
    hooks = own_home / "my-hooks"
    (own_home / ".config" / "git").mkdir(parents=True)
    (own_home / ".config" / "git" / "config").write_text(
        f"[core]\n\thooksPath = {hooks.as_posix()}\n", encoding="utf-8")
    (own_home / ".config" / "git" / "ignore").write_text(".env\n", encoding="utf-8")
    session = start_session(repo, coder, "fix-dates", runs)
    assert HOOK_MARKER in (hooks / "pre-commit").read_text(encoding="utf-8")

    def run(*args):
        return subprocess.run(["git", *args], cwd=repo, env=session_env(session), capture_output=True, text=True)

    git(repo, "switch", "main")
    (repo / ".env").write_text("SECRET=1\n", encoding="utf-8")
    assert run("status", "--porcelain").stdout == ""           # the global ignore rules still apply
    (repo / "c.txt").write_text("x", encoding="utf-8")
    assert run("add", "c.txt").returncode == 0
    done = run("commit", "-m", "c")
    assert done.returncode != 0 and "agent sessions may not commit on main" in done.stderr


def test_continue_goes_on_with_unfinished_work(repo, runs, coder):
    first = start_session(repo, coder, "fix-dates", runs)
    commit(repo, "done.txt")
    (repo / "a.txt").write_text("half done\n", encoding="utf-8")
    (repo / ".git" / "hooks" / "pre-commit").unlink()
    head, status = git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")
    again = continue_session(repo, coder, "fix-dates", runs, context=8192)
    assert again.branch == first.branch == git(repo, "branch", "--show-current")
    assert (git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")) == (head, status)
    assert again.config_path != first.config_path and again.config_path.is_relative_to(runs.resolve())
    config = json.loads(again.config_path.read_text(encoding="utf-8"))
    assert config["permission"]["bash"]["git push*"] == "deny"
    assert config["provider"]["local"]["models"][coder.served_model]["limit"]["context"] == 8192
    assert HOOK_MARKER in (repo / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")


def test_continue_needs_the_branch(repo, runs, coder):
    with pytest.raises(SessionError, match="no branch agent/coder/fix-dates.*without --continue"):
        continue_session(repo, coder, "fix-dates", runs)
    assert branches(repo) == "main" and not runs.exists()


@pytest.mark.parametrize("elsewhere", [["main"], ["--detach"]])
def test_continue_needs_the_branch_checked_out(repo, runs, coder, elsewhere):
    git(repo, "branch", "agent/coder/fix-dates")
    git(repo, "switch", *elsewhere)
    with pytest.raises(SessionError, match="git switch agent/coder/fix-dates"):
        continue_session(repo, coder, "fix-dates", runs)
    assert git(repo, "branch", "--show-current") != "agent/coder/fix-dates" and not runs.exists()
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()


def test_continue_keeps_the_other_checks(repo, runs, coder, own_home):
    git(repo, "switch", "-c", "agent/coder/fix-dates")
    with pytest.raises(SessionError, match="task"):
        continue_session(repo, coder, "Fix", runs)
    config = put(own_home / ".config" / "opencode" / "opencode.json", '{"permission": "allow"}')
    with pytest.raises(SessionError, match="permission"):
        continue_session(repo, coder, "fix-dates", runs)
    config.unlink()
    (repo / ".git" / "hooks" / "pre-commit").write_bytes(b"#!/bin/sh\n")
    with pytest.raises(SessionError, match="pre-commit hook already exists"):
        continue_session(repo, coder, "fix-dates", runs)
    assert not runs.exists()


def put(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def refused_for(repo, runs, coder, path: Path) -> str:
    """Start a session, expect a refusal that names `path`, and check nothing changed."""
    with pytest.raises(SessionError) as refusal:
        start_session(repo, coder, "fix-dates", runs)
    message = str(refusal.value)
    assert str(path) in message and "move it" in message
    assert branches(repo) == "main" and not runs.exists()
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()
    return message


GLOBAL_FOLDERS = (".config/opencode", ".opencode")


@pytest.mark.parametrize("folder", GLOBAL_FOLDERS)
@pytest.mark.parametrize("name", ["opencode.json", "opencode.jsonc", "config.json"])
def test_refuses_a_global_config_that_grants(repo, runs, coder, own_home, folder, name):
    path = put(own_home / folder / name, '{"permission": {"bash": {"git push origin*": "allow"}}}')
    assert "permission" in refused_for(repo, runs, coder, path)


@pytest.mark.parametrize("key", ["permission", "agent", "mode", "plugin", "mcp", "tools",
                                 "permissions", "agents", "plugins"])
def test_refuses_each_key_that_changes_what_an_agent_may_do(repo, runs, coder, own_home, key):
    path = put(own_home / ".config" / "opencode" / "opencode.json", json.dumps({"theme": "x", key: {}}))
    assert key in refused_for(repo, runs, coder, path)


def test_reads_jsonc_comments_and_trailing_commas(repo, runs, coder, own_home):
    path = put(own_home / ".opencode" / "opencode.jsonc",
               '// mine\n{\n  "theme": "a // not a comment, }",  /* "mcp": {} */\n  "tools": {"bash": true,},\n}\n')
    message = refused_for(repo, runs, coder, path)
    assert "tools" in message and "mcp" not in message


@pytest.mark.parametrize("text", ['{"theme": ', "[1]", "permission = 1", "/* open"])
def test_refuses_a_global_config_it_cannot_read(repo, runs, coder, own_home, text):
    path = put(own_home / ".config" / "opencode" / "opencode.json", text)
    assert "could not be read" in refused_for(repo, runs, coder, path)


def test_refuses_the_old_toml_global_config(repo, runs, coder, own_home):
    """OpenCode still merges a file called `config` there, with any key in it."""
    path = put(own_home / ".config" / "opencode" / "config", 'model = "x"\n')
    refused_for(repo, runs, coder, path)


@pytest.mark.parametrize("folder", GLOBAL_FOLDERS)
@pytest.mark.parametrize("kind", ["agent", "agents", "mode", "modes", "plugin", "plugins", "tool", "tools"])
def test_refuses_global_agents_plugins_and_tools(repo, runs, coder, own_home, folder, kind):
    put(own_home / folder / kind / "mine.md", "x")
    refused_for(repo, runs, coder, own_home / folder / kind)


def test_harmless_global_config_is_fine(repo, runs, coder, own_home):
    folder = own_home / ".config" / "opencode"
    put(folder / "opencode.jsonc", '{\n  // look\n  "$schema": "https://opencode.ai/config.json",\n'
        '  "theme": "nord",\n  "keybinds": {"leader": "ctrl+x"},\n}\n')
    put(folder / "config.json", "")
    put(folder / "themes" / "mine.json", "{}")
    put(own_home / ".opencode" / "bin" / "opencode", "x")
    (folder / "plugin").mkdir()
    assert start_session(repo, coder, "fix-dates", runs).branch == "agent/coder/fix-dates"


def test_looks_where_xdg_config_home_points(repo, runs, coder, own_home, tmp_path, monkeypatch):
    put(own_home / ".config" / "opencode" / "opencode.json", '{"mcp": {}}')     # not read when XDG is set
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    path = put(tmp_path / "xdg" / "opencode" / "opencode.json", '{"mcp": {}}')
    refused_for(repo, runs, coder, path)


def test_refuses_a_relative_xdg_config_home(repo, runs, coder, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", "conf")           # OpenCode would read it from inside the repo
    with pytest.raises(SessionError, match="XDG_CONFIG_HOME"):
        start_session(repo, coder, "fix-dates", runs)
    assert branches(repo) == "main"


def test_refuses_a_managed_config_that_grants(repo, runs, coder, tmp_path):
    path = put(tmp_path / "managed" / "opencode.json", '{"permission": "allow"}')
    refused_for(repo, runs, coder, path)


@pytest.mark.parametrize("value", ["/dev/null", "NUL", "a file"])
def test_refuses_a_hooks_path_that_is_no_folder(repo, runs, coder, tmp_path, value):
    if value == "a file":
        value = put(tmp_path / "not-a-folder", "x").as_posix()
    git(repo, "config", "core.hooksPath", value)
    git(repo, "switch", "-c", "feature")
    with pytest.raises(SessionError, match="not a folder"):
        start_session(repo, coder, "fix-dates", runs)
    assert git(repo, "branch", "--show-current") == "feature" and not runs.exists()
    assert "agent/" not in branches(repo)


def test_context_size_reaches_the_config(repo, runs, coder):
    session = start_session(repo, coder, "fix-dates", runs, context=32768)
    models = json.loads(session.config_path.read_text(encoding="utf-8"))["provider"]["local"]["models"]
    assert models[coder.served_model]["limit"] == {"context": 32768, "output": 8192}


def test_launch_failure_names_the_branch(repo, runs, coder, monkeypatch):
    session = start_session(repo, coder, "fix-dates", runs)

    def run(command, cwd, env):
        raise OSError("exec format error")

    monkeypatch.setattr(agent_session.shutil, "which", lambda name: "opencode")
    monkeypatch.setattr(agent_session.subprocess, "run", run)
    with pytest.raises(SessionError, match="exec format error.*agent/coder/fix-dates"):
        launch_opencode(session)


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


@pytest.fixture(autouse=True)
def servers(monkeypatch):
    """What `assistant code` finds on this PC: llama-swap with these models, and these open ports."""
    found = SimpleNamespace(served=["vault/qwen3.5-9b@coding"], ports={8771, 8772}, asked=[])
    monkeypatch.setattr(cli, "_llama_list", lambda *args: found.asked.append(args) or found.served)
    monkeypatch.setattr(cli, "port_answers", lambda port: port in found.ports)
    return found


def run_code(tmp_path: Path, repo: Path, profile: str = "coder", *more: str) -> int:
    config = tmp_path / "assistant.toml"
    config.write_text(f"[assistant]\nruns_dir = '{tmp_path / 'runs'}'\n"
                      '[tiers.local]\nkind = "local"\nbase_url = "http://127.0.0.1:1234/v1"\n'
                      'model = "gemma"\n[tiers.cloud]\nkind = "cloud"\nbase_url = "https://x.invalid/v1"\n'
                      'model = "m"\napi_key_env = "MY_CLOUD_LOGIN"\n', encoding="utf-8")
    return cli.main(["--config", str(config), "code", profile, str(repo), "--task", "fix-dates", *more])


def test_cli_code_starts_a_session(tmp_path, repo, monkeypatch, capsys):
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode")
    started = []
    monkeypatch.setattr(cli, "launch_opencode", lambda session: started.append(session) or 3)
    assert run_code(tmp_path, repo) == 3
    config = json.loads(started[0].config_path.read_text(encoding="utf-8"))
    limit = config["provider"]["local"]["models"]["vault/qwen3.5-9b@coding"]["limit"]
    assert limit == {"context": 32768, "output": 8192}
    out = capsys.readouterr().out
    assert "agent/coder/fix-dates" in out and "opencode.json" in out and "Merging is your step" in out
    assert "note:" not in out


@pytest.mark.parametrize("served", [None, [], ["qwen3.5-9b", "vault/qwen3.5-9b@general"]])
@pytest.mark.parametrize("more", [[], ["--continue"]])
def test_cli_code_needs_the_model_served(tmp_path, repo, monkeypatch, servers, capsys, served, more):
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode")
    monkeypatch.setattr(cli, "launch_opencode", lambda session: pytest.fail("launched"))
    if more:
        git(repo, "switch", "-c", "agent/coder/fix-dates")
    before = branches(repo)
    servers.served = served
    assert run_code(tmp_path, repo, "coder", *more) == 1
    out = capsys.readouterr().out
    assert "vault/qwen3.5-9b@coding" in out and "python -m assistant up" in out
    assert servers.asked == [("/v1/models", "data", "id")]
    assert branches(repo) == before and not (tmp_path / "runs" / "sessions").exists()


def test_cli_code_notes_each_tool_server_that_is_down(tmp_path, repo, monkeypatch, servers, capsys):
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode")
    monkeypatch.setattr(cli, "launch_opencode", lambda session: 0)
    servers.ports = {8772}
    assert run_code(tmp_path, repo) == 0
    [note] = [line for line in capsys.readouterr().out.splitlines() if line.startswith("note:")]
    assert "codex" in note and "8771" in note


def test_cli_code_continues_and_passes_no_tier_key(tmp_path, repo, monkeypatch, capsys):
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode")
    monkeypatch.setenv("MY_CLOUD_LOGIN", "secret-value")
    started = []
    monkeypatch.setattr(cli, "launch_opencode", lambda session: started.append(session) or 0)
    assert run_code(tmp_path, repo) == 0
    (repo / "a.txt").write_text("half done\n", encoding="utf-8")
    assert run_code(tmp_path, repo) == 1 and "--continue" in capsys.readouterr().out
    assert run_code(tmp_path, repo, "coder", "--continue") == 0
    assert started[0].branch == started[1].branch and started[0].config_path != started[1].config_path
    assert not ["secret-value" for session in started if "secret-value" in session_env(session).values()]


def test_cli_code_without_opencode_makes_no_branch(tmp_path, repo, monkeypatch, capsys):
    monkeypatch.setattr(agent_session.shutil, "which", lambda name: None)
    assert run_code(tmp_path, repo) == 1
    assert "npm i -g opencode-ai" in capsys.readouterr().out and branches(repo) == "main"


@pytest.mark.parametrize("profile", ["chat", "nobody"])
def test_cli_code_takes_only_opencode_profiles(tmp_path, repo, profile, capsys):
    assert run_code(tmp_path, repo, profile) == 1
    assert "coder, reviewer" in capsys.readouterr().out and branches(repo) == "main"


def test_cli_code_reports_a_launch_failure(tmp_path, repo, monkeypatch, capsys):
    def run(command, **options):
        if command[0] == "opencode-cmd":
            raise OSError("access denied")
        return real(command, **options)

    real = subprocess.run
    monkeypatch.setattr(cli, "find_opencode", lambda: "opencode-cmd")
    monkeypatch.setattr(agent_session, "find_opencode", lambda: "opencode-cmd")
    monkeypatch.setattr(agent_session.subprocess, "run", run)
    assert run_code(tmp_path, repo) == 1
    out = capsys.readouterr().out
    assert "access denied" in out and "agent/coder/fix-dates" in out.split("access denied")[1]
