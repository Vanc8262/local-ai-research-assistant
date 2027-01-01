"""The notes page of a project: its lines, its versions, and what is refused."""
import traceback
from datetime import datetime, timezone

import pytest

from assistant.chat.notes import HEADINGS, MAX_LINE, MAX_PAGE, MAX_QUOTE, NoteRefused, as_read, tidy
from assistant.chat.store import Store


@pytest.fixture
def store(tmp_path):
    opened = Store(tmp_path / "chat.db")
    yield opened
    opened.close()


@pytest.fixture
def project(store):
    return store.create_project("Thesis", "", "", [])["id"]


def line(text, heading="decisions", by="you", **extra):
    return {"heading": heading, "text": text, "by": by, "chat_id": None, "message_id": None, "quote": "", **extra}


def texts(page):
    return [saved["text"] for saved in page["lines"]]


def test_a_page_starts_empty_and_keeps_what_a_line_came_from(store, project):
    assert store.notes(project) == {"number": 0, "at": None, "lines": []}
    page = store.add_notes(project, [line(" Use\nSQLite ", by="model", chat_id="c", message_id="m", quote="q " * 400)])
    (saved,) = page["lines"]
    assert page == store.notes(project) and page["number"] == 1 and page["at"] == saved["at"]
    assert saved == {"id": saved["id"], "heading": "decisions", "text": "Use SQLite", "by": "model", "at": page["at"],
                     "chat_id": "c", "message_id": "m", "quote": saved["quote"]}
    assert saved["quote"].startswith("q q") and len(saved["quote"]) <= MAX_QUOTE
    with pytest.raises(ValueError, match="no such project"):
        store.add_notes("missing", [line("a")])


def test_each_change_keeps_the_version_before(store, project):
    used, seen = store.project(project)["updated_at"], store.revision
    pages = [store.add_notes(project, [line("one"), line("two")])]
    one, two = (saved["id"] for saved in pages[0]["lines"])
    pages.append(store.change_note(project, one, old_text="one", heading="decisions", text="uno"))
    pages.append(store.remove_note(project, two))
    pages.append(store.add_notes(project, [line("three")], remove={one, "missing"}))
    assert [texts(page) for page in pages] == [["one", "two"], ["uno", "two"], ["uno"], ["three"]]
    assert [store.note_version(project, number) for number in (1, 2, 3, 4)] == pages
    assert store.note_versions(project) == [
        {"number": page["number"], "at": page["at"], "count": len(page["lines"])} for page in reversed(pages)]
    assert store.note_version(project, 5) is None
    assert store.revision == seen + 4 and store.project(project)["updated_at"] == used


def test_what_changes_nothing_makes_no_version(store, project):
    page = store.add_notes(project, [line("one"), line("one"), line("one", "steps")])
    assert texts(page) == ["one", "one"]            # once under each heading
    first, seen = page["lines"][0]["id"], store.revision
    assert store.add_notes(project, [line(" one ")]) == page
    assert store.remove_note(project, "missing") == page
    assert store.change_note(project, first, old_text="one", heading="decisions", text="one ") == page
    assert store.restore_notes(project, 1) == page
    assert len(store.note_versions(project)) == 1 and store.revision == seen


def test_a_line_changed_into_another_is_stored_once(store, project):
    page = store.add_notes(project, [line("one"), line("two")])
    assert texts(store.change_note(project, page["lines"][1]["id"], old_text="two", heading="decisions",
                                   text="one")) == ["one"]


def test_an_old_version_can_be_brought_back_and_undone(store, project):
    first = store.add_notes(project, [line("one")])
    second = store.add_notes(project, [line("two")], remove={first["lines"][0]["id"]})
    back = store.restore_notes(project, 1)
    assert back["number"] == 3 and back["lines"] == first["lines"]
    undone = store.restore_notes(project, 2)
    assert undone["number"] == 4 and undone["lines"] == second["lines"]
    with pytest.raises(ValueError, match="no such version"):
        store.restore_notes(project, 9)


def test_a_changed_model_line_says_both(store, project):
    (saved,) = store.add_notes(project, [line("one", by="model")])["lines"]
    (moved,) = store.change_note(project, saved["id"], old_text="one", heading="steps", text="one")["lines"]
    assert moved == {**saved, "heading": "steps"}
    (changed,) = store.change_note(project, saved["id"], old_text="one", heading="steps", text="two")["lines"]
    assert changed == {**moved, "text": "two", "by": "both", "at": changed["at"]} and changed["at"] > moved["at"]
    (again,) = store.change_note(project, saved["id"], old_text="two", heading="steps", text="three")["lines"]
    assert again["by"] == "both"
    own = store.add_notes(project, [line("mine")])["lines"][0]
    assert store.change_note(project, own["id"], old_text="mine", heading="decisions",
                             text="my own")["lines"][0]["by"] == "you"


def test_a_line_changed_meanwhile_is_refused(store, project):
    saved = store.add_notes(project, [line("one")])["lines"][0]["id"]
    page = store.change_note(project, saved, old_text="one", heading="decisions", text="phone")
    for line_id, old_text in ((saved, "one"), ("missing", "phone")):
        with pytest.raises(NoteRefused) as refused:
            store.change_note(project, line_id, old_text=old_text, heading="decisions", text="desktop")
        assert refused.value.code == "changed"
        assert refused.value.message == "This line was changed meanwhile. It is up to date now."
    assert store.notes(project) == page


def test_lines_keep_the_order_of_the_headings(store, project):
    store.add_notes(project, [line(heading, heading) for heading in reversed(HEADINGS)])
    page = store.add_notes(project, [line("later", "state")])
    assert texts(page) == ["state", "later", *list(HEADINGS)[1:]]
    page = store.change_note(project, page["lines"][0]["id"], old_text="state", heading="decisions", text="state")
    assert texts(page) == ["later", "decisions", "state", *list(HEADINGS)[2:]]      # added to that heading last
    with pytest.raises(ValueError, match="no such heading"):
        store.add_notes(project, [line("x", "other")])
    assert store.notes(project) == page


def test_a_full_page_refuses_another_line(store, project):
    full = MAX_PAGE // MAX_LINE
    page = store.add_notes(project, [line(f"{n:03}" + "x" * (MAX_LINE - 3)) for n in range(full)])
    assert len(page["lines"]) == full
    with pytest.raises(NoteRefused) as refused:
        store.add_notes(project, [line("y")])
    assert refused.value.code == "full" and store.notes(project) == page
    first = page["lines"][0]
    page = store.add_notes(project, [line("y")], remove={first["id"]})     # room is counted after the removal
    assert texts(page)[-1] == "y"
    page = store.change_note(project, page["lines"][-1]["id"], old_text="y", heading="decisions", text="y" * 299)
    store.add_notes(project, [line("z")])
    with pytest.raises(NoteRefused, match="full"):         # a longer line needs room too
        store.change_note(project, page["lines"][-1]["id"], old_text="y" * 299, heading="decisions", text="y" * 300)


def test_tidy_takes_out_what_cannot_be_seen():
    assert tidy("  a\u200bb\u202ec\u2066\r\n\td\x00e \ufeff f\ud800\U000e0041 ", 300) == "abc de f"
    assert tidy("caf\u00e9 \u4f60\u597d \U0001f426", 300) == "caf\u00e9 \u4f60\u597d \U0001f426"
    assert tidy("one two", 4) == "one"
    assert tidy("\u200b\n\x07", 300) == ""


def test_refusals_hold_no_text_of_the_line(store, project):
    marker = "zebrafinch"
    saved = store.add_notes(project, [line(marker)])["lines"][0]["id"]
    store.add_notes(project, [line(f"{n:03}" + "x" * (MAX_LINE - 3)) for n in range(MAX_PAGE // MAX_LINE - 1)])
    tries = {
        "empty": lambda: store.add_notes(project, [line(marker + "2"), line(" \u200b ")]),
        "too_long": lambda: store.add_notes(project, [line(marker + "x" * MAX_LINE)]),
        "full": lambda: store.add_notes(project, [line(marker + "x" * (MAX_LINE - len(marker)))]),
        "changed": lambda: store.change_note(project, saved, old_text=marker + "2", heading="steps", text=marker + "3"),
    }
    for code, attempt in tries.items():
        with pytest.raises(NoteRefused) as refused:
            attempt()
        assert (str(refused.value), refused.value.code) == (code, code)
        said = "".join(traceback.TracebackException.from_exception(refused.value).format_exception_only())
        assert marker not in said + refused.value.message and refused.value.__context__ is None
    with pytest.raises(ValueError) as unknown:
        store.add_notes(project, [line("x", marker)])
    assert marker not in str(unknown.value)


def test_a_line_may_have_exactly_the_limit(store, project):
    assert texts(store.add_notes(project, [line("x" * MAX_LINE + " \n")])) == ["x" * MAX_LINE]
    with pytest.raises(NoteRefused, match="too_long"):
        store.add_notes(project, [line("y" * MAX_LINE + " z")])


def test_the_model_reads_the_used_headings_with_their_dates():
    assert as_read([]) == ""
    def at(day):        # noon here, so it is that day wherever the test runs
        return datetime(2027, 1, day, 12).astimezone(timezone.utc).isoformat(timespec="microseconds")

    lines = [{**line("Use SQLite"), "at": at(1)}, {**line("No cloud"), "at": at(12)},
             {**line("Write the tests", "steps"), "at": at(2)}]
    assert as_read(lines) == ("Decisions\n- Use SQLite (Jan 1)\n- No cloud (Jan 12)\n"
                              "Next steps\n- Write the tests (Jan 2)")
