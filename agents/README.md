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

In those profiles, an `allow` pattern with `*` or `?` must name a command and a subcommand, then a space, before the first wildcard: `git diff *` works. `git *`, `git diff*` and `python -m *` are refused, so use `ask` for them.

A misspelt or unknown key stops the profile from loading, and the message names the file.

## Start a coding session

Install OpenCode once with `npm i -g opencode-ai`, have llama-swap running with the profile's model, then:

```powershell
.\.venv\Scripts\python.exe -m assistant code coder C:\path\to\repo --task fix-dates
```

This works with profiles whose `front_end` is `opencode`. Your repo needs a clean work tree and at least one commit. The command:

1. Makes the branch `agent/coder/fix-dates` from `main` (`--main NAME` picks another). If there is an `origin` remote it fetches first.
2. Adds a `pre-commit` hook that stops an agent session from committing outside `agent/` branches. It never replaces a hook of your own; if you have one, the session does not start.
3. Writes the session's OpenCode config under `runs/sessions/` and starts OpenCode. Merging the branch is your step.

The runs folder must be outside the repo you work in. To run a session on this project itself, set `runs_dir` in `assistant.toml` to a folder elsewhere.

The session uses its own config only. A repo's `opencode.json` and `.opencode` folder are ignored, and so is your global OpenCode config, including its theme and key bindings. The repo's `AGENTS.md` is still read. Do not keep an OpenCode config in `~/.opencode`: it is still merged and can loosen the permissions.

The command patterns and the hook catch ordinary mistakes. They are not a sandbox, so read what you approve.

The config format was checked against OpenCode 1.19.6 with `opencode debug config`. If you use another version, check it again.
