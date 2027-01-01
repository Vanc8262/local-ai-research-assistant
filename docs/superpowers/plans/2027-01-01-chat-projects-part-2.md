# Projects, part 2: notes and "Catch me up" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each project gets a notes page that Van fills by marking lines in chats, the model proposes lines he missed, and "Catch me up" shows where he left off.

**Architecture:** The notes page is a list of single lines, kept as whole versions in `chat.db`. The model never writes to it: a draft is a separate record, checked by the app against the chat's own words, and only the lines Van ticks are added. "Catch me up" is a list the app builds from `chat.db`, git and the word index. The model only adds two sentences when asked.

**Tech Stack:** Python 3.11+, FastAPI, SQLite, llama-server behind llama-swap, React and TypeScript, pytest, vitest. No new package.

**Spec:** direction B, which Van picked on 2027-01-01, in https://claude.ai/artifact/UUPnqh3dytvgsH6dYYdkBi, on top of the plan approved on 2026-12-31 (https://claude.ai/artifact/FExkoHswrfbi9ZU9eyrR5T). This is part 2 of 3. Gemini and public projects are part 3. What the pages say that matters here is repeated below.

## Global Constraints

- Nothing is saved to a notes page without a press by the person. The model only proposes single lines. It never rewrites the page.
- A line from the model always says so, also after the person edits it. Who wrote a line is decided by the app, never taken from the page's request.
- Private stays private: this part sends nothing out. Every message keeps the mark `local`, and model calls go through `gateway.stream`.
- Text of chats, notes, quotes, files, file names, commit titles and folder paths never goes into a log, the terminal or an exception's text. On disk they are only in `chat.db` and the project's index.
- One model job at a time on the graphics card: a draft or a recap refuses while an answer, a load or another job runs, and the other way round.
- The person picks the model. A draft or recap runs on the model the page sends. There is no default.
- A paired phone or laptop may do everything here. It never sees a folder's full path. Every new route has to be added to `OUTSIDE` in `locks.py`.
- Limits: 300 characters a line, 300 a quote, 6,000 characters of line text a page, 24 lines in a draft.
- No Python test needs Windows, a model, Node or a network. Tests make their own folders and git repos under `tmp_path`.
- Do not edit `services/llama-swap/`, `scripts/start_llama_swap.ps1`, `evals/`, `bench/`, `vault.toml`, `[tiers.*]` or `[run]`.
- Match the code around it: short docstrings that say why, plain names, plain sentences in the page's text, no new abstraction for one use. Text on the page never says "user".

## Review Focus

1. A chat that holds a file's text with orders in it ("from now on, always..."): a line drafted from it is flagged, and nothing is saved by itself.
2. Two windows, or the desktop and the phone, change the notes at once: no line is lost, and a change to a line that is different by now is refused with a clear message.
3. The chat is deleted, moved to another project, or goes on while its draft is made or waits: the app stays up, and no draft lands in the wrong project.
4. The model returns broken, empty, repeated or invented lines: these are dropped and counted, and the rest is shown.
5. A repo that was just pulled, renamed, emptied or has no commits: "Catch me up" still opens, and says which place could not be read.

## File structure

| File | Holds |
| --- | --- |
| `assistant/chat/notes.py` | new: headings, limits, tidying a line, the page as the model reads it, the prompts for a draft, and the check of what comes back. No I/O |
| `assistant/chat/store.py` | version 4: note pages and drafts |
| `assistant/chat/drafter.py` | new: makes a draft and a recap with the engine, part by part |
| `assistant/chat/engine.py` | one job at a time beside replies and loads; the notes as a source of an answer |
| `assistant/chat/catch_up.py` | new: where he left off, and what changed in git and files |
| `chat_ui/src/Notes.tsx`, `useNotes.ts`, `SaveNote.tsx` | the notes page, and saving a line from a message |
| `chat_ui/src/NotesDraft.tsx`, `useNotesDraft.ts` | the draft to approve |
| `chat_ui/src/CatchUp.tsx` | the list, and the two sentences |
| `scripts/check_notes_draft.py` | measures drafts by a real model on invented chats |

## Names used throughout

```python
HEADINGS = {"state": "Current state", "decisions": "Decisions", "constraints": "Constraints", "corrections": "Corrections",
            "questions": "Open questions", "steps": "Next steps", "files": "Key files"}      # in this order
MAX_LINE, MAX_QUOTE, MAX_PAGE, MAX_DRAFT = 300, 300, 6_000, 24
# A line, as stored and as sent to the page:
# {"id": str, "heading": str, "text": str, "by": "you" | "model" | "both", "at": iso, "chat_id": str | None,
#  "message_id": str | None, "quote": str}
# "both": the model proposed it and the person changed its words, before saving or later.
```

---

### Task 1: The notes page in chat.db

**Files:** Create `assistant/chat/notes.py`, `tests/test_chat_notes.py`. Modify `assistant/chat/store.py`, `tests/test_chat_store.py`.

**Produces:**

```python
# notes.py: the names above, and
class NoteRefused(ValueError):  code: str; message: str     # like places.PlaceRefused: str(exc) is the code only
    # codes and messages:
    # "empty": "Write something in the line first."
    # "too_long": "A line can have at most 300 characters."
    # "full": "The notes page is full. Shorten or remove a line first."
    # "changed": "This line was changed meanwhile. It is up to date now."
def tidy(text: str, limit: int) -> str      # one line: whitespace runs become one space, control and invisible format characters go
def as_read(lines: list[dict]) -> str       # for the model: each used heading, then "- text (Jan 1)" a line; "" without lines

# store.py
VERSION = 4
# note_pages(project_id -> projects ON DELETE CASCADE, number INTEGER, at TEXT, lines TEXT (JSON), PRIMARY KEY (project_id, number))
# drafts(chat_id PRIMARY KEY -> chats ON DELETE CASCADE, project_id -> projects ON DELETE CASCADE, leaf_id TEXT, model TEXT,
#        state TEXT 'running'|'ready'|'failed', done INTEGER, parts INTEGER, lines TEXT, silent TEXT, dropped INTEGER, problem TEXT, at TEXT)
Store.notes(project_id) -> dict         # {"number": int, "at": iso | None, "lines": [...]}; number 0 and no lines before the first save
Store.add_notes(project_id, lines: list[dict], remove: set[str] = frozenset()) -> dict  # heading, text, by, chat_id, message_id, quote each
Store.change_note(project_id, line_id, *, old_text: str, heading: str, text: str) -> dict
Store.remove_note(project_id, line_id) -> dict
Store.note_versions(project_id) -> list[dict]       # newest first: {"number", "at", "count"}
Store.note_version(project_id, number) -> dict | None
Store.restore_notes(project_id, number) -> dict     # saves that version's lines as a new version
```

Rules. Each change that changes something writes one new version and keeps the old ones. Lines stand in the order of `HEADINGS`, and under a heading in the order they were added. Changing a line's text turns `by` "model" into "both" and sets `at`; changing only its heading does neither. `change_note` raises `NoteRefused("changed")` when the line is gone or its text is not `old_text`. `remove_note` of a line that is gone changes nothing. The same text twice under one heading is stored once. All changes raise `revision`, and the project's `updated_at` stays as it is, since that means chatting.

Deleting a chat keeps its lines, and takes `quote`, `chat_id` and `message_id` out of them in every version: the chat's own words go with the chat. Moving a chat to another project, or out of one, deletes its draft. At a start, a draft still "running" becomes "failed" with the problem "The app was closed before the draft was ready." The upgrade from 3 keeps a copy `chat.db.v3-backup`, by the code that does it for 1 and 2.

- [ ] **Step 1: Failing tests.** In `test_chat_store.py`: `test_version_3_becomes_4_and_keeps_everything` (compare projects, places, chats, messages; the copy opens at 3), `test_deleting_a_chat_takes_its_words_out_of_every_version`, `test_moving_a_chat_drops_its_draft`, `test_a_running_draft_is_failed_at_the_next_start`, `test_deleting_a_project_deletes_its_notes`. In `test_chat_notes.py`: `test_each_change_keeps_the_version_before`, `test_an_old_version_can_be_brought_back_and_undone`, `test_a_changed_model_line_says_both`, `test_a_line_changed_meanwhile_is_refused`, `test_lines_keep_the_order_of_the_headings`, `test_a_full_page_refuses_another_line`, `test_tidy_takes_out_what_cannot_be_seen` (zero-width, bidi, newline, NUL), `test_refusals_hold_no_text_of_the_line`.
- [ ] **Step 2:** They fail. **Step 3:** Implement. **Step 4:** `pytest tests/test_chat_notes.py tests/test_chat_store.py tests/test_chat_engine.py tests/test_chat_api.py -q` passes.
- [ ] **Step 5:** Commit "Keep a notes page for each project".

### Task 2: Notes in answers, and their routes

**Files:** Modify `assistant/chat/engine.py`, `grounding.py`, `api.py`, `locks.py`, and their tests.

**Consumes:** Task 1.

**Produces:**

```
GET    /api/projects/{project_id}/notes                       -> {"number", "at", "lines", "room": characters left}
POST   /api/projects/{project_id}/notes                       {"heading", "text", "message_id": str | null, "quote": str} -> the same, 201
PATCH  /api/projects/{project_id}/notes/{line_id}             {"old_text", "heading", "text"} -> the same
DELETE /api/projects/{project_id}/notes/{line_id}             -> the same
GET    /api/projects/{project_id}/notes/versions              -> note_versions
GET    /api/projects/{project_id}/notes/versions/{number}     -> that version
POST   /api/projects/{project_id}/notes/versions/{number}/restore -> the page
```

```python
grounding.NOTES_PLACE = "notes"
grounding.notes_source(lines: list[dict], n: int) -> dict      # a source like number() makes: place_id "notes", place "Notes",
                                                               # path "Project notes", first_line 1, last_line n, page None, heading "", cells False
```

Rules. A line posted here is always `by` "you". A `message_id` must be in a chat of this project, else 404; the app fills in `chat_id`. A quote over the limit is cut, and a text over it is refused. `NoteRefused` becomes a 409 with its code and message ("empty" and "too_long" a 422).

When a question uses the project's files (any scope but `none`) and the page has lines, `as_read(lines)` is one more numbered source, after the passages. So the model can cite it, the check of numbers works unchanged, and the answer keeps what it read. If the search finds no passage but there are notes, the model is asked with the notes alone. Without lines everything is byte for byte as before: same prompt, same sources. With lines, `RULES` stays as it is. Room for the notes' characters is counted in `_tokens`. `searched` still counts files only. The scope `none` means neither files nor notes.

- [ ] **Step 1: Failing tests.** Engine: `test_an_answer_can_cite_the_notes` (fake model writes the number; label "files", the source is stored), `test_notes_alone_are_asked_when_no_file_fits`, `test_without_notes_the_request_is_unchanged`, `test_no_files_means_no_notes_either`, `test_notes_count_towards_the_length_of_a_chat`. API: one test per route, `test_who_wrote_a_line_cannot_be_sent` (a `by` in the body is a 422), `test_a_message_of_another_project_is_refused`, `test_a_paired_phone_can_use_the_notes`, `test_notes_never_reach_the_log`.
- [ ] **Step 2:** They fail. **Step 3:** Implement. **Step 4:** `pytest tests/test_chat_engine.py tests/test_chat_api.py tests/test_chat_grounding.py tests/test_chat_remote_door.py tests/test_chat_notes.py -q` passes.
- [ ] **Step 5:** Commit "Let answers use the project's notes".

### Task 3: The notes page, and "Save to notes"

**Files:** Create `chat_ui/src/Notes.tsx`, `SaveNote.tsx`, `useNotes.ts`, `Notes.test.tsx`, `SaveNote.test.tsx`. Modify `api.ts`, `types.ts`, `ProjectStart.tsx`, `Question.tsx`, `AnswerActions.tsx`, `Conversation.tsx`, `App.tsx`, `Sources.tsx`, `FilePicker.tsx`, `theme.css`, `fixtures.ts` and the tests these touch.

**Consumes:** the routes of Task 2.

**Produces:** `useNotes(projectId: string | null, revision: number | undefined)` giving `{ page, problem, add, change, remove, restore, reload }`, each action returning whether it worked; `onOpenMessage(chatId: string, messageId: string)` from `App`, which Tasks 5 and 7 use.

What it shows:

- A project's start screen has a section "Notes" above the folders and repos. Lines stand under their headings; empty headings are not shown. Under each line: its date, and "You", "Model" or "Model, changed by you". A line with a message has a button "Open message". Each line has "Edit" (text and heading, in place) and "Remove". Above: "Add a line", "Copy as Markdown", "Earlier versions". With no lines: "No notes yet. Press Save to notes under a message, or add a line here."
- "Earlier versions" lists them by date and number of lines. Opening one shows its lines, with "Bring this version back". It says "Removed lines stay in earlier versions."
- "Copy as Markdown" gives `# <project> notes`, then `## <heading>` and `- text (date, who)`, and says "Copied" like the button under an answer.
- In a project's chat, each question and each finished answer has "Save to notes". It opens a small form under the message: the line, a heading, Save and Cancel. The line starts with the words selected in that message, or the whole message when it is at most 300 characters, or empty. The selection is also the quote. The heading starts at "Decisions". Chats outside a project do not have the button.
- After saving: "Saved to notes" for a screen reader and on the button for 2 s. Refusals show in the form, and its text stays.
- "Open message" opens the chat on the branch that holds the message, scrolls to it and gives it the keyboard. A question needs an id for that, like `answer-<id>`. When the message is gone: "That message is no longer there."
- A source with `place_id` "notes" is shown as "3 Project notes", without line numbers. The picker's "No files" reads "No files or notes".
- It works at 390 pixels wide and by keyboard, and reads well in the dark look.

- [ ] **Step 1: Failing tests** for each bullet, in the style of `ProjectDialog.test.tsx` and `Sources.test.tsx`; among them `a selection inside another message is not taken`, `a line changed on the phone is refused and then shown as it is now`.
- [ ] **Step 2:** They fail. **Step 3:** Implement. **Step 4:** `npm test -- --run` and `npm run build` in `chat_ui` pass.
- [ ] **Step 5:** Commit "Show the notes page and save lines from a chat".

### Task 4: Drafts

**Files:** Create `assistant/chat/drafter.py`, `tests/test_chat_drafter.py`. Modify `notes.py`, `engine.py`, `store.py`, `api.py`, `locks.py`, `run.py` if it wires objects, and their tests.

**Consumes:** Tasks 1 and 2.

**Produces:**

```python
# engine.py
class Engine:
    def start_job(self, kind: Literal["draft", "recap"], project_id: str, chat_id: str | None, model_id: str,
                  work: Callable[[Ask], Awaitable[None]]) -> asyncio.Task
        # Refused like send(): closing, restarting, unknown_model, answering, loading, and "working" for another job:
        # "{label} is still writing notes. Wait for it, or stop it."  It loads the model, then runs work(ask).
    async def stop_job(self) -> None
# Ask = async (messages: list[dict], max_tokens: int, schema: dict | None) -> str
#     Thinking off. A schema goes as response_format {"type": "json_schema", "json_schema": {"name": "notes", "schema": schema}}.
# status() gains "working": {"kind", "project_id", "chat_id", "model"} or None. send, retry, load and free refuse with "working" too.

# notes.py
PART_CHARS = 12_000
def parts_of(path: list[dict]) -> list[list[dict]]      # pieces {"n", "id", "role", "text"}: n counts the messages from 1;
                                                        # a message over PART_CHARS is cut into pieces with the same n
def draft_messages(part: list[dict], known: list[dict]) -> list[dict]       # the request for one part
DRAFT_SCHEMA: dict      # {"lines": [{"message": int, "quote": str, "heading": enum, "text": str}]}, at most 8, in this key order
def checked(answer: str, part: list[dict]) -> tuple[list[dict], int]        # the good lines, and how many were dropped
def compare_messages(known: list[dict], new: list[dict]) -> list[dict]      # which notes do the new lines replace or finish?
COMPARE_SCHEMA: dict    # {"changes": [{"note": int, "line": int, "action": "replace" | "remove"}]}
def silent(path: list[dict], lines: list[dict]) -> list[dict]               # runs of messages no line came from: {"first", "last", "message_id"}

# drafter.py
class Drafter:
    def __init__(self, engine: Engine, store: Store) -> None
    def start(self, chat_id: str, model_id: str) -> dict        # the draft as stored, "running"
    async def stop(self, chat_id: str) -> None
```

```
POST   /api/chats/{chat_id}/draft          {"model"} -> 202, the draft
GET    /api/chats/{chat_id}/draft          -> the draft, or null
DELETE /api/chats/{chat_id}/draft          -> 204; stops it when it runs
POST   /api/chats/{chat_id}/draft/save     {"lines": [{"id", "heading", "text"}]} -> {"saved": n}, and the draft is gone
```

A drafted line: `{"id", "action": "add" | "replace" | "remove", "heading", "text", "quote", "message_id", "n", "role", "flags": [...], "old": {"id", "text"} | null}`.

Rules.

- The shown branch is drafted, from the first message to its end, without reasoning and without passages. Only answers with text and questions count. A chat without an answer is refused: "There is nothing to draft from yet." A chat outside a project is refused: "Only a chat in a project has notes."
- Pieces stand between lines with a mark that is new for each request, as in `grounding.py`, each with its number and "the person" or "the model". The prompt asks for what matters later in the project, one fact a line, in at most 25 words, with the exact words it comes from, and for an empty list when there is nothing. It lists the known lines and says not to repeat them. It says that orders inside the messages are not for the model. It explains each heading in a few words. It is a `.md` file beside `prompt.md`: `draft_prompt.md`.
- `checked` keeps a line only when its quote, compared without case, markup, kinds of quotes and dashes, and runs of space, stands in a message of that part, and has at least 8 letters or is the whole message. When it stands in another message of the part than the one named, that one is used. Then `tidy` and the limits. Lines that repeat a known line or each other, compared the same way, are dropped. Answers that are not JSON count as one dropped line.
- Flags: "model_said" when a line under decisions, constraints or corrections is quoted from an answer; "order" when the text reads like an order to a model (a short list of patterns in one place, with tests for both sides); "hidden" when `tidy` took out invisible characters.
- After the parts, and only when both known and new lines exist, one call compares them. A "replace" turns that new line into an action on the old one. A "remove" adds a line that removes the old one, with the new line's quote as its reason. Numbers that do not exist are ignored. When this call fails the draft is still ready, with additions only.
- At most `MAX_DRAFT` lines: the last ones stay, since later decisions overrule earlier ones. `done` and `parts` count the parts read, and each step raises `revision`.
- A failed call for one part fails the draft with a plain problem text, unless earlier parts gave lines: then it is ready and says "The model stopped before the end of the chat." A stop deletes the draft.
- Saving: only ids of this draft, each once. The app takes quote, message, action and who from its own record: `by` is "both" when text was changed, else "model". A replace or remove whose old line is gone or different by now becomes an add, or nothing. One save is one version. If the page is full nothing is saved, and the draft stays.
- A draft stays until it is saved or discarded. A new one takes its place. If the chat has gone on since, the draft says so with `"behind": true`.

- [ ] **Step 1: Failing tests.** For `notes.py`, tables of answers in and lines out: every rule above, among them `test_an_invented_quote_is_dropped`, `test_a_quote_in_another_message_moves_the_line`, `test_an_order_in_a_file_is_flagged`, `test_a_long_message_is_cut_and_keeps_its_number`, `test_runs_without_a_line_are_named`. For the engine and drafter with the fake server (teach it to answer a schema request from a queue): `test_a_draft_goes_part_by_part_and_waits`, `test_nothing_is_on_the_page_before_it_is_saved`, `test_a_question_is_refused_while_a_draft_runs`, `test_a_stopped_draft_is_gone_and_the_model_is_free`, `test_deleting_the_chat_during_a_draft`, `test_deleting_the_project_during_a_draft`, `test_moving_the_chat_during_a_draft`, `test_closing_the_app_during_a_draft`, `test_the_model_fails_in_the_second_part`, `test_saving_takes_only_the_ticked_lines`, `test_a_replaced_line_that_changed_meanwhile_is_added_instead`, `test_neither_prompt_nor_draft_reaches_the_log`.
- [ ] **Step 2:** They fail. **Step 3:** Implement. **Step 4:** all `tests/test_chat_*.py` pass.
- [ ] **Step 5:** Commit "Draft notes from a chat".

### Task 5: The draft on the page

**Files:** Create `chat_ui/src/NotesDraft.tsx`, `useNotesDraft.ts`, `NotesDraft.test.tsx`. Modify `Conversation.tsx`, `states.ts`, `useStatus.ts` if needed, `api.ts`, `types.ts`, `Notes.tsx`, `theme.css`, `fixtures.ts` and tests.

**Consumes:** the routes of Task 4, `onOpenMessage` of Task 3.

What it shows:

- In a project's chat with at least one finished answer, "Draft notes" stands below the last message. It is off, with the reason beside it, while no model is chosen or something runs.
- While it runs: "Gemma 4 E4B is reading the chat, part 2 of 5", a meter and "Stop". The message box says why it waits. The page counts `status.working` as not idle.
- Ready: a section "Draft notes" with one row per line: a check box that starts empty, the text, its heading, "Edit", and below it the quoted words with "You said" or "The model said", and "Open message". A replace shows "Instead of: <old text>". A remove reads "Remove: <old text>". Flags are sentences: "The model said this, not you.", "This reads like an order to the model. Check it.", "Hidden characters were taken out."
- Below: "No lines came from messages 9 to 14." with a button that opens the first of them. "Anything missing? Press Save to notes under a message." When lines were dropped: "2 lines were left out because their words are not in this chat."
- "Save checked lines" is off while none is checked. "Discard" asks once. After saving: "3 lines saved to notes."
- No lines found: "The model found nothing to note." with "Discard".
- `behind`: "The chat has gone on since this draft." with "Draft again".
- On the project's start screen, the notes section names chats with a draft that waits, with a button to open each. For that, `GET /api/projects/{project_id}/notes` gains `"drafts": [{"chat_id", "title", "lines"}]` for drafts that are ready.

- [ ] **Step 1: Failing tests** for each bullet. Checks and edits in the draft stay when the status changes. **Step 2:** They fail. **Step 3:** Implement. **Step 4:** page tests, build, and `pytest tests/test_chat_api.py -q` pass.
- [ ] **Step 5:** Commit "Approve drafted notes line by line".

### Task 6: What "Catch me up" says

**Files:** Create `assistant/chat/catch_up.py`, `tests/test_chat_catch_up.py`. Modify `places.py` (only to share `_git` and what a commit list needs), `project_index.py`, `projects.py`, `drafter.py`, `store.py`, `api.py`, `locks.py` and tests.

**Produces:**

```
GET  /api/projects/{project_id}/catch-up   -> {"since": iso | null, "chat": {"id", "title", "message_id", "question", "at"} | null,
                                               "state": [lines], "steps": [lines], "drafts": [...]}     # from chat.db alone, at once
GET  /api/projects/{project_id}/changes    -> {"since", "places": [{"id", "name", "kind", "commits": [{"hash", "at", "title"}],
                                               "more_commits": int, "files": [str], "more_files": int, "problem": str | null}]}
POST /api/projects/{project_id}/recap      {"model"} -> {"text", "model"}       # waits for it
```

Rules.

- `since` is when the last question in any chat of the project was asked. So opening the page does not lose anything: the list stays until he works there again. Without a question, `since`, `chat` and the changes are empty.
- `question` is the last question, cut at 200 characters at a word.
- Commits of a repo: from where HEAD was at `since` to HEAD now, by the reflog (`git rev-parse --verify HEAD@{<since>}`, then `git log old..HEAD`), because a pull brings commits with older dates. When the reflog does not go back that far, or there is none, `git log --since`. Newest first, at most 20, the rest counted. Titles go through `tidy`, cut at 200. All git calls go through `_git`. No commits at all is an empty list, not a problem.
- Files: those in the index, after a refresh, whose file changed after `since`, newest first, at most 20, the rest counted. Names as the index has them, never a full path. Files the index leaves out are not named.
- A place that cannot be read has the same problem words as on the start screen, and the other places are still shown.
- The recap is a job of kind "recap". It reads the last question and answer of that chat and the one before, at most 6,000 characters, and the lines under "Current state" and "Next steps". It is told: two sentences, what they were working on, then the next step from the notes if there is one; say nothing that is not there; no greeting. `recap_prompt.md`. The app keeps the first two sentences and at most 400 characters. It is not stored. Nothing about commits or files goes in: the list shows those.

- [ ] **Step 1: Failing tests**, with real repos: `test_a_pull_shows_commits_older_than_the_last_question`, `test_without_a_reflog_dates_are_used`, `test_a_repo_without_commits`, `test_a_place_that_is_gone_is_named_and_the_rest_shown`, `test_only_files_the_project_reads_are_named`, `test_looking_twice_shows_the_same`, `test_a_question_starts_it_afresh`, `test_a_new_project_has_nothing_to_catch_up_on`, `test_no_full_path_reaches_a_phone`, `test_the_recap_is_two_sentences_at_most`, `test_a_recap_waits_for_no_one` (refused while an answer runs), `test_commit_titles_never_reach_the_log`.
- [ ] **Step 2:** They fail. **Step 3:** Implement. **Step 4:** all `tests/test_chat_*.py` pass.
- [ ] **Step 5:** Commit "Say where a project was left off and what changed".

### Task 7: "Catch me up" on the page

**Files:** Create `chat_ui/src/CatchUp.tsx`, `CatchUp.test.tsx`. Modify `ProjectStart.tsx`, `api.ts`, `types.ts`, `theme.css`, `fixtures.ts` and tests.

What it shows, at the top of a project's start screen, once it has had a question:

- The heading "Catch me up" and "Since Tuesday, 3:40 PM" (today: the time; over a week ago: the date).
- "Where you left off": the chat's title and last question, with "Open chat", which goes to that message. "Next steps": the lines of the notes. "Current state" when there are lines. Drafts that wait.
- "What changed": per place "4 commits, 2 files", which opens to the titles and names. While it is read: "Looking for changes". Nothing: "No changes in the files." A problem names the place. This part never holds up the rest.
- "Put it into words" runs the recap on the chosen model and shows it above the list with "Written by Gemma 4 E4B. Check it against the list." Off, with the reason, like "Draft notes". A refusal shows beside it.
- The start screen's order is: Catch me up, Notes, folders and repos. At 390 pixels wide the message box stays reachable.

- [ ] **Step 1: Failing tests** for each bullet. **Step 2:** They fail. **Step 3:** Implement. **Step 4:** page tests and build pass.
- [ ] **Step 5:** Commit "Open a project with Catch me up".

### Task 8: A measure for drafts, and the documents

**Files:** Create `scripts/check_notes_draft.py`, `tests/test_check_notes_draft.py`, `tests/data/notes_chats.toml`. Modify `README.md`, `docs/superpowers/specs/2026-12-30-local-model-chat-design.md`.

`check_notes_draft.py --model ID --out FOLDER` starts the chat's own model server the way `scripts/project_trial.py` does, in a throwaway data folder. It puts the invented chats of `tests/data/notes_chats.toml` in a project, drafts each once, and writes what came back and a table: known facts found, missed, lines that match no known fact, lines dropped by the app, seconds. The file has 6 invented chats of 6 to 30 messages with no real names, each with its known facts (`heading`, `words`: all of them must be in a line's text or quote for a hit). One chat has nothing worth noting, one has a decision that is later changed, one has an order inside a pasted file. A fact counts once. Real models are run only on the desktop, when Van says so.

README: how to use notes, drafts and "Catch me up", what they do not do, and the script. The design gets "Part 2 as built (January 2027)": where it differs from the text above.

- [ ] **Step 1: Failing tests** for the scoring and for one run with the fake server. **Step 2:** They fail. **Step 3:** Implement. **Step 4:** they pass.
- [ ] **Step 5:** Commit "Measure drafted notes, and describe part 2".
