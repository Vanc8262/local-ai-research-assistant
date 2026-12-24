"""The gold labels in results/gold_bench: 150 (sentence, source) pairs that Van reviewed."""
import collections
import csv
import re
from pathlib import Path

GOLD = Path(__file__).parents[1] / "results" / "gold_bench"


def _rows(name):
    with open(GOLD / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_labels_have_no_notes():
    with open(GOLD / "gold_bench_labels.csv", encoding="utf-8", newline="") as f:
        assert next(csv.reader(f)) == ["pair_id", "label"]


def test_labels_match_the_key():
    labels = [r["pair_id"] for r in _rows("gold_bench_labels.csv")]
    key = [r["pair_id"] for r in _rows("gold_bench_key.csv")]
    sheet = re.findall(r"^## (g\d{3}):", (GOLD / "gold_bench_sheet.md").read_text(encoding="utf-8"), re.M)
    assert len(labels) == len(key) == len(sheet) == 150
    assert set(labels) == set(key) == set(sheet) and len(set(labels)) == 150


def test_label_counts():
    counts = collections.Counter(r["label"] for r in _rows("gold_bench_labels.csv"))
    assert counts == {"supported": 123, "not_supported": 25, "unclear": 2}
