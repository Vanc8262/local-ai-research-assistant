"""The word index of one project's files, in a database file of its own.

It holds a copy of what was read, so it can always be built again: a damaged file is deleted, not repaired. The
files themselves are only read. A refresh is one transaction, so an app that ends half way leaves the index as
it was.
"""
from __future__ import annotations

import os
import re
import sqlite3
import stat
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .passages import Passage, counts_cells, cut, cut_pages, read_text
from .pdf_text import PdfProblem, read_pdf
from .places import MAX_TEXT, FoundFile, Listing, _key

VERSION = 1             # another number when what is stored changes: the index is then built again
PASSAGES_A_FILE = 3
MAX_WORDS = 200         # a question can hold a pasted log, and each word costs time in every passage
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
    changed_ns INTEGER NOT NULL, cells INTEGER NOT NULL, partly INTEGER NOT NULL, UNIQUE (place_id, path));
CREATE TABLE passages (
    id INTEGER PRIMARY KEY, file_id INTEGER NOT NULL, first_line INTEGER NOT NULL, last_line INTEGER NOT NULL,
    page INTEGER);
CREATE INDEX passages_by_file ON passages(file_id);
CREATE VIRTUAL TABLE words USING fts5(path, heading, text, names, tokenize = 'porter unicode61');
PRAGMA user_version = {VERSION};
COMMIT;
"""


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


class ProjectIndex:
    """Used from one worker thread at a time."""

    def __init__(self, file: Path) -> None:
        self._file = Path(file)
        self._file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            self._open()
        except sqlite3.DatabaseError as exc:
            self._db.close()
            if not _is_damage(exc):
                raise
            self._start_again()

    def refresh(self, listing: Listing, progress: Callable[[int, int], None], stopped: Callable[[], bool]) -> dict:
        """Brings the index up to date with the listing. A stopped one changes nothing."""
        try:
            with self._mended():
                return self._refresh(listing, progress, stopped)
        except sqlite3.DatabaseError as exc:
            if not _is_damage(exc):
                raise
        return self._refresh(listing, progress, stopped)

    def search(self, texts: list[str], limit: int, only: set[tuple[str, str]] | None = None,
               places: set[str] | None = None) -> list[Hit]:
        """The best passages for the question, texts[0], and what else is searched with it. With both `only` and
        `places`, a file needs to be in one of them."""
        query = _query(texts)
        if not query:
            return []
        with self._mended():
            files = self._chosen(only, places)
            question = texts[0].casefold()
            named = {file_id for file_id, file in files.items() if _names(question, file["path"])}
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
        with self._mended():
            hits, chars = [], 0
            for file_id, file in self._chosen(only, places).items():
                for hit in self._hits(file, "file_id = ?", file_id, 0.0):
                    chars += len(hit.text)
                    if chars > max_chars:
                        return None
                    hits.append(hit)
            return hits

    def files(self) -> list[dict]:
        with self._mended():
            return [{"place_id": file["place_id"], "path": file["path"]} for file in self._chosen().values()]

    def close(self) -> None:
        self._db.close()

    # -- the file ----------------------------------------------------------------------

    def _open(self) -> None:
        # The app may use another thread for each call, though never two at once.
        self._db = sqlite3.connect(self._file, isolation_level=None, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.text_factory = _decoded
        self._db.execute("PRAGMA secure_delete = ON")       # what leaves the index leaves the file
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            self._db.executescript(SCHEMA)
        elif version != VERSION:
            self._start_again()

    def _start_again(self) -> None:
        self._db.close()
        # The journal first: left beside a new database, it would be played back into it.
        self._file.with_name(self._file.name + "-journal").unlink(missing_ok=True)
        self._file.unlink(missing_ok=True)
        self._open()

    @contextmanager
    def _mended(self) -> Iterator[None]:
        """Damage found on the way still ends the call, but leaves an empty index for the next refresh to fill."""
        try:
            yield
        except sqlite3.DatabaseError as exc:
            if _is_damage(exc):
                self._start_again()
            raise

    # -- the refresh -------------------------------------------------------------------

    def _refresh(self, listing: Listing, progress: Callable[[int, int], None], stopped: Callable[[], bool]) -> dict:
        known = {(row["place_id"], row["path"]): row for row in self._db.execute("SELECT * FROM files")}
        listed = {(file.place_id, file.path) for file in listing.files}
        gone = [row["id"] for key, row in known.items() if key not in listed]
        unread = []
        for file in listing.files:
            row = known.get((file.place_id, file.path))
            if not row or (row["size"], row["changed_ns"]) != (file.size, file.changed_ns):
                unread.append(file)
        problems = []
        if gone or unread:
            with self._db:      # commits, or takes all back when anything is raised
                self._db.execute("BEGIN IMMEDIATE")
                for file_id in gone:
                    self._remove(file_id)
                if unread:
                    progress(0, len(unread))
                for done, file in enumerate(unread, 1):
                    if stopped():
                        self._db.rollback()
                        break
                    if row := known.get((file.place_id, file.path)):
                        self._remove(row["id"])
                    if why := self._add(file):
                        problems.append({"place_id": file.place_id, "path": file.path, "why": why})
                    progress(done, len(unread))
        partly = [{"place_id": row["place_id"], "path": row["path"], "why": PARTLY} for row in self._db.execute(
            "SELECT place_id, path FROM files WHERE partly ORDER BY path, place_id")]
        count = self._db.execute("SELECT count(*) FROM files").fetchone()[0]
        return {"files": count, "skipped": [*listing.skipped, *partly, *problems]}

    def _add(self, file: FoundFile) -> str:
        """Puts the file into the index. If it cannot be read, says why; it is then tried again next time."""
        passages, cells, partly, why = _read(file)
        if why:
            return why
        # The listing's size and time, not today's: a change since then is so seen by the next refresh.
        file_id = self._db.execute(
            "INSERT INTO files (place_id, path, size, changed_ns, cells, partly) VALUES (?, ?, ?, ?, ?, ?)",
            (file.place_id, file.path, file.size, file.changed_ns, cells, partly)).lastrowid
        path = f"{file.path} {_split_names(file.path)}"
        for one in passages:
            passage_id = self._db.execute(
                "INSERT INTO passages (file_id, first_line, last_line, page) VALUES (?, ?, ?, ?)",
                (file_id, one.first_line, one.last_line, one.page)).lastrowid
            self._db.execute("INSERT INTO words (rowid, path, heading, text, names) VALUES (?, ?, ?, ?, ?)",
                             (passage_id, path, one.heading, one.text, _split_names(one.text)))
        return ""

    def _remove(self, file_id: int) -> None:
        self._db.execute("DELETE FROM words WHERE rowid IN (SELECT id FROM passages WHERE file_id = ?)", (file_id,))
        self._db.execute("DELETE FROM passages WHERE file_id = ?", (file_id,))
        self._db.execute("DELETE FROM files WHERE id = ?", (file_id,))

    # -- the search --------------------------------------------------------------------

    def _chosen(self, only: set[tuple[str, str]] | None = None,
                places: set[str] | None = None) -> dict[int, sqlite3.Row]:
        """The files that may be used, by their id and in order."""
        return {row["id"]: row for row in self._db.execute("SELECT * FROM files ORDER BY place_id, path")
                if only is None and places is None or row["place_id"] in (places or ())
                or (row["place_id"], row["path"]) in (only or ())}

    def _hits(self, file: sqlite3.Row, where: str, value: int, score: float) -> Iterator[Hit]:
        for row in self._db.execute(
                "SELECT first_line, last_line, page, heading, text FROM passages"
                f" JOIN words ON words.rowid = passages.id WHERE {where} ORDER BY passages.id", (value,)):
            yield Hit(file["place_id"], file["path"], row["first_line"], row["last_line"], row["heading"],
                      row["page"], row["text"], score, bool(file["cells"]))


def _is_damage(exc: sqlite3.DatabaseError) -> bool:
    """Unlike a full disk, a locked file or a closed index, which a new file would not help. SQLITE_ERROR is what
    a missing table gives."""
    return isinstance(exc, _Damaged) or getattr(exc, "sqlite_errorcode", 0) & 0xFF in (
        sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB, sqlite3.SQLITE_ERROR)


def _decoded(text: bytes) -> str:
    try:
        return text.decode()
    except UnicodeDecodeError:
        raise _Damaged from None


def _read(file: FoundFile) -> tuple[list[Passage], bool, bool, str]:
    """The file's passages, whether they count cells, whether the end is missing, and why it could not be read."""
    try:
        # It may have been swapped since it was listed: for a link that leads out, or a pipe that never answers.
        if _key(file.full.resolve(strict=True)) != _key(file.full):
            return [], False, False, "is a link"
        if not stat.S_ISREG(os.lstat(file.full).st_mode):
            return [], False, False, UNREADABLE
        if file.full.suffix.lower() == ".pdf":
            pages, partly = read_pdf(file.full)
            return cut_pages(pages), False, partly, ""
        with open(file.full, "rb") as opened:
            data = opened.read(MAX_TEXT + 1)
        if len(data) > MAX_TEXT:
            return [], False, False, "is larger than 1 MB"
        text = read_text(data)
        if text is None:
            return [], False, False, "is not text"
        return cut(file.path, text), counts_cells(file.path, text), False, ""
    except PdfProblem as problem:
        return [], False, False, problem.why
    except Exception:           # whatever one odd file causes, the others are still of use
        return [], False, False, UNREADABLE


def _split_names(text: str) -> str:
    """The words of each name in the text that is made of several, such as "read pdf text" for readPdfText."""
    names = {}
    for name in dict.fromkeys(NAME.findall(text)):
        words = HUMP.sub(" ", name.replace("_", " ")).split()
        if len(words) > 1:
            names[" ".join(words)] = None
    return " ".join(names)


def _query(texts: list[str]) -> str:
    """The words to look for, each in quotes so that none is a sign to FTS5. A word given twice counts double."""
    words: dict[str, int] = {}
    for number, text in enumerate(texts):
        for word in WORD.findall(unicodedata.normalize("NFC", text).lower()):
            words.setdefault(word, 2 if number == 0 else 1)
    telling = [word for word in words if word not in STOP_WORDS] or list(words)
    return " OR ".join(f'"{word}"' for word in telling[:MAX_WORDS] for _ in range(words[word]))


def _names(question: str, path: str) -> bool:
    """Whether the question, in small letters, holds the file's name as a whole."""
    name = path.rpartition("/")[2].casefold()
    return name in question and bool(re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-]|\.\w)", question))
