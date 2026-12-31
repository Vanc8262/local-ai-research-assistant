# Model dropdown, Add model, "+" button and desktop shortcut

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development.

**Goal:** Van's four changes after first using the local chat (2026-12-30): the model switch is a dropdown that starts empty; an Add model button imports models into the vault; New chat is a "+" beside the Chats title and is gone from the main window; a desktop shortcut starts the chat.

**Spec:** `docs/superpowers/specs/2026-12-30-local-model-chat-design.md`, as changed below. The Global Constraints of `2026-12-30-local-chat-phase-1.md` still hold, with these two changes.

## Changes to earlier rules

- **A pick may now be made in the page.** `vault.toml` still changes only for a model Van chooses: the page shows the files, size, license and reason first, and the "Add to vault" press is the yes. Only a signed-in page can do it. The command line keeps its typed yes.
- **The app may now contact Hugging Face**, and nothing else outside this PC, only after Van types a model name there and presses a button. It sends the model name and never any chat text. Everything the vault refuses (pickle, code, wrong hash, a template that reaches for Python internals) stays refused.

## Decisions

| Question | Decision |
| --- | --- |
| Empty by default | Nothing is chosen when the page opens, and no model is loaded, until Van chooses. If a model is already loaded or loading (a refresh, a second window), the dropdown shows that one |
| Sending with nothing chosen | Send is off, and the box says "Choose a model first." |
| "+" | Opens the start screen with the box focused. The chat is created by its first message, so empty "New chat" rows no longer pile up |
| Where models come from | "On this PC": GGUF files under `models_dir` that are not in the vault or carded yet. "Hugging Face": a pasted name or address, then one GGUF from the list. No free path entry: the page never names a path |
| Card for a new model | `cards.draft_card`, plus a `[chat]` table with the name Van gives, basis "untested", and a thinking mode when the chat template has `enable_thinking` |
| Shortcut | `Local chat` on the desktop and in the Start menu, starting `python -m assistant app` from the repo's venv in a minimised window |

## API (Tasks 2 and 3 both build to this)

- `GET /api/models/found` -> `{"models_dir": str, "files": [{"id", "file", "folder", "bytes", "label", "license", "fits", "problem"}]}`. `id` is opaque and only valid for this process. `folder` is relative to `models_dir`. `label` is a suggested name. `license` may be "". `fits` is false when the file is larger than the graphics card's memory, null when that is unknown. `problem` is "" or why it cannot be added.
- `POST /api/models/look` `{"repo"}` (a name `publisher/repo` or a huggingface.co address) -> `{"repo", "revision", "license", "files": [{"file", "bytes", "label", "fits", "problem"}]}`, GGUF weights only.
- `POST /api/models/add` `{"source": "pc", "id", "label", "why", "license"}` or `{"source": "hub", "repo", "revision", "file", "label", "why"}` -> 202. One at a time: a second is 409 `adding`.
- `POST /api/models/add/cancel` -> 202. `POST /api/models/add/dismiss` -> 204, clears a finished or failed one.
- `GET /api/status` gains `"adding": null | {"label", "state", "done_bytes", "total_bytes", "message", "model_id", "can_cancel", "stored"}`, with `state` one of `copying`, `downloading`, `checking`, `starting`, `done`, `failed`, `cancelled`. `model_id` is set when `done`. `can_cancel` is true until the restart begins, also while the add waits for a reply (`starting`). `stored` says whether the model is in the vault, whatever the state. A failed or cancelled add's `message` names the model and stands alone.
- Refusals are 409 `{"code", "message"}` with a sentence Van can act on.

### Task 1 and 3: the page (`chat_ui/`), one builder

1. A labelled dropdown "Model" in the header in place of the cards. First option "Choose a model", value empty. Options: the installed models by name; models that are missing files are listed but off, with the reason. Choosing one loads it, as pressing a card did. Beside it: the role line, the state line ("Loaded and ready", "Loading, usually about 17 seconds" with the bar), and the note. A native `<select>` is preferred: it works with keyboard, touch and screen readers. While a load or an answer runs, it is off and says why.
2. "Add model" button beside the dropdown. It opens a dialog (native `<dialog>`, Escape closes, focus returns) with two choices, "On this PC" and "Hugging Face"; pick a file; then name, reason ("Added from the chat" to start with) and license; the summary (file, size, license, where it goes: "Copied into your vault. The original stays where it is." or "Downloaded into your vault from huggingface.co."); a plain warning when it does not fit the graphics card; "Add to vault". Progress shows in the header with Cancel, also after a refresh. When done: "Gemma 3 12B is ready to choose." It is not selected or loaded by itself.
3. Chats heading with a "+" button at its right (accessible name "New chat", title "New chat", at least 44 px). The start screen's heading is "Ask something, or pick a chat." with no New chat button. Existing empty chats stay until deleted.
4. Keep: the memory block, "Free the graphics card", Retry on and Compare, drafts, focus rules, header height about 120 px or less at 1440, no page scroll sideways at 390.

### Task 2: the server

1. `assistant/chat/add_model.py`: finds, looks, adds. Uses `vault.preview_repo`, `import_local`, `add`, `append_pick`; the checks the command line does in `_hand_pick` and the card writing in `_write_card` move to a shared place both use, with the command line's behaviour unchanged.
2. An import stores only the chosen GGUF and the side files next to it, not other quants in the folder: `import_local`, `preview_folder` and `Pick` accept `include` for imports too. A file split in parts is refused with a reason.
3. The work runs off the event loop, with real byte progress, and can be cancelled. The pick goes into `vault.toml` only after the files are stored; a failed or cancelled add leaves no partial files, no pick and no card. Check free disk space first (`shutil.disk_usage`), with 5 GB to spare.
4. When stored: read the catalog again and restart the model server with it, only while no load or reply runs (wait for them), without losing chats. Loading and sending meanwhile are refused with a plain sentence.
5. Nothing typed in the dialog goes to a log beyond what the vault's own run log records today. A closing app cancels an add and exits promptly. An add that only waits for a reply or a load to end is stored by then: closing keeps the model, and the next start offers it.
6. README and `vault.py`/`vault.toml` wording: the new rule on picks, and that Hugging Face is contacted for this only.

### Task 4: the shortcut

1. `scripts/make_shortcut.ps1` (Windows PowerShell 5.1): makes `Local chat.lnk` on the desktop (`[Environment]::GetFolderPath("Desktop")`, which follows OneDrive) and in the Start menu, target the repo's `.venv\Scripts\python.exe`, arguments `-m assistant app --from-shortcut`, start folder the repo, minimised window, own icon (`scripts/local-chat.ico`, made from the page's icon). Running it again replaces them. It stops with a clear message if the venv or the built page is missing.
2. `--from-shortcut`: a start that fails shows its message in a Windows message box, since the window closes at once. Pressing the shortcut while the chat runs opens the page, as a second start does today.
3. Closing the minimised window stops the chat and frees the graphics card.
4. README: how to make it and how to stop the chat.

### Task 5: whole app

Browser check here, full suites, review, then on Van-Desktop: both sources with a test vault folder, the shortcut, and the PR.
