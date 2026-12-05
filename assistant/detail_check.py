"""The referee's detail check: specific checkable details in a sentence must appear in the passages.

The agreed labelling rule ("middle", 2026-11-29) fails a sentence whose main point the source backs
when it adds a specific checkable fact the source lacks: a number or range, a version, a named
identifier, or a quoted phrase. Small models flip between waving such details through and failing
sentences over wording, so this part of the rule is code. A grounding checker judges the main
point; any detail listed by `missing` makes the verdict not_supported.

Not checked here: named features or tools written as plain words ("Flash Attention"). That part of
the rule stays with the checker. Bump DETAIL_CHECK_VERSION on any change: it is part of the
referee prompt hash.
"""
from __future__ import annotations

import re
import unicodedata

DETAIL_CHECK_VERSION = 1

_CITATIONS = re.compile(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]")     # [3], [1, 2], [4-6]
_LEFTOVER_COMMAS = re.compile(r"(?:\s*,){2,}")                   # " , , , " left where citations were cut
_DASHES = re.compile(r"[‐-―−]")
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}\b)")
_QUOTED = re.compile(r"[\"“”]([^\"“”]{3,120})[\"“”]")
# a token with a letter and a digit or underscore: Q4_K_M, bf16, GPT-4o, Qwen3.5, llama.cpp's -ngl stays out
_IDENTIFIER = re.compile(r"(?<![\w.])(?=[\w.\-]*[A-Za-z])(?=[\w.\-]*[\d_])[A-Za-z0-9][\w\-]*(?:\.[\w\-]+)*")
_NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)*")
_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
          "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
          "twenty": "20", "hundred": "100", "thousand": "1000"}
_WORD_RE = re.compile(r"\b(" + "|".join(_WORDS) + r")\b", re.I)


def _normal(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _DASHES.sub("-", text)
    return _THOUSANDS.sub("", text)


def clean_sentence(sentence: str) -> str:
    """The sentence without citation markers and the comma runs they leave behind."""
    return " ".join(_clean(sentence).split())


def _clean(sentence: str) -> str:
    sentence = _CITATIONS.sub(" ", _normal(sentence))
    return _LEFTOVER_COMMAS.sub(" ", sentence)


def _squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def details(sentence: str) -> list[str]:
    """The sentence's checkable details, in order, without repeats: quoted phrases, identifiers
    (letters with digits or underscores), then the numbers and versions outside those."""
    text = _clean(sentence)
    found: list[str] = []

    def add(item: str) -> None:
        item = item.strip().rstrip(".-")
        if item and item not in found:
            found.append(item)

    for match in _QUOTED.finditer(text):
        add(match.group(1))
    rest = _QUOTED.sub(" ", text)
    for match in _IDENTIFIER.finditer(rest):
        add(match.group(0))
    rest = _IDENTIFIER.sub(" ", rest)
    for match in _NUMBER.finditer(rest):
        add(match.group(0))
    return found


def _has_number(number: str, passages: str) -> bool:
    return re.search(r"(?<![\d.])" + re.escape(number) + r"(?![\d]|\.\d)", passages) is not None


def missing(sentence: str, passages: list[str] | str) -> list[str]:
    """The details of `sentence` that the passages don't contain. Numbers match as whole numbers
    (also when the passage spells out zero to twelve, twenty, hundred or thousand); identifiers
    match ignoring case; quoted phrases match ignoring spacing and punctuation."""
    text = _normal(passages if isinstance(passages, str) else "\n".join(passages))
    with_digits = _WORD_RE.sub(lambda m: _WORDS[m.group(1).lower()], text)
    lowered, squashed = text.lower(), _squash(text)
    absent = []
    for item in details(sentence):
        if _NUMBER.fullmatch(item):
            ok = _has_number(item, text) or _has_number(item, with_digits)
        elif _IDENTIFIER.fullmatch(item):
            ok = re.search(r"(?<![\w])" + re.escape(item.lower()) + r"(?![\w])", lowered) is not None \
                or (_squash(item) != "" and _squash(item) in squashed and len(_squash(item)) >= 4)
        else:
            ok = _squash(item) in squashed
        if not ok:
            absent.append(item)
    return absent
