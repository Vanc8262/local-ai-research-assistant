"""Markdown pipe tables in referee passages: one row per line, and the header row repeated in a
passage window that starts inside a table (no model, no network)."""
import random

from assistant.text import PASSAGE_CHARS, best_passages, passage_starts, table_rows
from assistant.referee import PASSAGE_COUNT, referee_passages

# a llama.cpp quantize-style table
HEADER = "| | Q4_0 | Q4_K_M | Q5_K_M |"
SEPARATOR = "| --- | --- | --- | --- |"
ROWS = ["| size (GiB) | 4.36 | 4.58 | 5.33 |",
        "| prompt processing t/s @ 512 | 818.55 ±9.58 | 821.81 ±21.44 | 758.69 ±7.43 |",
        "| text generation t/s @ 128 | 22.61 ±0.05 | 21.85 ±0.03 | 19.13 ±0.02 |"]
LINES = [HEADER, SEPARATOR, *ROWS]
BEFORE = "Results for the 7B model on one GPU."
AFTER = "Lower bits are faster but lose quality."


def test_a_table_with_newlines_is_kept_and_found():
    text = BEFORE + "\n" + "\n".join(LINES) + "\n" + AFTER
    formatted, tables = table_rows(text)
    assert formatted == text
    assert len(tables) == 1
    start, header_end, end = tables[0]
    assert formatted[start:header_end] == HEADER and formatted[start:end] == "\n".join(LINES)


def test_a_flattened_table_gets_one_row_per_line():
    text = BEFORE + " " + " ".join(LINES) + " " + AFTER
    formatted, tables = table_rows(text)
    assert formatted == BEFORE + "\n" + "\n".join(LINES) + "\n" + AFTER
    assert len(formatted) == len(text)   # one space becomes one newline: windows keep their offsets
    start, header_end, end = tables[0]
    assert formatted[start:header_end] == HEADER and formatted[start:end] == "\n".join(LINES)


def test_compact_separators_and_tables_back_to_back():
    other = ["| Dimension | LoRA | QLoRA |", "|---|---|---|", "| VRAM (7B model) | ~16-24 GB | ~4-10 GB |",
             "| Quality vs full FT | Comparable | Within 1-3% |"]
    text = " ".join(other) + " " + " ".join(LINES) + " [...] More."
    formatted, tables = table_rows(text)
    assert formatted == "\n".join(other) + "\n" + "\n".join(LINES) + "\n[...] More."
    assert [formatted[s:h] for s, h, _ in tables] == [other[0], HEADER]


def test_text_without_a_real_table_is_unchanged():
    for text in ("a | b | c and x | y", "| Dimension | LoRA | QLoRA | --- | Base model precision | FP16 |",
                 "Situation | Quant -----------|------ General | Q4_K_M", "plain prose only"):
        assert table_rows(text) == (text, [])


def test_passage_starts_match_best_passages():
    rng = random.Random(3)
    words = "alpha beta gamma delta epsilon zeta theta iota kappa lambda".split()
    text = " ".join(rng.choice(words) for _ in range(900))
    starts = passage_starts("kappa lambda zeta", text, 6)
    assert [text[s:s + PASSAGE_CHARS] for s in starts] == best_passages("kappa lambda zeta", text, 6)
    assert passage_starts("x", "short text", 6) is None


def long_page(flat):
    """Prose, then a long table, then prose: a window lands inside the table, after its header."""
    rows = [f"| model {i} on test rig | {i}.11 | {i}.22 | {i}.33 |" for i in range(40)]
    rows[30] = "| needle row quantized | 7.77 | 8.88 | 9.99 |"
    joiner = " " if flat else "\n"
    prose = " ".join(["Filler words about quantization formats and loaders."] * 20)
    return prose + joiner + joiner.join([HEADER, SEPARATOR, *rows]) + joiner + prose


def test_a_window_inside_a_table_repeats_the_header_row():
    for flat in (True, False):
        text = long_page(flat)
        passages = referee_passages("needle row quantized 7.77", {"snippet": ""}, text)
        top = passages[0]
        assert "needle row quantized | 7.77" in top
        assert top.startswith(HEADER + "\n"), flat
        assert "\n| needle row quantized | 7.77 | 8.88 | 9.99 |\n" in top
        assert len(passages) == PASSAGE_COUNT


def test_passages_without_tables_are_the_old_passages():
    text = " ".join(["Plain prose about BM25 and term frequency, nothing tabular here."] * 60)
    assert referee_passages("BM25 term frequency", {"snippet": ""}, text) == best_passages(
        "BM25 term frequency", text, count=PASSAGE_COUNT)
    short = "A short page."
    assert referee_passages("x", {"snippet": ""}, short) == [short]


def test_prompt_hash_covers_the_table_format():
    from assistant import referee, text
    assert referee.prompt_hash(table_rows=text.TABLE_ROWS_VERSION + 1) != referee.PROMPT_HASH


def test_a_table_glued_to_prose_gets_line_breaks_and_exact_spans():
    text = "Results:" + "".join(LINES) + "done."   # no space anywhere between rows
    formatted, tables = table_rows(text)
    assert formatted == "Results:\n" + "\n".join(LINES) + "\ndone."
    start, header_end, end = tables[0]
    assert formatted[start:header_end] == HEADER and formatted[start:end] == "\n".join(LINES)


def test_a_code_pipe_inside_a_cell_does_not_split_the_row():
    lines = ["| op | meaning |", "| --- | --- |", "| `a | b` | either one |", "| c | other |"]
    text = BEFORE + " " + " ".join(lines) + " " + AFTER
    formatted, tables = table_rows(text)
    assert BEFORE + "\n" + "\n".join(lines) + "\n" + AFTER == formatted
    assert len(tables) == 1
