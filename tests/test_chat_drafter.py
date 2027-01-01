"""A draft of notes: made part by part from a chat, kept until the person saves lines of it or throws it away."""
import asyncio
import json
import logging
import sqlite3

import httpx
import pytest

import fake_model
from assistant.chat.drafter import Drafter
from assistant.chat.engine import Refused
from assistant.chat.notes import COMPARE_SCHEMA, DRAFT_SCHEMA, MAX_DRAFT, MAX_LINE, MAX_PAGE, PART_CHARS, NoteRefused
from assistant.chat.server import ServerError
from assistant.chat.store import Store
from assistant.client import AsyncChatClient
from test_chat_engine import (  # noqa: F401  (the fixtures: an engine in this process, and one on the stand-in server)
    GEMMA, QWEN, anyio_backend, catalog, double, no_real_machine, note, nothing_unretrieved, projects, refused, send,
    settings, start, store, until)

pytestmark = pytest.mark.anyio

NOTES = "Gemma 4 E4B is still writing notes. Wait for it, or stop it."
PAD = "x" * (PART_CHARS - 1000)     # with this in it, a message fills a request


class Model:
    """Answers each request once the test has an answer for it."""

    def __init__(self):
        self.asked = []
        self.answers = asyncio.Queue()

    async def __call__(self, request):
        self.asked.append(json.loads(request.content))
        answer = await self.answers.get()
        if isinstance(answer, int):
            return httpx.Response(answer)
        return httpx.Response(200, content=fake_model.sse({"content": answer}))

    def says(self, *answers):
        for answer in answers:
            self.answers.put_nowait(answer)


@pytest.fixture
async def model(double):
    """The model of `double`, which is loaded."""
    model = Model()
    await double._client.close()
    double._client = AsyncChatClient(double.server.base_url, "", transport=httpx.MockTransport(model))
    double.server.model = GEMMA
    return model


@pytest.fixture
def drafter(double, store, model):
    return Drafter(double, store)


@pytest.fixture
def project(store):
    return store.create_project("Garden", "", "", [])["id"]


numbers = iter(range(10**6))


def talk(store, project, *texts, chat=None, parent=None):
    """A chat of these texts, in turn from the person and the model."""
    chat = chat or store.create_chat(project)["id"]
    for question, answer in zip(texts[::2], texts[1::2]):
        _, reply = store.add_turn(chat, parent, question, {"model": GEMMA}, f"talk{next(numbers)}")
        if answer:
            store.add_event(reply["id"], "text", {"text": answer})
        store.finish(reply["id"], "done")
        parent = reply["id"]
    return chat


def ids_of(store, chat):
    return [message["id"] for message in store.path_to(store.get_chat(chat)["active_leaf"])]


def line(text, quote, message=1, heading="decisions"):
    return {"message": message, "quote": quote, "heading": heading, "text": text}


def lines(*rows):
    return json.dumps({"lines": rows})


def changes(*rows):
    return json.dumps({"changes": [dict(zip(("note", "line", "action"), row)) for row in rows]})


async def ended(drafter, chat):
    await until(lambda: drafter.shown(chat)["state"] != "running")
    await drafter.engine.idle()
    return drafter.shown(chat)


def texts(rows):
    return [row["text"] for row in rows]


def picked(draft, *numbers, **changes):
    return [{**{name: draft["lines"][n][name] for name in ("id", "heading", "text")}, **changes} for n in numbers]


@pytest.fixture
async def ready(drafter, store, project, model):
    """A chat and its draft of two lines."""
    chat = talk(store, project, "We plant beans in May", "Good. Buy the seeds first then")
    model.says(lines(line("Plant beans in May", "plant beans in May"), line("Buy seeds", "Buy the seeds", 2, "steps")))
    drafter.start(chat, GEMMA)
    return chat, await ended(drafter, chat)


# -- making one -------------------------------------------------------------------------


async def test_a_draft_goes_part_by_part_and_waits(drafter, store, project, model, double):
    chat = talk(store, project, f"We plant beans in May {PAD}", f"Good {PAD}", "Water them every day", "Yes, every day")
    ids, seen = ids_of(store, chat), store.revision
    draft = drafter.start(chat, GEMMA)
    assert draft == drafter.shown(chat) == {
        "chat_id": chat, "project_id": project, "leaf_id": ids[-1], "model": GEMMA, "state": "running", "done": 0,
        "parts": 2, "lines": [], "silent": [], "dropped": 0, "problem": None, "at": draft["at"], "behind": False}
    assert store.revision > seen
    for done in (0, 1):
        await until(lambda: len(model.asked) == done + 1)
        assert (drafter.shown(chat)["done"], drafter.shown(chat)["lines"]) == (done, [])
        assert (await double.status())["working"] == {"kind": "draft", "project_id": project, "chat_id": chat,
                                                      "model": GEMMA}
        seen = store.revision
        model.says(lines(line("Plant in May", "plant beans in May")) if done == 0 else
                   lines(line("Water daily", "every day", 4), line("No", "never said", 3)))
        await until(lambda: store.revision > seen)
    draft = await ended(drafter, chat)
    assert (draft["state"], draft["done"], draft["dropped"], draft["problem"]) == ("ready", 2, 1, None)
    first, second = draft["lines"]
    assert first == {"id": first["id"], "action": "add", "heading": "decisions", "text": "Plant in May",
                     "quote": "plant beans in May", "message_id": ids[0], "n": 1, "role": "user", "flags": [],
                     "old": None, "mark": "local"}
    assert (second["message_id"], second["n"], second["role"], second["flags"]) == (
        ids[3], 4, "assistant", ["model_said"]) and second["id"] != first["id"]
    assert draft["silent"] == [{"first": 2, "last": 3, "message_id": ids[1]}]
    assert [body["max_tokens"] for body in model.asked] == [1500, 1500]
    assert all(body["response_format"]["json_schema"]["schema"] == DRAFT_SCHEMA for body in model.asked)
    assert "message 1, the person" in model.asked[0]["messages"][1]["content"]
    assert "message 4, the model" in model.asked[1]["messages"][1]["content"]
    assert (await double.status())["working"] is None


async def test_a_draft_by_the_model_server(start, store, project):
    engine = await start()
    chat = talk(store, project, "We plant beans in May", "Good")
    async with httpx.AsyncClient(trust_env=False, headers={"Authorization": f"Bearer {engine.server.key}"}) as client:
        await client.post(f"{engine.server.base_url.removesuffix('/v1')}/fake/answers",
                          json=[lines(line("Plant in May", "plant beans in May")), "hang"])
    drafter = Drafter(engine, store)
    drafter.start(chat, GEMMA)
    assert texts((await ended(drafter, chat))["lines"]) == ["Plant in May"]
    drafter.start(chat, GEMMA)                  # and one that hangs
    await until(lambda: engine._job and engine._job.loading_since is None)
    await asyncio.sleep(0.1)
    await drafter.stop(chat)
    await engine.idle()
    assert drafter.shown(chat) is None


async def test_nothing_is_on_the_page_before_it_is_saved(ready, drafter, store, project):
    chat, draft = ready
    assert draft["state"] == "ready" and len(draft["lines"]) == 2
    assert store.notes(project)["number"] == 0
    assert drafter.save(chat, picked(draft, 0)) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Plant beans in May"] and drafter.shown(chat) is None


async def test_only_the_shown_branch_is_read_without_reasoning_and_source_numbers(drafter, store, project, model):
    chat = store.create_chat(project)["id"]
    store.add_turn(chat, None, "the other branch", {"model": GEMMA}, "other")
    _, reply = store.add_turn(chat, None, "When do we plant?", {"model": GEMMA}, "shown")
    store.add_event(reply["id"], "reasoning", {"text": "hidden thoughts"})
    store.add_event(reply["id"], "text", {"text": "We plant beans [1] in May."})
    store.finish(reply["id"], "stopped", sources=[{"n": 1, "text": "a passage"}])
    drafter.start(chat, GEMMA)
    model.says(lines(line("Plant in May", "plant beans in May", 2, "state")))
    draft = await ended(drafter, chat)
    asked = model.asked[0]["messages"][1]["content"]
    assert "When do we plant?" in asked and "We plant beans in May." in asked
    assert not any(words in asked for words in ("other branch", "hidden thoughts", "a passage"))
    assert draft["lines"][0]["quote"] == "plant beans in May"


async def test_what_cannot_be_drafted_is_refused(drafter, store, project, model, double):
    with pytest.raises(KeyError):
        drafter.start("missing", GEMMA)
    nothing = "There is nothing to draft from yet."
    refused("nothing_to_draft", nothing, drafter.start, store.create_chat(project)["id"], GEMMA)
    refused("nothing_to_draft", nothing, drafter.start, talk(store, project, "hello", ""), GEMMA)
    refused("no_project", "Only a chat in a project has notes.", drafter.start, talk(store, None, "a", "b"), GEMMA)
    refused("unknown_model", "That model is not installed.", drafter.start, talk(store, project, "a", "b"), "nope")
    assert double.busy == set() and store._db.execute("SELECT COUNT(*) FROM drafts").fetchone()[0] == 0


async def test_a_question_is_refused_while_a_draft_runs(drafter, store, project, model, double):
    chat = talk(store, project, "a", "b")
    drafter.start(chat, GEMMA)
    refused("busy", NOTES, send, double, chat=store.create_chat()["id"])
    refused("busy", NOTES, drafter.start, chat, QWEN)
    assert drafter.shown(chat)["model"] == GEMMA
    await drafter.stop(chat)


async def test_a_refused_draft_leaves_the_one_that_waits(ready, drafter, double, store):
    chat, draft = ready
    reply = send(double)["reply"]
    with pytest.raises(Refused, match="busy"):
        drafter.start(chat, GEMMA)
    assert drafter.shown(chat) == draft
    await double.stop(reply["id"])
    await double.idle()
    drafter.start(chat, GEMMA)          # a new one takes its place
    assert drafter.shown(chat)["lines"] == []
    await drafter.stop(chat)


async def test_a_draft_that_cannot_be_stored_does_not_run(drafter, store, project, model, double, monkeypatch):
    chat = talk(store, project, "a", "b")

    def full(*args):
        raise sqlite3.OperationalError("database or disk is full")
    monkeypatch.setattr(store, "add_draft", full)
    with pytest.raises(sqlite3.OperationalError):
        drafter.start(chat, GEMMA)
    await double.idle()
    assert model.asked == [] and (await double.status())["working"] is None


async def test_an_empty_answer_is_a_draft_without_lines(drafter, store, project, model):
    chat = talk(store, project, "a", "b")
    for answer, dropped in ((lines(), 0), ("no JSON", 1), ("", 1)):
        drafter.start(chat, GEMMA)
        model.says(answer)
        draft = await ended(drafter, chat)
        assert (draft["state"], draft["lines"], draft["dropped"], draft["problem"]) == ("ready", [], dropped, None)
        assert draft["silent"] == [{"first": 1, "last": 2, "message_id": ids_of(store, chat)[0]}]


async def test_known_and_repeated_lines_are_left_out(drafter, store, project, model):
    chat = talk(store, project, f"We plant beans in May {PAD}", f"Good {PAD}", "We plant beans in May", "ok")
    store.add_notes(project, [note("Buy seeds")])
    drafter.start(chat, GEMMA)
    model.says(lines(line("Plant in May", "plant beans in May"), line("buy **seeds**", "plant beans in May")),
               lines(line("plant in may", "plant beans in May", 3)))
    draft = await ended(drafter, chat)
    assert (texts(draft["lines"]), draft["dropped"]) == (["Plant in May"], 2)
    assert len(model.asked) == 2            # the person's own lines are known, but not compared
    assert "- Buy seeds (" in model.asked[0]["messages"][1]["content"]


async def test_a_line_saved_while_the_draft_is_made_is_known(drafter, store, project, model):
    chat = talk(store, project, "We plant beans in May", "ok")
    drafter.start(chat, GEMMA)
    await until(lambda: model.asked)
    store.add_notes(project, [note("Plant in May")])
    model.says(lines(line("Plant in May", "plant beans in May")))
    draft = await ended(drafter, chat)
    assert (draft["lines"], draft["dropped"], len(model.asked)) == ([], 1, 1)


async def test_the_last_lines_stay_when_there_are_too_many(drafter, store, project, model):
    said = [f"We plant beans in May {PAD}", f"Good {PAD}"] * 2
    chat = talk(store, project, *said)
    drafter.start(chat, GEMMA)
    for part in range(4):
        quote = "plant beans in May" if part % 2 == 0 else "Good " + "x" * 20
        model.says(lines(*(line(f"Line {part}-{n}", quote, part + 1) for n in range(8))))
    draft = await ended(drafter, chat)
    assert len(draft["lines"]) == MAX_DRAFT and draft["dropped"] == 32 - MAX_DRAFT
    assert draft["lines"][0]["text"] == "Line 1-0" and draft["lines"][-1]["text"] == "Line 3-7"
    assert draft["silent"] == [{"first": 1, "last": 1, "message_id": ids_of(store, chat)[0]}]


# -- beside the old lines -------------------------------------------------------------------


@pytest.fixture
def old(store, project):
    page = store.add_notes(project, [{**note("Plant in April"), "by": "model", "said": "model"},
                                     {**note("Buy seeds", "steps"), "by": "both", "said": "you"}])
    return page["lines"]


async def compared(drafter, store, project, model, answer):
    chat = talk(store, project, "We plant beans in May, and the seeds are here", "ok")
    drafter.start(chat, GEMMA)
    model.says(lines(line("Plant in May", "plant beans in May")), answer)
    return chat, await ended(drafter, chat)


def as_stored(store, chat, lines):
    """What an app from before can have left. The store itself changes a draft only while it is made."""
    store._db.execute("UPDATE drafts SET lines = ? WHERE chat_id = ?", (json.dumps(lines), chat))


async def test_new_lines_are_compared_with_the_old_ones(drafter, store, project, model, old):
    answer = changes((1, 1, "replace"), (2, 1, "remove"), (7, 1, "remove"))
    chat, draft = await compared(drafter, store, project, model, answer)
    assert model.asked[1]["response_format"]["json_schema"]["schema"] == COMPARE_SCHEMA
    add, *removals = draft["lines"]
    assert (add["action"], add["text"], add["old"]) == ("add", "Plant in May", None)
    assert [(one["action"], one["heading"], one["text"], one["quote"], one["old"]) for one in removals] == [
        ("remove", line["heading"], line["text"], "plant beans in May",
         {"id": line["id"], "text": line["text"], "by": line["by"]}) for line in old]
    assert len({one["id"] for one in draft["lines"]}) == 3
    assert drafter.save(chat, picked(draft, 0, 1, 2)) == (1, 2)
    page = store.notes(project)
    assert (page["number"], texts(page["lines"])) == (2, ["Plant in May"])


@pytest.mark.parametrize("answer", [500, "no JSON", '{"changes": [3, null, [[]]]}'])
async def test_a_comparison_that_fails_leaves_additions(drafter, store, project, model, old, answer):
    _, draft = await compared(drafter, store, project, model, answer)
    assert (draft["state"], draft["problem"]) == ("ready", None)
    assert [(one["action"], one["text"]) for one in draft["lines"]] == [("add", "Plant in May")]


async def test_a_line_of_the_person_is_not_up_for_removal(drafter, store, project, model, old):
    own = store.add_notes(project, [{**note("Never use peat"), "said": "model"}])["lines"][1]
    chat, draft = await compared(drafter, store, project, model, changes((2, 1, "remove"), (3, 1, "remove")))
    first, second = (asked["messages"][1]["content"] for asked in model.asked)
    assert "- Never use peat (" in first and "Never use peat" not in second and "2. Next steps: Buy seeds" in second
    assert texts(draft["lines"]) == ["Plant in May", "Buy seeds"]
    stored = {**draft["lines"][1], "text": own["text"], "old": {"id": own["id"], "text": own["text"]}}
    as_stored(store, chat, [draft["lines"][0], stored])
    assert drafter.save(chat, picked(draft, 0, 1)) == (1, 0)
    assert "Never use peat" in texts(store.notes(project)["lines"])


async def test_a_drafted_line_takes_nothing_off_the_page(drafter, store, project, model, old):
    """A model once let a line about a column's label take the place of the person's line with the app's name."""
    chat, draft = await compared(drafter, store, project, model, changes((1, 1, "replace")))
    assert drafter.save(chat, picked(draft, 0)) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Plant in April", "Plant in May", "Buy seeds"]


async def test_a_removal_alone_is_not_a_saved_line(drafter, store, project, model, old):
    chat, draft = await compared(drafter, store, project, model, changes((1, 1, "replace")))
    assert drafter.save(chat, picked(draft, 1)) == (0, 1)
    assert texts(store.notes(project)["lines"]) == ["Buy seeds"]


async def test_a_stored_replacement_only_adds(drafter, store, project, model, old):
    chat, draft = await compared(drafter, store, project, model, changes())
    line = {**draft["lines"][0], "action": "replace", "old": {"id": old[0]["id"], "text": "Plant in April"}}
    as_stored(store, chat, [line])
    assert drafter.save(chat, picked(draft, 0)) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Plant in April", "Plant in May", "Buy seeds"]


async def test_removals_give_way_when_there_are_too_many_rows(drafter, store, project, model, old):
    chat = talk(store, project, *[f"We plant beans in May {PAD}", f"Good {PAD}"] * 2)
    drafter.start(chat, GEMMA)
    for part in range(4):
        quote = "plant beans in May" if part % 2 == 0 else "Good " + "x" * 20
        model.says(lines(*(line(f"Line {part}-{n}", quote, part + 1) for n in range((8, 8, 7, 0)[part]))))
    model.says(changes((1, 1, "replace"), (2, 5, "remove")))
    draft = await ended(drafter, chat)
    assert [one["text"] for one in draft["lines"]][:3] == ["Line 0-0", "Plant in April", "Line 0-1"]
    assert [one["action"] for one in draft["lines"]].count("remove") == 1
    assert (len(draft["lines"]), draft["dropped"]) == (MAX_DRAFT, 1)


async def test_a_line_that_changed_meanwhile_is_not_removed(drafter, store, project, model, old):
    answer = changes((1, 1, "replace"), (2, 1, "remove"))
    chat, draft = await compared(drafter, store, project, model, answer)
    store.change_note(project, old[0]["id"], old_text="Plant in April", heading="decisions", text="Plant in March")
    store.change_note(project, old[1]["id"], old_text="Buy seeds", heading="steps", text="Buy more seeds")
    assert drafter.save(chat, picked(draft, 0, 1, 2)) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Plant in March", "Plant in May", "Buy more seeds"]


async def test_an_old_line_that_is_gone(drafter, store, project, model, old):
    chat, draft = await compared(drafter, store, project, model, changes((1, 1, "replace"), (2, 1, "remove")))
    for saved in old:
        store.remove_note(project, saved["id"])
    assert drafter.save(chat, picked(draft, 1, 2)) == (0, 0)
    assert store.notes(project)["lines"] == [] and drafter.shown(chat) is None


# -- what goes wrong, and stopping ----------------------------------------------------------------


async def test_the_model_fails_in_the_first_part(drafter, store, project, model, double):
    chat = talk(store, project, "We plant beans in May", "ok")
    drafter.start(chat, GEMMA)
    model.says(500)
    draft = await ended(drafter, chat)
    assert (draft["state"], draft["problem"], draft["lines"]) == ("failed", "The model stopped answering.", [])
    double.server.model, double.server.error = None, ServerError("load_failed", label="Gemma 4 E4B")
    double.server.hold.set()
    drafter.start(chat, GEMMA)
    draft = await ended(drafter, chat)
    assert draft["problem"] == "Gemma 4 E4B did not load. Details are in llama-swap.log."
    refused("not_ready", "This draft has no lines to save.", drafter.save, chat, [])


@pytest.mark.parametrize("found", [True, False])
async def test_the_model_fails_in_the_second_part(drafter, store, project, model, old, found):
    chat = talk(store, project, f"We plant beans in May {PAD}", f"Good {PAD}")
    drafter.start(chat, GEMMA)
    model.says(lines(line("Plant in May", "plant beans in May")) if found else lines(), 500)
    draft = await ended(drafter, chat)
    assert draft["done"] == 1 and len(model.asked) == 2
    if found:
        assert (draft["state"], draft["problem"]) == ("ready", "The model stopped before the end of the chat.")
        assert texts(draft["lines"]) == ["Plant in May"] and draft["silent"] == []
    else:
        assert (draft["state"], draft["problem"]) == ("failed", "The model stopped answering.")


async def test_messages_that_were_never_read_are_not_called_silent(drafter, store, project, model):
    chat = talk(store, project, "We plant beans in May", f"Good {PAD}", f"Water them {PAD}", "ok")
    drafter.start(chat, GEMMA)
    model.says(lines(line("Plant in May", "plant beans in May")), 500)
    draft = await ended(drafter, chat)
    assert (draft["done"], draft["parts"]) == (1, 2)
    assert draft["silent"] == [{"first": 2, "last": 2, "message_id": ids_of(store, chat)[1]}]


async def test_a_stopped_draft_is_gone_and_the_model_is_free(drafter, store, project, model, double):
    chat = talk(store, project, "a", "b")
    for asked in (False, True):         # before its first step, and while the model writes
        drafter.start(chat, GEMMA)
        if asked:
            await until(lambda: model.asked)
        await drafter.stop(chat)
        assert drafter.shown(chat) is None and (await double.status())["working"] is None
        send(double, chat=store.create_chat()["id"])
        await double.stop(double._reply.id)
        await double.idle()
        assert drafter.shown(chat) is None
    await drafter.stop(chat)            # harmless


async def test_stopping_again_or_another_chat_leaves_the_next_job_alone(drafter, store, project, model, double):
    first, second = talk(store, project, "a", "b"), talk(store, project, "c", "d")
    drafter.start(first, GEMMA)
    await until(lambda: model.asked)
    await drafter.stop(first)
    drafter.start(second, GEMMA)
    await drafter.stop(first)
    await drafter.stop_if_gone()
    assert drafter.shown(second)["state"] == "running" and (await double.status())["working"]["chat_id"] == second
    model.says(lines())
    assert (await ended(drafter, second))["state"] == "ready"
    double.start_job("recap", project, None, GEMMA, lambda ask: asyncio.Event().wait())
    await drafter.stop(second)
    assert (await double.status())["working"]["kind"] == "recap"
    await double.stop_job()
    drafter.start(first, GEMMA)
    await until(lambda: len(model.asked) == 3)
    await drafter.stop(first)
    double.start_job("recap", project, None, GEMMA, lambda ask: asyncio.Event().wait())
    await drafter.stop(first)               # pressed twice, while the draft's job still winds down
    assert (await double.status())["working"]["kind"] == "recap"


async def gone(store, chat, project, how):
    if how == "chat":
        store.delete_chat(chat)
    elif how == "project":
        store.delete_project(project)
    else:
        store.move_chat(chat, store.create_project("Other", "", "", [])["id"])


async def stays_gone(drafter, store, project, model, double, how):
    """Both when the app stops the job at once, and when it only finds out later."""
    for told in (True, False):
        place = project if told else store.create_project("Again", "", "", [])["id"]
        chat = talk(store, place, f"We plant beans in May {PAD}", f"Good {PAD}")       # two requests, if it went on
        asked = len(model.asked)
        drafter.start(chat, GEMMA)
        await until(lambda: len(model.asked) > asked)
        await gone(store, chat, place, how)
        if told:
            await drafter.stop_if_gone()
            assert (await double.status())["working"] is None
        else:
            model.says(lines(line("Plant in May", "plant beans in May")))
        async with asyncio.timeout(10):
            await double.idle()
        assert drafter.shown(chat) is None
        assert store._db.execute("SELECT COUNT(*) FROM drafts").fetchone()[0] == 0
        assert len(model.asked) == asked + 1


async def test_deleting_the_chat_during_a_draft(drafter, store, project, model, double):
    await stays_gone(drafter, store, project, model, double, "chat")


async def test_deleting_the_project_during_a_draft(drafter, store, project, model, double):
    await stays_gone(drafter, store, project, model, double, "project")


async def test_moving_the_chat_during_a_draft(drafter, store, project, model, double):
    await stays_gone(drafter, store, project, model, double, "move")


async def test_a_draft_from_before_a_move_does_not_fill_the_next_one(drafter, store, project, model, double):
    """The same chat, back in its project and drafted again before the first job has ended."""
    chat = talk(store, project, "We plant beans in May", "ok")
    drafter.start(chat, GEMMA)
    await until(lambda: model.asked)
    await gone(store, chat, project, "move")
    await drafter.stop_if_gone()
    store.move_chat(chat, project)
    drafter.start(chat, GEMMA)
    await until(lambda: len(model.asked) == 2)
    assert drafter.shown(chat)["state"] == "running"
    model.says(lines(line("Plant in May", "plant beans in May")))
    draft = await ended(drafter, chat)
    assert (draft["state"], texts(draft["lines"])) == ("ready", ["Plant in May"])


async def test_closing_the_app_during_a_draft(drafter, store, project, model, double, tmp_path):
    chat = talk(store, project, "a", "b")
    drafter.start(chat, GEMMA)
    await until(lambda: model.asked)
    await double.close()
    shown = drafter.shown(chat)
    assert (shown["state"], shown["problem"]) == ("failed", "The app was closed before the draft was ready.")
    refused("closing", "The app is closing.", drafter.start, chat, GEMMA)
    after = Store(tmp_path / "chat.db")
    assert after.draft(chat) == shown
    after.close()


async def test_a_draft_whose_end_could_not_be_saved_does_not_run_for_ever(drafter, store, project, model, monkeypatch):
    chat = talk(store, project, "We plant beans in May", "ok")
    change = store.change_draft

    def full(*args, **columns):
        raise sqlite3.OperationalError("database or disk is full")
    drafter.start(chat, GEMMA)
    monkeypatch.setattr(store, "change_draft", full)
    model.says(lines())
    await until(lambda: model.asked)
    await drafter.engine.idle()
    shown = drafter.shown(chat)
    assert (shown["state"], shown["problem"]) == ("failed", "Something went wrong in the app.")
    monkeypatch.setattr(store, "change_draft", change)
    assert drafter.shown(chat) == shown == store.draft(chat)


async def test_neither_prompt_nor_draft_reaches_the_log(drafter, store, project, model, caplog, capfd, monkeypatch):
    caplog.set_level(logging.DEBUG)
    secret = "zebrafinch zebrafinch"
    chat = talk(store, project, f"{secret} {PAD}", f"{secret} {PAD}")
    store.add_notes(project, [note(f"old {secret}")])
    drafter.start(chat, GEMMA)
    model.says(lines(line(secret, secret)), lines(line(f"{secret} 2", secret, 2)), secret)
    draft = await ended(drafter, chat)
    with pytest.raises(NoteRefused):
        drafter.save(chat, picked(draft, 0, text=secret * 100))
    drafter.save(chat, picked(draft, 0))

    def fail(*args):
        raise RuntimeError(secret)
    for name in ("checked", "compared"):
        drafter.start(chat, GEMMA)
        with monkeypatch.context() as patch:
            patch.setattr(f"assistant.chat.drafter.{name}", fail)
            model.says(lines(line(f"{secret} 3", secret)), lines(line(f"{secret} 4", secret)), changes())
            draft = await ended(drafter, chat)
        assert draft["state"] == ("failed" if name == "checked" else "ready")
        while not model.answers.empty():
            model.answers.get_nowait()
    said = "".join(capfd.readouterr()) + caplog.text
    assert "RuntimeError" in said and "zebrafinch" not in said


# -- saving ------------------------------------------------------------------------------------


async def test_saving_takes_only_the_ticked_lines(ready, drafter, store, project):
    chat, draft = ready
    _, seeds = draft["lines"]
    assert drafter.save(chat, picked(draft, 1)) == (1, 0)
    page = store.notes(project)
    assert page["number"] == 1 and page["lines"] == [
        {"id": page["lines"][0]["id"], "heading": "steps", "text": "Buy seeds", "by": "model", "said": "model",
         "at": page["at"],
         "chat_id": chat, "message_id": seeds["message_id"], "quote": "Buy the seeds", "mark": "local"}]
    with pytest.raises(KeyError):           # it is gone, as after saving in another window
        drafter.save(chat, picked(draft, 0))


async def test_a_line_that_stands_there_already_is_not_counted(ready, drafter, store, project):
    chat, draft = ready
    store.add_notes(project, [note("Plant beans in May")])
    assert drafter.save(chat, picked(draft, 0, 1)) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Plant beans in May", "Buy seeds"]


async def test_lines_made_the_same_count_once(ready, drafter, store, project):
    chat, draft = ready
    assert drafter.save(chat, picked(draft, 0, 1, heading="steps", text="Buy beans")) == (1, 0)
    assert texts(store.notes(project)["lines"]) == ["Buy beans"]


async def test_changed_words_say_both(ready, drafter, store, project):
    chat, draft = ready
    assert drafter.save(chat, [*picked(draft, 0, text="Plant  in June "), *picked(draft, 1, heading="state")]) == (2, 0)
    page = store.notes(project)
    assert page["number"] == 1
    assert [(saved["text"], saved["heading"], saved["by"], saved["said"]) for saved in page["lines"]] == [
        ("Buy seeds", "state", "model", "model"), ("Plant in June", "decisions", "both", "you")]


async def test_a_save_that_is_refused_changes_nothing(ready, drafter, store, project):
    chat, draft = ready
    changed = "This draft was changed meanwhile. Look at it again."
    refused("changed", changed, drafter.save, chat, [*picked(draft, 0), *picked(draft, 1, id="x")])
    for text, code in (("", "empty"), ("x" * (MAX_LINE + 1), "too_long")):
        with pytest.raises(NoteRefused, match=code):
            drafter.save(chat, [*picked(draft, 0), *picked(draft, 1, text=text)])
    store.add_notes(project, [note(f"{n:03}" + "x" * (MAX_LINE - 3)) for n in range(MAX_PAGE // MAX_LINE)])
    with pytest.raises(NoteRefused, match="full"):
        drafter.save(chat, picked(draft, 0, 1))
    assert drafter.shown(chat) == draft and store.notes(project)["number"] == 1


async def test_a_running_draft_cannot_be_saved(drafter, store, project, model):
    chat = talk(store, project, "a", "b")
    drafter.start(chat, GEMMA)
    refused("not_ready", "This draft has no lines to save.", drafter.save, chat, [])
    await drafter.stop(chat)


async def test_a_draft_says_when_the_chat_went_on(ready, drafter, store, project):
    chat, draft = ready
    assert draft["behind"] is False
    talk(store, project, "And then?", "Water", chat=chat, parent=draft["leaf_id"])
    assert drafter.shown(chat) == {**draft, "behind": True}
    assert drafter.save(chat, picked(draft, 0)) == (1, 0)


# -- in a public project ----------------------------------------------------------------


def turn(store, chat, mark="cloud"):
    _, reply = store.add_turn(chat, None, "We plant beans in May", {"model": GEMMA, "mark": mark},
                              f"turn{next(numbers)}", question_mark=mark)
    store.add_event(reply["id"], "text", {"text": "Good"})
    store.finish(reply["id"], "done")


@pytest.fixture
def public(store, project):
    store.set_project_privacy(project, True)
    return project


def marks_of(store, project):
    return {line["text"]: line["mark"] for line in store.notes(project)["lines"]}


async def draft_and_save(drafter, model, chat, between=lambda: None):
    model.says(lines(line("Plant in May", "plant beans in May")), changes())
    drafter.start(chat, GEMMA)
    draft = await ended(drafter, chat)
    between()
    drafter.save(chat, picked(draft, 0))


async def test_a_public_chats_draft_shows_the_model_only_what_may_leave(drafter, store, public, model):
    page = store.add_notes(public, [{**note("The cellar code is under the mat"), "by": "model"},
                                    {**note("Beans are green"), "by": "model", "mark": "cloud"}])["lines"]
    chat = store.create_chat(public, public=True)["id"]
    turn(store, chat)
    await draft_and_save(drafter, model, chat)
    assert len(model.asked) == 2            # the draft, and what it replaces
    assert all("Beans are green" in str(body) and "cellar" not in str(body) for body in model.asked)
    assert marks_of(store, public) == {page[0]["text"]: "local", "Beans are green": "cloud", "Plant in May": "cloud"}


async def test_a_private_chats_draft_reads_all_and_stays(drafter, store, public, model):
    store.add_notes(public, [note("The cellar code is under the mat")])
    chat = store.create_chat(public)["id"]
    turn(store, chat)
    await draft_and_save(drafter, model, chat, lambda: store.release_chat(chat, seen=2))
    assert "cellar" in str(model.asked[0])
    assert marks_of(store, public)["Plant in May"] == "local"       # also though the chat is public by now


@pytest.mark.parametrize("goes", ["chat", "project"])
async def test_lines_saved_after_going_private_stay(drafter, store, public, model, goes):
    chat = store.create_chat(public, public=True)["id"]
    turn(store, chat)
    await draft_and_save(drafter, model, chat, lambda: store.make_chat_private(chat) if goes == "chat"
                         else store.set_project_privacy(public, False))
    assert marks_of(store, public) == {"Plant in May": "local"}


async def test_lines_from_a_message_that_stays_do_too(drafter, store, public, model):
    chat = store.create_chat(public, public=True)["id"]
    turn(store, chat, mark="local")
    await draft_and_save(drafter, model, chat)
    assert marks_of(store, public) == {"Plant in May": "local"}


async def test_drafts_and_recaps_never_use_a_cloud_model(drafter, store, public, model):
    chat = store.create_chat(public, public=True)["id"]
    turn(store, chat)
    refused("local_only", "Pick a model on your PC for this.", drafter.start, chat, "gemini-3.5-flash-lite")
    with pytest.raises(Refused, match="local_only"):
        await drafter.recap(public, "gemini-3.5-flash-lite")
    assert model.asked == [] and drafter.shown(chat) is None
