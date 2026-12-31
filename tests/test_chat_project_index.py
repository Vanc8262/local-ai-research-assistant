"""The word index of one project's files: what is read again, what a question finds, and what survives trouble."""
import json
import os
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


def refresh(index, files, skipped=(), progress=lambda done, of: None, stopped=lambda: False):
    return index.refresh(Listing(files, list(skipped), []), progress, stopped)


def paths(hits):
    return [hit.path for hit in hits]


def skip(path, why, place_id="p1"):
    return {"place_id": place_id, "path": path, "why": why}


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
    write(folder, a_md="apples", b_md="Zanzibarian bananas")
    refresh(index, found(folder))
    (folder / "b.md").unlink()
    assert refresh(index, found(folder)) == {"files": 1, "skipped": []}
    assert index.search(["bananas"], 8) == []
    assert index.files() == [{"place_id": "p1", "path": "a.md"}]
    index.close()
    assert b"Zanzibarian" not in (tmp_path / "projects" / "one.db").read_bytes()


def test_files_of_two_places_with_one_path_are_kept_apart(index, tmp_path):
    for name in ("one", "two"):
        write((tmp_path / name).resolve(), a_md=f"apples of {name}")
    refresh(index, found((tmp_path / "one").resolve(), "p1") + found((tmp_path / "two").resolve(), "p2"))
    assert index.files() == [{"place_id": "p1", "path": "a.md"}, {"place_id": "p2", "path": "a.md"}]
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
    assert refresh(index, files)["skipped"] == [skip("c.md", "is not text")]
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
    write(folder, a_md="cherries", b_md="damsons")
    (folder / "c.md").write_text("elderberries")
    done = []
    result = refresh(index, found(folder), progress=lambda count, of: done.append(count), stopped=lambda: 1 in done)
    assert done == [0, 1] and result == {"files": 2, "skipped": []}
    assert paths(index.search(["apples bananas"], 8)) == ["a.md", "b.md"]
    assert index.search(["cherries"], 8) == []
    refresh(index, found(folder))
    assert paths(index.search(["cherries damsons elderberries"], 8)) == ["a.md", "b.md", "c.md"]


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
