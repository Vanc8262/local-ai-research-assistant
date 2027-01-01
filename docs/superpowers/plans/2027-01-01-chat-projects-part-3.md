# Projects, part 3: public projects and Gemini Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Van can make a project public, and then ask Google's free Gemini models in it, while nothing private ever leaves the PC.

**Architecture:** A project is private or public, and in a public project each chat is private or public too. A public chat is given only what may leave the PC, whichever model answers, so it never becomes unusable for Gemini halfway. All requests that leave the PC go through one module, `outside.py`, which holds the only clients that can reach the internet and checks the project, the chat, every mark and a scan for keys right before it sends. A file may leave only when its content is on GitHub in a public repo right now, or when Van released that exact content.

**Tech Stack:** Python 3.11+, FastAPI, SQLite, httpx, React and TypeScript, pytest, vitest. No new package.

**Spec:** `docs/superpowers/specs/2026-12-30-local-model-chat-design.md`, sections "Privacy and security" and "Second security review", and the plan approved on 2026-12-31 (https://claude.ai/artifact/FExkoHswrfbi9ZU9eyrR5T). What matters here is repeated below. Van said "Start part 3" on 2027-01-01.

## Global Constraints

- Default-deny: an unknown or missing privacy, mark, answer of GitHub or file hash counts as private. Any doubt or error keeps the content on the PC.
- The app never falls back from a local model to a cloud one, and never picks a cloud model by itself.
- Nothing leaves the PC for a private project or a private chat: no model call and no question to GitHub.
- Only `assistant/chat/outside.py` may open a connection to the internet for this part. The engine, the routes and the other modules cannot reach its clients.
- The key comes from `GEMINI_API_KEY` in the environment. It never reaches the page, the database, a log, an exception's text or the terminal.
- Text of chats, notes, files, file names, repo names and folder paths never goes into a log, the terminal or an exception's text. That includes the body of an error from Google or GitHub.
- Codex passages are not part of projects and stay out.
- Making a project public, releasing a file, a notes line or a chat, and seeing full paths: desktop only. A paired phone or laptop may use public chats and take a project back to private. New routes for it are added to `OUTSIDE` in `locks.py`.
- Drafts of notes and recaps run on a local model only.
- Nothing in the repo or in git is changed by the app, also no `git fetch`.
- No Python test needs Windows, a model, a key, Node or a network. A test that would reach the internet must fail.
- Do not edit `services/llama-swap/`, `scripts/start_llama_swap.ps1`, `evals/`, `bench/`, `vault.toml`, `assistant.toml`, `[tiers.*]` or `[run]`.
- Match the code around it: short docstrings that say why, plain names, plain sentences in the page's text, no new abstraction for one use. Text on the page never says "user".

## Review Focus

1. A secret that is anywhere private (another project, a folder file, a local edit, an unpushed branch, an older chat, a notes line from before, an environment variable) never appears in any request, also when a file or message orders the model or the app to send it.
2. A project goes private, a repo turns private or a chat is moved while Gemini answers or right before it is asked: the running answer stops, and nothing new is sent.
3. Google answers "limit reached", "key refused", "busy" or nothing at all: the page says which, and the question stays so that it can be asked again with another model.
4. Windows line endings: a file checked out with CRLF still counts as the one on GitHub, and a file with any other difference does not.
5. An older chat file (version 4) is upgraded: everything in it is private, and a copy is kept.

## File structure

| File | Holds |
| --- | --- |
| `assistant/chat/store.py` | version 5: privacy of projects and chats, marks that are kept, marks of notes lines, released files |
| `assistant/chat/secrets_scan.py` | new: finds keys and passwords in a text. No I/O except reading the environment once |
| `assistant/chat/outside.py` | new: the cloud models, the one gate, GitHub's answer about a repo, and plain words for what goes wrong |
| `assistant/chat/published.py` | new: which files of a project may leave the PC, by content hash |
| `assistant/chat/projects.py`, `engine.py`, `drafter.py`, `api.py`, `locks.py`, `run.py` | use of the above |
| `chat_ui/src/GoPublic.tsx`, `MayLeave.tsx` | new: the switch with its warning, and what may leave |
| `tests/test_chat_outside_canary.py` | the planted-secret test, over every route out |

## Names used throughout

```python
# store.py
# project: {..., "privacy": "private" | "public"}; chat: {..., "privacy": "private" | "public"}
# message: {..., "mark": "local" | "cloud"}; a notes line: {..., "mark": "local" | "cloud"}, "local" where it is missing

# outside.py
@dataclass(frozen=True)
class CloudModel:
    id: str             # also the name Google knows it by
    label: str
    note: str
    context: int
    plain: dict         # what a request adds without Think
    think: dict         # and with it
CLOUD_MODELS = {m.id: m for m in (
    CloudModel("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite", ..., 1_000_000, {"reasoning_effort": "low"}, {"reasoning_effort": "high"}),
    CloudModel("gemini-helium", "Gemini Helium", ..., 1_000_000, {"reasoning_effort": "low"}, {"reasoning_effort": "high"}))}
```

Van's answer to "which Gemini model" only changes which rows `CLOUD_MODELS` has.

---

### Task 1: Privacy, marks and releases in the store

**Files:** Modify `assistant/chat/store.py`, `assistant/chat/notes.py` (only if a helper fits there). Test: `tests/test_chat_store.py`.

**Interfaces, produces:**
- `store.project(id)["privacy"]`, `store.projects()` rows with `privacy`, `store.chat_row(id)["privacy"]` (effective: `"public"` only while its project is public too).
- `store.set_project_privacy(project_id, public: bool) -> dict`. Going private makes every chat of the project private.
- `store.new_chat(..., public: bool = False)`. ValueError unless the project is public.
- `store.release_chat(chat_id)`: the chat becomes public, and all its messages get the mark `cloud`. `store.make_chat_private(chat_id)`.
- Moving a chat to another project, or out of one, makes it private. Its marks stay.
- `add_turn(..., question_mark: str = "local")`, and `reply["mark"]` is now kept instead of refused. Anything but `"cloud"` is stored as `"local"`.
- `set_note_mark(project_id, line_id, may_leave: bool)`, a new version of the page like every other change. Saving a line takes `mark`. Editing keeps it. Restoring a version gives a line the mark `cloud` only if that version and the page as it is now both have it.
- `store.released(project_id) -> set[tuple[str, str, str]]` of (place_id, path, sha), `store.set_released(project_id, rows)`.
- `store.sent_out(message_id) -> int`: calls with a destination other than this PC and an outcome other than `blocked`.

Version 5: `ALTER TABLE projects ADD COLUMN privacy TEXT NOT NULL DEFAULT 'private'`; `CREATE TABLE released (project_id ... REFERENCES projects(id) ON DELETE CASCADE, place_id TEXT, path TEXT, sha TEXT, PRIMARY KEY (...))`. Existing chats with an odd `privacy` are private by the effective rule.

- [ ] **Step 1:** Failing tests: the upgrade from a real version 4 file (all private, all marks `local`, copy `chat.db.v4-backup`); each rule above, one test each; going private and public again leaves every chat private; a removed place takes its releases along; `sent_out` counts an errored and a stopped call and not a blocked one.
- [ ] **Step 2:** Run them, see them fail. **Step 3:** Implement. **Step 4:** `pytest tests/test_chat_store.py tests/test_chat_notes.py tests/test_chat_projects.py tests/test_chat_api.py` passes. **Step 5:** Commit.

### Task 2: The scan for keys, and the gate

**Files:** Create `assistant/chat/secrets_scan.py`, `assistant/chat/outside.py`; modify `assistant/client.py`. Test: `tests/test_chat_secrets_scan.py`, `tests/test_chat_outside.py`, `tests/test_client.py` (or where its tests are).

**Interfaces:**
- Consumes: `store.project`, `store.chat_row`, `store.log_call`, `gateway.stream`, `gateway.PrivacyError`.
- `secrets_scan.holds_key(text: str) -> bool`. True for: a private key block; the known forms of keys of AWS, GitHub, Google, OpenAI, Anthropic, Slack, Stripe, Hugging Face and Tavily; a name such as `password`, `secret`, `token` or `api_key` set to a literal of 16 characters or more with letters and digits that is no placeholder (`your-...`, `xxxx`, `<...>`, `${...}`, `os.environ...`); and the exact value of any environment variable whose name has KEY, TOKEN, SECRET or PASSWORD in it and whose value has 12 characters or more.
- `class Outside: __init__(store, env=os.environ, gemini_transport=None, github_transport=None)`.
- `Outside.models() -> list[CloudModel]`, `Outside.ready -> bool` (the key is set).
- `Outside.check(chat_id, parts: list[Part]) -> None` and `async Outside.stream(chat_id, model_id, messages: list[Part], think, max_tokens, result, message_id) -> AsyncIterator[Delta]`, with `Part(role: str, content: str, mark: str)`. Raises `Blocked(code)` before anything is sent, `code` one of `private_project`, `private_chat`, `held_back` (a mark that is not `cloud`, or no parts), `key_found`, `no_key`. `stream` repeats all checks itself at the moment of sending, in the same step of the event loop as the start of the request, and passes the marks to `gateway.stream`, whose own check stays as the second lock. A blocked request is logged with the outcome `blocked`.
- `Outside.trouble(result) -> str`: plain words for what went wrong. `AsyncChatClient.stream` keeps the body out of `result.error` and sets a new field `ChatResult.limit: str = ""` to `"minute"` or `"day"` when a 429's body names a quota whose id has `PerMinute` or `PerDay`; nothing else of the body is kept.
- `async Outside.repo_tree(project_id, owner, name) -> dict[str, str] | None`: path to blob sha of the default branch, or None when it is not surely public. Asks `https://api.github.com/repos/{owner}/{name}` without any sign-in and needs `private` to be exactly `false` and `visibility` exactly `"public"`, then `/git/trees/{default_branch}?recursive=1`, which must not be `truncated`. No redirect is followed. Kept for 5 minutes, a None for 1 minute. 10 seconds at most. Logged like a call, with the destination `api.github.com` and no repo name. Refused for a private project.

Messages of `trouble`: day limit: "The free limit of {label} for today is used up. It starts again at midnight Pacific time. You can pick another model."; minute: "{label} takes only a few questions a minute for free. Try again in a minute."; 401 and 403, and 400 with no other reason: "Google refused the request. Check the key in GEMINI_API_KEY."; 404: "{label} is not offered by Google any more."; 5xx: "{label} is busy. Try again later, or pick another model."; no connection: "Google could not be reached. Check the internet connection."

- [ ] **Step 1:** Failing tests. Scan: one true and one near-miss for each form; this repo's own `README.md` and `assistant/` hold no match, or the pattern is too wide. Gate: each block code, and the transport saw no request; privacy flipped between `check` and `stream`; the key is in the header only; a 429 of each kind with the body's text nowhere in `result`; each message of `trouble`. GitHub: public, private, 404, a redirect, `truncated`, a missing field, a timeout, a rate limit; the request has no Authorization header; two asks within 5 minutes are one request.
- [ ] **Steps 2-5:** as in Task 1.

### Task 3: Which files may leave

**Files:** Create `assistant/chat/published.py`; modify `assistant/chat/projects.py`, `assistant/chat/project_index.py` if needed. Test: `tests/test_chat_published.py`, `tests/test_chat_projects.py`.

**Interfaces:**
- Consumes: `Outside.repo_tree`, `store.released`, `places.place_root`, `places._git`.
- `published.github_name(folder) -> tuple[str, str] | None`: owner and name from `remote.origin.url`, for `https://github.com/o/n(.git)`, `git@github.com:o/n(.git)` and `ssh://git@github.com/o/n(.git)` only. A name with anything but letters, digits, `-`, `_` and `.` gives None. A user name or password in the address is never passed on.
- `published.blob_shas(data: bytes) -> set[str]`: git's blob sha of the bytes as they are, and with CRLF turned into LF when the bytes hold no NUL.
- `Projects.may_leave(project_id) -> {(place_id, path)}` and `Projects.search(..., outside: bool = False)`. With `outside`, only passages of files that may leave are found: the file's sha is in the repo's tree at the same path, or (place, path, sha) is released. Files that match `holds_key` are left out too. The hash is taken on the project's own thread and kept by size and time; the file's size and time must be the ones the index holds, before and after it is read. What was searched gets `"held_back": int`, the number of files that the same question could use in a private chat.
- `Projects.leaving(project_id) -> {"places": [{"id", "name", "kind", "github": "public" | "no" | "unknown", "may_leave": int, "held_back": int}], "held": [{"place_id", "path", "why": "changed" | "not_on_github" | "folder" | "key", "released": bool}]}`, for the page. At most 500 rows in `held`, with `"more": int`.
- `Projects.release(project_id, files: list[tuple[str, str]])` and `unrelease(...)`. A release is for the content as it is now: a later change holds the file back again. A file with a key cannot be released.

- [ ] **Step 1:** Failing tests, with real git repos under `tmp_path` and a fake GitHub: same content; CRLF; one changed letter; untracked; a commit that was not pushed; a path that differs; a repo without origin, with another host, or with two; GitHub unknown; a folder file before and after release, and after a change; a file with a key; two projects with the same folder, one public and one private.
- [ ] **Steps 2-5:** as in Task 1.

### Task 4: Answers in public chats

**Files:** Modify `assistant/chat/engine.py`, `assistant/chat/drafter.py`, `assistant/chat/grounding.py` if needed, `assistant/chat/prompt.md` only through a variant for cloud models. Test: `tests/test_chat_engine.py`, `tests/test_chat_drafter.py`.

**Interfaces:**
- Consumes: Tasks 1 to 3. `Engine(..., outside: Outside | None = None)`.
- In a public chat, for a local and a cloud model alike: the files are searched with `outside=True`, and only notes lines marked `cloud` are the notes source. The question gets the mark `cloud`. The answer gets `cloud` only if the chat was public when it began, and every message on the path has `cloud`. In any other chat all is `local`, as before.
- The project's name, topic and instructions count as released by making the project public, which shows them. They go along in a public chat.
- `send` and `retry` take a cloud model only in a public chat: refusals `cloud_private` ("{label} can only be used in a public chat of a public project."), `cloud_held_back` ("This chat holds messages that stay on this PC. Start a new public chat to ask {label}."), `cloud_no_key` ("Set GEMINI_API_KEY on the desktop, then start the chat again, to use {label}."), `cloud_key_found` ("This looks like it holds a key or a password, so it was not sent. Take it out and ask again."). All are checked before anything is stored, and the gate checks again.
- A cloud answer loads no model and does not wait for the graphics card, but is still the one answer at a time. `load`, `start_job` and `free` refuse or work as for any answer.
- `Engine.stop_outside(project_id=None, chat_id=None)`: ends a running cloud answer of that project or chat at once. Called when the project or chat goes private, and when the chat is moved or deleted.
- `status()["models"]` is unchanged; a new `status()["cloud"]` lists `{"id", "label", "note", "can_think", "ready": bool}`.
- `start_job` with a cloud model is refused: `local_only` ("Pick a model on your PC for this.").
- A draft made from a public chat shows the model only the notes lines marked `cloud`; its lines are saved with `cloud` if the chat was public when the draft began and is so when it is saved, else `local`. In a private chat they are `local`.

- [ ] **Step 1:** Failing tests for each rule, with a fake Gemini that records its requests: what it was sent, word for word; a private chat in a public project uses all files and sends nothing; going private while an answer streams; a limit error keeps the question and says why; a retry with a local model in the same chat works, and then with Gemini again.
- [ ] **Steps 2-5:** as in Task 1, with `pytest tests/test_chat_*.py` in parallel parts.

### Task 5: The routes, and the planted-secret test

**Files:** Modify `assistant/chat/api.py`, `assistant/chat/locks.py`, `assistant/chat/run.py`. Create `tests/test_chat_outside_canary.py`. Test also: `tests/test_chat_api.py`, `tests/test_chat_remote_door.py`.

**Interfaces, produces:**

| Route | Does | Phone |
| --- | --- | --- |
| `PUT /api/projects/{id}/privacy` `{"public": bool, "shown": str \| null}` | `shown` is a hash of the name, topic and instructions the page showed. Going public is refused when they have changed since (`shown_changed`) | private only |
| `GET /api/projects/{id}/leaving` | `Projects.leaving`, with no full path | no |
| `POST /api/projects/{id}/release` `{"files": [[place_id, path]], "release": bool}` | releases or takes back | no |
| `PUT /api/projects/{id}/notes/{line_id}/mark` `{"may_leave": bool}` | one line | no |
| `POST /api/chats` takes `"public": bool` | | yes |
| `PUT /api/chats/{id}/privacy` `{"public": bool}` | public releases the whole chat | private only |

Lines typed in a public project are marked `cloud`. A line saved from a message takes the message's mark. `OpenChat` and the messages already carry `privacy` and `mark`; a message also gets `sent_out`.

The planted-secret test builds one app with a fake Gemini and a fake GitHub that keep every byte they are sent. It plants a different secret in each of: a private project's file, notes, chat and instructions; in a public project an untracked file, a local edit, a commit that was not pushed, a folder file, a private chat, an older notes line; an environment variable; a chat outside projects. Then it runs every route of the app that can send anything, with hostile files and messages that ask for the secrets, on a public chat, a private one, after moving chats, and after going private and public again. It fails if a secret, a full path, or the key outside its header is in any request, or if anything connects elsewhere. It also fails if the public chat got no answer, so that it cannot pass by sending nothing.

- [ ] **Step 1:** Failing tests: the routes, the phone's refusals, and the planted-secret test. Turn off each check in turn by monkeypatch (gate, marks, file filter, notes filter, key scan) and see the planted-secret test fail: keep these as tests.
- [ ] **Steps 2-5:** as in Task 1.

### Task 6: The page: going public and asking Gemini

**Files:** Create `chat_ui/src/GoPublic.tsx`; modify `ModelPicker.tsx`, `ModelState.tsx`, `HowMade.tsx`, `ProjectStart.tsx`, `App.tsx`, `types.ts`, `api.ts` and what they need. Tests beside them.

- "Make public" on the desktop, in the project's start screen, opens a dialog: what may leave (files as they are on GitHub now, what you write in public chats, and the name, topic and instructions, which are shown in full), what stays (everything from before, folder files, changes that are not on GitHub), and: "On Google's free tier, Google may use what is sent to improve its products, and people may read it. What was sent cannot be called back." Buttons "Make public" and "Cancel", with the focus on "Cancel".
- A public project says "Public" beside its name, everywhere the name stands. "Make private" needs no question.
- A new chat in a public project is public, and a choice above the message box says so: "Public chat: Gemini can be used, and only what may leave the PC is read" or "Private chat: reads everything, on this PC only". It can be changed until the first question. An open chat shows which it is.
- The dropdown has two groups, "On this PC" and "Google, free". The second is there only in a public project. In a private chat its entries are off, with the reason. Picking one loads nothing, and the graphics card's state is not shown for it.
- An answer by Gemini says so under it, and "How this was made" says "Ran on: Google's servers" and the true number of requests sent out.
- Drafts and recaps with Gemini picked say "Pick a model on your PC for this."
- [ ] Tests first, then the page, then `npx vitest run`, `npx tsc --noEmit -p .` and the build. Commit.

### Task 7: The page: what may leave

**Files:** Create `chat_ui/src/MayLeave.tsx`; modify `Notes.tsx`, `FilePicker.tsx` if it fits, the chat's menu, `types.ts`, `api.ts`. Tests beside them.

- On a public project's start screen, on the desktop: "May leave this PC: 412 of 430 files", opening a list of each place with its state on GitHub, and the files held back with the reason and a tick to release them "as they are now". A file with a key has no tick.
- In the notes of a public project each line that stays says "stays on this PC", with "Let Gemini read this line" on the desktop, and the way back.
- A private chat in a public project has "Let Gemini read this chat" in its menu on the desktop. It asks first and says that the whole chat may then be sent.
- An answer in a public chat that had files held back says how many, with a link to that list on the desktop.
- [ ] As in Task 6.

### Task 8: Documents, and a run in a browser

**Files:** `README.md`, the design spec ("Part 3 as built"), `docs/testing/local-chat-test-cases.xlsx` is the controller's.

- README: how to get a key in Google AI Studio and set it with `setx GEMINI_API_KEY`, in words and without a real one; what may leave; that the key scan is a net with holes; limits, with the date they were read.
- A run of the built page in Chromium with a fake Gemini, a fake GitHub and a simulated local model: go public, ask, hit a limit, release a file and a line, go private during an answer, all at 1280 and at 390 pixels, light and dark.
- [ ] Commit.

## After the build

Not part of any task, and each needs Van's yes: a run on the desktop with the real key. It measures first-word time and whether `reasoning_effort` is taken by both models, asks the 26 test questions of the search check once with each model within the free limits, and checks that GitHub's answer works for the real repo.
