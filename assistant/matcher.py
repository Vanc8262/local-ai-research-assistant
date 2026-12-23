"""Fact matching for the bench's expected terms: v1 is evaluate.fact_pattern, v2 is opt-in.

v1 (the default) only ever answers "exact", through fact_pattern itself, so it cannot drift from the
frozen bench v1 scoring. v2 adds, in this order: normalization (case, NFKC, dashes and underscores,
thousands separators, number words), plural forms, and a small verb-form fallback. Each match says
which step found it (kind), so a score can be audited. Standard library only.
Known limits: fullwidth comma/underscore separators are not folded (the separator step runs before NFKC);
underscores fold to spaces, so SQL names like ROW_NUMBER can match plain English "row number" (a v2 false-positive class).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

MATCHER_VERSIONS = (1, 2)
MATCHER_VERSION_DEFAULT = 1

NUMBER_WORDS = {word: str(number) for number, word in enumerate(
    "two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split(), start=2)}   # "one" is left out: it is usually a pronoun
_NUMBER_WORD = re.compile(r"(?<!\w)(" + "|".join(NUMBER_WORDS) + r")(?!\w)")
# Not a plain space ("chapter 3 100 tokens") and not after a decimal point ("0.123,456").
_THOUSANDS = re.compile(r"(?<!\d)(?<!\d\.)(\d{1,3})((?:[,\u00a0\u2009\u202f_]\d{3})+)(?!\d)")
_DASHES = re.compile("[-_\u2010-\u2015\u2212]")
_SNIPPET = 60

IRREGULAR = (("index", "indices"), ("index", "indexes"), ("matrix", "matrices"), ("vertex", "vertices"),
             ("analysis", "analyses"), ("criterion", "criteria"), ("child", "children"), ("mouse", "mice"),
             ("datum", "data"), ("hypothesis", "hypotheses"), ("axis", "axes"))
_IRREGULAR: dict[str, set[str]] = {}
for _a, _b in IRREGULAR:
    _IRREGULAR.setdefault(_a, set()).add(_b)
    _IRREGULAR.setdefault(_b, set()).add(_a)


@dataclass(frozen=True)
class Match:
    term: str
    kind: str      # "exact", "normalized", "plural", "number_word" or "lemma"
    snippet: str


def normalize(text: str, numbers: bool = True) -> str:
    """The v2 text form. numbers=False skips the number-word step (to tell "normalized" from "number_word")."""
    text = _THOUSANDS.sub(lambda m: m.group(1) + re.sub(r"\D", "", m.group(2)), text)   # before NFKC turns U+202F into " "
    text = unicodedata.normalize("NFKC", text).casefold()
    text = _DASHES.sub(" ", text)
    if numbers:
        text = _NUMBER_WORD.sub(lambda m: NUMBER_WORDS[m.group(1)], text)
    return " ".join(text.split())


def word_forms(word: str) -> set[str]:
    """The word and its plural or singular spellings."""
    forms = {word}
    if len(word) < 3 or any(c.isdigit() for c in word):
        return forms
    forms |= {word + "s", word + "es"}
    if word.endswith("y") and word[-2] not in "aeiou":
        forms.add(word[:-1] + "ies")
    if word.endswith("ies") and len(word) >= 6:   # a stem of at least 3 letters: "yes" is not "y"
        forms.add(word[:-3] + "y")
    if word.endswith("es") and len(word) >= 5:
        forms.add(word[:-2])
    if word.endswith("s") and len(word) >= 4:
        forms.add(word[:-1])
    return forms | _IRREGULAR.get(word, set())


def verb_forms(word: str) -> set[str]:
    """The word and a few verb spellings (a lemma fallback, not a stemmer)."""
    forms = {word}
    if len(word) < 4 or any(c.isdigit() for c in word):
        return forms
    forms |= {word + "ed", word + "ing"}
    if word.endswith("e"):
        forms |= {word + "d", word[:-1] + "ing"}
    if word.endswith("ing") and len(word) >= 7:   # a stem of at least 4 letters: "string" is not "str"
        forms |= {word[:-3], word[:-3] + "e"}
    if word.endswith("ed") and len(word) > 4:
        forms |= {word[:-2], word[:-2] + "e", word[:-1]}
    return forms


def _boundaries(body: str) -> re.Pattern:
    return re.compile(rf"(?<!\w){body}(?!\w)")


def _form_pattern(words: list[str], forms) -> re.Pattern:
    parts = ["(?:" + "|".join(re.escape(f) for f in sorted(forms(word), key=lambda f: (-len(f), f))) + ")"
             for word in words]
    return _boundaries(r"\s+".join(parts))


def _window(text: str, start: int, end: int) -> str:
    start = max(0, start - max(0, _SNIPPET - (end - start)) // 2)
    return " ".join(text[start:start + _SNIPPET].split())


def _snippet(found: re.Match, original: str, normalized: str) -> str:
    """Up to 60 characters of the original text around the match, else of the normalized text."""
    words = found.group(0).split()
    if words:
        sep = r"[\s_\-\u2010-\u2015\u2212]+"
        located = re.search(r"(?<!\w)" + sep.join(re.escape(w) for w in words) + r"(?!\w)", original, re.IGNORECASE)
        if located:
            return _window(original, located.start(), located.end())
    return _window(normalized, found.start(), found.end())


def match(term: str, text: str, version: int = MATCHER_VERSION_DEFAULT) -> Match | None:
    """How `term` is found in `text` under the matcher `version`, or None."""
    if version not in MATCHER_VERSIONS:
        raise ValueError(f"matcher version must be one of {MATCHER_VERSIONS}, not {version!r}")
    from .evaluate import fact_pattern   # here, because evaluate imports this module
    found = fact_pattern(term).search(text)
    if found:
        return Match(term, "exact", _window(text, found.start(), found.end()))
    if version == 1:
        return None
    ntext, nterm = normalize(text), normalize(term)
    if not nterm:
        return None
    plain_text, plain_term = normalize(text, numbers=False), normalize(term, numbers=False)
    if plain_term:
        found = _boundaries(re.escape(plain_term) + "s?").search(plain_text)
        if found:
            return Match(term, "normalized", _snippet(found, text, plain_text))
    found = _boundaries(re.escape(nterm) + "s?").search(ntext)
    if found:
        return Match(term, "number_word", _snippet(found, text, ntext))
    words = nterm.split()
    # A hit that needs a number word AND a plural or lemma form is reported as plural/lemma, not number_word.
    found = _form_pattern(words, word_forms).search(ntext)
    if found:
        return Match(term, "plural", _snippet(found, text, ntext))
    found = _form_pattern(words, lambda w: word_forms(w) | verb_forms(w)).search(ntext)
    if found:
        return Match(term, "lemma", _snippet(found, text, ntext))
    return None


def group_hit(group, texts, version: int = MATCHER_VERSION_DEFAULT) -> Match | None:
    """The first match of the group's terms, in order, over each text; None when no term is found."""
    for term in group:
        for text in texts:
            hit = match(term, text, version)
            if hit:
                return hit
    return None
