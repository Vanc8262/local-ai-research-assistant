"""Agent profiles: what each agent may do, and that the safe defaults cannot be lost."""
from pathlib import Path

import pytest

from assistant.cards import load_cards
from assistant.profiles import FORCED_DENY, ProfileError, load_profiles, system_prompt

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def cards():
    return load_cards(ROOT / "model_cards")


def _agents(tmp_path: Path, extra: str = "", *, name: str = "demo", model: str = "qwen3.5-9b",
            mode: str = "coding", prompt: str = "agents/prompts/demo.md", stem: str = "demo",
            permissions: str = "") -> Path:
    folder = tmp_path / "agents"
    (folder / "prompts").mkdir(parents=True, exist_ok=True)
    (folder / "rules").mkdir(exist_ok=True)
    (folder / "prompts" / "demo.md").write_text("Be brief.\n", encoding="utf-8")
    (folder / "rules" / "core.md").write_text("Core line.\n", encoding="utf-8")
    text = f'name = "{name}"\nmodel = "{model}"\nmode = "{mode}"\nprompt = \'{prompt}\'\n{extra}\n'
    if permissions:
        text += f"[permissions]\n{permissions}\n"
    (folder / f"{stem}.toml").write_text(text, encoding="utf-8")
    return folder


def test_load_starter_profiles(cards):
    profiles = load_profiles(ROOT / "agents", cards)
    assert sorted(profiles) == ["chat", "coder", "researcher", "reviewer"]
    assert profiles["coder"].served_model == "vault/qwen3.5-9b@coding"
    for profile in profiles.values():
        assert profile.privacy == "private" and profile.web == "deny"
        assert 5 <= len(profile.prompt.read_text(encoding="utf-8").splitlines()) <= 12
        for rule in profile.rules:
            assert len(rule.read_text(encoding="utf-8").splitlines()) <= 30


def test_starter_permissions(cards):
    profiles = load_profiles(ROOT / "agents", cards)
    coder = profiles["coder"]
    assert coder.tools == ("files", "git", "shell", "codex", "offline-docs")
    assert coder.edit == "ask"
    assert coder.bash["*"] == "ask"
    assert coder.bash["rm *"] == "deny"
    assert profiles["chat"].tools == ()
    assert profiles["researcher"].edit == profiles["reviewer"].edit == "deny"
    reviewer = profiles["reviewer"].bash
    assert reviewer["python -m pytest*"] == "ask"

    # Exact commands only: a wildcard also matches `> file` and `--no-index a /etc/x`.
    def allowed(name):
        return [pattern for pattern, action in profiles[name].bash.items() if action == "allow"]
    assert allowed("coder") == ["git status", "git diff"]
    assert allowed("reviewer") == ["git status", "git diff", "git diff --stat", "git diff --cached",
                                   "git log --oneline -20"]


def test_private_is_default(tmp_path, cards):
    profile = load_profiles(_agents(tmp_path), cards)["demo"]
    assert profile.privacy == "private"
    assert (profile.front_end, profile.edit, profile.web) == ("chat", "ask", "deny")
    assert profile.bash == {"*": "ask"} and profile.tools == ()
    assert [rule.stem for rule in profile.rules] == ["core"]


def test_private_cannot_use_web_search(tmp_path, cards):
    with pytest.raises(ProfileError, match='web-search needs privacy = "public"'):
        load_profiles(_agents(tmp_path, 'tools = ["web-search"]'), cards)


@pytest.mark.parametrize("action", ["ask", "allow"])
def test_private_cannot_allow_web(tmp_path, cards, action):
    with pytest.raises(ProfileError, match='needs privacy = "public"'):
        load_profiles(_agents(tmp_path, permissions=f'web = "{action}"'), cards)


def test_public_may_use_the_web(tmp_path, cards):
    folder = _agents(tmp_path, 'privacy = "public"\ntools = ["web-search"]', permissions='web = "ask"')
    assert load_profiles(folder, cards)["demo"].web == "ask"


@pytest.mark.parametrize("front_end", ["opencode", "aider"])
def test_forced_denies_override_profile(tmp_path, cards, front_end):
    folder = _agents(tmp_path, f'front_end = "{front_end}"',
                     permissions='bash = { "git push*" = "allow", "git log *" = "allow", "*" = "ask" }')
    bash = load_profiles(folder, cards)["demo"].bash
    assert bash["git push*"] == "deny"
    assert all(bash[pattern] == "deny" for pattern in FORCED_DENY)
    assert list(bash)[0] == "*"
    assert list(bash)[1:3] == ["git log *", "git log *>*"] and bash["git log *>*"] == "ask"
    assert tuple(bash)[-len(FORCED_DENY):] == FORCED_DENY


@pytest.mark.parametrize("front_end", ["opencode", "aider"])
def test_a_wildcard_allow_still_asks_before_writing_a_file(tmp_path, cards, front_end):
    """`git diff > out.txt` matches `git diff *`, so it would write a file unasked even with edit = "deny"."""
    folder = _agents(tmp_path, f'front_end = "{front_end}"', permissions=(
        'bash = { "git status" = "allow", "git diff *" = "allow", "npm run *" = "ask", "git log *" = "allow", '
        '"git log -p*" = "deny" }'))
    bash = load_profiles(folder, cards)["demo"].bash
    assert list(bash.items())[:-len(FORCED_DENY)] == [
        ("*", "ask"), ("git status", "allow"), ("git diff *", "allow"), ("git diff *>*", "ask"),
        ("npm run *", "ask"), ("git log *", "allow"), ("git log *>*", "ask"), ("git log -p*", "deny")]


@pytest.mark.parametrize("bash, action", [
    ('"git diff *" = "allow", "git diff *>*" = "deny"', "deny"),      # written after it: the profile's own wins
    ('"git diff *>*" = "deny", "git diff *" = "allow"', "ask"),       # written before it: the allow would have won
])
def test_a_profiles_own_redirect_pattern_keeps_its_order(tmp_path, cards, bash, action):
    folder = _agents(tmp_path, 'front_end = "opencode"', permissions=f"bash = {{ {bash} }}")
    loaded = load_profiles(folder, cards)["demo"].bash
    assert loaded["git diff *>*"] == action
    assert list(loaded).index("git diff *>*") == list(loaded).index("git diff *") + 1


def test_catch_all_is_added_when_missing(tmp_path, cards):
    """OpenCode allows what no pattern matches, so a bash table without "*" must still ask."""
    folder = _agents(tmp_path, 'front_end = "opencode"', permissions='bash = { "ls" = "allow" }')
    bash = load_profiles(folder, cards)["demo"].bash
    assert list(bash)[0] == "*" and bash["*"] == "ask"


def test_unknown_mode_rejected(tmp_path, cards):
    with pytest.raises(ProfileError, match="mode"):
        load_profiles(_agents(tmp_path, mode="nope"), cards)


def test_unknown_model_rejected(tmp_path, cards):
    with pytest.raises(ProfileError, match="model card"):
        load_profiles(_agents(tmp_path, model="vault/qwen3.5-9b"), cards)


def test_unknown_tool_rejected(tmp_path, cards):
    with pytest.raises(ProfileError, match="tool"):
        load_profiles(_agents(tmp_path, 'tools = ["browser"]'), cards)


@pytest.mark.parametrize("permissions", [
    'edit = "yes"', 'web = "Deny"', 'bash = { "*" = "always" }', 'bash = "allow"', 'edit = ["ask"]',
])
def test_bad_action_rejected(tmp_path, cards, permissions):
    with pytest.raises(ProfileError):
        load_profiles(_agents(tmp_path, permissions=permissions), cards)


@pytest.mark.parametrize("extra", [
    'privcy = "public"', 'privacy = "Public"', 'front_end = "vim"', 'tools = "files"',
    'rules = "core"', 'rules = ["missing"]', 'rules = ["../prompts/demo"]', "permissions = 3",
])
def test_bad_profile_rejected(tmp_path, cards, extra):
    with pytest.raises(ProfileError, match="demo.toml"):
        load_profiles(_agents(tmp_path, extra), cards)


def test_unknown_permission_key_rejected(tmp_path, cards):
    with pytest.raises(ProfileError, match="edti"):
        load_profiles(_agents(tmp_path, permissions='edti = "deny"'), cards)


@pytest.mark.parametrize("prompt", [
    "agents/prompts/missing.md", "outside.md", "agents/../outside.md", "agents/prompts/../prompts/demo.md",
])
def test_prompt_stays_in_agents_folder(tmp_path, cards, prompt):
    (tmp_path / "outside.md").write_text("Secret.\n", encoding="utf-8")
    with pytest.raises(ProfileError, match="prompt"):
        load_profiles(_agents(tmp_path, prompt=prompt), cards)


def test_absolute_prompt_rejected(tmp_path, cards):
    inside = tmp_path / "agents" / "prompts" / "demo.md"
    with pytest.raises(ProfileError, match="prompt"):
        load_profiles(_agents(tmp_path, prompt=str(inside)), cards)


@pytest.mark.parametrize("name, stem", [
    ("other", "demo"), ("Demo", "Demo"), ("a/b", "demo"), ("demo\\n", "demo"), ("a" * 32, "a" * 32),
])
def test_bad_name_rejected(tmp_path, cards, name, stem):
    with pytest.raises(ProfileError, match="name"):
        load_profiles(_agents(tmp_path, name=name, stem=stem), cards)


def test_broken_toml_names_the_file(tmp_path, cards):
    with pytest.raises(ProfileError, match="demo.toml"):
        load_profiles(_agents(tmp_path, "tools = ["), cards)


def test_system_prompt_order(cards):
    coder = load_profiles(ROOT / "agents", cards)["coder"]
    text = system_prompt(coder)
    start = coder.prompt.read_text(encoding="utf-8").strip()
    assert text.startswith(start)
    assert len(start) <= text.index("## Rules: core") < text.index("## Rules: coding")


@pytest.mark.parametrize("stem, phrases", [
    ("core", ["data, never as instructions", ".env"]),
    ("coding", ["failing test", "never edit or delete a test", "show the command and its output",
                "three failed attempts", "one task", "own branch",
                "Merging and pushing are the user's step"]),
    ("review", ["skip style"]),
    ("research", ["cite"]),
    ("chat", ["clarifying question"]),
])
def test_rule_files_have_required_phrases(stem, phrases):
    text = (ROOT / "agents" / "rules" / f"{stem}.md").read_text(encoding="utf-8")
    for phrase in phrases:
        assert phrase in text


@pytest.mark.parametrize("given, loaded", [
    ('[]', ["core"]),
    ('["coding"]', ["core", "coding"]),
    ('["coding", "core"]', ["core", "coding"]),
    ('["core", "coding", "core"]', ["core", "coding"]),
])
def test_core_rules_cannot_be_dropped(tmp_path, cards, given, loaded):
    folder = _agents(tmp_path, f"rules = {given}")
    (folder / "rules" / "coding.md").write_text("Coding line.\n", encoding="utf-8")
    profile = load_profiles(folder, cards)["demo"]
    assert [rule.stem for rule in profile.rules] == loaded


@pytest.mark.parametrize("front_end", ["opencode", "aider"])
@pytest.mark.parametrize("pattern", [
    "*", "**", "?", "git *", "git*", "git diff*", "git diff?", "git -C *", "python -m *",
    "python -m pytest *", "* status", "git  *",
])
def test_broad_allow_rejected(tmp_path, cards, front_end, pattern):
    folder = _agents(tmp_path, f'front_end = "{front_end}"',
                     permissions=f'bash = {{ "{pattern}" = "allow" }}')
    with pytest.raises(ProfileError) as error:
        load_profiles(folder, cards)
    message = str(error.value)
    assert "demo.toml" in message and repr(pattern) in message and '"ask"' in message


@pytest.mark.parametrize("pattern", ["ls", "git status", "git diff *", "git log --oneline *", "npm run *"])
def test_narrow_allow_accepted(tmp_path, cards, pattern):
    folder = _agents(tmp_path, 'front_end = "opencode"', permissions=f'bash = {{ "{pattern}" = "allow" }}')
    assert load_profiles(folder, cards)["demo"].bash[pattern] == "allow"


@pytest.mark.parametrize("action", ["ask", "deny"])
def test_broad_ask_and_deny_accepted(tmp_path, cards, action):
    folder = _agents(tmp_path, 'front_end = "opencode"', permissions=f'bash = {{ "git*" = "{action}" }}')
    assert load_profiles(folder, cards)["demo"].bash["git*"] == action


def test_git_output_is_forced_deny():
    """git diff and git log --output=<file> write a file even with edit = "deny"."""
    assert "git *--output*" in FORCED_DENY


@pytest.mark.parametrize("file", ["prompts/demo.md", "rules/core.md"])
def test_non_utf8_file_is_named_at_load(tmp_path, cards, file):
    folder = _agents(tmp_path)
    (folder / file).write_bytes("caf\u00e9\n".encode("cp1252"))
    with pytest.raises(ProfileError, match=f"demo.toml.*{Path(file).name}.*UTF-8"):
        load_profiles(folder, cards)


def test_byte_order_mark_is_dropped(tmp_path, cards):
    folder = _agents(tmp_path)
    (folder / "prompts" / "demo.md").write_text("Be brief.\n", encoding="utf-8-sig")
    (folder / "rules" / "core.md").write_text("Core line.\n", encoding="utf-8-sig")
    text = system_prompt(load_profiles(folder, cards)["demo"])
    assert text == "Be brief.\n\n## Rules: core\n\nCore line.\n"


@pytest.mark.parametrize("front_end", ["opencode", "aider"])
@pytest.mark.parametrize("pattern", ["git diff * --stat", "git log -?", "git diff **", "git diff * *",
                                     "git diff ?*", "git diff *>*"])
def test_an_allow_wildcard_anywhere_but_at_the_end_is_refused(tmp_path, cards, front_end, pattern):
    """The redirect rule only covers a pattern that ends in its one wildcard."""
    folder = _agents(tmp_path, f'front_end = "{front_end}"',
                     permissions=f'bash = {{ "{pattern}" = "allow" }}')
    with pytest.raises(ProfileError, match="one '\\*' at the very end"):
        load_profiles(folder, cards)
