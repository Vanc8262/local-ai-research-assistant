"""Model cards: how each vault model runs."""
import tomllib
from pathlib import Path

import pytest

from assistant import vault
from assistant.cards import CardError, ChatCard, draft_card, load_cards, served_id, suggest_label

REPO = Path(__file__).resolve().parents[1]

GOOD = '''id = "foo"
vault = "pub/foo"
file = "foo.gguf"
context = 8192
[modes.general]
thinking = false
temperature = 0.7
'''


def load_one(tmp_path, text, stem="foo"):
    (tmp_path / f"{stem}.toml").write_text(text, encoding="utf-8")
    return load_cards(tmp_path)


def test_load_starter_cards():
    cards = load_cards(REPO / "model_cards")
    assert set(cards) == {"qwen3.5-9b", "gemma-4-e4b"}
    qwen = cards["qwen3.5-9b"]
    assert qwen.modes["think-coding"].sampling["temperature"] == 0.6
    assert qwen.modes["coding"].thinking is False
    assert qwen.modes["coding"].sampling == {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0,
                                             "presence_penalty": 1.5, "repeat_last_n": 1024}
    assert [mode.sampling.get("min_p") for mode in qwen.modes.values()] == [0.0] * 4
    assert qwen.draft == "" and qwen.context == 32768
    gemma = cards["gemma-4-e4b"]
    assert set(gemma.modes) == {"general", "think-general"}
    for mode in gemma.modes.values():
        assert mode.sampling == {"temperature": 1.0, "top_p": 0.95, "top_k": 64}
    assert gemma.modes["think-general"].thinking is True


def test_good_card_loads(tmp_path):
    card = load_one(tmp_path, GOOD)["foo"]
    assert (card.vault, card.file, card.context, card.extra_flags) == ("pub/foo", "foo.gguf", 8192, "")
    assert card.path == tmp_path / "foo.toml"


def test_rejects_unknown_sampling_key(tmp_path):
    with pytest.raises(CardError, match="unknown key.*'foo'"):
        load_one(tmp_path, GOOD.replace("temperature = 0.7", "foo = 1"))


def test_rejects_id_not_matching_filename(tmp_path):
    with pytest.raises(CardError, match="file name"):
        load_one(tmp_path, GOOD, stem="bar")


def test_rejects_quote_in_file(tmp_path):
    with pytest.raises(CardError, match="file"):
        load_one(tmp_path, GOOD.replace('file = "foo.gguf"', "file = 'a\"b.gguf'"))


def test_rejects_no_modes(tmp_path):
    with pytest.raises(CardError, match="mode"):
        load_one(tmp_path, GOOD.split("[modes.general]")[0])


@pytest.mark.parametrize("old, new", [
    ('id = "foo"', 'id = "Foo"'),
    ('vault = "pub/foo"', 'vault = "foo"'),
    ('file = "foo.gguf"', 'file = "sub/foo.gguf"'),
    ('file = "foo.gguf"', "file = 'sub\\foo.gguf'"),
    ('file = "foo.gguf"', 'file = "foo.bin"'),
    ('file = "foo.gguf"\n', ""),
    ("context = 8192", "context = 1024"),
    ("context = 8192", "context = 262145"),
    ("context = 8192", "context = true"),
    ("context = 8192", "context = 8192\nextraflags = 'x'"),
    ("context = 8192", "context = 8192\nextra_flags = 'a \"b\"'"),
    ("context = 8192", "context = 8192\ndraft = 'a\"b.gguf'"),
    ("[modes.general]", "[modes.General]"),
    ("thinking = false", 'thinking = "no"'),
    ("temperature = 0.7", 'temperature = "0.7"'),
    ("temperature = 0.7", "temperature = nan"),
    ("context = 8192", "context = "),
    # These would reach the quoted command line in the generated llama-swap config.
    ('vault = "pub/foo"', """vault = 'pub/a"b'"""),
    ('vault = "pub/foo"', r'vault = "pub/a\nb"'),
    ('vault = "pub/foo"', r"vault = 'pub\..\x/r'"),
    ('vault = "pub/foo"', 'vault = "pub/${PORT}"'),
    ('vault = "pub/foo"', 'vault = "../foo"'),
    ('vault = "pub/foo"', r'vault = "pub/foo\n"'),
    ('file = "foo.gguf"', r'file = "a\nb.gguf"'),
    ('file = "foo.gguf"', 'file = "${env.X}.gguf"'),
    ("context = 8192", "context = 8192\n" r"draft = 'x\'"),
    ("context = 8192", "context = 8192\n" r"draft = '..\..\x.gguf'"),
    ("context = 8192", "context = 8192\n" r'draft = "a\nb"'),
    ("context = 8192", "context = 8192\n" r'draft = "a\nb.gguf"'),
    ("context = 8192", "context = 8192\ndraft = 'sub/d.gguf'"),
    ("context = 8192", "context = 8192\ndraft = '$d.gguf'"),
    ("context = 8192", "context = 8192\ndraft = 'd.bin'"),
    ("context = 8192", "context = 8192\n" r'extra_flags = "--a\n--b"'),
    ("context = 8192", "context = 8192\nextra_flags = '--a ${PORT}'"),
    ('id = "foo"', r'id = "foo\n"'),
    ("[modes.general]", r'[modes."general\n"]'),
    # Too big to turn into a float.
    ("temperature = 0.7", "temperature = 1" + "0" * 400),
])
def test_rejects_bad_values(tmp_path, old, new):
    assert old in GOOD
    with pytest.raises(CardError, match="foo.toml"):
        load_one(tmp_path, GOOD.replace(old, new))


def test_accepts_a_draft_file_and_extra_flags(tmp_path):
    text = GOOD.replace("context = 8192", "context = 8192\ndraft = 'd-1.gguf'\nextra_flags = '--jinja -ub 512'")
    card = load_one(tmp_path, text)["foo"]
    assert (card.draft, card.extra_flags) == ("d-1.gguf", "--jinja -ub 512")


@pytest.mark.parametrize("flags", [
    "--host 0.0.0.0", "--host=0.0.0.0", "-ub 512 --port 80", "--port=80", "'--host' ::",
    "-m other.gguf", "--model other.gguf", "-hf pub/other", "--hf_repo pub/other", "-mu https://x/y.gguf",
    "-md other.gguf", "--model-draft other.gguf", "-c 4096", "--ctx-size 4096",
    "--tools all", "--agent", "--mcp-servers-config x.json", "--connect",
    "--rpc 10.0.0.2:50052", "--reasoning on", "--reasoning=off", "--gpt-oss-20b-default",
    "--fim-qwen-7b-default", "--vision-gemma-4b-default", "--embd_gemma_default",
    "--api-key x", "--api-key=x", "--api_key x", "--api-key-file k.txt", "--log-file a.log", "--log_file=a.log",
    "--verbose", "-v", "--log-verbose", "-lv 4", "--verbosity 4", "--log-verbosity=4",
    "--log-prompts-dir d", "--log_prompts_dir=d",
])
def test_rejects_extra_flags_that_undo_ours(tmp_path, flags):
    text = GOOD.replace("context = 8192", f'context = 8192\nextra_flags = "{flags}"')
    with pytest.raises(CardError, match="foo.toml: extra_flags"):
        load_one(tmp_path, text)


@pytest.mark.parametrize("flags", ["-a foo", "--alias foo", "--n-cpu-moe 4 -np 2", "--model-x 1", "--no-host", "--reasoning-budget 0"])
def test_accepts_other_extra_flags(tmp_path, flags):
    text = GOOD.replace("context = 8192", f'context = 8192\nextra_flags = "{flags}"')
    assert load_one(tmp_path, text)["foo"].extra_flags == flags


def test_served_id():
    assert served_id("qwen3.5-9b", "coding") == "vault/qwen3.5-9b@coding"


def fake_metadata(monkeypatch, values):
    monkeypatch.setattr(vault, "gguf_metadata", lambda path, wanted=(): values)


def test_draft_card_roundtrip(monkeypatch):
    fake_metadata(monkeypatch, {"general.name": "Foo 7B", "tokenizer.chat_template": "x"})
    text = draft_card("foo-7b", "pub/foo", "x.gguf")
    data = tomllib.loads(text)
    assert (data["id"], data["vault"], data["file"], data["context"]) == ("foo-7b", "pub/foo", "x.gguf", 32768)
    assert list(data["modes"]) == ["general"]
    assert data["modes"]["general"] == {"thinking": False, "temperature": 0.7}
    assert any(line.startswith("# Draft:") for line in text.splitlines())


def test_draft_card_survives_hostile_metadata(monkeypatch, tmp_path):
    fake_metadata(monkeypatch, {"general.name": 'Bad"\n[modes.evil]\r\x00\x7f\\', "general.architecture": b"\x01"})
    text = draft_card("foo", "pub/foo", tmp_path / "foo.gguf")
    assert list(load_one(tmp_path, text)["foo"].modes) == ["general"]


def test_draft_card_uses_a_shorter_trained_context(monkeypatch):
    fake_metadata(monkeypatch, {"general.architecture": "llama",
                                "llama.context_length": (8192).to_bytes(4, "little")})
    assert tomllib.loads(draft_card("foo", "pub/foo", "foo.gguf"))["context"] == 8192


@pytest.mark.parametrize("card_id, file", [("Foo 7B", "x.gguf"), ("foo", 'a"b.gguf')])
def test_draft_card_never_writes_a_card_that_would_not_load(monkeypatch, card_id, file):
    fake_metadata(monkeypatch, {})
    with pytest.raises(CardError):
        draft_card(card_id, "pub/foo", file)


def test_draft_card_has_a_chat_table(monkeypatch, tmp_path):
    fake_metadata(monkeypatch, {"tokenizer.chat_template": "{% if enable_thinking %}"})
    card = load_one(tmp_path, draft_card("foo", "pub/foo-7b-it-GGUF", "foo.gguf"))["foo"]
    assert card.chat == ChatCard("Foo 7B it", (), "untested", "", "general", "think-general", "", None)
    assert [mode.thinking for mode in card.modes.values()] == [False, True]
    fake_metadata(monkeypatch, {"tokenizer.chat_template": b"enable_thinking"})      # not text
    card = load_one(tmp_path, draft_card("foo", "pub/foo", "foo.gguf", 'My "own"\\ name'))["foo"]
    assert (card.chat.label, card.chat.think, list(card.modes)) == ('My "own"\\ name', "", ["general"])


@pytest.mark.parametrize("name, label", [
    ("gemma-3-12b-it-Q4_K_M.gguf", "Gemma 3 12B it"), ("Qwen3.5-9B-GGUF", "Qwen3.5 9B"), ("x-UD-Q4_K_XL.gguf", "x"),
    ("Foo.i1-IQ3_XS.gguf", "Foo"), (".gguf", "New model"), ("a\x1b" + "b" * 99, "A" + "b" * 59)])
def test_suggest_label(name, label):
    assert suggest_label(name) == label


CHAT = """[chat]
label = "Foo"
basis = "untested"
plain = "general"
"""


def test_card_without_chat_table_has_none(tmp_path):
    assert load_one(tmp_path, GOOD)["foo"].chat is None


def test_chat_table_needs_only_label_plain_and_basis(tmp_path):
    assert load_one(tmp_path, GOOD + CHAT)["foo"].chat == ChatCard("Foo", (), "untested", "", "general", "", "", None)


def test_starter_cards_have_chat_tables():
    cards = load_cards(REPO / "model_cards")
    gemma, qwen = cards["gemma-4-e4b"].chat, cards["qwen3.5-9b"].chat
    assert (gemma.label, gemma.leans, gemma.basis) == ("Gemma 4 E4B", ("Quick chat", "Coordinator"), "measured")
    assert (gemma.plain, gemma.think, gemma.draft, gemma.load_s) == ("general", "think-general", "", 13.6)
    assert (qwen.label, qwen.leans, qwen.basis) == ("Qwen3.5 9B", ("Research", "Coding"), "measured")
    assert (qwen.plain, qwen.think, qwen.load_s) == ("general", "think-general", 16.6)
    assert qwen.draft == "Qwen3.5-9B-MTP-ONLY-Q4_K_M.gguf"


def test_chat_mode_must_exist(tmp_path):
    for old, new in (('plain = "general"', 'plain = "nope"'), ('basis = "untested"', 'basis = "untested"\nthink = "nope"')):
        with pytest.raises(CardError, match="foo.toml.*nope"):
            load_one(tmp_path, GOOD + CHAT.replace(old, new))


def test_chat_basis_is_checked(tmp_path):
    with pytest.raises(CardError, match="foo.toml.*proven"):
        load_one(tmp_path, GOOD + CHAT.replace('"untested"', '"proven"'))


@pytest.mark.parametrize("name", ["../x.gguf", 'a".gguf'])
def test_chat_draft_is_a_bare_gguf_name(tmp_path, name):
    with pytest.raises(CardError, match="foo.toml.*draft"):
        load_one(tmp_path, GOOD + CHAT + f"draft = '{name}'\n")


@pytest.mark.parametrize("old, new", [
    ('label = "Foo"\n', ""),
    ('label = "Foo"', 'label = ""'),
    ('basis = "untested"\n', ""),
    ('plain = "general"\n', ""),
    ('plain = "general"', "plain = 1"),
    ('label = "Foo"', 'label = "Foo"\ncolour = "red"'),
    ('label = "Foo"', 'label = "Foo"\nleans = "Coding"'),
    ('label = "Foo"', 'label = "Foo"\nleans = [1]'),
    ('label = "Foo"', 'label = "Foo"\nnote = 3'),
    ('label = "Foo"', 'label = "Foo"\nload_s = "slow"'),
    ('label = "Foo"', 'label = "Foo"\nload_s = -1'),
    ('label = "Foo"', 'label = "Foo"\nload_s = nan'),
])
def test_rejects_bad_chat_values(tmp_path, old, new):
    assert old in CHAT
    with pytest.raises(CardError, match="foo.toml"):
        load_one(tmp_path, GOOD + CHAT.replace(old, new))


def test_chat_must_be_a_table(tmp_path):
    with pytest.raises(CardError, match="foo.toml.*chat"):
        load_one(tmp_path, GOOD.replace("context = 8192", "context = 8192\nchat = 'yes'"))


THINKING = "[modes.deep]\nthinking = true\n"


def test_chat_think_names_a_thinking_mode(tmp_path):
    chat = CHAT.replace('plain = "general"', 'plain = "general"\nthink = "deep"')
    assert load_one(tmp_path, GOOD + THINKING + chat)["foo"].chat.think == "deep"
    with pytest.raises(CardError, match="foo.toml.*chat.think.*'general'"):
        load_one(tmp_path, GOOD + THINKING + chat.replace('"deep"', '"general"'))


def test_chat_plain_is_a_non_thinking_mode_when_there_is_one(tmp_path):
    chat = CHAT.replace('plain = "general"', 'plain = "deep"')
    with pytest.raises(CardError, match="foo.toml.*chat.plain.*'deep'"):
        load_one(tmp_path, GOOD + THINKING + chat)
    only_thinking = GOOD.replace("[modes.general]\nthinking = false", "[modes.deep]\nthinking = true")
    assert load_one(tmp_path, only_thinking + chat)["foo"].chat.plain == "deep"


def test_broken_cards_can_be_set_aside(tmp_path):
    (tmp_path / "empty.toml").write_text("")
    (tmp_path / "broken.toml").write_text("id = ")
    (tmp_path / "bytes.toml").write_bytes(b"\xff\xfe\x00")
    good = (REPO / "model_cards" / "gemma-4-e4b.toml").read_bytes()
    (tmp_path / "gemma-4-e4b.toml").write_bytes(good)
    broken = {}
    assert list(load_cards(tmp_path, broken)) == ["gemma-4-e4b"]
    assert set(broken) == {"empty", "broken", "bytes"} and "not valid TOML" in broken["broken"]
    with pytest.raises(CardError):
        load_cards(tmp_path)


def test_a_card_is_written_whole_or_not_at_all(tmp_path, monkeypatch):
    from assistant import cards, vault
    from test_vault import gguf
    folder, root = tmp_path / "cards", tmp_path / "v"
    (root / "a" / "b").mkdir(parents=True)
    (root / "a" / "b" / "m.gguf").write_bytes(gguf())
    vault.write_manifest(root, {"models": {"a/b": {"files": {"m.gguf": {"bytes": 1, "sha256": ""}}}}})

    def killed(path, target):
        assert load_cards(folder) == {}         # a start at this moment finds no card, not half of one
        assert path.read_text(encoding="utf-8").endswith("temperature = 0.7\n")
        raise OSError(5, "stop here")
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", killed)
        assert not cards.write_draft(folder, root, "a/b").served
    assert list(folder.iterdir()) == []
    assert cards.write_draft(folder, root, "a/b").served
    assert [path.name for path in folder.iterdir()] == ["b.toml"]
