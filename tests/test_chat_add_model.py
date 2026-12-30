"""Adding a model from the page: what is offered, what is refused, and what a stopped or failed add leaves."""
import asyncio
import errno
import hashlib
import os
import shutil
import stat
import struct
import threading
import time
from pathlib import PurePath
from types import SimpleNamespace

import httpx
import pytest

from assistant import vault
from assistant.cards import load_cards
from assistant.chat import add_model, model_files
from assistant.chat import engine as chat_engine
from assistant.chat.add_model import Adder, Places
from assistant.chat.engine import Engine, Refused
from assistant.chat.models import find_models
from assistant.chat.server import ModelsNotChanged, ServerError
from assistant.chat.store import Store
from assistant.config import ChatSettings
from test_vault import COMMIT, EVIL_TEMPLATE, SAFE_TEMPLATE, gguf, hub

pytestmark = pytest.mark.anyio
NOT_ON_WINDOWS = pytest.mark.skipif(os.name == "nt", reason="Windows cannot hold this file")
PICKS = "# keep me\r\n"
THINKING = SAFE_TEMPLATE + "{% if enable_thinking %}<think>{% endif %}"
REPO = "acme/Foo-7B-GGUF"
FOO = "Foo-7B-Q4_K_M.gguf"
CARD = """id = "old"
vault = "acme/Old"
file = "old.gguf"
context = 4096
[chat]
label = "Old one"
basis = "untested"
plain = "general"
[modes.general]
thinking = false
"""


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def graphics_card(monkeypatch):
    monkeypatch.setattr(chat_engine, "gpu_snapshot", lambda: {"vram_used_mb": 1, "vram_total_mb": 1537})


def with_keys(*pairs, template=SAFE_TEMPLATE):
    """A GGUF with these text or number keys as well."""
    def text(value):
        raw = value.encode()
        return struct.pack("<Q", len(raw)) + raw
    keys = [("general.architecture", "llama"), ("tokenizer.chat_template", template), *pairs]
    body = b"".join(text(key) + (struct.pack("<I", 8) + text(value) if isinstance(value, str)
                                 else struct.pack("<II", 4, value)) for key, value in keys)
    return b"GGUF" + struct.pack("<IQQ", 3, 0, len(keys)) + body


def short(by):
    """A GGUF with one 64-byte tensor of type Q4_0 after some padding, `by` bytes shorter than it says."""
    head = with_keys()
    head = head[:8] + struct.pack("<Q", 1) + head[16:]
    head += struct.pack("<Q", 1) + b"t" + struct.pack("<IQQIQ", 2, 32, 4, 2, 32)
    return (head + b"\0" * (-len(head) % 32 + 32 + 4 * 18))[:-by or None]


class FakeServer:
    key, base_url = "key", "http://127.0.0.1:9/v1"

    def __init__(self):
        self.models, self.model, self.error, self.up = {}, None, None, True
        self.hold, self.hold_start = asyncio.Event(), asyncio.Event()       # a load or a start ends once it is set
        self.hold.set()
        self.hold_start.set()
        self.starts = []

    async def loaded(self):
        if not self.up:
            raise ServerError("server_down")
        return self.model

    async def ensure(self, model_id):
        await self.hold.wait()
        self.model = model_id
        return 1.0

    async def unload(self):
        self.model = None

    async def change_models(self, models):
        self.starts.append(sorted(models))
        await self.hold_start.wait()
        if self.error:
            raise self.error
        self.models, self.model = models, None


@pytest.fixture
async def world(tmp_path, anyio_backend):
    """A vault, vault.toml, one card, a folder of models and a Hugging Face, all made up."""
    places = Places(tmp_path / "vault", tmp_path / "vault.toml", tmp_path / "cards", tmp_path / "models",
                    tmp_path / "runs")
    places.picks.write_bytes(PICKS.encode())
    places.cards_dir.mkdir()
    (places.cards_dir / "old.toml").write_text(CARD, encoding="utf-8")
    places.models_dir.mkdir()
    (places.models_dir / "old.gguf").write_bytes(gguf())

    def catalog():
        return find_models(load_cards(places.cards_dir), places.vault_dir, vault.read_manifest(places.vault_dir),
                           places.models_dir)
    store = Store(tmp_path / "chat.db")
    engine = Engine(store, FakeServer(), catalog(), ChatSettings(data_dir=tmp_path / "data"))
    files = {FOO: gguf(THINKING), "Foo-7B-Q8_0.gguf": gguf(), "LICENSE": b"Apache"}
    seen = []
    made = SimpleNamespace(places=places, engine=engine, server=engine.server, files=files, seen=seen, tmp=tmp_path,
                           adder=Adder(engine, places, catalog, transport=hub(files, seen=seen)))
    yield made
    engine.server.hold.set()
    engine.server.hold_start.set()
    await made.adder.close()
    await engine.close()
    store.close()


def put(world, where, data=None):
    path = world.places.models_dir / where
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gguf() if data is None else data)
    return path


async def listed(world):
    return {file["file"]: file for file in (await world.adder.found())["files"]}


async def add_pc(world, file=FOO, label="Foo", why="to try", license_="mit"):
    found = await listed(world)
    await world.adder.add_from_pc(found[file]["id"], label, why, license_)


async def add_hub(world, file=FOO, label="Foo", why="to try", repo=REPO):
    looked = await world.adder.look(repo)
    await world.adder.add_from_hub(looked["repo"], looked["revision"], file, label, why)


async def until(condition):
    async with asyncio.timeout(10):
        while not condition():
            await asyncio.sleep(0.005)


async def ended(world):
    await until(lambda: world.adder._job.over)
    return world.adder.status()


async def refused(code, words, work):
    with pytest.raises(Refused) as caught:
        await work
    assert caught.value.code == code and words in caught.value.message, caught.value.message
    assert str(caught.value) == code


def assert_untouched(world):
    places = world.places
    assert places.picks.read_bytes() == PICKS.encode()
    assert [path.name for path in places.cards_dir.iterdir()] == ["old.toml"]
    assert vault.read_manifest(places.vault_dir)["models"] == {}
    assert [path for path in places.vault_dir.rglob("*") if path.name != "manifest.json"] == []


def slow(monkeypatch, step, blocks=100_000):
    """Makes one kind of step go on until the add is stopped. Returns an event set when it has begun."""
    begun, watch = threading.Event(), add_model._Job.watch

    def hold(job, name, count):
        watch(job, name, count)
        if name == step and count:
            begun.set()
            for _ in range(blocks):
                time.sleep(0.005)
                watch(job, name, 0)
    monkeypatch.setattr(add_model._Job, "watch", hold)
    return begun


# -- what is offered -----------------------------------------------------------------


async def test_found_lists_models_the_chat_does_not_use(world):
    put(world, f"acme/Foo-7B-GGUF/{FOO}", with_keys(("general.license", "apache\x1b-2.0")))
    put(world, "loose model.gguf")
    put(world, "big.gguf", gguf() + b"\0" * 2**20)
    answer = await world.adder.found()
    assert answer["models_dir"] == str(world.places.models_dir)
    files = {file["file"]: file for file in answer["files"]}
    assert set(files) == {FOO, "loose model.gguf", "big.gguf"}      # old.gguf has a card
    foo = files[FOO]
    assert {key: foo[key] for key in foo if key not in ("id", "bytes")} == {
        "file": FOO, "folder": "acme/Foo-7B-GGUF", "label": "Foo 7B", "license": "apache-2.0", "fits": True,
        "problem": ""}
    assert files["loose model.gguf"]["folder"] == "" and files["big.gguf"]["fits"] is False
    assert (await listed(world))[FOO]["id"] == foo["id"]        # a list in another tab still works


async def test_fits_is_unknown_without_a_graphics_card(world, monkeypatch):
    monkeypatch.setattr(chat_engine, "gpu_snapshot", lambda: None)
    put(world, FOO)
    assert (await listed(world))[FOO]["fits"] is None


async def test_found_without_a_models_folder_is_empty(world):
    shutil.rmtree(world.places.models_dir)
    assert (await world.adder.found())["files"] == []


@pytest.mark.parametrize("name, data", [
    ("Foo-MTP-ONLY-Q4.gguf", None), ("mtp-foo.gguf", None), ("mmproj-foo.gguf", None), ("foo-mmproj-f16.gguf", None),
    ("vision.gguf", with_keys(("general.architecture", "clip"))), ("foo-00002-of-00003.gguf", None),
    ("foo.gguf.part", None), ("foo.safetensors", None)])
async def test_parts_of_models_are_left_out(world, name, data):
    put(world, name, data)
    assert await listed(world) == {}


@pytest.mark.parametrize("name, data, problem", [
    ("foo-00001-of-00003.gguf", None, "split into parts"),
    ("foo.gguf", with_keys(("split.count", 2)), "split into parts"),
    ("foo.gguf", with_keys(("general.architecture", "bert")), "not a chat model"),
    ("foo.gguf", with_keys(("llama.pooling_type", 3)), "not a chat model"),
    ("foo.gguf", gguf(EVIL_TEMPLATE), "run code"),
    ("foo.gguf", with_keys(("tokenizer.chat_template", 5)), "damaged"),
    ("foo.gguf", b"GGUF\x03\x00", "damaged"),
    ("foo.gguf", b"not one", "damaged"), ("foo.gguf", short(1), "The file is not complete."), ("foo.gguf", short(0), ""),
    pytest.param("nul.gguf", None, "cannot be used", marks=NOT_ON_WINDOWS),
    pytest.param("x?.gguf", None, "cannot be used", marks=NOT_ON_WINDOWS),
    ("foo.gguf", b"GGUF" + struct.pack("<IQQ", 3, 0, 1) + struct.pack("<Q", 1) + b"a"
     + struct.pack("<IIQ", 9, 8, 2**60), "damaged"),       # a list said to be endless
    ("foo.gguf", b"GGUF" + struct.pack("<IQQ", 3, 0, 1) + struct.pack("<Q", 1) + b"a"
     + struct.pack("<IIQ", 9, 12, 2**63), "damaged"),
    ("foo.GGUF", None, "end in .gguf"), ("fo$o.gguf", None, "cannot be used"), ("___.gguf", None, "")])
async def test_unusable_files_say_why_and_are_refused(world, name, data, problem):
    put(world, name, data)
    file = (await listed(world))[name]
    assert problem in file["problem"] and bool(file["problem"]) == bool(problem)
    if problem:
        await refused("cannot_add", file["problem"], add_pc(world, name))
        assert_untouched(world)


@pytest.mark.parametrize("name, problem", [
    ("nul.gguf", model_files.BAD_NAME), ("Con .gguf", model_files.BAD_NAME), ("x?.gguf", model_files.BAD_NAME),
    ("console.gguf", ""), ("a b.gguf", "")])
def test_names_windows_cannot_hold_are_a_problem_everywhere(name, problem):
    assert model_files._name_problem(name, "local/x") == problem


def test_a_folder_windows_cannot_hold_gives_no_vault_name():
    assert model_files._local_name(PurePath("a/nul/x.gguf")) == "local/x"
    assert model_files._local_name(PurePath("a/null/x.gguf")) == "a/null"


@pytest.mark.parametrize("size, memory, answer", [
    (int(10.5 * 2**30), 12 * 2**30, True), (int(10.5 * 2**30) + 1, 12 * 2**30, False),
    (int(11.9 * 2**30), 12 * 2**30, False), (1, None, None)])
def test_a_model_needs_room_for_its_context_too(size, memory, answer):
    assert model_files.fits(size, memory) is answer


@pytest.mark.skipif(os.name == "nt", reason="links need a right on Windows")
async def test_links_do_not_lead_out_of_the_models_folder(world):
    outside = world.tmp / "secret.gguf"
    outside.write_bytes(gguf())
    (world.places.models_dir / "link.gguf").symlink_to(outside)
    (world.places.models_dir / "folder").symlink_to(world.tmp, target_is_directory=True)
    put(world, f"a/b/{FOO}")
    (world.places.models_dir / "a" / "b" / "README.md").symlink_to(outside)
    assert set(await listed(world)) == {FOO}
    await refused("cannot_add", "README.md", add_pc(world))
    (await listed(world))
    path = world.places.models_dir / "a" / "b" / FOO        # and it became one after it was listed
    key = (await listed(world))[FOO]["id"]
    path.unlink()
    path.symlink_to(outside)
    await refused("gone", "Open the list again", world.adder.add_from_pc(key, "Foo", "w", ""))
    assert_untouched(world)


async def test_only_the_last_list_counts(world):
    path = put(world, FOO)
    key = (await listed(world))[FOO]["id"]
    for wrong in ("", "x", str(path), FOO):
        await refused("gone", "Open the list again", world.adder.add_from_pc(wrong, "Foo", "w", ""))
    path.write_bytes(gguf() + b"more")
    await refused("gone", "has changed", world.adder.add_from_pc(key, "Foo", "w", ""))
    path.unlink()
    await refused("gone", "not there", world.adder.add_from_pc(key, "Foo", "w", ""))
    await world.adder.found()
    await refused("gone", "not there", world.adder.add_from_pc(key, "Foo", "w", ""))


# -- Hugging Face ------------------------------------------------------------------------


@pytest.mark.parametrize("text", [
    REPO, f" {REPO} ", f"https://huggingface.co/{REPO}", f"huggingface.co/{REPO}/tree/main?x=1#y",
    f"https://www.huggingface.co/{REPO}/blob/main/{FOO}"])
async def test_look_takes_a_name_or_an_address(world, text):
    world.files.update({"mmproj-x.gguf": gguf(), "model.safetensors": b"x", "sub/x-Q2_K.gguf": gguf(),
                        "big-00001-of-00002.gguf": gguf(), "big-00002-of-00002.gguf": gguf(), "a:b.gguf": gguf()})
    answer = await world.adder.look(text)
    assert (answer["repo"], answer["revision"], answer["license"]) == (REPO, COMMIT, "apache-2.0")
    assert {file["file"]: file["problem"][:22] for file in answer["files"]} == {
        FOO: "", "Foo-7B-Q8_0.gguf": "", "sub/x-Q2_K.gguf": "It is in a subfolder o",
        "big-00001-of-00002.gguf": "It is split into parts"}
    assert answer["files"][0] == {"file": FOO, "bytes": len(world.files[FOO]), "label": "Foo 7B", "fits": True,
                                  "problem": ""}
    assert world.seen == [f"/api/models/{REPO}/revision/main"]      # one question, and nothing downloaded


@pytest.mark.parametrize("text", [
    "", "foo", "a/b/c", "../x", "./x", "a/..", "a/.", "a/b.", "nul/b", "a/con", "a/b?x", "a b/c",
    "https://evil.test/a/b", "https://huggingface.co.evil.test/a/b", "https://evil.test/huggingface.co/a/b",
    "https://huggingface.co@evil.test/a/b",
    "https://huggingface.co/datasets/a/b", "https://huggingface.co/a", "http://[huggingface.co/a/b", "a/b\u00e9",
    "file:///etc/passwd", "a/" + "b" * 97])
async def test_look_refuses_anything_else_without_asking(world, text):
    await refused("bad_repo", "publisher/model", world.adder.look(text))
    assert world.seen == []


@pytest.mark.parametrize("answer, words", [
    (httpx.Response(401), "Check the name"), (httpx.Response(404), "Check the name"),
    (httpx.Response(503), "HTTP 503"), (httpx.ConnectError("no route"), "could not be reached"),
    (httpx.Response(200, text="<html>"), "could not be read"), (httpx.Response(200, json=[]), "could not be read"),
    (httpx.Response(200, json={"sha": "main", "siblings": []}), "commit"),
    (httpx.Response(200, json={"sha": COMMIT, "siblings": []}), "no safetensors or GGUF")])
async def test_look_says_what_hugging_face_did(world, answer, words):
    def reply(request):
        if isinstance(answer, Exception):
            raise answer
        return answer
    world.adder._transport = httpx.MockTransport(reply)
    await refused("hub", words, world.adder.look(REPO))


async def test_look_at_a_repo_without_gguf_or_with_another_kind_of_model(world):
    world.files.clear()
    world.files["model.safetensors"] = b"x"
    await refused("no_gguf", "-GGUF", world.adder.look(REPO))
    siblings = [{"rfilename": FOO, "size": 5, "lfs": {"sha256": "0" * 64}}, {"rfilename": "b.gguf", "size": 5}]
    info = {"sha": COMMIT, "siblings": siblings, "pipeline_tag": "text-generation"}
    world.adder._transport = httpx.MockTransport(lambda request: httpx.Response(200, json=info))
    assert ["checksum" in file["problem"] for file in (await world.adder.look(REPO))["files"]] == [False, True]
    info["pipeline_tag"] = "feature-extraction"
    assert all("not a chat model" in file["problem"] for file in (await world.adder.look(REPO))["files"])


async def test_a_download_needs_a_file_that_was_looked_up(world):
    await world.adder.look(REPO)
    for repo, revision, file in ((REPO, COMMIT, "other.gguf"), (REPO, COMMIT, "LICENSE"), (REPO, COMMIT, "../x.gguf"),
                                 (REPO, "main", FOO), (REPO, "b" * 40, FOO), ("acme/other", COMMIT, FOO)):
        await refused("look_again", "Look the model up again", world.adder.add_from_hub(repo, revision, file, "F", "w"))
    assert_untouched(world)


# -- an add that works ---------------------------------------------------------------------


async def test_add_from_this_pc(world):
    source = put(world, f"acme/Foo-7B-GGUF/{FOO}", gguf(THINKING))
    put(world, "acme/Foo-7B-GGUF/Foo-7B-Q8_0.gguf")
    put(world, "acme/Foo-7B-GGUF/README.md", b"hi")
    put(world, "acme/Foo-7B-GGUF/sub/config.json", b"{}")
    source.chmod(stat.S_IREAD)
    await add_pc(world, label="  Foo   7B ", why='He said "yes" \\ $1')
    done = await ended(world)
    total = source.stat().st_size + 2
    assert done == {"label": "Foo 7B", "state": "done", "done_bytes": total, "total_bytes": total,
                    "message": "Foo 7B is ready to choose.", "model_id": "foo-7b", "can_cancel": False,
                    "stored": True}
    places = world.places
    entry = vault.read_manifest(places.vault_dir)["models"][REPO]
    assert set(entry["files"]) == {FOO, "README.md"} and entry["license"] == "mit"
    assert entry["why"].startswith("He said")
    assert {check.outcome for check in vault.verify(places.vault_dir)[REPO]} == {"ok"}
    (pick,) = vault.load_picks(places.picks)
    assert (pick.name, pick.source, pick.include) == (REPO, "import", [FOO]) and pick.why == 'He said "yes" \\ $1'
    assert places.picks.read_bytes().startswith(PICKS.encode())
    card = load_cards(places.cards_dir)["foo-7b"]
    assert (card.chat.label, card.chat.basis, card.chat.plain, card.chat.think) == (
        "Foo 7B", "untested", "general", "think-general")
    model = world.engine.catalog.models["foo-7b"]
    assert model.path == places.vault_dir / REPO / FOO and world.server.models == world.engine.catalog.models
    shown = {m["id"]: m for m in (await world.engine.status())["models"]}["foo-7b"]
    assert (shown["label"], shown["can_think"], shown["basis"], shown["state"]) == ("Foo 7B", True, "untested", "off")
    assert source.exists() and FOO not in await listed(world)
    log = "".join(path.read_text(encoding="utf-8") for path in places.runs_dir.iterdir())
    assert "He said" not in log and FOO in log
    world.adder.dismiss()
    assert world.adder.status() is None


async def test_add_from_hugging_face(world):
    await add_hub(world)
    done = await ended(world)
    assert (done["state"], done["model_id"], done["done_bytes"]) == ("done", "foo-7b", len(world.files[FOO]) + 6)
    entry = vault.read_manifest(world.places.vault_dir)["models"][REPO]
    assert entry["revision"] == COMMIT and set(entry["files"]) == {FOO, "LICENSE"}
    assert entry["files"][FOO]["sha256"] == hashlib.sha256(world.files[FOO]).hexdigest()
    assert vault.load_picks(world.places.picks)[0].revision == COMMIT
    assert not any(path.endswith("Q8_0.gguf") for path in world.seen)
    assert world.engine.catalog.models["foo-7b"].chat.think == "think-general"
    (other,) = [f for f in (await world.adder.look(REPO))["files"] if f["file"] != FOO]
    assert "keeps one per model" in other["problem"]
    await refused("cannot_add", "keeps one per model", add_hub(world, other["file"], "Other"))
    await refused("cannot_add", "in your vault already", add_hub(world))


@pytest.mark.parametrize("where, name, card", [
    ("My  model (v2).gguf", "local/My-model-v2", "my-model-v2"), ("a/b c/x.gguf", "local/x", "x"),
    ("x.gguf", "local/x", "x"), ("a/b/c/x[1].gguf", "local/x-1", "x-1"),
    pytest.param("a/nul/x.gguf", "local/x", "x", marks=NOT_ON_WINDOWS),
    ("me/Old2-GGUF/old2.gguf", "me/Old2-GGUF", "old2")])
async def test_what_a_file_is_filed_under(world, where, name, card):
    path = put(world, where)
    await add_pc(world, path.name, license_="")
    assert (await ended(world))["model_id"] == card
    entry = vault.read_manifest(world.places.vault_dir)["models"][name]
    assert list(entry["files"]) == [path.name] and entry["license"] == "unknown"


async def test_an_existing_card_id_is_not_reused(world):
    put(world, "other/Old-GGUF/new.gguf")
    before = (world.places.cards_dir / "old.toml").read_bytes()
    await add_pc(world, "new.gguf")
    assert (await ended(world))["model_id"] == "old-2"
    assert (world.places.cards_dir / "old.toml").read_bytes() == before


async def test_a_model_that_has_its_card_already_keeps_it(world):
    (world.places.models_dir / "old.gguf").unlink()
    before = (world.places.cards_dir / "old.toml").read_bytes()
    world.files.clear()
    world.files.update({"old.gguf": gguf(), "old-Q8_0.gguf": gguf()})
    looked = await world.adder.look("acme/Old")
    assert [file["problem"] for file in looked["files"]] == [
        "", "The card old.toml already describes acme/Old with another file, old.gguf. The vault keeps one file per model."]
    await add_hub(world, "old.gguf", label="New name", repo="acme/Old")
    done = await ended(world)
    assert (done["model_id"], done["label"], done["state"]) == ("old", "Old one", "done")
    assert [path.name for path in world.places.cards_dir.iterdir()] == ["old.toml"]
    assert (world.places.cards_dir / "old.toml").read_bytes() == before


# -- refusals before anything is written ------------------------------------------------------


@pytest.mark.parametrize("changes, code, words", [
    ({"label": " "}, "bad_text", "Write a name"), ({"label": "x" * 61}, "bad_text", "at most 60"),
    ({"label": "a\nb"}, "bad_text", "line break"), ({"label": "a\u202eb"}, "bad_text", "invisible"),
    ({"label": "a\x7fb"}, "bad_text", "invisible"), ({"label": "OLD ONE"}, "taken", "Choose another name"),
    ({"why": ""}, "bad_text", "Write a reason"), ({"why": "x" * 301}, "bad_text", "at most 300"),
    ({"why": "a\u2028b"}, "bad_text", "line break"),
    ({"license_": "x" * 101}, "bad_text", "at most 100"), ({"license_": "a\x00b"}, "bad_text", "license")])
async def test_typed_text_is_checked(world, changes, code, words):
    put(world, FOO)
    await refused(code, words, add_pc(world, **changes))
    if "license_" not in changes:
        await refused(code, words, add_hub(world, **changes))
    assert world.adder.status() is None
    assert_untouched(world)


async def test_a_label_cannot_write_more_card(world):
    put(world, FOO)
    label = 'x" \\ [modes.evil] ${env.X} \'\'\''
    await add_pc(world, label=label)
    assert (await ended(world))["state"] == "done"
    card = load_cards(world.places.cards_dir)["foo-7b-q4-k-m"]
    assert card.chat.label == label and list(card.modes) == ["general"]


async def test_a_picked_or_stored_model_is_refused(world):
    put(world, f"acme/Foo-7B-GGUF/{FOO}")
    picked = PICKS + f'[[model]]\nname = "ACME/foo-7b-gguf"\nrevision = "{COMMIT}"\nwhy = "w"\n'
    world.places.picks.write_bytes(picked.encode())
    await refused("cannot_add", "vault sync", add_pc(world))
    await refused("cannot_add", "vault sync", add_hub(world))
    world.places.picks.write_bytes(PICKS.encode())
    world.places.vault_dir.mkdir()
    stored = {"models": {"ACME/foo-7b-gguf": {"files": {"other.gguf": {"bytes": 1, "sha256": "0"}}}}}
    vault.write_manifest(world.places.vault_dir, stored)
    await refused("cannot_add", "keeps one per model", add_pc(world))
    await refused("cannot_add", "keeps one per model", add_hub(world))
    assert vault.read_manifest(world.places.vault_dir) == stored


@pytest.mark.parametrize("break_it, code, words", [
    (lambda places: places.picks.write_text("not = = toml"), "vault", "could not be read"),
    (lambda places: places.picks.unlink(), "vault", "could not be read"),
    (lambda places: (places.cards_dir / "bad.toml").write_text("id = 1"), "cannot_add",
     "The card bad.toml has to be fixed or removed before a model can be added: id must be given as text.")])
async def test_records_that_cannot_be_read_stop_an_add(world, break_it, code, words):
    put(world, FOO)
    key = (await listed(world))[FOO]["id"]
    break_it(world.places)
    await refused(code, words, world.adder.add_from_pc(key, "Foo", "w", ""))
    assert not world.places.vault_dir.exists()


async def test_disk_space_is_checked_first(world, monkeypatch):
    path = put(world, FOO)
    need = path.stat().st_size + add_model.SPARE
    monkeypatch.setattr(add_model.shutil, "disk_usage", lambda folder: SimpleNamespace(free=need - 1))
    await refused("disk_full", "GB free", add_pc(world))
    await refused("disk_full", "GB free", add_hub(world))
    assert_untouched(world)
    left = world.places.vault_dir / "local" / "Foo-7B-Q4_K_M" / f"{FOO}.part"       # it makes way
    left.parent.mkdir(parents=True)
    left.write_bytes(b"x")
    await add_pc(world)
    assert (await ended(world))["state"] == "done" and not left.exists()


async def test_one_at_a_time(world, monkeypatch):
    put(world, FOO)
    put(world, "bar.gguf")
    keys = await listed(world)
    begun = slow(monkeypatch, "copying")
    first = world.adder.add_from_pc(keys[FOO]["id"], "Foo", "w", "")
    second = world.adder.add_from_pc(keys["bar.gguf"]["id"], "Bar", "w", "")
    results = await asyncio.gather(first, second, return_exceptions=True)       # both before either was accepted
    assert results[0] is None and results[1].code == "adding"
    await asyncio.to_thread(begun.wait, 5)
    await refused("adding", "Foo is still being added", add_pc(world, "bar.gguf", "Bar"))
    with pytest.raises(Refused) as caught:
        world.adder.dismiss()
    assert caught.value.code == "adding"
    world.adder.cancel()
    assert (await ended(world))["state"] == "cancelled"
    monkeypatch.undo()
    await add_pc(world, "bar.gguf", "Bar")      # an ended one is no obstacle
    assert (await ended(world))["state"] == "done"


# -- cancelled, closed and failed --------------------------------------------------------------


@pytest.mark.parametrize("add, step", [(add_pc, "copying"), (add_pc, "checking"), (add_hub, "downloading"),
                                       (add_hub, "checking")])
@pytest.mark.parametrize("how", ["cancel", "close"])
async def test_stopping_leaves_nothing(world, monkeypatch, add, step, how):
    put(world, FOO)
    begun = slow(monkeypatch, step)
    await add(world)
    assert await asyncio.to_thread(begun.wait, 5)
    status = world.adder.status()
    assert status["state"] == step and 0 < status["done_bytes"] <= status["total_bytes"]
    assert status["can_cancel"] and not status["stored"]
    assert list(world.places.vault_dir.rglob("*.part"))
    began = time.monotonic()
    if how == "close":
        await world.adder.close()
        assert world.adder.status()["state"] == "cancelled"
    else:
        world.adder.cancel()
        world.adder.cancel()        # twice does no harm
    status = await ended(world)
    assert time.monotonic() - began < 1
    assert (status["state"], status["message"], status["model_id"]) == ("cancelled", "Adding Foo was cancelled.", None)
    assert not status["can_cancel"] and not status["stored"]
    assert_untouched(world)
    assert world.server.starts == []


@pytest.mark.parametrize("how", ["cancel", "close"])
@pytest.mark.parametrize("stall_at", ["the first answer", "the file's answer", "the file"])
async def test_a_silent_network_does_not_hold_up_a_stop(world, how, stall_at):
    stalled, never = threading.Event(), threading.Event()
    normal = hub(world.files)
    await world.adder.look(REPO)

    class Stalls(httpx.SyncByteStream):
        def __iter__(self):
            yield b"GGUF"
            stalled.set()
            never.wait(20)

    def reply(request):
        is_file = "/resolve/" in request.url.path
        if stall_at == "the first answer" or is_file and stall_at == "the file's answer":
            stalled.set()
            never.wait(20)
        return httpx.Response(200, stream=Stalls()) if is_file else normal.handler(request)
    world.adder._transport = httpx.MockTransport(reply)
    await world.adder.add_from_hub(REPO, COMMIT, FOO, "Foo", "w")
    assert await asyncio.to_thread(stalled.wait, 5)
    began = time.monotonic()
    if how == "close":
        await world.adder.close()
    else:
        world.adder.cancel()
    assert (await ended(world))["state"] == "cancelled" and time.monotonic() - began < 1
    assert_untouched(world)
    never.set()


async def test_close_answers_a_look_that_waits(world):
    asked, never = threading.Event(), threading.Event()
    world.adder._transport = httpx.MockTransport(lambda request: asked.set() or never.wait(20))
    looking = asyncio.create_task(world.adder.look(REPO))
    await asyncio.to_thread(asked.wait, 5)
    await world.adder.close()
    await refused("closing", "closing", looking)
    never.set()
    for work in (world.adder.found(), world.adder.look(REPO), world.adder.add_from_pc("x", "a", "b", "")):
        await refused("closing", "closing", work)


@pytest.mark.parametrize("how", ["cancel", "close"])
async def test_stopping_while_a_load_runs(world, how):
    """All is stored by then. Cancel takes it back, and a closing app keeps it for the next start."""
    put(world, FOO)
    world.server.hold.clear()
    world.engine.load("old")
    await add_pc(world)
    await until(lambda: world.adder.status()["message"].startswith("Waiting for"))
    status = world.adder.status()
    assert status["state"] == "starting" and status["can_cancel"] and status["stored"] and world.server.starts == []
    assert len(vault.load_picks(world.places.picks)) == 1
    if how == "close":
        await world.adder.close()
        assert (await ended(world))["state"] == "done"
        assert len(vault.load_picks(world.places.picks)) == 1 and len(load_cards(world.places.cards_dir)) == 2
    else:
        world.adder.cancel()
        status = await ended(world)
        assert status["state"] == "cancelled" and not status["stored"]
        assert_untouched(world)
    assert world.server.starts == [] and world.engine.busy


async def test_the_restart_waits_for_a_load_and_refuses_new_work(world):
    put(world, FOO)
    world.server.hold.clear()
    world.engine.load("old")
    await add_pc(world)
    await until(lambda: world.adder.status()["message"].startswith("Waiting for"))
    world.server.hold_start.clear()
    world.server.hold.set()
    await until(lambda: world.server.starts)
    assert world.server.model == "old"          # the load went on to its end
    status = world.adder.status()
    assert (status["state"], status["can_cancel"], status["stored"]) == ("starting", False, True)
    for work in (partial_send(world), lambda: world.engine.load("old")):
        with pytest.raises(Refused) as caught:
            work()
        assert caught.value.code == "restarting" and "starting again" in caught.value.message
    await refused("restarting", "starting again", world.engine.free())
    world.server.up = False
    assert (await world.engine.status())["last_error"] is None      # it is down on purpose
    world.server.up = True
    with pytest.raises(Refused) as caught:
        world.adder.cancel()
    assert caught.value.code == "too_late" and "in your vault already" in caught.value.message
    world.server.hold_start.set()
    assert (await ended(world))["state"] == "done"
    assert world.server.starts == [["foo-7b-q4-k-m", "old"]]
    world.engine.load("foo-7b-q4-k-m")
    await until(lambda: world.server.model == "foo-7b-q4-k-m")


def partial_send(world):
    chat = world.engine.store.create_chat()["id"]
    return lambda: world.engine.send(chat, None, "hi", "old", False, "r1")


async def test_closing_during_the_restart_is_prompt(world):
    put(world, FOO)
    world.server.hold_start.clear()
    await add_pc(world)
    await until(lambda: world.server.starts)
    await asyncio.wait_for(world.adder.close(), 1)
    assert len(vault.load_picks(world.places.picks)) == 1       # the next start has it


@pytest.mark.parametrize("why, works, log, words", [
    ("server_down", True, "llama-swap-failed.log", "Details are in llama-swap-failed.log. Your other models still work."),
    ("server_down", False, "llama-swap-failed.log", "Details are in llama-swap-failed.log. Start the app again."),
    ("server_down", True, "", "Its log could not be kept, so the reason is not known. Your other models still work."),
    ("server_down", False, "", "Its log could not be kept, so the reason is not known. Start the app again."),
    ("not_installed", True, "", "llama-swap or llama.cpp was not found.")])
async def test_a_restart_that_fails_keeps_the_old_models(world, why, works, log, words):
    put(world, FOO)
    world.server.error = ModelsNotChanged(ServerError(why), works, log)
    await add_pc(world)
    status = await ended(world)
    assert status["state"] == "failed" and status["model_id"] is None
    assert status["stored"] and not status["can_cancel"] and "llama-swap.log" not in status["message"]
    assert "Foo is in your vault, but the model server did not start" in status["message"]
    assert words in status["message"] and status["message"].count("Start the app again") == 1
    assert list(world.engine.catalog.models) == ["old"]
    world.engine.load("old")
    await until(lambda: not world.engine.busy)


@pytest.mark.parametrize("failure, words", [
    ("tamper", "did not arrive as Hugging Face describes it"), ("template", "vault refused"),
    ("embedding", "not a chat model"), ("http", "HTTP 500"), ("lost", "broke off"), ("moved", "HTTP 500")])
async def test_a_failed_download_leaves_nothing(world, failure, words):
    if failure == "template":
        world.files[FOO] = gguf(EVIL_TEMPLATE)
    if failure == "embedding":
        world.files[FOO] = with_keys(("llama.pooling_type", 1))
    await world.adder.look(REPO)
    normal = hub(world.files, tamper=FOO if failure == "tamper" else "")

    def reply(request):
        if failure == "moved" or "/resolve/" in request.url.path and request.url.path.endswith(".gguf"):
            if failure in ("http", "moved"):
                return httpx.Response(500)
            if failure == "lost":
                raise httpx.ReadError("gone")
        return normal.handler(request)
    world.adder._transport = httpx.MockTransport(reply)
    await world.adder.add_from_hub(REPO, COMMIT, FOO, "Foo", "w")
    status = await ended(world)
    assert status["state"] == "failed" and words in status["message"], status["message"]
    assert status["message"].startswith("Foo was not added. ") and not status["stored"]
    assert_untouched(world)
    world.adder._transport = hub(world.files)
    if failure not in ("template", "embedding"):
        await world.adder.add_from_hub(REPO, COMMIT, FOO, "Foo", "w")
        assert (await ended(world))["state"] == "done"


@pytest.mark.parametrize("where", ["files", "card", "pick", "catalog", "not in the catalog"])
async def test_a_failure_at_any_step_takes_back_the_ones_before(world, monkeypatch, where):
    put(world, FOO)
    full = OSError(errno.ENOSPC, "No space left on device")

    def fail(*args, **kwargs):
        raise full
    if where == "files":
        monkeypatch.setattr(add_model.vault, "_put_in_place", fail)
    if where == "card":
        monkeypatch.setattr("assistant.cards.draft_card", fail)
    if where == "pick":
        monkeypatch.setattr(add_model.vault, "append_pick", fail)
    if where == "catalog":
        world.adder._read_catalog = fail
    if where == "not in the catalog":
        world.adder._read_catalog = lambda: SimpleNamespace(models={}, missing={"foo-7b-q4-k-m": "odd folder"})
    await add_pc(world)
    status = await ended(world)
    words = {"card": "No space left", "not in the catalog": "odd folder"}.get(where, "The disk is full.")
    assert status["state"] == "failed" and words in status["message"], status["message"]
    assert_untouched(world)


async def test_what_cannot_be_taken_back_is_named(world, monkeypatch):
    put(world, FOO)
    remove = vault.remove_file

    def edited_meanwhile():
        with world.places.picks.open("ab") as picks:
            picks.write(b"# mine\n")
        with (world.places.cards_dir / "foo-7b-q4-k-m.toml").open("a", encoding="utf-8") as card:
            card.write("# mine\n")
        monkeypatch.setattr(vault, "remove_file", lambda path: (_ for _ in ()).throw(PermissionError(path))
                            if path.exists() else remove(path))
        raise OSError(errno.EIO, "Input/output error")
    world.adder._read_catalog = edited_meanwhile
    await add_pc(world)
    message = (await ended(world))["message"]
    assert "still in" in message and "Take it out by hand" in message
    assert "Its card is still there" in message and f"{FOO}. Delete it by hand" in message
    assert world.places.picks.read_bytes().endswith(b"# mine\n")


async def test_after_a_hard_kill_the_next_try_works(world):
    source = put(world, f"acme/Foo-7B-GGUF/{FOO}")
    folder = world.places.vault_dir / REPO
    folder.mkdir(parents=True)
    for name, data in ((f"{FOO}.part", b"half"), (FOO, source.read_bytes())):
        (folder / name).write_bytes(data)
        (folder / name).chmod(stat.S_IREAD)
    await add_pc(world)
    assert (await ended(world))["state"] == "done"
    assert [path.name for path in folder.iterdir()] == [FOO]


@pytest.mark.parametrize("add", [add_pc, add_hub])
async def test_killed_after_the_files_were_stored(world, add):
    """The files are in the manifest, but there is no card and no pick: adding again only writes those."""
    put(world, f"acme/Foo-7B-GGUF/{FOO}", world.files[FOO])
    put(world, "acme/Foo-7B-GGUF/LICENSE", b"Apache")
    await add(world)
    assert (await ended(world))["state"] == "done"
    manifest = (world.places.vault_dir / "manifest.json").read_bytes()
    (world.places.cards_dir / "foo-7b.toml").unlink()
    world.places.picks.write_bytes(PICKS.encode())
    world.engine.catalog = world.adder._read_catalog()
    world.adder._read_catalog, good = (lambda: 1 / 0), world.adder._read_catalog
    await add(world)
    status = await ended(world)
    assert status["state"] == "failed" and status["stored"] and "still in your vault" in status["message"]
    assert (world.places.vault_dir / REPO / FOO).exists()       # what was stored before is not this add's to remove
    world.adder._read_catalog = good
    await add(world)
    assert (await ended(world))["state"] == "done"
    assert (world.places.vault_dir / "manifest.json").read_bytes() == manifest


@pytest.mark.parametrize("add", [add_pc, add_hub])
@pytest.mark.parametrize("same_size", [True, False])
async def test_a_file_someone_put_in_the_vault_folder_is_not_replaced(world, add, same_size):
    data = world.files[FOO]
    put(world, f"acme/Foo-7B-GGUF/{FOO}", data)
    mine = world.places.vault_dir / REPO / FOO
    mine.parent.mkdir(parents=True)
    content = b"x" * (len(data) if same_size else 5)
    mine.write_bytes(content)
    await add(world)
    status = await ended(world)
    assert status["state"] == "failed" and "is there already with other content" in status["message"]
    assert status["message"].count(str(mine)) == 1
    assert mine.read_bytes() == content and world.places.picks.read_bytes() == PICKS.encode()


async def test_status_goes_on_while_a_file_is_copied(world, monkeypatch):
    put(world, FOO)
    begun = slow(monkeypatch, "copying")
    await add_pc(world)
    await asyncio.to_thread(begun.wait, 5)
    began = time.monotonic()
    for _ in range(20):
        await world.engine.status()
    assert time.monotonic() - began < 0.5 and not world.adder._job.over


# -- what is there already -----------------------------------------------------------------------


def everything(world):
    """Every file an add could touch, with its bytes."""
    places = world.places
    return {path: path.read_bytes() for root in (places.vault_dir, places.cards_dir, places.picks.parent)
            for path in root.rglob("*") if path.is_file() and not path.is_relative_to(places.runs_dir)
            and path.name != "chat.db" and not path.name.startswith("chat.db-")}


@pytest.mark.parametrize("add", [add_pc, add_hub])
@pytest.mark.parametrize("error", [vault.Stopped, lambda: OSError(errno.EIO, "Input/output error")])
async def test_a_stop_at_any_moment_leaves_every_earlier_file_as_it_was(world, monkeypatch, add, error):
    put(world, "first.gguf")
    await add_pc(world, "first.gguf", "First")
    assert (await ended(world))["state"] == "done"
    folder = world.places.vault_dir / REPO          # Van's own, and one a killed run left
    folder.mkdir(parents=True)
    (folder / "notes.txt").write_text("mine")
    (folder / "LICENSE").write_bytes(world.files["LICENSE"])
    put(world, f"{REPO}/{FOO}", world.files[FOO])
    put(world, f"{REPO}/LICENSE", world.files["LICENSE"])
    before, watch = everything(world), add_model._Job.watch
    for stop_at in range(1, 100):
        calls = 0

        def count(job, step, size):
            nonlocal calls
            calls += 1
            if calls == stop_at:
                raise error()
            watch(job, step, size)
        monkeypatch.setattr(add_model._Job, "watch", count)
        await add(world)
        state = (await ended(world))["state"]
        if state == "done":
            break
        assert everything(world) == before, stop_at
    assert state == "done" and stop_at > 5


@pytest.mark.parametrize("theirs", [b"Mine!!", b"Mine"])
async def test_a_side_file_without_a_checksum_is_not_replaced(world, theirs):
    mine = world.places.vault_dir / REPO / "LICENSE"        # Hugging Face gives no hash for it; here 6 bytes too
    mine.parent.mkdir(parents=True)
    mine.write_bytes(theirs)
    await add_hub(world)
    status = await ended(world)
    assert status["state"] == "failed" and f"{mine} is there already with other content" in status["message"]
    assert mine.read_bytes() == theirs and [path.name for path in mine.parent.iterdir()] == ["LICENSE"]
    assert vault.read_manifest(world.places.vault_dir)["models"] == {}
    mine.write_bytes(world.files["LICENSE"])
    await add_hub(world)
    assert (await ended(world))["state"] == "done"


@pytest.mark.parametrize("add", [add_pc, add_hub])
async def test_a_stored_model_with_a_card_but_no_pick_can_be_added_again(world, add):
    """What a kill between the card and the pick leaves."""
    put(world, f"{REPO}/{FOO}", world.files[FOO])
    put(world, f"{REPO}/LICENSE", b"Apache")
    await add(world)
    assert (await ended(world))["state"] == "done"
    world.places.picks.write_bytes(PICKS.encode())
    before = everything(world)
    assert (await listed(world))[FOO]["problem"] == ""
    await add(world, label="Other name")
    done = await ended(world)
    assert (done["state"], done["model_id"], done["label"]) == ("done", "foo-7b", "Foo")
    (pick,) = vault.load_picks(world.places.picks)
    assert pick.name == REPO
    after = everything(world)
    assert {path for path in after if after[path] != before.get(path)} == {world.places.picks}
    assert FOO not in await listed(world)


async def test_a_cancel_names_the_file_a_killed_run_left(world, monkeypatch):
    source = put(world, f"{REPO}/{FOO}")
    left = world.places.vault_dir / REPO / FOO
    left.parent.mkdir(parents=True)
    left.write_bytes(source.read_bytes())
    begun = slow(monkeypatch, "checking")
    await add_pc(world)
    await asyncio.to_thread(begun.wait, 5)
    world.adder.cancel()
    message = (await ended(world))["message"]
    assert message.startswith("Adding Foo was cancelled. ") and str(left) in message and "Delete it by hand" in message
    assert left.exists()


async def test_an_import_takes_only_the_files_it_was_checked_with(world, monkeypatch):
    put(world, f"{REPO}/{FOO}")
    plan = add_model.Adder._plan

    def and_then_a_file_appears(*args):
        made = plan(*args)
        put(world, f"{REPO}/late.txt", b"late")
        return made
    monkeypatch.setattr(add_model.Adder, "_plan", and_then_a_file_appears)
    await add_pc(world)
    assert (await ended(world))["state"] == "done"
    assert list(vault.read_manifest(world.places.vault_dir)["models"][REPO]["files"]) == [FOO]


async def test_a_download_that_is_not_complete_is_refused(world):
    world.files[FOO] = short(1)
    await add_hub(world)
    status = await ended(world)
    assert status["message"] == "Foo was not added. The file is not complete."
    assert_untouched(world)


async def test_sizes_are_in_the_page_s_gigabytes(world, monkeypatch):
    put(world, FOO)
    monkeypatch.setattr(add_model.shutil, "disk_usage", lambda folder: SimpleNamespace(free=3 * 2**30))
    await refused("disk_full", "has 3.0 GB free. This model needs under 1 MB, and 5.0 GB should stay free",
                  add_pc(world))
