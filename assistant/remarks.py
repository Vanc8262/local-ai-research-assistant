"""The source-remark rule: a report sentence that comments on what sources say ("one source states ...",
"the consensus of other sources ...") is not a claim of the cited source, so the referee marks it
not_supported in code, before any model call, for every referee kind. Grounding checkers cannot judge
such sentences. The patterns are tuned on the 210 v1 calibration pairs (all 13 remarks caught, no
supported pair caught); changing them or the version changes the referee prompt hash."""
import re

REMARK_RULE_VERSION = 1

# Each pattern needs a speech verb or a "sources agree" phrase, so "a consensus algorithm", "one source of
# truth" and "other sources such as disk I/O" stay ordinary. (?<![-\w]) keeps "open-source state-of-the-art"
# out. A determiner is required before "source" so "The data source states nothing" is not a remark.
_SAY = r"(?:states?|says?|claims?|suggests?|notes?|reports?)"
PATTERNS = (
    rf"(?<![-\w])(?:one|another|a|the) source {_SAY}\b",
    r"(?<![-\w])(?:in|by) (?:one|another) source(?: that\b|,)",
    r"(?<![-\w])sources (?:state|say|claim|suggest|note|report)\b",
    r"(?<![-\w])other sources (?:say|state|agree|disagree|align|suggest|report)\b",
    r"\bconsensus (?:from|of|among) (?:the )?(?:other )?sources\b",
    r"\b(?:overwhelming|no|general|broad) consensus\b",
    r"(?-i:\bSource) (?:suggests|states|says|claims)\b",
)

_COMPILED = tuple(re.compile(p, re.IGNORECASE) for p in PATTERNS)


def is_source_remark(statement: str) -> bool:
    return any(p.search(statement or "") for p in _COMPILED)
