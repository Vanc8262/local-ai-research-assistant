"""Where the person left off in a project, and what changed there since: in git, and in the files it reads. And what a
model is asked for the two sentences about it.

Titles of commits are other people's text: they are tidied like a line of the notes, and never go into a log.
"""
from __future__ import annotations

import re
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .notes import MARK_BYTES, as_read, shortened, tidy
from .places import PlaceRefused, _git, _is_top, place_root
from .store import Store

MAX_QUESTION, MAX_TITLE = 200, 200      # characters
MAX_LISTED = 20             # commits of a repo, and files of a place. The rest is counted
HASH_LENGTH = 8
MAX_READ = 6_000            # characters of messages in a recap's request, beside the lines of the notes
MAX_RECAP, RECAP_TOKENS = 400, 200
RECAP_PROMPT = Path(__file__).with_name("recap_prompt.md").read_text(encoding="utf-8").strip()
LEFT_OUT = "\n[...]\n"
# The end of a sentence or a line, but not of "3.5", the "1." of a list or a usual short form. "No." is one only before
# a number. What comes next starts with no small letter, unless it is a file's name. Chinese and Japanese put no space
# after a sentence.
SHORT_FORMS = ("e\\.g", "i\\.e", "etc", "vs", "cf", "approx", "Dr", "Mr", "Mrs", "Ms", "Prof", "St")
SENTENCE_END = re.compile(
    "".join(rf"(?<!\b{form})" for form in SHORT_FORMS)
    + r"(?<!^\d)(?!(?<=\b[Nn]o)\.\s+\d)[.!?…][\"'”’)\]*_]*\s+(?=[^\sa-z]|(?!e\.g|i\.e)[\w./\\-]*\w\.[a-z])"
    r"|[。！？]\s*|\s*\n\s*", re.M)
# A whole sentence that only says that there is no next step. The prompt asks to leave it out, and small models write it.
NO_NEXT_STEP = re.compile(
    r"(?:[-*•]\s+|\d[.)]\s+)?(?:\*\*)?(?:there (?:is|are) no (?:next|further) steps?(?: (?:listed|given|mentioned))?"
    r"|no (?:next|further) steps?(?: (?:is|are) (?:listed|given|mentioned))?)(?: in (?:the|your) notes)?"
    r"(?:\*\*)?[.!]?(?:\*\*)?\s*", re.I)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
LAST_SECOND = 253_402_300_799       # of the year 9999, where Python's dates end


def left_off(store: Store, project_id: str) -> dict:
    """From chat.db alone. Looking at it changes nothing: it stays so until the next question in the project."""
    question, chat = store.last_question(project_id), None
    if question:
        chat = {"id": question["chat_id"], "title": store.chat_row(question["chat_id"])["title"],
                "message_id": question["id"], "question": shortened(question["content"], MAX_QUESTION),
                "at": question["created_at"]}
    lines = store.notes(project_id)["lines"]
    return {"since": chat and chat["at"], "chat": chat,
            **{heading: [line for line in lines if line["heading"] == heading] for heading in ("state", "steps")},
            "drafts": store.waiting_drafts(project_id)}


# -- what changed -----------------------------------------------------------------------


def commits_since(place: dict, data_dir: Path, since: str) -> tuple[list[dict], int]:
    """What came to the repo's HEAD since then, newest first, and how many more there are. Git is asked on the calling
    thread, and can take its time. Raises PlaceRefused."""
    folder = place_root(place, data_dir)
    if not _is_top(folder):         # or git would go on to a repo around it
        raise PlaceRefused("not_repo")
    if not _git(folder, "rev-parse", "--verify", "--quiet", "HEAD", fine=(0, 1)):
        return [], 0                # it has no commits
    second = _since_epoch(since) // timedelta(seconds=1)
    before = _head_before(folder, second)
    # By the reflog, since a pull brings commits with older dates. Without it, by their dates.
    which = [f"{before}..HEAD"] if before else [f"--max-age={second}", "HEAD"]
    # The repo's own log.showSignature would start the program that its gpg.program names.
    listed = _git(folder, "log", "-z", "--no-show-signature", f"--max-count={MAX_LISTED + 1}", "--encoding=UTF-8",
                  "--no-color", f"--abbrev={HASH_LENGTH}", "--format=%h %ct %s", *which, "--")
    commits = []
    for row in listed.decode("utf-8", "replace").split("\0")[:-1]:
        short, seconds, title = row.split(" ", 2)
        commits.append({"hash": short, "at": _moment(seconds), "title": tidy(title[:10 * MAX_TITLE], MAX_TITLE)})
    if len(commits) <= MAX_LISTED:
        return commits, 0
    count = int(_git(folder, "rev-list", "--count", *which, "--"))
    return commits[:MAX_LISTED], max(0, count - MAX_LISTED)      # a reset can have come between the two


def _head_before(folder: Path, second: int) -> str | None:
    """The commit HEAD was at just before this second, or None when the reflog does not go back that far. Git's own
    HEAD@{date} then takes the oldest entry, and says so only in a warning."""
    entries = _git(folder, "log", "-g", "-z", "--no-show-signature", "--no-color", "--date=unix", "--format=%gd %H",
                   "HEAD", "--")
    for entry in entries.decode("ascii", "replace").split("\0")[:-1]:       # newest first: HEAD@{1798804800} 1a2b...
        when, _, commit = entry.removeprefix("HEAD@{").partition("} ")
        if int(when) < second:
            return commit
    return None


def files_since(held: list[dict], place_id: str, since: str) -> tuple[list[str], int]:
    """Of the files in the index, those of this place that changed since then, newest first, and how many more."""
    since_ns = _since_epoch(since) // timedelta(microseconds=1) * 1000
    changed = sorted((-file["changed_ns"], file["path"]) for file in held
                     if file["place_id"] == place_id and file["changed_ns"] > since_ns)
    return [path for _, path in changed[:MAX_LISTED]], max(0, len(changed) - MAX_LISTED)


def _since_epoch(at: str) -> timedelta:
    return datetime.fromisoformat(at) - EPOCH


def _moment(seconds: str) -> str:
    """Git's time as the store writes times. A made-up commit can have any, or none."""
    second = min(int(seconds[:15]), LAST_SECOND) if seconds.isdecimal() else 0
    return (EPOCH + timedelta(seconds=second)).isoformat()


# -- the recap --------------------------------------------------------------------------


def recap_messages(said: list[dict], lines: list[dict]) -> list[dict]:
    """The request for the two sentences, from the last messages and lines of the notes. Each stands between lines
    with a mark that is new for every request, which no text in the chat can know."""
    mark = secrets.token_hex(MARK_BYTES)
    asked = [f"The last messages, each between two lines marked {mark}:"]
    for message, text in zip(said, _fitted([message["content"] for message in said])):
        who = "the person" if message["role"] == "user" else "the model"
        asked.append(f"=== {mark} {who} ===\n{text}\n=== {mark} end ===")
    if lines:
        asked.append(f"=== {mark} from the notes ===\n{as_read(lines)}\n=== {mark} end ===")
    asked.append("Write the two sentences.")
    return [{"role": "system", "content": RECAP_PROMPT}, {"role": "user", "content": "\n\n".join(asked)}]


def _fitted(texts: list[str]) -> list[str]:
    """The texts within MAX_READ together. Short ones leave their room to the others, and of those that are too long
    the middle goes: what matters stands before or after what was pasted."""
    room, fitted = MAX_READ, list(texts)
    for done, n in enumerate(sorted(range(len(texts)), key=lambda n: len(texts[n]))):
        share = room // (len(texts) - done)
        if len(texts[n]) > share:
            half = (share - len(LEFT_OUT)) // 2
            fitted[n] = texts[n][:half] + LEFT_OUT + texts[n][-half:]
        room -= len(fitted[n])
    return fitted


def recap_text(answer: str) -> str:
    """The first two sentences of what came back, or one when the second only says that there is no next step."""
    answer = answer.strip()
    ends = [*(end.end() for end in SENTENCE_END.finditer(answer)), len(answer), len(answer)]
    first, second = ends[:2]
    return shortened(answer[:first if NO_NEXT_STEP.fullmatch(answer, first, second) else second], MAX_RECAP)
