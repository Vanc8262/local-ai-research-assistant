"""A file's text as numbered passages: nothing lost, nothing twice, and the numbers of an editor."""
import json
import re
import time

import pytest

from assistant.chat.passages import Passage, counts_cells, cut, cut_pages, read_text

PARAGRAPHS = "\n\n".join(f"paragraph {i} " + "word " * 80 for i in range(12))


def editor_lines(text):
    return re.split(r"\r\n|\r|\n", text)


def squeezed(text):
    return "".join(text.split())


@pytest.mark.parametrize("name, text", [
    ("a.txt", PARAGRAPHS),
    ("a.txt", PARAGRAPHS + "\n"),
    ("a.txt", PARAGRAPHS.replace("\n", "\r\n")),
    ("a.txt", PARAGRAPHS.replace("\n", "\r")),
    ("a.txt", "\n".join(f"line {i}" for i in range(2000))),
    ("a.txt", "one line, no newline at the end"),
    ("a.txt", "\n\n\n" + "x" * 7000 + "\n\n  indented\f\u2028still the same line\n\n"),
    ("a.md", "intro\n\n# One\n\n" + PARAGRAPHS + "\n## Two\ntext\n```\n# no\n```\n# Three"),
    ("a.py", "import os\n\n" + "\n\n".join(f"def f{i}():\n" + "    pass\n" * 90 for i in range(9))),
    ("a.js", ("function f() {\n" + "  go();\n" * 700 + "}\n")),
    ("a.txt", ""),
    ("a.txt", "\n\n  \n\t\n"),
])
def test_every_line_is_in_exactly_one_passage(name, text):
    passages = cut(name, text)

    assert squeezed("".join(p.text for p in passages)) == squeezed(text)
    assert all(p.text.strip() and len(p.text) <= 3000 for p in passages)
    for number, line in enumerate(editor_lines(text), 1):
        holding = [p for p in passages if p.first_line <= number <= p.last_line]
        if line.strip():
            # A line over the limit is shared out among several passages. Any other is in one.
            assert len(holding) == 1 or len(line) > 3000 and holding


@pytest.mark.parametrize("ending", ["\n", "\r\n", "\r"])
def test_line_numbers_match_the_file(ending):
    text = ending.join(["", "", *editor_lines(PARAGRAPHS), "", ""])
    lines = editor_lines(text)

    passages = cut("a.txt", text)

    assert len(passages) > 1
    assert passages[0].first_line == 3
    for p in passages:
        assert p.text == "\n".join(lines[p.first_line - 1:p.last_line])


def test_passages_aim_at_1500_characters():
    passages = cut("a.txt", "\n".join(["short line"] * 1000))

    assert all(1400 < len(p.text) <= 1500 for p in passages[:-1])


def test_a_paragraph_under_the_limit_stays_whole():
    paragraph = "\n".join(["some words here"] * 150)        # 2,399 characters

    assert [p.text for p in cut("a.txt", f"before\n\n{paragraph}\n\nafter")] == ["before", paragraph, "after"]


def test_markdown_headings_make_a_path():
    text = ("Before any heading.\n# Setup\nGet it.\n## Windows ##\nRun it.\n### PowerShell\nType.\n"
            "## Linux\nAlso.\n# Use\n#hashtag is no heading")

    passages = cut("docs/README.MD", text)

    assert [(p.heading, p.first_line, p.last_line) for p in passages] == [
        ("", 1, 1), ("Setup", 2, 3), ("Setup > Windows", 4, 5), ("Setup > Windows > PowerShell", 6, 7),
        ("Setup > Linux", 8, 9), ("Use", 10, 11)]


def test_a_long_markdown_section_keeps_its_heading():
    passages = cut("a.md", "# Long\n\n" + PARAGRAPHS)

    assert len(passages) > 1
    assert {p.heading for p in passages} == {"Long"}


@pytest.mark.parametrize("fenced", [
    "```sh\n# install\n```",
    "~~~\n```\n# install\n~~~",
    "````\n```\n# install\n````",
    "- step\n\n    ```\n    # install\n    ```",
    "```\n``` not the end\n# install\n```",
])
def test_a_hash_in_a_code_fence_is_no_heading(fenced):
    passages = cut("a.md", f"# Top\n{fenced}\n# Next\n")

    assert [p.heading for p in passages] == ["Top", "Next"]


def test_backticks_within_a_line_open_no_fence():
    assert [p.heading for p in cut("a.md", "```x``` is code\n# Next")] == ["", "Next"]


def test_python_is_cut_between_functions():
    body = "".join(f"    value_{i} = {i}\n\n" for i in range(50))       # 900 characters, with blank lines
    text = (f"import os\n\ndef one():\n{body}@wraps(\n    one,\n)\n@other\ndef two():\n{body}"
            f"class Three:\n{body}async def four():\n{body}")

    passages = cut("a.py", text)

    assert [p.text.split("\n")[0] for p in passages] == ["import os", "@wraps(", "class Three:", "async def four():"]


def test_one_very_long_line_is_cut():
    words, solid = "word " * 2000, "y" * 7000

    passages = cut("a.txt", f"first\n{words}\n{solid}\nlast")

    assert all(len(p.text) <= 3000 for p in passages)
    assert "".join(p.text for p in passages if p.first_line <= 2 <= p.last_line).count("word ") == 2000
    whole = [p.text for p in passages if p.first_line == p.last_line == 2]
    assert whole and all(re.fullmatch("(word )+", piece) for piece in whole)      # cut after a space
    assert sum(p.text.count("y") for p in passages) == 7000
    assert (passages[-1].last_line, passages[-1].text.endswith("\nlast")) == (4, True)


def notebook(*cells):
    return json.dumps({"nbformat": 4, "cells": list(cells)}, indent=1)


def test_a_notebook_gives_its_cells_without_outputs():
    text = notebook(
        {"cell_type": "markdown", "source": ["# Title\n", "About it."]},
        {"cell_type": "raw", "source": "raw words"},
        {"cell_type": "code", "source": "print('hi')\n", "outputs": [{"text": "OUTPUT"}]},
        {"cell_type": "code", "source": ["x = 1\n" * 400]},
        {"cell_type": "code", "source": []},
    )

    passages = cut("a.ipynb", text)

    assert passages[0] == Passage("# Title\nAbout it.\nprint('hi')", 1, 3)
    assert [(p.first_line, p.last_line) for p in passages[1:]] == [(4, 4)] * (len(passages) - 1)
    assert "".join(p.text for p in passages).count("x = 1") == 400
    assert not any("OUTPUT" in p.text or "raw words" in p.text for p in passages)


@pytest.mark.parametrize("text", [
    '{"cells": [', "[1, 2]", '{"cells": 3}', '{"cells": ["a"]}', '{"cells": [{"cell_type": "code", "source": 3}]}',
    "[" * 100_000,
])
def test_a_damaged_notebook_is_cut_as_text(text):
    assert "".join(p.text for p in cut("a.ipynb", text)).replace("\n", "") == text


def test_a_notebook_gives_only_text_that_can_be_stored():
    passages = cut("a.ipynb", notebook({"cell_type": "code", "source": "a = '\ud800'"}))

    assert passages[0].text.encode("utf-8")


def test_html_loses_scripts_and_keeps_lines():
    text = ("<html><head><style>\np { color: red }\n</style>\r\n<script>\r\nvar a = '<p>';\n</script></head>\n"
            "<body><!-- note\n-->\n<h1\n class='x'>Fish &amp; chips&#10;today</h1>\n"
            "<table><tr><td>Name</td><td>Age</td></tr></table>\n<p>un<b>believ</b>able</p>\n</body></html>")

    passages = cut("page.HTML", text)

    assert passages == [Passage("Fish & chips today\nName  Age\nunbelievable", 10, 12)]


@pytest.mark.parametrize("broken", [
    "<script>", "<script type='a'>var x;", "<style>", "<script></script", "<!--", "<div", "<div class='x", '<a href="y',
    "<![CDATA[", "<?", "<!x", "<!DOCTYPE", "</", "</p", "<title>", "<textarea>", "<iframe>", "<xmp>", "<noframes>",
])
def test_html_that_breaks_off_keeps_the_rest_as_it_is(broken):
    passages = cut("a.html", f"<p>a</p>\n{broken}\nx\nb visible")

    text = "\n".join(p.text for p in passages)
    assert text.startswith("a\n") and text.endswith("x\nb visible")
    assert text.count("b visible") == 1
    assert passages[-1].last_line == 4


@pytest.mark.parametrize("text, kept", [
    ("<p>x</p>\nAT&T", "x\nAT&T"),
    ("<p>x</p>\nfish &amp", "x\nfish &"),
    ("<script>\nhidden\n</script>\nx < y", "x < y"),
])
def test_html_that_only_ends_in_text_is_read_as_usual(text, kept):
    assert [p.text for p in cut("a.html", text)] == [kept]


def test_a_large_broken_html_file_is_quick():
    began = time.monotonic()

    passages = cut("a.html", "<a " * 1_700_000)        # 5 MB

    assert sum(p.text.count("<a") for p in passages) == 1_700_000
    assert time.monotonic() - began < 30


def test_long_headings_are_shortened_in_the_path():
    long = "w" * 1_000_000

    passages = cut("a.md", f"# {long}")

    assert {p.heading for p in passages} == {"w" * 120}
    assert "".join(p.text for p in passages) == f"# {long}"
    deep = "".join(f"{'#' * level} {str(level) * 200}\ntext\n" for level in range(1, 7))
    assert [len(p.heading) for p in cut("a.md", deep)] == [120, 243, 300, 300, 300, 300]


def test_a_heading_without_text_joins_the_next_passage():
    text = "intro\n# A\n\n## B\n\n" + "word " * 500 + "\n## C\n## D\ntext\n# E"

    passages = cut("a.md", text)

    assert [(p.heading, p.first_line, p.last_line) for p in passages] == [
        ("", 1, 1), ("A > B", 2, 6), ("A > D", 7, 9), ("E", 10, 10)]
    assert passages[1].text.startswith("# A\n\n## B\n\nword ")


@pytest.mark.parametrize("body", [
    "x" * 2999,
    "x" * 2990 + "\nmore",
    "word " * 2000,
    "\n".join(["a line"] * 1000),
])
def test_a_heading_stays_with_a_body_of_any_length(body):
    passages = cut("a.md", f"# A\n\n{body}")

    assert len(passages[0].text) > len("# A\n\n")
    assert all(len(p.text) <= 3000 for p in passages)
    assert squeezed("".join(p.text for p in passages)) == squeezed("# A" + body)


@pytest.mark.parametrize("stray", [
    "@param x",
    '"""\n@param x\n"""',
    '    """\n@param x\n    """\n    pass',
    "@param x (and more",
])
def test_an_at_sign_that_decorates_nothing_hides_no_function(stray):
    body = "    pass\n" * 150

    passages = cut("a.py", f"def one():\n{body}{stray}\n{body}def two():\n{body}")

    assert passages[-1].text.startswith("def two():")


@pytest.mark.parametrize("decorator", ["@a", "@a(\n    1,\n)", "@a(\n1,\n)  # why", "@a\n# why\n\n@b"])
def test_a_decorator_stays_with_its_function(decorator):
    body = "    pass\n" * 150

    passages = cut("a.py", f"def one():\n{body}{decorator}\ndef two():\n{body}")

    assert passages[1].text.startswith(decorator + "\ndef two():")


@pytest.mark.parametrize("source", ['{"a": 1}', "3", "null", "[1]"])
def test_a_cell_source_that_is_no_text_is_a_damaged_notebook(source):
    text = '{"cells": [{"cell_type": "code", "source": %s}]}' % source

    assert [p.text for p in cut("a.ipynb", text)] == [text]
    assert not counts_cells("a.ipynb", text)


def test_only_a_sound_notebook_counts_cells():
    assert counts_cells("A.IPYNB", notebook({"cell_type": "code", "source": "x"}))
    assert not counts_cells("a.ipynb", "{")
    assert not counts_cells("a.py", notebook({"cell_type": "code", "source": "x"}))


def test_pdf_pages_keep_their_numbers():
    passages = cut_pages(["first page", "  \n", "third\n" + PARAGRAPHS])

    assert passages[0] == Passage("first page", 1, 1, page=1)
    assert {p.page for p in passages[1:]} == {3}
    assert passages[1].first_line == 1
    assert squeezed("".join(p.text for p in passages[1:])) == squeezed("third" + PARAGRAPHS)


@pytest.mark.parametrize("data, text", [
    (b"plain", "plain"),
    ("caf\u00e9 \u2013".encode("utf-8"), "caf\u00e9 \u2013"),
    ("caf\u00e9".encode("utf-8-sig"), "caf\u00e9"),
    (b"\xff\xfe" + "caf\u00e9".encode("utf-16-le"), "caf\u00e9"),
    (b"\xfe\xff" + "caf\u00e9".encode("utf-16-be"), "caf\u00e9"),
    (b"caf\xe9 \x96", "caf\u00e9 \u2013"),
    (b"a\x81b", "a\ufffdb"),       # a byte that Windows-1252 has no sign for
    (b"", ""),
])
def test_encodings(data, text):
    assert read_text(data) == text


@pytest.mark.parametrize("data", [b"MZ\x00\x01", "no mark".encode("utf-16-le"), b"\xef\xbb\xbfa\x00"])
def test_a_binary_file_is_none(data):
    assert read_text(data) is None
