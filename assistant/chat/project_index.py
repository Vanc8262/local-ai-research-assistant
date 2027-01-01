"""The word index of one project's files, in a database file of its own.

It holds a copy of what was read, so it can always be built again: a damaged file is deleted, not repaired. The
files themselves are only read. A refresh is one transaction, so an app that ends half way leaves the index as
it was.
"""
from __future__ import annotations

import hashlib
import os
import re
import sqlite3
import stat
import time
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .passages import Passage, counts_cells, cut, cut_pages, read_text
from .pdf_text import PdfProblem, read_pdf
from .places import MAX_PDF, MAX_TEXT, FoundFile, Listing, _key

VERSION = 3             # another number when what is stored changes: the index is then built again
PASSAGES_A_FILE = 3
MAX_WORDS = 200         # a question can hold a pasted log, and each word costs time in every passage
WORDS_BEFORE = 50       # of those, what the question leaves to the texts after it
DELETE_TRIES, DELETE_WAIT_S = 10, 0.1       # a virus scanner can hold a file for a moment
UNREADABLE = "could not be read"
PARTLY = "is only partly read: it is too long"
WORD = re.compile(r"[^\W_]+")       # what the tokenizer takes for a word too
NAME = re.compile(r"\w+")
# Between the words of a name such as readPdfText or HTMLParser, but not in "PDFs".
HUMP = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z](?!s\b)[a-z])")
# With the pieces that an apostrophe leaves, as in "doesn't" and "we'll".
STOP_WORDS = set(
    "a about after all also am an and any are as at be because been before being but by can could did do does doing "
    "for from had has have having he her here hers him his how i if in into is it its just me my no nor not of on or "
    "our ours out over she should so some such than that the their theirs them then there these they this those to "
    "too under until up us very was we were what when where which while who whom whose why will with would you your "
    "yours s t d ll m re ve aren couldn didn doesn don hadn hasn haven isn shouldn wasn weren won wouldn".split())
SCHEMA = f"""
BEGIN;
CREATE TABLE files (
    id INTEGER PRIMARY KEY, place_id TEXT NOT NULL, path TEXT NOT NULL, size INTEGER NOT NULL,
    changed_ns INTEGER NOT NULL, cells INTEGER NOT NULL, why TEXT NOT NULL, sha TEXT NOT NULL, UNIQUE (place_id, path));
CREATE TABLE passages (
    id INTEGER PRIMARY KEY, file_id INTEGER NOT NULL, first_line INTEGER NOT NULL, last_line INTEGER NOT NULL,
    page INTEGER);
CREATE INDEX passages_by_file ON passages(file_id);
CREATE VIRTUAL TABLE words USING fts5(path, heading, text, names, tokenize = 'porter unicode61');
PRAGMA user_version = {VERSION};
COMMIT;
"""
# Without it FTS5 keeps the words of a removed passage in its lists for a while. It is slow for each file, so when
# many leave at once it is off, and the lists are made anew from the passages at the end. Not by "optimize", which
# does nothing to a single list, though that too can hold such words.
SECURE_DELETE = "INSERT INTO words(words, rank) VALUES('secure-delete', ?)"
MANY = 50
HAS_TEXT = f"why IN ('', '{PARTLY}')"       # the other files are only remembered with what is wrong with them


@dataclass(frozen=True)
class Hit:
    place_id: str
    path: str
    first_line: int
    last_line: int
    heading: str
    page: int | None
    text: str
    score: float            # higher is better
    cells: bool = False     # whether the lines are a notebook's cells


class _Damaged(sqlite3.DatabaseError):
    """What SQLite itself does not call damage. Its own text would quote the file's."""


class _Unread(Exception):
    """A file that gave nothing this time. `why` follows its name on the page."""

    def __init__(self, why: str) -> None:
        super().__init__(why)
        self.why = why


class ProjectIndex:
    """Used from one worker thread at a time."""

    def __init__(self, file: Path) -> None:
        self._file = Path(file)
        self._file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._broken = False        # whether the next refresh has to build a new file
        try:
            self._open()
        except (sqlite3.DatabaseError, UnicodeDecodeError) as exc:
            if not _is_damage(exc):
                raise
            self._start_again()

    def refresh(self, listing: Listing, progress: Callable[[int, int], None], stopped: Callable[[], bool],
                again: bool = False) -> dict:
        """Brings the index up to date with the listing. A stopped one changes nothing. A PDF that gave no text is
        left alone until it changes, or until the person asks with `again`."""
        if self._broken:
            self._start_again()
        try:
            return self._refresh(listing, progress, stopped, again)
        except (sqlite3.DatabaseError, UnicodeDecodeError) as exc:
            if not _is_damage(exc):
                raise
        self._start_again()
        return self._refresh(listing, progress, stopped, again)

    def search(self, texts: list[str], limit: int, only: set[tuple[str, str]] | None = None,
               places: set[str] | None = None) -> list[Hit]:
        """The best passages for the question, texts[0], and what else is searched with it. With both `only` and
        `places`, a file needs to be in one of them."""
        if not texts:
            return []
        with self._noting_damage():
            files = self._chosen(only, places)
            question = texts[0].casefold()
            named = {file_id for file_id, file in files.items() if _names(question, file["path"])}
            query = _query(texts, [files[file_id]["path"].rpartition("/")[2] for file_id in named])
            if not query:
                return []
            ranked = []
            for passage_id, file_id, rank in self._db.execute(
                    "SELECT passages.id, file_id, bm25(words, 4, 3, 1, 1) FROM words"
                    " JOIN passages ON passages.id = words.rowid WHERE words MATCH ?", (query,)):
                if rank is None:
                    raise _Damaged
                if file := files.get(file_id):
                    ranked.append((file_id not in named, rank, file["path"], file["place_id"], passage_id, file_id))
            hits, taken = [], Counter()
            for _, rank, _, _, passage_id, file_id in sorted(ranked):
                if len(hits) >= limit:
                    break
                if taken[file_id] < PASSAGES_A_FILE:
                    taken[file_id] += 1
                    hits += self._hits(files[file_id], "passages.id = ?", passage_id, -rank)
            return hits

    def everything(self, only: set[tuple[str, str]] | None = None, places: set[str] | None = None,
                   max_chars: int = 24_000) -> list[Hit] | None:
        """All passages in the order of the files, or None when they do not fit."""
        with self._noting_damage():
            hits, chars = [], 0
            for file_id, file in self._chosen(only, places).items():
                for hit in self._hits(file, "file_id = ?", file_id, 0.0):
                    chars += len(hit.text)
                    if chars > max_chars:
                        return None
                    hits.append(hit)
            return hits

    def files(self) -> list[dict]:
        """`whole` is whether all of it was read, and `sha` what git calls the bytes that its text is from."""
        with self._noting_damage():
            return [{**{name: file[name] for name in ("place_id", "path", "changed_ns", "sha")},
                     "whole": not file["why"]}
                    for file in self._chosen().values()]

    def passages(self, place_id: str, path: str) -> list[Hit]:
        """All of one file, in order."""
        with self._noting_damage():
            file = self._db.execute(f"SELECT * FROM files WHERE place_id = ? AND path = ? AND {HAS_TEXT}",
                                    (place_id, path)).fetchone()
            return list(self._hits(file, "file_id = ?", file["id"], 0.0)) if file else []

    def close(self) -> None:
        self._broken = False        # or a refresh would open it again
        self._db.close()

    # -- the file ----------------------------------------------------------------------

    def _open(self) -> None:
        # The app may use another thread for each call, though never two at once.
        self._db = sqlite3.connect(self._file, isolation_level=None, check_same_thread=False)
        try:
            self._db.row_factory = sqlite3.Row
            self._db.text_factory = _decoded
            self._db.execute("PRAGMA secure_delete = ON")       # what leaves the index leaves the file
            version = self._db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                self._db.executescript(SCHEMA)
            elif version != VERSION:
                self._start_again()
                return
            # Looked at each time: the app can have ended just after the schema, or had an older SQLite then.
            if sqlite3.sqlite_version_info >= (3, 42) and not self._db.execute(
                    "SELECT 1 FROM words_config WHERE k = 'secure-delete' AND v = 1").fetchone():
                self._db.execute(SECURE_DELETE, (1,))
        except BaseException:
            self._db.close()
            raise

    def _start_again(self) -> None:
        """Opens a new file. If the old one cannot be deleted now, the next refresh tries again."""
        self._broken = True
        self._db.close()
        # The journal first: left beside a new database, it would be played back into it.
        _delete(self._file.with_name(self._file.name + "-journal"))
        _delete(self._file)
        self._open()
        self._broken = False

    @contextmanager
    def _noting_damage(self) -> Iterator[None]:
        """Damage found while reading ends the call, and the next refresh builds the index again."""
        try:
            yield
        except (sqlite3.DatabaseError, UnicodeDecodeError) as exc:
            self._broken = self._broken or _is_damage(exc)
            raise

    # -- the refresh -------------------------------------------------------------------

    def _refresh(self, listing: Listing, progress: Callable[[int, int], None], stopped: Callable[[], bool],
                 again: bool) -> dict:
        known = {(row["place_id"], row["path"]): row for row in self._db.execute("SELECT * FROM files")}
        listed = {(file.place_id, file.path) for file in listing.files}
        gone = [row["id"] for key, row in known.items() if key not in listed]
        unread = []
        for file in listing.files:
            row = known.get((file.place_id, file.path))
            if (not row or (row["size"], row["changed_ns"]) != (file.size, file.changed_ns)
                    or again and row["why"] not in ("", PARTLY)):
                unread.append(file)
        problems = []
        if gone or unread:
            with self._db:      # commits, or takes all back when anything is raised
                self._db.execute("BEGIN IMMEDIATE")
                leaving = len(gone) + sum((file.place_id, file.path) in known for file in unread)
                rewrite = leaving > MANY and sqlite3.sqlite_version_info >= (3, 42)
                if rewrite:
                    self._db.execute(SECURE_DELETE, (0,))
                for file_id in gone:
                    self._remove(file_id)
                if unread:
                    progress(0, len(unread))
                for done, file in enumerate(unread, 1):
                    if stopped():
                        self._db.rollback()
                        problems.clear()
                        break
                    if row := known.get((file.place_id, file.path)):
                        self._remove(row["id"])
                    if why := self._add(file):
                        problems.append({"place_id": file.place_id, "path": file.path, "why": why})
                    progress(done, len(unread))
                else:
                    if rewrite:
                        self._db.execute("INSERT INTO words(words) VALUES('rebuild')")
                        self._db.execute(SECURE_DELETE, (1,))
        problems += [{"place_id": row["place_id"], "path": row["path"], "why": row["why"]}
                     for row in self._db.execute("SELECT place_id, path, why FROM files WHERE why != ''")]
        problems.sort(key=lambda problem: (problem["path"], problem["place_id"]))
        count = self._db.execute(f"SELECT count(*) FROM files WHERE {HAS_TEXT}").fetchone()[0]
        return {"files": count, "skipped": [*listing.skipped, *problems]}

    def _add(self, file: FoundFile) -> str:
        """Puts the file into the index, or returns why it has to be tried again next time."""
        try:
            passages, cells, why, sha = _read(file)
        except _Unread as problem:
            return problem.why
        # The listing's size and time, not today's: a change since then is so seen by the next refresh.
        file_id = self._db.execute(
            "INSERT INTO files (place_id, path, size, changed_ns, cells, why, sha) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (file.place_id, file.path, file.size, file.changed_ns, cells, why, sha)).lastrowid
        path = f"{file.path} {_split_names(file.path)}"
        for one in passages:
            heading, text = _storable(one.heading), _storable(one.text)
            passage_id = self._db.execute(
                "INSERT INTO passages (file_id, first_line, last_line, page) VALUES (?, ?, ?, ?)",
                (file_id, one.first_line, one.last_line, one.page)).lastrowid
            self._db.execute("INSERT INTO words (rowid, path, heading, text, names) VALUES (?, ?, ?, ?, ?)",
                             (passage_id, path, heading, text, _split_names(text)))
        return ""

    def _remove(self, file_id: int) -> None:
        self._db.execute("DELETE FROM words WHERE rowid IN (SELECT id FROM passages WHERE file_id = ?)", (file_id,))
        self._db.execute("DELETE FROM passages WHERE file_id = ?", (file_id,))
        self._db.execute("DELETE FROM files WHERE id = ?", (file_id,))

    # -- the search --------------------------------------------------------------------

    def _chosen(self, only: set[tuple[str, str]] | None = None,
                places: set[str] | None = None) -> dict[int, sqlite3.Row]:
        """The files that may be used, by their id and in order."""
        rows = self._db.execute(f"SELECT * FROM files WHERE {HAS_TEXT} ORDER BY place_id, path")
        return {row["id"]: row for row in rows
                if only is None and places is None or row["place_id"] in (places or ())
                or (row["place_id"], row["path"]) in (only or ())}

    def _hits(self, file: sqlite3.Row, where: str, value: int, score: float) -> Iterator[Hit]:
        for row in self._db.execute(
                "SELECT first_line, last_line, page, heading, text FROM passages"
                f" JOIN words ON words.rowid = passages.id WHERE {where} ORDER BY passages.id", (value,)):
            if row["text"] is None:
                raise _Damaged
            yield Hit(file["place_id"], file["path"], row["first_line"], row["last_line"], row["heading"],
                      row["page"], row["text"], score, bool(file["cells"]))


def _delete(file: Path) -> None:
    for left in reversed(range(DELETE_TRIES)):
        try:
            file.unlink(missing_ok=True)
            return
        except OSError:
            if not left:
                raise
            time.sleep(DELETE_WAIT_S)


def _is_damage(exc: sqlite3.DatabaseError | UnicodeDecodeError) -> bool:
    """Unlike a full disk, a locked file or a closed index, which a new file would not help. SQLITE_ERROR is what
    a missing table gives, and the listing and the limits leave no other cause for the last two. Python
    raises UnicodeDecodeError where SQLite's message quotes damaged definitions."""
    return isinstance(exc, (_Damaged, UnicodeDecodeError)) or getattr(exc, "sqlite_errorcode", 0) & 0xFF in (
        sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB, sqlite3.SQLITE_ERROR, sqlite3.SQLITE_CONSTRAINT,
        sqlite3.SQLITE_TOOBIG)


def _decoded(text: bytes) -> str:
    try:
        return text.decode()
    except UnicodeDecodeError:
        raise _Damaged from None


def blob_sha(data: bytes) -> str:
    """What git calls a file with these bytes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def _read(file: FoundFile) -> tuple[list[Passage], bool, str, str]:
    """The file's passages, whether they count cells, what is wrong with a PDF, which stays so until it changes, and
    the hash of the bytes that all of this is from. Raises _Unread."""
    try:
        # It may have been swapped since it was listed: for a link that leads out, or a pipe that never answers.
        if _key(file.full.resolve(strict=True)) != _key(file.full):
            raise _Unread("is a link")
        if not stat.S_ISREG(os.lstat(file.full).st_mode):
            raise _Unread(UNREADABLE)
        pdf = file.full.suffix.lower() == ".pdf"
        with open(file.full, "rb") as opened:
            data = opened.read((MAX_PDF if pdf else MAX_TEXT) + 1)
        sha = blob_sha(data)
        if pdf:
            try:
                pages, cut_off = read_pdf(file.full)
            except PdfProblem as problem:
                return [], False, problem.why, sha
            with open(file.full, "rb") as opened:       # read_pdf opened it by itself, maybe after a change
                if blob_sha(opened.read(MAX_PDF + 1)) != sha:
                    raise _Unread(UNREADABLE)
            return cut_pages(pages), False, PARTLY if cut_off else "", sha
        if len(data) > MAX_TEXT:
            raise _Unread("is larger than 1 MB")
        text = read_text(data)
        if text is None:
            raise _Unread("is not text")
        return cut(file.path, text), counts_cells(file.path, text), "", sha
    except _Unread:
        raise
    except Exception:           # whatever one odd file causes, the others are still of use
        raise _Unread(UNREADABLE) from None


def _storable(text: str) -> str:
    """Without halves of character pairs, which the database would not take."""
    return text.encode("utf-8", "replace").decode("utf-8")


def _split_names(text: str) -> str:
    """The words of each name in the text that is made of several, such as "read pdf text" for readPdfText."""
    names = {}
    for name in dict.fromkeys(NAME.findall(text)):
        words = HUMP.sub(" ", name.replace("_", " ")).split()
        if len(words) > 1:
            names[" ".join(words)] = None
    return " ".join(names)


def _query(texts: list[str], named: list[str]) -> str:
    """The words to look for, each in quotes so that none is a sign to FTS5. A word of the question, texts[0], is
    given twice, which counts double. Of too many words, those in the names of files the question names go first."""
    question, before = _words(texts[0]), _words(" ".join(texts[1:]))
    if not STOP_WORDS.issuperset(question + before):
        question, before = ([word for word in words if word not in STOP_WORDS] for words in (question, before))
    asked = set(question)
    before = [word for word in before if word not in asked]
    double = _ends([word for word in _words(" ".join(named)) if word in asked], MAX_WORDS // 2)
    others = [word for word in question if word not in double]
    double += _ends(others, MAX_WORDS - len(double) - min(WORDS_BEFORE, len(set(before))))
    return " OR ".join(f'"{word}"' for word in [*double, *double, *_ends(before, MAX_WORDS - len(double))])


def _words(text: str) -> list[str]:
    return WORD.findall(unicodedata.normalize("NFC", text).lower())


def _ends(words: list[str], most: int) -> list[str]:
    """Each word once. If that is too many, half from the start and the rest from the end: a question stands
    before or after what was pasted."""
    chosen = list(dict.fromkeys(words))
    if len(chosen) > most:
        first = chosen[:most // 2]
        last = [word for word in dict.fromkeys(reversed(words)) if word not in first]
        chosen = first + last[:most - len(first)]
    return chosen


def _names(question: str, path: str) -> bool:
    """Whether the question, in small letters, holds the file's name as a whole."""
    name = path.rpartition("/")[2].casefold()
    return name in question and bool(re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-]|\.\w)", question))
