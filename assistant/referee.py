"""The research bench's referee: a pinned local model judges every sentence of a saved report
against the stored text of the sources it cites (FACT-style scoring).

It reads only what the run folder already holds (sources.json, pages/<index>.txt) and never
fetches or searches. Every call is private, so a private prompt can never reach a cloud tier.

A judgement either stands or is left unjudged. Only a transient failure (a connection error, a
timeout, HTTP 5xx, a server still loading the model) leaves it unjudged: the run is incomplete and
is judged again on the next `assistant referee`. A deterministic failure (no stored text for the
cited source, a reply that is not a verdict after the retry, another
gateway error) would fail the same way again, so it is a final "unclear" flagged referee_failed.
The scorecard shows the referee-failed share and refuses a card above [referee] max_referee_failed.

Two kinds of referee ([referee] kind in the bench spec):
- "chat": a chat model thinks, then gives a verdict and a quote (PROMPT below). A quote counts as found
  when quote_in_source finds it (spacing and punctuation ignored, or one long run) or, for a quote of at
  least 4 words, when 80% of its words appear in order within one passage (words_in_order). Otherwise the verdict stands and the
  Judgement is flagged quote_unmatched, to be counted, not failed. Sampling is the
  makers' thinking preset with a light repeat penalty (CHAT_SAMPLING): greedy decoding with thinking
  on loops (calibration v1 to v6, 2026-12-05).
- "checker": a grounding checker (Bespoke-MiniCheck, Granite Guardian) answers yes or no once; the
  probability of "supported" comes from the first answer token's logprobs and must reach
  [referee] threshold, and the detail check (assistant.detail_check) must find every number,
  version, identifier and quoted phrase of the sentence in the passages. No quote is asked for.
  It relies on llama-server's default pre-sampling top_logprobs. Both requests were checked against
  the real GGUFs on the PC (2026-12-06, results/referee_rework/checker_smoke.md): MiniCheck needs
  Ollama's system prompt, and Granite Guardian (role "context", guardian_config through
  chat_template_kwargs, --jinja) answers after an empty think block.

The spec's `scoring` picks the sentence rules. 1 (bench v1) judges every claim against each cited
source alone. 2 adds assistant.scoring's rules (labels, gaps, attribution, splitter 2), drops broken
citations, asks once more with all the cited sources together, and uses detail check 5; every
statement then gets one outcome (_score_v2).

A chat referee samples at temperature 0.6 with a fixed seed: repeatable only on the same llama.cpp
build and server settings, and calibration measures one sample per pair.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import httpx

from .bench_spec import (CHECKER_CONTEXTS, CHECKER_FORMATS, REFEREE_CAVEAT, BenchSpec, BenchSpecError, RefereePin,
                         check_referee_pin, check_served_model, normal_hash, question_file_problems, served_model_path)
from .config import Settings
from .detail_check import DETAIL_CHECK_VERSION, clean_sentence, missing
from .evaluate import Question, load_questions, reload_model
from .matcher import group_hit
from .ledger import committed_eval_ids
from .manifest import REPO_ROOT, sha256_file
from .remarks import PATTERNS as REMARK_PATTERNS, REMARK_RULE_VERSION, is_source_remark
from .scoring import (REMARK_RULE_V2, SCORING_VERSIONS, SPLITTER_VERSION, is_label, split_gap,
                      rules as scoring_rules, strip_attribution)
from .text import PASSAGE_CHARS, TABLE_ROWS_VERSION, passage_starts, table_passages, table_rows
from .verify import CITATION_RE, bare_line, is_heading, quote_in_source, skipped_lines, split_claims, squash

LABELS = ("supported", "not_supported", "unclear")
PROMPT_VERSION = 3
PASSAGE_COUNT = 6
DETAIL_CHECK_V2 = 5            # scoring 2's detail check
COMBINED_RULE_VERSION = 1      # scoring 2: how sources are read together (combined_passages)
COMBINED_SOURCES = 6           # at most this many, the first cited
ACCEPTED = ("supported", "supported_together")
NOT_CLAIMS = ("label", "gap")
SEED = 20261115
MAX_TOKENS = 12000
TEMPERATURE = 0.6
# Qwen's thinking preset (temperature above, top_p, top_k, min_p) plus llama.cpp's repeat penalty
CHAT_SAMPLING = {"top_p": 0.95, "top_k": 20, "min_p": 0.0, "repeat_penalty": 1.08, "repeat_last_n": 4096}
CHECKER_TOP_LOGPROBS = 10
MINICHECK_SYSTEM = ("Determine whether the provided claim is consistent with the corresponding document. Consistency "
                    "in this context implies that all information presented in the claim is substantiated by the "
                    "document. If not, it should be considered inconsistent. Please assess the claim's consistency "
                    "with the document by responding with either \"Yes\" or \"No\".")
# How each checker is asked. The messages' {document} and {claim} slots are filled from "contexts",
# keyed by the pin's checker_context, where {passages} is the passages, {sentence} the sentence
# without citations and {question} the question the report answers. What each option sends:
#   MiniCheck user message   ""             Document: <passages>\nClaim: <sentence>   (v1)
#                            claim_prefix   Document: <passages>\nQuestion: <q>\nClaim: <sentence>
#                            doc_prefix     Document: Question: <q>\n\n<passages>\nClaim: <sentence>
#   Guardian context / assistant: ""             <passages> / <sentence>   (v1)
#                                 claim_prefix   <passages> / Question: <q>\nClaim: <sentence>
#                                 doc_prefix     Question: <q>\n\n<passages> / <sentence>
# The answer is read from the first answer token whose text is yes or no.
CHECKER_REQUESTS = {
    # the GGUF's chat template has no system prompt; this is the one Ollama ships with the model
    "minicheck": {"messages": [{"role": "system", "content": MINICHECK_SYSTEM},
                               {"role": "user", "content": "Document: {document}\n{claim}"}],
                  "contexts": {"": {"document": "{passages}", "claim": "Claim: {sentence}"},
                               "claim_prefix": {"document": "{passages}",
                                                "claim": "Question: {question}\nClaim: {sentence}"},
                               "doc_prefix": {"document": "Question: {question}\n\n{passages}",
                                              "claim": "Claim: {sentence}"}},
                  "max_tokens": 2, "yes_means": "supported", "template_kwargs": {}},
    "granite-guardian": {"messages": [{"role": "context", "content": "{document}"},
                                      {"role": "assistant", "content": "{claim}"}],
                         "contexts": {"": {"document": "{passages}", "claim": "{sentence}"},
                                      "claim_prefix": {"document": "{passages}",
                                                       "claim": "Question: {question}\nClaim: {sentence}"},
                                      "doc_prefix": {"document": "Question: {question}\n\n{passages}",
                                                     "claim": "{sentence}"}},
                         # the reply opens with an empty think block: the yes/no is token 12 or 13
                         "max_tokens": 20, "yes_means": "not_supported",   # "yes": the risk was found
                         "template_kwargs": {"guardian_config": {"criteria_id": "groundedness"}, "think": False}},
}
assert set(CHECKER_REQUESTS) == set(CHECKER_FORMATS)
assert all(set(r["contexts"]) == set(CHECKER_CONTEXTS) for r in CHECKER_REQUESTS.values())

PROMPT = """You are the referee of a research report. Judge one sentence of the report against
the passages of the one source it cites.

The report answers this question: {question}

Sentence: {statement}

Passages from source [{index}] ({title}):
{passages}

Rule. Judge only against these passages, not against what you know is true.
- "supported": the passages back the sentence's main point. Vague wording, emphasis and
  incompleteness do not count against it.
- But it is "not_supported" if the sentence adds a specific checkable fact the passages do not give:
  a number or range, a version, a named feature or tool, or a quoted phrase (a quoted phrase must
  appear in the passages, ignoring case, punctuation and singular or plural). Also "not_supported"
  if the passages contradict it.
- "not_supported" also when the sentence's main point is not in these passages, including any
  remark about what other sources say.
- "unclear" only when you cannot tell.

Think it through, then end your reply with one JSON object and nothing after it:
{{"verdict": "supported" | "not_supported" | "unclear", "quote": "<the sentence from the passages that best supports it, or empty>", "reason": "<one short sentence>"}}
Copy the quote from the passages as exactly as you can.
"""
RETRY = "\n\nEnd your reply with the JSON object only; nothing may come after it."


def prompt_hash(prompt: str = PROMPT, retry: str = RETRY, passages: int = PASSAGE_COUNT, seed: int = SEED,
                max_tokens: int = MAX_TOKENS, temperature: float = TEMPERATURE, sampling: dict | None = None,
                checkers: dict | None = None, detail_check: int = DETAIL_CHECK_VERSION,
                remark_patterns: tuple = REMARK_PATTERNS, remark_version: int = REMARK_RULE_VERSION,
                table_rows: int = TABLE_ROWS_VERSION, extra: dict | None = None) -> str:
    """sha256 of everything in this code that decides what the referee is asked and how a reply is
    read: a change to any of it is a new referee prompt, which the bench spec pins as [referee]
    prompt_hash. The spec's own kind, checker_format, checker_context and threshold are in setup_hash."""
    text = json.dumps({"prompt": prompt, "retry": retry, "passages": passages, "seed": seed,
                       "max_tokens": max_tokens, "temperature": temperature,
                       "sampling": CHAT_SAMPLING if sampling is None else sampling,
                       "checkers": CHECKER_REQUESTS if checkers is None else checkers,
                       "top_logprobs": CHECKER_TOP_LOGPROBS, "detail_check": detail_check,
                       "remark_patterns": list(remark_patterns), "remark_version": remark_version,
                       "table_rows": table_rows, **(extra or {})}, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


PROMPT_HASH = prompt_hash()


def prompt_hash_for(scoring: int) -> str:
    """The prompt hash of a scoring version: 1 is PROMPT_HASH; 2 also covers its rule versions and every
    constant of assistant.scoring."""
    if scoring not in SCORING_VERSIONS:
        raise ValueError(f"unknown scoring version: {scoring!r}")
    if scoring == 1:
        return PROMPT_HASH
    combined = {"version": COMBINED_RULE_VERSION, "max_sources": COMBINED_SOURCES}
    return prompt_hash(detail_check=DETAIL_CHECK_V2, remark_version=REMARK_RULE_V2,
                       extra={"scoring": scoring, "splitter": SPLITTER_VERSION, "combined": combined,
                              "scoring_rules": scoring_rules()})


def setup_hash(pin: RefereePin | None, scoring: int = 1) -> str:
    """sha256 of this code's prompt hash (for the scoring version) plus the spec's referee kind, checker
    format, checker context and threshold: what a saved judgement must match to be reused."""
    kind, fmt, context, threshold = ((pin.kind, pin.checker_format, pin.checker_context, pin.threshold) if pin
                                     else ("chat", "", "", 0.5))
    text = json.dumps({"prompt_hash": prompt_hash_for(scoring), "kind": kind, "format": fmt, "context": context,
                       "threshold": float(threshold) if kind == "checker" else None}, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def describe(pin: RefereePin | None) -> str:
    if pin is None or pin.kind == "chat":
        return "chat"
    return f"checker {pin.checker_format} at {pin.threshold:g}" + (
        f" with {pin.checker_context}" if pin.checker_context else "")


def check_prompt(spec: BenchSpec) -> None:
    """BenchSpecError unless this code's referee prompt is the spec's: the same prompt_version, and
    the same prompt_hash when the spec names one (a frozen spec must)."""
    if spec.referee.prompt_version != PROMPT_VERSION:
        raise BenchSpecError(f"referee prompt version: the spec has {spec.referee.prompt_version}, this code has "
                             f"{PROMPT_VERSION}")
    pinned, ours = normal_hash(spec.referee.prompt_hash), prompt_hash_for(spec.scoring)
    if spec.frozen and not pinned:
        raise BenchSpecError("referee prompt: a frozen spec needs [referee] prompt_hash; this code's is "
                             f"{ours}")
    if pinned and pinned != ours:
        raise BenchSpecError(f"referee prompt hash: the spec has {pinned}, this code has {ours}")


@dataclass
class Statement:
    text: str
    raw: str
    citations: list[str]


REMARK_REASON = "remark about sources"   # the reason of a verdict from the remark rule (is_source_remark)


@dataclass
class Judgement:
    statement: str
    index: str
    verdict: str
    quote: str = ""
    reason: str = ""
    referee_error: str = ""      # a transient failure: not judged, judged again on a rerun
    referee_failed: bool = False  # a deterministic failure: a final "unclear"
    p_supported: float | None = None   # checker only: probability of "supported" before the detail check
    missing: list[str] | None = None   # checker only: details of the sentence the passages lack
    quote_unmatched: bool = False      # chat only: "supported" but the quote is not in the passages


_TRANSIENT_HTTP = re.compile(r"^HTTP (5\d\d|408|429)\b")


def transient(error: str) -> bool:
    """Whether a gateway error may pass on its own: the server unreachable or timing out (an httpx
    transport error), HTTP 5xx (or 408/429), or a model still loading after the reload."""
    error = (error or "").strip()
    if _TRANSIENT_HTTP.match(error):
        return True
    cls = getattr(httpx, error.split(":", 1)[0].strip(), None)
    if isinstance(cls, type) and issubclass(cls, httpx.TransportError):
        return True
    low = error.lower()
    if "not ready" in low or "loading model" in low:
        return True
    if error.startswith("{"):   # an error object in the stream
        try:
            code = json.loads(error).get("code")
        except (ValueError, AttributeError):
            return False
        return isinstance(code, int) and code >= 500
    return False


def statements(report: str) -> list[Statement]:
    """Scoring 1's claims, as written, with exact duplicate texts merged (citations unioned).
    Sentences are split as bench v1 split them; scoring 2 uses _sentences."""
    merged: dict[str, Statement] = {}
    for claim in split_claims(report, splitter=1):
        found = merged.get(claim.text)
        if found is None:
            merged[claim.text] = Statement(claim.text, claim.raw, list(claim.citations))
        else:
            found.citations += [c for c in claim.citations if c not in found.citations]
    return list(merged.values())


def stored_source_text(run_dir: Path, index: str, source: dict) -> str:
    """pages/<index>.txt if present, plus full_content when not already inside, plus the snippet."""
    page_file = Path(run_dir) / "pages" / f"{index}.txt"
    page = page_file.read_text(encoding="utf-8") if page_file.is_file() else ""
    given = source.get("full_content") or ""
    if given and squash(given) not in squash(page):
        page = page + "\n\n" + given if page else given
    snippet = source.get("snippet") or ""
    return page + "\n\n" + snippet if page and snippet else page or snippet


def last_json_object(reply: str) -> dict:
    """The last JSON object in a reply. Reasoning text before it may contain braces, so the
    greedy verify.json_object would fail; try each "{" and keep the last that decodes."""
    decoder, found, pos = json.JSONDecoder(), {}, 0
    while (start := reply.find("{", pos)) != -1:
        try:
            data, end = decoder.raw_decode(reply, start)
        except json.JSONDecodeError:
            pos = start + 1
            continue
        pos = end   # only outermost objects count; skip what lies inside this one
        if isinstance(data, dict) and "verdict" in data:
            found = data
    return found


def _windows(statement: str, text: str, count: int, whole: int) -> list[str]:
    """The best `count` windows of a source's text, or all of it when it has at most `whole` characters."""
    formatted, tables = table_rows(text)
    starts = passage_starts(statement, formatted, count=count, whole=whole)
    return [formatted] if starts is None else table_passages(formatted, tables, starts, PASSAGE_CHARS)


def combined_passages(statement: str, texts: list[str]) -> list[str]:
    """Scoring 2's passages of several sources read together, in citation order: PASSAGE_COUNT windows
    shared evenly (at least one each), no snippets, so no more text than one source alone may send."""
    count = max(1, PASSAGE_COUNT // len(texts))
    return [p for text in texts for p in _windows(statement, text, count, count * PASSAGE_CHARS)]


def referee_passages(statement: str, source: dict, text: str) -> list[str]:
    """The passages every referee kind reads: the best PASSAGE_COUNT windows, plus the search snippet.
    The windows are text.best_passages' windows, taken after markdown tables are put one row per line
    (text.table_rows); a window that starts inside a table gets the table's header row in front."""
    passages = _windows(statement, text, PASSAGE_COUNT, 2 * PASSAGE_CHARS)
    snippet = source.get("snippet") or ""
    if snippet and squash(snippet) not in squash(" ".join(passages)):
        passages.append(snippet)
    return passages


def _words(text: str) -> list[str]:
    return re.sub(r"[^\w\s]|_", " ", text.lower()).split()


MIN_ORDER_WORDS = 4   # shorter quotes match too easily by scattered words


def words_in_order(quote: str, passages: list[str], min_share: float = 0.8) -> bool:
    """True when, in at least one passage, the longest common subsequence of the quote's words
    (lowercased, punctuation stripped) and the passage's words covers min_share of the quote's words.
    Passages are tried one at a time. A quote of fewer than MIN_ORDER_WORDS words never matches here:
    it must pass quote_in_source or be flagged."""
    wanted = _words(quote)
    if len(wanted) < MIN_ORDER_WORDS:
        return False
    for passage in passages:
        have = _words(passage)
        row = [0] * (len(have) + 1)
        for word in wanted:
            prev, row = row, [0] * (len(have) + 1)
            for j, other in enumerate(have, 1):
                row[j] = prev[j - 1] + 1 if word == other else max(prev[j], row[j - 1])
        if row[-1] >= min_share * len(wanted):
            return True
    return False


def support_probability(logprobs: list[dict], yes_means: str) -> float | None:
    """P(supported) from the first answer token that reads yes or no, over the yes and no mass in its
    top logprobs (spacing and case ignored). None when no such token or no yes/no mass is found."""
    for entry in logprobs:
        if str(entry.get("token", "")).strip().lower() not in ("yes", "no"):
            continue
        mass = {"yes": 0.0, "no": 0.0}
        for alt in (entry.get("top_logprobs") or [entry]):
            word = str(alt.get("token", "")).strip().lower()
            if word in mass and isinstance(alt.get("logprob"), (int, float)):
                mass[word] += math.exp(alt["logprob"])
        total = mass["yes"] + mass["no"]
        if total <= 0:
            return None
        p_yes = mass["yes"] / total
        return round(p_yes if yes_means == "supported" else 1 - p_yes, 6)
    return None


def _fill(value, slots: dict[str, str]):
    """Each {name} of `slots` in one pass, so a brace in a filled text is never filled again."""
    if isinstance(value, str):
        return re.sub(r"\{(" + "|".join(map(re.escape, slots)) + r")\}", lambda m: slots[m.group(1)], value)
    return value


def judge_checker(statement: str, index: str, passages: list[str], gateway, tier: str, pin: RefereePin,
                  question: str = "", detail_check: int = DETAIL_CHECK_VERSION) -> Judgement:
    request = CHECKER_REQUESTS[pin.checker_format]
    context = pin.checker_context
    if context and not question.strip():
        return Judgement(statement, index, "unclear", reason=f"checker context {context} needs the question",
                         referee_failed=True)
    given = {"passages": "\n\n".join(passages), "sentence": clean_sentence(statement), "question": question.strip()}
    slots = {key: _fill(value, given) for key, value in request["contexts"][context].items()}
    messages = [{key: _fill(value, slots) for key, value in m.items()} for m in request["messages"]]
    extra = {"seed": SEED, "logprobs": True, "top_logprobs": CHECKER_TOP_LOGPROBS}
    if request["template_kwargs"]:
        extra["chat_template_kwargs"] = request["template_kwargs"]
    answer = gateway.ask(tier, messages, purpose="referee", private=True, max_tokens=request["max_tokens"],
                         temperature=0, extra_body=extra)
    if answer.error:
        if transient(answer.error):
            return Judgement(statement, index, "unclear", referee_error=answer.error[:300])
        return Judgement(statement, index, "unclear", reason="gateway error: " + answer.error[:280],
                         referee_failed=True)
    p = support_probability(getattr(answer, "logprobs", None) or [], request["yes_means"])
    if p is None:
        shown = " ".join((answer.content or "").split())[:200]
        return Judgement(statement, index, "unclear", reason="no yes/no logprobs in the reply: " + (shown or "empty"),
                         referee_failed=True)
    absent = missing(statement, passages, detail_check)
    if p < pin.threshold:
        verdict, reason = "not_supported", f"checker P(supported) {p:.3f} below {pin.threshold:g}"
    elif absent:
        verdict, reason = "not_supported", "passages lack " + ", ".join(absent)
    else:
        verdict, reason = "supported", f"checker P(supported) {p:.3f}; every detail found"
    return Judgement(statement, index, verdict, reason=reason, p_supported=p, missing=absent)


def judge(statement: str, index: str, source: dict | None, text: str, gateway, tier: str,
          pin: RefereePin | None = None, *, question: str = "", scoring: int = 1) -> Judgement:
    """One (sentence, cited source) judgement by the referee kind the pin names (chat when None).
    `question` is the question the report answers: a checker sends it as the pin's checker_context says."""
    if is_source_remark(statement):
        return Judgement(statement, index, "not_supported", reason=REMARK_REASON)
    if source is None:
        return Judgement(statement, index, "not_supported", reason="no such source")
    if not text:
        return Judgement(statement, index, "unclear", reason="source has no stored text", referee_failed=True)
    return _ask(statement, index, source.get("title", ""), text, referee_passages(statement, source, text),
                gateway, tier, pin, question, DETAIL_CHECK_V2 if scoring == 2 else DETAIL_CHECK_VERSION)


def judge_together(text: str, cited: list[tuple[str, dict, str]], gateway, tier: str, pin: RefereePin | None,
                   *, question: str) -> Judgement:
    """Scoring 2: one judgement of a sentence against its cited sources read together. `cited` holds
    (index, source, stored text) in citation order; the Judgement's index is the ones read, as "1+3"."""
    cited = cited[:COMBINED_SOURCES]
    stored = [stored_text for _, _, stored_text in cited]
    return _ask(text, "+".join(index for index, _, _ in cited), "; ".join(s.get("title") or "" for _, s, _ in cited),
                "\n\n".join(stored), combined_passages(text, stored), gateway, tier, pin, question, DETAIL_CHECK_V2)


def _ask(statement: str, index: str, title: str, text: str, passages: list[str], gateway, tier: str,
         pin: RefereePin | None, question: str, detail_check: int) -> Judgement:
    """Put the sentence and its passages to the model; `text` is where a chat referee's quote must be."""
    if pin is not None and pin.kind == "checker":
        return judge_checker(statement, index, passages, gateway, tier, pin, question, detail_check)
    prompt = PROMPT.format(question=question or "(not given)", statement=statement, index=index,
                           title=title, passages="\n---\n".join(passages))
    passing, failure = "", ""
    for attempt in (prompt, prompt + RETRY):
        answer = gateway.ask(tier, [{"role": "user", "content": attempt}], purpose="referee",
                             private=True, max_tokens=MAX_TOKENS, temperature=TEMPERATURE,
                             extra_body={"seed": SEED, **CHAT_SAMPLING,
                                         "chat_template_kwargs": {"enable_thinking": True}})
        if answer.error:
            if transient(answer.error):
                passing = answer.error
            else:
                failure = "gateway error: " + answer.error
            continue
        data = last_json_object(answer.content or "")
        verdict = str(data.get("verdict") or "").strip().lower()
        if verdict not in LABELS:
            shown = " ".join((answer.content or "").split())[:300]
            failure = "reply was not a verdict: " + shown if shown else "empty reply"
            continue
        quote, reason = str(data.get("quote") or ""), str(data.get("reason") or "")
        unmatched = verdict == "supported" and not (quote and (quote_in_source(quote, text)
                                                               or words_in_order(quote, passages)))
        return Judgement(statement, index, verdict, quote, reason, quote_unmatched=unmatched)
    if passing:   # one attempt never reached the referee: judge it again later
        return Judgement(statement, index, "unclear", referee_error=passing[:300])
    return Judgement(statement, index, "unclear", reason=failure[:300], referee_failed=True)


def statement_verdict(judgements: list[Judgement]) -> str:
    verdicts = {j.verdict for j in judgements}
    return "supported" if "supported" in verdicts else "not_supported" if "not_supported" in verdicts else "unclear"


def _sentences(report: str) -> list[dict]:
    """Scoring 2's sentences in report order, before merging: each a label, a gap or a claim, with the
    section (heading to heading) it is in. A sentence holding a gap and a claim gives one of each;
    the claim keeps the citations. `written` holds the citations in the sentence itself, not inherited ones."""
    sections = [[]]
    for line in report.split("\n## Sources", 1)[0].splitlines():
        if is_heading(bare_line(line)):
            sections.append([])
        sections[-1].append(line)
    found = []
    for section, lines in enumerate(sections):
        for claim in split_claims("\n".join(lines), splitter=SPLITTER_VERSION):
            if is_label(claim.text, claim.citations):
                parts = [("label", claim.text, claim.raw, claim.citations)]
            else:
                gap, rest = split_gap(claim.text)
                if gap and rest:
                    parts = [("gap", gap, gap, []), ("claim", rest, rest, claim.citations)]
                elif gap:
                    parts = [("gap", gap, claim.raw, claim.citations)]
                else:
                    parts = [("claim", rest, claim.raw, claim.citations)]
            # a citation is inherited only by a sentence that wrote none of its own
            own = bool(CITATION_RE.search(claim.raw)) and not claim.inherited
            found += [{"kind": kind, "text": text, "raw": raw, "citations": list(citations), "section": section,
                       "written": list(citations) if own else []}
                      for kind, text, raw, citations in parts]
    return found


def _outcome(record: dict, sources: dict, texts: dict, gateway, tier: str, pin: RefereePin | None,
             question: str) -> tuple[str, list[Judgement]]:
    """The outcome of one claim, by the spec's steps in order, and the judgements made for it."""
    statement, cited = record["judged_text"], record["citations"]
    valid = [i for i in cited if i in sources]
    if not cited:
        return "uncited", [Judgement(statement, "", "not_supported", reason="uncited")]
    if not valid:
        return "broken_only", [Judgement(statement, i, "not_supported", reason="no such source") for i in cited]
    mine = [judge(statement, i, sources[i], texts[i], gateway, tier, pin, question=question, scoring=2)
            for i in valid]
    if is_source_remark(statement):   # judge() rejected it without a call; it gets no combined one
        return "not_supported", mine
    if statement_verdict(mine) == "supported":
        return "supported", mine
    readable = [(i, sources[i], texts[i]) for i in valid if texts[i]]
    if len(readable) >= 2:
        mine.append(judge_together(statement, readable, gateway, tier, pin, question=question))
        if mine[-1].verdict == "supported":
            return "supported_together", mine
    return ("unclear" if statement_verdict(mine) == "unclear" else "not_supported"), mine


def _score_v2(report: str, sources: dict, texts: dict, question: Question, gateway, tier: str,
              pin: RefereePin | None) -> tuple[list[dict], list[Judgement], list[str]]:
    """The saved statements (exact duplicates merged, citations unioned), their judgements, and the
    accepted text the facts are looked up in."""
    sentences = _sentences(report)
    merged: dict[tuple, dict] = {}
    for sentence in sentences:
        key = (sentence["kind"], sentence["text"])
        found = merged.get(key)
        if found is None:
            merged[key] = {"text": sentence["text"], "raw": sentence["raw"],
                           "citations": list(sentence["citations"]), "written": list(sentence["written"])}
        else:
            for name in ("citations", "written"):
                found[name] += [c for c in sentence[name] if c not in found[name]]
    judgements = []
    for (kind, text), record in merged.items():
        record["judged_text"] = strip_attribution(text) if kind == "claim" else text
        record["broken"] = [i for i in record["written"] if i not in sources]   # dead and written there
        outcome, mine = ((kind, []) if kind in NOT_CLAIMS else
                         _outcome(record, sources, texts, gateway, tier, pin, question.text))
        judgements += mine
        verdict = ("supported" if outcome in ACCEPTED else
                   "not_supported" if outcome in ("uncited", "broken_only") else outcome)
        # as in scoring 1: a failed judgement could have been the one "supported"
        record.update(outcome=outcome, verdict=verdict,
                      referee_failed=verdict != "supported" and any(j.referee_failed for j in mine))
    accepted = {key: record["raw"] for key, record in merged.items() if record["outcome"] in ACCEPTED}
    for n, label in enumerate(sentences):   # a label counts only when the first claim under it is accepted
        if label["kind"] != "label":
            continue
        below = next((s for s in sentences[n + 1:] if s["kind"] == "claim"), None)
        if below and below["section"] == label["section"] and ("claim", below["text"]) in accepted:
            accepted["label", label["text"]] = label["raw"]
    keys = ("text", "raw", "citations", "verdict", "referee_failed", "outcome", "judged_text", "broken")
    return [{k: r[k] for k in keys} for r in merged.values()], judgements, list(accepted.values())


def _v2_summary(report: str, records: list[dict], accepted: list[str], texts: dict, question: Question,
                matcher_version: int) -> dict:
    """The counts scoring 2 adds to the summary."""
    count = lambda outcome: sum(r["outcome"] == outcome for r in records)
    expect = question.expect or []
    found = lambda group, where: group_hit(group, where, matcher_version) is not None
    written = [found(group, accepted) for group in expect]
    stored = [not hit and found(group, list(texts.values())) for group, hit in zip(expect, written)]
    return {"scoring": 2, "labels": count("label"), "gaps": count("gap"),
            "skipped": skipped_lines(report, splitter=SPLITTER_VERSION), "supported": count("supported"),
            "broken_only": count("broken_only"), "supported_together": count("supported_together"),
            "broken_citations": sum(len(r["broken"]) for r in records),
            "broken_statements": sum(bool(r["broken"]) for r in records),
            "facts_total": len(expect), "facts_accepted": sum(written), "facts_in_sources": sum(stored),
            "facts_absent": len(expect) - sum(written) - sum(stored)}


def _json_state(path: Path) -> tuple[int, bool] | None:
    """(scoring version, every judgement made) of a saved referee.json; None when it can't be read."""
    try:
        summary = json.loads(path.read_text(encoding="utf-8"))["summary"]
        return summary.get("scoring", 1), summary.get("complete") is True
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _csv_state(path: Path) -> tuple[int, bool] | None:
    """The same for an eval folder's referee.csv; a file from before scoring 2 has no scoring column."""
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if not rows:
            return None
        return int(rows[0].get("scoring") or 1), all(r.get("complete") == "True" for r in rows)
    except (OSError, ValueError, csv.Error):
        return None


def _keep_other_scoring(files: list[Path], scoring: int, state) -> None:
    """Before a re-score overwrites the files of another scoring version, move them to
    referee.scoring<N>.<suffix>. state(files[0]) reads their version and completeness. A kept file is
    replaced only when it is incomplete and the newer one is complete."""
    old = state(files[0])
    if old is None or old[0] == scoring:
        return
    kept = [path.with_name(f"{path.stem}.scoring{old[0]}{path.suffix}") for path in files]
    if kept[0].exists() and (not old[1] or (state(kept[0]) or (0, False))[1]):
        return
    for path, aside in zip(files, kept):
        if path.is_file():
            path.replace(aside)


def score_run(run_dir: Path, question: Question, gateway, tier: str, pin: RefereePin | None = None,
              matcher_version: int = 1, scoring: int = 1) -> dict:
    """Judge one run's report by the scoring version and write its referee.json; returns the summary.
    In the summary, `not_supported` counts every error: under scoring 2 that includes uncited and
    broken_only, and `statements` leaves out labels and gaps."""
    current_hash = prompt_hash_for(scoring)
    run_dir = Path(run_dir)
    report = (run_dir / "report.md").read_text(encoding="utf-8")
    sources = {str(s.get("index") or n): s for n, s in
               enumerate(json.loads((run_dir / "sources.json").read_text(encoding="utf-8")), start=1)}
    if scoring == 1:
        records, judgements, accepted = _score_v1(run_dir, report, sources, question, gateway, tier, pin)
    else:
        texts = {index: stored_source_text(run_dir, index, source) for index, source in sources.items()}
        records, judgements, accepted = _score_v2(report, sources, texts, question, gateway, tier, pin)
    counted = [r for r in records if r["verdict"] not in NOT_CLAIMS]
    count = lambda label: sum(r["verdict"] == label for r in counted)
    uncited = sum(not r["citations"] for r in counted)
    facts = None
    if question.expect:
        hits = sum(group_hit(group, accepted, matcher_version) is not None for group in question.expect)
        facts = round(hits / len(question.expect), 3)
    summary = {
        "statements": len(counted), "cited": len(counted) - uncited, "uncited": uncited,
        "supported": count("supported"), "not_supported": count("not_supported"),
        "unclear": count("unclear"),
        "referee_errors": sum(bool(j.referee_error) for j in judgements),
        "referee_failed": sum(r["referee_failed"] for r in counted),   # left "unclear" by a failed judgement
        "quote_unmatched": sum(j.quote_unmatched for j in judgements),   # "supported" with no matching quote
        "facts_right": facts,
        "errors_through": round(count("not_supported") / len(counted), 3) if counted else None,
        "prompt_version": PROMPT_VERSION,
        "prompt_hash": current_hash,
        "setup_hash": setup_hash(pin, scoring),
        "referee_setup": describe(pin),
        "matcher_version": matcher_version,
    }
    summary["complete"] = summary["referee_errors"] == 0   # False: some judgements were not made
    if scoring != 1:
        summary.update(_v2_summary(report, records, accepted, texts, question, matcher_version))
    path = run_dir / "referee.json"
    _keep_other_scoring([path], scoring, _json_state)
    path.write_text(json.dumps({
        "summary": summary, "caveat": REFEREE_CAVEAT, "statements": records,
        "judgements": [asdict(j) for j in judgements]}, indent=2), encoding="utf-8")
    return summary


def _score_v1(run_dir: Path, report: str, sources: dict, question: Question, gateway, tier: str,
              pin: RefereePin | None) -> tuple[list[dict], list[Judgement], list[str]]:
    """Bench v1: each claim against each cited source alone. Returns as _score_v2 does."""
    records, judgements = [], []
    for st in statements(report):
        if not st.citations:   # the pipeline promises every claim is cited
            judgements.append(Judgement(st.text, "", "not_supported", reason="uncited"))
            records.append({"text": st.text, "raw": st.raw, "citations": st.citations,
                            "verdict": "not_supported", "referee_failed": False})
            continue
        mine = []
        for index in st.citations:
            source = sources.get(index)
            text = stored_source_text(run_dir, index, source) if source is not None else ""
            mine.append(judge(st.text, index, source, text, gateway, tier, pin, question=question.text))
        judgements += mine
        verdict = statement_verdict(mine)
        # a failed judgement could have been the one "supported": it decides unless another supports
        records.append({"text": st.text, "raw": st.raw, "citations": st.citations, "verdict": verdict,
                        "referee_failed": verdict != "supported" and any(j.referee_failed for j in mine)})
    return records, judgements, [r["raw"] for r in records if r["verdict"] == "supported"]


SCORE_KEYS = ("statements", "cited", "uncited", "supported", "not_supported", "unclear",
              "referee_errors", "referee_failed", "quote_unmatched", "facts_right", "errors_through", "prompt_version", "prompt_hash",
              "referee_sha256", "complete", "setup_hash", "referee_setup",
              # scoring 2 only, empty under scoring 1
              "scoring", "labels", "gaps", "skipped", "broken_only", "supported_together", "broken_citations",
              "broken_statements", "facts_total", "facts_accepted", "facts_in_sources", "facts_absent",
              "matcher_version")


def _bench_questions(spec: BenchSpec) -> dict[str, Question]:
    """Every question of every split by id. A file that doesn't exist yet is skipped."""
    found: dict[str, Question] = {}
    for paths in spec.questions.values():
        for path in paths:
            if Path(path).is_file():
                found.update({q.id: q for q in load_questions(path)})
    return found


def _referee_sha256(spec: BenchSpec, env, hasher) -> str:
    """The hash of the referee file in use: the pinned one (the pin check just proved it)."""
    return normal_hash(spec.referee.sha256 or hasher(Path(env[spec.referee.gguf_env])))


def _earlier_summary(run_dir: Path, spec: BenchSpec, sha: str) -> dict | None:
    """The run's referee.json summary when the same prompt (version and hash) and referee file made
    it and every judgement was made (an incomplete one is judged again)."""
    path = run_dir / "referee.json"
    if not path.is_file():
        return None
    try:
        summary = json.loads(path.read_text(encoding="utf-8"))["summary"]
    except (ValueError, KeyError):
        return None
    same = (summary.get("complete") is True and summary.get("prompt_version") == spec.referee.prompt_version
            and summary.get("prompt_hash") == prompt_hash_for(spec.scoring) and "referee_failed" in summary
            and summary.get("setup_hash") == setup_hash(spec.referee, spec.scoring)
            and normal_hash(summary.get("referee_sha256")) == sha
            and summary.get("matcher_version", 1) == spec.matcher_version)
    return summary if same else None


def _manifest_bench(eval_dir: Path) -> dict | None:
    path = Path(eval_dir) / "manifest.json"
    if not path.is_file():
        return None
    bench = json.loads(path.read_text(encoding="utf-8")).get("bench")
    return bench if isinstance(bench, dict) else None


def score_eval(eval_dir: Path, spec: BenchSpec, settings: Settings, gateway, *, env=os.environ,
               reloader=reload_model, hasher=sha256_file, served=None, committed_ledger: str | None = None,
               repo_root: Path | None = None) -> list[dict]:
    """Referee every run of a finished eval that ended with a report; write referee.csv and referee.md.

    Checked before anything is judged: the referee prompt is the spec's (check_prompt); for a bench
    eval, its question files are unchanged since the run (manifest bench.question_files) and, on the
    test split, its attempt is in the committed ledger (committed_ledger: the ledger's text at HEAD);
    the referee GGUF matches the pin. The candidate model is then unloaded once, so the referee
    loads fresh, and llama-swap must report serving that same file (served(base_url, model) ->
    model_path, default served_model_path; it fails closed). A run folder whose referee.json came
    from the same prompt and referee file is reused; one of another scoring version is judged again
    and kept as referee.scoring<N>.json, and the eval folder's files as referee.scoring<N>.csv and .md. PrivacyError and TierNotReady propagate."""
    eval_dir = Path(eval_dir)
    check_prompt(spec)
    bench = _manifest_bench(eval_dir)
    if bench is not None:
        problems = question_file_problems(bench, Path(repo_root or REPO_ROOT))
        if problems:
            raise BenchSpecError(f"{eval_dir.name}: " + "; ".join(problems))
        if bench.get("split") == "test" and eval_dir.name not in committed_eval_ids(committed_ledger):
            raise BenchSpecError(f"{eval_dir.name}: its test attempt is not in the committed ledger at HEAD; "
                                 "commit results/bench_ledger.csv first")
    check_referee_pin(spec, env, hasher)
    sha = _referee_sha256(spec, env, hasher)
    questions = _bench_questions(spec)
    with (eval_dir / "summary.csv").open(encoding="utf-8") as handle:
        wanted = [row for row in csv.DictReader(handle) if row.get("outcome") == "ok"]
    for row in wanted:
        if row["question"] not in questions:
            raise BenchSpecError(f"question '{row['question']}' of {eval_dir.name} is in no question "
                                 "file of the bench spec")
    reloader(settings, spec.referee.tier)
    check_served_model(settings.tier(spec.referee.tier), env.get(spec.referee.gguf_env, ""), "referee GGUF",
                       strict=True, fetch=served or served_model_path)
    rows = []
    for row in wanted:
        run_dir = Path(settings.runs_dir) / row["run_id"]
        summary = _earlier_summary(run_dir, spec, sha)
        if summary is not None:
            summary.setdefault("matcher_version", 1)   # an older summary was scored by v1
        else:
            summary = score_run(run_dir, questions[row["question"]], gateway, spec.referee.tier, spec.referee,
                                 matcher_version=spec.matcher_version, scoring=spec.scoring)
            summary["referee_sha256"] = sha
            path = run_dir / "referee.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["summary"] = summary
            path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        rows.append({"question": row["question"], "run": row.get("run", ""), "mode": row.get("mode", ""),
                     "run_id": row["run_id"], **{key: summary.get(key) for key in SCORE_KEYS}})
    fields = ("question", "run", "mode", "run_id", *SCORE_KEYS)
    _keep_other_scoring([eval_dir / "referee.csv", eval_dir / "referee.md"], spec.scoring, _csv_state)
    with (eval_dir / "referee.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    (eval_dir / "referee.md").write_text(referee_markdown(eval_dir.name, rows), encoding="utf-8")
    return rows


def referee_markdown(name: str, rows: list[dict]) -> str:
    lines = [f"# Referee scores: {name}", "", REFEREE_CAVEAT, "",
             "| question | run | facts_right | errors_through | referee_failed | complete |", "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['question']} | {r['run']} | {r['facts_right']} | {r['errors_through']} | "
                     f"{r['referee_failed']} of {r['statements']} | {r['complete']} |")
    return "\n".join(lines) + "\n"
