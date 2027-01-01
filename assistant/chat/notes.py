"""The rules of a project's notes page: its headings, its limits and how a line is tidied. No I/O.

A line, as stored and as sent to the page:
{"id": str, "heading": str, "text": str, "by": "you" | "model" | "both", "at": iso, "chat_id": str | None,
 "message_id": str | None, "quote": str}
"both": the model proposed it and the person changed its words, before saving or later.
"""
from __future__ import annotations

import unicodedata
from datetime import datetime

HEADINGS = {"state": "Current state", "decisions": "Decisions", "constraints": "Constraints",
            "corrections": "Corrections", "questions": "Open questions", "steps": "Next steps",
            "files": "Key files"}       # in this order on the page
MAX_LINE, MAX_QUOTE, MAX_PAGE, MAX_DRAFT = 300, 300, 6_000, 24      # characters, and for a draft lines
UNSEEN = {"Cc", "Cf", "Cs"}     # control characters, invisible format characters, and halves of a character
MESSAGES = {
    "empty": "Write something in the line first.",
    "too_long": f"A line can have at most {MAX_LINE} characters.",
    "full": "The notes page is full. Shorten or remove a line first.",
    "changed": "This line was changed meanwhile. It is up to date now.",
}


class NoteRefused(ValueError):
    """A change to the notes that cannot be made. Its text is only the code, so a line cannot reach a log."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code
        self.message = MESSAGES[code]       # for the page


def tidy(text: str, limit: int) -> str:
    """The text on one line, without what cannot be seen, cut at the limit."""
    seen = "".join(c for c in text if c.isspace() or unicodedata.category(c) not in UNSEEN)
    return " ".join(seen.split())[:limit].rstrip()


def line_text(text: str) -> str:
    """The words of a line, tidied. A line that is too long is refused, not cut: its end may matter most."""
    text = tidy(text, len(text))
    if not text:
        raise NoteRefused("empty")
    if len(text) > MAX_LINE:
        raise NoteRefused("too_long")
    return text


def arranged(lines: list[dict]) -> list[dict]:
    """The lines as a page holds them: by heading, and the same text once under each. Refused when they do not fit."""
    if any(line["heading"] not in HEADINGS for line in lines):
        raise ValueError("there is no such heading")
    page = {}
    for heading in HEADINGS:
        for line in lines:
            if line["heading"] == heading:
                page.setdefault((heading, line["text"]), line)
    if sum(len(text) for _, text in page) > MAX_PAGE:
        raise NoteRefused("full")
    return list(page.values())


def as_read(lines: list[dict]) -> str:
    """The page as the model reads it."""
    rows, heading = [], None
    for line in lines:
        if line["heading"] != heading:
            heading = line["heading"]
            rows.append(HEADINGS[heading])
        day = datetime.fromisoformat(line["at"]).astimezone()       # the day it was for the person
        rows.append(f"- {line['text']} ({day:%b} {day.day})")
    return "\n".join(rows)
