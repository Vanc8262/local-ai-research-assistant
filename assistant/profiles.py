"""Agent profiles: agents/<name>.toml says what one agent may do.

A card says how a model runs; a profile says which model and mode an agent uses, its prompt,
written rules, tools and permissions. It is strict, and whatever it leaves out is the stricter
choice, so a misspelt key cannot quietly loosen an agent.
"""
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .cards import ModelCard, served_id

NAME_RE = re.compile(r"[a-z][a-z0-9-]{0,30}")      # part of a git branch name
RULE_RE = re.compile(r"[a-z0-9][a-z0-9-]*")        # a bare file name in agents/rules/
# What must stand before the first wildcard of an allow pattern: two words and a space, the second
# not an option. Less than that ("git *", "git diff*", "python -m *") also allows commands nobody meant.
NARROW_ALLOW_RE = re.compile(r"\S+ +[^-\s]\S* ")
PROFILE_KEYS = ("name", "front_end", "model", "mode", "prompt", "rules", "privacy", "tools", "permissions")
PERMISSION_KEYS = ("edit", "web", "bash")
FRONT_ENDS = ("chat", "opencode", "aider")
CODING_FRONT_ENDS = ("opencode", "aider")
PRIVACY = ("private", "public")
ACTIONS = ("allow", "ask", "deny")
TOOLS = ("files", "git", "shell", "codex", "offline-docs", "web-search")
TOOL_PORTS = {"codex": 8771, "offline-docs": 8772, "web-search": 8773}
FORCED_DENY = ("git push*", "git merge*", "git rebase*", "git reset --hard*", "git checkout main*",
               "git switch main*", "git branch -D*", "rm -rf*", "*--no-verify*",
               "git *--output*")          # git diff and log write files with it, even with edit = "deny"


class ProfileError(ValueError):
    """An agent profile that cannot be used."""


@dataclass(frozen=True)
class Profile:
    name: str
    front_end: str
    model: str                  # a model card id
    mode: str                   # one of that card's modes
    prompt: Path
    rules: tuple[Path, ...]
    privacy: str
    tools: tuple[str, ...]
    edit: str
    web: str
    bash: dict[str, str]        # in order: the last matching pattern wins

    @property
    def served_model(self) -> str:
        return served_id(self.model, self.mode)


def load_profiles(folder: Path, cards: dict[str, ModelCard]) -> dict[str, Profile]:
    """Every profile in `folder` (the agents folder), by name. One bad one raises ProfileError naming it."""
    folder = Path(folder).resolve()
    profiles = {}
    for path in sorted(folder.glob("*.toml")):
        try:
            # utf-8-sig: some Windows editors add a byte-order mark, which tomllib rejects.
            raw = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
            raise ProfileError(f"{path.name}: not valid TOML ({exc})") from None
        profile = _parse(raw, path, folder, cards)
        profiles[profile.name] = profile
    return profiles


def system_prompt(profile: Profile) -> str:
    """The prompt file, then each rules file under its own heading, in the listed order."""
    parts = [_read(profile.prompt)]
    parts += [f"## Rules: {rule.stem}\n\n{_read(rule)}" for rule in profile.rules]
    return "\n\n".join(parts) + "\n"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").strip()


def _ask_before_redirects(bash: dict[str, str]) -> dict[str, str]:
    """`git diff > out.txt` matches `git diff *` and writes a file, even with edit = "deny". So each
    wildcard allow is followed by the same pattern with `>*`, which asks."""
    ordered: dict[str, str] = {}
    for pattern, action in bash.items():
        ordered.pop(pattern, None)          # the profile's own `>*` pattern keeps its own place
        ordered[pattern] = action
        if action == "allow" and pattern.endswith("*"):
            ordered.pop(f"{pattern}>*", None)
            ordered[f"{pattern}>*"] = "ask"
    return ordered


def _parse(raw: dict, path: Path, folder: Path, cards: dict[str, ModelCard]) -> Profile:
    def require(ok: bool, problem: str) -> None:
        if not ok:
            raise ProfileError(f"{path.name}: {problem}")

    def one_of(key: str, value: object, allowed: tuple[str, ...]) -> str:
        require(isinstance(value, str) and value in allowed,
                f"{key} must be one of {', '.join(allowed)}, not {value!r}")
        return value

    def texts(key: str, value: object) -> list[str]:
        require(isinstance(value, list) and all(isinstance(item, str) for item in value),
                f"{key} must be a list of names, not {value!r}")
        return value

    unknown = sorted(set(raw) - set(PROFILE_KEYS))
    require(not unknown, f"unknown key(s) {', '.join(unknown)}")
    for key in ("name", "model", "mode", "prompt"):
        require(isinstance(raw.get(key), str), f"{key} must be given as text")
    name, model, mode = raw["name"], raw["model"], raw["mode"]
    require(bool(NAME_RE.fullmatch(name)),
            f"name {name!r} must be 1 to 31 of a-z, 0-9 and '-', starting with a letter")
    require(name == path.stem, f"name {name!r} must match the file name")
    require(model in cards, f"no model card {model!r} (cards: {', '.join(sorted(cards)) or 'none'})")
    require(mode in cards[model].modes,
            f"model {model!r} has no mode {mode!r} (modes: {', '.join(cards[model].modes)})")

    # The prompt is written from the repo root, such as agents/prompts/coder.md.
    given = Path(raw["prompt"])
    require(not given.anchor and ".." not in given.parts,
            f"prompt must be a relative path with no '..', not {raw['prompt']!r}")
    prompt = (folder.parent / given).resolve()
    require(prompt.is_relative_to(folder), f"prompt must be inside {folder.name}/, not {raw['prompt']!r}")
    require(prompt.is_file(), f"prompt file {raw['prompt']!r} does not exist")

    def readable(file: Path) -> Path:
        """Read now, so a bad file stops the load and not a later session."""
        try:
            _read(file)
        except UnicodeDecodeError:
            require(False, f"{file.relative_to(folder).as_posix()} is not UTF-8 text; save it as UTF-8")
        return file

    readable(prompt)

    # Core rules hold for every agent: always there, always first.
    given_rules = texts("rules", raw.get("rules", []))
    rules = []
    for rule in ["core", *(rule for rule in given_rules if rule != "core")]:
        require(bool(RULE_RE.fullmatch(rule)), f"rules take bare names such as \"core\", not {rule!r}")
        file = (folder / "rules" / f"{rule}.md").resolve()
        require(file.is_relative_to(folder) and file.is_file(), f"no rules file {rule!r} in {folder.name}/rules/")
        rules.append(readable(file))

    front_end = one_of("front_end", raw.get("front_end", "chat"), FRONT_ENDS)
    privacy = one_of("privacy", raw.get("privacy", "private"), PRIVACY)
    tools = texts("tools", raw.get("tools", []))
    unknown = [tool for tool in tools if tool not in TOOLS]
    require(not unknown, f"unknown tool(s) {', '.join(map(repr, unknown))} (tools: {', '.join(TOOLS)})")

    permissions = raw.get("permissions", {})
    require(isinstance(permissions, dict), "permissions must be a [permissions] table")
    unknown = sorted(set(permissions) - set(PERMISSION_KEYS))
    require(not unknown, f"unknown permission(s) {', '.join(unknown)}")
    edit = one_of("edit", permissions.get("edit", "ask"), ACTIONS)
    web = one_of("web", permissions.get("web", "deny"), ACTIONS)
    patterns = permissions.get("bash", {})
    require(isinstance(patterns, dict), "bash must be a table of command pattern = action")
    for pattern, action in patterns.items():
        one_of(f"bash {pattern!r}", action, ACTIONS)

    # Private by default: nothing typed into a private agent may leave this PC.
    if privacy == "private":
        require("web-search" not in tools, 'web-search needs privacy = "public"')
        require(web == "deny", f'web = "{web}" needs privacy = "public"')

    # OpenCode lets the last matching pattern win, and allows what nothing matches.
    bash = {"*": patterns.get("*", "ask")}
    bash.update(patterns)
    if front_end in CODING_FRONT_ENDS:
        for pattern in FORCED_DENY:
            bash.pop(pattern, None)          # re-added so it comes after the profile's own patterns
        for pattern, action in bash.items():
            wildcards = re.findall(r"[*?]", pattern)
            # The `>*` rule below cannot cover `git diff * --stat` or `git log -?`.
            require(action != "allow" or not wildcards or (wildcards == ["*"] and pattern.endswith("*")),
                    f'bash {pattern!r} = "allow": an allow pattern may only have one \'*\' at the very end; '
                    'use "ask"')
            require(action != "allow" or not wildcards
                    or bool(NARROW_ALLOW_RE.match(re.split(r"[*?]", pattern)[0])),
                    f'bash {pattern!r} = "allow" is too broad; use "ask", or name the command and '
                    "subcommand before the wildcard, such as 'git diff *'")
        bash = _ask_before_redirects(bash)
        bash.update(dict.fromkeys(FORCED_DENY, "deny"))

    return Profile(name, front_end, model, mode, prompt, tuple(rules), privacy, tuple(tools), edit, web, bash)
