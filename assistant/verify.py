"""The citation verifier: does every claim in a report trace to a source that supports it?

This is the Stage 2 gate. For a research run folder (report.md + sources.json) it:

1. splits the report into claims (sentences and bullets) and finds their [n] citations;
2. flags claims with no citation, and citations that point at no source;
3. fetches each cited page once and checks the claim's hard facts (version numbers,
   figures, percentages) appear in it, the check that catches a 3.15 claim cited
   to an article about 3.14;
4. asks a local model whether the source's most relevant passages support the claim,
   and requires the quote it gives back to appear word for word in the source.

The model step always runs on a private, local tier unless told otherwise, so pages
and claims never leave the PC for verification.
"""
from __future__ import annotations

import difflib
import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

import httpx

from .gateway import Gateway, PrivacyError, TierNotReady
from .runlog import RunLog
from .scoring import SPLITTER_VERSION, is_gap
from .text import best_passages, html_to_text

CITATION_RE = re.compile(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(*])")
# Splitter 2: a single capital initial ("A. Wiggins") does not end a sentence.
SENTENCE_RE_V2 = re.compile(r"(?<=[.!?])(?<!(?<!\S)[A-Z]\.)\s+(?=[A-Z\"'(*])")
# Hard facts that must appear in a source verbatim: versions like 3.15 or 1.10.7,
# percentages, and numbers with three or more digits (years, sizes, counts).
FACT_RE = re.compile(r"\b\d+\.\d+(?:\.\d+)*\b|\b\d+(?:\.\d+)?\s?%|\b\d{3,}\b")
# Verdicts are judgements, not writing: the check step's settings (see for_step) decide the sampling,
# and a profile may set a temperature and thinking for it.
MIN_CLAIM_CHARS = 40
BOLD_HEADING_RE = re.compile(r"^\*\*[^*]+\*\*:?\s*$|^[^*]*\*\*\s*$")   # a bold line, or one ending in a stray **
NUMBERED_RE = re.compile(r"^\d+[.)]\s+")
MAX_LABEL_CHARS = 100
SNIPPET_JOIN = "\n[search snippet] "

VERDICTS = ("supported", "partial", "unsupported", "unchecked")
DOUBTED = "the decider doubts it"
# The decider overrules a pass below this p(true). Set from 88 hand-labelled claims
# (results/decider_threshold_2026-11-12.md); kept when the decider moved from passages to the
# checker's quote, where 0.8 caught 19 of 40 weak claims for 14 of 86 good ones and 0.5 caught
# 13 for 10 (results/decider_probe_2026-11-15/README.md).
MIN_DECIDER_P = 0.8
NO_SOURCE = "no source has this number"

TABLE_RULE = """If the support is a value in a table, the quote is two lines copied exactly, joined by
a line break: the table's header row, then the whole row that holds the value. Never build a row
by joining a row label to the header cells; such a row is not in the source."""

PROMPT = """You check citations in a research report.

Claim: {claim}

Passages from the cited source [{index}] ({title}):
{passages}

Does the source support the claim? Answer with JSON only:
{{"verdict": "supported" | "partial" | "unsupported", "quote": "<the exact sentence from the passages that supports it, or empty>", "reason": "<one short sentence>"}}
"supported" means the passages state the claim, including any version numbers and figures in it.
"partial" means they support part of it. Copy the quote exactly; do not paraphrase.
""" + TABLE_RULE

COMBINED_PROMPT = """You check citations in a research report. The claim cites several sources; judge
whether they support it together, each source covering its own part.

Claim: {claim}

Passages, each marked with its source number:
{passages}

Answer with JSON only:
{{"verdict": "supported" | "partial" | "unsupported", "quotes": [{{"source": "<number>", "quote": "<exact sentence>"}}], "reason": "<one short sentence>"}}
"supported" means every part of the claim, including version numbers and figures, is stated by at
least one of the sources. Give one quote per part. Copy quotes exactly; do not paraphrase.
""" + TABLE_RULE


@dataclass
class Check:
    index: str
    verdict: str = "unchecked"
    missing_facts: list[str] = field(default_factory=list)
    quote: str = ""
    reason: str = ""
    combined: bool = False    # one check of all the claim's sources together
    decider_p: float | None = None   # the decider's probability that the passages support the claim
    decider_error: str = ""
    error: str = ""   # "empty", "truncated" or "parse" when the checker's reply gave no verdict


@dataclass
class Claim:
    text: str
    citations: list[str]
    checks: list[Check] = field(default_factory=list)
    inherited: bool = False   # citations borrowed from the next cited sentence of the same bullet
    raw: str = ""             # the sentence exactly as the report has it, for the repair step
    gap: bool = False         # an uncited statement of what the sources lack, not a claim to check

    @property
    def support(self) -> str:
        """How many of the claim's sources support it, e.g. "1 of 2"."""
        single = [c for c in self.checks if not c.combined]
        together = " (together)" if any(c.combined and c.verdict == "supported" for c in self.checks) else ""
        return f"{sum(c.verdict == 'supported' for c in single)} of {len(single)}{together}"

    @property
    def verdict(self) -> str:
        """The best support any of the claim's sources gives it."""
        if not self.citations:
            return "uncited"
        found = {check.verdict for check in self.checks}
        for verdict in VERDICTS:
            if verdict in found:
                return verdict
        return "unchecked"


@dataclass
class Verification:
    claims: list[Claim]
    gaps: int = 0   # uncited gap sentences, left out of claims

    def counts(self) -> dict[str, int]:
        counts = {name: 0 for name in ("uncited", *VERDICTS)}
        for claim in self.claims:
            counts[claim.verdict] += 1
        return counts

    def summary(self) -> dict:
        counts, total = self.counts(), len(self.claims)
        cited = total - counts["uncited"]
        checked = cited - counts["unchecked"]
        return {
            "claims": total, **counts, "gaps": self.gaps,
            "citation_coverage": round(cited / total, 3) if total else None,
            "citation_accuracy": round(counts["supported"] / checked, 3) if checked else None,
            "dangling_citations": sum(check.reason == NO_SOURCE for claim in self.claims
                                      for check in claim.checks),
            "doubted": sum(check.reason.startswith(DOUBTED) for claim in self.claims for check in claim.checks),
            "decider_errors": sum(bool(check.decider_error) for claim in self.claims for check in claim.checks),
            # Zero errors from zero calls looks like a healthy decider; the decider only sees "supported" checks.
            "decider_calls": sum(check.decider_p is not None or bool(check.decider_error)
                                 for claim in self.claims for check in claim.checks),
            "check_errors": sum(bool(claim.checks) and all(check.error for check in claim.checks)
                                for claim in self.claims),
        }


# What keeps a checked report from passing. "unchecked" and "partial" fail too: a report whose
# checks never ran (the model was down, a source could not be read) has shown nothing.
FAILING = ("uncited", "unsupported", "partial", "unchecked", "dangling_citations")
CHECK_ERRORS_NOTE = ("The checker returned no verdict (cut off, empty or unreadable); these claims stay "
                     "unchecked and unrepaired.")
CAVEAT = "A pass shows the checker accepts the report, not that every sentence is true."


def failures(summary: dict) -> list[str]:
    """Why a report with this summary fails the citation check, e.g. ["3 unchecked"]; empty
    when it passes. A report with no claims fails, because nothing was checked."""
    if not summary["claims"]:
        return ["no claims to check"]
    return [f"{summary[key]} {key.replace('_', ' ')}" for key in FAILING if summary[key]]


def split_claims(report: str, splitter: int = SPLITTER_VERSION, gaps: bool = False) -> list[Claim]:
    """Sentences and bullets of the report body, each with the source numbers it cites. With gaps,
    an uncited gap sentence (scoring.is_gap) is returned marked as one, whatever its length."""
    return [claim for line_claims in _walk(report, splitter, gaps) for claim in line_claims]


def skipped_lines(report: str, splitter: int = SPLITTER_VERSION) -> int:
    """How many lines of the report body give no claim: headings, tables, and uncited short lines.
    Blank lines, code fences and source-list lines are not counted."""
    return sum(not line_claims for line_claims in _walk(report, splitter))


def _walk(report: str, splitter: int, gaps: bool = False):
    """The claims of each counted line of the report body; an empty list for a line skipped."""
    sentence_re = SENTENCE_RE if splitter == 1 else SENTENCE_RE_V2
    body = report.split("\n## Sources", 1)[0]
    for line in body.splitlines():
        line = bare_line(line)
        if not line or line.startswith("```") or re.match(r"^\[\d+\].*https?://", line):
            continue   # blank lines, code fences, and source-list lines such as "[1] Title https://..."
        if line.startswith("|") or is_heading(line):
            yield []   # headings and tables
            continue
        line_claims = []
        for sentence in sentence_re.split(line.lstrip("*").strip() if not line.startswith("**") else line):
            citations = []
            for group in CITATION_RE.findall(sentence):
                citations += _expand(group)
            text = " ".join(CITATION_RE.sub("", sentence).replace("**", "").split())
            if gaps and not citations and is_gap(text):
                line_claims.append(Claim(text=text, citations=[], raw=sentence, gap=True))
                continue
            if not citations and (is_lead_in(text) or _is_label(text)):
                continue   # "The main new features include:" introduces a list; it claims nothing
            if citations or len(text) >= MIN_CLAIM_CHARS:
                line_claims.append(Claim(text=text, citations=list(dict.fromkeys(citations)), raw=sentence))
        # A citation at the end of a bullet or paragraph usually covers the sentences before it.
        following: list[str] = []
        for claim in reversed(line_claims):
            if claim.gap:
                continue
            if claim.citations:
                following = claim.citations
            elif following:
                claim.citations, claim.inherited = list(following), True
        if line_claims or any(c.isalnum() for c in line):   # a rule such as *** is no line of text
            yield line_claims


def bare_line(line: str) -> str:
    """A report line without its bullet or list number."""
    return NUMBERED_RE.sub("", line.strip().lstrip("-•").strip())


def is_heading(bare: str) -> bool:
    """A markdown or bold heading; `bare` is a bare_line."""
    return bare.startswith("#") or bool(BOLD_HEADING_RE.match(bare))


def is_lead_in(text: str) -> bool:
    """An uncited line that ends in a colon introduces the list or section after it."""
    return text.endswith(":") and len(text) < 160


def _is_label(text: str) -> bool:
    """An uncited line with no closing punctuation names a list item, as in
    "Cost Optimization (also referred to as Cost)"; it is not a sentence."""
    return len(text) < MAX_LABEL_CHARS and not text.endswith((".", "!", "?"))


def _expand(group: str) -> list[str]:
    numbers = []
    for part in re.split(r"\s*,\s*", group):
        bounds = re.split(r"\s*[–-]\s*", part)
        if len(bounds) == 2 and bounds[0].isdigit() and bounds[1].isdigit() and int(bounds[0]) < int(bounds[1]) <= int(bounds[0]) + 20:
            numbers += [str(n) for n in range(int(bounds[0]), int(bounds[1]) + 1)]
        else:
            numbers.append(part.strip())
    return numbers


def fetch_source(client: httpx.Client, url: str, cache: Path) -> str:
    """Page text for a cited URL, cached in the run folder so a re-check is offline."""
    if cache.exists():
        return cache.read_text(encoding="utf-8")
    text = ""
    try:
        resp = client.get(url)
        kind = resp.headers.get("content-type", "")
        if resp.status_code == 200 and "html" in kind:
            text = html_to_text(resp.text)
        elif resp.status_code == 200 and kind.startswith("text/"):
            text = " ".join(resp.text.split())
    except (httpx.HTTPError, httpx.InvalidURL, ValueError):   # a link that cannot be requested is a failed fetch
        pass
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(text, encoding="utf-8")
    return text


def missing_facts(claim: str, source: str) -> list[str]:
    """Hard facts in the claim that the source never mentions. The version a report is about
    counts too: "3.15 adds X" cited to a page that only covers 3.14 is the mistake to catch.
    A missing fact only lowers "supported" to "partial"; it never makes a claim unsupported."""
    facts = list(dict.fromkeys(f.replace(" ", "") for f in FACT_RE.findall(claim)))
    compact = source.replace(" %", "%")
    return [fact for fact in facts if fact not in compact]


def parse_verdict(answer: str) -> dict:
    match = re.search(r"\{.*\}", answer, re.DOTALL)
    try:
        data = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        data = {}
    verdict = data.get("verdict") if data.get("verdict") in ("supported", "partial", "unsupported") else "unchecked"
    return {"verdict": verdict, "quote": str(data.get("quote") or ""), "reason": str(data.get("reason") or "")}


def reply_error(answer) -> str:
    """Why a reply gave no verdict: cut off by the token limit, no reply at all (transport), empty, or
    text that was not a verdict."""
    if answer.finish_reason == "length":
        return "truncated"
    if answer.error:
        return "transport"
    return "parse" if (answer.content or "").strip() else "empty"


def squash(text: str) -> str:
    """Letters and digits only: ignores spacing, punctuation, table pipes and quote styles."""
    text = re.sub(r"\[\d{1,2}:\d{2}(?::\d{2})?\]", " ", text)   # video transcript timestamps
    text = unicodedata.normalize("NFKC", text)   # PDF ligatures: "eﬀectively" -> "effectively"
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def quote_in_source(quote: str, text: str, min_ratio: float = 0.9) -> bool:
    """True when every fragment of the quote (split at [...], ... or a line break, since a
    quote of two table rows or list items skips what lies between) is in the source, exactly
    once spacing and punctuation are ignored, or as one run covering min_ratio of it. A quote
    stitched together from separate places, or invented, fails."""
    source = squash(text)
    parts = [p for p in (squash(part) for part in re.split(r"\[\s*\.\.\.\s*\]|\.\.\.|…|\n", quote))
             if len(p) >= 12]
    if not parts:
        return False
    for part in parts:
        if part in source:
            continue
        match = difflib.SequenceMatcher(None, part, source, autojunk=False).find_longest_match(
            0, len(part), 0, len(source))
        if match.size < min_ratio * len(part):
            return False
    return True


class ReloadingGateway:
    """Passes calls to the gateway, reloading the local model every `every` calls. The local
    server's host memory grows over a long verification (14 GB on a 58-claim report)."""

    def __init__(self, gateway: Gateway, every: int, reloader) -> None:
        self.gateway, self.every, self.reloader, self.calls = gateway, every, reloader, 0
        self.settings = gateway.settings

    def ask(self, *args, **kwargs):
        if self.every and self.reloader and self.calls and self.calls % self.every == 0:
            self.reloader()
        self.calls += 1
        return self.gateway.ask(*args, **kwargs)


def citation_client(transport=None) -> httpx.Client:
    """The HTTP client that fetches cited pages, for the check and the repair step."""
    return httpx.Client(follow_redirects=True, timeout=30.0, transport=transport,
                        headers={"User-Agent": "local-ai-research-assistant/0.1 (citation check)"})


def known_checks(run_dir: Path) -> dict[tuple[str, str], Check]:
    """The verdicts already in a run's verification.json, keyed by claim and source, so a
    second pass only asks the model about sentences that changed. An unchecked result is
    left out, because a later try may get an answer."""
    path = Path(run_dir) / "verification.json"
    if not path.exists():
        return {}
    known = {}
    for claim in json.loads(path.read_text(encoding="utf-8"))["claims"]:
        for entry in claim["checks"]:
            check = Check(**entry)
            if check.verdict != "unchecked":
                known[check_key(claim["text"], "combined" if check.combined else check.index)] = check
    return known


def check_key(text: str, index: str) -> tuple[str, str]:
    return squash(text), index


def verify_run(run_dir: Path, gateway: Gateway, log: RunLog, *, tier: str | None = None,
               private: bool = True, transport=None, reload_every: int = 0,
               reloader=None, known: dict | None = None, decider=None) -> Verification:
    """`decider` (assistant.decide.Decider) second-guesses every "supported" verdict, and a
    claim it doubts drops to "partial". Without one, the support check is the model's alone."""
    run_dir = Path(run_dir)
    known = known or {}
    report = (run_dir / "report.md").read_text(encoding="utf-8")
    sources = {str(s.get("index") or n): s for n, s in
               enumerate(json.loads((run_dir / "sources.json").read_text(encoding="utf-8")), start=1)}
    tier = tier or gateway.settings.default_tier
    gateway = ReloadingGateway(gateway, reload_every, reloader)
    # gateway.settings may have no research section (a stand-in gateway); then gap sentences are claims
    gaps_section = getattr(getattr(gateway.settings, "research", None), "gaps_section", False)
    found = split_claims(report, gaps=gaps_section)
    claims = [claim for claim in found if not claim.gap]
    client = citation_client(transport)
    try:
        for claim in claims:
            for index in claim.citations:
                claim.checks.append(known.get(check_key(claim.text, index))
                                    or check_citation(claim, index, sources, client, run_dir, gateway, tier, private,
                                              decider))
            verdicts = {check.verdict for check in claim.checks}
            if len(claim.checks) > 1 and "supported" not in verdicts and "partial" in verdicts:
                claim.checks.append(known.get(check_key(claim.text, "combined"))
                                    or _combined_check(claim, sources, client, run_dir, gateway, tier, private,
                                                       decider))
    finally:
        client.close()

    result = Verification(claims, gaps=len(found) - len(claims))
    (run_dir / "verification.json").write_text(json.dumps(
        {"summary": result.summary(), "claims": [{**asdict(c), "verdict": c.verdict, "support": c.support}
                                                for c in claims]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "verification.md").write_text(verification_markdown(result), encoding="utf-8")
    log.step("verify", run=run_dir.name, tier=tier, outcome="ok", **result.summary())
    return result


def check_citation(claim: Claim, index: str, sources: dict, client, run_dir: Path, gateway: Gateway,
           tier: str, private: bool, decider=None) -> Check:
    source = sources.get(index)
    if source is None:
        return Check(index=index, verdict="unsupported", reason=NO_SOURCE)
    page, snippet, text = source_text(source, index, client, run_dir)
    if not text:
        return Check(index=index, reason="source could not be read")
    check = Check(index=index, missing_facts=missing_facts(claim.text, text))
    passages = best_passages(claim.text, page) if page else []
    if snippet:
        passages.append(snippet)
    prompt = PROMPT.format(claim=claim.text, index=index, title=source.get("title", ""),
                           passages="\n---\n".join(passages))
    parsed, raw, kind, cap = {"verdict": "unchecked", "quote": "", "reason": ""}, "", "", None
    for attempt in (prompt, prompt + "\n\nReply with the JSON object only, nothing before or after it."):
        # A cut-off first reply is retried with twice the step's budget, not the same one again.
        if kind == "truncated":
            cap = 2 * gateway.settings.tier(tier).for_step("check")[1]
        try:
            answer = gateway.ask(tier, [{"role": "user", "content": attempt}], purpose="verify",
                                 private=private, step="check", **({"max_tokens": cap} if cap else {}))
        except (PrivacyError, TierNotReady) as exc:
            check.reason = str(exc)
            return check
        raw = answer.error or answer.content
        parsed = parse_verdict("" if answer.error else answer.content)
        kind = "" if parsed["verdict"] != "unchecked" else reply_error(answer)
        if not kind:
            break
    check.verdict, check.quote, check.reason = parsed["verdict"], parsed["quote"], parsed["reason"]
    if check.verdict == "unchecked":
        check.error = kind
        check.reason = f"check error ({kind}): model reply was not a verdict: " + " ".join(raw.split())[:300]
    if check.verdict == "supported" and check.quote and not quote_in_source(check.quote, text):
        check.verdict, check.reason = "partial", "the model's quote is not in the source: " + check.reason
    if check.verdict == "supported" and check.missing_facts:
        check.verdict = "partial"
        check.reason = f"source does not mention {', '.join(check.missing_facts)}; " + check.reason
    return _second_opinion(check, claim, passages, decider)


def _second_opinion(check: Check, claim: Claim, passages: list[str], decider) -> Check:
    """Ask the decider whether the sentence the checker quoted supports the claim, and drop a
    "supported" it doubts to "partial". The quote has already been found in the source, so
    the open question is only whether it says what the claim says.

    Until 2026-11-15 the decider was shown the three passages instead, and asked to find the
    support itself in about 3,400 characters with a one-letter answer. On 126 hand-labelled
    checks it overruled 51 fully supported claims to catch 35 partly or unsupported ones;
    shown the quote, the same model overruled 14 and caught 19
    (results/decider_probe_2026-11-15/README.md). Passages are still used when the checker
    gave no quote.

    A decider that cannot answer leaves the verdict as it was and is counted in the summary,
    so a broken decider shows instead of passing everything."""
    if decider is None or check.verdict != "supported":
        return check
    from .decide import noul   # decide imports verify's neighbours; keep the import here
    if check.quote.strip():
        state = "Sentence from the cited source:\n" + check.quote
        statement = f"The sentence supports this claim: {claim.text}"
    else:
        state = "Passages from the cited source:\n" + "\n---\n".join(passages)
        statement = f"The passages support this claim: {claim.text}"
    decision = decider.ask(state, noul(statement), purpose="verify")
    if decision.error:
        check.decider_error = decision.error[:200]
        return check
    check.decider_p = decision.p_true
    if decision.answer != "true" or decision.p_true < MIN_DECIDER_P:
        check.verdict = "partial"
        check.reason = (f"{DOUBTED} (p {decision.p_true:.2f}, confidence {decision.confidence:.2f}); "
                        + check.reason)
    return check


def source_text(source: dict, index: str, client, run_dir: Path) -> tuple[str, str, str]:
    """(page, snippet, both). The snippet is kept because some pages fetch as boilerplate
    (video sites, script-only pages) while the snippet carries the text the report used.
    A codex source (file://) is not fetched: its full_content is the chunk LDR was given."""
    url = source.get("link") or source.get("url") or ""
    if url.startswith("http"):
        page = fetch_source(client, url, run_dir / "pages" / f"{index}.txt")
        # The text the search source handed the writer (an OpenAlex abstract, a Stack Exchange
        # body) counts too: the landing page is often chrome or empty (doi.org, release pages).
        given = source.get("full_content") or ""
        if given and squash(given) not in squash(page):
            page = page + "\n\n" + given if page else given
    else:
        page = source.get("full_content") or ""
    snippet = source.get("snippet") or ""
    return page, snippet, (page + SNIPPET_JOIN + snippet if page and snippet else page or snippet)


def _combined_check(claim: Claim, sources: dict, client, run_dir: Path, gateway, tier: str,
                    private: bool, decider=None) -> Check:
    """One check of all the claim's sources together, for claims each source supports in part,
    such as a sentence listing several features drawn from different pages."""
    texts, blocks = {}, []
    for index in claim.citations:
        if index not in sources:
            continue
        page, snippet, text = source_text(sources[index], index, client, run_dir)
        if text:
            texts[index] = text
            parts = (best_passages(claim.text, page)[:2] if page else []) + ([snippet] if snippet else [])
            blocks += [f"[{index}] {part}" for part in parts]
    check = Check(index="+".join(texts), combined=True,
                  missing_facts=missing_facts(claim.text, " ".join(texts.values())))
    if len(texts) < 2:
        check.reason = "fewer than two readable sources"
        return check
    prompt = COMBINED_PROMPT.format(claim=claim.text, passages="\n---\n".join(blocks))
    kind, cap = "", None
    for attempt in (prompt, prompt + "\n\nReply with the JSON object only, nothing before or after it."):
        try:   # one retry, with twice the budget when the first reply was cut off
            answer = gateway.ask(tier, [{"role": "user", "content": attempt}], purpose="verify",
                                 private=private, step="check", **({"max_tokens": cap} if cap else {}))
        except (PrivacyError, TierNotReady) as exc:
            check.reason = str(exc)
            return check
        data = json_object("" if answer.error else answer.content)
        verdict = data.get("verdict")
        check.verdict = verdict if verdict in ("supported", "partial", "unsupported") else "unchecked"
        kind = "" if check.verdict != "unchecked" else reply_error(answer)
        if not kind:
            break
        if kind == "truncated":
            cap = 2 * gateway.settings.tier(tier).for_step("check")[1]
    check.error = kind
    check.reason = (f"check error ({kind}): " if kind else "") + str(data.get("reason") or "")
    # Quotes come as {"source", "quote"} objects; some replies give bare strings instead,
    # which count when they are in any of the claim's sources.
    quotes = []
    for item in data.get("quotes") or []:
        if isinstance(item, dict):
            quotes.append((str(item.get("source") or "").strip("[] "), str(item.get("quote") or "")))
        elif isinstance(item, str):
            quotes.append(("", item))
    quotes = [(source, quote) for source, quote in quotes if quote.strip()]
    check.quote = " | ".join(f"[{source or '?'}] {quote}" for source, quote in quotes)
    if check.verdict == "supported":
        bad = [quote for source, quote in quotes
               if not (quote_in_source(quote, texts[source]) if source in texts
                       else any(quote_in_source(quote, text) for text in texts.values()))]
        if not quotes or bad:
            check.verdict = "partial"
            check.reason = ("no quotes given; " if not quotes else "a quote is not in its source; ") + check.reason
        elif check.missing_facts:
            check.verdict = "partial"
            check.reason = f"no source mentions {', '.join(check.missing_facts)}; " + check.reason
    return _second_opinion(check, claim, blocks, decider)


def json_object(answer: str) -> dict:
    match = re.search(r"\{.*\}", answer, re.DOTALL)
    try:
        data = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def verification_markdown(result: Verification) -> str:
    s = result.summary()
    pct = lambda v: "-" if v is None else f"{v:.0%}"
    lines = ["# Citation check", "",
             f"- Claims: {s['claims']}",
             *([f"- Gaps (what the sources are said to lack; not checked): {s['gaps']}"] if s["gaps"] else []),
             f"- Citation coverage: {pct(s['citation_coverage'])} ({s['uncited']} uncited)",
             f"- Citation accuracy: {pct(s['citation_accuracy'])} "
             f"({s['supported']} supported, {s['partial']} partial, {s['unsupported']} unsupported, "
             f"{s['unchecked']} unchecked)",
             f"- Citations to a missing source: {s['dangling_citations']}",
             f"- Passes the decider doubted: {s['doubted']} (decider errors: {s['decider_errors']} "
             f"of {s['decider_calls']} calls)",
             f"- Check errors: {s['check_errors']} claims. " + CHECK_ERRORS_NOTE,
             f"- Result: {'fails (' + ', '.join(failures(s)) + ')' if failures(s) else 'passes'}", "",
             CAVEAT, "",
             "## Claims that need attention", ""]
    flagged = [c for c in result.claims
               if c.verdict != "supported" or any(k.reason == NO_SOURCE for k in c.checks)
               or any(k.verdict == "unsupported" for k in c.checks)]   # a source contradicts it
    for claim in flagged:
        cites = "".join(f"[{i}]" for i in claim.citations) + (" (inherited)" if claim.inherited else "")
        support = f" ({claim.support} sources)" if claim.checks else ""
        lines.append(f"- **{claim.verdict}**{support} {claim.text} {cites}")
        for check in claim.checks:
            facts = f" missing: {', '.join(check.missing_facts)}." if check.missing_facts else ""
            lines.append(f"  - [{check.index}] {check.verdict}.{facts} {check.reason}".rstrip())
    if not flagged:
        lines.append("None.")
    return "\n".join(lines) + "\n"
