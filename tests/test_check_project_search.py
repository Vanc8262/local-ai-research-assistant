"""scripts/check_project_search.py: what it counts, and that it leaves the repo and the temporary folder as before."""
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_project_search", ROOT / "scripts" / "check_project_search.py")
check = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = check
spec.loader.exec_module(check)

QUESTIONS = """
commit = "{commit}"

[[question]]
id = "found"
kind = "practice"
ask = "How long does the walrus sleep?"
files = ["no/such.md", "docs/walrus.md"]
facts = []

[[question]]
id = "missed"
kind = "practice"
ask = "Where does the pelican nest?"
files = ["docs/walrus.md"]
facts = []

[[question]]
id = "unanswered"
kind = "practice"
ask = "Which zeppelin?"
files = []
facts = []

[[question]]
id = "held-back"
kind = "test"
ask = "How long does the walrus sleep?"
files = ["docs/walrus.md"]
facts = []
"""


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                           *args], check=True, capture_output=True, text=True).stdout.strip()


def commit(repo, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "files")
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    """Too long to be sent whole, so that the search has to choose."""
    folder = tmp_path / "repo"
    folder.mkdir()
    git(folder, "init", "-q")
    files = {f"filler/{n}.md": "nothing of note here\n" * 200 for n in range(10)}
    files["docs/walrus.md"] = "The walrus sleeps nineteen hours.\n"
    files["docs/pelican.md"] = "The pelican nests on the cliff.\n"
    commit(folder, files)
    return folder


@pytest.fixture
def temporary(tmp_path, monkeypatch):
    folder = tmp_path / "temporary"
    folder.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    return folder


def questions(tmp_path, repo):
    file = tmp_path / "questions.toml"
    file.write_text(QUESTIONS.format(commit=git(repo, "rev-parse", "HEAD")), encoding="utf-8")
    return file


def left(repo):
    return git(repo, "worktree", "list", "--porcelain").count("worktree "), git(repo, "status", "--porcelain")


def test_counts_the_questions_whose_file_is_sent(tmp_path, repo, temporary, capsys):
    file = questions(tmp_path, repo)
    (repo / "docs/walrus.md").write_text("changed, not committed\n", encoding="utf-8")
    before = left(repo)

    assert check.main([str(file), "--repo", str(repo)]) == 0

    out = capsys.readouterr().out
    lines = {line.split()[0]: line.split() for line in out.splitlines() if line}
    assert lines["found"] == ["found", "yes", "1"]
    assert lines["missed"] == ["missed", "no", "-", "sent:", "docs/pelican.md"]
    assert "unanswered  no answer in the files, 0 passages came back" in out
    assert "held-back" not in out
    assert "1 of 2 questions have the right file" in out
    assert "12 files and " in out and " passages in the index, " in out and " seconds" in out
    assert left(repo) == before
    assert not list(temporary.iterdir())


def test_the_test_questions_run_only_when_asked(tmp_path, repo, temporary, capsys):
    assert check.main([str(questions(tmp_path, repo)), "--repo", str(repo), "--kind", "test"]) == 0

    out = capsys.readouterr().out
    assert "held-back" in out and "found " not in out and "missed" not in out
    assert "1 of 1 questions have the right file" in out


def test_reads_the_commit_of_the_file_unless_another_is_given(tmp_path, repo, temporary, capsys):
    file = questions(tmp_path, repo)
    later = commit(repo, {"docs/later.md": "The zeppelin is silver.\n"})

    check.main([str(file), "--repo", str(repo)])
    assert "unanswered  no answer in the files, 0 passages came back" in capsys.readouterr().out

    check.main([str(file), "--repo", str(repo), "--commit", later])
    assert "unanswered  no answer in the files, 1 passages came back" in capsys.readouterr().out


def test_removes_the_checkout_after_an_error(tmp_path, repo, temporary, monkeypatch):
    async def fail(*args):
        assert left(repo)[0] == 2       # the checkout is there now
        raise RuntimeError("the search failed")

    monkeypatch.setattr(check.Projects, "search", fail)
    file = questions(tmp_path, repo)
    before = left(repo)

    with pytest.raises(RuntimeError, match="the search failed"):
        check.main([str(file), "--repo", str(repo)])

    assert left(repo) == before
    assert not list(temporary.iterdir())
