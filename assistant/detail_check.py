"""The referee's detail check: specific checkable details in a sentence must appear in the passages.

The agreed labelling rule ("middle", 2026-11-29) fails a sentence whose main point the source backs
when it adds a specific checkable fact the source lacks: a number or range, a version, a named
identifier, or a quoted phrase. Small models flip between waving such details through and failing
sentences over wording, so this part of the rule is code. A grounding checker judges the main
point; any detail listed by `missing` makes the verdict not_supported.

Not checked here, so left to the checker: named features or tools written as plain words ("Flash
Attention"), numbers written as words in the sentence ("two GPUs"), and whether a number in the
passages is about the same thing (a sentence's "24 GB" passes on a passage's "page 24"). Strict on
purpose: a version or a decimal must match as written, so "1.10" fails on "1.10.7" and "85" fails on
"85.2", and an identifier must not run on in the passage ("Qwen3" fails on "Qwen3.5"). A number with
a unit glued on ("8GB", "128k", "3.5x") is checked as its number, and k / M / B also match the
written-out value ("128k" passes on "128,000"). Markdown backslash escapes are dropped first, so
"Q4\\_K\\_M" in a page reads as "Q4_K_M"; a name that starts with a capital or has a digit before its first hyphen is kept
whole, so "Llama-3-8B" is one detail, not "Llama-3" and "8B", while "sub-8GB" is just "8GB"; a bracketed arXiv id ("[1509.05393]") is a
citation marker, not a detail. Quoted phrases lose edge punctuation ("approximate nearest neighbors,"
is the phrase without the comma) and match with the last word singular or plural ("semantic gap" /
"semantic gaps"; the -es form only for stems ending in s, x, z, ch or sh). A letter^digit exponent
is read like the digit glued on, so n^2, n² and n2 match each other. Bump DETAIL_CHECK_VERSION on any change: it is part
of the referee prompt hash.

Version 5 is opt-in (`missing(..., version=5)`; DETAIL_CHECK_VERSION stays 4, the frozen bench v1 rules).
It reads $...$ formulas in the sentence without their TeX commands and symbol subscripts, so "$F_m$" is
not an identifier while a name like "$top_k$" still is, and passes an identifier that the passages join to the sentence's next word ("F2 score" /
"F2-score" or "F2score").
"""
from __future__ import annotations

import re
import unicodedata

DETAIL_CHECK_VERSION = 4
DETAIL_CHECK_VERSIONS = (4, 5)

# [3], [1, 2], [4-6], and arXiv ids [1509.05393] or [2401.01234v2]
_CITATIONS = re.compile(r"\[\s*(?:\d+(?:\s*[,–-]\s*\d+)*|\d{4}\.\d{4,5}(?:v\d+)?)\s*\]")
_ESCAPES = re.compile(r"\\([!-/:-@\[-`{-~])")                 # markdown: Q4\_K\_M, 1\.5
_LEFTOVER_COMMAS = re.compile(r"(?:\s*,){2,}")                   # " , , , " left where citations were cut
_DASHES = re.compile(r"[‐-―−]")
_CARET_EXPONENT = re.compile(r"(?<=[A-Za-z])\^(?=\d)")          # n^2 reads as n2, like n² after NFKC
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}\b)")
_QUOTED = re.compile(r"[\"“”]([^\"“”]{3,120})[\"“”]")
# a token with a letter and a digit or underscore: Q4_K_M, bf16, GPT-4o, Qwen3.5, llama.cpp's -ngl stays out
_IDENTIFIER = re.compile(r"(?<![\w.])(?=[\w.\-]*[A-Za-z])(?=[\w.\-]*[\d_])[A-Za-z0-9][\w\-]*(?:\.[\w\-]+)*")
_NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)*")
# a number with a unit or multiplier glued on: 8GB, 128k, 7B, 3.5x, 200ms (checked as its number)
_UNIT = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(k|K|M|B|bn|GB|MB|TB|GiB|MiB|KB|kB|x|ms|s|h|GHz|MHz|W|nm)(?![\w])")
_MULTIPLIERS = {"k": 1_000, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000, "bn": 1_000_000_000}
_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
          "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
          "twenty": "20", "hundred": "100", "thousand": "1000"}
_WORD_RE = re.compile(r"\b(" + "|".join(_WORDS) + r")\b", re.I)
# version 5: $...$ or $$...$$ with no space just inside; a "$" before a digit does not close a span
_FORMULA = re.compile(r"\$\$?(?!\s)([^$]+)(?<!\s)\$\$?(?!\d)")
_TEX_COMMAND = re.compile(r"\\[A-Za-z]+")
# the subscript of a symbol (a lone letter, a TeX command, "}" or ")"), not the "_" inside a name like GPT_4
_SUBSCRIPT = re.compile(r"((?<![A-Za-z0-9_])[A-Za-z]|\\[A-Za-z]+|[})])"
                        r"_(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\[A-Za-z]+|\d+(?:\.\d+)+|[A-Za-z0-9]+)")


def _normal(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _ESCAPES.sub(r"\1", text)
    text = _DASHES.sub("-", text)
    text = _CARET_EXPONENT.sub("", text)
    return _THOUSANDS.sub("", text)


def clean_sentence(sentence: str) -> str:
    """The sentence without citation markers and the comma runs they leave behind."""
    return " ".join(_clean(sentence).split())


def _clean(sentence: str) -> str:
    sentence = _CITATIONS.sub(" ", _normal(sentence))
    return _LEFTOVER_COMMAS.sub(" ", sentence)


def _plain_formula(match: re.Match) -> str:
    """A formula without its symbol subscripts and TeX commands; any other $...$ span as it was."""
    span = match.group(1)
    if not re.search(r"[A-Za-z=_\\]", span) or re.search(r"[A-Za-z]{4}", _TEX_COMMAND.sub(" ", span)):
        return match.group(0)
    return _TEX_COMMAND.sub(" ", _SUBSCRIPT.sub(r"\1", span))


def _joined_to_next_word(item: str, sentence: str, passages: str) -> bool:
    """`item` and the sentence's next word, written together or with a space or hyphen in the passages."""
    start = r"(?<![\w.\-])" + re.escape(item.lower())
    return any(re.search(start + r"[\s\-]?" + word + r"(?![\w]|[.\-]\w)", passages) is not None
               for word in re.findall(start + r"[\s\-]+([a-z][a-z0-9]*)", sentence.lower()))


def _squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def _is_name(token: str) -> bool:
    # a lowercase-word prefix ("sub-8GB", "up-to-8GB") is prose, not part of a name: leave it to the unit pass
    first = token.split("-")[0]
    return token[0].isalpha() and (first[0].isupper() or not first.isalpha())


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
        add(match.group(1).strip(" \t,.;:!?"))
    rest = _QUOTED.sub(" ", text)
    # names first, so a size inside one ("Llama-3-8B") is not cut out as a unit
    for match in _IDENTIFIER.finditer(rest):
        if _is_name(match.group(0)):
            add(match.group(0))
    rest = _IDENTIFIER.sub(lambda m: " " if _is_name(m.group(0)) else m.group(0), rest)
    for match in _UNIT.finditer(rest):
        add(match.group(0))
    rest = _UNIT.sub(" ", rest)
    for match in _IDENTIFIER.finditer(rest):
        add(match.group(0))
    rest = _IDENTIFIER.sub(" ", rest)
    for match in _NUMBER.finditer(rest):
        add(match.group(0))
    return found


def _has_number(number: str, passages: str) -> bool:
    """`number` as a whole number in the passages; "3.50" also matches "3.5" and the other way round."""
    forms = {number}
    if "." in number and number.count(".") == 1:
        trimmed = number.rstrip("0").rstrip(".")
        forms |= {trimmed, trimmed + "0"} if "." in trimmed else {trimmed}
    return any(re.search(r"(?<![\d.])" + re.escape(form) + r"(?:0*)(?![\d]|\.\d)", passages) is not None
               if "." in form else
               re.search(r"(?<![\d.])" + re.escape(form) + r"(?![\d]|\.\d)", passages) is not None
               for form in forms)


def _has_unit_number(item: str, passages: str) -> bool:
    match = _UNIT.fullmatch(item)
    value, unit = match.group(1), match.group(2)
    if _has_number(value, passages):
        return True
    factor = _MULTIPLIERS.get(unit)
    if factor:
        whole = float(value) * factor
        if whole.is_integer() and _has_number(str(int(whole)), passages):
            return True
    return False


def _words(text: str) -> str:
    return " " + " ".join(re.findall(r"[a-z0-9]+", text.lower())) + " "


def _plural_variants(phrase: str) -> list[str]:
    """The phrase's words, and the same with the last word's simple English -s / -es plural added or
    removed ("semantic gap" / "semantic gaps", "K-quants" / "K-quant")."""
    tokens = re.findall(r"[a-z0-9]+", phrase.lower())
    if not tokens:
        return [_words(phrase)]
    head, last = tokens[:-1], tokens[-1]
    lasts = {last, last + "s", last + "es"}
    if len(last) > 3 and last.endswith("s") and not last.endswith("ss"):
        lasts.add(last[:-1])
        if last.endswith("es") and len(last) > 4 and re.search(r"(?:[sxz]|ch|sh)$", last[:-2]):
            lasts.add(last[:-2])
    return [" " + " ".join(head + [form]) + " " for form in sorted(lasts)]


def missing(sentence: str, passages: list[str] | str, version: int = DETAIL_CHECK_VERSION) -> list[str]:
    """The details of `sentence` that the passages don't contain. Numbers match as whole numbers
    (also when the passage spells out zero to twelve, twenty, hundred or thousand); identifiers
    match ignoring case; quoted phrases match ignoring spacing, punctuation and a singular/plural last word.
    `version` is one of DETAIL_CHECK_VERSIONS."""
    if version not in DETAIL_CHECK_VERSIONS:
        raise ValueError(f"unknown detail check version: {version}")
    if version >= 5:
        sentence = _FORMULA.sub(_plain_formula, _clean(sentence))
    text = _normal(passages if isinstance(passages, str) else "\n".join(passages))
    with_digits = _WORD_RE.sub(lambda m: _WORDS[m.group(1).lower()], text)
    lowered, words = text.lower(), _words(text)
    absent = []
    for item in details(sentence):
        if _NUMBER.fullmatch(item):
            ok = _has_number(item, text) or _has_number(item, with_digits)
        elif _UNIT.fullmatch(item):
            ok = _has_unit_number(item, text) or _has_unit_number(item, with_digits)
        elif _IDENTIFIER.fullmatch(item):
            # as written (case aside), or with its punctuation dropped ("GPT4o" for "GPT-4o"), but never
            # running on into a longer name: "Qwen3" is not "Qwen3.5", "GPT-4o" is not "GPT-4o-mini"
            end = r"(?![\w]|[.\-]\w)"
            ok = re.search(r"(?<![\w.\-])" + re.escape(item.lower()) + end, lowered) is not None
            if not ok and len(_squash(item)) >= 4:
                loose = r"[^a-z0-9]?".join(re.escape(c) for c in _squash(item))
                ok = re.search(r"(?<![a-z0-9.\-])" + loose + end, lowered) is not None
            if not ok and version >= 5:
                ok = _joined_to_next_word(item, _clean(sentence), lowered)
        else:
            ok = any(variant in words for variant in _plural_variants(item))
        if not ok:
            absent.append(item)
    return absent
