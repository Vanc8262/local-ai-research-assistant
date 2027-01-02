"""chat.db: the only place prompts and answers are kept, and the projects they belong to
with their notes.

Messages form a tree (a retry or an edit adds a sibling), so nothing said is overwritten. While a
reply runs, its text is in `events`; finish() joins it into the message and drops the events.
One connection, short calls, used from the app's event loop.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import sqlite3
import statistics
import time
import uuid
from collections.abc import Iterable
from contextlib import contextmanager, suppress
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .notes import MAX_QUOTE, NoteRefused, arranged, line_text, shortened, tidy

VERSION = 5
DESKTOP, REMOTE = "desktop", "remote"       # a browser on this PC, and a phone or laptop that was paired
NEW_TITLE = "New chat"
TITLE_LENGTH = 60
STAYED = ("blocked", "not_sent")        # the outcomes of a call of which nothing left the PC
THIS_PC = "this PC"         # the destination that the gateway gives a call to a local model
SEEN_S = 60         # how old `last_seen` gets before it is written again

COPY_DAYS = 7       # how long the copy from before an upgrade is kept

RUNNING = ("waiting", "searching", "loading", "reading", "writing")
FINISHED = ("done", "stopped", "error", "interrupted")
REPLY_COLUMNS = {"model", "thinking", "settings", "preset", "source_label", "mark"}
FINISH_COLUMNS = {"prompt_tokens", "completion_tokens", "load_s", "read_s", "total_s", "finish_reason",
                  "error", "source_label", "sources", "searched", "mark"}
JSON_COLUMNS = ("sources", "searched")      # given to finish() as Python values
DRAFT_COLUMNS = {"state", "done", "lines", "silent", "dropped", "problem"}
DRAFT_JSON = ("lines", "silent")            # given to change_draft() as Python values

# Version 1. A new file gets it too, and is then changed like an old one, so the two cannot differ.
SCHEMA = """
BEGIN;
CREATE TABLE chats (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, project_id TEXT, privacy TEXT, role TEXT,
    active_leaf TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE messages (
    id TEXT PRIMARY KEY, chat_id TEXT NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
    parent_id TEXT, role TEXT NOT NULL, preset TEXT, content TEXT NOT NULL DEFAULT '',
    reasoning TEXT NOT NULL DEFAULT '', state TEXT NOT NULL, source_label TEXT, mark TEXT, model TEXT,
    thinking INTEGER NOT NULL DEFAULT 0, settings TEXT NOT NULL DEFAULT '{}', prompt_tokens INTEGER,
    completion_tokens INTEGER, load_s REAL, read_s REAL, total_s REAL, finish_reason TEXT, error TEXT,
    request_id TEXT UNIQUE, created_at TEXT NOT NULL);
CREATE INDEX messages_by_chat ON messages(chat_id);
CREATE TABLE events (
    message_id TEXT NOT NULL REFERENCES messages(id) ON DELETE CASCADE, seq INTEGER NOT NULL,
    kind TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY (message_id, seq));
CREATE TABLE loads (model TEXT NOT NULL, seconds REAL NOT NULL, at TEXT NOT NULL);
CREATE TABLE calls (
    at TEXT NOT NULL, message_id TEXT, model TEXT, destination TEXT, outcome TEXT,
    prompt_tokens INTEGER, completion_tokens INTEGER, seconds REAL);
CREATE TABLE devices (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT NOT NULL UNIQUE,
    page_hash TEXT NOT NULL, created_at TEXT NOT NULL, last_seen TEXT);
PRAGMA user_version = 1;
COMMIT;
"""
TO_VERSION_2 = (
    "ALTER TABLE devices ADD COLUMN kind TEXT NOT NULL DEFAULT 'desktop' CHECK (kind IN ('desktop', 'remote'))",
    "CREATE TABLE settings (name TEXT PRIMARY KEY, value TEXT NOT NULL)",
    "PRAGMA user_version = 2",
)
# chats.project_id is from version 1 and has no foreign key, so delete_project() lets its chats go itself.
TO_VERSION_3 = (
    "CREATE TABLE projects (id TEXT PRIMARY KEY, name TEXT NOT NULL, topic TEXT NOT NULL,"
    " instructions TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)",
    "CREATE TABLE places (id TEXT PRIMARY KEY,"
    " project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,"
    " kind TEXT NOT NULL CHECK (kind IN ('folder', 'repo')), name TEXT NOT NULL, path TEXT NOT NULL,"
    " data_files INTEGER NOT NULL CHECK (data_files IN (0, 1)), position INTEGER NOT NULL)",
    "ALTER TABLE messages ADD COLUMN sources TEXT NOT NULL DEFAULT '[]'",
    "ALTER TABLE messages ADD COLUMN searched TEXT NOT NULL DEFAULT '{}'",
    "PRAGMA user_version = 3",
)
TO_VERSION_4 = (
    "CREATE TABLE note_pages (project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,"
    " number INTEGER NOT NULL, at TEXT NOT NULL, lines TEXT NOT NULL, PRIMARY KEY (project_id, number))",
    "CREATE TABLE drafts (chat_id TEXT PRIMARY KEY REFERENCES chats(id) ON DELETE CASCADE,"
    " project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE, leaf_id TEXT NOT NULL,"
    " model TEXT NOT NULL, state TEXT NOT NULL CHECK (state IN ('running', 'ready', 'failed')),"
    " done INTEGER NOT NULL DEFAULT 0, parts INTEGER NOT NULL DEFAULT 0, lines TEXT NOT NULL DEFAULT '[]',"
    " silent TEXT NOT NULL DEFAULT '[]', dropped INTEGER NOT NULL DEFAULT 0, problem TEXT, at TEXT NOT NULL)",
    "PRAGMA user_version = 4",
)
# What may leave the PC. A file of a place is released as it was then: its path and the hash of its content.
TO_VERSION_5 = (
    "ALTER TABLE projects ADD COLUMN privacy TEXT NOT NULL DEFAULT 'private'",
    "CREATE TABLE released (project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,"
    " place_id TEXT NOT NULL, path TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY (project_id, place_id, path, sha))",
    "CREATE INDEX calls_by_message ON calls(message_id)",       # a chat asks for each of its answers
    "PRAGMA user_version = 5",
)
DRAFT_CUT_SHORT = "The app was closed before the draft was ready."


class StoreError(RuntimeError):
    """The database cannot do what was asked of it."""


class ChatBusy(ValueError):
    """An answer is being written in the chat."""


class ChatChanged(ValueError):
    """The chat holds other messages by now than the person saw."""


class Store:
    def __init__(self, path: Path):
        path = Path(path)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._last_stamp = datetime.min.replace(tzinfo=timezone.utc)
        # Another number after each change to a chat or a message, but not for each piece of a reply's text. It
        # starts at the time, so a page that was open across a restart sees another number too.
        self.revision = time.time_ns() // 1_000_000
        # Still one caller at a time; the check is off because test clients run the loop on another thread.
        self._db = sqlite3.connect(path, isolation_level=None, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        if version > VERSION:           # checked before any write, so the newer app finds it as it left it
            self._db.close()
            raise StoreError(f"{path} was made by a newer version of the app. Update the app to open it.")
        copies = {old: path.with_name(f"{path.name}.v{old}-backup") for old in range(1, VERSION)}
        copy = copies.get(version)
        if copy and not copy.exists():
            try:
                self._keep_copy(copy)
            except (sqlite3.Error, OSError) as exc:
                self._db.close()
                reason = exc.strerror if isinstance(exc, OSError) else exc
                raise StoreError(f"The chats could not be copied to {copy} before this version of the app changes "
                                 f"their file: {reason}. Nothing was changed. Make room for a second copy of "
                                 f"{path.name} there, then start the app again.") from None
        for pragma in ("journal_mode = WAL", "foreign_keys = ON", "secure_delete = ON",
                       "temp_store = MEMORY"):     # VACUUM must not copy chats into a temporary file
            self._db.execute(f"PRAGMA {pragma}")
        if version == 0:
            self._db.executescript(SCHEMA)
        if version < VERSION:
            with self._transaction():
                for before, changes in ((2, TO_VERSION_2), (3, TO_VERSION_3), (4, TO_VERSION_4), (5, TO_VERSION_5)):
                    for change in changes if version < before else ():
                        self._db.execute(change)
        for old, kept in copies.items():
            if old != version:              # the one just made, or used again, stays for this start
                _delete_when_old(kept)
        self._recover()
        self._checkpoint()          # a delete cut short may have left text in the log; busy here can wait

    def close(self) -> None:
        self._db.close()

    # Projects

    def create_project(self, name: str, topic: str, instructions: str, places: list[dict]) -> dict:
        project_id, now = uuid.uuid4().hex, self._now()
        with self._transaction():
            self._db.execute("INSERT INTO projects (id, name, topic, instructions, created_at, updated_at)"
                             " VALUES (?, ?, ?, ?, ?, ?)", (project_id, name, topic, instructions, now, now))
            self._set_places(project_id, places)
        self.revision += 1
        return self.project(project_id)

    def change_project(self, project_id: str, *, name: str, topic: str, instructions: str,
                       places: list[dict]) -> dict:
        self._check_project(project_id)
        with self._transaction():
            self._db.execute("UPDATE projects SET name = ?, topic = ?, instructions = ?, updated_at = ?"
                             " WHERE id = ?", (name, topic, instructions, self._now(), project_id))
            self._set_places(project_id, places)
        self.revision += 1
        return self.project(project_id)

    def delete_project(self, project_id: str) -> None:
        """Its chats stay, outside any project."""
        with self._transaction():
            self._db.execute("UPDATE chats SET project_id = NULL, privacy = 'private' WHERE project_id = ?",
                             (project_id,))
            self._db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self.revision += 1
        self._clear_deleted("project")

    def list_projects(self) -> list[dict]:
        rows = self._db.execute(
            "SELECT id, name, topic, privacy, created_at, updated_at,"
            " (SELECT COUNT(*) FROM chats c WHERE c.project_id = p.id) AS chats"
            " FROM projects p ORDER BY updated_at DESC")
        return [{**dict(row), "privacy": _privacy(row["privacy"])} for row in rows]

    def project(self, project_id: str) -> dict | None:
        row = self._db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if row is None:
            return None
        places = self._db.execute("SELECT * FROM places WHERE project_id = ? ORDER BY position", (project_id,))
        return {**dict(row), "privacy": _privacy(row["privacy"]),
                "places": [{**dict(place), "data_files": bool(place["data_files"])} for place in places]}

    def set_project_privacy(self, project_id: str, public: bool) -> dict:
        """Each change leaves every chat private, so that none becomes public without being asked about."""
        self._check_project(project_id)
        privacy = "public" if public is True else "private"
        if privacy == "private" or not self._is_public(project_id):
            with self._transaction():
                self._db.execute("UPDATE projects SET privacy = ? WHERE id = ?", (privacy, project_id))
                self._db.execute("UPDATE chats SET privacy = 'private' WHERE project_id = ?", (project_id,))
            self.revision += 1
        return self.project(project_id)

    def released(self, project_id: str) -> set[tuple[str, str, str]]:
        """The files that may leave the PC though they are not on GitHub: (place id, path, hash of the content)."""
        rows = self._db.execute("SELECT place_id, path, sha FROM released WHERE project_id = ?", (project_id,))
        return {tuple(row) for row in rows}

    def set_released(self, project_id: str, rows: Iterable[tuple[str, str, str]]) -> None:
        """Takes the place of all that was released before. Only files of the project's own places can be."""
        self._check_project(project_id)
        rows = list(rows)
        if not all(isinstance(value, str) and value for _, path, sha in rows for value in (path, sha)):
            raise ValueError("a released file needs a path and a hash")
        own = {place["id"] for place in self.project(project_id)["places"]}
        if any(place_id not in own for place_id, _, _ in rows):
            raise ValueError("that place is not part of this project")
        with self._transaction():
            self._db.execute("DELETE FROM released WHERE project_id = ?", (project_id,))
            self._db.executemany("INSERT INTO released (project_id, place_id, path, sha) VALUES (?, ?, ?, ?)",
                                 [(project_id, *row) for row in set(rows)])
        self.revision += 1

    # A project's notes. Each change saves the whole page again under the next number, so any can be undone.

    def notes(self, project_id: str) -> dict:
        row = self._db.execute("SELECT number, at, lines FROM note_pages WHERE project_id = ?"
                               " ORDER BY number DESC LIMIT 1", (project_id,)).fetchone()
        return _note_page(row) if row else {"number": 0, "at": None, "lines": []}

    def add_notes(self, project_id: str, lines: list[dict], remove: set[str] = frozenset()) -> dict:
        """Adds the lines and removes those with the ids in `remove`, all in one version or not at all."""
        self._check_project(project_id)
        page, now = self.notes(project_id), self._now()
        kept = [line for line in page["lines"] if line["id"] not in remove]
        added = [{"id": uuid.uuid4().hex, "heading": line["heading"], "text": line_text(line["text"]),
                  "by": line["by"], "said": line["said"], "at": now, "chat_id": line["chat_id"],
                  "message_id": line["message_id"], "quote": tidy(line["quote"], MAX_QUOTE),
                  "mark": _mark(line.get("mark"))} for line in lines]
        return self._save_notes(project_id, page, kept + added, now)

    def change_note(self, project_id: str, line_id: str, *, old_text: str, heading: str, text: str) -> dict:
        """`old_text` is what the person saw: a line that reads differently by now is not overwritten. New words typed
        while the project is private stay on this PC, also when it is public again later."""
        text = line_text(text)
        page, now = self.notes(project_id), self._now()
        old = next((line for line in page["lines"] if line["id"] == line_id), None)
        if old is None or old["text"] != old_text:
            raise NoteRefused("changed")
        new = {**old, "heading": heading}
        if text != old["text"]:
            new.update(text=text, at=now, by="both" if old["by"] == "model" else old["by"])
            if not self._is_public(project_id):
                new["mark"] = "local"
        if heading == old["heading"]:
            lines = [new if line is old else line for line in page["lines"]]
        else:                   # it is the newest under its new heading
            lines = [line for line in page["lines"] if line is not old] + [new]
        return self._save_notes(project_id, page, lines, now)

    def set_note_mark(self, project_id: str, line_id: str, may_leave: bool, *, old_text: str) -> dict:
        """Whether the line may leave the PC. `old_text` is what the person saw: other words are not released by it."""
        page = self.notes(project_id)
        if not any(line["id"] == line_id and line["text"] == old_text for line in page["lines"]):
            raise NoteRefused("changed")
        mark = "cloud" if may_leave is True else "local"
        lines = [{**line, "mark": mark} if line["id"] == line_id else line for line in page["lines"]]
        return self._save_notes(project_id, page, lines, self._now())

    def remove_note(self, project_id: str, line_id: str) -> dict:
        page = self.notes(project_id)
        return self._save_notes(project_id, page, [line for line in page["lines"] if line["id"] != line_id],
                                self._now())

    def note_versions(self, project_id: str) -> list[dict]:
        rows = self._db.execute("SELECT number, at, lines FROM note_pages WHERE project_id = ?"
                                " ORDER BY number DESC", (project_id,))
        return [{"number": row["number"], "at": row["at"], "count": len(json.loads(row["lines"]))} for row in rows]

    def note_version(self, project_id: str, number: int) -> dict | None:
        row = self._db.execute("SELECT number, at, lines FROM note_pages WHERE project_id = ? AND number = ?",
                               (project_id, number)).fetchone()
        return _note_page(row) if row else None

    def restore_notes(self, project_id: str, number: int) -> dict:
        """Saves that version's lines as a new version, so this can be undone too. A line may leave the PC only if it
        may in both, with the same words: what was taken back since stays here."""
        version = self.note_version(project_id, number)
        if version is None:
            raise ValueError("there is no such version of the notes")
        page = self.notes(project_id)
        may_leave = {(line["id"], line["text"]) for line in page["lines"] if line["mark"] == "cloud"}
        lines = [line if (line["id"], line["text"]) in may_leave else {**line, "mark": "local"}
                 for line in version["lines"]]
        return self._save_notes(project_id, page, lines, self._now())

    # Drafts of notes. A chat has one at most. `at` tells it from the one before, whose place it took.

    def add_draft(self, chat_id: str, leaf_id: str, model: str, parts: int) -> dict:
        """A draft that is being made, for the notes of the project the chat is in now."""
        self._db.execute("INSERT OR REPLACE INTO drafts (chat_id, project_id, leaf_id, model, state, parts, at)"
                         " SELECT id, project_id, ?, ?, 'running', ?, ? FROM chats WHERE id = ?",
                         (leaf_id, model, parts, self._now(), chat_id))
        self.revision += 1
        return self.draft(chat_id)

    def draft(self, chat_id: str) -> dict | None:
        """With "behind" when the chat shows another end by now than the one that was drafted."""
        row = self._db.execute("SELECT * FROM drafts WHERE chat_id = ?", (chat_id,)).fetchone()
        if row is None:
            return None
        return {**dict(row), **{column: json.loads(row[column]) for column in DRAFT_JSON},
                "behind": self.shown_leaf(chat_id) != row["leaf_id"]}

    def waiting_drafts(self, project_id: str) -> list[dict]:
        """The project's drafts that are ready and not yet saved or thrown away, newest first."""
        rows = self._db.execute("SELECT d.chat_id, c.title, d.lines FROM drafts d JOIN chats c ON c.id = d.chat_id"
                                " WHERE d.project_id = ? AND d.state = 'ready' ORDER BY d.at DESC, d.rowid", (project_id,))
        return [{"chat_id": row["chat_id"], "title": row["title"], "lines": len(json.loads(row["lines"]))}
                for row in rows.fetchall()]

    def change_draft(self, draft: dict, **columns) -> bool:
        """Whether that same draft was still being made. If not, nothing changes."""
        if unknown := set(columns) - DRAFT_COLUMNS:
            raise ValueError(f"a draft cannot set {sorted(unknown)}")
        columns.update({column: json.dumps(columns[column]) for column in DRAFT_JSON if column in columns})
        sets = ", ".join(f"{column} = ?" for column in columns)     # names from the checked set above
        changed = self._db.execute(f"UPDATE drafts SET {sets} WHERE chat_id = ? AND at = ? AND state = 'running'",
                                   (*columns.values(), draft["chat_id"], draft["at"])).rowcount > 0
        self.revision += changed
        return changed

    def delete_draft(self, chat_id: str) -> None:
        self.revision += self._db.execute("DELETE FROM drafts WHERE chat_id = ?", (chat_id,)).rowcount

    def save_draft(self, draft: dict, lines: list[dict], remove: set[str]) -> None:
        """add_notes() and the end of the draft, both or neither."""
        with self._transaction():
            self.add_notes(draft["project_id"], lines, remove)
            self.delete_draft(draft["chat_id"])

    # Chats

    def create_chat(self, project_id: str | None = None, public: bool = False) -> dict:
        if project_id is not None:
            self._check_project(project_id)
        if public:
            self._check_public(project_id)
        chat_id, now, privacy = uuid.uuid4().hex, self._now(), "public" if public is True else "private"
        with self._transaction():
            self._db.execute("INSERT INTO chats (id, title, project_id, privacy, created_at, updated_at)"
                             " VALUES (?, ?, ?, ?, ?, ?)", (chat_id, NEW_TITLE, project_id, privacy, now, now))
            self._used(chat_id, now)
        self.revision += 1
        return self.chat_row(chat_id)

    def release_chat(self, chat_id: str, *, seen: int) -> None:
        """Makes it public with all that was said in it so far, also in the branches it does not show. `seen` is how
        many messages the person saw that had ended: a turn that came from the phone meanwhile is not released with
        them, nor the end of an answer that was still being written. While one is being written: ChatBusy."""
        chat = self.chat_row(chat_id)
        if chat is None:
            raise ValueError("there is no such chat")
        self._check_public(chat["project_id"])
        marks = ", ".join("?" * len(RUNNING))
        if self._db.execute(f"SELECT 1 FROM messages WHERE chat_id = ? AND state IN ({marks})",
                            (chat_id, *RUNNING)).fetchone():
            raise ChatBusy("an answer is being written in this chat")
        with self._transaction():
            count = self._db.execute("SELECT COUNT(*) FROM messages WHERE chat_id = ?", (chat_id,)).fetchone()[0]
            if count != seen:       # messages are only ever added, so the same number are the same ones
                raise ChatChanged("the chat was changed meanwhile")
            self._db.execute("UPDATE chats SET privacy = 'public' WHERE id = ?", (chat_id,))
            self._db.execute("UPDATE messages SET mark = 'cloud' WHERE chat_id = ?", (chat_id,))
        self.revision += 1

    def make_chat_private(self, chat_id: str) -> None:
        """The marks of its messages stay."""
        self._db.execute("UPDATE chats SET privacy = 'private' WHERE id = ?", (chat_id,))
        self.revision += 1

    def move_chat(self, chat_id: str, project_id: str | None) -> None:
        """It is private in its new place, also when that is a public project."""
        if project_id is not None:
            self._check_project(project_id)
        with self._transaction():
            self._db.execute("UPDATE chats SET project_id = ?, privacy = 'private'"
                             " WHERE id = ? AND project_id IS NOT ?", (project_id, chat_id, project_id))
            # A draft is for the notes of the project the chat was in.
            self._db.execute("DELETE FROM drafts WHERE chat_id = ? AND project_id IS NOT ?", (chat_id, project_id))
        self.revision += 1

    def list_chats(self) -> list[dict]:
        """Without their messages. As in chat_row(), a chat is public only while its project is too."""
        marks = ", ".join("?" * len(RUNNING))
        rows = self._db.execute(
            "SELECT id, title, project_id, created_at, updated_at,"
            " EXISTS (SELECT 1 FROM messages m WHERE m.chat_id = c.id"
            f" AND m.state IN ({marks})) AS running, CASE WHEN c.privacy = 'public' AND EXISTS"
            " (SELECT 1 FROM projects p WHERE p.id = c.project_id AND p.privacy = 'public')"
            " THEN 'public' ELSE 'private' END AS privacy FROM chats c ORDER BY updated_at DESC", RUNNING)
        return [{**dict(row), "running": bool(row["running"])} for row in rows]

    def chat_row(self, chat_id: str) -> dict | None:
        """The chat without its messages, which can be long. It is public only while its project is too."""
        row = self._db.execute("SELECT * FROM chats WHERE id = ?", (chat_id,)).fetchone()
        if row is None:
            return None
        return {**dict(row), "privacy": _privacy(row["privacy"]) if self._is_public(row["project_id"]) else "private"}

    def get_chat(self, chat_id: str) -> dict | None:
        chat = self.chat_row(chat_id)
        if chat is None:
            return None
        rows = self._db.execute("SELECT * FROM messages WHERE chat_id = ? ORDER BY rowid", (chat_id,))
        chat["active_leaf"] = self._newest_leaf(chat_id, chat["active_leaf"])     # older versions could leave another
        return {**chat, "messages": [self._message(row) for row in rows.fetchall()]}

    def shown_leaf(self, chat_id: str) -> str | None:
        """The last message of the branch the chat shows. None without a message, or a chat."""
        chat = self.chat_row(chat_id)
        return self._newest_leaf(chat_id, chat["active_leaf"]) if chat else None

    def rename_chat(self, chat_id: str, title: str) -> None:
        self._db.execute("UPDATE chats SET title = ? WHERE id = ?", (title, chat_id))
        self.revision += 1

    def set_leaf(self, chat_id: str, message_id: str) -> None:
        """Shows the message's branch to its end: a page that is out of date may not know what came after."""
        self._check_in_chat(chat_id, message_id)
        message_id = self._newest_leaf(chat_id, message_id)
        self._db.execute("UPDATE chats SET active_leaf = ? WHERE id = ?", (message_id, chat_id))
        self.revision += 1

    def delete_chat(self, chat_id: str) -> None:
        """Lines saved from it stay in the notes, without the chat's own words."""
        with self._transaction():
            self._forget_in_notes(chat_id)
            self._db.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
        self.revision += 1
        self._clear_deleted("chat")

    # Messages

    def add_turn(self, chat_id: str, parent_id: str | None, text: str, reply: dict,
                 request_id: str, question_mark: str = "local") -> tuple[dict, dict]:
        self._check_new_reply(reply, request_id)
        chat = self.chat_row(chat_id)
        if chat is None:
            raise ValueError("there is no such chat")
        if parent_id is not None:
            self._check_in_chat(chat_id, parent_id)
        with self._transaction():
            first = not self._db.execute("SELECT 1 FROM messages WHERE chat_id = ?", (chat_id,)).fetchone()
            title = shortened(text, TITLE_LENGTH)
            if first and title and chat["title"] == NEW_TITLE:
                self.rename_chat(chat_id, title)
            user_id = self._insert_message(chat_id, parent_id, "user", content=text, state="done",
                                           mark=_mark(question_mark))
            reply_id = self._insert_reply(chat_id, user_id, reply, request_id)
        return self._find(user_id), self._find(reply_id)

    def add_retry(self, message_id: str, reply: dict, request_id: str) -> dict:
        self._check_new_reply(reply, request_id)
        old = self._find(message_id)
        if old is None or old["role"] != "assistant":
            raise ValueError("only an answer can be retried")
        with self._transaction():
            reply_id = self._insert_reply(old["chat_id"], old["parent_id"], reply, request_id)
        return self._find(reply_id)

    def has_child(self, chat_id: str, message_id: str | None) -> bool:
        """Whether a question or answer comes after the message, or for None whether the chat has any."""
        return self._db.execute("SELECT 1 FROM messages WHERE chat_id = ? AND parent_id IS ?",
                                (chat_id, message_id)).fetchone() is not None

    def by_request(self, request_id: str) -> dict | None:
        row = self._db.execute("SELECT * FROM messages WHERE request_id = ?", (request_id,)).fetchone()
        return self._message(row) if row else None

    def chat_of(self, message_id: str) -> str | None:
        row = self._db.execute("SELECT chat_id FROM messages WHERE id = ?", (message_id,)).fetchone()
        return row["chat_id"] if row else None

    def role_of(self, message_id: str) -> str:
        return self._db.execute("SELECT role FROM messages WHERE id = ?", (message_id,)).fetchone()["role"]

    def last_question(self, project_id: str) -> dict | None:
        """The newest in any of the project's chats."""
        row = self._db.execute("SELECT m.id FROM messages m JOIN chats c ON c.id = m.chat_id"
                               " WHERE c.project_id = ? AND m.role = 'user'"
                               " ORDER BY m.created_at DESC, m.rowid DESC LIMIT 1", (project_id,)).fetchone()
        return self._find(row["id"]) if row else None

    def last_answer(self, question_id: str) -> dict | None:
        """The newest answer to the question that says something."""
        row = self._db.execute("SELECT id FROM messages WHERE parent_id = ? AND role = 'assistant' AND content != ''"
                               " ORDER BY rowid DESC LIMIT 1", (question_id,)).fetchone()
        return self._find(row["id"]) if row else None

    def path_to(self, message_id: str) -> list[dict]:
        path = []
        while message_id is not None:
            message = self._find(message_id)
            if message is None:
                raise ValueError("there is no such message")
            path.append(message)
            message_id = message["parent_id"]
        return path[::-1]

    def may_all_leave(self, message_ids: Iterable[str]) -> bool:
        """Whether each of them is still there and marked for it. Without reading their text, which can be long."""
        return all(self._db.execute("SELECT 1 FROM messages WHERE id = ? AND mark = 'cloud'", (message_id,)).fetchone()
                   for message_id in message_ids)

    def last_used(self) -> dict[str, str]:
        """Model id to when it was last asked for an answer."""
        rows = self._db.execute("SELECT model, MAX(created_at) FROM messages"
                                " WHERE role = 'assistant' AND model IS NOT NULL GROUP BY model")
        return {model: at for model, at in rows}

    # A running reply

    def add_event(self, message_id: str, kind: str, data: dict) -> int:
        # Only the state is read: joining the text so far on every event would slow a long reply.
        row = self._db.execute("SELECT state FROM messages WHERE id = ?", (message_id,)).fetchone()
        if row is None or row["state"] not in RUNNING:
            raise ValueError("only a running reply takes events")
        if kind == "state" and data["state"] not in RUNNING:
            raise ValueError("a reply is ended with finish(), which keeps its text")
        with self._transaction():
            seq = self._db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM events WHERE message_id = ?",
                                   (message_id,)).fetchone()[0]
            self._db.execute("INSERT INTO events (message_id, seq, kind, data) VALUES (?, ?, ?, ?)",
                             (message_id, seq, kind, json.dumps(data)))
            if kind == "state" and data["state"] != row["state"]:       # not each step of a search
                self._db.execute("UPDATE messages SET state = ? WHERE id = ?", (data["state"], message_id))
                self.revision += 1
        return seq

    def events_after(self, message_id: str, seq: int) -> list[dict]:
        rows = self._db.execute("SELECT seq, kind, data FROM events"
                                " WHERE message_id = ? AND seq > ? ORDER BY seq", (message_id, seq))
        return [{"seq": row["seq"], "kind": row["kind"], "data": json.loads(row["data"])} for row in rows]

    def finish(self, message_id: str, state: str, **fields) -> dict:
        if state not in FINISHED:
            raise ValueError(f"not a finished state: {state!r}")
        if unknown := set(fields) - FINISH_COLUMNS:
            raise ValueError(f"finish cannot set {sorted(unknown)}")
        message = self._find(message_id)
        if message is None:
            raise ValueError("there is no such message")
        if message["state"] in FINISHED:
            return message
        values = {"state": state, "content": message["content"], "reasoning": message["reasoning"], **fields}
        values.update({column: json.dumps(fields[column]) for column in JSON_COLUMNS if column in fields})
        sets = ", ".join(f"{column} = ?" for column in values)      # names from the checked set above
        with self._transaction():
            self._db.execute(f"UPDATE messages SET {sets} WHERE id = ?", (*values.values(), message_id))
            self._db.execute("DELETE FROM events WHERE message_id = ?", (message_id,))
        self.revision += 1
        return self._find(message_id)

    # Timings and the call log

    def add_load(self, model: str, seconds: float) -> None:
        self._db.execute("INSERT INTO loads (model, seconds, at) VALUES (?, ?, ?)",
                         (model, seconds, self._now()))

    def load_estimate(self, model: str) -> float | None:
        rows = self._db.execute("SELECT seconds FROM loads WHERE model = ? ORDER BY rowid DESC LIMIT 5",
                                (model,))
        seconds = [row["seconds"] for row in rows]
        return statistics.median(seconds) if seconds else None

    def log_call(self, *, message_id: str | None = None, model: str | None = None,
                 destination: str | None = None, outcome: str | None = None, prompt_tokens: int | None = None,
                 completion_tokens: int | None = None, seconds: float | None = None, call: str | None = None) -> None:
        """One model call, without its text: there is no argument or column that could hold it. `call` is what
        start_call() gave for it, if its start was written down."""
        if call is not None:
            self._db.execute("UPDATE calls SET outcome = ?, prompt_tokens = ?, completion_tokens = ?, seconds = ?"
                             " WHERE at = ? AND message_id IS ? AND outcome IS NULL",
                             (outcome, prompt_tokens, completion_tokens, seconds, call, message_id))
            return
        self._db.execute("INSERT INTO calls VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (self._now(), message_id, model, destination, outcome, prompt_tokens,
                          completion_tokens, seconds))

    def start_call(self, *, message_id: str | None = None, model: str | None = None,
                   destination: str | None = None) -> str:
        """Written down before the first byte goes, so that it counts as sent even if the app is killed right after.
        Gives what log_call() takes as `call` to complete it."""
        at = self._now()                # each is another one, and VACUUM, which can renumber rows, keeps it
        self._db.execute("INSERT INTO calls (at, message_id, model, destination) VALUES (?, ?, ?, ?)",
                         (at, message_id, model, destination))
        return at

    def sent_out(self, message_id: str) -> int:
        """How many requests for this answer left the PC, also those that failed or were stopped after their first byte.
        One without an end, or that does not say where it went, counts too."""
        return self._db.execute("SELECT COUNT(*) FROM calls WHERE message_id = ? AND destination IS NOT ?"
                                " AND COALESCE(outcome, '') NOT IN (?, ?)",
                                (message_id, THIS_PC, *STAYED)).fetchone()[0]

    # What the app remembers about itself

    def get_setting(self, name: str) -> str | None:
        row = self._db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
        return row["value"] if row else None

    def set_setting(self, name: str, value: str) -> None:
        self._db.execute("INSERT OR REPLACE INTO settings (name, value) VALUES (?, ?)", (name, value))

    # Signed-in browsers

    def add_device(self, name: str, kind: str = DESKTOP) -> tuple[str, str]:
        """The new browser's cookie token and page key. Only their hashes are kept."""
        token, page_key = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        self._db.execute("INSERT INTO devices (id, name, kind, token_hash, page_hash, created_at)"
                         " VALUES (?, ?, ?, ?, ?, ?)",
                         (uuid.uuid4().hex, name, kind, _hash(token), _hash(page_key), self._now()))
        return token, page_key

    def new_page_key(self, device_id: str) -> str:
        """Replaces the device's page key: the old one stops working."""
        page_key = secrets.token_urlsafe(32)
        self._db.execute("UPDATE devices SET page_hash = ? WHERE id = ?", (_hash(page_key), device_id))
        return page_key

    def is_page_key(self, device_id: str, page_key: str) -> bool:
        row = self._db.execute("SELECT page_hash FROM devices WHERE id = ?", (device_id,)).fetchone()
        return row is not None and hmac.compare_digest(row["page_hash"], _hash(page_key))

    def device_for(self, token: str, kind: str = DESKTOP) -> dict | None:
        """The device with this token, if it is of this kind: a token works at one door only."""
        hashed = _hash(token)
        now = self._now()
        before = (datetime.fromisoformat(now) - timedelta(seconds=SEEN_S)).isoformat(timespec="microseconds")
        with suppress(sqlite3.OperationalError):    # a full disk must not lock Van out, who may want to turn access off
            self._db.execute("UPDATE devices SET last_seen = ? WHERE token_hash = ? AND kind = ?"
                             " AND (last_seen IS NULL OR last_seen < ?)", (now, hashed, kind, before))
        row = self._db.execute("SELECT id, name, kind, created_at, last_seen FROM devices"
                               " WHERE token_hash = ? AND kind = ?", (hashed, kind)).fetchone()
        return dict(row) if row else None

    def list_devices(self) -> list[dict]:
        rows = self._db.execute("SELECT id, name, kind, created_at, last_seen FROM devices ORDER BY rowid")
        return [dict(row) for row in rows]

    def remove_device(self, device_id: str) -> None:
        self._db.execute("DELETE FROM devices WHERE id = ?", (device_id,))

    # Inside

    def _keep_copy(self, copy: Path) -> None:
        """The whole file as it is now, for going back to the app of before. A copy that was cut short does not
        get the name."""
        def step(status: int, left: int, pages: int) -> None:
            if status in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):      # or backup() would wait for ever
                raise sqlite3.OperationalError("another program is using the file")

        part = copy.with_name(copy.name + ".part")
        part.unlink(missing_ok=True)
        try:
            target = sqlite3.connect(part)
            try:
                self._db.backup(target, progress=step)
            finally:
                target.close()
            part.replace(copy)
        except BaseException:
            with suppress(OSError):
                part.unlink(missing_ok=True)
            raise

    def _clear_deleted(self, what: str) -> None:
        """The write-ahead log still holds the text: rebuild the file, then empty the log."""
        try:
            self._db.execute("VACUUM")
        finally:
            if not self._checkpoint():
                raise StoreError(f"The {what} is deleted, but its text could not yet be cleared from disk"
                                 " because the database is in use. Restart the app to finish.")

    def _set_places(self, project_id: str, places: list[dict]) -> None:
        """Replaces the project's places, in the order given. One of its own ids is kept. What was released stays only
        for a place that is still the same folder."""
        own = {row["id"]: (row["kind"], row["path"]) for row in
               self._db.execute("SELECT id, kind, path FROM places WHERE project_id = ?", (project_id,))}
        other = set(own)            # removed, or another folder by now
        self._db.execute("DELETE FROM places WHERE project_id = ?", (project_id,))
        for position, place in enumerate(places):
            place_id = place.get("id")
            if place_id in own:
                if own.pop(place_id) == (place["kind"], place["path"]):     # given twice, it is kept once
                    other.remove(place_id)
            else:
                place_id = uuid.uuid4().hex
            self._db.execute("INSERT INTO places (id, project_id, kind, name, path, data_files, position)"
                             " VALUES (?, ?, ?, ?, ?, ?, ?)",
                             (place_id, project_id, place["kind"], place["name"], place["path"],
                              bool(place["data_files"]), position))
        self._db.executemany("DELETE FROM released WHERE project_id = ? AND place_id = ?",
                             [(project_id, place_id) for place_id in other])

    def _save_notes(self, project_id: str, page: dict, lines: list[dict], at: str) -> dict:
        """The next version after `page`, or `page` itself when nothing is different."""
        lines = arranged(lines)
        if lines == page["lines"]:
            return page
        number = page["number"] + 1
        self._db.execute("INSERT INTO note_pages (project_id, number, at, lines) VALUES (?, ?, ?, ?)",
                         (project_id, number, at, json.dumps(lines)))
        self.revision += 1
        return {"number": number, "at": at, "lines": lines}

    def _forget_in_notes(self, chat_id: str) -> None:
        """In every version, and in every project: the chat may have been moved since."""
        rows = self._db.execute("SELECT rowid, lines FROM note_pages WHERE instr(lines, ?)", (chat_id,)).fetchall()
        for row in rows:
            lines = [{**line, "quote": "", "chat_id": None, "message_id": None}
                     if line["chat_id"] == chat_id else line for line in json.loads(row["lines"])]
            self._db.execute("UPDATE note_pages SET lines = ? WHERE rowid = ?", (json.dumps(lines), row["rowid"]))

    def _used(self, chat_id: str, at: str) -> None:
        """A chat's activity is its project's too."""
        self._db.execute("UPDATE projects SET updated_at = ? WHERE id ="
                         " (SELECT project_id FROM chats WHERE id = ?)", (at, chat_id))

    def _check_project(self, project_id: str) -> None:
        if not self._db.execute("SELECT 1 FROM projects WHERE id = ?", (project_id,)).fetchone():
            raise ValueError("there is no such project")

    def _is_public(self, project_id: str | None) -> bool:
        row = self._db.execute("SELECT privacy FROM projects WHERE id = ?", (project_id,)).fetchone()
        return row is not None and _privacy(row["privacy"]) == "public"

    def _check_public(self, project_id: str | None) -> None:
        if not self._is_public(project_id):
            raise ValueError("only a chat in a public project can be public")

    def _checkpoint(self) -> bool:
        """Copy the write-ahead log into the file and empty it. False if another connection is in the way."""
        return not self._db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0]

    def _recover(self) -> None:
        """A reply still running when the file was last closed will never finish: keep what it said. Nor will a
        draft."""
        marks = ", ".join("?" * len(RUNNING))
        rows = self._db.execute(f"SELECT id FROM messages WHERE state IN ({marks})", RUNNING).fetchall()
        for row in rows:
            self.finish(row["id"], "interrupted", mark="local")     # nobody knows any more what it was made from
        self._db.execute("UPDATE drafts SET state = 'failed', problem = ? WHERE state = 'running'",
                         (DRAFT_CUT_SHORT,))

    @contextmanager
    def _transaction(self):
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._db.execute("COMMIT")
        except BaseException:
            if self._db.in_transaction:     # SQLite may have rolled back already; keep the first error
                self._db.execute("ROLLBACK")
            raise

    def _now(self) -> str:
        """UTC, and always later than the last one: Windows clocks tick too slowly to order by."""
        self._last_stamp = max(datetime.now(timezone.utc), self._last_stamp + timedelta(microseconds=1))
        return self._last_stamp.isoformat(timespec="microseconds")

    def _find(self, message_id: str) -> dict | None:
        row = self._db.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone()
        return self._message(row) if row else None

    def _message(self, row: sqlite3.Row) -> dict:
        message = {**dict(row), "thinking": bool(row["thinking"]), "settings": json.loads(row["settings"]),
                   **{column: json.loads(row[column]) for column in JSON_COLUMNS},
                   "mark": _mark(row["mark"])}
        if row["state"] in RUNNING:         # so a page that opens mid-reply shows the text so far
            events = self.events_after(row["id"], 0)
            for column, kind in (("content", "text"), ("reasoning", "reasoning")):
                message[column] = "".join(e["data"]["text"] for e in events if e["kind"] == kind)
        return message

    def _newest_leaf(self, chat_id: str, message_id: str | None) -> str | None:
        """The newest message under this one, or itself. The same rule as newestLeaf in the page's tree.ts."""
        below, newest = {message_id}, message_id
        for row in self._db.execute("SELECT id, parent_id FROM messages WHERE chat_id = ? AND parent_id IS NOT NULL"
                                    " ORDER BY rowid", (chat_id,)):    # a parent always comes before what is under it
            if row["parent_id"] in below:
                below.add(row["id"])
                newest = row["id"]
        return newest

    def _check_in_chat(self, chat_id: str, message_id: str) -> None:
        if not self._db.execute("SELECT 1 FROM messages WHERE id = ? AND chat_id = ?",
                                (message_id, chat_id)).fetchone():
            raise ValueError("that message is not part of this chat")

    def _check_new_reply(self, reply: dict, request_id: str) -> None:
        if unknown := set(reply) - REPLY_COLUMNS:
            raise ValueError(f"a reply cannot set {sorted(unknown)}")
        if self._db.execute("SELECT 1 FROM messages WHERE request_id = ?", (request_id,)).fetchone():
            raise ValueError("this request was already saved")

    def _insert_reply(self, chat_id: str, parent_id: str, reply: dict, request_id: str) -> str:
        columns = {**reply, "mark": _mark(reply.get("mark")), "thinking": bool(reply.get("thinking")),
                   "settings": json.dumps(reply.get("settings") or {})}
        return self._insert_message(chat_id, parent_id, "assistant", state="waiting", request_id=request_id,
                                    **columns)

    def _insert_message(self, chat_id: str, parent_id: str | None, role: str, **columns) -> str:
        """Insert, make it the chat's shown leaf and count it as activity."""
        message_id, now = uuid.uuid4().hex, self._now()
        row = {"id": message_id, "chat_id": chat_id, "parent_id": parent_id, "role": role,
               "mark": "local", "created_at": now, **columns}
        marks = ", ".join("?" * len(row))
        self._db.execute(f"INSERT INTO messages ({', '.join(row)}) VALUES ({marks})", tuple(row.values()))
        self._db.execute("UPDATE chats SET active_leaf = ?, updated_at = ? WHERE id = ?",
                         (message_id, now, chat_id))
        self._used(chat_id, now)
        self.revision += 1
        return message_id


def _note_page(row: sqlite3.Row) -> dict:
    """A line from before "said" was kept has None there, and one from before marks is local."""
    return {**dict(row), "lines": [{"said": None, **line, "mark": _mark(line.get("mark"))}
                                   for line in json.loads(row["lines"])]}


def _privacy(value: object) -> str:
    """Whatever is not plainly public is private."""
    return "public" if value == "public" else "private"


def _mark(value: object) -> str:
    """Whether a text may leave the PC. Whatever is not plainly marked for that stays local."""
    return "cloud" if value == "cloud" else "local"


def _delete_when_old(copy: Path) -> None:
    """Chats that were deleted since are still in the copy, so it must not stay for ever."""
    with suppress(OSError):         # it is gone already, or in use: then the next start tries again
        if time.time() - copy.stat().st_mtime > COPY_DAYS * 24 * 3600:
            copy.unlink()


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
