"""The sentence rules of bench scoring 2: which report sentences are labels or gaps rather than claims,
and what is left of a sentence that only attributes a claim to a source. Pure functions, no model.
The rules are conservative: when unsure, a sentence is a claim."""
import re

from .remarks import is_source_remark

SCORING_VERSIONS = (1, 2)
REMARK_RULE_V2 = 2
SPLITTER_VERSION = 2

MAX_LABEL_WORDS = 6
_VERBS = frozenset("is are was were be has have had do does did can may must will should uses use supports "
                   "provides returns stores runs needs allows checks measures includes requires makes gives "
                   "means cannot lacks locks scales dropped drops adds handles improves reduces keeps sends reads "
                   "writes works takes".split())
_JOINERS = frozenset("and but or of the for vs".split())
# A line with a pronoun or quantifier, a negator or answer word, or a preposition says something about its subject.
_PRONOUNS = frozenset("they it this these both all".split())
_ANSWERS = frozenset("no not only yes none".split())
_PREPOSITIONS = frozenset("in on by to with than from".split())
_CLAIM_WORDS = _VERBS | _PRONOUNS | _ANSWERS | _PREPOSITIONS
_CLAIM_MARKS_RE = re.compile(r"[<>=:]")
_DIGIT_RE = re.compile(r"\d")
_SENTENCE_ENDS = (".", "!", "?")
_LINE_EDGE = ", "              # what a cited line may end in once its citation is cut off
_WORD_EDGES = "\"'`()[]*,;"
_CLAIM_SUFFIXES = ("n't", "n’t", "ly")
_VERB_ENDINGS = ("s", "ed")
_NOT_VERB_ENDINGS = ("ss", "us", "is")

_DETERMINERS = r"(?:(?:the|these|provided|available|cited|given|retrieved)\s+)"
_REPORTING = (r"(?:say|state|specify|provide|mention|contain|cover|describe|explain|give|include|define|name|"
              r"address|discuss|detail)")
_ADVERB = r"(?:(?:explicitly|specifically|directly|actually|clearly)\s+)?"
_GAP_RE = re.compile(
    rf"^(?:(?:however|unfortunately|also|additionally),?\s+)?"
    rf"(?:{_DETERMINERS}+sources\s+{_ADVERB}(?:do not|don't|did not|didn't|never)\s+{_ADVERB}{_REPORTING}\b"
    rf"|(?:none of {_DETERMINERS}+sources|no {_DETERMINERS}*sources?)\s+{_ADVERB}{_REPORTING}s?\b)",
    re.IGNORECASE)
_CUT_RE = re.compile(r", but\b|[;,] however,", re.IGNORECASE)
# Ways a second claim can be hung on a gap; a sentence with any of them is left whole, as a claim.
_ASIDE_RE = re.compile(r"[;:(—]|\s[-–]+\s|--")                 # punctuation that opens another statement
_JOINED_CLAUSE_RE = re.compile(r"\b(?:but|because|so|meaning|otherwise)\b|, (?:which|as|although|though|while|"
                               r"whereas|yet|only|just|instead)\b", re.IGNORECASE)
_LATER_HOWEVER_RE = re.compile(r"(?<!^)\bhowever\b", re.IGNORECASE)      # an opening "However," is fine
_NEW_AND_CLAUSE_RE = re.compile(r", and\b(?!\s+(?:nor|what|how|when|where|why|who|whether|do not|does not)\b)",
                                re.IGNORECASE)
_INNER_END_RE = re.compile(r"[.!?]\s+[A-Z]")                     # the text holds more than one sentence
_SECOND_CLAIM_RES = (_ASIDE_RE, _JOINED_CLAUSE_RE, _LATER_HOWEVER_RE, _NEW_AND_CLAUSE_RE, _INNER_END_RE)
MIN_CLAIM_PART = 20

# "source" takes the -s verb and "sources" the base form. "report", "note" and "claim" are also nouns,
# so after "sources" they count as verbs only when "that" follows.
_ONE_SOURCE_SAYS = r"source (?:also )?(?:states|says|notes|reports|suggests|claims|indicates)\b(?: that\b)?"
_SOURCES_SAY = r"sources (?:also )?(?:(?:state|say|suggest|indicate)\b(?: that\b)?|(?:report|note|claim) that\b)"
_ATTRIBUTION_RE = re.compile(rf"^(?:some|one|several|many|other|multiple|the|another|a) "
                             rf"(?:{_ONE_SOURCE_SAYS}|{_SOURCES_SAY})\s+", re.IGNORECASE)


def is_label(text: str, citations: list[str]) -> bool:
    """A cited line that names something and asserts nothing, such as "Context Recall"."""
    text = text.rstrip(_LINE_EDGE)
    if not citations or text.endswith(_SENTENCE_ENDS) or _DIGIT_RE.search(text) or _CLAIM_MARKS_RE.search(text):
        return False
    words = [w for w in (t.strip(_WORD_EDGES) for t in text.split()) if any(c.isalpha() for c in w)]
    if not words or len(words) > MAX_LABEL_WORDS:
        return False
    if any(w.lower() in _CLAIM_WORDS or w.lower().endswith(_CLAIM_SUFFIXES) for w in words):
        return False
    if all(w[0].isupper() for w in words if w.lower() not in _JOINERS):
        return True
    # A mixed-case line: an ending like a verb's on the first word or a lower-case one leaves it a claim.
    return not any(w.endswith(_VERB_ENDINGS) and not w.endswith(_NOT_VERB_ENDINGS)
                   for n, w in enumerate(words) if n == 0 or w[0].islower())


def is_gap(text: str) -> bool:
    """A sentence that says the sources lack something and makes no other claim."""
    return bool(_GAP_RE.match(text)) and not any(second.search(text) for second in _SECOND_CLAIM_RES)


def split_gap(text: str) -> tuple[str, str]:
    """(gap part, claim part) of a sentence; either may be ""."""
    if is_gap(text):
        return text, ""
    cut = _CUT_RE.search(text)
    if cut:
        gap, claim = text[:cut.start()].strip(), text[cut.end():].strip()
        if is_gap(gap) and len(claim) >= MIN_CLAIM_PART:
            return gap, claim
    return "", text


def strip_attribution(text: str) -> str:
    """"Some sources state that X" gives X, unless X still remarks on the sources."""
    lead = _ATTRIBUTION_RE.match(text)
    rest = text[lead.end():] if lead else ""
    return rest if rest and not is_source_remark(rest) else text


_NOT_RULES = ("SCORING_VERSIONS", "_NOT_RULES")   # constants that decide nothing about a sentence
_CONSTANT_NAME_RE = re.compile(r"_?[A-Z][A-Z0-9_]*")


def rules() -> dict:
    """Every constant of this module as JSON-ready data, for the referee's scoring 2 prompt hash. They are
    found by their upper-case names, so give a new pattern or word set one and it is covered."""
    return {name: _plain(value) for name, value in globals().items()
            if _CONSTANT_NAME_RE.fullmatch(name) and name not in _NOT_RULES}


def _plain(value):
    """A pattern as its source and flags, a word set sorted; an unknown type is an error."""
    if isinstance(value, re.Pattern):
        return [value.pattern, value.flags]
    if isinstance(value, frozenset):
        return sorted(value)
    if isinstance(value, tuple):
        return [_plain(item) for item in value]
    if isinstance(value, (str, int)):
        return value
    raise TypeError(f"scoring.rules: cannot hash a {type(value).__name__}")
