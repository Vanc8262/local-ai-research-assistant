"""The referee's detail check (no model). Sentences are made up in the style of dev reports, not
taken from the labelled calibration pairs, so no holdout pair shapes the patterns."""
from assistant.detail_check import DETAIL_CHECK_VERSION, details, missing

PASSAGES = ["Q8_0 6.15 +0.01 (+0.2%) Indistinguishable from FP16. Q4_K_M 6.32 +0.18 (+2.9%) Minimal impact.",
            "Local Deep Research 1.10.7 was released. Training took three weeks on 1,024 GPUs.",
            "GPT-4o is described as \"the sweet spot\" for most users."]


def test_version_is_an_int():
    assert isinstance(DETAIL_CHECK_VERSION, int) and DETAIL_CHECK_VERSION >= 1


def test_details_finds_identifiers_numbers_and_quotes_once():
    assert details('Q4_K_M adds 2.9% [3], and Q4_K_M is "the sweet spot".') == ["the sweet spot", "Q4_K_M", "2.9"]


def test_citation_leftovers_are_not_details():
    assert details("HNSW builds a layered graph [1][2] , , , .") == []
    assert details("It is fast [12, 13] and [4-6] small.") == []


def test_plain_words_have_no_details():
    assert details("Flash Attention lowers memory use for long prompts.") == []


def test_backed_details_pass():
    assert missing("Another benchmark shows a +0.01 (+0.2%) increase versus FP16 [2].", PASSAGES) == []
    assert missing("Q4_K_M adds about 2.9% perplexity.", PASSAGES) == []


def test_unbacked_details_are_listed():
    assert missing("Q5_K_M adds 1.1% perplexity.", PASSAGES) == ["Q5_K_M", "1.1"]
    assert missing("LDR 1.10.7 came out in 2024.", PASSAGES) == ["2024"]


def test_numbers_match_whole_numbers_only():
    assert missing("It ran on 24 GPUs.", PASSAGES) == ["24"]          # 1,024 is not 24
    assert missing("Version 1.10 is current.", PASSAGES) == ["1.10"]   # 1.10.7 is not 1.10
    assert missing("It used 6.1 points.", PASSAGES) == ["6.1"]         # 6.15 is not 6.1


def test_thousands_separators_spelled_numbers_and_identifier_spelling():
    assert missing("Training used 1024 GPUs for 3 weeks.", PASSAGES) == []
    assert missing("gpt4o is the default.", PASSAGES) == []


def test_quoted_phrases_ignore_spacing_and_quote_style():
    assert missing("It is called “the  sweet spot”.", PASSAGES) == []
    assert missing('It is called "the best choice".', PASSAGES) == ["the best choice"]


def test_unicode_dashes_split_ranges():
    assert missing("It saves 0.18–0.2 points.", PASSAGES) == []
    assert missing("It saves 25–40% of memory.", PASSAGES) == ["25", "40"]


def test_passages_may_be_one_string():
    assert missing("Q8_0 scores 6.15.", " ".join(PASSAGES)) == []
