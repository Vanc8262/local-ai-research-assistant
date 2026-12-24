"""The referee's detail check (no model). Sentences are made up in the style of dev reports, not
taken from the labelled calibration pairs, so no holdout pair shapes the patterns. The version 5 tests are
the exception: they read gold bench pairs."""
import re
from pathlib import Path

import pytest

from assistant.detail_check import (DETAIL_CHECK_VERSION, DETAIL_CHECK_VERSIONS, clean_sentence, details,
                                    missing)

SHEET = Path(__file__).parents[1] / "results" / "gold_bench" / "gold_bench_sheet.md"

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


UNIT_PASSAGES = ["The card has 8 GB of memory and a 128,000-token window. It runs 3.5 times faster.",
                 "Each step takes 200 ms. Qwen3.5 and GPT-4o-mini were tested; the H100 was used. Price 3.50."]


def test_numbers_with_units_glued_on_are_checked_as_numbers():
    assert details("It needs 8GB and 128k tokens.") == ["8GB", "128k"]
    assert missing("It needs 8GB, a 128k window, is 3.5x faster at 200ms.", UNIT_PASSAGES) == []
    assert missing("It needs 16GB.", UNIT_PASSAGES) == ["16GB"]


def test_trailing_zeros_do_not_matter():
    assert missing("The price is 3.5.", UNIT_PASSAGES) == []
    assert missing("It is 3.50 times faster.", ["It runs 3.5 times faster."]) == []
    assert missing("It is 3.55 times faster.", ["It runs 3.5 times faster."]) == ["3.55"]


def test_identifiers_do_not_run_on_into_longer_names():
    assert missing("Qwen3 was tested.", UNIT_PASSAGES) == ["Qwen3"]
    assert missing("GPT-4o was tested.", UNIT_PASSAGES) == ["GPT-4o"]
    assert missing("Qwen3.5 and GPT-4o-mini were tested on the H100.", UNIT_PASSAGES) == []


def test_quoted_phrases_match_whole_words():
    assert missing('It is "very fast".', ["Use everyfastener here."]) == ["very fast"]
    assert missing('It is "very fast".', ["It is Very, fast!"]) == []


def test_markdown_escapes_in_pages_are_dropped():
    assert missing("Q5_K_M and Q6_K both fit.", [r"Q5\_K\_M is larger than Q6\_K here."]) == []
    assert missing("Q3_K_S fits.", [r"Q5\_K\_M is larger than Q6\_K here."]) == ["Q3_K_S"]


def test_a_name_with_a_size_inside_stays_one_detail():
    assert details("Mistral-7B-v0.3 and Phi-3-mini-4k ran; 13B did not.") == ["Mistral-7B-v0.3", "Phi-3-mini-4k", "13B"]
    assert missing("Mistral-7B-v0.3 ran.", ["We ran Mistral-7B-v0.3 twice."]) == []
    assert missing("Mistral-7B-v0.3 ran.", ["We ran Mistral-7B twice."]) == ["Mistral-7B-v0.3"]


def test_a_lowercase_prose_prefix_does_not_make_a_name():
    assert details("Runs on sub-8GB cards.") == ["8GB"]
    assert details("Fits in up-to-8GB of VRAM.") == ["8GB"]
    assert missing("Runs on sub-8GB cards.", ["Needs 8GB of VRAM."]) == []


def test_bracketed_arxiv_ids_are_citations():
    assert details("Attention is costly [2205.14135], , [2307.08691v2].") == []
    assert clean_sentence("It is fast [2205.14135].") == "It is fast ."


def test_quoted_phrase_edge_punctuation_is_not_part_of_the_phrase():
    assert details('The results are "approximate nearest neighbors," meaning recall is traded for speed.') == [
        "approximate nearest neighbors"]
    passages = ["Approximate nearest neighbor search trades recall for speed.", "These are approximate nearest neighbors"]
    assert missing('The results are "approximate nearest neighbors," meaning recall is traded.', passages) == []


def test_superscript_and_caret_exponents_match_each_other():
    sentence = "It drops cost from quadratic (O(n²)) to linear (O(n))."
    for passage in ("Cost is O(n²) before.", "Cost is O(n^2) before.", "Cost is O(n2) before."):
        assert missing(sentence, passage) == []
    assert missing("Cost is O(n^2).", "Cost is O(n²).") == []
    assert missing(sentence, "Cost is O(n^3) before.") == ["n2"]


def test_quoted_phrases_match_singular_and_plural():
    assert missing('There is a significant "semantic gap" between them.', "The semantic gaps remain.") == []
    assert missing('The "semantic gaps" remain.', "There is a semantic gap here.") == []
    assert missing('It uses "K-quants" for weights.', "K-quant formats are used.") == []
    assert missing('It uses "box" shapes.', "Boxing is a sport.") == ["box"]
    assert missing('It uses "bus" lines.', "A buses lines list.") == []


def test_es_plural_only_for_sibilant_stems():
    assert missing('He says "he does" it.', "He said he do it.") == ["he does"]
    assert missing('It "goes" far.', "It go far.") == ["goes"]
    assert missing('It "uses" less.', "It us less.") == ["uses"]
    assert missing('See "ones" here.', "See on here.") == ["ones"]
    assert missing('It uses "boxes" here.', "A box here.") == []
    assert missing('It uses "box" here.', "Many boxes here.") == []
    assert missing('It uses "matches" here.', "One match here.") == []
    assert missing('It uses "buses" here.', "One bus here.") == []
    assert missing('It uses "semantic gaps" here.', "A semantic gap here.") == []


def test_unbacked_quoted_phrase_still_missing_and_ids_stay_strict():
    assert missing('Models "think critically" here.', "Models think about things.") == ["think critically"]
    assert missing("Qwen3 is used.", "Qwen3.5 is used.") == ["Qwen3"]
    assert missing("It ran on 24 GPUs.", PASSAGES) == ["24"]


def test_version_is_four():
    assert DETAIL_CHECK_VERSION == 4


@pytest.mark.parametrize("sentence,passage,absent", [
    ("It tracks the F2 score.", "We report the F2-score.", []),
    ("MCC is better than the F1 score.", "MCC beats F1score here.", []),
    ("It uses GPT-4o for grading.", "We used GPT-4o-mini for grading.", ["GPT-4o"]),
    ("GPT-4o mini is cheap.", "GPT-4o-mini is cheap.", []),
    ("Qwen3 is used.", "Qwen3.5 is used.", ["Qwen3"]),
    ("Each function ($F_{m+1}$) corrects its predecessor ($F_m$).", "Each tree corrects the last one.", []),
    ("The rate is $\\eta = 0.1$.", "The rate is small.", ["0.1"]),
    ("It costs $5 and then $10 more.", "It is cheap.", ["5", "10"]),   # dollar amounts are not formulas
    ("It costs $5 per GPT_4 use, $10 at most.", "It is cheap.", ["GPT_4", "5", "10"]),
    ("Set $max_depth$ first.", "Set the depth first.", ["max_depth"]),  # a prose word: not a formula
    ("The score $$S_{\\text{F1}}$$ is used.", "A score is used.", []),
    ("It tracks the F2 score.", "We report the F2-scores.", ["F2"]),     # the joined word must end there
    ("It uses $GPT_4$ for grading.", "A model grades.", ["GPT_4"]),       # names in formulas stay checked
    ("It supports $top_k$ sampling.", "It samples.", ["top_k"]),
    ("It uses $bf16_x$ weights.", "It uses bf16.", ["bf16_x"]),
    ("Uses $Q4_K_M$ quantization.", "We use Q4_K_M.", []),
    ("Uses $Q4_K_M$ quantization.", "Q4 is used.", ["Q4_K_M"]),
    ("Set $a and GPT_4 at $b.", "It is 5.", ["GPT_4"]),                   # prose between dollar signs
    ("It is $5 a GPT_4 run (in US$).", "It is 5.", ["GPT_4"]),
    ("Set $A to use GPT_4 or $B.", "It is 5.", ["GPT_4"]),
    ("The $L_2$ norm, $k_{max}$ and $\\eta_t$ are set.", "All are set.", []),
    ("It ran Qwen3 2 times.", "Qwen3-2 ran", ["Qwen3"]),                  # the joined word starts with a letter
    ("The $R_0.95$ value is high.", "The value is high.", []),           # a decimal subscript goes whole
])
def test_version_5(sentence, passage, absent):
    assert missing(sentence, passage, version=5) == absent


def test_version_4_unchanged():
    assert missing("It tracks the F2 score.", "We report the F2-score.") == ["F2"]
    assert missing("MCC is better than the F1 score.", "MCC beats F1score here.") == ["F1"]
    assert missing("Each function ($F_m$) is small.", "It is small.") == ["F_m"]


def test_unknown_version_is_refused():
    assert DETAIL_CHECK_VERSIONS == (4, 5)
    with pytest.raises(ValueError):
        missing("Qwen3 is used.", "Qwen3 is used.", version=3)


def _gold_pair(pair_id):
    section = re.search(rf"^## {pair_id}\b.*?(?=^## |\Z)", SHEET.read_text(encoding="utf-8"), re.M | re.S).group(0)
    lines = section.splitlines()
    sentence = next(line for line in lines if line.startswith("Sentence: "))[len("Sentence: "):]
    return sentence, "\n".join(line[2:] for line in lines if line.startswith("> "))


@pytest.mark.parametrize("pair_id,backed", [("g021", True), ("g080", True), ("g088", True),
                                            ("g047", False), ("g111", False)])
def test_gold_false_alarms(pair_id, backed):
    sentence, passages = _gold_pair(pair_id)
    assert (missing(sentence, passages, version=5) == []) is backed
