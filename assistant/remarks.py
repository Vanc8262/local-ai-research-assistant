"""The source-remark rule: a report sentence that comments on what sources say ("one source states ...",
"the consensus of other sources ...") is not a claim of the cited source, so the referee marks it
not_supported in code, before any model call, for every referee kind. Grounding checkers cannot judge
such sentences. The patterns are tuned on the 210 v1 calibration pairs (all 13 remarks caught, no
supported pair caught); changing them or the version changes the referee prompt hash."""
import re

REMARK_RULE_VERSION = 1

PATTERNS = (
    r"\bone source\b",
    r"\bother sources\b",
    r"\banother source\b",
    r"\bsources? (?:states?|suggests?|says?|claims?)\b",
    r"\bconsensus\b",
)

_COMPILED = tuple(re.compile(p, re.IGNORECASE) for p in PATTERNS)


def is_source_remark(statement: str) -> bool:
    return any(p.search(statement or "") for p in _COMPILED)
