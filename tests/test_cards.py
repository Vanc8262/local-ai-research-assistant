"""Model cards: how each vault model runs."""
import tomllib
from pathlib import Path

import pytest

from assistant import vault
from assistant.cards import CardError, draft_card, load_cards, served_id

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
    assert qwen.modes["coding"].sampling == {"temperature": 0.7, "top_p": 0.8, "top_k": 20,
                                             "presence_penalty": 1.5, "repeat_last_n": 1024}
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
])
def test_rejects_bad_values(tmp_path, old, new):
    assert old in GOOD
    with pytest.raises(CardError, match="foo.toml"):
        load_one(tmp_path, GOOD.replace(old, new))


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
