"""Finds keys and passwords in a text, before it may leave the PC.

When in doubt it finds one: that keeps a text here, while a miss sends a secret away. Every pattern has a bound on
each of its repeats, so a long text takes time in step with its length, whatever is in it.
"""
from __future__ import annotations

import os
import re
from collections.abc import Iterable, Iterator, Mapping

ENV_NAMES = ("KEY", "TOKEN", "SECRET", "PASSWORD")
NO_SECRET = re.compile(r"GIT_CONFIG_KEY_\d+")        # the name of a git setting, such as safe.directory
ENV_CHARS = 12          # a shorter value is found in ordinary text too
VALUE_CHARS = 128       # how much of a value is looked at
STEP = 65_536           # a long text is searched in pieces, because a search lets no other thread run until it ends
OVERLAP = 1024           # more than any pattern can match, so that a key at the end of a piece is found whole

# Not inside a longer word, but also right after a line break written out as \n, or after %3D in an address.
_START = r"(?:(?<![A-Za-z0-9])|(?<=\\[nrt])|(?<=%[0-9A-Fa-f]{2}))"
_KNOWN = re.compile(_START + "(?:" + "|".join((
    r"(?:AKIA|ASIA)[A-Z0-9]{16}",                                       # AWS
    r"gh[opsur]_[A-Za-z0-9]{36}", r"github_pat_[A-Za-z0-9_]{22}",       # GitHub
    r"glpat-[\w-]{20}", r"npm_[A-Za-z0-9]{36}",                         # GitLab, npm
    r"AIza[\w-]{35}", r"AQ\.[\w-]{30}", r"GOCSPX-[\w-]{28}", r"ya29\.[\w-]{20}",       # Google
    r"xox[a-z]-[A-Za-z0-9-]{10}", r"xapp-[0-9]-[A-Za-z0-9-]{10}",       # Slack
    r"[rs]k_(?:live|test)_[A-Za-z0-9]{16}", r"whsec_[A-Za-z0-9+/]{24}",     # Stripe
    r"hf_[A-Za-z0-9]{30}",                                              # Hugging Face
    r"tvly-[\w-]{16}",                                                  # Tavily
)) + ")", re.ASCII)
_JWT = re.compile(r"(?<=[\w-]{12})\.eyJ[\w-]{8}", re.ASCII)       # from its second part: the first can be long
_PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY")
# OpenAI and Anthropic. Words with hyphens can look like it, so one of these needs a digit too.
_SK = re.compile(_START + r"sk-[\w-]{20,200}", re.ASCII)
# Between people the name and the value often stand in Markdown: a few of its marks in a row, in any order.
_MARKS = r"[\\\"'`*_\]]"
_GAP = r"[^\S\r\n]"         # a space of any kind, also one that does not break
_HEADER = re.compile(_START + rf"(?:bearer|basic)(?:{_MARKS}|{_GAP}|:){{1,8}}+(?P<value>[\w+/=.~-]{{20,200}})",
                     re.ASCII | re.IGNORECASE)
_ADDRESS = re.compile(r"(?<=[A-Za-z0-9+.-])://[^\s:@/]{0,100}:(?![${}<>])(?P<value>[^\s@/]{1,200})@")

# The name of a secret and what sets it, up to where the value starts.
_NAMED = re.compile(
    rf"(?:(?P<chosen>passw(?:or)?d|pass(?:{_GAP}|[_-]){{0,3}}phrase|pwd|secret)|token(?!iz)"
    rf"|(?:api|access|private|secret|account|encryption|signing|master)(?:{_GAP}|[_-]){{0,3}}key)"
    r"(?P<rest>[\w-]{0,30}+)"
    rf"{_MARKS}{{0,8}}+(?:{_GAP}{{1,4}}\([^()\r\n]{{0,40}}\){_MARKS}{{0,8}}+)?"       # API key (prod)
    rf"\??{_GAP}{{0,40}}+"
    r"(?P<sets>:[ \t]{0,4}[\w.|\[\], ]{1,40} = ?|=>|:=|={1,3}|:|\|)"    # the first is Python's `name: type = `
    rf"(?:\*{{1,3}}|_{{1,3}}(?={_GAP}))?(?P<space>{_GAP}{{0,40}}+)\*{{0,3}}"
    r"(?:[bfru]{0,2}\\?(?P<quote>[\"'`])(?P=quote){0,2})?", re.IGNORECASE)
# The value on a line of its own below `API key:`, also as the first line of a code block.
_BELOW = re.compile(rf"(?:{_GAP}{{0,40}}+\r?\n){{1,3}}+{_GAP}{{0,40}}+"
                    rf"(?:(?:```|~~~)[\w-]{{0,20}}{_GAP}{{0,40}}+\r?\n{_GAP}{{0,40}}+)?"
                    rf"(?:[-*>]{_GAP}{{1,4}})?[`*\"']{{0,4}}+")
_LINE_END = re.compile(rf"[`*\"',;]{{0,5}}+{_GAP}{{0,40}}+(?=[\r\n]|\Z)")
# token_url, api_key_env: where the secret is, not the secret
_ELSEWHERE = re.compile(r"(?:url|uri|endpoint|file|path|dir|env|name|var)$", re.IGNORECASE)
_QUOTED = {quote: re.compile(rf"[^\s{quote}]{{16,{VALUE_CHARS}}}") for quote in "\"'`"}
_BARE = re.compile(rf"[^\s\"'`,;<>(){{}}\[\]]{{16,{VALUE_CHARS}}}")
_FILLED_IN = re.compile(r"\$?\{[^{}]*\}|<[^<>]*>")
_PLACEHOLDER = re.compile(r"(?<![a-z])your[-_]|x{4}|\.{3}|\*{4}|^os\.environ|^process\.env", re.IGNORECASE)
_LETTER, _DIGIT = re.compile(r"[^\W\d_]"), re.compile(r"\d")
# new_token_v2, self.auth2.token: words of code, where a key has digits all over
_CODE = re.compile(r"[^\W\d]*+\d{0,3}+[^\W\d]*+(?:\??\.[^\W\d]*+\d{0,3}+[^\W\d]*+){0,64}")
# But not when capitals, small letters and digits are mixed between two of its _ or dots: a random value nearly always
# has such a part, and code seldom.
_JUMBLED = re.compile(r"(?<![^\W_])(?=[^\W\d_]*\d)(?=[^\W_]*[A-Z])[^\W_]*[a-z]")

# gemini-3.5-flash-lite, src/widgets2/index.tsx, https://example.com/keys:
# words, with a small number at most at their end
_WORD = r"(?:[A-Z]?[a-z]++(?:[A-Z][a-z]++)*+\d{0,3}+|\d{1,3}+)"
_WORDS = re.compile(rf"(?:https?://)?{_WORD}(?:[-_./]{_WORD})+")
_MOMENT = re.compile(r"\d{4}-\d\d-\d\d(?:T\d\d:\d\d[\d:.]*(?:Z|[+-]\d\d:?\d\d)?)?")


def secret_values(env: Mapping[str, str]) -> tuple[str, ...]:
    """The values that must not be in any text that leaves. Never print or log them."""
    values = {value.strip() for name, value in env.items()
              if any(part in name.upper() for part in ENV_NAMES) and not NO_SECRET.fullmatch(name.upper())}
    return tuple(value for value in values if len(value) >= ENV_CHARS)


_OF_THIS_APP = secret_values(os.environ)        # once, at the start


def holds_key(text: str, also: Iterable[str] = ()) -> bool:
    """Whether a key or a password is in the text, or one of the values in `also`."""
    return (any(value in text for value in (*_OF_THIS_APP, *also))
            or any(True for pattern in (_PRIVATE_KEY, _KNOWN, _JWT) for _ in _all(pattern, text))
            or any(_DIGIT.search(found[0]) for found in _all(_SK, text))
            or any(_is_header(found) for found in _all(_HEADER, text))
            or any(_DIGIT.search(found["value"]) and _LETTER.search(found["value"]) for found in _all(_ADDRESS, text))
            or any(_sets_secret(text, found) for found in _all(_NAMED, text)))


def _all(pattern: re.Pattern, text: str) -> Iterator[re.Match]:
    """What finditer gives, piece by piece. What starts in the overlap is left to the next piece."""
    for start in range(0, len(text), STEP):
        for found in pattern.finditer(text, start, start + STEP + OVERLAP):
            if found.start() < start + STEP:
                yield found


def _is_header(found: re.Match) -> bool:
    value = found["value"]
    return (_DIGIT.search(value) is not None and _PLACEHOLDER.match(value) is None
            and not (found[0][:5].lower() == "basic" and _WORDS.fullmatch(value)))      # an ordinary word too


def _sets_secret(text: str, named: re.Match) -> bool:
    """Whether what follows the name is the secret itself, and not code that gets it or a placeholder."""
    quote = named["quote"]
    below = None if quote or named["sets"] != ":" else _BELOW.match(text, named.end())
    found = (_QUOTED[quote] if quote else _BARE).match(text, below.end() if below else named.end())
    if found is None or _DIGIT.search(found[0]) is None or _ELSEWHERE.search(named["rest"]):
        return False
    value, after = found[0], text[found.end():found.end() + 1]
    whole = len(value) < VALUE_CHARS
    if quote and whole and after != quote:          # a sentence, or a quote that never ends
        return False
    if not quote and whole:
        if after and after in "([":                 # a call
            return False
        if below and _LINE_END.match(text, found.end()) is None:
            return False
        # NAME=value alone at the end of a line is how settings are written, whatever the value looks like.
        setting = not named["space"] and named["sets"] == "=" and after in ("", "\r", "\n")
        words = value.rstrip(".:?!*`|")
        if not setting and ("_" in words or "." in words) and _CODE.fullmatch(words) and not _JUMBLED.search(words):
            return False
        # A password can be a few words, which a key never is.
        if not setting and (_MOMENT.fullmatch(words) or not named["chosen"] and _WORDS.fullmatch(words)):
            return False
    rest = _FILLED_IN.sub("", value) if "{" in value or "<" in value else value
    # A placeholder shows at the start. Further on it can belong to what comes next, as in ?token=...&id=xxxx
    return (len(rest) >= 16 and _PLACEHOLDER.search(rest, 0, 16) is None
            and _LETTER.search(rest) is not None and _DIGIT.search(rest) is not None)
