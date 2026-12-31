import hashlib
import io
import json
import os
import pickle
import stat
import struct
from pathlib import Path

import httpx
import pytest

from assistant import vault
from assistant.__main__ import main
from assistant.runlog import RunLog, read_run

COMMIT = "a" * 40
SAFE_TEMPLATE = "{% for m in messages %}<|{{ m['role'] }}|>{{ m['content'] }}{% endfor %}"
EVIL_TEMPLATE = "{{ ''.__class__.__mro__[1].__subclasses__() }}"


def gguf(template: str = SAFE_TEMPLATE) -> bytes:
    def string(text: str) -> bytes:
        raw = text.encode()
        return struct.pack("<Q", len(raw)) + raw
    kvs = [
        string("general.architecture") + struct.pack("<I", 8) + string("gemma4"),
        # an array of strings, like tokenizer.ggml.tokens, which the reader must skip
        string("tokenizer.ggml.tokens") + struct.pack("<IIQ", 9, 8, 3) + string("a") + string("b") + string("c"),
        string("general.file_type") + struct.pack("<I", 4) + struct.pack("<I", 15),
        string("tokenizer.chat_template") + struct.pack("<I", 8) + string(template),
    ]
    return b"GGUF" + struct.pack("<IQQ", 3, 0, len(kvs)) + b"".join(kvs) + b"\0" * 64


def safetensors() -> bytes:
    header = json.dumps({"w": {"dtype": "F32", "shape": [2], "data_offsets": [0, 8]}}).encode()
    return struct.pack("<Q", len(header)) + header + b"\0" * 8


def hub(files: dict[str, bytes], *, seen: list | None = None, tamper: str = "", license_="apache-2.0"):
    """A fake Hugging Face: the revision API plus resolve URLs for `files`."""
    seen = [] if seen is None else seen

    def handler(request: httpx.Request):
        seen.append(request.url.path)
        if request.url.path.startswith("/api/models/"):
            siblings = []
            for name, data in files.items():
                entry = {"rfilename": name, "size": len(data)}
                if name.endswith((".gguf", ".safetensors", ".bin")):
                    entry["lfs"] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
                siblings.append(entry)
            return httpx.Response(200, json={"sha": COMMIT, "cardData": {"license": license_}, "siblings": siblings})
        name = request.url.path.split(f"/resolve/{COMMIT}/", 1)[1]
        data = files[name]
        if name == tamper:
            data = data[:-1] + b"X"
        return httpx.Response(200, content=data)
    return httpx.MockTransport(handler)


def test_add_pins_commit_checks_hashes_and_refuses_pickle(tmp_path):
    files = {"model-Q4_K_M.gguf": gguf(), "model-Q8_0.gguf": gguf(), "LICENSE": b"Apache 2.0",
             "pytorch_model.bin": pickle.dumps({"w": 1}), "modeling_evil.py": b"import os"}
    seen = []
    log = RunLog(tmp_path / "runs")
    result = vault.add(tmp_path / "v", "google/gemma-4-E4B-it-GGUF", log, include=["*Q4_K_M.gguf"],
                       transport=hub(files, seen=seen))

    outcomes = {f.path: f.outcome for f in result.files}
    assert outcomes == {"model-Q4_K_M.gguf": "downloaded", "model-Q8_0.gguf": "skipped", "LICENSE": "downloaded",
                        "pytorch_model.bin": "not_allowed", "modeling_evil.py": "not_allowed"}
    assert result.ok and result.revision == COMMIT and result.license == "apache-2.0"
    assert not any(p.endswith((".bin", ".py", "Q8_0.gguf")) for p in seen)   # never requested
    assert all(f"/resolve/{COMMIT}/" in p for p in seen if "/resolve/" in p)    # pinned, never main

    folder = tmp_path / "v" / "google" / "gemma-4-E4B-it-GGUF"
    assert not stat.S_IMODE((folder / "model-Q4_K_M.gguf").stat().st_mode) & stat.S_IWUSR
    entry = vault.read_manifest(tmp_path / "v")["models"]["google/gemma-4-E4B-it-GGUF"]
    assert entry["revision"] == COMMIT and set(entry["files"]) == {"model-Q4_K_M.gguf", "LICENSE"}
    assert entry["files"]["model-Q4_K_M.gguf"]["sha256"] == hashlib.sha256(files["model-Q4_K_M.gguf"]).hexdigest()
    assert {s["file"] for s in read_run(log.path) if s["event"] == "step"} == {"model-Q4_K_M.gguf", "LICENSE"}


def test_hash_mismatch_is_deleted_and_not_recorded(tmp_path):
    files = {"model.gguf": gguf()}
    result = vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=hub(files, tamper="model.gguf"))
    assert [f.outcome for f in result.files] == ["hash_mismatch"] and not result.ok
    assert not list((tmp_path / "v").rglob("*.gguf*")) and vault.read_manifest(tmp_path / "v")["models"] == {}


def test_evil_chat_template_is_refused(tmp_path):
    files = {"model.gguf": gguf(EVIL_TEMPLATE)}
    result = vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=hub(files))
    (check,) = result.files
    assert check.outcome == "refused" and "__class__" in check.detail and not result.ok
    assert not list((tmp_path / "v").rglob("*.gguf*"))


def test_pickle_renamed_to_safetensors_is_refused(tmp_path):
    files = {"model.safetensors": pickle.dumps({"w": 1}) + b"\0" * 32}
    result = vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=hub(files))
    assert result.files[0].outcome == "refused" and "safetensors" in result.files[0].detail


def test_repo_with_only_pickle_weights_is_refused(tmp_path):
    with pytest.raises(vault.VaultError, match="no safetensors or GGUF"):
        vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"),
                  transport=hub({"pytorch_model.bin": pickle.dumps(1), "config.json": b"{}"}))


def test_verify_catches_one_changed_byte_and_extra_files(tmp_path):
    root = tmp_path / "v"
    vault.add(root, "Qwen/Qwen3.5-9B", RunLog(tmp_path / "runs"),
              transport=hub({"model.safetensors": safetensors(), "config.json": b"{}"}))
    assert {c.outcome for c in vault.verify(root)["Qwen/Qwen3.5-9B"]} == {"ok"}

    weights = root / "Qwen" / "Qwen3.5-9B" / "model.safetensors"
    weights.chmod(stat.S_IRUSR | stat.S_IWUSR)
    data = bytearray(weights.read_bytes())
    data[-1] ^= 1
    weights.write_bytes(bytes(data))
    (weights.parent / "notes.txt").write_text("hi")
    checks = {c.path: c.outcome for c in vault.verify(root)["Qwen/Qwen3.5-9B"]}
    assert checks == {"model.safetensors": "changed", "config.json": "ok", "notes.txt": "unrecorded"}
    with pytest.raises(vault.VaultError, match="not in the vault"):
        vault.verify(root, names=["nope/nope"])


def test_import_lm_studio_folder(tmp_path):
    source = tmp_path / "lmstudio" / "google" / "gemma-4-E4B-it-qat-q4_0-gguf"
    source.mkdir(parents=True)
    (source / "gemma-4-e4b-it-qat-q4_0.gguf").write_bytes(gguf())
    (source / "stray.pt").write_bytes(pickle.dumps(1))
    root = tmp_path / "v"
    result = vault.import_local(root, source, "google/gemma-4-E4B-it-qat-q4_0-gguf", RunLog(tmp_path / "runs"),
                                license_="apache-2.0")
    assert {f.path: f.outcome for f in result.files} == {"gemma-4-e4b-it-qat-q4_0.gguf": "imported",
                                                        "stray.pt": "not_allowed"}
    assert (source / "gemma-4-e4b-it-qat-q4_0.gguf").exists()   # copied, not moved, by default
    entry = vault.read_manifest(root)["models"]["google/gemma-4-E4B-it-qat-q4_0-gguf"]
    assert entry["source"] == "import" and entry["license"] == "apache-2.0"
    assert {c.outcome for c in vault.verify(root)["google/gemma-4-E4B-it-qat-q4_0-gguf"]} == {"ok"}


def test_gguf_metadata_and_flags():
    assert vault.template_flags(SAFE_TEMPLATE) == []
    assert "__class__" in vault.template_flags(EVIL_TEMPLATE)
    assert vault.template_flags("{% set x = cycler.__init__.__globals__.os.popen('id') %}")


@pytest.mark.parametrize("name, kind", [
    ("model-00001-of-00004.safetensors", "weight"), ("x.gguf", "weight"), ("tokenizer.json", "side"),
    ("tokenizer.model", "side"), ("LICENSE", "side"), ("chat_template.jinja", "side"),
    ("pytorch_model.bin", "refused"), ("x.pt", "refused"), ("modeling.py", "refused"), ("weird.dat", "refused"),
])
def test_classify(name, kind):
    assert vault.classify(name) == kind


def test_bad_model_names_are_refused(tmp_path):
    for name in ("nopublisher", "a/b/c", "../x"):
        with pytest.raises(vault.VaultError):
            vault.model_dir(tmp_path, name)


def test_cli_scan_list_and_verify(tmp_path, capsys):
    root = tmp_path / "v"
    config = tmp_path / "assistant.toml"
    config.write_text(f'''
[assistant]
runs_dir = "{(tmp_path / 'runs').as_posix()}"
vault_dir = "{root.as_posix()}"
[tiers.local]
kind = "local"
base_url = "http://localhost/v1"
model = "m"
''', encoding="utf-8")
    good, bad = tmp_path / "good.gguf", tmp_path / "bad.gguf"
    good.write_bytes(gguf())
    bad.write_bytes(gguf(EVIL_TEMPLATE))
    assert main(["--config", str(config), "vault", "scan", str(good)]) == 0
    assert main(["--config", str(config), "vault", "scan", str(bad)]) == 1
    assert "REFUSED" in capsys.readouterr().out

    vault.add(root, "a/b", RunLog(tmp_path / "runs"), transport=hub({"m.gguf": gguf()}))
    assert main(["--config", str(config), "vault", "list"]) == 0
    assert "a/b" in capsys.readouterr().out
    assert main(["--config", str(config), "vault", "verify"]) == 0
    weights = root / "a" / "b" / "m.gguf"
    weights.chmod(stat.S_IRUSR | stat.S_IWUSR)
    assert main(["--config", str(config), "vault", "verify", "a/b"]) == 1
    assert "writable" in capsys.readouterr().out


def test_unreachable_hub_is_a_clean_error(tmp_path):
    def fail(request):
        raise httpx.ConnectError("no route")
    with pytest.raises(vault.VaultError, match="cannot reach Hugging Face"):
        vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=httpx.MockTransport(fail))


def write_picks(tmp_path, text):
    path = tmp_path / "vault.toml"
    path.write_text(text, encoding="utf-8")
    return path


PICKS = f'''
[[model]]
name = "lmstudio-community/Qwen3.5-9B-GGUF"
revision = "{COMMIT}"
include = ["*Q4_K_M.gguf"]
why = "backup tier"
'''


def test_sync_stores_only_picks_and_never_deletes(tmp_path):
    root = tmp_path / "v"
    files = {"Qwen3.5-9B-Q4_K_M.gguf": gguf(), "Qwen3.5-9B-Q8_0.gguf": gguf()}
    # a model stored earlier that is no longer picked
    vault.add(root, "old/model", RunLog(tmp_path / "runs"), transport=hub({"m.gguf": gguf()}))
    picks = vault.load_picks(write_picks(tmp_path, PICKS))
    assert vault.plan(root, picks) == [("lmstudio-community/Qwen3.5-9B-GGUF", "to add"), ("old/model", "not picked")]

    seen = []
    (result,) = vault.sync(root, picks, RunLog(tmp_path / "runs"), transport=hub(files, seen=seen))
    assert result.ok and {f.path: f.outcome for f in result.files}["Qwen3.5-9B-Q8_0.gguf"] == "skipped"
    stored = vault.read_manifest(root)["models"]
    assert set(stored) == {"lmstudio-community/Qwen3.5-9B-GGUF", "old/model"}   # nothing deleted
    assert stored["lmstudio-community/Qwen3.5-9B-GGUF"]["why"] == "backup tier"
    assert vault.plan(root, picks)[0] == ("lmstudio-community/Qwen3.5-9B-GGUF", "stored")
    assert vault.sync(root, picks, RunLog(tmp_path / "runs"), transport=hub(files)) == []   # already stored

    with pytest.raises(vault.VaultError, match="not picked"):
        vault.sync(root, picks, RunLog(tmp_path / "runs"), only=["google/other"], transport=hub(files))


def test_newer_pinned_revision_is_planned_as_update(tmp_path):
    root = tmp_path / "v"
    picks = vault.load_picks(write_picks(tmp_path, PICKS))
    vault.sync(root, picks, RunLog(tmp_path / "runs"), transport=hub({"x-Q4_K_M.gguf": gguf()}))
    newer = vault.load_picks(write_picks(tmp_path, PICKS.replace(COMMIT, "b" * 40)))
    assert vault.plan(root, newer) == [("lmstudio-community/Qwen3.5-9B-GGUF", "to update")]


@pytest.mark.parametrize("change, message", [
    ('revision = "main"', "40-character commit"),
    ('why = ""', "say why"),
    ('source = "torrent"', "source must be"),
])
def test_bad_picks_are_rejected(tmp_path, change, message):
    key = change.split(" = ")[0]
    lines = [line for line in PICKS.strip().splitlines() if not line.startswith(key)]
    with pytest.raises(vault.VaultError, match=message):
        vault.load_picks(write_picks(tmp_path, "\n".join(lines + [change])))


def test_import_pick_needs_path_and_license(tmp_path):
    with pytest.raises(vault.VaultError, match="path and license"):
        vault.load_picks(write_picks(tmp_path, '[[model]]\nname = "a/b"\nsource = "import"\nwhy = "x"\n'))
    with pytest.raises(vault.VaultError, match="picked twice"):
        vault.load_picks(write_picks(tmp_path, PICKS + PICKS))


def test_shipped_vault_toml_is_valid():
    """Only Van picks models for vault.toml; this checks the file is well formed, whatever it holds."""
    from pathlib import Path
    picks = vault.load_picks(Path(__file__).resolve().parent.parent / "vault.toml")
    assert isinstance(picks, list)


# ---------- picks added by hand ----------

HEADER = "# Van's picks. Keep this comment.\n"


def hand_pick(**changes):
    fields = dict(name="google/gemma-4-E4B-it-GGUF", why="default tier", revision=COMMIT, include=["*Q4_K_M.gguf"])
    return vault.Pick(**{**fields, **changes})


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"])
def test_append_pick_roundtrip(tmp_path, newline):
    path = tmp_path / "vault.toml"
    before = (HEADER + PICKS).encode().replace(b"\n", newline)
    path.write_bytes(before)
    why = 'bench "run" \\ é 模型'
    vault.append_pick(path, hand_pick(why=why))
    after = path.read_bytes()
    assert after.startswith(before) and b"# added by hand " in after
    if newline == b"\r\n":
        assert after.count(b"\n") == after.count(b"\r\n")
    first, second = vault.load_picks(path)
    assert first.name == "lmstudio-community/Qwen3.5-9B-GGUF"
    assert second == hand_pick(why=why)
    assert list(tmp_path.iterdir()) == [path]


def test_append_pick_keeps_windows_path_and_missing_final_newline(tmp_path):
    path = tmp_path / "vault.toml"
    path.write_bytes(HEADER.encode().rstrip())
    pick = vault.Pick(name="a/b", why="x", source="import", path="C:\\Users\\van c\\models\\new", license="mit")
    vault.append_pick(path, pick)
    assert path.read_bytes().startswith(HEADER.encode().rstrip() + b"\n")
    assert vault.load_picks(path) == [pick]


@pytest.mark.parametrize("name", ["lmstudio-community/Qwen3.5-9B-GGUF", "LMStudio-Community/qwen3.5-9b-gguf"])
def test_append_pick_refuses_duplicate(tmp_path, name):
    path = write_picks(tmp_path, PICKS)
    before = path.read_bytes()
    with pytest.raises(vault.VaultError, match="already picked"):
        vault.append_pick(path, hand_pick(name=name))
    assert path.read_bytes() == before


@pytest.mark.parametrize("existing, changes, message", [
    ("model = []\n", {}, "would not load"),
    ("not toml [", {}, "cannot be read"),
    ("", {"why": "one\ntwo"}, "control character"),
    ("", {"include": ["a\x1b*"]}, "control character"),
])
def test_append_pick_leaves_the_file_alone_when_it_refuses(tmp_path, existing, changes, message):
    path = write_picks(tmp_path, existing)
    before = path.read_bytes()
    with pytest.raises(vault.VaultError, match=message):
        vault.append_pick(path, hand_pick(**changes))
    assert path.read_bytes() == before and list(tmp_path.iterdir()) == [path]


class Stdin:
    def __init__(self, tty):
        self.tty = tty

    def isatty(self):
        return self.tty


class Screen(io.StringIO):
    def __init__(self, tty=True):
        super().__init__()
        self.tty = tty

    def isatty(self):
        return self.tty


def test_confirm_pick_refuses_without_tty(capsys):
    def ask(prompt):
        raise AssertionError("asked without a keyboard")
    assert vault.confirm_pick("summary", stdin=Stdin(False), ask=ask) is False
    assert "vault add needs you at the keyboard" in capsys.readouterr().out


@pytest.mark.parametrize("answer, expected", [("y", True), (" YES ", True), ("", False), ("n", False)])
def test_confirm_pick_yes_and_no(answer, expected):
    prompts, screen = [], Screen()

    def ask(prompt):
        prompts.append(prompt)
        return answer
    assert vault.confirm_pick("summary", stdin=Stdin(True), ask=ask, stdout=screen) is expected
    assert prompts == ["Add this pick to vault.toml and download it? [y/N] "]
    assert "summary" in screen.getvalue()


@pytest.mark.parametrize("screen", [Screen(tty=False), None])
def test_confirm_pick_refuses_when_the_question_would_not_be_seen(screen, monkeypatch, capsys):
    def ask(prompt):
        raise AssertionError("asked a question nobody can see")
    monkeypatch.setattr("sys.stdout", screen)
    assert vault.confirm_pick("summary", stdin=Stdin(True), ask=ask) is False
    monkeypatch.undo()
    assert "needs you at the keyboard" in capsys.readouterr().err


def test_confirm_pick_end_of_input_is_no():
    def ask(prompt):
        raise EOFError
    assert vault.confirm_pick("summary", stdin=Stdin(True), ask=ask, stdout=Screen()) is False


@pytest.mark.parametrize("repo, slug", [
    ("lmstudio-community/Qwen3.5-9B-GGUF", "qwen3.5-9b"),
    ("a/_My_Model (v2)-gguf", "my-model--v2-"),
    ("a/" + "x" * 80, "x" * 48),
    ("a/___", ""),
])
def test_card_slug(repo, slug):
    assert vault.card_slug(repo) == slug


# ---------- one model out of a folder, and work that is stopped ----------

def model_folder(tmp_path):
    source = tmp_path / "models" / "acme" / "Foo-GGUF"
    (source / "sub").mkdir(parents=True)
    for name in ("foo-Q4_K_M.gguf", "foo-Q8_0.gguf", "sub/foo-Q2_K.gguf"):
        (source / name).write_bytes(gguf())
    for name in ("README.md", "sub/config.json"):
        (source / name).write_bytes(b"{}")
    return source


def test_import_with_include_takes_one_model_and_the_side_files_next_to_it(tmp_path):
    source, root = model_folder(tmp_path), tmp_path / "v"
    wanted = ["README.md", "foo-Q4_K_M.gguf"]
    # sorted, because Windows orders paths without regard to case
    assert sorted(name for name, _ in vault.preview_folder(source, ["*Q4_K_M.gguf"])) == wanted
    assert len(vault.preview_folder(source)) == 5
    pick = vault.Pick("acme/Foo-GGUF", "w", "import", include=["*Q4_K_M.gguf"], path=source.as_posix(), license="mit")
    (result,) = vault.sync(root, [pick], RunLog(tmp_path / "runs"))
    assert result.ok and sorted(vault.read_manifest(root)["models"]["acme/Foo-GGUF"]["files"]) == wanted
    assert {c.outcome for c in vault.verify(root)["acme/Foo-GGUF"]} == {"ok"}
    with pytest.raises(vault.NoWeights, match="check include"):
        vault.preview_folder(source, ["*nope*"])


@pytest.mark.parametrize("step", ["copying", "checking", "downloading"])
def test_a_stopped_job_leaves_no_half_file(tmp_path, step):
    root, log = tmp_path / "v", RunLog(tmp_path / "runs")

    def watch(name, count):
        if name == step and count:
            raise vault.Stopped
    with pytest.raises(vault.Stopped):
        if step == "downloading":
            vault.add(root, "a/b", log, transport=hub({"m.gguf": gguf()}), watch=watch)
        else:
            vault.import_local(root, model_folder(tmp_path), "a/b", log, include=["*Q4*"], watch=watch)
    assert [path for path in root.rglob("*") if path.is_file() and path.name != "README.md"] == []


def test_watch_gets_every_byte(tmp_path):
    seen = {}

    def watch(name, count):
        seen[name] = seen.get(name, 0) + count
    data = gguf()
    vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=hub({"m.gguf": data}), watch=watch)
    assert seen == {"downloading": len(data), "checking": len(data)}


@pytest.mark.parametrize("name", ["..\\..\\x.json", "C:x.json", "a.gguf:x.json"])
def test_names_that_windows_reads_as_another_place_are_not_downloaded(tmp_path, name):
    seen = []
    result = vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"),
                       transport=hub({"m.gguf": gguf(), name: b"{}"}, seen=seen))
    assert result.ok and {c.path: c.outcome for c in result.files}[name] == "not_allowed"
    assert len(seen) == 2


def test_a_pick_is_taken_back_only_from_the_file_it_was_added_to(tmp_path):
    path = tmp_path / "vault.toml"
    path.write_bytes(b"# mine\n")      # as bytes, because Windows writes text with its own line ends
    before, after = vault.append_pick(path, vault.Pick("a/b", "w", revision=COMMIT))
    assert vault.take_back_pick(path, before, after) and path.read_bytes() == b"# mine\n"
    before, after = vault.append_pick(path, vault.Pick("a/b", "w", revision=COMMIT))
    path.write_bytes(after + b"# more\n")
    assert not vault.take_back_pick(path, before, after) and path.read_bytes() == after + b"# more\n"
    assert [p.name for p in tmp_path.iterdir()] == ["vault.toml"]


ODD = ["CON.json", "NUL.txt", "sub/aux", "com1.md", "nul .txt", "x?.txt", "a<b.json", "a.txt.", "sub /a.txt", "sub./a.txt",
       'a"b.txt', "a|b.txt", "a*.txt"]


@pytest.mark.parametrize("name", ODD)
def test_names_windows_cannot_store_are_not_downloaded(tmp_path, name):
    seen = []
    name = name if "." in name.rpartition("/")[2].strip(".") else name + ".json"
    result = vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"),
                       transport=hub({"m.gguf": gguf(), "console.txt": b"ok", name: b"{}"}, seen=seen))
    assert result.ok and {c.path: c.outcome for c in result.files} == {
        "m.gguf": "downloaded", "console.txt": "downloaded", name: "not_allowed"}
    assert len(seen) == 3


@pytest.mark.skipif(os.name == "nt", reason="Windows cannot hold these files")
@pytest.mark.parametrize("name", ["CON.json", "x?.txt", "a\\b.txt", "sub./a.txt"])
def test_names_windows_cannot_store_are_not_imported(tmp_path, name):
    source = tmp_path / "from"
    (source / name).parent.mkdir(parents=True)
    (source / name).write_bytes(b"{}")
    (source / "m.gguf").write_bytes(gguf())
    result = vault.import_local(tmp_path / "v", source, "a/b", RunLog(tmp_path / "runs"))
    assert result.ok and {c.path: c.outcome for c in result.files} == {"m.gguf": "imported", name: "not_allowed"}


def test_a_refused_rename_or_delete_is_tried_again(tmp_path, monkeypatch):
    """As Windows does while a virus scanner holds the file."""
    refusals = {"replace": 2, "unlink": 2}
    monkeypatch.setattr(vault, "RETRY_S", (0, 0, 0))
    for name in refusals:
        def held(path, *args, _name=name, _real=getattr(Path, name), **kwargs):
            if refusals[_name]:
                refusals[_name] -= 1
                raise PermissionError(13, "held")
            return _real(path, *args, **kwargs)
        monkeypatch.setattr(Path, name, held)
    assert vault.add(tmp_path / "v", "a/b", RunLog(tmp_path / "runs"), transport=hub({"m.gguf": gguf()})).ok
    assert refusals["replace"] == 0
    refusals["unlink"] = 2
    vault.remove_file(tmp_path / "v" / "a" / "b" / "m.gguf")
    assert [p.name for p in (tmp_path / "v").rglob("*") if p.is_file()] == ["manifest.json"]
    refusals["replace"] = 100
    with pytest.raises(PermissionError):
        vault.write_manifest(tmp_path / "v", {"models": {}})
