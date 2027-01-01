"""Finds keys and passwords in a text, before it may leave the PC.

When in doubt it finds one: that keeps a text here, while a miss sends a secret away. Every pattern has a bound on
each of its repeats, so a long text takes time in step with its length, whatever is in it.
"""
from __future__ import annotations

import os
import re
from collections.abc import Iterable, Mapping

ENV_NAMES = ("KEY", "TOKEN", "SECRET", "PASSWORD")
ENV_CHARS = 12          # a shorter value is found in ordinary text too
VALUE_CHARS = 128       # how much of a value is looked at

# Not inside a longer word, but also right after a line break written out as \n, or after %3D in an address.
_START = r"(?:(?<![A-Za-z0-9])|(?<=\\[nrt])|(?<=%[0-9A-Fa-f]{2}))"
_KNOWN = re.compile(_START + "(?:" + "|".join((
    r"(?:AKIA|ASIA)[A-Z0-9]{16}",                                       # AWS
    r"gh[opsur]_[A-Za-z0-9]{36}", r"github_pat_[A-Za-z0-9_]{22}",       # GitHub
    r"AIza[\w-]{35}", r"AQ\.[\w-]{30}", r"GOCSPX-[\w-]{28}",            # Google
    r"xox[a-z]-[A-Za-z0-9-]{10}", r"xapp-[0-9]-[A-Za-z0-9-]{10}",       # Slack
    r"[rs]k_(?:live|test)_[A-Za-z0-9]{16}", r"whsec_[A-Za-z0-9+/]{24}",     # Stripe
    r"hf_[A-Za-z0-9]{30}",                                              # Hugging Face
    r"tvly-[\w-]{16}",                                                  # Tavily
)) + ")", re.ASCII)
_PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY")
# OpenAI and Anthropic. Words with hyphens can look like it, so one of these needs a digit too.
_SK = re.compile(_START + r"sk-[\w-]{20,200}", re.ASCII)

# The name of a secret and what sets it, up to where the value starts.
_NAMED = re.compile(
    r"(?:passw(?:or)?d|pwd|secret|token(?!iz)|(?:api|access|private|secret)[_-]?key)(?P<rest>[\w-]{0,30}+)"
    r"(?:\\?[\"'`])?\]?\??[ \t]{0,20}+"
    r"(?::[ \t]{0,4}[\w.|\[\], ]{1,40} = ?|=>|:=|={1,3}|:)"             # the first is Python's `name: type = `
    r"(?P<space>[ \t]{0,20}+)(?:[bfru]{0,2}\\?(?P<quote>[\"'`]))?", re.IGNORECASE)
# token_url, api_key_env: where the secret is, not the secret
_ELSEWHERE = re.compile(r"(?:url|uri|endpoint|file|path|dir|env|name|var)$", re.IGNORECASE)
_QUOTED = {quote: re.compile(rf"[^\s{quote}]{{16,{VALUE_CHARS}}}") for quote in "\"'`"}
_BARE = re.compile(rf"[^\s\"'`,;<>(){{}}\[\]]{{16,{VALUE_CHARS}}}")
_FILLED_IN = re.compile(r"\$?\{[^{}]*\}|<[^<>]*>")
_PLACEHOLDER = re.compile(r"(?<![a-z])your[-_]|x{4}|\.{3}|\*{4}|^os\.environ|^process\.env", re.IGNORECASE)
_LETTER, _DIGIT = re.compile(r"[^\W\d_]"), re.compile(r"\d")
# new_token_v2, self.auth2.token: words of code, where a key has digits all over
_CODE = re.compile(r"[^\W\d]*+\d{0,3}+[^\W\d]*+(?:\??\.[^\W\d]*+\d{0,3}+[^\W\d]*+){0,64}")


def secret_values(env: Mapping[str, str]) -> tuple[str, ...]:
    """The values that must not be in any text that leaves. Never print or log them."""
    values = {value.strip() for name, value in env.items() if any(part in name.upper() for part in ENV_NAMES)}
    return tuple(value for value in values if len(value) >= ENV_CHARS)


_OF_THIS_APP = secret_values(os.environ)        # once, at the start


def holds_key(text: str, also: Iterable[str] = ()) -> bool:
    """Whether a key or a password is in the text, or one of the values in `also`."""
    return (any(value in text for value in (*_OF_THIS_APP, *also))
            or _PRIVATE_KEY.search(text) is not None
            or _KNOWN.search(text) is not None
            or any(_DIGIT.search(found[0]) for found in _SK.finditer(text))
            or any(_sets_secret(text, found) for found in _NAMED.finditer(text)))


def _sets_secret(text: str, named: re.Match) -> bool:
    """Whether what follows the name is the secret itself, and not code that gets it or a placeholder."""
    quote = named["quote"]
    found = (_QUOTED[quote] if quote else _BARE).match(text, named.end())
    if found is None or _DIGIT.search(found[0]) is None or _ELSEWHERE.search(named["rest"]):
        return False
    value, after = found[0], text[found.end():found.end() + 1]
    whole = len(value) < VALUE_CHARS
    if quote and whole and after != quote:          # a sentence, or a quote that never ends
        return False
    if not quote and whole:
        if after and after in "([":                 # a call
            return False
        # NAME=value alone at the end of a line is how settings are written, whatever the value looks like.
        setting = not named["space"] and named[0].endswith("=") and after in ("", "\r", "\n")
        words = value.rstrip(".:?!")
        if not setting and ("_" in words or "." in words) and _CODE.fullmatch(words):
            return False
    rest = _FILLED_IN.sub("", value) if "{" in value or "<" in value else value
    # A placeholder shows at the start. Further on it can belong to what comes next, as in ?token=...&id=xxxx
    return (len(rest) >= 16 and _PLACEHOLDER.search(rest, 0, 16) is None
            and _LETTER.search(rest) is not None and _DIGIT.search(rest) is not None)
