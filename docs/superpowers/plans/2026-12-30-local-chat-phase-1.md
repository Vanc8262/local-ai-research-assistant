# Local Chat Phase 1 (Chat and Switching) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task (the project's rule for all coding work). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Van runs one command, a page opens, and Van can chat with any installed local model, switch mid-chat, retry, edit, compare two models' answers and refresh without losing anything.

**Architecture:** `python -m assistant app` starts one process: a FastAPI app on 127.0.0.1:8770 that serves the built React page and owns a second llama-swap on 127.0.0.1:1235 with a random key made at that start. One engine runs one load or reply at a time as a server-side task. It saves each event to SQLite before sending it, so the page can leave and come back.

**Tech Stack:** Python 3.11+, FastAPI, uvicorn, httpx, sqlite3; React 19, TypeScript 7, Vite 8, Vitest, plain CSS; llama-swap v272 and llama.cpp b12292, as installed on Van-Desktop.

**Spec:** `docs/superpowers/specs/2026-12-30-local-model-chat-design.md`

## Global Constraints

- **Local only.** Phase 1 has no cloud model, search or page fetch. No code path here opens a connection to anything but a loopback address. Gemini arrives with projects in phase 2.
- **Everything is private.** Every message is stored with `mark = "local"`. A missing or unknown mark counts as `"local"`.
- **The benchmark is untouched.** Do not edit `services/llama-swap/config.yaml`, `scripts/start_llama_swap.ps1`, `evals/`, `bench/`, `vault.toml` or `[tiers.*]` and `[run]` in `assistant.toml`. `swapgen.generate()` must return exactly what it returns today.
- **Prompts and answers live only in `chat.db`.** Never in `runs/`, a log, an exception message or stdout.
- **The server key** comes from `secrets.token_urlsafe(32)` at each start. It is passed by environment only: never on a command line, in a file, in an API reply or in a log.
- **No fixed seed** on chat requests. The bench's fixed seed would make Retry return the same answer.
- Ports: app 8770, chat llama-swap 1235, its models from 10101. The bench keeps 1234 and 10001.
- Data folder: `~/.local-ai-assistant` (`chat.db`, `llama-swap.yaml`, `llama-swap.log`, `app.json`).
- Python packages go in a new optional group: `app = ["fastapi>=0.170,<1", "uvicorn>=0.58,<1"]`. Tests needing them start with `pytest.importorskip("fastapi")`. No Python test needs Node, a model, Docker or PowerShell. Async tests use anyio's pytest plugin (it comes with httpx) with the `asyncio` backend, so there is no new test package.
- npm versions are exact and locked. Runtime: `react` and `react-dom` 19.3.1, `react-markdown` 10.1.0, `remark-gfm` 4.0.1, `@fontsource/ibm-plex-sans` 6.0.2. Dev: `vite` 8.4.6, `typescript` 7.1.2, `vitest` 5.1.2, `@vitejs/plugin-react` 6.4.0, `@testing-library/react` 16.3.3, `jsdom` 31.3.0, and exact `@types/react` and `@types/react-dom` 19.x. `chat_ui/.npmrc` holds `ignore-scripts=true` and `save-exact=true`. This set was installed, built and tested with install scripts off on 2026-12-30.
- Page copy is plain English in sentence case, with no emoji and no all-caps labels.
- Run only the tests a task touches while working, and the full suite once at the end of Task 10.

## Checked before planning (2026-12-30)

llama-swap v272 was run on Linux with a stand-in for llama-server:

| Question | Result |
| --- | --- |
| Does `apiKeys` cover everything? | Yes for `/v1/*`, `/running`, `/ui/`, `/logs`, `/api/events`, `/upstream/*` and `/unload`: 401 without the key. `/health` stays open and says nothing |
| Does the origin list work? | Yes. A listed origin gets the CORS header, another origin gets none |
| Is the key passed on to llama-server? | Yes. One key locks both doors, and the second port answers 401 without it |
| Can the key stay out of the config? | Yes, with `${env.LLAMA_API_KEY}`. The child process inherits the variable, which llama-server reads as its own key |
| Anything unexpected? | `captureBuffer` keeps the last 5 MB of requests and replies in memory by default. Set it to 0 |

Still to prove on Windows with the real llama-server: Task 3.

## Changes from the design

| Design says | This plan | Why |
| --- | --- | --- |
| Copy in shadcn/ui parts, render with rehype-harden | Plain CSS and react-markdown only | Control room needs few parts, and fewer packages was a security fix. Phase 1 chats are all private, so links are shown as text and images are dropped, which leaves rehype-harden nothing to do until public chats in phase 2 |
| Small jobs such as titles use the loaded model | The title is the first 60 characters of the first message, and can be renamed | Needs no model time |
| Models come from the vault | The vault first, then the exact file name under `D:\models` | Works today without Van importing files first. Adds nothing to `vault.toml` |
| Saved questions grow with the phases | They start in phase 2 | Phase 1 changes no prompt that answers from files, so there is nothing to score yet |

## Prepared for phone and laptop (phase 1b)

Van chose Tailscale for phone and laptop access on 2026-12-30. That is a separate plan and pull request after this one: **phase 1 opens no new door** and does not call Tailscale. Two things here make it a small step later, and make the installed desktop app work now:

- The page is installable: manifest and icons (Task 8).
- A signed-in browser is a row in a `devices` table with its own token, which can be removed (Tasks 4 and 7). An installed app therefore opens again after a restart without a new link.

## Review Focus

1. **Van double-clicks Send or presses Enter twice:** one message, one reply (Task 6, `test_same_request_id_makes_one_reply`).
2. **The model crashes, runs out of memory or the PC restarts mid-reply:** the question and the partial answer stay, marked as interrupted, with Retry (Task 4, `test_restart_marks_running_replies_interrupted`; Task 6, `test_server_dies_mid_reply`).
3. **A chat has outgrown the window:** Van is told before anything is sent, and the text stays in the box (Task 6, `test_too_long_is_refused_before_loading`; Task 9, `keeps the draft when sending fails`).
4. **Stop is pressed while a model is loading or reading, before the first word:** it stops at once, not at the first token (Task 6, `test_stop_before_first_token`).
5. **Two browser tabs show the same chat:** both show the same reply, and starting a second one says what is running (Task 6, `test_two_readers_get_the_same_events` and `test_second_reply_is_refused`).

## File Structure

```
assistant/cards.py            + optional [chat] table on a card
assistant/client.py           + AsyncChatClient (streams, cancels cleanly)
assistant/gateway.py          + stream() (checks marks, logs no text)
assistant/config.py           + ChatSettings, [chat] in assistant.toml
assistant/chat/__init__.py
assistant/chat/models.py      which models are installed; the chat llama-swap config
assistant/chat/server.py      starts, asks and stops the app's own llama-swap
assistant/chat/store.py       chat.db: chats, message tree, events, timings, call log
assistant/chat/engine.py      one load or reply at a time
assistant/chat/locks.py       one-time link, cookie, Host/Origin check, headers
assistant/chat/api.py         routes only
assistant/chat/run.py         `python -m assistant app`
assistant/chat/prompt.md      the app rules every chat starts with
scripts/chat_server_check.py  the Windows check (Task 3)
scripts/build_chat_ui.ps1     npm ci and build
chat_ui/                      the page
tests/fake_llama_swap.py      a stand-in server for tests and the browser check
```

---

### Task 1: Chat settings on model cards, and the chat server's config

**Files:** Modify `assistant/cards.py`, `assistant/config.py`, `assistant.toml`, `model_cards/*.toml`. Create `assistant/chat/__init__.py`, `assistant/chat/models.py`. Test `tests/test_cards.py`, `tests/test_chat_models.py`.

**Interfaces:**
- Consumes: `ModelCard`, `Mode`, `swapgen.find_stored(card, models) -> Stored`, `vault.read_manifest(vault_dir)`.
- Produces:
```python
# cards.py
@dataclass(frozen=True)
class ChatCard:
    label: str; leans: tuple[str, ...]; basis: str   # "measured" | "maker" | "untested"
    note: str; plain: str; think: str                # mode names; think may be ""
    draft: str; load_s: float | None                 # draft file name; first load estimate
ModelCard.chat: ChatCard | None = None

# config.py
@dataclass
class ChatSettings:
    port: int = 8770; server_port: int = 1235; first_model_port: int = 10101
    idle_s: int = 900; default_model: str = "gemma-4-e4b"
    models_dir: Path; data_dir: Path        # D:/models and ~/.local-ai-assistant
Settings.chat: ChatSettings

# chat/models.py
@dataclass(frozen=True)
class ChatModel:
    id: str; card: ModelCard; chat: ChatCard; path: Path; draft: Path | None
    def mode(self, think: bool) -> Mode
    def body(self, think: bool) -> dict     # sampling + chat_template_kwargs
@dataclass
class Catalog:
    models: dict[str, ChatModel]; missing: dict[str, str]   # card id -> reason
def find_models(cards, vault_dir: Path, manifest: dict, models_dir: Path) -> Catalog
def server_config(models: dict[str, ChatModel], chat: ChatSettings) -> str
```

Card tables to add. The label, basis and load time come from the spec's Role labels and Switching tables:

| Card | leans | basis | note | plain / think | draft | load_s |
| --- | --- | --- | --- | --- | --- | --- |
| `gemma-4-e4b` ("Gemma 4 E4B") | Quick chat, Coordinator | measured | Faster loader, about 73 tokens a second, 34 of 36 quick decisions right | general / think-general | none | 13.6 |
| `qwen3.5-9b` ("Qwen3.5 9B") | Research, Coding | measured | Weak evidence: 56.9% of research facts right against Gemma's 49.2%, within the noise. Coding is a starting guess | general / think-general | `Qwen3.5-9B-MTP-ONLY-Q4_K_M.gguf` | 16.6 |

- [ ] **Step 1: Write the failing tests**

```python
# test_cards.py
def test_card_without_chat_table_has_none(...):      assert card.chat is None
def test_chat_mode_must_exist(...):                  # plain = "nope" -> CardError naming the file and "nope"
def test_chat_basis_is_checked(...):                 # basis = "proven" -> CardError
def test_chat_draft_is_a_bare_gguf_name(...):        # "../x.gguf", 'a".gguf' -> CardError

# test_chat_models.py  (tmp_path stands in for the vault and D:\models)
def test_vault_copy_wins_over_models_dir(...)
def test_models_dir_needs_the_exact_file_name(...):  # Qwen3.5-9B-Q6_K.gguf is not taken for the Q4_K_M
def test_missing_file_is_listed_not_raised(...):     assert catalog.missing == {"qwen3.5-9b": "model file not found"}
def test_missing_draft_runs_without_it(...):         assert model.draft is None and "--model-draft" not in config
def test_card_without_chat_table_is_untested(...):   # label = card id, leans = (), basis = "untested",
                                                     # plain = first non-thinking mode, think = first thinking mode or ""
def test_body_has_sampling_and_think_switch(...):
    body = qwen.body(think=False)
    assert body["temperature"] == 0.7 and body["repeat_last_n"] == 1024
    assert body["chat_template_kwargs"] == {"enable_thinking": False}
    assert "seed" not in body and "model" not in body
def test_config_one_entry_per_model(...):
    config = server_config(catalog.models, chat)
    assert config.count("cmd: |") == 2
    for line in ('captureBuffer: 0', 'startPort: 10101', '- "${env.LLAMA_API_KEY}"',
                 '- "http://127.0.0.1:8770"'):
        assert line in config
    assert "--reasoning" not in config and "--temp" not in config   # sent with each message
    assert "-ngl 99 -lm none -cram 0 -np 1 -kvu -fa auto -t 4 --no-mmproj" in config   # the timed flags
def test_config_quotes_paths_with_spaces(...)
def test_config_refuses_a_path_with_quote_or_dollar(...):   # ValueError
def test_generate_is_unchanged_by_chat_tables(...):  # swapgen.generate with and without card.chat: equal text
```

- [ ] **Step 2:** Run `pytest tests/test_cards.py tests/test_chat_models.py tests/test_swapgen.py -q`. Expected: the new tests fail, the old ones pass.
- [ ] **Step 3: Implement.** `chat` is an optional card key with exactly the `ChatCard` keys; only `label`, `plain` and `basis` are required in the table. `find_models` tries `find_stored`, then a case-insensitive exact-name search under `models_dir`; drafts are looked up the same way. All models go in one llama-swap group with `swap: true` and `exclusive: true`, and each has `ttl: <idle_s>`. `load_settings` fills `[chat]` and expands `~`.
- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `add chat settings to model cards and the chat server config`

---

### Task 2: The app's own locked model server

**Files:** Create `assistant/chat/server.py`, `tests/fake_llama_swap.py`. Test `tests/test_chat_server.py`.

**Interfaces:**
- Consumes: `server_config`, `ChatModel`, `ChatSettings`.
- Produces:
```python
class ServerError(RuntimeError): code: str   # see the table in Step 3
class ModelServer:
    key: str
    def __init__(self, models, chat: ChatSettings, *, command: list[str] | None = None,
                 bench_url: str = "http://127.0.0.1:1234", transport=None)
    async def start(self) -> None
    async def stop(self) -> None
    async def loaded(self) -> str | None          # id of the ready model
    async def ensure(self, model_id: str) -> float  # seconds spent loading; 0.0 if already loaded
    async def unload(self) -> None
    @property
    def base_url(self) -> str                     # http://127.0.0.1:1235/v1
```
- `tests/fake_llama_swap.py`: a stdlib script taking the same `-config` and `-listen` flags. It needs `LLAMA_API_KEY` as bearer on everything but `/health`; serves `/running`, `/upstream/<id>/health` (loads the model after `FAKE_LOAD_S`), `POST /api/models/unload` and a streamed `/v1/chat/completions`. The last user message steers it: `slow` sends one word per 0.2 s, `think` sends reasoning first, `die` drops the connection after two words, `hang` never sends a token, anything else echoes the model id and the text. `POST /fake/last` returns the last request body.

- [ ] **Step 1: Write the failing tests** (they start the fake with `command=[sys.executable, fake]` on free ports)

```python
async def test_starts_with_a_new_key_each_time():    # two servers: keys differ, len >= 43
async def test_key_is_not_on_the_command_line_or_in_files():   # psutil cmdline of the child; every file in data_dir
async def test_child_gets_no_cloud_keys(monkeypatch):  # GEMINI_API_KEY, TAVILY_API_KEY, GITHUB_TOKEN absent from its env
async def test_ensure_loads_once():                  # first call > 0, second == 0.0, loaded() == id
async def test_load_refused_while_bench_has_a_model():  # bench /running lists a model -> ServerError "bench_busy", nothing loaded
async def test_bench_server_off_or_empty_is_fine()
async def test_unreadable_bench_answer_refuses():    # HTTP 500 or bad JSON -> "bench_unknown"
async def test_taken_port_is_reported():             # "port_taken", and the other program is left alone
async def test_stop_ends_the_children():             # no child of the server is alive afterwards
async def test_failed_load_names_the_model():        # /upstream answers 502 -> "load_failed"
```

- [ ] **Step 2:** Run `pytest tests/test_chat_server.py -q`. Expected: FAIL, no module.
- [ ] **Step 3: Implement.**
  - Find `llama-swap` with `shutil.which`, then under `%LOCALAPPDATA%\Microsoft\WinGet\Packages`; find `llama-server.exe` through `~/tools/llama.cpp/current.txt`, and put its folder first on the child's `PATH`. These are the places `start_llama_swap.ps1` looks.
  - The child environment is `os.environ` without names ending in `_API_KEY`, `_TOKEN` or `_KEY`, plus `LLAMA_API_KEY` and `LLAMA_SERVER`.
  - Child output goes to `llama-swap.log`, emptied at each start.
  - On Windows, put the child in a Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (ctypes), so the model leaves the GPU even if the app crashes. Elsewhere, terminate and wait.
  - `ensure` loads with `GET /upstream/<id>/health`, timeout 300 s. It asks the bench server only when a load is needed. All clients use `trust_env=False`.

| code | Message the page shows |
| --- | --- |
| `bench_busy` | The benchmark's server has a model loaded. Close it, then try again. |
| `bench_unknown` | Could not tell whether the benchmark is using the graphics card. Close its server window, then try again. |
| `port_taken` | The model server's port 1235 is in use, perhaps by a llama-swap left from the last run. End llama-swap, then start the chat again. |
| `not_installed` | llama-swap or llama.cpp was not found. The README's "Model server" section shows how to install them. |
| `load_failed` | {label} did not load. Details are in llama-swap.log. |

- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `start a keyed llama-swap owned by the chat app`

---

### Task 3: Check the locks on Van's PC (gate)

**Files:** Create `scripts/chat_server_check.py`. Output `/mnt/project-files/research/chat-server-check-<date>.md`.

**Interfaces:** Consumes `find_models`, `ModelServer`. Runs on Van-Desktop in a Remote Control session, in a separate git worktree of this branch, so Van's checkout stays as it is. It makes about 10 short requests to local models with fixed, harmless prompts.

- [ ] **Step 1: Write the script.** It prints one line per check and exits 1 on any failure:

| # | Check | Pass |
| --- | --- | --- |
| 0 | Node.js version | Prints it, or "not installed". Never installs it: if it is missing or too old, ask Van before Task 10 |
| 1 | Installed models | Gemma and Qwen both found; prints whether from the vault or `D:\models`, and whether Qwen's draft was found |
| 2 | No key on port 1235 | 401 on `/v1/models` and `/running` |
| 3 | No key on the llama-server port | 401 on `/props` and `/v1/chat/completions` |
| 4 | Foreign origin | No `Access-Control-Allow-Origin` for `http://example.test` on port 1235 |
| 5 | Think on, then off, on each model | Reasoning text only when on; same llama-server process id before and after |
| 6 | Settings per message | `/slots` or the reply's `generation_settings` shows the temperature that was sent; if neither shows it, report "not visible", not a pass |
| 7 | Cancel while reading a 16,000-token prompt | The next request starts within 3 s |
| 8 | Asking `/running` for 3 minutes with `ttl` 60 | The model still unloads |
| 9 | A marker word sent in a prompt | Not found in `llama-swap.log` |
| 10 | Kill the Python process | No llama-swap or llama-server from this run is left, and GPU memory is freed |

- [ ] **Step 2:** Run it against the fake server here for the checks that apply (1 to 5, 9, 10). Expected: PASS.
- [ ] **Step 3:** Run it on Van-Desktop and save the output.
- [ ] **Step 4: Gate.** All pass: go on. If 2, 3 or 4 fails, stop and ask Van about the design's fallback, which starts llama-server directly. If 5, 7 or 8 fails, fix `server.py` or `models.py` and run that check again. Record 6 either way.
- [ ] **Step 5: Commit** `add the chat server check`

---

### Task 4: The chat database

**Files:** Create `assistant/chat/store.py`. Test `tests/test_chat_store.py`.

**Interfaces:** Produces:
```python
class Store:
    def __init__(self, path: Path)                       # creates folder and tables, then recovers
    def create_chat(self) -> dict
    def list_chats(self) -> list[dict]                   # newest activity first
    def get_chat(self, chat_id) -> dict | None           # chat + every message, oldest first
    def rename_chat(self, chat_id, title: str) -> None
    def set_leaf(self, chat_id, message_id) -> None      # ValueError if it is another chat's message
    def delete_chat(self, chat_id) -> None
    def add_turn(self, chat_id, parent_id: str | None, text: str, reply: dict,
                 request_id: str) -> tuple[dict, dict]   # user + assistant rows, one transaction
    def add_retry(self, message_id, reply: dict, request_id: str) -> dict
    def by_request(self, request_id) -> dict | None      # the assistant message it made
    def path_to(self, message_id) -> list[dict]          # root first
    def add_event(self, message_id, kind: str, data: dict) -> int   # returns seq, from 1
    def events_after(self, message_id, seq: int) -> list[dict]
    def finish(self, message_id, state: str, **fields) -> dict      # joins events into the message, drops them
    def add_load(self, model, seconds) -> None
    def load_estimate(self, model) -> float | None       # median of the last 5
    def log_call(self, **fields) -> None
    def add_device(self, name: str) -> str               # returns the token once; only its SHA-256 is stored
    def device_for(self, token: str) -> dict | None      # also updates last_seen
    def list_devices(self) -> list[dict]                 # never holds a token or hash
    def remove_device(self, device_id) -> None
```

Tables: `chats(id, title, project_id, privacy, role, active_leaf, created_at, updated_at)`; `messages(id, chat_id, parent_id, role, preset, content, reasoning, state, source_label, mark, model, thinking, settings, prompt_tokens, completion_tokens, load_s, read_s, total_s, finish_reason, error, request_id UNIQUE, created_at)`; `events(message_id, seq, kind, data)`; `loads(model, seconds, at)`; `calls(at, message_id, model, destination, outcome, prompt_tokens, completion_tokens, seconds)`; `devices(id, name, token_hash UNIQUE, created_at, last_seen)`; `PRAGMA user_version = 1`. `project_id`, `preset`, `privacy` and `mark` exist now so later phases need no change to saved chats.

Message states: `waiting`, `loading`, `reading`, `writing`, then one of `done`, `stopped`, `error`, `interrupted`. An assistant message with its state in the last four is finished.

- [ ] **Step 1: Write the failing tests**

```python
def test_turn_is_saved_whole_or_not_at_all()          # a bad reply dict leaves no user row
def test_retry_makes_a_sibling()                      # same parent_id, both kept, active_leaf = the new one
def test_editing_makes_a_branch()                     # add_turn with the edited message's parent; path_to holds only its own branch
def test_parent_must_be_in_the_same_chat()            # ValueError
def test_title_is_first_60_characters_on_one_line()   # "New chat" until the first message; a renamed chat keeps its name
def test_events_resume_after_a_number()
def test_finish_joins_text_and_drops_events()         # content, reasoning kept; events_after(...) == []
def test_restart_marks_running_replies_interrupted()  # reopen the file: state "interrupted", partial text kept
def test_missing_mark_reads_as_local()                # mark NULL or "x" in the table -> "local"
def test_delete_removes_the_text_from_the_file()      # marker word absent from chat.db, chat.db-wal and chat.db-shm bytes
def test_calls_table_has_no_text_column()
def test_device_token_is_stored_hashed()              # token absent from the file's bytes; device_for finds it; removed -> None
def test_newer_database_is_refused()                  # user_version = 99 -> StoreError, file unchanged
```

- [ ] **Step 2:** Run `pytest tests/test_chat_store.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement** with `sqlite3`: WAL, `foreign_keys=ON`, `secure_delete=ON`. `delete_chat` ends with `wal_checkpoint(TRUNCATE)` and `VACUUM`. On POSIX, create the folder with mode 0700.
- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `add the chat database`

---

### Task 5: Streaming through the gateway

**Files:** Modify `assistant/client.py`, `assistant/gateway.py`. Test `tests/test_client.py`, `tests/test_gateway.py`.

**Interfaces:** Produces:
```python
# client.py
@dataclass
class Delta: text: str = ""; reasoning: str = ""
class AsyncChatClient:
    def __init__(self, base_url: str, api_key: str = "", timeout_s: float = 900.0, transport=None)
    def stream(self, model, messages, *, max_tokens: int, extra_body: dict,
               result: ChatResult) -> AsyncIterator[Delta]     # fills `result` as it goes
    async def close(self) -> None
# gateway.py
async def stream(client: AsyncChatClient, tier: Tier, messages: list[dict], *, marks: list[str],
                 max_tokens: int, extra_body: dict, result: ChatResult,
                 log_call: Callable[..., None]) -> AsyncIterator[Delta]
```

- [ ] **Step 1: Write the failing tests**

```python
async def test_stream_matches_chat()             # same chunks through ChatClient.chat and stream: same content, reasoning, tokens
async def test_inline_think_tags_go_to_reasoning()     # "<thi" + "nk>a</think>b" split across chunks
async def test_closing_the_stream_closes_the_connection()
async def test_client_ignores_proxy_settings(monkeypatch)   # HTTP_PROXY set, still direct
async def test_cloud_tier_refused_when_any_mark_is_local()  # PrivacyError, transport never called
async def test_unknown_or_missing_mark_counts_as_local()    # ["cloud", "x"] and [] both refused for a cloud tier
async def test_log_has_no_text()                 # marker in prompt, answer and an HTTP 500 body: absent from the log_call fields
async def test_error_names_the_status_only()     # result.error == "HTTP 500"
```

- [ ] **Step 2:** Run `pytest tests/test_client.py tests/test_gateway.py -q`. Expected: the new tests fail.
- [ ] **Step 3: Implement.** Reuse `ChatClient._absorb` for each chunk, and yield the difference. `stream` calls `log_call(model, destination, outcome, prompt_tokens, completion_tokens, seconds)` once in a `finally`. `ChatClient.chat` and `Gateway.ask` do not change.
- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `stream replies through the gateway without logging text`

---

### Task 6: One load or reply at a time

**Files:** Create `assistant/chat/engine.py`, `assistant/chat/prompt.md`. Test `tests/test_chat_engine.py`.

**Interfaces:**
- Consumes: `Store`, `ModelServer`, `Catalog`, `gateway.stream`.
- Produces:
```python
class Refused(RuntimeError): code: str; message: str
class Engine:
    def __init__(self, store, server, catalog, chat: ChatSettings)
    def send(self, chat_id, parent_id, text, model_id, think, request_id) -> dict   # {"user":…, "reply":…}
    def retry(self, message_id, model_id, think, request_id) -> dict                # the new assistant message
    def load(self, model_id) -> None                 # returns at once, loads in the background
    async def stop(self, message_id) -> dict
    async def free(self) -> None                     # unload the model
    def follow(self, message_id, after: int) -> AsyncIterator[dict]   # {"seq", "kind", "data"}
    async def status(self) -> dict
    async def close(self) -> None
```
- Event kinds: `state` `{"state", "model", "estimate_s"?}`, `reasoning` `{"text"}`, `text` `{"text"}`, `end` (the finished message). `follow` on a finished message yields one `end`.
- `status()`: `{"models": [{id, label, leans, basis, note, can_think, context, state: "ready"|"loading"|"off", estimate_s}], "missing": [{id, reason}], "default_model", "running": {"message_id", "chat_id"} | null, "loading": id | null, "loading_for_s": float | null, "last_error": {"code","message"} | null, "gpu": {"used_mb","total_mb"} | null, "idle_s"}`.

Refusals:

| code | When | Message |
| --- | --- | --- |
| `busy` | A reply or another model's load is running | {label} is still answering in "{title}". Wait for it, or stop it. / {label} is still loading. |
| `too_long` | Estimated tokens + reply limit > the model's window | This chat is too long for {label}. Start a new chat, or edit an earlier message. |
| `needs_retry` | The parent is a user message, or a reply without text | Retry the last answer first. |
| `empty` | Blank text | Write a message first. |
| `unknown_model` | Not in the catalog | That model is not installed. |

- [ ] **Step 1: Write the failing tests** (real `Store`, fake server from Task 2)

```python
async def test_reply_reaches_the_end()             # states loading, reading, writing, done; source_label "memory"; mark "local"
async def test_question_is_saved_before_loading()  # server.ensure raises -> user message kept, reply "error" with the message
async def test_same_request_id_makes_one_reply()
async def test_second_reply_is_refused()           # "busy", nothing stored
async def test_send_while_that_model_loads_waits() # load(A) then send(A): one load, one reply
async def test_other_model_refused_while_loading() # load(A) then load(B): "busy"
async def test_two_readers_get_the_same_events()
async def test_follow_resumes_after_a_number()     # nothing missing, nothing twice, even mid-stream
async def test_leaving_does_not_stop_the_reply()   # close follow() early; the message still ends "done"
async def test_stop_before_first_token()           # "hang": stop returns in < 1 s, state "stopped"
async def test_stop_keeps_the_partial_text()
async def test_server_dies_mid_reply()             # "die": state "error", two words kept
async def test_too_long_is_refused_before_loading()  # nothing stored, loaded() unchanged
async def test_history_is_the_branch_only()        # request body: system, then this branch; no reasoning, no sibling
async def test_reply_cut_at_the_limit_says_so()    # finish_reason "length" kept on the message
async def test_retry_on_another_model_keeps_both()
async def test_free_refused_during_a_reply()
async def test_estimate_starts_from_the_card()     # 16.6 with no loads, then the median of real ones
```

- [ ] **Step 2:** Run `pytest tests/test_chat_engine.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** Each reply is one `asyncio` task. Text is saved and announced in groups of up to 50 ms, saved first. Stop cancels the task, which closes the connection. The reply limit is 4,096 tokens, or 8,192 with Think. Token estimate: the last finished reply's `prompt_tokens + min(completion_tokens, its characters / 3)` when it is on this branch (its reasoning is counted in `completion_tokens` but never sent back), plus new characters / 3; otherwise all characters / 3. Loads that fail or are stopped are not recorded. `prompt.md` is exactly:

```
You are a helpful assistant running on the user's own PC.
Answer the question first, then explain if it helps.
You cannot search the web, open files or run anything in this chat.
If you are not sure of a fact, say so. Never invent a source, link or quote.
```

- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `run chat replies on the server, one at a time`

---

### Task 7: The API, its locks and the `app` command

**Files:** Create `assistant/chat/locks.py`, `assistant/chat/api.py`, `assistant/chat/run.py`, `scripts/build_chat_ui.ps1`. Modify `assistant/__main__.py`, `pyproject.toml`, `README.md`, `.gitignore`. Test `tests/test_chat_api.py`, `tests/test_cli.py`.

**Interfaces:**
- Consumes: `Engine`, `Store`.
- Produces: `create_app(engine, store, locks, page_dir: Path) -> FastAPI`; `Locks(store, hosts: frozenset[str], origins: frozenset[str])`, given only `127.0.0.1:8770` and `http://127.0.0.1:8770` in this phase, with `new_link() -> str`; `cmd_app(settings, args) -> int`.

| Route | Body | Reply |
| --- | --- | --- |
| `GET /start?t=` | | 303 to `/` with the cookie, or 403 |
| `POST /local/link` | header `X-Local-Control` | `{"url"}` a fresh one-time link |
| `GET /api/status` | | `Engine.status()` |
| `GET, POST /api/chats` | | list, or the new chat |
| `GET, PATCH, DELETE /api/chats/{id}` | `{title?, active_leaf?}` | chat with messages |
| `POST /api/chats/{id}/messages` | `{text, parent_id, model, think, request_id}` | `{user, reply}` |
| `POST /api/messages/{id}/retry` | `{model, think, request_id}` | the new reply |
| `POST /api/messages/{id}/stop` | | the message |
| `GET /api/messages/{id}/events` | header `Last-Event-ID` | server-sent events: `id` = seq, `event` = kind |
| `POST /api/models/{id}/load`, `POST /api/models/free` | | 202 |
| `GET /api/devices`, `DELETE /api/devices/{id}` | | list with `this_device` marked, or 204 |

`Refused` and `ServerError` become `{"code", "message"}` with status 409; an unknown chat or message is 404; other errors are 500 with a fixed message.

- [ ] **Step 1: Write the failing tests**

```python
def test_link_works_once()                        # 303 and cookie, then 403
def test_cookie_flags()                           # HttpOnly, SameSite=Strict, Path=/, Max-Age 34560000 (400 days)
def test_cookie_works_after_a_restart()           # new app on the same store: 200
def test_removed_device_is_refused()              # 401 on its next request
def test_no_cookie_no_answer()                    # every /api route, / and the manifest: 401; the test walks app.routes.
                                                  # / answers with a plain page: Start the chat on your PC to sign in here.
def test_wrong_host_is_refused()                  # "localhost:8770", "evil.test", "127.0.0.1:9999": 403 even with the cookie
def test_wrong_or_missing_origin_cannot_change()  # POST, PATCH, DELETE without Origin http://127.0.0.1:8770: 403
def test_change_needs_json()                      # text/plain: 415
def test_headers_on_every_reply()                 # the CSP below, nosniff, no-referrer; no-store on /api
def test_no_api_docs()                            # /docs, /openapi.json: 404
def test_key_never_leaves()                       # server key and link token absent from every reply body and header
def test_events_resume_with_last_event_id()
def test_huge_message_is_refused()                # over 400,000 characters: 413
def test_bad_ids_are_404()
def test_page_not_built_says_how()                # / with no dist: 503 naming scripts\build_chat_ui.ps1
# test_cli.py
def test_app_without_fastapi_says_what_to_install()   # pip install -e ".[app]"
def test_second_start_opens_the_running_app()         # app.json alive: new link opened, no second server
def test_stale_app_json_is_replaced()
```

- [ ] **Step 2:** Run `pytest tests/test_chat_api.py tests/test_cli.py -q`. Expected: the new tests fail.
- [ ] **Step 3: Implement.**
  - The check is one ASGI middleware around everything, so a new route is locked by default. Only `/start` and `/local/link` skip the cookie. Compare secrets with `hmac.compare_digest`.
  - CSP: `default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
  - uvicorn: `host="127.0.0.1"`, `access_log=False`, because the link holds a token. FastAPI: `docs_url`, `redoc_url` and `openapi_url` are `None`.
  - `app.json` holds the address, process id and a control token used only for `/local/link`. It is written at start and removed at exit.
  - `cmd_app` checks fastapi, starts the server, prints `Chat is running. Press Ctrl+C to stop it.`, opens the browser, and always stops the model server on the way out.
  - `build_chat_ui.ps1`: check Node (22.22.2 or newer, or 24.15 or newer), then `npm ci --ignore-scripts` and `npm run build` in `chat_ui`. `chat_ui/node_modules/` and `chat_ui/dist/` are git-ignored.
  - README: a "Local chat" section with install, start, where the data is, how to delete it, the optional VeraCrypt folder (`[chat] data_dir`), and that deletion does not reach backups or old SSD blocks.
- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5: Commit** `serve the chat API behind a one-time link`

---

### Task 8: The page frame and model bar

**Files:** Create `chat_ui/` with `package.json`, `package-lock.json`, `.npmrc`, `index.html`, `tsconfig.json`, `vite.config.ts`, `public/manifest.webmanifest`, `public/icon-192.png`, `public/icon-512.png`, `src/main.tsx`, `src/App.tsx`, `src/api.ts`, `src/types.ts`, `src/theme.css`, `src/ModelBar.tsx`, `src/ChatList.tsx`. Test `src/ModelBar.test.tsx`, `src/ChatList.test.tsx`.

**Interfaces:**
- Consumes: Task 7's routes.
- Produces: `api.ts` with one typed function per route, throwing `ApiError {code, message, status}`; `types.ts` with `Status`, `Model`, `Chat`, `Message`; `<ModelBar status selected onPick onFree />`; `<ChatList chats current onOpen onNew onRename onDelete />`; `useStatus()`, which asks every 1 s while loading or replying and every 10 s otherwise.

The look is option C, "Control room" (`/home/user/canvas/project/Control.dc.html`, copied to `/mnt/project-files/design/chat-control-room.html` before the build):

| Token | Value | Used for |
| --- | --- | --- |
| `--bg` / `--panel` / `--field` | `#1C2440` / `#2A3558` / `#141A30` | page / raised parts / text box |
| `--text` / `--muted` | `#EDF0FA` / `#B4BEDB` | text / secondary text |
| `--amber` | `#FFC15E` | what is active, and Send |
| `--sky` | `#8FCBFF` | questions, focus ring, information |
| `--line` | `#46527A` | borders |

IBM Plex Sans 400 and 600 come from the package. Body text is 15 px, replies 16 px with 1.6 line height and at most 760 px wide. Buttons are at least 44 px tall.

Model bar text by state: `Loaded and ready` (amber); `Loading, usually about 17 seconds` with a bar that fills over the estimate and holds at 95%; `About 14 seconds to switch` (sky); `Loads when you send`, when no model is loaded. Under the name: `Leans research, coding`, plus `(untested)` for that basis; the note is the button's description. Over three models: the loaded one and the two most recently used, then **More models**. A missing model is listed under More models with its reason. The memory block shows `Graphics memory: 7.8 of 12 GB`, `Unloads after 15 idle minutes` and **Free the graphics card**; without GPU numbers it says `Graphics memory: not available`.

- [ ] **Step 1: Write the failing tests:** each state's exact text; picking calls `onPick` once; other models are disabled during a reply; four models show three and **More models**; `gpu: null` renders; deleting asks `Delete this chat? This can't be undone.` in the page, not with `window.confirm`; a title of `<b>x</b>` shows as text; the manifest has `name` "Local chat", `id` and `start_url` `/`, `display` `standalone`, `background_color` and `theme_color` `#1C2440`, and both icons at their stated size.
- [ ] **Step 2:** Run `npm test` in `chat_ui`. Expected: FAIL.
- [ ] **Step 3: Implement.** No inline `<style>` or `<script>` in `index.html`, because the CSP blocks them. The manifest link has `crossorigin="use-credentials"`, because it is behind the cookie. No service worker, so no chat is kept in the browser. Below 900 px the side panels fold under the chat.
- [ ] **Step 4:** Run `npm test` and `npm run build`. Expected: PASS, and no `http` address in the built CSS.
- [ ] **Step 5: Commit** `add the chat page frame and model bar`

---

### Task 9: The conversation

**Files:** Create `chat_ui/src/Conversation.tsx`, `Reply.tsx`, `Composer.tsx`, `HowMade.tsx`, `Compare.tsx`, `tree.ts`, `useReply.ts`, each of the first five plus `tree` and `useReply` with a `.test.ts(x)`. Modify `App.tsx`.

**Interfaces:**
- Consumes: `api.ts`, `types.ts`.
- Produces: `branchTo(messages, leafId): Message[]`; `siblings(messages, id): Message[]`; `newestLeaf(messages, id): string`; `useReply(messageId)`, which returns the live message, reconnects from the last `seq` with `EventSource`, and closes at `end`.

What Van sees:

- Questions in sky, answers in the text color. While waiting: `Loading Qwen3.5 9B, usually about 17 seconds`, then `Reading the conversation`, then text. **Stop** replaces **Send**.
- Think text sits in a closed `Thinking` fold above the answer.
- Under a finished answer: **Copy**, **Retry**, **Retry on {other model}**, **Compare both answers**; under a question: **Edit**. `Answer 2 of 3` with previous and next moves between branches.
- **Compare both answers** first says `Runs this question on Gemma 4 E4B. The switch takes about 14 seconds.` with **Run it** and **Cancel**, then shows both side by side, stacked on a narrow window, with **Continue from this one** under each.
- Every answer carries `From the model's memory, unchecked`. Unfinished ones say `Stopped`, `Interrupted when the app closed`, `Cut off at the length limit` or the error text, with **Retry**.
- Right panel, "How this answer was made": Model, Ran on (`This PC`), Thinking, Loading time, Reading time, Total time, Tokens read and written, Requests sent out (`0`).
- Above the box: `Private, stays on this PC`. Enter sends, Shift+Enter makes a new line. **Think** is hidden for a model without it.

- [ ] **Step 1: Write the failing tests**

```
tree:      branch, siblings in time order, newest leaf of a branch, one message with three retries
useReply:  joins text; a repeated seq is ignored; after a drop it continues without a gap
Reply:     "<img src=x onerror=...>", "![a](http://e.test/x)" and "[a](http://e.test)" render no img and no link;
           the link's address is shown as text; tables and code blocks render
Composer:  Enter sends once while a send is under way; "keeps the draft when sending fails"; Enter during
           text composition (isComposing) does not send
Compare:   nothing runs before "Run it"; "Continue from this one" sets that leaf
HowMade:   a missing number shows "not measured", never 0 or NaN
```

- [ ] **Step 2:** Run `npm test`. Expected: FAIL.
- [ ] **Step 3: Implement.** A `request_id` is `crypto.randomUUID()`, made once per press and reused if that same send is tried again. The view follows new text only while it is already at the bottom. A screen reader hears state changes, not every word (`aria-live` on the state line only).
- [ ] **Step 4:** Run `npm test` and `npm run build`. Expected: PASS.
- [ ] **Step 5: Commit** `add the conversation view`

---

### Task 10: The whole app, here and on Van's PC

**Files:** Modify only what the checks show. Output `/mnt/project-files/research/chat-phase-1-check-<date>.md` and screenshots.

- [ ] **Step 1: Browser check here** with the real app, the built page and the fake server, driven by the preinstalled Chromium. Each must hold: open by link; send; refresh in the middle and see the same reply finish; switch mid-chat; stop during a load; edit, retry, compare; delete a chat; a second tab; sign-in kept after an app restart; Chromium reports the page as installable; no browser console error, no CSP report, and no request to any address but 127.0.0.1:8770. Take screenshots at 1440 and 390 px and compare them with the approved drawing.
- [ ] **Step 2: Full suites.** `python -m pytest` with and without the `app` packages, and `npm test`. Expected: all pass.
- [ ] **Step 3: Whole-branch review** by a fresh reviewer, using the Review Focus list and the phase 1 rows of the design's security table. Fix what it finds and rerun only the affected tests.
- [ ] **Step 4: Try it on Van-Desktop** with real models, in the Task 3 worktree: a chat on Gemma, switch to Qwen, compare, refresh during a load, Ctrl+C, and installing the page as an app in Edge. Record load times against the 13.6 s and 16.6 s measured on December 30, lowest free RAM, and that the marker word is nowhere outside `chat.db`.
- [ ] **Step 5: Open the pull request** with the check results, and what was not tested. Van merges it.

**Phase 1 is done when** switching shows progress and never loses a message, a refresh keeps the reply, and the locks on the PC pass their tests.
