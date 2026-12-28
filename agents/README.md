# Agent profiles

Each `<name>.toml` here is one agent: which model and mode it uses, its prompt, its rules, its tools and its permissions.

| Profile | What it is for |
| --- | --- |
| `chat` | Plain questions, no tools |
| `researcher` | Searches the codex and offline copies, cannot edit |
| `coder` | Writes code with OpenCode, one branch per task |
| `reviewer` | Reads code and runs tests, cannot edit |

## Make your own

1. Copy a profile, for example `coder.toml` to `tidier.toml`.
2. Set `name` to the new file name without `.toml`: lowercase letters, digits and `-`, up to 31 characters, starting with a letter.
3. Set `model` to a card id from `model_cards/` and `mode` to one of that card's modes.
4. Change the prompt, rules, tools or permissions as you like. A prompt file must be inside `agents/`. Rules are file names in `agents/rules/` without `.md`.

## Settings

| Key | Values | If left out |
| --- | --- | --- |
| `front_end` | `chat`, `opencode`, `aider` | `chat` |
| `rules` | names from `agents/rules/` | `["core"]` |
| `privacy` | `private`, `public` | `private` |
| `tools` | `files`, `git`, `shell`, `codex`, `offline-docs`, `web-search` | none |
| `edit` (under `[permissions]`) | `allow`, `ask`, `deny` | `ask` |
| `web` (under `[permissions]`) | `allow`, `ask`, `deny` | `deny` |
| `bash` (under `[permissions]`) | command pattern = `allow`, `ask` or `deny` | `{ "*" = "ask" }` |

`core` rules always apply and come first, whether or not `rules` lists them.

A private profile cannot use `web-search` and cannot allow or ask for web access.

In `bash`, the last matching pattern wins. For `opencode` and `aider` profiles these are always denied, whatever the file says: `git push*`, `git merge*`, `git rebase*`, `git reset --hard*`, `git checkout main*`, `git switch main*`, `git branch -D*`, `rm -rf*`, `*--no-verify*`, `git *--output*` (it writes a file).

In those profiles, an `allow` pattern may only have one wildcard, a single `*` at the very end, and must name a command and a subcommand, then a space, before it: `git diff *` works. `git *`, `git diff*`, `python -m *`, `git diff * --stat` and `git log -?` are refused, so use `ask` for them.

A wildcard `allow` still asks when the command holds a `>`, because `git diff > out.txt` writes a file. It does not stop options such as `git diff --no-index`, which reads files outside the repo, so prefer exact commands as the starter profiles do.

A misspelt or unknown key stops the profile from loading, and the message names the file.

## Start a coding session

Install OpenCode once with `npm i -g opencode-ai`, start the servers with `python -m assistant up`, then:

```powershell
.\.venv\Scripts\python.exe -m assistant code coder C:\path\to\repo --task fix-dates
```

This works with profiles whose `front_end` is `opencode`. llama-swap must serve the profile's model. A tool server that is not running is only noted. Your repo needs a clean work tree and at least one commit. The command:

1. Makes the branch `agent/coder/fix-dates` from `main` (`--main NAME` picks another). If there is an `origin` remote it fetches first.
2. Adds a `pre-commit` hook that stops an agent session from committing outside `agent/` branches. It never replaces a hook of your own; if you have one, the session does not start.
3. Writes the session's OpenCode config under `runs/sessions/` and starts OpenCode. Merging the branch is your step.

To go on with a task, check out its branch and run the same command with `--continue`. Unfinished changes may be there. Do not reopen the task with plain `opencode`: that has none of the profile's rules.

Do not log OpenCode in to an account or server that supplies a remote config. That config is loaded too, and it could loosen the rules.

The config never goes inside the repo you work in. If the runs folder is inside it, as when you work on this project itself, the config goes under `.local-ai-assistant/sessions` in your home folder, and the command says so.

A repo's `opencode.json` and `.opencode` folder are ignored. The repo's `AGENTS.md` is still read. Inherited `OPENCODE_` environment variables are dropped, except `OPENCODE_GIT_BASH_PATH`. API keys and tokens are dropped too, by name (such as `HF_TOKEN` or anything ending in `_KEY`).

Your global OpenCode config is still used, so themes and key bindings work. It must not change what an agent may do. The session does not start, and names the file, when a global config:

- has `permission`, `agent`, `mode`, `plugin`, `mcp` or `tools` (or `permissions`, `agents`, `plugins`) in `opencode.json`, `opencode.jsonc` or `config.json`;
- cannot be read as JSON with comments, or is the old `config` file;
- has a non-empty `agent`, `mode`, `plugin` or `tool` folder (or `agents`, `modes`, `plugins`, `tools`).

The places checked are `~/.config/opencode` (or `$XDG_CONFIG_HOME/opencode`), `~/.opencode` and the folder for an administrator's config (`%ProgramData%\opencode` on Windows). Move the file away or remove those keys, then start again.

The command patterns and the hook catch ordinary mistakes. They are not a sandbox, so read what you approve.

The config format was checked against OpenCode 1.19.6 with `opencode debug config`. If you use another version, check it again.
