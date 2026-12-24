"""Text helpers shared by the verifier and the search layers: page text from HTML, and the
passages of a text that share most words with a claim or query.

This module imports nothing from the assistant package, so web_pages.py can use it inside
LDR's venv (see ldr_runner.py) without pulling in the gateway or the model client.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

STOPWORDS = set("""the and for with that this from into over than then they them their there these those
which while where when what about also have has had been being were will would could should can
such more most many much some other only just each both very like using used uses new""".split())
PASSAGE_CHARS, PASSAGE_STEP, PASSAGES = 700, 500, 3


class _Text(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "svg"}

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    parser = _Text()
    parser.feed(html)
    return " ".join(" ".join(parser.parts).split())


def keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9][a-z0-9.+_-]{2,}", text.lower()) if w not in STOPWORDS}


def passage_starts(claim: str, source: str, count: int = PASSAGES,
                   whole: int = 2 * PASSAGE_CHARS) -> list[int] | None:
    """Where best_passages' windows start, best first; None when the source is passed whole (it has
    at most `whole` characters)."""
    if len(source) <= whole:
        return None
    words = keywords(claim)
    starts = list(range(0, len(source) - PASSAGE_CHARS, PASSAGE_STEP)) + [len(source) - PASSAGE_CHARS]
    scored = sorted(starts, key=lambda s: sum(word in source[s:s + PASSAGE_CHARS].lower() for word in words),
                    reverse=True)
    return scored[:count]


def best_passages(claim: str, source: str, count: int = PASSAGES) -> list[str]:
    """The windows of the source that share most words with the claim. A source that fits
    in two windows, such as a ~1,000-character codex chunk, is passed whole."""
    starts = passage_starts(claim, source, count)
    if starts is None:
        return [source]
    return [source[start:start + PASSAGE_CHARS] for start in starts]   # the last one reaches the end


# ---- markdown pipe tables (the referee's passages; the research pipeline does not use this) ----

# Version 1: a pipe table (a header row, a separator row of 2+ dashed cells, then rows of the same
# cell count) is put one row per line, also when page text flattened it onto one line.
TABLE_ROWS_VERSION = 1
_SEPARATOR = re.compile(r"\|(?:[ \t]*:?-{3,}:?[ \t]*\|){2,}")


def _row_end(text: str, start: int, cells: int) -> int | None:
    """The index just past a row of `cells` cells that opens with the "|" at start, or None when the
    text runs out or a line ends first."""
    pos = start
    for _ in range(cells):
        pos = text.find("|", pos + 1)
        if pos == -1 or "\n" in text[start:pos]:
            return None
        while text.count("`", start, pos) % 2:   # a code span's pipe is not a cell break: go on to the next
            pos = text.find("|", pos + 1)
            if pos == -1 or "\n" in text[start:pos]:
                return None
    return pos + 1


def _skip_space(text: str, pos: int) -> int:
    while pos < len(text) and text[pos] in " \t\r\n":
        pos += 1
    return pos


def _tables(text: str) -> list[tuple[int, int, list[tuple[int, int]]]]:
    """Each pipe table as (header start, header end, rows), rows being (start, end) spans from the
    header row on, in order and not overlapping. A row has the separator's cell count; rows stop at
    the first span that is not such a row, or where the next table's header row begins."""
    heads = []
    for sep in _SEPARATOR.finditer(text):
        cells = sep.group().count("|") - 1
        before = text[:sep.start()].rstrip(" \t\r\n")
        if not before.endswith("|"):
            continue
        header_end, pos = len(before), len(before) - 1
        for _ in range(cells):
            pos = before.rfind("|", 0, pos)
            if pos == -1 or "\n" in before[pos:header_end]:
                break
        else:
            if not heads or pos >= heads[-1][3].end():
                heads.append((pos, header_end, cells, sep))
    found = []
    for n, (start, header_end, cells, sep) in enumerate(heads):
        limit = heads[n + 1][0] if n + 1 < len(heads) else len(text)
        rows = [(start, header_end), (sep.start(), sep.end())]
        nxt = _skip_space(text, sep.end())
        while nxt < limit and text[nxt] == "|":
            end = _row_end(text, nxt, cells)
            if end is None or end > limit:
                break
            rows.append((nxt, end))
            nxt = _skip_space(text, end)
        found.append((start, header_end, rows))
    return found


def table_rows(text: str) -> tuple[str, list[tuple[int, int, int]]]:
    """The text with every pipe table one row per line (prose before and after on lines of its own),
    and each table's (start, header row end, end) in the new text. The spaces between rows (page
    text flattens newlines to one space) become the line breaks, so a flattened table keeps its
    length; a break that already holds a newline is kept as it is."""
    tables = _tables(text)
    gaps: set[tuple[int, int]] = set()
    for rows in (rows for _, _, rows in tables):
        start, end = rows[0][0], rows[-1][1]
        if text[:start].strip():
            gaps.add((len(text[:start].rstrip(" \t\r\n")), start))
        gaps.update((rows[n - 1][1], rows[n][0]) for n in range(1, len(rows)))
        if text[end:].strip():
            gaps.add((end, len(text) - len(text[end:].lstrip(" \t\r\n"))))
    out, last, shifts = [], 0, []
    for i, j in sorted(gaps):
        space = text[i:j]
        line = space if "\n" in space else "\n" + space[1:]
        out += [text[last:i], line]
        shifts.append((i, j, len(line) - len(space)))
        last = j
    out.append(text[last:])

    def moved(pos: int, opens: bool) -> int:
        """pos in the new text; a span's start follows a line break put in right at it, its end doesn't."""
        return pos + sum(delta for i, j, delta in shifts if (j <= pos if opens else i < pos))
    return "".join(out), [(moved(rows[0][0], True), moved(header_end, False), moved(rows[-1][1], False))
                          for _, header_end, rows in tables]


def table_passages(text: str, tables: list[tuple[int, int, int]], starts: list[int], chars: int) -> list[str]:
    """The windows of a table_rows text at these starts; a window that starts inside a table, past
    the start of its header row, gets that header row and a newline put in front."""
    passages = []
    for start in starts:
        window = text[start:start + chars]
        for table_start, header_end, end in tables:
            if table_start < start < end:
                window = text[table_start:header_end] + "\n" + window
                break
        passages.append(window)
    return passages
