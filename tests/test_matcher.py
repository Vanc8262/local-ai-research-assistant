"""Matcher v2 (assistant/matcher.py): opt-in fact matching; v1 must stay the fact_pattern behaviour."""
from pathlib import Path

import pytest

from assistant import matcher
from assistant.bench_spec import BenchSpecError, load_bench
from assistant.evaluate import Question, fact_pattern, load_questions
from assistant.matcher import Match, group_hit, match, normalize, verb_forms, word_forms

ROOT = Path(__file__).resolve().parent.parent

SAMPLE_TEXTS = [
    "The event loop yields control; BM25 uses term frequency. Tokens: 11,434 and 6 pillars.",
    "super() follows __mro__ and Q4_K_M quantization; C30 is not C3.",
    "Indices and queries, caching, Two-Phase Commit, context precision.",
    "",
]


def test_constants():
    assert matcher.MATCHER_VERSIONS == (1, 2) and matcher.MATCHER_VERSION_DEFAULT == 1


def _all_terms():
    terms = []
    for path in sorted((ROOT / "evals").glob("*questions*.toml")):
        for question in load_questions(path):
            terms += [term for group in (question.expect or []) for term in group]
    return terms


def test_v1_parity_with_fact_pattern_on_every_expected_term():
    terms = _all_terms()
    assert terms
    texts = SAMPLE_TEXTS + [" ".join(terms)]
    for term in terms:
        for text in texts:
            assert (match(term, text, 1) is not None) == bool(fact_pattern(term).search(text)), (term, text)
            hit = match(term, text, 1)
            assert hit is None or hit.kind == "exact"


@pytest.mark.parametrize("term,text", [
    ("Event-loop", "the event loop runs"),
    ("event loop", "the Event-Loop runs"),
    ("11,434", "about 11434 tokens"),
    ("11434", "about 11,434 tokens"),
    ("11\u202f434", "about 11434 tokens"),
    ("11\u202f434", "about 11434 tokens"),
    ("11_434", "about 11434 tokens"),
    ("fine", "a \ufb01ne point"),          # NFKC: the fi ligature
    ("STRASSE", "Straße"),                  # casefold: ß -> ss
    ("six pillars", "the 6 pillars"),
    ("6 pillars", "the six pillars"),
    ("context_precision", "the context precision score"),
    ("indices", "the index grows"),
    ("queries", "one query only"),
    ("yielded control", "it will yield control"),
    ("caching", "we cache results"),
    ("a-b", "a\u2013b"),
    ("a-b", "a\u2212b"),
])
def test_v2_positive(term, text):
    assert match(term, text, 2) is not None, (term, text)


@pytest.mark.parametrize("term,text", [
    ("1,23", "the value 123"),              # not a thousands group
    ("one", "1 thing"),                     # "one" is not mapped
    ("1", "one thing"),
    ("C3", "C30 is different"),
    ("C3", "AC3"),
    ("six pillars", "7 pillars"),
    ("event loop", "eventloop"),
    ("cat", "category"),
])
def test_v2_negative(term, text):
    assert match(term, text, 2) is None, (term, text)


def test_v1_does_not_apply_v2_rules():
    assert match("Event-loop", "the event loop runs", 1) is None
    assert match("indices", "the index grows", 1) is None
    assert match("six pillars", "6 pillars", 1) is None


@pytest.mark.parametrize("term", ["super()", "__mro__", "Q4_K_M", "a.b", "C++", "[x]"])
def test_regex_characters_are_escaped(term):
    assert match(term, f"see {term} here", 2).kind == "exact"
    assert match(term, "see zzz here", 2) is None
    assert match(term, "see sXpeXrXX here", 2) is None


def test_regex_characters_escaped_in_normalized_path():
    assert match("a.b", "a-b", 2) is None            # "." is literal: "a.b" is not "a b"
    assert match("super()", "SUPER() works", 2).kind == "exact"
    assert match("Q4_K_M", "q4 k m quant", 2).kind == "normalized"


@pytest.mark.parametrize("term,text,kind", [
    ("event loop", "the event loop", "exact"),
    ("event loop", "the event loops", "exact"),          # v1 optional s
    ("event loop", "the Event-loop", "normalized"),
    ("11,434", "11434", "normalized"),
    ("six pillars", "6 pillars", "number_word"),
    ("6 pillars", "six pillars", "number_word"),
    ("indices", "index", "plural"),
    ("queries", "query", "plural"),
    ("query", "queries", "plural"),
    ("yielded control", "yield control", "lemma"),
    ("caching", "cache", "lemma"),
    ("cache", "caching", "lemma"),
])
def test_kinds(term, text, kind):
    hit = match(term, text, 2)
    assert hit is not None and hit.kind == kind
    assert hit.term == term


def test_exact_comes_first_and_v1_never_reports_other_kinds():
    for term, text in [("event loop", "event loop"), ("indices", "index"), ("caching", "cache")]:
        hit = match(term, text, 1)
        assert hit is None or hit.kind == "exact"


def test_snippet_comes_from_the_original_text_and_is_short():
    text = "x" * 100 + " The Event-loop spins. " + "y" * 100
    hit = match("event loop", text, 2)
    assert hit.kind == "normalized" and "Event-loop" in hit.snippet and len(hit.snippet) <= 60
    long_hit = match("abc", "abc " * 50, 2)
    assert len(long_hit.snippet) <= 60


def test_snippet_falls_back_to_normalized_text():
    hit = match("11,434", "tokens 11434 seen", 2)
    assert hit.snippet and "11434" in hit.snippet


def test_match_is_a_frozen_dataclass():
    hit = Match("a", "exact", "a")
    with pytest.raises(Exception):
        hit.kind = "x"


def test_group_hit_is_first_term_over_texts():
    hit = group_hit(["nothing", "event loop", "loop"], ["a", "the Event-loop", "loop"], 2)
    assert hit.term == "event loop" and hit.kind == "normalized"
    assert group_hit(["zzz"], ["a b"], 2) is None
    assert group_hit(["a"], [], 2) is None
    assert group_hit(["indices"], ["the index"], 1) is None
    assert group_hit(["Index"], ["the index"], 1).kind == "exact"


def test_unknown_version_is_rejected():
    with pytest.raises(ValueError):
        match("a", "a", 3)


def test_normalize_rules():
    assert normalize("Event-Loop_X\u2014Y") == "event loop x y"
    assert normalize("11,434 and 1,23") == "11434 and 1,23"
    assert normalize("  two   three ") == "2 3"
    assert normalize("one stone") == "one stone"
    assert normalize("twenty-one") == "20 one"
    assert normalize("network") == "network"       # whole words only
    assert normalize("twofold") == "twofold"


def test_word_forms():
    assert {"index", "indices", "indexes"} <= word_forms("index")
    assert {"matrix", "matrices"} <= word_forms("matrices")
    assert "query" in word_forms("queries") and "queries" in word_forms("query")
    assert "day" in word_forms("days") and "daies" not in word_forms("day")   # ies only after a consonant
    assert {"child", "children"} <= word_forms("children")
    assert word_forms("c3") == {"c3"} and word_forms("go") == {"go"}
    assert "analyses" in word_forms("analysis") and "axes" in word_forms("axis")


def test_verb_forms():
    assert {"cache", "caching", "cached"} <= verb_forms("cache")
    assert "cache" in verb_forms("caching") and "cache" in verb_forms("cached")
    assert "yield" in verb_forms("yielded") and "yielded" in verb_forms("yield")
    assert verb_forms("run") == {"run"} and verb_forms("py3k") == {"py3k"}


def test_bench_spec_matcher_version(tmp_path):
    spec_path = ROOT / "evals" / "bench_v1.toml"
    assert load_bench(spec_path).matcher_version == 1
    text = spec_path.read_text(encoding="utf-8")

    def variant(value):
        path = tmp_path / f"bench{value}.toml"
        path.write_text(f"matcher_version = {value}\n" + text, encoding="utf-8")
        return path

    assert load_bench(variant(2)).matcher_version == 2
    assert load_bench(variant(1)).matcher_version == 1
    for bad in (3, "2.0", "true"):
        with pytest.raises(ValueError):
            load_bench(variant(bad))
    assert issubclass(BenchSpecError, ValueError)


def test_facts_found_uses_the_version():
    question = Question(id="q", text="?", expect=[["event loop"], ["indices"]])
    report = "# q\n\nThe Event-loop is busy; the index shrinks.\n\n## Sources\n[1] x"
    assert question.facts_found(report) == 0.0
    assert question.facts_found(report, matcher_version=2) == 1.0


def test_snippet_uses_whole_words_of_the_original():
    hit = match("event loop", "the prevent loop. x yyy Event-loop", 2)
    assert hit.kind == "normalized" and "Event-loop" in hit.snippet


@pytest.mark.parametrize("term,text", [("str", "a string here"), ("string", "a str here"),
                                       ("dur", "during it"), ("during", "the dur is"),
                                       ("us", "uses it"), ("uses", "we us it"), ("y", "yes"), ("yes", "a y axis")])
def test_short_stems_do_not_match(term, text):
    assert match(term, text, 2) is None


def test_stems_of_enough_letters_still_match():
    assert match("caching", "a cache", 2).kind == "lemma"
    assert match("uses", "one use", 2).kind == "plural"
    assert match("cities", "a city", 2).kind == "plural"


@pytest.mark.parametrize("text,expected", [
    ("11,434", "11434"), ("11\u202f434", "11434"), ("11\u00a0434", "11434"), ("11\u2009434", "11434"),
    ("11_434", "11434"), ("1,234,567", "1234567"),
    ("0.123 456", "0.123 456"), ("0.123,456", "0.123,456"), ("chapter 3 100 tokens", "chapter 3 100 tokens")])
def test_thousands_separators(text, expected):
    assert normalize(text) == expected


def test_evaluate_rejects_a_bad_matcher_version(tmp_path):
    from assistant.evaluate import run_eval
    for bad in (3, True, 2.0, "2"):
        with pytest.raises(ValueError):
            run_eval(None, [], [], matcher_version=bad)
