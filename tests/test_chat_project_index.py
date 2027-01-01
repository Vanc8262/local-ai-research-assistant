"""The word index of one project's files: what is read again, what a question finds, and what survives trouble."""
import json
import os
import random
import sqlite3
from dataclasses import replace

import pytest

from assistant.chat import project_index
from assistant.chat.pdf_text import PdfProblem
from assistant.chat.places import MAX_TEXT, FoundFile, Listing
from assistant.chat.project_index import ProjectIndex

PARTLY = "is only partly read: it is too long"


@pytest.fixture
def folder(tmp_path):
    folder = tmp_path / "notes"
    folder.mkdir()
    return folder.resolve()


@pytest.fixture
def index(tmp_path):
    index = ProjectIndex(tmp_path / "projects" / "one.db")
    yield index
    index.close()


@pytest.fixture
def reads(monkeypatch):
    """The texts read from files, in order."""
    reads = []
    read_text = project_index.read_text
    monkeypatch.setattr(project_index, "read_text", lambda data: reads.append(data.decode()) or read_text(data))
    return reads


def write(folder, **texts):
    """Files named by the keywords, with "__" for "/" and "_" for "."."""
    for name, text in texts.items():
        path = folder / name.replace("__", "/").replace("_", ".")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def found(folder, place_id="p1"):
    files = []
    for full in sorted(path for path in folder.rglob("*") if path.is_file()):
        info = full.stat()
        files.append(FoundFile(place_id, full.relative_to(folder).as_posix(), full, info.st_size, info.st_mtime_ns))
    return files


def refresh(index, files, skipped=(), progress=lambda done, of: None, stopped=lambda: False,
            again=False):
    return index.refresh(Listing(files, list(skipped), []), progress, stopped, again)


def paths(hits):
    return [hit.path for hit in hits]


def held(index):
    return [(file["place_id"], file["path"]) for file in index.files()]


def skip(path, why, place_id="p1"):
    return {"place_id": place_id, "path": path, "why": why}


def test_the_files_are_given_with_when_they_changed(index, folder):
    write(folder, a_md="apples")
    os.utime(folder / "a.md", ns=(1, 1_798_800_000_123_456_700))
    refresh(index, files := found(folder))
    assert index.files() == [{"place_id": "p1", "path": "a.md", "changed_ns": files[0].changed_ns, "whole": True,
                              "sha": project_index.blob_sha(b"apples")}]


def test_the_passages_of_one_file(index, folder):
    write(folder, a_md="apples\n\n" + "pears " * 400, b_md="bananas")
    refresh(index, found(folder) + found(folder, "p2"))
    passages = index.passages("p1", "a.md")
    assert {(one.place_id, one.path) for one in passages} == {("p1", "a.md")} and len(passages) == 2
    assert index.passages("p1", "c.md") == index.passages("p3", "a.md") == []


# -- what is read ----------------------------------------------------------------------


def test_a_changed_file_is_read_again_and_others_are_not(index, folder, reads):
    write(folder, a_md="apples", b_md="bananas")
    assert refresh(index, found(folder)) == {"files": 2, "skipped": []}
    assert reads == ["apples", "bananas"]
    steps = []
    refresh(index, found(folder), progress=lambda done, of: steps.append((done, of)))
    assert reads == ["apples", "bananas"] and steps == []

    write(folder, b_md="cherries")
    refresh(index, found(folder), progress=lambda done, of: steps.append((done, of)))
    assert reads == ["apples", "bananas", "cherries"] and steps == [(0, 1), (1, 1)]
    assert paths(index.search(["cherries"], 8)) == ["b.md"]
    assert index.search(["bananas"], 8) == []

    os.utime(folder / "a.md", ns=(1, 1))        # the same size, another time
    refresh(index, found(folder))
    assert reads[3:] == ["apples"]


def test_the_index_is_kept_between_two_openings(tmp_path, folder, reads):
    write(folder, a_md="apples")
    for _ in range(2):
        index = ProjectIndex(tmp_path / "one.db")
        refresh(index, found(folder))
        assert paths(index.search(["apples"], 8)) == ["a.md"]
        index.close()
    assert reads == ["apples"]


def test_a_deleted_file_is_not_found_any_more(index, folder, tmp_path):
    write(folder, a_md="apples", b_md="Zanzibarian bananas quokka")
    refresh(index, found(folder))
    (folder / "b.md").unlink()
    assert refresh(index, found(folder)) == {"files": 1, "skipped": []}
    assert index.search(["bananas"], 8) == []
    assert held(index) == [("p1", "a.md")]
    index.close()
    left = (tmp_path / "projects" / "one.db").read_bytes()
    assert b"Zanzibarian" not in left
    if sqlite3.sqlite_version_info >= (3, 42):      # with its list of words
        assert b"quokka" not in left


@pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 42), reason="FTS5 keeps such words there")
@pytest.mark.parametrize("change", ["deleted", "changed", "stopped"])
def test_the_words_of_many_files_leave_at_once(tmp_path, folder, monkeypatch, change):
    monkeypatch.setattr(project_index, "MANY", 5)
    for i in range(20):
        write(folder, **{f"f{i}_md": f"quokka{i} apples"})
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    for i in range(1, 20):
        if change == "deleted":
            (folder / f"f{i}.md").unlink()
        else:
            write(folder, **{f"f{i}_md": f"pears{i}"})
    refresh(index, found(folder), stopped=lambda: change == "stopped")
    if change == "stopped":
        assert paths(index.search(["quokka7"], 8)) == ["f7.md"]
        refresh(index, found(folder))
    assert paths(index.search(["apples"], 8)) == ["f0.md"]
    (folder / "f0.md").unlink()                 # one alone, after the many
    refresh(index, found(folder))
    index.close()
    assert b"quokka" not in file.read_bytes()


@pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 42), reason="FTS5 keeps such words there")
@pytest.mark.parametrize("steps", [[1, 1, 74, 9, 33], *(
    random.Random(seed).choices((1, 3, 9, 11, 30, 74), k=5) for seed in range(12))], ids=str)
def test_no_word_of_a_deleted_file_is_left_whatever_the_order(tmp_path, folder, monkeypatch, steps):
    monkeypatch.setattr(project_index, "MANY", 10)      # so that both ways are used
    chance = random.Random(1)
    # FTS5 writes a word as what differs from the one before it, so only the ends of these can be looked for.
    words = {f"f{i:03}.md": ["".join(chance.choices("bcdfghjklm", k=24)) for _ in range(2)] for i in range(120)}
    for name, two in words.items():
        (folder / name).write_text(" ".join(two))
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    gone = []
    for step in steps:
        for name in chance.sample(sorted(words), min(step, len(words))):
            (folder / name).unlink()
            gone += words.pop(name)
        refresh(index, found(folder))
        left = file.read_bytes()
        assert [word for word in gone if word[8:].encode() in left] == []
        assert all(word[8:].encode() in left for two in words.values() for word in two)
    index.close()


@pytest.mark.skipif(sqlite3.sqlite_version_info < (3, 42), reason="FTS5 has no such setting there")
def test_opening_turns_secure_delete_on_where_it_is_not(tmp_path, folder):
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    index._db.execute("INSERT INTO words(words, rank) VALUES('secure-delete', 0)")
    index.close()
    index = ProjectIndex(file)
    assert index._db.execute("SELECT v FROM words_config WHERE k = 'secure-delete'").fetchone()[0] == 1
    index.close()


def test_an_older_sqlite_has_an_index_too(tmp_path, folder, monkeypatch):
    monkeypatch.setattr(sqlite3, "sqlite_version_info", (3, 41, 2))
    write(folder, a_md="apples", b_md="bananas")
    index = ProjectIndex(tmp_path / "old.db")
    refresh(index, found(folder))
    assert index._db.execute("SELECT count(*) FROM words_config WHERE k = 'secure-delete'").fetchone()[0] == 0
    refresh(index, found(folder)[:1])
    assert paths(index.search(["apples bananas"], 8)) == ["a.md"]
    index.close()


def test_files_of_two_places_with_one_path_are_kept_apart(index, tmp_path):
    for name in ("one", "two"):
        write((tmp_path / name).resolve(), a_md=f"apples of {name}")
    refresh(index, found((tmp_path / "one").resolve(), "p1") + found((tmp_path / "two").resolve(), "p2"))
    assert held(index) == [("p1", "a.md"), ("p2", "a.md")]
    assert [(hit.place_id, hit.text) for hit in index.search(["two"], 8)] == [("p2", "apples of two")]
    refresh(index, found((tmp_path / "two").resolve(), "p2"))       # the first is on a drive that is off
    assert [hit.place_id for hit in index.search(["apples"], 8)] == ["p2"]


def test_one_bad_file_does_not_stop_the_rest(index, folder, monkeypatch):
    write(folder, a_md="apples", b_md="apples", c_md="apples", d_pdf="", e_md="apples")
    (folder / "c.md").write_bytes(b"apples\0")
    files = found(folder)
    (folder / "b.md").unlink()

    def locked(path):
        raise PdfProblem("is locked with a password")

    monkeypatch.setattr(project_index, "read_pdf", locked)
    before = skip("x.md", "is a link")
    result = refresh(index, files, [before])
    assert result == {"files": 2, "skipped": [before, skip("b.md", "could not be read"), skip("c.md", "is not text"),
                                              skip("d.pdf", "is locked with a password")]}
    assert paths(index.search(["apples"], 8)) == ["a.md", "e.md"]

    write(folder, b_md="apples")            # as listed before, but now it can be read
    monkeypatch.setattr(project_index, "read_pdf", lambda path: (["apples"], False))
    assert refresh(index, files, again=True)["skipped"] == [skip("c.md", "is not text")]
    assert paths(index.search(["apples"], 8)) == ["a.md", "b.md", "d.pdf", "e.md"]


def test_a_file_that_makes_the_cutting_fail_is_skipped(index, folder, monkeypatch):
    write(folder, a_md="apples", b_md="bananas")
    cut = project_index.cut
    monkeypatch.setattr(project_index, "cut", lambda name, text: cut(name, text) if name == "a.md" else 1 / 0)
    assert refresh(index, found(folder)) == {"files": 1, "skipped": [skip("b.md", "could not be read")]}


def test_a_changed_file_that_cannot_be_read_is_not_found_by_its_old_text(index, folder):
    write(folder, a_md="apples")
    refresh(index, found(folder))
    changed = replace(found(folder)[0], size=7)
    (folder / "a.md").unlink()
    refresh(index, [changed])
    assert index.search(["apples"], 8) == []


def test_a_file_that_became_a_link_or_a_pipe_is_not_opened(index, folder, tmp_path):
    write(folder, a_md="apples", inside__b_md="apples", c_md="apples")
    outside = tmp_path / "outside"
    write(outside, secret_md="secret", b_md="secret")
    files = found(folder)
    try:
        (folder / "a.md").unlink()
        (folder / "a.md").symlink_to(outside / "secret.md")
        (folder / "inside" / "b.md").unlink()
        (folder / "inside").rmdir()
        (folder / "inside").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("this PC does not let us make links")
    expected = [skip("a.md", "is a link"), skip("inside/b.md", "is a link")]
    if hasattr(os, "mkfifo"):
        (folder / "c.md").unlink()
        os.mkfifo(folder / "c.md")          # to open it would wait for ever
        expected.insert(1, skip("c.md", "could not be read"))
    assert refresh(index, files)["skipped"] == expected
    assert index.search(["secret"], 8) == []


def test_a_file_that_grew_past_the_limit_is_not_read(index, folder):
    write(folder, a_md="apples")
    files = found(folder)
    write(folder, a_md="a" * (MAX_TEXT + 1))
    assert refresh(index, files) == {"files": 0, "skipped": [skip("a.md", "is larger than 1 MB")]}


def test_a_pdf_gives_its_pages_and_stays_named_when_cut_off(index, folder, monkeypatch):
    write(folder, a_pdf="", b_pdf="")
    calls = []

    def read_pdf(path):
        calls.append(path.name)
        return (["apples", "", "pears"], True) if path.name == "a.pdf" else ([], True)

    monkeypatch.setattr(project_index, "read_pdf", read_pdf)
    expected = {"files": 2, "skipped": [skip("a.pdf", PARTLY), skip("b.pdf", PARTLY)]}
    assert refresh(index, found(folder)) == expected
    assert refresh(index, found(folder)) == expected
    assert calls == ["a.pdf", "b.pdf"]
    [hit] = index.search(["pears"], 8)
    assert (hit.path, hit.page, hit.first_line, hit.cells) == ("a.pdf", 3, 1, False)


@pytest.mark.parametrize("why", ["has no text (it may be a scan)", "is locked with a password", "could not be read",
                                 "took too long"])
def test_why_a_pdf_gave_no_text_is_remembered(index, folder, monkeypatch, why):
    write(folder, a_md="apples", b_pdf="1")
    calls = []

    def read_pdf(path):
        calls.append(path.name)
        raise PdfProblem(why)

    monkeypatch.setattr(project_index, "read_pdf", read_pdf)
    expected = {"files": 1, "skipped": [skip("b.pdf", why)]}
    assert refresh(index, found(folder)) == refresh(index, found(folder)) == expected
    assert calls == ["b.pdf"]
    assert held(index) == [("p1", "a.md")]
    assert paths(index.everything()) == ["a.md"]
    assert refresh(index, found(folder), again=True) == expected
    assert len(calls) == 2
    write(folder, b_pdf="22")
    assert refresh(index, found(folder)) == expected
    assert len(calls) == 3
    assert refresh(index, found(folder)[:1]) == {"files": 1, "skipped": []}


def test_a_pdf_that_changes_while_it_is_read_is_tried_again(index, folder, monkeypatch):
    """Its text and its hash could be of two files."""
    write(folder, b_pdf="1")
    files = found(folder)

    def read_pdf(path):
        path.write_text("2")
        return ["pears"], False

    monkeypatch.setattr(project_index, "read_pdf", read_pdf)
    assert refresh(index, files) == {"files": 0, "skipped": [skip("b.pdf", "could not be read")]}
    assert refresh(index, files) == {"files": 1, "skipped": []}         # "2" all the time
    assert index.files()[0]["sha"] == project_index.blob_sha(b"2")


def test_a_pdf_that_cannot_be_opened_is_tried_again(index, folder, monkeypatch):
    write(folder, b_pdf="1")
    files = found(folder)
    monkeypatch.setattr(project_index, "read_pdf", lambda path: (["pears"], False))
    monkeypatch.setattr(project_index, "open", lambda *_: (_ for _ in ()).throw(PermissionError()), raising=False)
    assert refresh(index, files) == {"files": 0, "skipped": [skip("b.pdf", "could not be read")]}
    monkeypatch.undo()
    monkeypatch.setattr(project_index, "read_pdf", lambda path: (["pears"], False))
    assert refresh(index, files) == {"files": 1, "skipped": []}


def test_half_of_a_character_pair_does_not_stop_the_refresh(index, folder, monkeypatch):
    write(folder, a_md="x", b_md="bananas", c_pdf="")
    cut = project_index.cut
    monkeypatch.setattr(project_index, "cut", lambda name, text: cut(name, "# T\ud800\n\napples \udfff")
                        if name == "a.md" else cut(name, text))
    monkeypatch.setattr(project_index, "read_pdf", lambda path: (["pears \ud800"], False))
    assert refresh(index, found(folder)) == {"files": 3, "skipped": []}
    [hit] = index.search(["apples"], 8)
    assert (hit.heading, hit.text) == ("T?", "# T?\n\napples ?")


def test_a_hit_says_where_it_stands(index, folder):
    notebook = {"cells": [{"cell_type": "markdown", "source": "pears"}, {"cell_type": "code", "source": "apples"}]}
    write(folder, a_md="intro\n\n# Fruit\n\n## Red\n\napples", b_ipynb=json.dumps(notebook), c_ipynb="apples {")
    refresh(index, found(folder))
    hits = {hit.path: hit for hit in index.search(["apples"], 8)}
    hit = hits["a.md"]
    assert (hit.place_id, hit.first_line, hit.last_line, hit.heading, hit.page, hit.text, hit.cells) == (
        "p1", 3, 7, "Fruit > Red", None, "# Fruit\n\n## Red\n\napples", False)
    assert (hits["b.ipynb"].first_line, hits["b.ipynb"].last_line, hits["b.ipynb"].cells) == (1, 2, True)
    assert hits["c.ipynb"].cells is False


# -- the search ------------------------------------------------------------------------


@pytest.mark.parametrize("sign", ['"', "*", "NEAR(", "path:", "-", "'", "^", "{text} :", ")", "\0", "AND ", '""" OR '])
def test_signs_in_a_question_are_only_words(index, folder, sign):
    write(folder, a_md="apples", b_md="bananas")
    refresh(index, found(folder))
    assert paths(index.search([f"{sign}apples {sign} {sign}"], 8)) == ["a.md"]
    assert paths(index.search([f"{sign} apples"], 8)) == ["a.md"]
    index.search([sign], 8)


def test_signs_do_not_choose_a_column_or_a_beginning(index, folder):
    write(folder, a_md="apples", apples_md="pears")
    refresh(index, found(folder))
    assert sorted(paths(index.search(["path:apples"], 8))) == ["a.md", "apples.md"]
    assert index.search(["pea*"], 8) == []
    assert index.search(["?!", ""], 8) == index.search([], 8) == []


def test_names_in_code_are_found_by_their_words(index, folder):
    write(folder, a_js="readPdfText()", b_py="read_pdf_text()", c_js="new HTMLParser()", d_md="nothing",
          src__FilePicker_tsx="nothing")
    refresh(index, found(folder))
    assert sorted(paths(index.search(["pdf"], 8))) == ["a.js", "b.py"]
    assert paths(index.search(["readPdfText"], 8)) == ["a.js"]
    assert paths(index.search(["a parser"], 8))[0] == "c.js"
    assert paths(index.search(["the picker"], 8)) == ["src/FilePicker.tsx"]


def test_other_forms_of_a_word_are_found(index, folder):
    write(folder, a_md="We indexed the café.", b_md="bananas")
    refresh(index, found(folder))
    assert paths(index.search(["indexing"], 8)) == paths(index.search(["Cafe"], 8)) == ["a.md"]
    assert paths(index.search(["cafe\u0301"], 8)) == ["a.md"]


def test_stop_words_count_only_when_nothing_else_is_left(index, folder):
    write(folder, a_md="what is this", b_md="apples")
    refresh(index, found(folder))
    assert paths(index.search(["What is this about apples?"], 8)) == ["b.md"]
    assert paths(index.search(["What is this?"], 8)) == ["a.md"]
    assert paths(index.search(["What is this?", "apples"], 8)) == ["b.md"]


def test_the_question_counts_more_than_the_one_before(index, folder):
    write(folder, a_md="apples", b_md="bananas", c_md="x", d_md="y", e_md="z")
    refresh(index, found(folder))
    for question, before, first in (("apples", "bananas", "a.md"), ("bananas", "apples", "b.md")):
        one, two = index.search([question, before], 8)
        assert one.path == first and one.score == pytest.approx(2 * two.score) and two.score > 0


def test_the_path_and_the_heading_weigh_more_than_the_text(index, folder):
    write(folder, a_md="apples x x", b_md="# apples\n\nx", apples_md="x x x", d_md="x", e_md="y", f_md="y", g_md="y")
    refresh(index, found(folder))
    assert paths(index.search(["apples"], 8)) == ["apples.md", "b.md", "a.md"]


def test_at_most_three_passages_a_file(index, folder):
    long = "\n\n".join("apples " * 200 for _ in range(6))
    write(folder, a_md=long, b_md=long, c_md="apples and pears")
    refresh(index, found(folder))
    hits = index.search(["apples"], 20)
    assert sorted(paths(hits)) == ["a.md"] * 3 + ["b.md"] * 3 + ["c.md"]
    assert [hit.score for hit in hits] == sorted((hit.score for hit in hits), reverse=True)
    assert len(index.search(["apples"], 2)) == 2


def test_equal_scores_are_in_order_of_path(index, folder):
    write(folder, c_md="apples", a_md="apples", b_md="apples")
    refresh(index, list(reversed(found(folder))))
    assert paths(index.search(["apples"], 8)) == ["a.md", "b.md", "c.md"]


def test_only_and_places_limit_the_search(index, tmp_path):
    one, two = (tmp_path / "one").resolve(), (tmp_path / "two").resolve()
    write(one, a_md="apples", b_md="apples")
    write(two, a_md="apples", b_md="apples")
    refresh(index, found(one, "p1") + found(two, "p2"))

    def where(**limits):
        hits = index.search(["apples"], 8, **limits)
        assert sorted((hit.place_id, hit.path) for hit in index.everything(**limits)) == sorted(
            (hit.place_id, hit.path) for hit in hits)
        return sorted((hit.place_id, hit.path) for hit in hits)

    assert where(only={("p1", "b.md")}) == [("p1", "b.md")]
    assert where(places={"p2"}) == [("p2", "a.md"), ("p2", "b.md")]
    assert where(only={("p1", "b.md")}, places={"p2"}) == [("p1", "b.md"), ("p2", "a.md"), ("p2", "b.md")]
    assert where(only=set()) == where(places=set()) == where(only={("p3", "a.md")}) == []
    assert len(where()) == 4


def test_the_file_named_in_the_question_comes_first(index, folder):
    better = "how the places are listed: places, places, places"
    write(folder, a_md=better, src__places_py="x = 1", my__places_pyi=better, places_md=better)
    refresh(index, found(folder))
    assert paths(index.search(["how are places listed"], 8))[-1] == "src/places.py"
    for question in ("How are places listed in places.py?", "how are places listed in src/Places.py.",
                     "how are places listed in `places.py`"):
        assert paths(index.search([question], 8))[0] == "src/places.py"


def test_a_part_of_a_longer_name_is_not_the_file(index, folder):
    write(folder, src__places_py="x", my__places_pyi="x", places_md="x", kiwis_md="kiwis", a_md="x", b_md="x", c_py="x")
    refresh(index, found(folder))
    for question in ("kiwis in places.python", "kiwis in myplaces.py", "kiwis in my-places.py"):
        assert paths(index.search([question], 8))[0] == "kiwis.md"


def test_a_very_long_question_is_searched_in_a_moment(index, folder):
    write(folder, a_md="apples", b_md="bananas")
    refresh(index, found(folder))
    question = "apples " + " ".join(f"word{i}" for i in range(50_000))
    assert paths(index.search([question], 8)) == ["a.md"]


LOG = " ".join(f"log{i}" for i in range(250))


@pytest.mark.parametrize("texts", [
    [f"{LOG} What does q.md say about the zebra?"],
    [f"What does q.md say about the zebra? {LOG}"],
    [f"zebra {LOG} zebra"],
    [f"{LOG} q.md {LOG.replace('log', 'line')}"],       # named in the middle
    [LOG, "What about the zebra?"],
    [LOG, f"{LOG.replace('log', 'line')} zebra"],
    ["and in short?", f"{LOG} zebra"],
])
def test_a_pasted_text_does_not_hide_the_question(index, folder, texts):
    write(folder, a_md="log1 log2 log248", q_md="zebra", c_md="x", d_md="y")
    refresh(index, found(folder))
    hits = paths(index.search(texts, 8))
    assert "q.md" in hits
    if "q.md" in texts[0]:
        assert hits[0] == "q.md"


def test_the_last_words_count_also_when_they_stood_in_the_middle(index, folder):
    write(folder, a_md="x", q_md="zebra")
    refresh(index, found(folder))
    other = LOG.replace("log", "line")
    assert paths(index.search([f"{LOG} zebra {other} zebra"], 8)) == ["q.md"]


def test_everything_when_it_fits(index, folder):
    assert index.everything() == []
    write(folder, b_md="# One\n\n12345\n\n# Two\n\n12345", a_md="1234567890")
    refresh(index, found(folder))
    hits = index.everything()
    assert [(hit.path, hit.first_line, hit.text) for hit in hits] == [
        ("a.md", 1, "1234567890"), ("b.md", 1, "# One\n\n12345"), ("b.md", 5, "# Two\n\n12345")]
    assert index.everything(max_chars=34) == hits
    assert index.everything(max_chars=33) is None
    assert len(index.everything(only={("p1", "a.md")}, max_chars=10)) == 1


# -- trouble ---------------------------------------------------------------------------


def test_an_index_from_before_the_hashes_is_built_again(tmp_path, folder, reads):
    write(folder, a_md="apples")
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    index._db.executescript("ALTER TABLE files DROP COLUMN sha; PRAGMA user_version = 2")
    index.close()
    index = ProjectIndex(file)
    assert index.files() == []
    refresh(index, found(folder))
    assert reads == ["apples"] * 2 and index.files()[0]["sha"] == project_index.blob_sha(b"apples")
    index.close()


@pytest.mark.parametrize("damage", ["not a database", "another version", "the header only"])
def test_a_damaged_index_is_built_again(tmp_path, folder, damage):
    write(folder, a_md="apples")
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    index.close()
    if damage == "not a database":
        file.write_bytes(b"no database at all " * 500)
    elif damage == "another version":
        db = sqlite3.connect(file)
        db.execute("PRAGMA user_version = 99")
        db.close()
    else:
        file.write_bytes(file.read_bytes()[:4096])
    index = ProjectIndex(file)
    assert refresh(index, found(folder)) == {"files": 1, "skipped": []}
    assert paths(index.search(["apples"], 8)) == ["a.md"]
    index.close()


@pytest.mark.parametrize("damage", [
    "UPDATE words_data SET block = x'ffffffffffff' WHERE id > 10",
    "UPDATE words_content SET c2 = CAST(x'6170706c6573ff' AS TEXT)",
    "UPDATE words_docsize SET sz = NULL",
    "DROP TABLE passages",
    "UPDATE words_content SET c2 = NULL",
])
def test_damage_that_only_a_search_finds_is_mended_by_the_next_refresh(tmp_path, folder, damage):
    write(folder, a_md="apples", b_md="bananas")
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    index.close()
    db = sqlite3.connect(file)
    db.execute(damage)
    db.commit()
    db.close()
    index = ProjectIndex(file)
    refresh(index, found(folder))
    for _ in range(2):
        with pytest.raises(sqlite3.DatabaseError) as caught:
            index.search(["apples"], 8)
        assert "apples" not in str(caught.value)        # it could reach a log
    refresh(index, found(folder))
    assert paths(index.search(["apples"], 8)) == ["a.md"]
    index.close()


def test_damage_that_a_refresh_finds_is_mended_at_once(tmp_path, folder):
    write(folder, a_md="apples", b_md="bananas")
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    index.close()
    db = sqlite3.connect(file)
    db.execute("DROP TABLE passages")
    db.close()
    index = ProjectIndex(file)
    write(folder, a_md="cherries")
    assert refresh(index, found(folder)) == {"files": 2, "skipped": []}
    assert paths(index.search(["cherries bananas"], 8)) == ["a.md", "b.md"]
    index.close()


def test_an_unreadable_error_text_counts_as_damage(index, folder, monkeypatch):
    """Python raises this where SQLite's message about damaged table definitions is not UTF-8."""
    write(folder, a_md="apples")
    refresh(index, found(folder))

    def chosen(*_):
        raise UnicodeDecodeError("utf-8", b"\x8f", 0, 1, "invalid")

    with monkeypatch.context() as patched:
        patched.setattr(index, "_chosen", chosen)
        with pytest.raises(UnicodeDecodeError):
            index.search(["apples"], 8)
    steps = []
    refresh(index, found(folder), progress=lambda done, of: steps.append(done))
    assert steps == [0, 1] and paths(index.search(["apples"], 8)) == ["a.md"]


@pytest.mark.parametrize("failures", [2, 1000])
def test_a_damaged_index_that_cannot_be_deleted_yet(tmp_path, folder, monkeypatch, failures):
    write(folder, a_md="apples")
    file = tmp_path / "one.db"
    index = ProjectIndex(file)
    refresh(index, found(folder))
    index._db.execute("DROP TABLE passages")
    write(folder, a_md="cherries")
    monkeypatch.setattr(project_index, "DELETE_WAIT_S", 0.001)
    unlink, tries = type(file).unlink, []

    def held(path, missing_ok=False):
        if path == file:
            tries.append(path)
            if len(tries) <= failures:
                raise PermissionError
        unlink(path, missing_ok=missing_ok)

    with monkeypatch.context() as patched:
        patched.setattr(type(file), "unlink", held)
        if failures > 100:
            with pytest.raises(PermissionError):
                refresh(index, found(folder))
        else:
            refresh(index, found(folder))
    assert refresh(index, found(folder)) == {"files": 1, "skipped": []}
    assert paths(index.search(["cherries"], 8)) == ["a.md"]
    index.close()


def test_a_file_that_cannot_be_opened_says_so(tmp_path, monkeypatch):
    def connect(*_, **__):
        raise sqlite3.OperationalError("unable to open database file")

    monkeypatch.setattr(sqlite3, "connect", connect)
    with pytest.raises(sqlite3.OperationalError):
        ProjectIndex(tmp_path / "one.db")


def test_a_closed_index_is_not_made_again(index, folder, tmp_path):
    index.close()
    (tmp_path / "projects" / "one.db").unlink()
    with pytest.raises(sqlite3.ProgrammingError):
        index.search(["apples"], 8)
    with pytest.raises(sqlite3.ProgrammingError):
        refresh(index, [])
    assert not (tmp_path / "projects" / "one.db").exists()


def test_a_stopped_refresh_leaves_a_usable_index(index, folder):
    write(folder, a_md="apples", b_md="bananas")
    refresh(index, found(folder))
    # Other lengths than before: on Windows two writes can get the same time, and then only the size tells.
    write(folder, a_md="cherries", b_md="plums")
    (folder / "c.md").write_text("elderberries")
    done = []
    result = refresh(index, found(folder), progress=lambda count, of: done.append(count), stopped=lambda: 1 in done)
    assert done == [0, 1] and result == {"files": 2, "skipped": []}
    assert paths(index.search(["apples bananas"], 8)) == ["a.md", "b.md"]
    assert index.search(["cherries"], 8) == []
    refresh(index, found(folder))
    assert paths(index.search(["cherries plums elderberries"], 8)) == ["a.md", "b.md", "c.md"]


def test_a_refresh_that_breaks_off_changes_nothing(index, folder):
    write(folder, a_md="apples")
    refresh(index, found(folder))
    write(folder, a_md="cherries")

    def progress(done, of):
        if done:
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        refresh(index, found(folder), progress=progress)
    assert paths(index.search(["apples"], 8)) == ["a.md"]
    refresh(index, found(folder))
    assert paths(index.search(["cherries"], 8)) == ["a.md"]
