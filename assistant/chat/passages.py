"""A file's text cut into the numbered passages that the word index stores and the model reads.

The numbers are what an editor shows, so that a source can be looked up. Passages share no text, and all
that is not blank is in one of them.
"""
from __future__ import annotations

import html.parser
import json
import re
from bisect import bisect_right
from dataclasses import dataclass, replace
from itertools import accumulate
from pathlib import PurePath

TARGET, MOST = 1500, 3000       # the characters a passage aims at, and may not pass
TITLE, PATH = 120, 300          # the characters of a heading, and of the path of them, that a passage repeats
NEWLINE = re.compile(r"\r\n|\r|\n")     # not str.splitlines, which also breaks where an editor does not
HEADING = re.compile(r" {0,3}(#{1,6})(?:\s+|$)(.*)")
FENCE = re.compile(r"\s*(`{3,}|~{3,})(.*)")
DEFINITION = re.compile(r"(?:async\s+def|def|class)\s")
# Tags that may stand within a word. Any other leaves a space, or the cells of a table would run together.
WITHIN_A_WORD = {"a", "abbr", "b", "code", "em", "i", "mark", "s", "small", "span", "strong", "sub", "sup", "u"}
# A newline written as a character reference would move the text after it down a line.
NEWLINE_REFERENCE = re.compile(r"&(?:#0*1[03](?!\d)|#[xX]0*[aAdD](?![0-9a-fA-F])|NewLine(?=;));?")


@dataclass(frozen=True)
class Passage:
    text: str
    first_line: int             # for a notebook, the number of the cell
    last_line: int
    heading: str = ""
    page: int | None = None


def read_text(data: bytes) -> str | None:
    """The text of a file, or None for a binary file."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return data.decode("utf-16")
        except UnicodeDecodeError:
            pass
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def cut(name: str, text: str) -> list[Passage]:
    """The passages of a file, cut where its kind of file, told by its name, has its seams."""
    ending = PurePath(name).suffix.lower()
    if ending == ".ipynb":
        cells = _cells(text)
        if cells is not None:
            return _cut_notebook(cells)
    lines = NEWLINE.split(text)
    if ending in (".html", ".htm"):
        lines = _without_tags(lines)
    if ending in (".md", ".markdown"):
        return _cut_markdown(lines)
    seams = [_definitions(lines)] if ending in (".py", ".pyi") else []
    return _cut(lines, [*seams, *_paragraphs(lines)])


def counts_cells(name: str, text: str) -> bool:
    """Whether the numbers of this file's passages are a notebook's cells rather than lines."""
    return PurePath(name).suffix.lower() == ".ipynb" and _cells(text) is not None


def cut_pages(pages: list[str]) -> list[Passage]:
    """The passages of a PDF. None spans two pages, and lines count from 1 on each."""
    return [replace(passage, page=number) for number, page in enumerate(pages, 1) for passage in cut("", page)]


def _cut(lines: list[str], seams: list, heading: str = "", numbers=None, body: int = 0) -> list[Passage]:
    """Cuts at the first kind of seam, and at the next kinds only what is still too long, then puts
    neighbours together up to TARGET. `numbers` holds what to call each line, if not its place. The lines
    before `body` are headings, which are not left as a passage of their own."""
    numbers = numbers or range(1, len(lines) + 1)
    text = "\n".join(lines)
    starts = list(accumulate((len(line) + 1 for line in lines), initial=0))[:-1]
    lead = starts[body] if body else 0
    most = MOST - lead if lead < TARGET else MOST       # so the first part of the body fits beside the headings
    spans: list[list[int]] = []
    for start, end in _split(lines, starts, 0, len(lines), seams, most):
        if spans and end - spans[-1][0] <= (MOST if spans[-1][1] <= lead else TARGET):
            spans[-1][1] = end
        else:
            spans.append([start, end])
    return [Passage(text[start:end], numbers[bisect_right(starts, start) - 1],
                    numbers[bisect_right(starts, end - 1) - 1], heading) for start, end in spans]


def _split(lines: list[str], starts: list[int], first: int, last: int, seams: list, most: int):
    """Where in the joined text the parts of lines[first:last] start and end, blank lines around them left out."""
    cuts = [first, *(i for i in range(first + 1, last) if i in seams[0]), last]
    for top, end in zip(cuts, cuts[1:]):
        bottom = end
        while top < bottom and not lines[top].strip():
            top += 1
        while top < bottom and not lines[bottom - 1].strip():
            bottom -= 1
        if top == bottom:
            continue
        start, stop = starts[top], starts[bottom - 1] + len(lines[bottom - 1])
        if stop - start <= most:
            yield start, stop
        elif len(seams) > 1:
            yield from _split(lines, starts, top, bottom, seams[1:], most)
        else:           # one line, since the last seams are all the lines
            yield from _split_line(lines[top], start)


def _split_line(line: str, start: int):
    """A line too long for one passage, cut after a space where one is near enough."""
    done = 0
    while done < len(line):
        end = done + TARGET
        if end < len(line):
            end = line.rfind(" ", done + TARGET // 2, end) + 1 or end
        piece = line[done:end]
        if piece.strip():
            yield start + done, start + done + len(piece)
        done += len(piece)


def _paragraphs(lines: list[str]) -> list:
    """The seams of any text: after blank lines, then between any two lines."""
    after_blank = {i for i in range(1, len(lines)) if lines[i].strip() and not lines[i - 1].strip()}
    return [after_blank, range(len(lines))]


def _definitions(lines: list[str]) -> set[int]:
    """Where a function or class at the left edge starts, with its decorators. A left-edge "@" can also stand
    in a docstring, so what follows one must go on like a decorator."""
    found, decorated, depth = set(), False, 0       # depth: the brackets a decorator has left open
    for i, line in enumerate(lines):
        definition = DEFINITION.match(line)
        code = line.strip() and not line.lstrip().startswith("#")
        starts = definition or line.startswith("@")
        if depth > 0 and starts:        # neither can stand in brackets, so those were no decorator's
            decorated, depth = False, 0
        elif depth <= 0 and code and not starts:
            decorated = False
        if starts and not decorated:
            found.add(i)
            decorated = True
        if definition:
            decorated = False
        if not decorated:
            depth = 0
        elif code:
            depth += sum(map(line.count, "([{")) - sum(map(line.count, ")]}"))
    return found


def _cut_markdown(lines: list[str]) -> list[Passage]:
    """Cuts at headings first, and gives each passage the path of headings above it."""
    sections = [[0, "", None]]      # where each starts, its path, and the line of its last heading
    above: list[tuple[int, str]] = []
    fence = ""                  # the marks that opened the block we are in
    for i, line in enumerate(lines):
        mark = FENCE.match(line)
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                fence = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            fence = mark[1]
        elif heading := HEADING.match(line):
            level = len(heading[1])
            title = re.sub(r"(^|\s)#+\s*$", "", heading[2]).strip()[:TITLE]
            above = [*(one for one in above if one[0] < level), (level, title)]
            path = " > ".join(title for _, title in above if title)[:PATH]
            headed = sections[-1][2]
            if headed is not None and not any(one.strip() for one in lines[headed + 1:i]):
                sections[-1][1:] = path, i      # no text under that heading: one section with this
            else:
                sections.append([i, path, i])
    passages = []
    for (first, path, headed), (last, *_) in zip(sections, [*sections[1:], [len(lines)]]):
        section = lines[first:last]
        under = range(headed - first + 1, len(section)) if headed is not None else ()
        body = next((i for i in under if section[i].strip()), 0)
        passages += _cut(section, _paragraphs(section), path, range(first + 1, last + 1), body)
    return passages


def _cells(text: str) -> list[tuple[int, str]] | None:
    """The number and source of each code and Markdown cell, or None for a damaged notebook."""
    try:
        found = []
        for number, cell in enumerate(json.loads(text)["cells"], 1):
            if cell["cell_type"] in ("code", "markdown"):
                source = cell["source"]
                if not isinstance(source, (str, list)):
                    return None
                source = "".join(source)        # raises TypeError for a list of other things
                # JSON can name half of a character pair, which the database would not take.
                found.append((number, source.encode("utf-8", "replace").decode("utf-8")))
        return found
    except (ValueError, KeyError, TypeError, RecursionError):
        return None


def _cut_notebook(cells: list[tuple[int, str]]) -> list[Passage]:
    lines, numbers, firsts = [], [], set()
    for number, source in cells:
        firsts.add(len(lines))
        new = NEWLINE.split(source.rstrip("\r\n"))
        lines += new
        numbers += [number] * len(new)
    return _cut(lines, [firsts, *_paragraphs(lines)], numbers=numbers) if lines else []


class _Text(html.parser.HTMLParser):
    """The text of a page, each piece kept on the line of the source it stands on."""

    def __init__(self, count: int) -> None:
        super().__init__()
        self.lines: list[list[str]] = [[] for _ in range(count)]
        self.hidden = False     # inside a script or style
        self.opened = (1, 0)    # where the last start tag stands

    def handle_starttag(self, tag: str, attrs: list) -> None:
        self.opened = self.getpos()
        self.hidden = tag in ("script", "style")
        self._space(tag)

    def handle_endtag(self, tag: str) -> None:
        self.hidden = False
        self._space(tag)

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            for line, part in enumerate(data.split("\n"), self.getpos()[0] - 1):
                self.lines[line].append(part)

    def _space(self, tag: str) -> None:
        if tag not in WITHIN_A_WORD:
            self.lines[self.getpos()[0] - 1].append(" ")


def _without_tags(lines: list[str]) -> list[str]:
    """The lines of an HTML file without tags, scripts and styles. Where a page breaks off within a tag, comment
    or script, HTMLParser would drop all that follows, so the rest stays as it is."""
    page = NEWLINE_REFERENCE.sub(" ", "\n".join(lines))
    try:
        parser = _Text(len(lines))
        parser.feed(page)
        broken = None       # where the part that was never finished starts
        if parser.cdata_elem:       # in a script, or another element whose text holds no tags
            line, column = parser.opened
            broken = sum(len(one) + 1 for one in page.split("\n")[:line - 1]) + column
        elif parser.rawdata.startswith("<"):        # what feed() could not finish
            broken = len(page) - len(parser.rawdata)
        if broken is not None:      # not close(), which differs between versions of Python in what it drops
            parser = _Text(len(lines))
            parser.feed(page[:broken])
        parser.close()
    except AssertionError:      # how HTMLParser gives up on some broken declarations
        return lines
    if broken is not None:
        for line, part in enumerate(page[broken:].split("\n"), page.count("\n", 0, broken)):
            parser.lines[line].append(part)
    return ["".join(parts).strip() for parts in parser.lines]
