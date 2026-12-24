import csv
from pathlib import Path

import pytest

from assistant.referee import statements
from assistant.remarks import is_source_remark
from assistant.scoring import is_gap, is_label, split_gap, strip_attribution
from assistant.verify import skipped_lines, split_claims

RESULTS = Path(__file__).resolve().parents[1] / "results"
INITIALS = "The original guide to this method was first written by A. Wiggins at Heroku [1]. It lists twelve factors [1]."


@pytest.mark.parametrize("text", ["Context Recall", "Answer relevancy ,", "Context precision and context recall",
                                  "Context Entities Recall", "Recall@K and MRR", "Noise Sensitivity"])
def test_labels(text):
    assert is_label(text, ["2"])


@pytest.mark.parametrize("text", [
    "Redis supports transactions", "Supports transactions", "It is fast", "Uses 4 GB", "Context Recall.",
    "These metrics evaluate several dimensions of RAG architectures , :",
    "The ability of the retrieval system to identify relevant and focused context passages",
    "Redis cannot shard", "Redis doesn't shard", "Latency matters", ""])
def test_not_labels(text):
    assert not is_label(text, ["2"])


def test_uncited_text_is_never_a_label():
    assert not is_label("Context Recall", [])


@pytest.mark.parametrize("text", [
    "The provided sources do not specify what the 'L' in the SOLID object-oriented design principles requires .",
    "The provided sources do not contain information explaining what the three numbers of a semantic version "
    "such as 2.4.1 mean or when each should be increased .",
    "The sources do not say who first stated the principle.",
    "None of the sources mention the release date.",
    "No source mentions the release date.",
    "However, the retrieved sources don't explicitly describe the eviction order."])
def test_gaps(text):
    assert is_gap(text) and split_gap(text) == (text, "")


@pytest.mark.parametrize("text", [
    "The data source does not support joins", "Data sources do not include row versions by default",
    "Open-source models do not include a licence fee",
    "Source mentions the five principles of SOLID, but it does not define the 'L'",
    # a second claim hides behind the gap: the sentence stays a claim
    "The sources do not say who wrote it, but it was 2009.",
    "The sources do not say who wrote it, although Redis was first released in 2009.",
    "The sources do not say who wrote it; Redis was first released in 2009.",
    "The sources do not say who wrote it but Redis was first released in 2009.",
    "The sources do not say who wrote it, only that Redis was first released in 2009."])
def test_not_gaps(text):
    assert not is_gap(text) and split_gap(text) == ("", text)


@pytest.mark.parametrize("cut", [", but", "; however,", ", however,"])
def test_split_gap_cuts(cut):
    gap, claim = "The sources do not name the author", "Redis was first released in 2009."
    text = f"{gap}{cut} {claim}"
    assert split_gap(text) == (gap, claim) and not is_gap(text)


def test_mixed_gap_keeps_the_claim():
    gap, claim = split_gap("The sources do not provide a detailed description of how random forest constructs its "
                           "ensemble compared to gradient boosting, but one source notes that using a random forest "
                           "allows the creation of class weights")
    assert is_gap(gap)
    assert strip_attribution(claim) == "using a random forest allows the creation of class weights"


def test_attribution():
    assert strip_attribution("Some sources state that AWS offers read-after-write consistency since December 2020 .") \
        == "AWS offers read-after-write consistency since December 2020 ."
    mixed = "One source states the sum equals 3, but the overwhelming consensus from other sources is 4."
    assert strip_attribution(mixed) == mixed      # another remark is left in X, so nothing is stripped
    plain = "Redis supports transactions ."
    assert strip_attribution(plain) == plain


def test_calibration_remarks_stay_rejected():
    remarks = []
    for name in ("calibration_v1.csv", "calibration_v1_extra.csv", "calibration_v1_holdout.csv"):
        with open(RESULTS / name, encoding="utf-8-sig", newline="") as handle:
            remarks += [r["statement"] for r in csv.DictReader(handle)
                        if r["label"] == "not_supported" and is_source_remark(r["statement"])]
    assert remarks
    assert [strip_attribution(s) for s in remarks] == remarks


def test_splitter_keeps_initials_together():
    assert len(split_claims(INITIALS)) == 2
    assert len(split_claims(INITIALS, splitter=1)) == 3


def test_splitter_still_splits_after_citations_and_sentence_ends():
    report = ("The method was written down by the engineers at Heroku [1]. It lists twelve factors [1].\n"
              "The method was written down by J. K. Wiggins. It lists twelve separate factors for web apps [2].")
    assert [c.text.split()[0] for c in split_claims(report)] == ["The", "It", "The", "It"]


def test_referee_keeps_the_v1_splitter():
    assert len(statements(INITIALS)) == 3


def test_skipped_lines():
    report = ("# Metrics\n\n| Metric | Meaning |\n|---|---|\n| Recall | share found |\n\n"
              "Context Recall\n\n```\n\n---\n"
              "A real claim that is long enough to be kept by the splitter [1].\n\n## Sources\n\n[1] x\n"
              "[2] Title https://example.org\n")
    assert skipped_lines(report) == 5
    assert skipped_lines(report, splitter=1) == 5


@pytest.mark.parametrize("text", [
    "The sources do not say who wrote it, and Redis was released in 2009.",
    "The sources do not say who wrote it, so it was probably Salvatore Sanfilippo.",
    "The sources do not say who wrote it, which was released in 2009.",
    "The sources do not say who wrote it, however Redis was released in 2009.",
    "The sources do not say who wrote it however Redis was released in 2009.",
    "The sources do not say who wrote it, as Redis predates its own documentation.",
    "The sources do not mention it because Redis never supported transactions.",
    "The sources do not state a date: Redis was released in 2009.",
    "The sources do not state a date - Redis was released in 2009.",
    "The sources do not state a date — Redis was released in 2009.",
    "The sources do not state a date (Redis was released in 2009).",
    "The sources do not mention any limit, meaning Redis has no size limit.",
    "No source states otherwise: Redis is single threaded.",
    "The sources do not say who proposed Plan B. Redis was released in 2009 [1]."])
def test_gap_hiding_a_claim(text):
    assert not is_gap(text) and split_gap(text) == ("", text)


@pytest.mark.parametrize("tail", ["nor when", "and what it costs", "and how", "and when", "and where", "and why",
                                  "and who", "and whether it shards", "and do not say when",
                                  "and does not say when"])
def test_gap_that_continues(tail):
    assert is_gap(f"The sources do not say who wrote it, {tail}.")


@pytest.mark.parametrize("text", [
    "They differ greatly", "Both scale well", "Not thread safe", "No native sharding", "Only Linux", "Yes", "No",
    "Much faster than Flask", "Written in C", "Kafka > RabbitMQ", "GPL, not MIT", "Python creator: Guido van Rossum",
    "Redis Lacks Joins", "Postgres Locks Rows", "Kafka Scales Horizontally", "Python Dropped Support",
    "Rust Drops Values", "Redis Adds Streams", "Nginx Handles Load", "Caching Improves Latency",
    "Compression Reduces Size", "Git Keeps History", "Client Sends Headers", "Worker Reads Queue",
    "Server Writes Logs", "Failover Works", "Migration Takes Hours"])
def test_short_claims_are_not_labels(text):
    assert not is_label(text, ["2"])


@pytest.mark.parametrize("text", [
    "A source report is generated nightly.", "A source note is attached.", "Many sources report errors to Sentry.",
    "Several sources note fields in the header.", "Some sources claim tokens expire."])
def test_nouns_are_not_attributions(text):
    assert strip_attribution(text) == text


@pytest.mark.parametrize("lead", ["One source states", "Another source says that", "The source also notes",
                                  "A source reports", "Some sources say", "Many sources report that",
                                  "Other sources also claim that", "Multiple sources suggest"])
def test_attribution_verb_forms(lead):
    assert strip_attribution(f"{lead} Redis supports transactions.") == "Redis supports transactions."
