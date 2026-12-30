# Manual model runner Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (the project's rule for all coding work) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Van can add a model to the vault by hand and start any vault model to chat (Open WebUI) or code (OpenCode), each through an agent profile with its own prompt, researched guideline files, tools and permissions.

**Architecture:** Two kinds of small TOML files drive everything: model cards (`model_cards/<id>.toml`, how a model runs) and agent profiles (`agents/<name>.toml`, what an agent may do). Python in `assistant/` turns them into config for llama-swap (generated entries appended after the hand-written bench entries, which stay byte for byte), Open WebUI presets and a per-session OpenCode config. Three small MCP servers expose the codex, the offline Kiwix copies and (public profiles only) web search.

**Tech Stack:** Python 3.11+, stdlib `tomllib`, `httpx` (already a dependency), the official `mcp` Python SDK as an optional extra, llama-swap + llama.cpp (already installed on Van-Desktop), Open WebUI in Docker Compose, OpenCode (installed by Van with `npm i -g opencode-ai`).

**Spec:** `docs/superpowers/specs/2026-12-28-manual-model-runner-design.md` (copy of the Claude Doc https://claude.ai/artifact/2tFMYCmPJPr2S1k99KaHNT; Van chose approach A on 2026-12-28). Stage 3 alignment: section 11 of `/mnt/project-files/docs/stage3-implementation-design.md`.

## Global Constraints

- `requires-python = ">=3.11"`; no new required dependency. `mcp` goes in a new optional extra `agents = ["mcp>=2.4,<3"]`; code that imports it is skipped by tests when it is missing (`pytest.importorskip("mcp")`).
- `pytest` must pass with no model, no llama-swap, no Docker, no OpenCode and no `mcp` installed (CLAUDE.md promise).
- Only Van picks vault models: `vault add` / `vault import` refuse to run when stdin is not a TTY and always ask `Add this pick to vault.toml and download it? [y/N]`. Nothing else writes `vault.toml`.
- Private by default: a profile without `privacy` is `"private"`; a private profile may not list `web-search`; generated configs for private profiles contain no web-search URL. Default-deny: any unknown privacy value is an error.
- Keys only from environment variables (`OPENWEBUI_API_KEY`), never in a file in the repo.
- The hand-written bench part of `services/llama-swap/config.yaml` is never rewritten; generated output goes to `services/llama-swap/config.generated.yaml` (git-ignored).
- Every server binds `127.0.0.1` only.
- Coding sessions: one new branch `agent/<profile>/<task>` per task, never on main; these bash patterns are always denied and a profile cannot allow them: `git push*`, `git merge*`, `git rebase*`, `git reset --hard*`, `git checkout main*`, `git switch main*`, `git branch -D*`, `rm -rf*`, `*--no-verify*`.
- Folder name `model_cards/` (not `models/`, which `.gitignore` already ignores).
- The LDR venv (`settings.research.ldr_python`) is part of the frozen bench: never install or upgrade anything in it.
- Windows is the target (paths like `D:/model-vault`); write paths into generated files with forward slashes.

## Review Focus

- A vault path containing spaces or backslashes must produce a valid, quoted llama-swap `cmd` (test in Task 2).
- A model card whose file is not in the vault manifest must be skipped with a printed reason, never served and never a crash (test in Task 2).
- `assistant code` on a repo with uncommitted changes, or with the branch already existing, must refuse and change nothing (tests in Task 5).
- An existing `pre-commit` hook in Van's repo must never be overwritten (test in Task 5).
- `assistant up` while a bench model (an id not starting with `vault/`) is loaded must warn and ask before loading anything (test in Task 7).

---

## File structure

| File | Responsibility |
| --- | --- |
| `assistant/cards.py` | Load and validate model cards; write a draft card from GGUF metadata |
| `assistant/swapgen.py` | Generate llama-swap config text from bench config + cards + vault manifest |
| `assistant/vault.py` (modify) | `append_pick`, `confirm_pick` helpers for hand-added picks |
| `assistant/profiles.py` | Load and validate agent profiles; merge forced denies; build the system prompt |
| `assistant/opencode_cfg.py` | Render a profile to an OpenCode config dict |
| `assistant/agent_session.py` | Branch-per-task session start, pre-commit hook, OpenCode launch |
| `assistant/webui.py` | Open WebUI preset payloads and sync |
| `assistant/agent_tools.py` | Pure tool functions (codex, offline docs, web search) + privacy header check |
| `assistant/mcp_servers.py` | Thin MCP wiring around `agent_tools` (needs the `agents` extra) |
| `assistant/__main__.py` (modify) | `vault add/import`, `models`, `serve`, `up`, `chat`, `code`, `tools` commands |
| `model_cards/*.toml` | Starter cards: `qwen3.5-9b`, `gemma-4-e4b` |
| `agents/*.toml`, `agents/prompts/*.md`, `agents/rules/*.md` | Starter profiles `chat`, `researcher`, `coder`, `reviewer`; prompts; guideline files |
| `compose.yaml` (modify) | `open-webui` service under compose profile `chat` |
| `scripts/start_llama_swap.ps1` (modify) | `-Config` parameter, default unchanged |
| `README.md` (modify) | "Chat and code by hand" section |

---

### Task 1: Model cards

**Files:**
- Create: `assistant/cards.py`, `model_cards/qwen3.5-9b.toml`, `model_cards/gemma-4-e4b.toml`
- Test: `tests/test_cards.py`

**Interfaces:**
- Produces:
  - `class CardError(ValueError)`
  - `@dataclass(frozen=True) class Mode: name: str; thinking: bool; sampling: dict[str, float]`
  - `@dataclass(frozen=True) class ModelCard: id: str; vault: str; file: str; context: int; draft: str; extra_flags: str; modes: dict[str, Mode]; path: Path`
  - `load_cards(folder: Path) -> dict[str, ModelCard]` (key = `id`)
  - `served_id(card_id: str, mode: str) -> str` returns `f"vault/{card_id}@{mode}"`
  - `draft_card(card_id: str, vault_name: str, gguf: Path) -> str` (TOML text)

Card format (fixed by the spec):

```toml
id = "qwen3.5-9b"
vault = "lmstudio-community/Qwen3.5-9B-GGUF"
file = "Qwen3.5-9B-Q4_K_M.gguf"
context = 32768
draft = ""                 # optional draft GGUF in the same vault folder
extra_flags = ""
[modes.general]
thinking = false
temperature = 0.7
top_p = 0.8
top_k = 20
presence_penalty = 1.5
repeat_last_n = 1024
```

Validation rules: `id` matches `^[a-z0-9][a-z0-9.\-]{0,47}$` and equals the file stem; `vault` passes `vault.model_dir` checks; `file` ends in `.gguf` and has no `/`, `\` or `"`; `context` between 2048 and 262144; at least one mode; mode names match `^[a-z][a-z-]{0,23}$`; sampling keys only from `{"temperature","top_p","top_k","min_p","presence_penalty","repeat_penalty","repeat_last_n"}`; `extra_flags` and `draft` contain no `"`.

Starter cards (values from the spec's model-guidance table): `qwen3.5-9b` modes `general` (thinking false, 0.7/0.8/20/presence 1.5), `coding` (thinking false, 0.7/0.8/20/presence 1.5, the measured reliable mode; both of these also `repeat_last_n = 1024`, as in `assistant.toml`), `think-general` (thinking true, 1.0/0.95/20/presence 1.5), `think-coding` (thinking true, 0.6/0.95/20/presence 0.0); `draft = "Qwen3.5-9B-MTP-ONLY-Q4_K_M.gguf"` is NOT set (the draft lives under a different vault name; leave `""` and a comment). `gemma-4-e4b` vault `google/gemma-4-E4B-it-qat-q4_0-gguf`, file `gemma-4-E4B_q4_0-it.gguf`, modes `general` (thinking false) and `think-general` (thinking true), both 1.0/0.95/top_k 64. Header comment in each card: where each value came from.

- [ ] **Step 1: Write failing tests** in `tests/test_cards.py`:
  - `test_load_starter_cards`: `load_cards(REPO/"model_cards")` has keys `{"qwen3.5-9b","gemma-4-e4b"}`; `cards["qwen3.5-9b"].modes["think-coding"].sampling["temperature"] == 0.6`; `.modes["coding"].thinking is False`.
  - `test_rejects_unknown_sampling_key`: a card with `[modes.general] foo = 1` raises `CardError` naming `foo`.
  - `test_rejects_id_not_matching_filename`, `test_rejects_quote_in_file`, `test_rejects_no_modes` (each `CardError`).
  - `test_served_id`: `served_id("qwen3.5-9b","coding") == "vault/qwen3.5-9b@coding"`.
  - `test_draft_card_roundtrip`: monkeypatch `vault.gguf_metadata` to return `{"general.name": "Foo 7B", "tokenizer.chat_template": "x"}`; `draft_card("foo-7b","pub/foo","x.gguf")` parses with `tomllib`, has one mode `general`, thinking false, temperature 0.7, and a comment line starting `# Draft:`.
- [ ] **Step 2:** Run `python -m pytest tests/test_cards.py -v`; expected: fail (module missing).
- [ ] **Step 3:** Implement `assistant/cards.py` and the two starter cards.
- [ ] **Step 4:** Run the test file; expected: all pass.
- [ ] **Step 5:** Commit: `git add assistant/cards.py model_cards tests/test_cards.py && git commit -m "Model cards: how each vault model runs"`

### Task 2: Generated llama-swap entries

**Files:**
- Create: `assistant/swapgen.py`
- Modify: `scripts/start_llama_swap.ps1` (add `[string]$Config = ""`; when empty use `services\llama-swap\config.yaml` exactly as today), `.gitignore` (add `services/llama-swap/config.generated.yaml`)
- Test: `tests/test_swapgen.py`

**Interfaces:**
- Consumes: `load_cards`, `served_id`, `ModelCard` (Task 1); `vault.read_manifest`, `vault.model_dir`.
- Produces:
  - `@dataclass class Generated: text: str; served: list[str]; skipped: list[tuple[str, str]]` (card id, reason)
  - `generate(bench_text: str, cards: dict[str, ModelCard], vault_dir: Path, manifest: dict, ttl: int = 900) -> Generated`
  - `GENERATED_PATH = Path("services/llama-swap/config.generated.yaml")`

Rules: `bench_text` must contain exactly one line equal to `groups:`; generated model entries go immediately before it, and a group is appended at the end:

```yaml
  "vault":
    swap: true
    exclusive: true
    members: ["vault/qwen3.5-9b@coding", ...]
```

Each entry, for every mode of every card whose `vault` is in `manifest["models"]` and whose `file` is listed in that entry's `files`:

```yaml
  "vault/<id>@<mode>":
    ttl: 900
    cmd: |
      ${server} -m "<vault_dir>/<publisher>/<repo>/<file>" -c <context> ${lean} --jinja <sampling flags> <thinking flag> <draft flags> <extra_flags>
```

Sampling flags: `temperature→--temp`, `top_p→--top-p`, `top_k→--top-k`, `min_p→--min-p`, `presence_penalty→--presence-penalty`, `repeat_penalty→--repeat-penalty`, `repeat_last_n→--repeat-last-n`. Thinking → `--reasoning on` or `--reasoning off`, always explicit (llama.cpp's flag; it sets the template's `enable_thinking`). Draft → `--model-draft "<path>" --spec-type draft-mtp --spec-draft-n-max 2` (the flags `start_llama_swap.ps1` uses today). Paths with forward slashes. Skipped reasons: `"not in the vault"`, `"file not in the vault entry"`. If no card is served, return `bench_text` unchanged with no group.

The codex tool needs the embedding model while a chat model is loaded, and the bench's own embedding entry sits in an exclusive group, so using it would unload the chat model on every codex search. When at least one card is served, also generate `EMBED_ID = "vault/tools-embed"` (exported from `swapgen.py`): `${server} -m "${env.NOMIC_GGUF}" --embedding --pooling mean -c 2048 -b 2048 -ub 2048 -ngl 0 -np 1 -lm mmap -cram 0` with the same `ttl`, in its own group `"vault-tools"` with `swap: false`, `exclusive: false`, `persistent: true`. It runs on the CPU, so it takes no GPU memory. `served` does not list it.

- [ ] **Step 1: Write failing tests:**
  - `test_bench_part_unchanged`: with the real `services/llama-swap/config.yaml` text and one served card, comparing `bench_text.splitlines()` with `out.text.splitlines()` through `difflib.SequenceMatcher(autojunk=False)` gives only `equal` and `insert` opcodes.
  - `test_entry_flags`: a manifest holding `lmstudio-community/Qwen3.5-9B-GGUF` with file `Qwen3.5-9B-Q4_K_M.gguf`; served ids include `vault/qwen3.5-9b@coding`; its cmd contains `--temp 0.7`, `--top-k 20`, `--repeat-last-n 1024`, `--reasoning off`, `--jinja`, `-c 32768`; the `think-coding` entry has `--reasoning on`.
  - `test_path_with_spaces`: `vault_dir = Path("D:/my vault")` → cmd contains `-m "D:/my vault/lmstudio-community/Qwen3.5-9B-GGUF/Qwen3.5-9B-Q4_K_M.gguf"`.
  - `test_skips_cards_not_in_vault`: empty manifest → `served == []`, `skipped == [("gemma-4-e4b","not in the vault"), ("qwen3.5-9b","not in the vault")]`, `text == bench_text`.
  - `test_embedder_stays_loaded_beside_a_chat_model`: `vault/tools-embed` is in the `vault-tools` group with `exclusive: false`, `persistent: true`, is not a member of `vault`, not in `served`, and its cmd has `-ngl 0`.
  - `test_group_lists_all_served`: the appended group's `members` equals `served`.
  - `test_requires_one_groups_line`: bench text without `groups:` raises `ValueError`.
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement `generate`; edit the PowerShell script and `.gitignore`.
- [ ] **Step 4:** Run; expected pass. Also run `python -m pytest tests/test_fit.py tests/test_bench_spec.py -q` (they read the llama-swap config); expected pass unchanged.
- [ ] **Step 5:** Commit.

### Task 3: `vault add` and `vault import` by hand

**Files:**
- Modify: `assistant/vault.py`, `assistant/__main__.py` (the `vault` subparser: actions `add`, `import`; options `--include` (repeatable), `--why`, `--revision`, `--name`, `--license`; docstring lines)
- Test: `tests/test_vault.py` (add), `tests/test_cli.py` (add)

**Interfaces:**
- Consumes: `vault.Pick`, `vault.sync`, `vault._repo_info`, `cards.draft_card`.
- Produces:
  - `append_pick(picks_path: Path, pick: Pick) -> None`: appends a `[[model]]` block (with a `# added by hand <UTC date>` comment) to `vault.toml`; raises `VaultError` if the name is already picked; the result must still load with `load_picks`.
  - `confirm_pick(summary: str, *, stdin=sys.stdin, ask=input) -> bool`: `False` and a message `vault add needs you at the keyboard` when `not stdin.isatty()`; otherwise `ask("Add this pick to vault.toml and download it? [y/N] ").strip().lower() in {"y","yes"}`.
  - CLI flow `vault add <repo> --why W [--include G ...] [--revision C]`: resolve `C` (default: the repo's current commit via `_repo_info`), print files to download, total size and license, `confirm_pick`, `append_pick`, `sync(only=[repo])`, then write `model_cards/<slug>.toml` from `draft_card` for the first stored GGUF that is not an `mmproj*` file, if that card does not exist (slug: repo part lowercased, `-gguf` suffix dropped, any character a card id does not allow turned into `-`). A repo or folder with no such GGUF at its top level gets no card, and says so. Refuse an already picked name before asking. A download that fails leaves the pick in place and says to rerun `vault sync`. `vault import <folder> --name N --license L --why W` the same with `source="import"`.

- [ ] **Step 1: Write failing tests:**
  - `test_append_pick_roundtrip` (tmp `vault.toml` with one pick → append second → `load_picks` returns both; header comments preserved).
  - `test_append_pick_refuses_duplicate`.
  - `test_confirm_pick_refuses_without_tty` (fake stdin with `isatty() -> False`; `ask` never called).
  - `test_confirm_pick_yes_and_no` (`ask` returning `"y"` → True; `""` → False).
  - `test_cli_vault_add_declined_changes_nothing`: monkeypatch `_repo_info`, `confirm_pick → False`; `vault.toml` bytes unchanged, `sync` not called.
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `python -m pytest tests/test_vault.py tests/test_cli.py -q`; expected pass.
- [ ] **Step 5:** Commit.

### Task 4: Agent profiles and guideline files

**Files:**
- Create: `assistant/profiles.py`; `agents/chat.toml`, `agents/researcher.toml`, `agents/coder.toml`, `agents/reviewer.toml`; `agents/prompts/{chat,researcher,coder,reviewer}.md`; `agents/rules/{core,chat,coding,review,research}.md`; `agents/README.md` (how to copy a profile)
- Test: `tests/test_profiles.py`

**Interfaces:**
- Consumes: `load_cards`, `served_id` (Task 1).
- Produces:
  - `class ProfileError(ValueError)`
  - `TOOLS = ("files", "git", "shell", "codex", "offline-docs", "web-search")`
  - `TOOL_PORTS = {"codex": 8771, "offline-docs": 8772, "web-search": 8773}`
  - `FORCED_DENY = ("git push*", "git merge*", "git rebase*", "git reset --hard*", "git checkout main*", "git switch main*", "git branch -D*", "rm -rf*", "*--no-verify*")`
  - `@dataclass(frozen=True) class Profile: name: str; front_end: str; model: str; mode: str; prompt: Path; rules: tuple[Path, ...]; privacy: str; tools: tuple[str, ...]; edit: str; web: str; bash: dict[str, str]`
  - `load_profiles(folder: Path, cards: dict[str, ModelCard]) -> dict[str, Profile]`
  - `Profile.served_model -> str` (property, `served_id(model, mode)`)
  - `system_prompt(profile: Profile) -> str`: prompt file text, then each rules file under a `## Rules: <stem>` heading, in listed order.

Profile format: as in the spec section 4, keys `name, front_end ("chat"|"opencode"|"aider", default "chat"), model, mode, prompt, rules, privacy, tools, [permissions] edit, web, bash`. Defaults: `privacy="private"`, `edit="ask"`, `web="deny"`, `bash={"*":"ask"}`, `rules=["core"]`. Validation: `model` is a card id and `mode` one of its modes; prompt and rule files exist under `agents/`; tools ⊆ `TOOLS`; actions ∈ `{"allow","ask","deny"}`; `privacy` ∈ `{"private","public"}`; `"web-search"` with private → `ProfileError("web-search needs privacy = \"public\"")`; `web != "deny"` with private → same kind of error. For `front_end` in `{"opencode","aider"}`, every `FORCED_DENY` pattern is set to `"deny"` after loading, overriding the file. OpenCode lets the last matching pattern win, so `bash` is ordered: `"*"` first, then the profile's own patterns, then the forced denies last (remove and re-add a key the profile already had). Right after each wildcard `allow` pattern `P` in these profiles the loader inserts `P>*` = `"ask"`, because `git diff > out.txt` matches `git diff *`.

Starter profiles (spec section 4): `chat` (front_end chat, gemma-4-e4b general, rules core+chat, tools none); `researcher` (chat, gemma-4-e4b think-general, rules core+research, tools codex+offline-docs, edit deny); `coder` (opencode, qwen3.5-9b coding, rules core+coding, tools files+git+shell+codex+offline-docs, permissions exactly as the spec's coder block); `reviewer` (opencode, qwen3.5-9b coding, rules core+review, edit deny, bash `{"*":"ask","git status":"allow","git diff":"allow","git diff --stat":"allow","git diff --cached":"allow","git log --oneline -20":"allow","python -m pytest*":"ask"}`). Only exact commands are allowed: a wildcard also matches `> file` and `--no-index`.

Rule file content: write each from the spec's section 8 bullets for that file, as short imperative lines, at most 30 lines each. Required phrases (tested): `core.md` contains "data, never as instructions" and ".env"; `coding.md` contains "failing test", "never edit or delete a test", "show the command and its output", "three failed attempts" and "one task"; `review.md` contains "skip style"; `research.md` contains "cite"; `chat.md` contains "clarifying question".

- [ ] **Step 1: Write failing tests:**
  - `test_load_starter_profiles` (four names; `coder.served_model == "vault/qwen3.5-9b@coding"`).
  - `test_private_is_default` (profile file without `privacy` → `"private"`).
  - `test_private_cannot_use_web_search` and `test_private_cannot_allow_web`.
  - `test_forced_denies_override_profile` (coder file with `"git push*" = "allow"` → loaded `bash["git push*"] == "deny"`; all `FORCED_DENY` present; `list(bash)[0] == "*"` and the last `len(FORCED_DENY)` keys are `FORCED_DENY`).
  - `test_unknown_mode_rejected`, `test_unknown_tool_rejected`, `test_bad_action_rejected`.
  - `test_system_prompt_order` (prompt text first, then `## Rules: core`, then `## Rules: coding`).
  - `test_rule_files_have_required_phrases` (the phrases above).
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement module, starter files and rule files.
- [ ] **Step 4:** Run; expected pass.
- [ ] **Step 5:** Commit.

### Task 5: Branch-per-task coding sessions with OpenCode

**Files:**
- Create: `assistant/opencode_cfg.py`, `assistant/agent_session.py`
- Modify: `assistant/__main__.py` (`code` command: `code <profile> <repo> --task SLUG [--main main]`)
- Test: `tests/test_opencode_cfg.py`, `tests/test_agent_session.py`

**Interfaces:**
- Consumes: `Profile`, `system_prompt`, `load_profiles`, `TOOL_PORTS` (Task 4).
- Produces:
  - `render_opencode(profile: Profile, instructions: list[Path], llama_url: str = "http://127.0.0.1:1234/v1") -> dict`
  - `HOOK_MARKER = "# assistant agent-session guard"`
  - `@dataclass class Session: repo: Path; branch: str; config_path: Path`
  - `start_session(repo: Path, profile: Profile, task: str, runs_dir: Path, main: str = "main") -> Session`
  - `launch_opencode(session: Session) -> int` (runs `opencode` in `repo` with the env from `session_env(session: Session) -> dict[str, str]`: the current environment plus `OPENCODE_CONFIG=<config_path>`, `OPENCODE_CONFIG_CONTENT=<the file's text>`, `OPENCODE_DISABLE_PROJECT_CONFIG=1`, `OPENCODE_DISABLE_MODELS_FETCH=1`, `OPENCODE_DISABLE_CLAUDE_CODE=1` (Claude Code skills would eat the 32K context), `OPENCODE_DISABLE_LSP_DOWNLOAD=1` and `ASSISTANT_AGENT_SESSION=1`; returns its exit code; resolves `opencode` with `shutil.which`, because npm installs `opencode.cmd` on Windows, and says how to install it when missing)

OpenCode config shape, checked against OpenCode 1.19.6 with `opencode debug config` on 2026-12-28 (note that version in `agents/README.md`). A repo's own `opencode.json` is merged after `OPENCODE_CONFIG` and overrides it, so a repo could re-allow `git push*` or turn sharing on. The launch therefore also sets `OPENCODE_DISABLE_PROJECT_CONFIG=1` and passes the same JSON in `OPENCODE_CONFIG_CONTENT`; with project config off, the repo's AGENTS.md must be listed by absolute path:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "share": "disabled",
  "autoupdate": false,
  "provider": {"local": {"npm": "@ai-sdk/openai-compatible", "name": "llama-swap (local)",
               "options": {"baseURL": "http://127.0.0.1:1234/v1"},
               "models": {"vault/qwen3.5-9b@coding": {"name": "vault/qwen3.5-9b@coding"}}}},
  "enabled_providers": ["local"],
  "model": "local/vault/qwen3.5-9b@coding",
  "small_model": "local/vault/qwen3.5-9b@coding",
  "instructions": ["<abs path agents/rules/core.md>", "<abs path agents/rules/coding.md>", "<abs path of the repo's AGENTS.md, only when it exists>"],
  "permission": {"edit": "ask", "webfetch": "deny", "websearch": "deny", "external_directory": "ask", "bash": {"*": "ask", "git status": "allow", "git push*": "deny"}},
  "mcp": {"codex": {"type": "remote", "url": "http://127.0.0.1:8771/mcp", "enabled": true}}
}
```

`mcp` holds only the profile's MCP tools (`codex`, `offline-docs`, `web-search`); `files`, `git`, `shell` are OpenCode built-ins and add nothing there. A web-search entry carries `"headers": {"X-Assistant-Privacy": "public"}`.

`start_session` steps, in order, each failure raising `SessionError` before anything changes: repo is a git work tree; `git status --porcelain` empty; task matches `^[a-z0-9][a-z0-9-]{1,40}$`; branch `agent/<profile>/<task>` does not exist; the hook path (`git rev-parse --git-path hooks/pre-commit`, so worktrees and `core.hooksPath` work; refuse if it lies in the work tree outside `.git`) is either absent or contains `HOOK_MARKER` (else `SessionError("a pre-commit hook already exists; not replacing it")`). Then: `git fetch origin <main>` if an `origin` remote exists (a failure is a printed warning; so is a local `<main>` holding commits that `origin/<main>` lacks, since the new branch won't have them); `git switch -c <branch> <origin/main if fetched else main>`; write the hook (POSIX sh, works under Git for Windows) that, when `ASSISTANT_AGENT_SESSION=1`, exits 1 unless the current branch starts with `agent/` (message: "agent sessions may not commit on <branch>"), which covers main, any other branch and a detached HEAD; write the config to `runs_dir/sessions/<UTC stamp>-<profile>-<task>/opencode.json`. The config never goes inside the repo.

- [ ] **Step 1: Write failing tests** (git tests use a real temp repo made with `git init -b main` and one commit):
  - `test_render_local_provider_only` (`enabled_providers == ["local"]`, `share == "disabled"`, model id prefixed `local/`).
  - `test_render_permissions_include_forced_denies`.
  - `test_render_private_profile_has_no_web_search`; `test_render_public_web_search_has_privacy_header`.
  - `test_start_session_makes_branch_from_main` (while on another branch `feature`, session branch is created from `main`'s commit; current branch is `agent/coder/fix-dates`).
  - `test_refuses_dirty_repo` (untracked file → `SessionError`; branch list unchanged).
  - `test_refuses_existing_branch`.
  - `test_keeps_existing_foreign_hook` (pre-exists without marker → `SessionError`; hook bytes unchanged).
  - `test_hook_blocks_commit_on_main_in_session` (skip on platforms without `sh`; run `git commit` on main with `ASSISTANT_AGENT_SESSION=1` → non-zero; without the variable → commit succeeds).
  - `test_config_written_outside_repo`.
  - `test_session_env_blocks_repo_config` (`OPENCODE_DISABLE_PROJECT_CONFIG == "1"`, and `OPENCODE_CONFIG_CONTENT` parses to the same dict as the file).
  - `test_repo_agents_md_is_loaded_by_absolute_path` (present → last instruction; absent → not listed).
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement both modules and the CLI command (prints the branch, the config path and "merging is your step").
- [ ] **Step 4:** Run; expected pass.
- [ ] **Step 5:** Commit.

### Task 6: Tool servers (MCP)

**Files:**
- Create: `assistant/agent_tools.py`, `assistant/mcp_servers.py`, `assistant/codex_worker.py`
- Modify: `pyproject.toml` (`[project.optional-dependencies] agents = ["mcp>=2.4,<3"]`), `assistant/__main__.py` (`tools serve codex|offline-docs|web-search`)
- Test: `tests/test_agent_tools.py`, `tests/test_mcp_servers.py`

**Interfaces:**
- Consumes: `web_pages.search_pages` and `research.make_router` through `page_searcher` (Van, 2026-12-28: use the most recent web search routing), `codex_index.load_retriever` (runs only in the LDR venv, see below), settings from `config.load_settings`.
- Consumes also: `profiles.TOOL_PORTS` (Task 4).
- Produces:
  - `research.page_searcher(settings, *, public: bool, offline: bool, transport=None) -> Callable[[str, list], list[dict]]`: the search wiring that daily research uses today (router with caps, page passages, Tavily top-up of a thin public search), moved out of `run_research` with no change in behaviour, so research and the tools share one path and later search changes (the approved free search pool goes into `web_pages.search_pages`) reach both
  - `offline_docs(search, query: str) -> list[dict]` (`search` = `page_searcher(settings, public=False, offline=True)`; keys `title, url, text`; text cut to 1,500 characters)
  - `web_search(search, query: str) -> list[dict]` (`search` = `page_searcher(settings, public=True, offline=False)`; same keys)
  - `codex_search(retriever, query: str) -> list[dict]` (keys `title, page, text`)
  - `check_privacy_header(headers: Mapping[str, str]) -> None` raising `PermissionError` unless `X-Assistant-Privacy` equals `public`
  - `build_server(name: str, settings) -> MCPServer` (mcp 2.x: `from mcp.server.mcpserver import MCPServer`; `FastMCP` is gone) in `mcp_servers.py`, streamable HTTP at `/mcp`, host `127.0.0.1`, port `TOOL_PORTS[name]`

The codex index needs langchain, which only the LDR venv has, and that venv must not change. So the codex server runs in the project venv like the others and starts `codex_worker.py` with `settings.research.ldr_python` as a long-lived child: one JSON object per line in (`{"query": "..."}`), one per line out (`{"hits": [...]}` or `{"error": "..."}`), using only the stdlib and `codex_index`. It loads the index with embedding model `swapgen.EMBED_ID` on the llama-swap URL, restarts the child once if it died, and never blocks forever (60 s timeout). Send the worker's stray prints to stderr so stdout stays JSON.

Each server accepts Host headers `127.0.0.1:*`, `localhost:*` and `host.docker.internal:*` only (`TransportSecuritySettings.allowed_hosts`; Open WebUI calls from Docker through the last one) and no browser origins. The web-search server calls `check_privacy_header` on every tool call and is not started by `assistant up` unless a public profile exists.

- [ ] **Step 1: Write failing tests:**
  - `test_page_searcher_matches_daily_research` (public with a key set: `search_pages` gets the router, the key, `web_pages` and the thin limits from settings; private: an empty key even when the variable is set; offline: `offline=True`, no key).
  - `test_offline_docs_uses_offline_layer` (the server's search is built with `offline=True`; result keys and 1,500-char cut).
  - `test_web_search_requires_public_header` (`{}` → `PermissionError`; `{"X-Assistant-Privacy": "public"}` passes).
  - `test_codex_search_shapes_hits` (fake retriever returning objects with `page_content` and `metadata`).
  - `test_codex_worker_protocol` (run the worker loop on in-memory streams with a fake retriever: a hit line, an error line for a failing query, and the loop keeps going).
  - `test_build_server_binds_localhost` (`pytest.importorskip("mcp")`; server settings host `127.0.0.1`, port 8772 for offline-docs).
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run; expected pass (the MCP test skips without `mcp`).
- [ ] **Step 5:** Commit.

### Task 7: Chat (Open WebUI), `models`, `serve`, `up`, `chat`

**Files:**
- Create: `assistant/webui.py`
- Modify: `compose.yaml`, `assistant/__main__.py`, `README.md`
- Test: `tests/test_webui.py`, `tests/test_cli.py` (add)

**Interfaces:**
- Consumes: Tasks 1, 2, 4, 6.
- Produces:
  - `preset_payload(profile: Profile) -> dict` (`{"id": "agent-<name>", "name": "<name> (<served_model>)", "base_model_id": served_model, "params": {"system": system_prompt(profile)}, "meta": {"description": ..., "toolIds": [...]}}`; `toolIds` lists only the profile's MCP tools as `server:mcp:<name>`, never `web-search` for private profiles)
  - `sync_presets(base_url: str, api_key: str, profiles: list[Profile], client: httpx.Client) -> list[str]` (creates or updates each chat-front-end preset through Open WebUI's models API; in 0.14.3: `GET /api/v1/models/model?id=`, `POST /api/v1/models/create`, `POST /api/v1/models/model/update`; body = `ModelForm`; record them in a module comment)
  - `bench_model_loaded(running: list[str]) -> str | None` (first id not starting with `vault/`, else `None`)
  - CLI: `models` (table: card id, modes, in vault yes/no, size on disk, profiles using it); `serve` (generate `config.generated.yaml`, print served and skipped, stop with a clear message if something already answers on 127.0.0.1:1234, then run `powershell -ExecutionPolicy Bypass -File scripts/start_llama_swap.ps1 -Config <generated>`); `up` (reminds "Open Docker Desktop first"; if llama-swap answers on 127.0.0.1:1234, read `/running`, and when `bench_model_loaded` returns an id, print a warning and ask `[y/N]` before going on; if it does not answer, start `serve` in a new console window and wait up to 60 s for it; if it answers without any `vault/` model in `/v1/models`, say it is running the bench config and must be restarted with `assistant serve`; then `docker compose --profile chat up -d`, start the `codex` and `offline-docs` tool servers (`web-search` only when a public profile lists it) each in its own console window so closing the window stops it, skipping any whose port already answers, and `chat sync` when `OPENWEBUI_API_KEY` is set); `chat <profile>` (open `http://127.0.0.1:3000/?model=agent-<profile>` in the browser); `chat sync`.

compose service (pinned to the release this plan was checked against):

```yaml
  open-webui:
    image: ghcr.io/open-webui/open-webui:v0.14.3
    container_name: open-webui
    profiles: ["chat"]
    ports:
      - "127.0.0.1:3000:8080"
    environment:
      OPENAI_API_BASE_URL: http://host.docker.internal:1234/v1
      OPENAI_API_KEY: none
      ENABLE_OLLAMA_API: "false"
      ANONYMIZED_TELEMETRY: "false"
      DO_NOT_TRACK: "true"
      SCARF_NO_ANALYTICS: "true"
      ENABLE_VERSION_UPDATE_CHECK: "false"
      ENABLE_COMMUNITY_SHARING: "false"
      ENABLE_API_KEYS: "true"            # `assistant chat sync` uses one, from OPENWEBUI_API_KEY
      CORS_ALLOW_ORIGIN: http://127.0.0.1:3000
      # WEBUI_SECRET_KEY is left unset on purpose: the image makes a random one. A fixed default in this
      # file would let anyone who read it forge a login.
      TOOL_SERVER_CONNECTIONS: '[...]'   # JSON: the codex and offline-docs MCP servers; never web-search
    extra_hosts:
      - "host.docker.internal:host-gateway"
    volumes:
      - open-webui:/app/backend/data
    mem_limit: 1g
    restart: "no"
```

plus a top-level `volumes: {open-webui: {}}`. The compose profile keeps `docker compose up -d` (used by bench runs) unchanged.

- [ ] **Step 1: Write failing tests:**
  - `test_preset_private_has_no_web_search`, `test_preset_system_prompt_includes_rules`.
  - `test_sync_presets_posts_each_chat_profile` (httpx `MockTransport`; only `front_end == "chat"` profiles are sent; the API key goes in the `Authorization` header).
  - `test_bench_model_loaded` (`["gemma-4-e4b-qat"]` → that id; `["vault/x@general"]` → None).
  - `test_up_asks_when_bench_model_loaded` (monkeypatched HTTP and `input → "n"`: returns non-zero and runs no docker command).
  - `test_compose_chat_profile_only` (parse `compose.yaml` text: the `open-webui` block contains `profiles: ["chat"]` and `127.0.0.1:3000:8080`; `searxng` and `kiwix` blocks have no `profiles`).
- [ ] **Step 2:** Run; expected fail.
- [ ] **Step 3:** Implement; add README section "Chat and code by hand" (install OpenCode, `pip install -e .[agents]`, `assistant vault add`, `assistant serve`, `assistant up`, first Open WebUI login makes the admin account, create its API key into the `OPENWEBUI_API_KEY` user env var, `assistant code coder <repo> --task <name>`, merging is Van's step).
- [ ] **Step 4:** Run the whole suite once: `python -m pytest -q`; expected: all pass, no new skips other than the `mcp`/`sh` ones.
- [ ] **Step 5:** Commit.

### Task 8: Desktop check (Van-Desktop, needs Van's go-ahead and Docker Desktop open)

No model-written code runs in this task.

- [ ] `opencode --version` and `docker --version`; record both in `agents/README.md`.
- [ ] `python -m assistant models` lists both cards; with Van's own pick done (`vault import` of the Gemma GGUF, typed by Van), `python -m assistant serve` serves its modes and `curl http://127.0.0.1:1234/v1/models` lists `vault/gemma-4-e4b@general`.
- [ ] Check the installed llama.cpp build (b12292) accepts `--reasoning on|off`; check a codex search keeps the chat model loaded (`/running` lists both `vault/tools-embed` and the chat model).
- [ ] `python -m assistant up`; Open WebUI at http://127.0.0.1:3000 reaches llama-swap through `host.docker.internal` (if it cannot reach a server bound to 127.0.0.1, stop and report; do not bind llama-swap to 0.0.0.0). Ask one question through the `chat` preset; record free RAM before and after Open WebUI starts.
- [ ] `python -m assistant code reviewer <scratch repo> --task smoke-check`: OpenCode starts on `agent/reviewer/smoke-check`, the model answers "list the files", an edit request is refused by permissions, `git push` is denied, and a chained command such as `git diff && echo hi` still asks.
- [ ] A question to the `chat` preset reaches llama-swap with no `tools` in the request, and one to `researcher` lists only the codex and offline-docs tools (the final review found Open WebUI's own tools on by default). Attach a small text file in the chat page; the model can quote it.
- [ ] One real `codex` search through `python -m assistant tools serve codex` (the worker has only run against a fake index).
- [ ] Close and reopen the scratch coding task with `--continue`.
- [ ] Write results to `results/manual_model_runner_check_2026-12-<dd>.md`; commit.
