"""Which models the chat can run, and the llama-swap config it runs them with."""
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from assistant import swapgen
from assistant.cards import load_cards
from assistant.chat.models import find_models, server_config
from assistant.config import ChatSettings, load_settings

ROOT = Path(__file__).resolve().parents[1]
CARDS = load_cards(ROOT / "model_cards")
GEMMA, QWEN = CARDS["gemma-4-e4b"], CARDS["qwen3.5-9b"]
DRAFT = QWEN.chat.draft


def put(folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_bytes(b"x")
    return path


@pytest.fixture
def dirs(tmp_path):
    """(vault folder, models folder), both empty."""
    return tmp_path / "vault", tmp_path / "models"


def catalog_of(dirs, cards=CARDS, manifest=None):
    vault_dir, models_dir = dirs
    return find_models(cards, vault_dir, manifest or {"models": {}}, models_dir)


def full_catalog(dirs):
    for name in (GEMMA.file, QWEN.file, DRAFT):
        put(dirs[1], name)
    return catalog_of(dirs)


def test_vault_copy_wins_over_models_dir(dirs):
    stored = put(dirs[0] / QWEN.vault, QWEN.file)
    put(dirs[1], QWEN.file)
    manifest = {"models": {QWEN.vault: {"files": {QWEN.file: {}}}}}
    model = catalog_of(dirs, manifest=manifest).models[QWEN.id]
    assert model.path == stored


def test_vault_entry_without_the_file_falls_back(dirs):
    path = put(dirs[1], QWEN.file)
    manifest = {"models": {QWEN.vault: {"files": {QWEN.file: {}}}}}
    assert catalog_of(dirs, manifest=manifest).models[QWEN.id].path == path


def test_models_dir_is_searched_in_subfolders_ignoring_case(dirs):
    path = put(dirs[1] / "lmstudio" / "qwen", QWEN.file.lower())
    assert catalog_of(dirs).models[QWEN.id].path == path


def test_models_dir_needs_the_exact_file_name(dirs):
    put(dirs[1], "Qwen3.5-9B-Q6_K.gguf")
    put(dirs[1], QWEN.file + ".part")
    assert QWEN.id not in catalog_of(dirs).models


def test_missing_file_is_listed_not_raised(dirs):
    put(dirs[1], GEMMA.file)
    catalog = catalog_of(dirs)
    assert list(catalog.models) == ["gemma-4-e4b"]
    assert catalog.missing == {"qwen3.5-9b": "model file not found"}


def test_missing_draft_runs_without_it(dirs):
    put(dirs[1], QWEN.file)
    catalog = catalog_of(dirs)
    assert catalog.models[QWEN.id].draft is None
    assert "--model-draft" not in server_config(catalog.models, ChatSettings())


def test_draft_is_found_in_the_vault_entry_or_models_dir(dirs):
    in_vault = put(dirs[0] / QWEN.vault, DRAFT)
    put(dirs[1], QWEN.file)
    manifest = {"models": {QWEN.vault: {"files": {DRAFT: {}}}}}
    assert catalog_of(dirs, manifest=manifest).models[QWEN.id].draft == in_vault
    in_models = put(dirs[1] / "drafts", DRAFT)
    assert catalog_of(dirs).models[QWEN.id].draft == in_models


def test_card_draft_is_used_when_the_chat_table_names_none(dirs):
    put(dirs[1], QWEN.file)
    draft = put(dirs[1], "own-draft.gguf")
    card = replace(QWEN, draft=draft.name, chat=replace(QWEN.chat, draft=""))
    assert catalog_of(dirs, cards={QWEN.id: card}).models[QWEN.id].draft == draft


needs_odd_names = pytest.mark.skipif(sys.platform == "win32", reason="Windows allows no double quote in a name")


@pytest.mark.parametrize("folder", ["a$b", pytest.param('a"b', marks=needs_odd_names)])
def test_unusable_path_is_listed_and_the_others_still_run(dirs, folder):
    put(dirs[1], GEMMA.file)
    put(dirs[1] / folder, QWEN.file)
    catalog = catalog_of(dirs)
    assert list(catalog.models) == [GEMMA.id]
    assert "cannot hold a double quote, '$'" in catalog.missing[QWEN.id]
    server_config(catalog.models, ChatSettings())


def test_unusable_draft_path_runs_without_the_draft(dirs):
    put(dirs[1], QWEN.file)
    put(dirs[1] / "a$b", DRAFT)
    catalog = catalog_of(dirs)
    assert catalog.models[QWEN.id].draft is None and QWEN.id not in catalog.missing


def test_card_without_chat_table_is_untested(dirs):
    put(dirs[1], QWEN.file)
    put(dirs[1], GEMMA.file)
    cards = {card.id: replace(card, chat=None) for card in (QWEN, GEMMA)}
    cards[GEMMA.id] = replace(cards[GEMMA.id], modes={"general": GEMMA.modes["general"]})
    models = catalog_of(dirs, cards=cards).models
    chat = models[QWEN.id].chat
    assert (chat.label, chat.leans, chat.basis) == (QWEN.id, (), "untested")
    assert (chat.plain, chat.think) == ("general", "think-general")
    assert models[GEMMA.id].chat.think == ""
    assert models[GEMMA.id].mode(True).name == "general"
    assert models[GEMMA.id].body(True)["chat_template_kwargs"] == {"enable_thinking": False}


def test_body_has_sampling_and_think_switch(dirs):
    qwen = full_catalog(dirs).models[QWEN.id]
    body = qwen.body(think=False)
    assert body["temperature"] == 0.7 and body["repeat_last_n"] == 1024
    assert body["chat_template_kwargs"] == {"enable_thinking": False}
    assert "seed" not in body and "model" not in body
    assert qwen.mode(True).name == "think-general"
    assert qwen.body(think=True)["chat_template_kwargs"] == {"enable_thinking": True}
    body["temperature"] = 9                                  # a caller's change stays the caller's
    assert qwen.body(think=False)["temperature"] == 0.7


def test_config_one_entry_per_model(dirs):
    catalog = full_catalog(dirs)
    config = server_config(catalog.models, ChatSettings())
    assert config.count("cmd: |") == 2
    for line in ('captureBuffer: 0', 'startPort: 10101', '- "${env.LLAMA_API_KEY}"',
                 '- "http://127.0.0.1:8770"',
                 'logToStdout: "proxy,upstream"'):
        assert line in config
    assert "--reasoning" not in config and "--temp" not in config   # sent with each message
    assert "-ngl 99 -lm none -cram 0 -np 1 -kvu -fa auto -t 4 --no-mmproj" in config   # the timed flags
    lines = config.splitlines()
    assert "healthCheckTimeout: 300" in lines
    assert lines[lines.index('  "gemma-4-e4b":') + 1] == "    ttl: 900"
    assert '    members: ["gemma-4-e4b", "qwen3.5-9b"]' in lines
    assert "    swap: true" in lines and "    exclusive: true" in lines
    command = next(line for line in lines if "--model-draft" in line)
    assert command.strip().startswith('"${env.LLAMA_SERVER}" --host 127.0.0.1 --port ${PORT} -m "')
    assert "-c 32768 --jinja" in command
    assert f'{DRAFT}" --spec-type draft-mtp --spec-draft-n-max 2' in command


def test_config_uses_the_settings_and_card_flags(dirs):
    put(dirs[1], QWEN.file)
    catalog = catalog_of(dirs, cards={QWEN.id: replace(QWEN, extra_flags="-ub 512")})
    config = server_config(catalog.models, ChatSettings(port=9000, first_model_port=12000, idle_s=60))
    assert "startPort: 12000" in config and '- "http://127.0.0.1:9000"' in config and "ttl: 60" in config
    assert "--no-mmproj -ub 512\n" in config


def test_config_with_no_models_is_still_valid():
    config = server_config({}, ChatSettings())
    assert "models: {}" in config.splitlines() and "groups:" not in config


def test_config_quotes_paths_with_spaces(dirs):
    path = put(dirs[1] / "my models", QWEN.file)
    config = server_config(catalog_of(dirs).models, ChatSettings())
    assert f'-m "{path.as_posix()}" -c' in config


@pytest.mark.parametrize("folder", ['a"b', "a$b", "a\nb"])
def test_config_refuses_a_path_with_quote_or_dollar(dirs, folder):
    put(dirs[1], QWEN.file)
    model = catalog_of(dirs).models[QWEN.id]
    for bad in (replace(model, path=Path(folder) / "m.gguf"), replace(model, draft=Path(folder) / "d.gguf")):
        with pytest.raises(ValueError):
            server_config({model.id: bad}, ChatSettings())


def test_generate_is_unchanged_by_chat_tables():
    bench = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    manifest = {"models": {card.vault: {"files": {card.file: {}}} for card in CARDS.values()}}
    plain = {card_id: replace(card, chat=None) for card_id, card in CARDS.items()}
    with_chat = swapgen.generate(bench, CARDS, Path("vault"), manifest)
    assert with_chat.served and with_chat.text == swapgen.generate(bench, plain, Path("vault"), manifest).text


def test_settings_have_chat_defaults_and_expand_home(tmp_path):
    chat = load_settings(ROOT / "assistant.toml").chat
    assert (chat.port, chat.server_port, chat.first_model_port, chat.idle_s) == (8770, 1235, 10101, 900)
    assert chat.default_model in CARDS
    assert chat.models_dir == Path("D:/models")
    assert chat.data_dir == Path("~/.local-ai-assistant").expanduser()
    empty = tmp_path / "a.toml"
    empty.write_text('[assistant]\ndefault_tier = "x"\n[tiers.x]\nkind = "local"\n'
                     'base_url = "http://localhost/v1"\nmodel = "m"\n', encoding="utf-8")
    assert load_settings(empty).chat == ChatSettings()
    assert load_settings(empty).chat.data_dir == Path("~/.local-ai-assistant").expanduser()
