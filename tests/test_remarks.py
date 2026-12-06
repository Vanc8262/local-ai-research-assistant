"""The source-remark rule: sentences about what sources say are not_supported, decided in code."""
import csv
from pathlib import Path

import pytest

from assistant.remarks import PATTERNS, REMARK_RULE_VERSION, is_source_remark

RESULTS = Path(__file__).resolve().parent.parent / "results"
REMARK_PAIRS = {"p038", "p048", "p079", "p134", "p083", "p091", "p092", "x008", "x016", "x018", "x028", "x039", "x052"}


@pytest.mark.parametrize("sentence", [
    "It is worth noting that one source states the sum equals E[f(x)], but the other view is common.",
    "The overwhelming consensus from other sources aligns with this.",
    "Another source claims the release slips to 2027.",
    "Source suggests Python 3.14.x is the latest, which contradicts the other.",
    "Sources state that the figure is higher.",
    "THERE IS NO CONSENSUS on this.",
])
def test_remarks_are_caught(sentence):
    assert is_source_remark(sentence)


@pytest.mark.parametrize("sentence", [
    "BM25 uses term frequency to rank documents.",
    "The source code is released under the MIT licence.",
    "Open-source tools such as Lucene implement BM25.",
    "Python 3.15 adds unpacking in comprehensions.",
    "Raft is a consensus algorithm.",
    "Paxos reaches consensus among replicas.",
    "There is one source of truth in the index.",
    "Latency has other sources such as disk I/O.",
    "Llama is an open-source state-of-the-art model.",
    "The data source states nothing about latency.",
    "",
])
def test_ordinary_sentences_are_not(sentence):
    assert not is_source_remark(sentence)


def test_patterns_are_frozen_and_versioned():
    assert isinstance(PATTERNS, tuple) and PATTERNS and REMARK_RULE_VERSION == 1


def test_v1_pairs_remarks_caught_and_no_supported_pair():
    rows = [r for name in ("calibration_v1.csv", "calibration_v1_extra.csv")
            for r in csv.DictReader(open(RESULTS / name, encoding="utf-8"))]
    assert len(rows) == 210
    caught = {r["pair_id"] for r in rows if is_source_remark(r["statement"])}
    assert caught == REMARK_PAIRS
    assert not [r for r in rows if r["label"] == "supported" and r["pair_id"] in caught]
