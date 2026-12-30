import difflib
from pathlib import Path, PureWindowsPath

import pytest

from assistant.cards import load_cards, served_id
from assistant.swapgen import EMBED_ID, GENERATED_PATH, generate

ROOT = Path(__file__).resolve().parents[1]
BENCH = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
CARDS = load_cards(ROOT / "model_cards")
QWEN_REPO = "lmstudio-community/Qwen3.5-9B-GGUF"
QWEN_FILE = "Qwen3.5-9B-Q4_K_M.gguf"


def manifest(*files, repo=QWEN_REPO):
    return {"models": {repo: {"files": {name: {} for name in files or (QWEN_FILE,)}}}}


def entry(text, model_id):
    """The lines of one generated model or group, up to the next one."""
    lines = text.splitlines()
    start = lines.index(f'  "{model_id}":')
    block = []
    for line in lines[start + 1:]:
        if not line.startswith("    "):
            break
        block.append(line.strip())
    return block


def cmd(out, model_id):
    block = entry(out.text, model_id)
    return block[block.index("cmd: |") + 1]


def members(out, group):
    line = next(x for x in entry(out.text, group) if x.startswith("members:"))
    return [m.strip().strip('"') for m in line.split("[", 1)[1].rstrip("]").split(",")]


def run(vault_dir=Path("D:/model-vault"), data=None, cards=CARDS, **kwargs):
    return generate(BENCH, cards, vault_dir, manifest() if data is None else data, **kwargs)


def test_bench_part_unchanged():
    out = run()
    matcher = difflib.SequenceMatcher(a=BENCH.splitlines(), b=out.text.splitlines(), autojunk=False)
    assert {tag for tag, *_ in matcher.get_opcodes()} == {"equal", "insert"}
    assert out.text.endswith("\n")


def test_entry_flags():
    out = run()
    coding = served_id("qwen3.5-9b", "coding")
    assert coding in out.served
    line = cmd(out, coding)
    assert line.startswith("${server} -m ")
    for flag in ("--temp 0.7", "--top-p 0.8", "--top-k 20", "--min-p 0.0", "--presence-penalty 1.5",
                 "--repeat-last-n 1024", "--reasoning off", "--jinja", "-c 32768", "${lean}"):
        assert flag in line
    assert "--model-draft" not in line
    assert "--reasoning on" in cmd(out, served_id("qwen3.5-9b", "think-coding"))
    assert "ttl: 900" in entry(out.text, coding)


def test_ttl_is_used():
    out = run(ttl=60)
    assert "ttl: 60" in entry(out.text, served_id("qwen3.5-9b", "coding"))
    assert "ttl: 60" in entry(out.text, EMBED_ID)


@pytest.mark.parametrize("vault_dir", [Path("D:/my vault"), PureWindowsPath("D:\\my vault"),
                                       "D:\\my vault\\"])
def test_path_with_spaces(vault_dir):
    line = cmd(run(vault_dir), served_id("qwen3.5-9b", "coding"))
    assert f'-m "D:/my vault/{QWEN_REPO}/{QWEN_FILE}"' in line


@pytest.mark.parametrize("vault_dir", ['D:/a"b', "D:/a$b", "D:/${env.X}", "D:/a\nb", "D:/a\tb"])
def test_refuses_a_vault_path_that_breaks_the_command(vault_dir):
    with pytest.raises(ValueError, match="vault"):
        run(vault_dir)


def test_skips_cards_not_in_vault():
    out = run(data={"models": {}})
    assert out.served == []
    assert out.skipped == [("gemma-4-e4b", "not in the vault"), ("qwen3.5-9b", "not in the vault")]
    assert out.text == BENCH


def test_skips_a_card_whose_file_is_not_in_the_entry():
    out = run(data=manifest("other.gguf"))
    assert out.served == []
    assert ("qwen3.5-9b", "file not in the vault entry") in out.skipped
    assert out.text == BENCH


def qwen_card(tmp_path, extra):
    text = (ROOT / "model_cards" / "qwen3.5-9b.toml").read_text(encoding="utf-8")
    text = text.replace('draft = ""', 'draft = "draft.gguf"').replace('extra_flags = ""', extra)
    (tmp_path / "qwen3.5-9b.toml").write_text(text, encoding="utf-8")
    return load_cards(tmp_path)


def test_draft_and_extra_flags(tmp_path):
    cards = qwen_card(tmp_path, 'extra_flags = "--n-cpu-moe 4"')
    out = run(Path("D:/my vault"), manifest(QWEN_FILE, "draft.gguf"), cards)
    line = cmd(out, served_id("qwen3.5-9b", "coding"))
    assert (f'--model-draft "D:/my vault/{QWEN_REPO}/draft.gguf" '
            "--spec-type draft-mtp --spec-draft-n-max 2") in line
    assert line.endswith("--n-cpu-moe 4")


def test_skips_a_card_whose_draft_is_not_in_the_entry(tmp_path):
    out = run(cards=qwen_card(tmp_path, 'extra_flags = ""'))
    assert out.served == []
    assert out.skipped == [("qwen3.5-9b", "draft not in the vault entry")]
    assert out.text == BENCH


def test_matches_the_manifest_ignoring_case_and_serves_its_spelling(tmp_path):
    """The vault may hold a repo under another case than the card's, and a path is served as stored."""
    data = manifest("qwen3.5-9b-q4_k_m.GGUF", "Draft.gguf", repo=QWEN_REPO.upper())
    out = run(data=data, cards=qwen_card(tmp_path, 'extra_flags = ""'))
    line = cmd(out, served_id("qwen3.5-9b", "coding"))
    assert f'-m "D:/model-vault/{QWEN_REPO.upper()}/qwen3.5-9b-q4_k_m.GGUF"' in line
    assert f'--model-draft "D:/model-vault/{QWEN_REPO.upper()}/Draft.gguf"' in line


def test_an_exact_match_wins_over_one_in_another_case():
    data = manifest(QWEN_FILE.lower(), QWEN_FILE)
    data["models"] = {QWEN_REPO.lower(): {"files": {}}, **data["models"]}
    assert f"/{QWEN_REPO}/{QWEN_FILE}\"" in cmd(run(data=data), served_id("qwen3.5-9b", "coding"))


def test_generated_entries_come_before_the_groups():
    """Below `groups:` they would be read as groups, and llama-swap would serve none of them."""
    out = run()
    lines = out.text.splitlines()
    groups = lines.index("groups:")
    for model in [*out.served, EMBED_ID]:
        assert lines.index("models:") < lines.index(f'  "{model}":') < groups
    assert all(lines.index(f'  "{name}":') > groups for name in ("vault", "vault-tools"))


def test_embedder_stays_loaded_beside_a_chat_model():
    out = run()
    assert members(out, "vault-tools") == [EMBED_ID]
    group = entry(out.text, "vault-tools")
    for setting in ("swap: false", "exclusive: false", "persistent: true"):
        assert setting in group
    assert EMBED_ID not in members(out, "vault")
    assert EMBED_ID not in out.served
    line = cmd(out, EMBED_ID)
    assert '-m "${env.NOMIC_GGUF}"' in line and "-ngl 0" in line


def test_group_lists_all_served():
    out = run()
    assert out.served == [served_id("qwen3.5-9b", mode) for mode in CARDS["qwen3.5-9b"].modes]
    assert members(out, "vault") == out.served
    group = entry(out.text, "vault")
    assert "swap: true" in group and "exclusive: true" in group


@pytest.mark.parametrize("bench", ["models:\n", "models:\ngroups:\ngroups:\n"])
def test_requires_one_groups_line(bench):
    with pytest.raises(ValueError, match="groups:"):
        generate(bench, CARDS, Path("D:/model-vault"), manifest())


def test_generated_path_is_ignored_by_git():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert GENERATED_PATH.as_posix() in ignored
