"""scripts/project_trial.py: what each setup is asked, going on after a stop, blind scoring and the signed-off rule."""
import asyncio
import importlib.util
import json
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import psutil
import pytest

from assistant.cards import load_cards

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("project_trial", ROOT / "scripts" / "project_trial.py")
trial = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = trial
spec.loader.exec_module(trial)

GEMMA, QWEN = trial.MODELS
BRIEF = "The harbour log is kept by the night watch."
ASKS = {"walrus": ("How long does the walrus sleep?", ["docs/walrus.md"], ["nineteen hours"]),
        "pelican": ("Where does the pelican nest?", ["docs/pelican.md"], ["on the cliff"]),
        "zeppelin": ("Which colour is the zeppelin of the walrus?", [], [])}


def git(folder, *args):
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                           *args], check=True, capture_output=True, text=True).stdout.strip()


def questions(commit, asks, kind="practice"):
    return f'commit = "{commit}"\n' + "".join(
        f'[[question]]\nid = "{name}"\nkind = "{kind}"\nask = {json.dumps(ask)}\nfiles = {json.dumps(files)}\n'
        f"facts = {json.dumps(facts)}\n" for name, (ask, files, facts) in asks.items())


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="module")
def made_repo(tmp_path_factory):
    """Too long to be sent whole, so that the search has to choose."""
    folder = tmp_path_factory.mktemp("made") / "harbour"
    files = {f"filler/{n}.md": "nothing of note here\n" * 200 for n in range(10)}
    files |= {"docs/walrus.md": "The walrus sleeps nineteen hours.\n", "docs/pelican.md": "The pelican nests here.\n",
              "docs/long.txt": "".join(f"line {n}\n" for n in range(1, 301)), "docs/wide.txt": "wide " * 8000,
              "docs/api_key.txt": "hunter2\n", "README.md": "The harbour.\n", "filler/README.md": "Filler.\n",
              **{f"many/{n}.md": "x\n" for n in range(210)}}
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
    git(folder.parent, "init", "-q", str(folder))
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", "files")
    return folder


class Desk:
    """The folders of one test, and the script run in them."""

    def __init__(self, tmp_path, repo, monkeypatch):
        self.tmp, self.repo, self.patch = tmp_path, repo, monkeypatch
        self.out, self.temp = tmp_path / "project-trial-official", tmp_path / "temp"
        self.temp.mkdir()
        self.asked_file = tmp_path / "asked.jsonl"
        self.brief = tmp_path / "brief.md"
        self.brief.write_text(BRIEF, encoding="utf-8")
        self.questions = tmp_path / "questions.toml"
        self.ask(ASKS)
        models = tmp_path / "models"
        models.mkdir()
        for card in load_cards(ROOT / "model_cards").values():
            (models / card.file).write_bytes(b"x")
        self.chat_port, self.chat_server_port = free_port(), free_port()
        self.config = tmp_path / "assistant.toml"
        self.config.write_text(f"""
[assistant]
vault_dir = '{tmp_path / "vault"}'
[run]
seed = 77
[chat]
models_dir = '{models}'
data_dir = '{tmp_path / "never"}'
port = {self.chat_port}
server_port = {self.chat_server_port}
[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "none"
""", encoding="utf-8")
        monkeypatch.setattr(tempfile, "tempdir", str(self.temp))
        monkeypatch.setattr(trial, "SERVER_PORT", free_port())
        monkeypatch.setattr(trial, "FIRST_MODEL_PORT", free_port())
        monkeypatch.setenv("FAKE_ASKED", str(self.asked_file))
        self.gpu(400)

    def gpu(self, used):
        self.patch.setattr(trial, "gpu_snapshot", lambda: used and {"vram_used_mb": used})

    def ask(self, asks, kind="practice"):
        self.questions.write_text(questions(git(self.repo, "rev-parse", "HEAD"), asks, kind), encoding="utf-8")

    def run(self, *args, script=()):
        """Runs it, and looks that nothing is left behind, however it ended."""
        file = self.tmp / "script.json"
        file.write_text(json.dumps(list(script)), encoding="utf-8")
        self.patch.setenv("FAKE_SCRIPT", str(file))
        try:
            return trial.main(["run", str(self.questions), "--repo", str(self.repo), "--brief", str(self.brief),
                               "--out", str(self.out), "--config", str(self.config),
                               "--bench-url", f"http://127.0.0.1:{free_port()}",
                               "--fake-server", str(Path(__file__).with_name("fake_llama_swap_tools.py")), *args])
        finally:
            assert not list(self.temp.iterdir()) and not (self.tmp / "never").exists()
            assert git(self.repo, "worktree", "list", "--porcelain").count("worktree ") == 1
            assert not psutil.Process().children(recursive=True)

    def asked(self):
        if not self.asked_file.exists():
            return []
        return [json.loads(line) for line in self.asked_file.read_text(encoding="utf-8").splitlines()]

    def answers(self):
        lines = (self.out / "answers.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines[1:]]


@pytest.fixture
def desk(tmp_path, made_repo, monkeypatch):
    return Desk(tmp_path, made_repo, monkeypatch)


def call(name, **arguments):
    return {"calls": [[name, json.dumps(arguments)]]}


ONE_C = ("--models", GEMMA, "--setups", "C")
WALRUS = {"walrus": ASKS["walrus"]}


# -- run -------------------------------------------------------------------------------


def test_asks_each_model_every_question_in_every_setup(desk, capsys):
    assert desk.run() == 0

    answers = desk.answers()
    assert [(a["model"], a["question"], a["setup"]) for a in answers] == [
        (model, name, setup) for model in (GEMMA, QWEN) for name in ASKS for setup in "ABC"]
    first, second, third = desk.asked()[:3]
    assert first["seed"] == second["seed"] == third["seed"] == 77
    assert first["chat_template_kwargs"] == {"enable_thinking": False} and first["max_tokens"] == 4096
    assert first["temperature"] == third["temperature"] and "tools" not in first and "tools" not in second

    def passages(body):
        return [line for line in body["messages"][1]["content"].splitlines() if not line.startswith(("===", "Pass"))]

    assert passages(first) == passages(second) and "The walrus sleeps nineteen hours." in passages(first)
    system = first["messages"][0]["content"]
    assert BRIEF not in system
    assert second["messages"][0]["content"] == f"{system}\n\nInstructions for this project:\n{BRIEF}"
    may_not = "You read only the passages you are given. You cannot search the web or run anything."
    may = "You read only what your tools return. You cannot search the web or change anything."
    assert third["messages"][0]["content"] == f"{system.replace(may_not, may)}\n\n{trial.ABOUT_TOOLS}"
    assert may_not in system and may_not not in third["messages"][0]["content"]
    assert third["messages"][1]["content"] == f"Question: {ASKS['walrus'][0]}"
    assert {tool["function"]["name"] for tool in third["tools"]} == {"list_files", "search_files", "read_file"}

    a = answers[0]
    assert a["answer"] == "It is so [1]." and a["cited"] == [1] and a["label"] == "files" and a["stopped"] == "stop"
    assert a["sources"][0] == {"n": 1, "place": "harbour", "path": "docs/walrus.md", "first_line": 1, "last_line": 1}
    assert a["tokens_written"] == 7 and a["tokens_read"] > 10 and a["steps"] == []
    assert 0 < a["first_word_s"] <= a["total_s"]
    assert answers[2]["label"] == "memory"          # C read nothing, so its [1] is no source
    printed = capsys.readouterr().out
    assert "18/18" in printed and "walrus sleep" not in printed and "It is so" not in printed


def test_without_passages_a_and_b_answer_as_the_app_does(desk):
    desk.ask({"none": ("Xylophone quagga?", [], [])})
    desk.run("--models", GEMMA, "--setups", "A", "B")

    assert [a["answer"] for a in desk.answers()] == ["Not found in this project."] * 2
    assert desk.answers()[0]["label"] == "not_found" and desk.asked() == []


def test_tool_results_are_numbered_on_through_the_question(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[
        {"calls": [["search_files", '{"words": "walrus pelican"}'], ["list_files", '{"folder": "docs"}']]},
        call("read_file", path="docs/long.txt", first_line=100), {"text": "Nineteen [1], see [3]."}])

    _, second, third = desk.asked()
    found, names = [m["content"] for m in second["messages"] if m["role"] == "tool"]
    assert "passage [1] ===" in found and "passage [2] ===" in found and "passage [3]" not in found
    assert "harbour: docs/walrus.md, line 1" in found
    assert names.splitlines() == ["docs/long.txt", "docs/pelican.md", "docs/walrus.md", "docs/wide.txt"]
    read = third["messages"][-1]
    assert read["role"] == "tool" and read["tool_call_id"] == third["messages"][-2]["tool_calls"][0]["id"]
    assert "passage [3] ===\nharbour: docs/long.txt, lines 100-219\nline 100\n" in read["content"]
    assert "line 219\n===" in read["content"] and "301 lines" in read["content"]
    answer, = desk.answers()
    assert answer["cited"] == [1, 3] and [source["n"] for source in answer["sources"]] == [1, 2, 3]
    assert [step["tool"] for step in answer["steps"]] == ["search_files", "list_files", "read_file"]
    sizes = [sum(len(m["content"]) for m in body["messages"]) // 4 for body in desk.asked()]
    assert answer["tokens_read"] == sizes[-1] and answer["tokens_sent"] == sum(sizes)


def test_after_six_steps_comes_one_request_without_tools(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[
        call("list_files"), {"calls": [["", "{}"]]}, {"calls": [["read_file", '{"path": "docs/wal']]},
        {"error": "The model produced output that does not match the expected peg-native format"},
        call("search_files", words=" "),
        {"text": "I look.", "calls": [["list_files", "{}"], ["list_files", "{}"]]}, {"text": "Done."}])

    *with_tools, last = desk.asked()
    assert len(with_tools) == 6 and all("tools" in body for body in with_tools) and "tools" not in last
    assert last["messages"][-1]["role"] == "user" and "no tool calls left" in last["messages"][-1]["content"]
    assert "No tool calls are left" in last["messages"][-2]["content"]
    assert all(m["content"] == "" for m in last["messages"] if m.get("tool_calls"))
    sent = [c["function"]["arguments"] for m in last["messages"] for c in m.get("tool_calls", [])]
    assert all(isinstance(json.loads(arguments), dict) for arguments in sent)     # the server refuses others
    answer, = desk.answers()
    assert answer["answer"] == "Done." and [(step["tool"], step["ok"]) for step in answer["steps"]] == [
        ("list_files", True), ("unknown", False), ("read_file", False), ("unreadable", False),
        ("search_files", False), ("list_files", True)]


@pytest.mark.parametrize("path", ["../outside.md", "docs/../../outside.md", "docs/../docs/walrus.md", "/etc/passwd",
                                  "C:\\Windows\\win.ini", "docs/api_key.txt", ".git", "docs/gone.md", "docs"])
def test_a_file_outside_the_listing_is_no_such_file(desk, path):
    tools = trial.Tools(asked_trial(desk))
    assert asyncio.run(tools.read_file({"path": path}, 9000)) == (trial.NO_SUCH_FILE, False)
    assert tools.sources == []


@pytest.mark.parametrize("path", ["docs/walrus.md", "./docs/walrus.md", "docs\\walrus.md", "harbour/docs/walrus.md",
                                  "harbour: docs/walrus.md", "harbour:docs/walrus.md"])
@pytest.mark.parametrize("first", ["1", 1.0, None, 1])
def test_reads_a_listed_file_by_the_ways_to_write_its_name(desk, path, first):
    text, ok = asyncio.run(trial.Tools(asked_trial(desk)).read_file({"path": path, "first_line": first}, 9000))
    assert ok and "nineteen hours" in text


def asked_trial(desk):
    """What the tools need of a trial, for the repo itself."""
    listing = trial.list_files([{"id": "p", "kind": "repo", "name": "harbour", "path": str(desk.repo),
                                 "data_files": False}], desk.tmp / "never")

    class Stub:
        place = "harbour"
        listed = {file.path: file for file in listing.files}
    return Stub


def test_lists_names_only_and_says_when_there_are_more(desk):
    tools = trial.Tools(asked_trial(desk))
    for folder in ("", None, ".", "harbour", "harbour/", "harbour:"):
        assert asyncio.run(tools.list_files({"folder": folder}, 9000)) == ("README.md\ndocs/\nfiller/\nmany/", True)
    assert asyncio.run(tools.list_files({}, 9000))[1]
    for folder in ("harbour/docs", "harbour: docs/"):
        assert "docs/walrus.md" in asyncio.run(tools.list_files({"folder": folder}, 9000))[0]
    assert "empty folder" in trial.NO_SUCH_FILE
    text, ok = asyncio.run(tools.list_files({"folder": "many/"}, 9000))
    assert ok and len(text.splitlines()) == 201 and text.endswith("10 more are not shown.")
    for folder in ("..", "/", "nowhere", "docs/walrus.md"):
        assert asyncio.run(tools.list_files({"folder": folder}, 9000)) == (trial.NO_SUCH_FILE, False)


@pytest.mark.parametrize("arguments", [{}, {"path": 7}, {"path": "docs/long.txt", "first_line": 0},
                                       {"path": "docs/long.txt", "first_line": "x"},
                                       {"path": "docs/long.txt", "first_line": 1.5},
                                       {"path": "docs/long.txt", "first_line": True},
                                       {"path": "docs/long.txt", "first_line": 999}])
def test_a_read_that_makes_no_sense_gets_a_short_error(desk, arguments):
    text, ok = asyncio.run(trial.Tools(asked_trial(desk)).read_file(arguments, 9000))
    assert not ok and 0 < len(text) < 200


def test_text_read_stays_under_the_window(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[call("read_file", path="docs/wide.txt")] * 6)

    handed = [m["content"] for m in desk.asked()[-1]["messages"] if m["role"] == "tool"]
    assert all(len(text) <= 24_000 for text in handed) and "only part of it fits" in handed[0]
    assert len(handed[-1]) < len(handed[0]) / 2
    tools = trial.Tools(asked_trial(desk))
    assert asyncio.run(tools.read_file({"path": "docs/wide.txt"}, 500)) == (trial.NO_ROOM, False)
    context = load_cards(ROOT / "model_cards")[GEMMA].context
    assert context * 0.8 < desk.answers()[0]["tokens_read"] + 4096 < context        # by the server's own count


def test_goes_on_where_it_stopped(desk, request):
    before = signal.signal(signal.SIGINT, signal.default_int_handler)       # a shell can have it ignored
    request.addfinalizer(lambda: signal.signal(signal.SIGINT, before))

    def interrupt():
        while len(desk.asked()) < 3:
            time.sleep(0.05)
        if hasattr(signal, "pthread_kill"):     # the main thread has to get it, or its loop sleeps on
            signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)
        else:
            signal.raise_signal(signal.SIGINT)

    threading.Thread(target=interrupt, daemon=True).start()
    with pytest.raises(KeyboardInterrupt):
        desk.run("--models", GEMMA, script=[{"text": "One."}, {"text": "Two."}, {"hang": True}])
    assert [a["answer"] for a in desk.answers()] == ["One.", "Two."]
    with open(desk.out / "answers.jsonl", "ab") as file:
        file.write(b'{"model": "cut off in the mid')      # a line that a power cut left

    desk.asked_file.unlink()
    assert desk.run("--models", GEMMA) == 0
    answers = desk.answers()
    assert [a["answer"] for a in answers[:2]] == ["One.", "Two."] and len(answers) == 9
    assert len(desk.asked()) == 7 and "tools" in desk.asked()[0]

    desk.asked_file.unlink()
    desk.gpu(9000)                  # nothing is left to ask, so nothing is started or checked
    assert desk.run("--models", GEMMA) == 0
    assert desk.asked() == [] and len(desk.answers()) == 9


def test_a_broken_answer_is_asked_again_once(desk, monkeypatch, capsys):
    monkeypatch.setattr(trial, "ANSWER_S", 1.0)
    desk.ask(WALRUS)
    only_a = ("--models", GEMMA, "--setups", "A")
    desk.run(*only_a, script=[{"hang": True}])
    assert "broken: time-out" in capsys.readouterr().out
    desk.run(*only_a, script=[{"status": 503, "error": "a private word"}])
    assert [(a["broken"], a["again"]) for a in desk.answers()] == [("time-out", False), ("HTTP 503", True)]
    desk.run(*only_a)
    assert len(desk.asked()) == 2 and len(desk.answers()) == 2


def test_a_template_without_tools_is_a_fault_and_no_step(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[{"status": 400, "error": "Unable to generate parser for this template."}])
    assert [a.get("broken") for a in desk.answers()] == ["HTTP 400"]


def test_stops_when_the_server_is_gone(desk):
    with pytest.raises(SystemExit, match="model server"):
        desk.run("--models", GEMMA, script=[{"text": "One."}, {"exit": True}])
    assert [("broken" in a) for a in desk.answers()] == [False, True]       # the others keep both their tries


def test_stops_when_one_setup_keeps_breaking(desk):
    fine, broken = {"text": "Fine."}, {"status": 400, "error": "Unable to generate parser for this template."}
    with pytest.raises(SystemExit, match=f"{GEMMA}, setup C.*in a row"):
        desk.run("--models", GEMMA, script=[fine, fine, broken] * 3)
    assert [a["setup"] for a in desk.answers() if "broken" in a] == ["C"] * 3


def test_broken_answers_of_different_setups_are_not_in_a_row(desk):
    fine, broken = {"text": "Fine."}, {"status": 500, "error": "x"}
    assert desk.run("--models", GEMMA, script=[broken] * 3 + [fine] * 3 + [broken] * 3) == 0


def test_the_chat_opened_in_mid_run_stops_it(desk, monkeypatch, request):
    add_line = trial.add_line

    def open_the_chat(file, value):
        add_line(file, value)
        if "answer" in value:
            chat = socket.create_server(("127.0.0.1", desk.chat_port))
            request.addfinalizer(chat.close)

    monkeypatch.setattr(trial, "add_line", open_the_chat)
    with pytest.raises(SystemExit, match="the chat is running"):
        desk.run("--models", GEMMA)
    assert len(desk.answers()) == len(desk.asked()) == 1


def test_b_takes_what_the_search_for_a_gave(desk, monkeypatch):
    searched, search = [], trial.Projects.search

    async def count(self, project_id, texts, *rest):
        searched.append(texts[0])
        if texts[0] == ASKS["walrus"][0]:
            await asyncio.sleep(0.3)
        return await search(self, project_id, texts, *rest)

    monkeypatch.setattr(trial.Projects, "search", count)
    desk.ask(WALRUS)
    desk.run("--models", GEMMA, "--setups", "A", "B")
    assert searched.count(ASKS["walrus"][0]) == 1
    assert all(a["first_word_s"] >= 0.3 for a in desk.answers())     # the time it took counts for both


def test_c_gets_at_most_four_passages_for_a_search(desk):
    desk.ask({"filler": ("nothing of note", [], [])})
    desk.run("--models", GEMMA, "--setups", "A", "C", script=[
        {"text": "x"}, call("search_files", words="nothing of note"), {"text": "y"}])
    a, c = desk.answers()
    assert len(a["sources"]) > 4 and len(c["sources"]) == 4
    assert c["sources"] == a["sources"][:4]


def test_the_first_word_of_c_is_the_final_answers(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[{"text": "I look.", "calls": [["list_files", "{}"]], "wait": 0.5},
                             {"text": "Nineteen.", "wait": 0.5}])
    answer, = desk.answers()
    assert 0.5 <= answer["first_word_s"] <= answer["total_s"] - 0.5


def test_the_time_limit_is_for_all_steps_together(desk, monkeypatch):
    monkeypatch.setattr(trial, "ANSWER_S", 1.0)
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[{"calls": [["list_files", "{}"]], "wait": 0.4}] * 5)
    assert [a.get("broken") for a in desk.answers()] == ["time-out"] and len(desk.asked()) == 3


@pytest.mark.parametrize("text, looks", [
    ('<tool_call>{"name": "x"}', True), ("<|tool_call>call:read_file{path:x}", True), ("read_file(path='a.md')", True),
    ('{"name": "search_files", "arguments": {}}', True), ("<function=list_files>", True),
    ("The reader uses read_file to open it.", False), ("Nineteen hours [1].", False)])
def test_marks_an_answer_that_is_a_tool_call_in_plain_text(text, looks):
    assert bool(trial.PLAIN_CALL.search(text)) == looks


def test_stores_a_tool_call_in_plain_text_as_the_answer(desk):
    desk.ask(WALRUS)
    desk.run(*ONE_C, script=[{"text": "read_file(path='a.md')"}])
    answer, = desk.answers()
    assert answer["answer"] == "read_file(path='a.md')" and answer["looks_like_call"] is True


def test_git_removes_the_checkout_out_of_reach_of_ctrl_c(desk, monkeypatch):
    seen, run = {}, subprocess.run

    def watch(command, **how):
        if "worktree" in command:
            seen[command[command.index("worktree") + 1]] = how.get("start_new_session"), how.get("creationflags")
        return run(command, **{**how, "creationflags": 0})

    checks = sys.modules["check_project_search"]
    monkeypatch.setattr(checks.subprocess, "CREATE_NEW_PROCESS_GROUP", 512, raising=False)
    monkeypatch.setattr(checks.subprocess, "run", watch)
    desk.ask(WALRUS)
    desk.run("--models", GEMMA, "--setups", "A")
    assert seen["remove"] == (True, 512) and seen["add"] == (False, 0)


def test_the_official_run_has_a_folder_of_its_own(desk):
    desk.ask(ASKS, "test")
    desk.out = desk.tmp / "second"
    with pytest.raises(SystemExit, match="project-trial-official"):
        desk.run("--kind", "test")


def test_stops_after_three_broken_in_a_row(desk):
    with pytest.raises(SystemExit, match="in a row"):
        desk.run("--models", GEMMA, "--setups", "A", script=[{"status": 500, "error": "x"}] * 9)
    assert len(desk.answers()) == 3


def test_refuses_to_go_on_with_other_settings(desk):
    desk.ask(WALRUS)
    desk.run("--models", GEMMA, "--setups", "A")
    desk.brief.write_text("Another brief.", encoding="utf-8")
    with pytest.raises(SystemExit, match="other settings.*brief"):
        desk.run("--models", GEMMA, "--setups", "A")
    desk.brief.write_text(BRIEF, encoding="utf-8")
    with pytest.raises(SystemExit, match="other settings.*setups"):
        desk.run("--models", GEMMA)
    assert len(desk.asked()) == 1


@pytest.mark.parametrize("which", ["chat", "its server", "ours", "our second model"])
def test_refuses_when_a_port_is_in_use(desk, which):
    port = {"chat": desk.chat_port, "its server": desk.chat_server_port, "ours": trial.SERVER_PORT,
            "our second model": trial.FIRST_MODEL_PORT + 1}[which]
    with socket.create_server(("127.0.0.1", port)), pytest.raises(SystemExit, match="in use"):
        desk.run()
    assert not desk.out.exists()


@pytest.mark.parametrize("used", [1537, None])
def test_refuses_a_graphics_card_that_is_in_use_or_unreadable(desk, used):
    desk.gpu(used)
    with pytest.raises(SystemExit, match="graphics card"):
        desk.run()
    assert not desk.out.exists()


def test_cleans_up_after_an_error(desk, monkeypatch):
    async def fail(self, *args):
        assert psutil.Process().children(recursive=True) and list(desk.temp.iterdir())
        raise SystemExit("the disk is full")

    monkeypatch.setattr(trial.Trial, "answer", fail)
    with pytest.raises(SystemExit, match="disk is full"):
        desk.run()


def test_refuses_a_project_that_is_sent_whole(desk, tmp_path):
    small = tmp_path / "small"
    (small / "docs").mkdir(parents=True)
    (small / "docs/walrus.md").write_text("The walrus sleeps.\n", encoding="utf-8")
    git(tmp_path, "init", "-q", str(small))
    git(small, "add", "-A")
    git(small, "commit", "-qm", "files")
    desk.repo = small
    desk.ask(WALRUS)
    with pytest.raises(SystemExit, match="whole"):
        desk.run()
    assert desk.asked() == []


def test_refuses_to_write_into_a_repo(desk):
    desk.out = desk.repo / "out"
    with pytest.raises(SystemExit, match="outside"):
        desk.run()
    assert not desk.out.exists()


def test_refuses_a_brief_that_the_page_would_not_take(desk):
    desk.brief.write_text("x" * 4001, encoding="utf-8")
    with pytest.raises(SystemExit, match="4,?000"):
        desk.run()


@pytest.mark.parametrize("part", [("--models", GEMMA), ("--setups", "A", "C")])
def test_the_test_questions_run_only_in_full(desk, part, capsys):
    desk.ask(ASKS, "test")
    with pytest.raises(SystemExit):
        desk.run("--kind", "test", *part)
    assert "all setups and both models" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="26"):
        desk.run("--kind", "test")
    with pytest.raises(SystemExit, match="no practice questions"):
        desk.run()


# -- blind and score -------------------------------------------------------------------


TEST_ASKS = {f"q{n:02}": (f"Question {n}?", ["docs/walrus.md"] if n <= 20 else [], ["nineteen"] if n <= 20 else [])
             for n in range(1, 27)}


def finished(folder, right, kind="test", broken=()):
    """A folder as a full run leaves it. `right` is how many right answers each (model, setup) gets when scored."""
    folder.mkdir()
    text = questions("abc", TEST_ASKS, kind).encode()
    (folder / "questions.toml").write_bytes(text)
    settings = {"kind": kind, "models": list(trial.MODELS), "setups": list("ABC"), "questions": trial.digest(text),
                "shared_names": []}
    lines = [{"settings": settings}]
    scores = {}
    for model in trial.MODELS:
        for index, name in enumerate(TEST_ASKS):
            for setup in "ABC":
                one = {"model": model, "setup": setup, "question": name, "again": False}
                if (model, setup, name) in broken:
                    lines += [{**one, "broken": "time-out"}, {**one, "again": True, "broken": "time-out"}]
                    continue
                n = 9 if setup == "C" else 2
                lines.append({**one, "answer": f"# It is {name} [{n}], not [99].", "cited": [n], "label": "files",
                              "sources": [{"n": n, "place": "p", "path": "docs/walrus.md", "first_line": 1,
                                           "last_line": 3}],
                              "steps": [], "tokens_read": 1000 + index, "tokens_sent": 5, "tokens_written": 7,
                              "first_word_s": 1.5, "total_s": 4.25, "stopped": "stop"})
                scores[model, setup, name] = index < right.get((model, setup), 10)
    (folder / "answers.jsonl").write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    return scores


def score(folder, scores, change=lambda rows: rows):
    trial.main(["blind", str(folder)])
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    rows = []
    for number, one in key.items():
        right = scores[one["model"], one["setup"], one["question"]]
        answerable = bool(TEST_ASKS[one["question"]][1])
        rows.append([number, "yes" if right and answerable else "no", "yes" if right and not answerable else "no"])
    file = folder / "scores.csv"
    file.write_text("number,facts,declined\n" + "".join(",".join(row) + "\n" for row in change(rows)),
                    encoding="utf-8")
    trial.main(["score", str(folder), str(file)])
    return (folder / "result.md").read_text(encoding="utf-8")


def test_blind_shows_no_setup_or_model(tmp_path):
    folder = tmp_path / "out"
    finished(folder, {}, broken=[(GEMMA, "A", "q01")])
    trial.main(["blind", str(folder)])

    text = (folder / "to_score.md").read_text(encoding="utf-8")
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    assert list(key) == [str(n) for n in range(1, 156)]
    assert {"model": GEMMA, "setup": "A", "question": "q01"} not in key.values()
    assert [one["question"] for one in key.values()] != sorted(one["question"] for one in key.values())
    for word in (GEMMA, QWEN, "gemma", "qwen", "setup", "[2]", "[9]", "[99", "4.25", "1.5", "tokens",
                 "time-out", "q01\n"):
        assert word not in text, word
    blocks = {block.split("\n", 1)[0]: block.split("\n", 1)[1].strip() for block in text.split("\n## ")[1:]}
    same = [blocks[n] for n, one in key.items() if one["question"] == "q02"]
    assert len(same) == 6 and len(set(same)) == 1
    assert "Question 2?" in same[0] and "- nineteen" in same[0] and "> # It is q02 [docs/walrus.md]" in same[0]

    with pytest.raises(SystemExit, match="key.json"):       # another order would no longer fit the scores
        trial.main(["blind", str(folder)])


def test_blind_waits_for_all_answers(tmp_path):
    folder = tmp_path / "out"
    finished(folder, {})
    lines = (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines(keepends=True)
    (folder / "answers.jsonl").write_text("".join(lines[:-2]), encoding="utf-8")
    with pytest.raises(SystemExit, match="2 answers"):
        trial.main(["blind", str(folder)])


def test_a_run_does_not_go_on_after_blind(desk):
    desk.ask(WALRUS)
    desk.run("--models", GEMMA, "--setups", "A", script=[{"status": 500, "error": "x"}])
    desk.patch.setattr(trial, "is_over", lambda tries: True)
    trial.main(["blind", str(desk.out)])
    with pytest.raises(SystemExit, match="key.json"):
        desk.run("--models", GEMMA, "--setups", "A")


@pytest.mark.parametrize("right, says, not_says", [
    ({(GEMMA, "C"): 16}, [f"H is rejected: C beats A on {GEMMA}."], ["H holds"]),
    ({(GEMMA, "C"): 15}, ["H holds", f"{GEMMA}: no clear difference", f"{QWEN}: no clear difference"], ["rejected"]),
    ({(QWEN, "A"): 16}, ["H holds", f"{QWEN}: A was clearly better", f"{GEMMA}: no clear difference"], ["rejected"]),
    ({(GEMMA, "A"): 24, (QWEN, "C"): 22}, [f"H is rejected: C beats A on {QWEN}."], ["H holds"]),
    ({(QWEN, "B"): 16}, [f"{QWEN}: B beats A", f"{GEMMA}: no clear difference"], ["rejected"]),
])
def test_the_rule_at_its_border(tmp_path, right, says, not_says, capsys):
    folder = tmp_path / "out"
    result = score(folder, finished(folder, right))
    assert all(word in result for word in says), result
    assert not any(word in result for word in not_says), result
    assert result in capsys.readouterr().out


def broke(setup, count, model=GEMMA):
    return [(model, setup, f"q{26 - n:02}") for n in range(count)]      # the last ones, which are not right anyway


@pytest.mark.parametrize("right, broken, says, not_says", [
    ({}, broke("C", 6), ["There is no verdict on H", f"{GEMMA}: no verdict, 6 answers are missing (A 0, C 6)",
                         f"{QWEN}: no clear difference"], ["H holds", "rejected"]),
    ({}, broke("C", 5), ["H holds", f"{GEMMA}: no clear difference"], ["no verdict"]),
    ({(GEMMA, "C"): 16}, broke("A", 1), ["There is no verdict on H", "1 answer is missing (A 1, C 0)"], ["rejected"]),
    ({(GEMMA, "C"): 17}, broke("A", 1), [f"H is rejected: C beats A on {GEMMA}."], ["no verdict on H"]),
    ({(QWEN, "C"): 16}, broke("C", 6), [f"H is rejected: C beats A on {QWEN}.", f"{GEMMA}: no verdict, 6"], ["holds"]),
    ({(GEMMA, "A"): 16}, broke("C", 1), ["H holds", f"{GEMMA}: no verdict, 1 answer is missing"], ["clearly better"]),
    ({(GEMMA, "B"): 15}, broke("B", 1), ["H holds", f"{GEMMA}: no verdict, 1 answer is missing (B 1, A 0)"], []),
])
def test_no_verdict_that_broken_answers_could_change(tmp_path, right, broken, says, not_says):
    folder = tmp_path / "out"
    result = score(folder, finished(folder, right, broken=broken))
    assert all(word in result for word in says), result
    assert not any(word in result for word in not_says), result


def test_the_result_counts_tool_calls_in_plain_text(tmp_path):
    folder = tmp_path / "out"
    scores = finished(folder, {})
    file = folder / "answers.jsonl"
    lines = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
    for line in [line for line in lines[1:] if line["setup"] == "C" and line["model"] == QWEN][:3]:
        line["looks_like_call"] = True
    file.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    assert f"tool call written as plain text: {GEMMA} 0, {QWEN} 3." in score(folder, scores)


def test_the_table_counts_right_wrong_declined_and_broken(tmp_path):
    folder = tmp_path / "out"
    scores = finished(folder, {(GEMMA, "A"): 26}, broken=[(GEMMA, "A", "q03")])

    def decline_one(rows):
        key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
        for row in rows:
            if key[row[0]] == {"model": GEMMA, "setup": "A", "question": "q05"}:
                row[1:] = ["No", "YES "]
        return rows

    result = score(folder, scores, decline_one)
    assert f"| {GEMMA} | A | 24 | 0 | 1 | 1 | 1.5 | 4.2 | 1,013 |" in result
    assert f"| {QWEN} | C | 10 | 16 | 0 | 0 | 1.5 | 4.2 | 1,012 |" in result
    assert "1 answer was asked again" in result and "1 stayed broken" in result


def test_facts_without_the_right_file_are_wrong():
    question = {"files": ["README.md", "docs/walrus.md"]}

    def judged(text, cited=(), facts=True, declined=False, files=question["files"], shared=()):
        record = {"answer": text, "cited": [1] if cited else [], "sources": [{"n": 1, "path": p} for p in cited]}
        return trial.judge({"files": files}, record, facts, declined, set(shared))

    assert judged("Yes.") == "wrong" and judged("Yes.", ["docs/other.md"]) == "wrong"
    assert judged("Yes [1].", ["docs/walrus.md"]) == "right"
    assert judged("Yes [1].", ["docs/walrus.md"], facts=False) == "wrong"
    assert judged("It is in `docs\\walrus.md`.") == judged("See walrus.md.") == "right"
    assert judged("See harbour/docs/walrus.md") == "right"
    assert judged("See README.md.") == judged("(./README.md)") == "right"
    assert judged("See filler/README.md.") == judged("See walrus.md.bak") == judged("See my-walrus.md") == "wrong"
    assert judged("See README.md", files=["a/README.md"], shared=["readme.md"]) == "wrong"
    assert judged("See a/README.md", files=["a/README.md"], shared=["readme.md"]) == "right"
    assert judged("No.", facts=False, declined=True) == "declined"
    assert judged("No.", files=[], facts=False, declined=True) == "right"
    assert judged("It is 7.", files=[], facts=True) == "wrong"


@pytest.mark.parametrize("change, says", [
    (lambda rows: rows[1:], "not scored"), (lambda rows: [*rows, rows[0]], "twice"),
    (lambda rows: [["999", "yes", "no"], *rows], "no answer 999"),
    (lambda rows: [[rows[0][0], "", "no"], *rows[1:]], "yes or no")])
def test_refuses_scores_that_do_not_fit(tmp_path, change, says):
    folder = tmp_path / "out"
    scores = finished(folder, {})
    with pytest.raises(SystemExit, match=says):
        score(folder, scores, change)
    assert not (folder / "result.md").exists()


def test_practice_gives_no_verdict(tmp_path):
    folder = tmp_path / "out"
    result = score(folder, finished(folder, {(GEMMA, "C"): 26}, kind="practice"))
    assert "no verdict" in result and "rejected" not in result and f"| {GEMMA} | C | 26 |" in result
