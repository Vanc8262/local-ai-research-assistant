"""The chat database: the message tree, streamed text, recovery, deletion and device tokens."""
import os
import sqlite3
import stat
import time
from datetime import datetime, timedelta

import pytest

from assistant.chat import store as chat_store
from assistant.chat.store import Store, StoreError

# What version 1 of the app made, before phone and laptop.
VERSION_1 = """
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
INSERT INTO chats VALUES ('c1', 'Old chat', NULL, 'private', NULL, 'm2', '2026-12-30', '2026-12-30');
INSERT INTO messages (id, chat_id, parent_id, role, content, state, created_at)
    VALUES ('m1', 'c1', NULL, 'user', 'hi', 'done', '2026-12-30'),
           ('m2', 'c1', 'm1', 'assistant', 'hello', 'done', '2026-12-30');
INSERT INTO loads VALUES ('gemma-4-e4b', 14.0, '2026-12-30');
PRAGMA user_version = 1;
"""


# What version 2 added, before projects.
VERSION_2 = VERSION_1 + """
ALTER TABLE devices ADD COLUMN kind TEXT NOT NULL DEFAULT 'desktop' CHECK (kind IN ('desktop', 'remote'));
CREATE TABLE settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
INSERT INTO settings VALUES ('remote', 'on');
PRAGMA user_version = 2;
"""


# What version 3 added, before notes.
VERSION_3 = VERSION_2 + """
CREATE TABLE projects (id TEXT PRIMARY KEY, name TEXT NOT NULL, topic TEXT NOT NULL,
    instructions TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE places (id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('folder', 'repo')), name TEXT NOT NULL, path TEXT NOT NULL,
    data_files INTEGER NOT NULL CHECK (data_files IN (0, 1)), position INTEGER NOT NULL);
ALTER TABLE messages ADD COLUMN sources TEXT NOT NULL DEFAULT '[]';
ALTER TABLE messages ADD COLUMN searched TEXT NOT NULL DEFAULT '{}';
INSERT INTO projects VALUES ('p1', 'Thesis', 'birds', 'Be brief.', '2026-12-31', '2026-12-31');
INSERT INTO places VALUES ('l1', 'p1', 'folder', 'notes', '/somewhere/notes', 0, 0);
UPDATE chats SET project_id = 'p1';
UPDATE messages SET sources = '[{"n": 1}]', searched = '{"files": 2}' WHERE id = 'm2';
PRAGMA user_version = 3;
"""


# What version 4 added, before anything could leave the PC.
VERSION_4 = VERSION_3 + """
CREATE TABLE note_pages (project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    number INTEGER NOT NULL, at TEXT NOT NULL, lines TEXT NOT NULL, PRIMARY KEY (project_id, number));
CREATE TABLE drafts (chat_id TEXT PRIMARY KEY REFERENCES chats(id) ON DELETE CASCADE,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE, leaf_id TEXT NOT NULL,
    model TEXT NOT NULL, state TEXT NOT NULL CHECK (state IN ('running', 'ready', 'failed')),
    done INTEGER NOT NULL DEFAULT 0, parts INTEGER NOT NULL DEFAULT 0, lines TEXT NOT NULL DEFAULT '[]',
    silent TEXT NOT NULL DEFAULT '[]', dropped INTEGER NOT NULL DEFAULT 0, problem TEXT, at TEXT NOT NULL);
INSERT INTO note_pages VALUES
    ('p1', 1, '2027-01-01', '[{"id": "n1", "heading": "decisions", "text": "Use SQLite", "by": "you",
        "at": "2027-01-01", "chat_id": null, "message_id": null, "quote": ""}]'),
    ('p1', 2, '2027-01-01', '[{"id": "n1", "heading": "decisions", "text": "Use SQLite 3", "by": "you",
        "said": null, "at": "2027-01-01", "chat_id": "c1", "message_id": "m2", "quote": "hello"}]');
INSERT INTO drafts (chat_id, project_id, leaf_id, model, state, at)
    VALUES ('c1', 'p1', 'm2', 'gemma-4-e4b', 'ready', '2027-01-01');
INSERT INTO chats VALUES ('c2', 'Odd chat', 'p1', 'public', NULL, NULL, '2026-12-31', '2026-12-31');
PRAGMA user_version = 4;
"""


@pytest.fixture
def path(tmp_path):
    return tmp_path / "data" / "chat.db"


@pytest.fixture
def store(path):
    opened = Store(path)
    yield opened
    opened.close()


def reply_of(**extra):
    return {"model": "gemma-4-e4b", "thinking": False, "settings": {"temperature": 1.0}, **extra}


def turn(store, chat_id, text="hello", parent=None, request_id=None, **extra):
    request_id = request_id or os.urandom(8).hex()
    return store.add_turn(chat_id, parent, text, reply_of(**extra), request_id)


def answered(store, *args, **kwargs):
    """A turn whose answer has ended."""
    user, reply = turn(store, *args, **kwargs)
    return user, store.finish(reply["id"], "done")


def file_bytes(path):
    """Everything SQLite keeps on disk for the database."""
    names = [path.parent / (path.name + suffix) for suffix in ("", "-wal", "-shm")]
    return b"".join(name.read_bytes() for name in names if name.exists())


def test_new_turn_holds_a_done_question_and_a_waiting_reply(store):
    chat = store.create_chat()
    user, reply = turn(store, chat["id"], "hi", request_id="r1", preset="chat", source_label="memory", mark="local")
    assert (user["role"], user["state"], user["content"], user["parent_id"]) == ("user", "done", "hi", None)
    assert (reply["role"], reply["state"], reply["parent_id"]) == ("assistant", "waiting", user["id"])
    assert reply["model"] == "gemma-4-e4b" and reply["thinking"] is False
    assert reply["settings"] == {"temperature": 1.0}
    assert (reply["preset"], reply["source_label"], reply["mark"]) == ("chat", "memory", "local")
    saved = store.get_chat(chat["id"])
    assert saved["messages"] == [user, reply] and saved["active_leaf"] == reply["id"]
    assert saved["privacy"] == "private"
    assert store.by_request("r1") == reply
    assert store.by_request("nothing") is None
    assert store.get_chat("nothing") is None


@pytest.mark.parametrize("bad, error", [
    (reply_of(content="slipped in"), ValueError),       # not a column a caller may set
    (reply_of(model=object()), sqlite3.Error),          # fails at the second insert
    (reply_of(settings={"x": object()}), TypeError),
])
def test_turn_is_saved_whole_or_not_at_all(store, bad, error):
    chat = store.create_chat()
    with pytest.raises(error):
        store.add_turn(chat["id"], None, "hello", bad, "r1")
    saved = store.get_chat(chat["id"])
    assert saved["messages"] == [] and saved["title"] == "New chat" and saved["active_leaf"] is None
    turn(store, chat["id"], request_id="r1")            # the store still works and the id is free


def test_chat_row_is_the_chat_without_its_messages(store):
    chat = store.create_chat()
    store.add_turn(chat["id"], None, "hello", {"model": "m"}, "r1")
    whole = store.get_chat(chat["id"])
    del whole["messages"]
    assert store.chat_row(chat["id"]) == whole and whole["title"] == "hello"
    assert store.chat_row("nothing") is None


def test_a_request_id_is_used_once(store):
    chat = store.create_chat()
    _, reply = turn(store, chat["id"], request_id="r1")
    with pytest.raises(ValueError):
        turn(store, chat["id"], request_id="r1")
    with pytest.raises(ValueError):
        store.add_retry(reply["id"], reply_of(), "r1")
    assert len(store.get_chat(chat["id"])["messages"]) == 2


def test_retry_makes_a_sibling(store):
    chat = store.create_chat()
    user, first = turn(store, chat["id"])
    second = store.add_retry(first["id"], reply_of(model="qwen3.5-9b", thinking=True), "r2")
    assert second["parent_id"] == first["parent_id"] == user["id"]
    assert (second["state"], second["thinking"], second["model"]) == ("waiting", True, "qwen3.5-9b")
    saved = store.get_chat(chat["id"])
    assert [m["id"] for m in saved["messages"]] == [user["id"], first["id"], second["id"]]
    assert saved["active_leaf"] == second["id"]
    assert store.by_request("r2")["id"] == second["id"]


@pytest.mark.parametrize("target", ["user", "missing"])
def test_only_an_answer_can_be_retried(store, target):
    chat = store.create_chat()
    user, _ = turn(store, chat["id"])
    with pytest.raises(ValueError):
        store.add_retry(user["id"] if target == "user" else "missing", reply_of(), "r2")
    assert len(store.get_chat(chat["id"])["messages"]) == 2


def test_editing_makes_a_branch(store):
    chat = store.create_chat()
    user1, reply1 = turn(store, chat["id"], "one")
    user2, reply2 = turn(store, chat["id"], "two", parent=reply1["id"])
    edited, reply3 = turn(store, chat["id"], "two, edited", parent=user2["parent_id"])
    assert [m["id"] for m in store.path_to(reply3["id"])] == [user1["id"], reply1["id"], edited["id"], reply3["id"]]
    assert [m["id"] for m in store.path_to(reply2["id"])] == [user1["id"], reply1["id"], user2["id"], reply2["id"]]
    assert store.get_chat(chat["id"])["active_leaf"] == reply3["id"]
    store.set_leaf(chat["id"], reply2["id"])
    assert store.get_chat(chat["id"])["active_leaf"] == reply2["id"]


def test_the_shown_leaf_is_never_a_message_that_was_continued(path, store):
    chat = store.create_chat()["id"]
    user, first = turn(store, chat, "one")
    _, old = turn(store, chat, "two", parent=first["id"])
    _, newest = turn(store, chat, "two, edited", parent=first["id"])
    other = store.add_retry(first["id"], reply_of(), "r-other")
    for asked, shown in ((first, newest), (user, other), (old, old), (other, other)):
        store.set_leaf(chat, asked["id"])
        assert store.chat_row(chat)["active_leaf"] == store.get_chat(chat)["active_leaf"] == shown["id"]
    store.close()
    with sqlite3.connect(path) as db:           # as an earlier version could leave it
        db.execute("UPDATE chats SET active_leaf = ?", (first["id"],))
    db.close()
    again = Store(path)
    assert again.get_chat(chat)["active_leaf"] == newest["id"]
    again.close()


def test_parent_must_be_in_the_same_chat(store):
    chat, other = store.create_chat(), store.create_chat()
    _, theirs = turn(store, other["id"])
    for parent in (theirs["id"], "missing"):
        with pytest.raises(ValueError):
            turn(store, chat["id"], parent=parent)
        with pytest.raises(ValueError):
            store.set_leaf(chat["id"], parent)
    with pytest.raises(ValueError):
        turn(store, "missing")
    assert store.get_chat(chat["id"])["messages"] == []
    with pytest.raises(ValueError):
        store.path_to("missing")


def test_a_title_is_the_start_of_the_first_question_up_to_a_word(store):
    chat = store.create_chat()
    assert chat["title"] == "New chat"
    _, reply = turn(store, chat["id"], "  first line\n\nsecond\tline " + "x" * 80)
    title = store.get_chat(chat["id"])["title"]
    assert title == "first line second line…"
    turn(store, chat["id"], "later", parent=reply["id"])
    turn(store, chat["id"], "edited first message")
    assert store.get_chat(chat["id"])["title"] == title
    for text, title in (("When do I plant the beans if the last frost comes late in the spring?",
                         "When do I plant the beans if the last frost comes late in…"),
                        ("y" * 60, "y" * 60), ("y" * 61, "y" * 59 + "…")):
        other = store.create_chat()["id"]
        turn(store, other, text)
        assert store.get_chat(other)["title"] == title
    renamed = store.create_chat()
    store.rename_chat(renamed["id"], "My name")
    turn(store, renamed["id"])
    assert store.get_chat(renamed["id"])["title"] == "My name"


def test_chats_are_listed_by_latest_activity(store):
    older, newer = store.create_chat(), store.create_chat()
    assert [c["id"] for c in store.list_chats()] == [newer["id"], older["id"]]
    _, reply = turn(store, older["id"])
    rows = store.list_chats()
    assert [c["id"] for c in rows] == [older["id"], newer["id"]]
    assert set(rows[0]) == {"id", "title", "project_id", "created_at", "updated_at", "running", "privacy"}
    assert [c["running"] for c in rows] == [True, False]
    store.finish(reply["id"], "done")
    assert [c["running"] for c in store.list_chats()] == [False, False]


def test_events_resume_after_a_number(store):
    chat = store.create_chat()
    _, reply = turn(store, chat["id"])
    assert store.add_event(reply["id"], "state", {"state": "loading", "model": "gemma-4-e4b"}) == 1
    assert store.get_chat(chat["id"])["messages"][1]["state"] == "loading"
    assert store.add_event(reply["id"], "reasoning", {"text": "hm"}) == 2
    assert store.add_event(reply["id"], "text", {"text": "Hel"}) == 3
    assert store.add_event(reply["id"], "text", {"text": "lo"}) == 4
    assert store.events_after(reply["id"], 2) == [
        {"seq": 3, "kind": "text", "data": {"text": "Hel"}}, {"seq": 4, "kind": "text", "data": {"text": "lo"}}]
    assert [e["seq"] for e in store.events_after(reply["id"], 0)] == [1, 2, 3, 4]
    running = store.get_chat(chat["id"])["messages"][1]       # a page that opens mid-reply
    assert (running["content"], running["reasoning"]) == ("Hello", "hm")
    assert store.path_to(reply["id"])[-1] == running


def test_finish_joins_text_and_drops_events(store):
    chat = store.create_chat()
    _, reply = turn(store, chat["id"])
    for kind, text in (("reasoning", "th"), ("text", "Hel"), ("reasoning", "ink"), ("text", "lo")):
        store.add_event(reply["id"], kind, {"text": text})
    done = store.finish(reply["id"], "done", prompt_tokens=12, completion_tokens=3, load_s=1.5, read_s=0.2,
                        total_s=2.0, finish_reason="stop", source_label="memory")
    assert (done["state"], done["content"], done["reasoning"]) == ("done", "Hello", "think")
    assert (done["prompt_tokens"], done["completion_tokens"], done["load_s"], done["read_s"], done["total_s"],
            done["finish_reason"], done["source_label"]) == (12, 3, 1.5, 0.2, 2.0, "stop", "memory")
    assert store.events_after(reply["id"], 0) == []
    assert store.finish(reply["id"], "error", error="late") == done     # finished messages never change
    with pytest.raises(ValueError):
        store.add_event(reply["id"], "text", {"text": "late"})
    assert store.get_chat(chat["id"])["messages"][1] == done


def test_finish_and_events_refuse_what_they_cannot_keep(store):
    chat = store.create_chat()
    _, reply = turn(store, chat["id"])
    for state, fields in (("writing", {}), ("done", {"content": "x"}), ("done", {"state": "error"})):
        with pytest.raises((ValueError, TypeError)):
            store.finish(reply["id"], state, **fields)
    with pytest.raises(ValueError):                 # only finish() ends a message, so its text is joined
        store.add_event(reply["id"], "state", {"state": "done"})
    with pytest.raises(ValueError):
        store.finish("missing", "done")
    assert store.get_chat(chat["id"])["messages"][1]["state"] == "waiting"
    assert store.events_after(reply["id"], 0) == []


def test_restart_marks_running_replies_interrupted(path):
    first = Store(path)
    chat = first.create_chat()
    _, finished = turn(first, chat["id"])
    first.finish(finished["id"], "stopped")
    _, running = turn(first, chat["id"], parent=finished["id"])
    first.add_event(running["id"], "state", {"state": "writing"})
    first.add_event(running["id"], "text", {"text": "half an ans"})
    first.close()

    second = Store(path)
    messages = {m["id"]: m for m in second.get_chat(chat["id"])["messages"]}
    assert messages[running["id"]]["state"] == "interrupted"
    assert messages[running["id"]]["content"] == "half an ans"
    assert messages[finished["id"]]["state"] == "stopped"
    assert second.events_after(running["id"], 0) == []
    second.close()


@pytest.mark.parametrize("value", [None, "x"])
def test_missing_mark_reads_as_local(store, path, value):
    chat = store.create_chat()
    _, reply = turn(store, chat["id"])
    other = sqlite3.connect(path)
    with other:
        other.execute("UPDATE messages SET mark = ?", (value,))
        other.execute("UPDATE chats SET privacy = ?", (value,))
    other.close()
    saved = store.get_chat(chat["id"])
    assert saved["privacy"] == "private"
    assert [m["mark"] for m in saved["messages"]] == ["local", "local"]
    assert [m["mark"] for m in store.path_to(reply["id"])] == ["local", "local"]


def test_delete_removes_the_text_from_the_file(path):
    marker = "zebrafinch-marker"
    store = Store(path)
    kept, gone = store.create_chat(), store.create_chat()
    turn(store, kept["id"], "kept-question")
    _, reply = turn(store, gone["id"], marker + " question " + marker * 500)
    store.add_event(reply["id"], "text", {"text": marker + " answer"})
    store.finish(reply["id"], "done")
    _, running = turn(store, gone["id"], "again", parent=reply["id"])
    store.add_event(running["id"], "reasoning", {"text": marker + " thought"})
    store.rename_chat(gone["id"], marker + " title")
    assert marker.encode() in file_bytes(path)

    store.delete_chat(gone["id"])
    assert marker.encode() not in file_bytes(path)
    assert store.get_chat(gone["id"]) is None
    assert store.events_after(running["id"], 0) == []
    assert [c["id"] for c in store.list_chats()] == [kept["id"]]
    store.close()
    assert marker.encode() not in file_bytes(path)
    assert b"kept-question" in file_bytes(path)


def test_delete_says_when_the_text_could_not_be_cleared(store, path):
    chat = store.create_chat()
    turn(store, chat["id"])
    store._db.execute("PRAGMA busy_timeout = 0")
    reader = sqlite3.connect(path, isolation_level=None)       # holds an old view of the file
    reader.execute("BEGIN")
    reader.execute("SELECT * FROM messages").fetchall()
    with pytest.raises(StoreError):
        store.delete_chat(chat["id"])
    reader.close()


class NoVacuum:
    """The store's connection, on a disk too full to rebuild the file."""

    def __init__(self, db):
        self.db = db

    def execute(self, sql, *args):
        if sql == "VACUUM":
            raise sqlite3.OperationalError("database or disk is full")
        return self.db.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self.db, name)


@pytest.mark.parametrize("log_is_busy", [False, True])
def test_a_failed_vacuum_keeps_its_own_error(store, path, log_is_busy):
    chat = store.create_chat()
    turn(store, chat["id"])
    store._db.execute("PRAGMA busy_timeout = 0")
    reader = sqlite3.connect(path, isolation_level=None)
    if log_is_busy:                        # the checkpoint fails too, and says so on top
        reader.execute("BEGIN")
        reader.execute("SELECT * FROM messages").fetchall()
    store._db = NoVacuum(store._db)
    with pytest.raises(StoreError if log_is_busy else sqlite3.OperationalError) as failure:
        store.delete_chat(chat["id"])
    reader.close()
    error = failure.value.__context__ if log_is_busy else failure.value
    assert str(error) == "database or disk is full"


def test_opening_empties_the_log_left_behind(path):
    first = Store(path)
    turn(first, first.create_chat()["id"])
    log = path.parent / (path.name + "-wal")
    assert log.stat().st_size > 0
    second = Store(path)                    # the first never closed, as after a crash
    assert log.stat().st_size == 0
    second.close()
    first.close()


def test_a_failed_write_keeps_its_own_error(store):
    with pytest.raises(KeyError):
        with store._transaction():
            store._db.execute("ROLLBACK")   # as SQLite itself does on some errors, such as a full disk
            raise KeyError("the real error")


@pytest.mark.parametrize("mark, kept", [("cloud", "cloud"), ("local", "local"), ("Cloud", "local"), ("x", "local"),
                                        (None, "local"), (True, "local")])
def test_a_mark_is_kept_and_an_odd_one_is_local(store, path, mark, kept):
    chat = store.create_chat()["id"]
    question, reply = store.add_turn(chat, None, "hi", reply_of(mark=mark), "r1")
    assert (question["mark"], reply["mark"]) == ("local", kept)     # each is marked by itself
    question, reply = store.add_turn(chat, None, "hi", reply_of(), "r2", question_mark=mark)
    assert (question["mark"], reply["mark"]) == (kept, "local")
    assert store.add_retry(reply["id"], reply_of(mark=mark), "r3")["mark"] == kept
    assert {row[0] for row in rows_of(path, "messages", "mark")} == {"local", kept}


def test_last_used_is_the_newest_answer_of_each_model(store):
    assert store.last_used() == {}
    chat = store.create_chat()
    turn(store, chat["id"])
    _, second = turn(store, chat["id"])
    other = store.add_retry(second["id"], reply_of(model="qwen3.5-9b"), "r3")
    assert store.last_used() == {"gemma-4-e4b": second["created_at"], "qwen3.5-9b": other["created_at"]}


def test_load_estimate_is_the_median_of_the_last_five(store):
    assert store.load_estimate("a") is None
    for seconds in (100, 1, 2, 30, 4, 5):
        store.add_load("a", seconds)
    store.add_load("b", 7)
    assert store.load_estimate("a") == 4
    assert store.load_estimate("b") == 7


def test_calls_table_has_no_text_column(store, path):
    store.log_call(message_id="m", model="a", destination="local", outcome="ok", prompt_tokens=1,
                   completion_tokens=2, seconds=0.5)
    for extra in ({"text": "secret"}, {"prompt": "secret"}, {"at": "now"}):
        with pytest.raises(TypeError):
            store.log_call(model="a", **extra)
    other = sqlite3.connect(path)
    columns = [row[1] for row in other.execute("PRAGMA table_info(calls)")]
    rows = other.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
    other.close()
    assert columns == ["at", "message_id", "model", "destination", "outcome", "prompt_tokens",
                       "completion_tokens", "seconds"]
    assert rows == 1


def test_device_token_is_stored_hashed(store, path):
    token, page_key = store.add_device("laptop")
    assert len(token) >= 43 and len(page_key) >= 43 and len({token, page_key, *store.add_device("phone")}) == 4
    assert token.encode() not in file_bytes(path) and page_key.encode() not in file_bytes(path)
    device = store.device_for(token)
    assert device["name"] == "laptop" and device["last_seen"]
    assert store.device_for("wrong") is None
    listed = store.list_devices()
    assert [d["name"] for d in listed] == ["laptop", "phone"]
    assert all(set(d) == {"id", "name", "kind", "created_at", "last_seen"} for d in listed + [device])
    store.remove_device(device["id"])
    assert store.device_for(token) is None
    assert not store.is_page_key(device["id"], page_key)
    assert [d["name"] for d in store.list_devices()] == ["phone"]


def test_last_seen_is_written_at_most_once_a_minute(store):
    token, _ = store.add_device("laptop")
    first = store.device_for(token)["last_seen"]
    assert store.device_for(token)["last_seen"] == first
    older = (datetime.fromisoformat(first) - timedelta(seconds=61)).isoformat(timespec="microseconds")
    store._db.execute("UPDATE devices SET last_seen = ?", (older,))
    assert store.device_for(token)["last_seen"] > first
    assert store.list_devices()[0]["last_seen"] > first


def test_the_revision_changes_with_what_a_page_shows_and_nothing_else(store, monkeypatch):
    seen = store.revision

    def changed():
        nonlocal seen
        before, seen = seen, store.revision
        return seen != before
    chat = store.create_chat()["id"]
    assert changed()
    _, reply = turn(store, chat)
    assert changed()
    store.add_event(reply["id"], "state", {"state": "writing"})
    assert changed()
    store.add_event(reply["id"], "text", {"text": "some"})
    store.log_call(model="a")
    store.add_load("a", 1.0)
    token, _ = store.add_device("laptop")
    store.device_for(token)
    store.get_chat(chat), store.list_chats()
    assert not changed()
    store.finish(reply["id"], "done")
    assert changed()
    store.finish(reply["id"], "stopped")        # it had ended already
    assert not changed()
    store.add_retry(reply["id"], reply_of(), "again")
    assert changed()
    store.rename_chat(chat, "Other")
    assert changed()
    store.set_leaf(chat, reply["id"])
    assert changed()
    monkeypatch.setattr(store, "_checkpoint", lambda: False)
    with pytest.raises(StoreError):
        store.delete_chat(chat)                 # gone, though not yet from the disk
    assert changed()


def test_the_revision_is_another_one_after_a_restart(path):
    first = Store(path)
    first.create_chat()
    first.close()
    time.sleep(0.01)
    second = Store(path)
    assert second.revision != first.revision
    second.close()


def test_a_page_key_belongs_to_one_device_and_is_replaced(store):
    (laptop, first), (phone, other) = store.add_device("laptop"), store.add_device("phone")
    laptop, phone = store.device_for(laptop)["id"], store.device_for(phone)["id"]
    assert store.is_page_key(laptop, first) and store.is_page_key(phone, other)
    assert not store.is_page_key(laptop, other) and not store.is_page_key(laptop, "")
    second = store.new_page_key(laptop)
    assert store.is_page_key(laptop, second) and not store.is_page_key(laptop, first)
    assert store.is_page_key(phone, other)


def test_newer_database_is_refused(path):
    path.parent.mkdir(parents=True)
    other = sqlite3.connect(path)
    other.execute("PRAGMA user_version = 99")
    other.close()
    before = path.read_bytes()
    with pytest.raises(StoreError):
        Store(path)
    assert path.read_bytes() == before
    assert sorted(p.name for p in path.parent.iterdir()) == ["chat.db"]


@pytest.fixture
def version_1(path):
    """A file of version 1 with a chat and a signed-in browser, whose token is "old token"."""
    path.parent.mkdir(parents=True)
    old = sqlite3.connect(path)
    old.executescript(VERSION_1)
    old.execute("INSERT INTO devices VALUES ('d1', 'Browser on this PC', ?, ?, '2026-12-30', NULL)",
                (chat_store._hash("old token"), chat_store._hash("old key")))
    old.commit()
    old.close()
    return path


def test_a_version_1_file_is_changed_and_keeps_everything(version_1):
    for _ in range(2):          # the second time there is nothing left to change
        store = Store(version_1)
        assert [m["content"] for m in store.get_chat("c1")["messages"]] == ["hi", "hello"]
        assert store.load_estimate("gemma-4-e4b") == 14.0
        device = store.device_for("old token")
        assert (device["id"], device["kind"]) == ("d1", "desktop") and store.is_page_key("d1", "old key")
        assert store._db.execute("PRAGMA user_version").fetchone()[0] == 5
        store.set_setting("remote", "on")
        store.close()


def test_a_changed_file_has_the_tables_of_a_new_one(version_1, tmp_path):
    changed, new = Store(version_1), Store(tmp_path / "new.db")
    tables = [store._db.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall()
              for store in (changed, new)]
    assert [row["name"] for row in tables[0]] == [row["name"] for row in tables[1]]
    for (name,) in tables[0]:
        columns = [[tuple(row) for row in store._db.execute(f"PRAGMA table_info({name})")] for store in (changed, new)]
        assert columns[0] == columns[1], name
    changed.close(), new.close()


@pytest.mark.parametrize("in_the_way", ["settings", "places", "drafts", "released"])     # a table of each later version
def test_a_change_of_version_that_fails_leaves_the_file_as_it_was(version_1, in_the_way):
    other = sqlite3.connect(version_1)
    other.execute(f"CREATE TABLE {in_the_way} (in_the_way TEXT)")
    other.close()
    with pytest.raises(sqlite3.Error):
        Store(version_1)
    other = sqlite3.connect(version_1)
    assert other.execute("PRAGMA user_version").fetchone()[0] == 1
    assert "kind" not in [row[1] for row in other.execute("PRAGMA table_info(devices)")]
    assert other.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 2
    other.close()


def test_a_version_1_app_refuses_the_changed_file(version_1, monkeypatch):
    Store(version_1).close()
    monkeypatch.setattr(chat_store, "VERSION", 1)
    with pytest.raises(StoreError):
        Store(version_1)


def backup_of(path):
    return path.with_name("chat.db.v1-backup")


def test_a_copy_of_version_1_is_kept_beside_the_changed_file(version_1, monkeypatch):
    before = sqlite3.connect(version_1)
    said = list(before.iterdump())
    before.close()
    Store(version_1).close()
    copy = sqlite3.connect(backup_of(version_1))
    assert list(copy.iterdump()) == said and copy.execute("PRAGMA user_version").fetchone()[0] == 1
    copy.close()
    # Going back, as the README says.
    for name in ("chat.db", "chat.db-wal", "chat.db-shm"):
        version_1.with_name(name).unlink(missing_ok=True)
    backup_of(version_1).rename(version_1)
    with monkeypatch.context() as older:
        older.setattr(chat_store, "VERSION", 1)
        older.setattr(chat_store, "TO_VERSION_2", ())
        older.setattr(Store, "_keep_copy", lambda *args: None)
        older.setattr(Store, "_recover", lambda self: None)     # that app has no drafts to look for
        opened = Store(version_1)       # read as that app would: it knows no column of a later version
        assert opened._db.execute("SELECT content FROM messages WHERE id = 'm2'").fetchone()[0] == "hello"
        opened.close()


def test_only_a_version_1_file_is_copied_and_only_once(version_1, tmp_path):
    new = tmp_path / "new" / "chat.db"
    for _ in range(2):
        Store(new).close()
    assert not backup_of(new).exists()
    backup_of(version_1).write_bytes(b"the first copy")
    Store(version_1).close()
    assert backup_of(version_1).read_bytes() == b"the first copy"


@pytest.mark.parametrize("cause", ["no room", "busy"])
def test_without_a_copy_the_file_is_not_changed(version_1, monkeypatch, cause):
    was = version_1.read_bytes()
    if cause == "no room":
        backup_of(version_1).with_name("chat.db.v1-backup.part").mkdir()      # so that it cannot be written
    else:
        connect = sqlite3.connect

        class Busy(sqlite3.Connection):
            def backup(self, target, *, progress, **how):
                progress(sqlite3.SQLITE_BUSY, 1, 1)
        monkeypatch.setattr(chat_store.sqlite3, "connect", lambda path, **how: connect(path, factory=Busy, **how))
    with pytest.raises(StoreError, match="could not be copied.*Nothing was changed"):
        Store(version_1)
    assert version_1.read_bytes() == was and not backup_of(version_1).exists()


def test_a_copy_cut_short_is_made_again(version_1):
    part = version_1.with_name("chat.db.v1-backup.part")
    part.write_bytes(b"half")
    Store(version_1).close()
    assert not part.exists() and backup_of(version_1).read_bytes().startswith(b"SQLite format 3")


def test_the_copy_goes_after_a_week(version_1, monkeypatch):
    """It holds chats that were deleted since."""
    Store(version_1).close()
    copy, day = backup_of(version_1), 24 * 3600
    assert abs(copy.stat().st_mtime - time.time()) < 60     # its age counts from the copying
    for days, stays in ((6.9, True), (7.1, False)):
        os.utime(copy, (time.time() - days * day,) * 2)
        Store(version_1).close()
        assert copy.exists() is stays
    copy.write_bytes(b"x")
    os.utime(copy, (0, 0))

    def held(self, missing_ok=False):
        raise PermissionError
    monkeypatch.setattr(chat_store.Path, "unlink", held)
    Store(version_1).close()        # another program has it open: the next start tries again


def test_a_device_is_known_when_nothing_can_be_written(store):
    token, _ = store.add_device("Browser")
    store._db.execute("PRAGMA query_only = ON")
    assert store.device_for(token)["name"] == "Browser" and store.device_for("other") is None


def test_a_token_of_one_kind_is_no_device_of_the_other(store):
    desktop, _ = store.add_device("Browser on this PC")
    phone, _ = store.add_device("iPhone", "remote")
    assert store.device_for(desktop)["kind"] == "desktop" and store.device_for(phone, "remote")["kind"] == "remote"
    assert store.device_for(desktop, "remote") is None and store.device_for(phone) is None
    assert [device["kind"] for device in store.list_devices()] == ["desktop", "remote"]
    with pytest.raises(sqlite3.Error):
        store.add_device("tablet", "other")


def test_settings_are_kept(path):
    store = Store(path)
    assert store.get_setting("remote") is None
    store.set_setting("remote", "on")
    store.set_setting("remote", "off")
    store.close()
    again = Store(path)
    assert again.get_setting("remote") == "off"
    again.close()


@pytest.mark.skipif(os.name != "posix", reason="POSIX file modes")
def test_new_data_folder_is_private(store, path):
    assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700


def place(name, kind="folder", **extra):
    return {"kind": kind, "name": name, "path": f"/somewhere/{name}", "data_files": False, **extra}


@pytest.fixture
def version_2(path):
    path.parent.mkdir(parents=True)
    old = sqlite3.connect(path)
    old.executescript(VERSION_2)
    old.close()
    return path


def rows_of(path, table, columns="*"):
    other = sqlite3.connect(path)
    rows = other.execute(f"SELECT {columns} FROM {table} ORDER BY rowid").fetchall()
    other.close()
    return rows


def version_of(path):
    return rows_of(path, "pragma_user_version")[0][0]


def test_version_2_becomes_5_and_keeps_every_chat(version_2):
    old_columns = [row[1] for row in rows_of(version_2, "pragma_table_info('messages')")]
    chats, messages = rows_of(version_2, "chats"), rows_of(version_2, "messages")
    store = Store(version_2)
    saved = store.get_chat("c1")["messages"]
    assert [(m["content"], m["sources"], m["searched"]) for m in saved] == [("hi", [], {}), ("hello", [], {})]
    assert store.get_setting("remote") == "on" and store.list_projects() == []
    store.close()
    assert version_of(version_2) == 5
    assert rows_of(version_2, "chats") == chats
    assert rows_of(version_2, "messages", ", ".join(old_columns)) == messages
    copy = version_2.with_name("chat.db.v2-backup")
    assert version_of(copy) == 2 and rows_of(copy, "chats") == chats and rows_of(copy, "messages") == messages
    assert not backup_of(version_2).exists()


def test_version_1_goes_to_5_in_one_start(version_1):
    Store(version_1).close()
    assert version_of(version_1) == 5 and version_of(backup_of(version_1)) == 1
    assert not version_1.with_name("chat.db.v2-backup").exists()


def test_a_failed_copy_changes_nothing(version_2):
    was = version_2.read_bytes()
    version_2.with_name("chat.db.v2-backup.part").mkdir()       # so that it cannot be written
    with pytest.raises(StoreError, match="could not be copied.*Nothing was changed"):
        Store(version_2)
    assert version_2.read_bytes() == was and not version_2.with_name("chat.db.v2-backup").exists()


def test_each_copy_goes_after_a_week(version_2):
    first = backup_of(version_2)                    # left by the change to version 2
    first.write_bytes(b"x")
    Store(version_2).close()
    second = version_2.with_name("chat.db.v2-backup")
    assert first.exists() and second.exists()
    for copy in (first, second):
        os.utime(copy, (time.time() - 7.1 * 24 * 3600,) * 2)
    Store(version_2).close()
    assert not first.exists() and not second.exists()


def test_deleting_a_project_keeps_its_chats(path):
    marker = "zebrafinch-marker"
    store = Store(path)
    project = store.create_project(marker, marker, marker * 500, [place(marker)])["id"]
    other = store.create_project("Other", "", "", [place("other")])["id"]
    chat = store.create_chat(project)["id"]
    turn(store, chat, "kept-question")
    assert marker.encode() in file_bytes(path)
    before = store.revision

    store.delete_project(project)
    assert store.revision != before
    assert store.project(project) is None and [p["id"] for p in store.list_projects()] == [other]
    saved = store.get_chat(chat)
    assert saved["project_id"] is None and saved["messages"][0]["content"] == "kept-question"
    assert len(store.project(other)["places"]) == 1
    assert store._db.execute("SELECT COUNT(*) FROM places").fetchone()[0] == 1
    assert marker.encode() not in file_bytes(path)
    store.close()


def test_delete_project_says_when_the_text_could_not_be_cleared(store, path):
    project = store.create_project("P", "", "", [])["id"]
    store._db.execute("PRAGMA busy_timeout = 0")
    reader = sqlite3.connect(path, isolation_level=None)
    reader.execute("BEGIN")
    reader.execute("SELECT * FROM projects").fetchall()
    with pytest.raises(StoreError, match="The project is deleted"):
        store.delete_project(project)
    reader.close()


def test_places_keep_their_ids_and_order(store):
    made = store.create_project("Thesis", "birds", "Be brief.", [
        place("notes"), place("code", "repo", data_files=True)])
    assert (made["name"], made["topic"], made["instructions"]) == ("Thesis", "birds", "Be brief.")
    assert made == store.project(made["id"])
    notes, code = made["places"]
    assert [(p["name"], p["kind"], p["path"], p["data_files"]) for p in made["places"]] == [
        ("notes", "folder", "/somewhere/notes", False), ("code", "repo", "/somewhere/code", True)]

    other = store.create_project("Other", "", "", [place("theirs")])["places"][0]
    changed = store.change_project(made["id"], name="Thesis 2", topic="finches", instructions="", places=[
        code, place("tool", "repo"), {**notes, "name": "old notes"}, place("borrowed", id=other["id"])])
    assert (changed["name"], changed["topic"], changed["instructions"]) == ("Thesis 2", "finches", "")
    assert [p["name"] for p in changed["places"]] == ["code", "tool", "old notes", "borrowed"]
    ids = [p["id"] for p in changed["places"]]
    assert (ids[0], ids[2]) == (code["id"], notes["id"])
    assert len({*ids, other["id"]}) == 5        # new places, and another project's id, get an id of their own
    assert changed["created_at"] == made["created_at"] and changed["updated_at"] > made["updated_at"]
    assert store.project(made["id"]) == changed


def test_a_project_is_saved_whole_or_not_at_all(store):
    with pytest.raises(sqlite3.Error):
        store.create_project("P", "", "", [place("a"), place("b", "website")])
    assert store.list_projects() == []
    made = store.create_project("P", "", "", [place("a")])
    with pytest.raises(sqlite3.Error):
        store.change_project(made["id"], name="Q", topic="", instructions="", places=[place("b", "website")])
    assert store.project(made["id"]) == made
    with pytest.raises(ValueError):
        store.change_project("missing", name="Q", topic="", instructions="", places=[])


def test_projects_are_listed_by_newest_use(store):
    first = store.create_project("First", "one", "", [])["id"]
    second = store.create_project("Second", "two", "", [])["id"]
    assert [p["id"] for p in store.list_projects()] == [second, first]
    chat = store.create_chat(first)["id"]
    assert [p["id"] for p in store.list_projects()] == [first, second]
    store.create_chat(second)
    turn(store, chat)
    listed = store.list_projects()
    assert [p["id"] for p in listed] == [first, second]
    assert set(listed[0]) == {"id", "name", "topic", "created_at", "updated_at", "chats", "privacy"}
    assert [p["chats"] for p in listed] == [1, 1]


def test_a_chat_moves_between_projects(store):
    project = store.create_project("P", "", "", [])["id"]
    chat = store.create_chat()["id"]
    assert store.chat_row(chat)["project_id"] is None
    for target in (project, None):
        before = store.revision
        store.move_chat(chat, target)
        assert store.revision != before
        assert store.chat_row(chat)["project_id"] == target == store.list_chats()[0]["project_id"]


def test_a_chat_cannot_join_a_project_that_does_not_exist(store):
    with pytest.raises(ValueError):
        store.create_chat("missing")
    assert store.list_chats() == []
    chat = store.create_chat()["id"]
    with pytest.raises(ValueError):
        store.move_chat(chat, "missing")
    assert store.chat_row(chat)["project_id"] is None


def test_sources_come_back_as_they_were_saved(path):
    sources = [{"n": 1, "place": "code", "path": "a/b.py", "lines": [3, 9]}]
    searched = {"files": 12, "unread": ["notes"]}
    store = Store(path)
    chat = store.create_chat()["id"]
    _, reply = turn(store, chat)
    assert (reply["sources"], reply["searched"]) == ([], {})
    done = store.finish(reply["id"], "done", sources=sources, searched=searched)
    assert (done["sources"], done["searched"]) == (sources, searched)
    store.close()
    again = Store(path)
    saved = again.get_chat(chat)["messages"][1]
    assert (saved["sources"], saved["searched"]) == (sources, searched)
    again.close()


def test_a_searching_reply_is_interrupted_at_the_next_start(path):
    first = Store(path)
    chat = first.create_chat()["id"]
    _, reply = turn(first, chat)
    first.add_event(reply["id"], "state", {"state": "searching"})
    assert first.list_chats()[0]["running"]
    first.close()
    second = Store(path)
    assert second.get_chat(chat)["messages"][1]["state"] == "interrupted"
    assert not second.list_chats()[0]["running"]
    second.close()


def test_version_3_becomes_5_and_keeps_everything(path):
    path.parent.mkdir(parents=True)
    old = sqlite3.connect(path)
    old.executescript(VERSION_3)
    old.close()
    tables = ("projects", "places", "chats", "messages")
    before = [rows_of(path, table) for table in tables]
    store = Store(path)
    assert store.notes("p1") == {"number": 0, "at": None, "lines": []}
    store.close()
    copy = path.with_name("chat.db.v3-backup")
    assert version_of(path) == 5 and version_of(copy) == 3
    assert [rows_of(copy, table) for table in tables] == before
    before[0] = [(*row, "private") for row in before[0]]        # the column that version 5 added
    assert [rows_of(path, table) for table in tables] == before
    assert not backup_of(path).exists() and not path.with_name("chat.db.v2-backup").exists()


def note(text, chat_id=None, message_id=None, quote=""):
    return {"heading": "decisions", "text": text, "by": "you", "said": chat_id and "model", "chat_id": chat_id,
            "message_id": message_id, "quote": quote}


def add_draft(store, chat_id, project_id, state="ready", lines="[]"):
    store._db.execute("INSERT INTO drafts (chat_id, project_id, leaf_id, model, state, lines, at)"
                      " VALUES (?, ?, 'm', 'gemma-4-e4b', ?, ?, '2027-01-01')", (chat_id, project_id, state, lines))


def drafts(store):
    return [dict(row) for row in store._db.execute("SELECT * FROM drafts ORDER BY rowid")]


def test_deleting_a_chat_takes_its_words_out_of_every_version(path):
    marker = "zebrafinch-marker"
    store = Store(path)
    project, other = (store.create_project(name, "", "", [])["id"] for name in "PQ")
    gone, kept = store.create_chat(project)["id"], store.create_chat(project)["id"]
    store.add_notes(project, [note("one", gone, "m1", marker), note("two", kept, "m2", "kept-quote")])
    page = store.add_notes(project, [note("three")])
    store.move_chat(gone, other)            # its lines stay where they were saved
    store.add_notes(other, [note("four", gone, "m3", marker)])
    add_draft(store, gone, other, lines=f'["{marker}"]')
    assert marker.encode() in file_bytes(path)

    store.delete_chat(gone)
    one, two, three = store.notes(project)["lines"]
    assert one == {**page["lines"][0], "quote": "", "chat_id": None, "message_id": None}
    assert one["said"] == "model"           # which holds no words of the chat
    assert [two, three] == page["lines"][1:]
    assert store.note_version(project, 1)["lines"] == [one, two]
    assert [v["number"] for v in store.note_versions(project)] == [2, 1]
    assert store.notes(other)["lines"][0]["quote"] == "" and drafts(store) == []
    assert marker.encode() not in file_bytes(path)
    store.close()


def test_the_chat_of_a_message(store):
    chat = store.create_chat()["id"]
    for message in store.add_turn(chat, None, "one", {"model": "m"}, "r"):
        assert store.chat_of(message["id"]) == chat
        assert store.role_of(message["id"]) == message["role"]
    assert store.chat_of("missing") is None


def test_the_last_question_of_a_project_and_its_answer(store):
    project = store.create_project("Garden", "", "", [])["id"]
    assert store.last_question(project) is None
    first, second = (store.create_chat(project)["id"] for _ in range(2))
    question, reply = store.add_turn(second, None, "one", {"model": "m"}, "r1")
    store.add_event(reply["id"], "text", {"text": "said"})
    assert store.last_answer(question["id"]) is None        # it is still being written
    store.finish(reply["id"], "done")
    store.finish(store.add_retry(reply["id"], {"model": "m"}, "r2")["id"], "error")
    assert store.last_question(project) == question
    assert store.last_answer(question["id"])["content"] == "said"
    newer = store.add_turn(first, None, "two", {"model": "m"}, "r3")[0]
    assert store.last_question(project) == newer
    store.move_chat(first, None)
    assert store.last_question(project) == question


def test_moving_a_chat_drops_its_draft(store):
    project, other = (store.create_project(name, "", "", [])["id"] for name in "PQ")
    chat, neighbour = store.create_chat(project)["id"], store.create_chat(project)["id"]
    add_draft(store, neighbour, project)
    for target in (other, None):
        store.move_chat(chat, project)
        add_draft(store, chat, project)
        store.move_chat(chat, project)      # it is there already
        assert [d["chat_id"] for d in drafts(store)] == [neighbour, chat]
        store.move_chat(chat, target)
        assert [d["chat_id"] for d in drafts(store)] == [neighbour]


def test_waiting_drafts_are_the_ready_ones_of_a_project(store):
    project, other = (store.create_project(name, "", "", [])["id"] for name in "PQ")
    first, second, running, failed = (store.create_chat(project)["id"] for _ in range(4))
    store.rename_chat(first, "Beds")
    add_draft(store, first, project, lines='[{"id": "a"}, {"id": "b"}]')
    add_draft(store, second, project)
    add_draft(store, running, project, "running")
    add_draft(store, failed, project, "failed")
    add_draft(store, store.create_chat(other)["id"], other)
    assert store.waiting_drafts(project) == [{"chat_id": first, "title": "Beds", "lines": 2},
                                             {"chat_id": second, "title": "New chat", "lines": 0}]


def test_a_running_draft_is_failed_at_the_next_start(path):
    store = Store(path)
    project = store.create_project("P", "", "", [])["id"]
    for state in ("running", "ready"):
        add_draft(store, store.create_chat(project)["id"], project, state)
    store.close()
    store = Store(path)
    assert [(d["state"], d["problem"]) for d in drafts(store)] == [
        ("failed", "The app was closed before the draft was ready."), ("ready", None)]
    store.close()


def test_deleting_a_project_deletes_its_notes(path):
    marker = "zebrafinch-marker"
    store = Store(path)
    project, other = (store.create_project(name, "", "", [])["id"] for name in "PQ")
    chat = store.create_chat(project)["id"]
    store.add_notes(project, [note(marker, chat, "m1", marker)])
    add_draft(store, chat, project)
    page = store.add_notes(other, [note("kept")])
    store.delete_project(project)
    assert store.note_versions(project) == [] and drafts(store) == []
    assert store.notes(other) == page and store.chat_row(chat)["project_id"] is None
    assert marker.encode() not in file_bytes(path)
    store.close()


# What may leave the PC


@pytest.fixture
def public(store):
    """A public project with two folders."""
    made = store.create_project("Site", "", "", [place("code", "repo"), place("notes")])
    return store.set_project_privacy(made["id"], True)


def privacy_of(store, *chats):
    return [store.chat_row(chat)["privacy"] for chat in chats]


def test_version_4_becomes_5_and_everything_in_it_is_private(path):
    path.parent.mkdir(parents=True)
    old = sqlite3.connect(path)
    old.executescript(VERSION_4)
    old.close()
    tables = ("places", "chats", "messages", "note_pages", "drafts")
    before, projects = [rows_of(path, table) for table in tables], rows_of(path, "projects")
    store = Store(path)
    assert store.project("p1")["privacy"] == store.list_projects()[0]["privacy"] == "private"
    assert privacy_of(store, "c1", "c2") == ["private", "private"]
    assert [m["mark"] for m in store.get_chat("c1")["messages"]] == ["local", "local"]
    assert [store.note_version("p1", number)["lines"][0]["mark"] for number in (1, 2)] == ["local", "local"]
    assert store.notes("p1")["lines"][0]["mark"] == "local" and store.released("p1") == set()
    store.close()
    copy = path.with_name("chat.db.v4-backup")
    assert version_of(path) == 5 and version_of(copy) == 4
    assert [rows_of(path, table) for table in tables] == before == [rows_of(copy, table) for table in tables]
    assert rows_of(copy, "projects") == projects
    assert rows_of(path, "projects") == [(*row, "private") for row in projects]
    store = Store(path)
    store.set_project_privacy("p1", True)       # a chat that was oddly called public does not become so by this
    assert privacy_of(store, "c1", "c2") == ["private", "private"]
    store.close()


def test_a_project_is_private_until_it_is_made_public(store, path):
    made = store.create_project("P", "", "", [place("a")])
    assert made["privacy"] == store.list_projects()[0]["privacy"] == "private"
    seen = store.revision
    assert store.set_project_privacy(made["id"], True) == {**made, "privacy": "public"}
    assert store.project(made["id"])["privacy"] == store.list_projects()[0]["privacy"] == "public"
    assert store.revision != seen
    changed = store.change_project(made["id"], name="Q", topic="", instructions="", places=[])
    assert changed["privacy"] == "public"
    assert store.set_project_privacy(made["id"], False)["privacy"] == "private"
    for odd in ("private", "public", 1, None):
        assert store.set_project_privacy(made["id"], odd)["privacy"] == "private"
    with pytest.raises(ValueError, match="no such project"):
        store.set_project_privacy("missing", True)


def test_an_odd_privacy_of_a_project_is_private(store, public):
    chat = store.create_chat(public["id"], public=True)["id"]
    store._db.execute("UPDATE projects SET privacy = 'Public'")
    assert store.project(public["id"])["privacy"] == store.list_projects()[0]["privacy"] == "private"
    assert privacy_of(store, chat) == ["private"]


def test_a_chat_is_public_only_when_asked_and_in_a_public_project(store, public):
    private = store.create_project("P", "", "", [])["id"]
    assert store.create_chat(public["id"])["privacy"] == "private"
    chat = store.create_chat(public["id"], public=True)
    assert chat["privacy"] == store.get_chat(chat["id"])["privacy"] == "public"
    count = len(store.list_chats())
    for project in (private, None, "missing"):
        with pytest.raises(ValueError):
            store.create_chat(project, public=True)
    assert len(store.list_chats()) == count
    store._db.execute("UPDATE projects SET privacy = 'private'")        # the chat's own word is not enough
    assert privacy_of(store, chat["id"]) == [store.get_chat(chat["id"])["privacy"]] == ["private"]


def test_going_private_and_public_again_leaves_every_chat_private(store, public):
    chats = [store.create_chat(public["id"], public=True)["id"] for _ in range(2)]
    other = store.set_project_privacy(store.create_project("Other", "", "", [])["id"], True)["id"]
    neighbour = store.create_chat(other, public=True)["id"]
    store.set_project_privacy(public["id"], True)       # it is public already
    assert privacy_of(store, *chats) == ["public", "public"]
    store.set_project_privacy(public["id"], False)
    assert privacy_of(store, *chats, neighbour) == ["private", "private", "public"]
    store.set_project_privacy(public["id"], True)
    assert privacy_of(store, *chats) == ["private", "private"]


def test_releasing_a_chat_releases_all_that_was_said_in_it(store, public):
    chat, other = (store.create_chat(public["id"])["id"] for _ in range(2))
    _, first = answered(store, chat, "one")
    answered(store, chat, "one, edited")            # another branch
    answered(store, other)
    seen = store.revision
    store.release_chat(chat, seen=4)
    assert privacy_of(store, chat, other) == ["public", "private"] and store.revision != seen
    assert [m["mark"] for m in store.get_chat(chat)["messages"]] == ["cloud"] * 4
    assert [m["mark"] for m in store.get_chat(other)["messages"]] == ["local"] * 2
    store.make_chat_private(chat)
    assert privacy_of(store, chat) == ["private"]
    assert store.path_to(first["id"])[0]["mark"] == "cloud"


def test_only_a_chat_of_a_public_project_is_released(store):
    project = store.create_project("P", "", "", [])["id"]
    for chat in (store.create_chat(project)["id"], store.create_chat()["id"]):
        turn(store, chat)
        with pytest.raises(ValueError, match="public project"):
            store.release_chat(chat, seen=2)
        assert [m["mark"] for m in store.get_chat(chat)["messages"]] == ["local", "local"]
    store.set_project_privacy(project, True)
    assert privacy_of(store, *(chat["id"] for chat in store.list_chats())) == ["private", "private"]
    with pytest.raises(ValueError, match="no such chat"):
        store.release_chat("missing", seen=2)


def test_a_chat_is_released_only_as_it_was_seen(store, public):
    chat = store.create_chat(public["id"])["id"]
    _, reply = answered(store, chat)
    answered(store, chat, "from the phone", parent=reply["id"])
    before = store.get_chat(chat), store.revision
    for seen in (2, 5, None):
        with pytest.raises(chat_store.ChatChanged):
            store.release_chat(chat, seen=seen)
    assert (store.get_chat(chat), store.revision) == before and privacy_of(store, chat) == ["private"]
    store.release_chat(chat, seen=4)
    assert privacy_of(store, chat) == ["public"]


def test_a_chat_is_not_released_while_an_answer_is_written_and_a_crash_leaves_that_here(store, public, path):
    chat = store.create_chat(public["id"])["id"]
    _, reply = store.add_turn(chat, None, "one", {"model": "m"}, "running")
    with pytest.raises(chat_store.ChatBusy):
        store.release_chat(chat, seen=2)
    assert privacy_of(store, chat) == ["private"]
    store._db.execute("UPDATE messages SET mark = 'cloud'")     # as an app from before could leave it
    again = Store(path)
    assert [(m["state"], m["mark"]) for m in again.get_chat(chat)["messages"]] == [
        ("done", "cloud"), ("interrupted", "local")]
    again.close()


def test_a_release_that_fails_halfway_changes_nothing(store, public):
    chat = store.create_chat(public["id"])["id"]
    answered(store, chat)
    store._db.execute("CREATE TRIGGER full BEFORE UPDATE OF mark ON messages BEGIN SELECT RAISE(ABORT, 'full'); END")
    with pytest.raises(sqlite3.Error):
        store.release_chat(chat, seen=2)
    assert privacy_of(store, chat) == ["private"]


def test_a_chat_that_leaves_its_project_is_private_and_keeps_its_marks(store, public):
    other = store.set_project_privacy(store.create_project("Other", "", "", [])["id"], True)["id"]
    for target in (other, None):
        chat = store.create_chat(public["id"])["id"]
        answered(store, chat)
        store.release_chat(chat, seen=2)
        store.move_chat(chat, public["id"])         # it is there already
        assert privacy_of(store, chat) == ["public"]
        store.move_chat(chat, target)
        assert privacy_of(store, chat) == ["private"]
        assert [m["mark"] for m in store.get_chat(chat)["messages"]] == ["cloud", "cloud"]
        store.move_chat(chat, public["id"])         # coming back does not make it public again
        assert privacy_of(store, chat) == ["private"]


def test_the_chats_of_a_deleted_project_are_private(store, path, public):
    chat = store.create_chat(public["id"], public=True)["id"]
    store.set_released(public["id"], [(public["places"][0]["id"], "a.py", "1")])
    store.delete_project(public["id"])
    assert privacy_of(store, chat) == ["private"]
    assert rows_of(path, "chats", "privacy") == [("private",)] and rows_of(path, "released") == []


def test_released_files_are_replaced_as_a_whole(store, public):
    code, notes = (one["id"] for one in public["places"])
    other = store.create_project("Other", "", "", [place("theirs")])
    assert store.released(public["id"]) == set()
    seen = store.revision
    store.set_released(public["id"], [(code, "a.py", "1"), (code, "a.py", "1"), (notes, "a.py", "2")])
    assert store.released(public["id"]) == {(code, "a.py", "1"), (notes, "a.py", "2")} and store.revision != seen
    assert store.released(other["id"]) == set()
    store.set_released(public["id"], {(code, "b.py", "3")})
    assert store.released(public["id"]) == {(code, "b.py", "3")}
    for bad in ((other["places"][0]["id"], "c", "4"),       # not its place, and then no path or no hash
                *((code, path, "4") for path in ("", None, 1, b"c", ["c"])),
                *((code, "c", sha) for sha in ("", None, 1, b"4", ["4"]))):
        with pytest.raises(ValueError):
            store.set_released(public["id"], [(notes, "a.py", "2"), bad])
        assert store.released(public["id"]) == {(code, "b.py", "3")}
    with pytest.raises(ValueError, match="no such project"):
        store.set_released("missing", [])
    store.set_released(public["id"], [])
    assert store.released(public["id"]) == set()


@pytest.mark.parametrize("change", [None, {"path": "/somewhere/else"}, {"kind": "folder"}])
def test_a_place_that_goes_or_gets_another_folder_loses_its_releases(store, public, change):
    code, notes = public["places"]
    rows = {(code["id"], "a.py", "1"), (notes["id"], "b.md", "2")}
    store.set_released(public["id"], rows)

    def save(*places):
        store.change_project(public["id"], name="Site", topic="", instructions="", places=places)
    save(notes, {**code, "name": "renamed", "data_files": True})        # the same folders
    assert store.released(public["id"]) == rows
    save(notes, *([{**code, **change}] if change else []))
    assert store.released(public["id"]) == {(notes["id"], "b.md", "2")}
    save(notes, code)                   # and putting it back does not bring them back
    assert store.released(public["id"]) == {(notes["id"], "b.md", "2")}


def test_a_change_of_places_that_fails_keeps_the_releases(store, public):
    rows = {(public["places"][0]["id"], "a.py", "1")}
    store.set_released(public["id"], rows)
    with pytest.raises(sqlite3.Error):
        store.change_project(public["id"], name="Q", topic="", instructions="", places=[place("b", "website")])
    assert store.released(public["id"]) == rows


def test_sent_out_counts_what_left_the_pc(store):
    for outcome in ("ok", "error", "stopped", "blocked"):
        store.log_call(message_id="m", destination="generativelanguage.googleapis.com", outcome=outcome)
        store.log_call(message_id="m", destination="this PC", outcome=outcome)
    store.log_call(message_id="other", destination="generativelanguage.googleapis.com", outcome="ok")
    assert store.sent_out("m") == 3 and store.sent_out("other") == 1 and store.sent_out("missing") == 0
    store.log_call(message_id="m")              # it does not say where it went
    assert store.sent_out("m") == 4


def test_a_call_is_counted_from_its_start(store, path):
    """Also when nothing ever tells of its end, and when the file is written anew meanwhile."""
    google = {"message_id": "m", "model": "g", "destination": "generativelanguage.googleapis.com"}
    first, second = store.start_call(**google), store.start_call(**google)
    assert store.sent_out("m") == 2
    store.delete_chat(store.create_chat()["id"])        # which does VACUUM
    store.log_call(**google, call=first, outcome="ok", prompt_tokens=3, completion_tokens=4, seconds=1.5)
    assert rows_of(path, "calls", "outcome, prompt_tokens, completion_tokens, seconds") == [
        ("ok", 3, 4, 1.5), (None, None, None, None)]
    again = Store(path)                                 # the app was killed during the second
    assert again.sent_out("m") == 2
    again.close()
    store.log_call(**google, call=second, outcome="stopped")
    assert store.sent_out("m") == 2


def test_counting_does_not_read_every_call(store):
    plan = store._db.execute("EXPLAIN QUERY PLAN SELECT COUNT(*) FROM calls WHERE message_id = 'm'").fetchall()
    assert "calls_by_message" in plan[0]["detail"]


def test_the_list_says_which_chats_are_public(store, public):
    made = [store.create_chat(public["id"], public=True)["id"], store.create_chat(public["id"])["id"],
            store.create_chat()["id"]]
    def shown():
        return [{row["id"]: row["privacy"] for row in store.list_chats()}[chat] for chat in made]
    assert shown() == ["public", "private", "private"]
    store._db.execute("UPDATE projects SET privacy = 'private'")        # a chat is public only while its project is
    assert shown() == ["private"] * 3
    store._db.execute("UPDATE projects SET privacy = 'public'")
    store._db.execute("UPDATE chats SET privacy = NULL")
    assert shown() == ["private"] * 3


def test_new_words_of_a_line_stay_here_while_the_project_is_private(store, public):
    """Or they would leave when it is public again, without anyone having let them."""
    line = {"heading": "steps", "text": "one", "by": "you", "said": None, "chat_id": None, "message_id": None,
            "quote": "", "mark": "cloud"}
    [saved] = store.add_notes(public["id"], [line])["lines"]

    def change(old, new, heading="steps"):
        return store.change_note(public["id"], saved["id"], old_text=old, heading=heading, text=new)["lines"][0]["mark"]
    assert change("one", "two") == "cloud"
    store.set_project_privacy(public["id"], False)
    assert change("two", "two", "state") == "cloud"     # the words are the ones that were let go
    assert change("two", "three") == "local"
    store.set_project_privacy(public["id"], True)
    assert store.notes(public["id"])["lines"][0]["mark"] == change("three", "four") == "local"
