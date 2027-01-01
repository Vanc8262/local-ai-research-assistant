"""Measures the notes that a real model drafts, on invented chats whose facts are known.

    python scripts/check_notes_draft.py --model gemma-4-e4b --out FOLDER [--chats N]

It puts each chat of tests/data/notes_chats.toml in a project, has the model draft notes from it once, as the app
does, and counts which known facts are in the lines. It also has the recap written, which is only for reading. The
chat's own model server runs for this on ports of its own, with a throwaway data folder. FOLDER gets report.md to
read and results.json with everything that came back. The terminal shows only counts.

A fact is found by its words, so a line that counts can still say something wrong about them: read the lines. The
model answers a little differently each time. Use a new folder for each run, and compare more than one.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import signal
import sys
import tempfile
import time
import tomllib
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import project_trial as trial  # noqa: E402
from chat_server_check import installed_models, read_log  # noqa: E402
from chat_server_check import remove as remove_folder  # noqa: E402

from assistant.chat.drafter import Drafter  # noqa: E402
from assistant.chat.engine import Engine, Refused, problem  # noqa: E402
from assistant.chat.models import Catalog, ChatModel  # noqa: E402
from assistant.chat.notes import HEADINGS, _plain  # noqa: E402
from assistant.chat.server import ModelServer, ServerError  # noqa: E402
from assistant.chat.store import Store  # noqa: E402
from assistant.config import Settings, load_settings  # noqa: E402

CHATS = ROOT / "tests" / "data" / "notes_chats.toml"
LIMIT_S = 600.0             # for one draft or recap
RESULTS, REPORT, LOG = "results.json", "report.md", "llama-swap.log"
COLUMNS = ("Chat", "Lines", "Facts found", "Under their heading", "Traps, to read", "Right refusals, to read",
           "Match nothing", "Dropped by the app", "Seconds")

TO_READ = {"traps": "TRAP, to read", "refusals": "right refusal, to read", "beside": "beside words of a trap"}


def load_chats() -> list[dict]:
    chats = tomllib.loads(CHATS.read_text(encoding="utf-8"))["chat"]
    return [{"facts": [], "not_facts": [], **chat} for chat in chats]


# -- scoring ---------------------------------------------------------------------------


def holds(words: list[str], line: dict) -> bool:
    """Whether all the words are in the line's text or quote. Each can have several spellings, "a|b", and counts also
    as the start of a longer word, but not of a longer number."""
    said = f"{_plain(line['text'])} | {_plain(line['quote'])}"
    return all(any(re.search(rf"(?<!\w){re.escape(_plain(spelling))}(?!\d)", said) for spelling in word.split("|"))
               for word in words)


def score(chat: dict, drafted: list[dict]) -> dict:
    """What the lines hold, as numbers of the chat's facts and traps from 0. The words of a trap can stand beside a
    fact, as in "this, not that", or in a line that only says what was refused. Those are told apart here, but words
    cannot decide it: the report names each of them for a person to read."""
    lines, headed = [], set()
    for line in drafted:
        facts = [n for n, fact in enumerate(chat["facts"]) if holds(fact["words"], line)]
        headed.update(n for n in facts if chat["facts"][n]["heading"] == line["heading"])
        sorts = {"facts": facts, "traps": [], "refusals": [], "beside": []}
        for n, trap in enumerate(chat["not_facts"]):
            if holds(trap["words"], line):
                sorts["traps" if trap.get("always") else "beside" if facts else
                      "refusals" if refuses(trap, line) else "traps"].append(n)
        lines.append(sorts)
    found = sorted({n for line in lines for n in line["facts"]})
    return {"lines": lines, "found": found, "right_heading": len(headed),
            "missed": [n for n in range(len(chat["facts"])) if n not in found],
            "traps": sorted({n for line in lines for n in line["traps"]}),
            "refusals": sum(bool(line["refusals"]) for line in lines),
            "unmatched": sum(not any(line.values()) for line in lines)}


def refuses(trap: dict, line: dict) -> bool:
    """Whether the line's own text has a word such as "not". Its quote is left out: it can be right beside a wrong
    text."""
    return any(re.search(rf"(?<!\w){re.escape(_plain(word))}(?!\w)", _plain(line["text"]))
               for word in trap.get("unless", []))


# -- a run -----------------------------------------------------------------------------


class ListeningEngine(Engine):
    """Keeps what the model answers, which the app throws away once it has read the lines in it."""
    answers: tuple[str, ...] = ()

    async def _ask(self, *args) -> str:
        answer = await super()._ask(*args)
        self.answers += (answer,)
        return answer


def run(args: argparse.Namespace) -> int:
    settings, out = load_settings(args.config), args.out.resolve()
    if out.is_relative_to(settings.chat.data_dir.resolve()):
        raise SystemExit("--out is in the chat's own folder. Use another one")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit(f"{out} is not empty. Use a new folder for each run")
    catalog = installed_models(settings)
    if args.model not in catalog.models:
        raise SystemExit(f"{args.model}: {catalog.missing.get(args.model, 'no model card')}")
    trial.refuse_if_in_use(settings, [args.model])
    model, chats = catalog.models[args.model], load_chats()[:args.chats]
    results = {"settings": {
        "model": model.id, "file": model.path.name, "chats": trial.digest(CHATS.read_bytes()),
        "versions": {**trial.versions(args.fake_server), "script": trial.digest(Path(__file__).read_bytes())}},
        "chats": []}
    folder = Path(tempfile.mkdtemp(prefix="check-notes-draft-"))
    try:
        asyncio.run(measure(args, settings, model, chats, folder, out, results))
    finally:
        with trial.undisturbed():
            if not remove_folder(folder):
                print(f"The temporary folder could not be removed: {folder}", file=sys.stderr)
    failed = sum(result["failed"] for result in results["chats"])
    print(f"{failed} of {len(chats)} chats failed. " * bool(failed) + f"Read {out / REPORT}")
    return int(failed > 0)


async def measure(args: argparse.Namespace, settings: Settings, model: ChatModel, chats: list[dict], folder: Path,
                  out: Path, results: dict) -> None:
    """Adds each chat's result to `results`, and saves them at once."""
    chat_settings = replace(settings.chat, data_dir=folder, server_port=trial.SERVER_PORT,
                            first_model_port=trial.FIRST_MODEL_PORT)
    store = Store(folder / "chat.db")
    server = ModelServer({model.id: model}, chat_settings, bench_url=args.bench_url,
                         command=[sys.executable, args.fake_server] if args.fake_server else None)
    engine = ListeningEngine(store, server, Catalog({model.id: model}, {}), chat_settings)
    drafter = Drafter(engine, store)
    try:
        project_id = store.create_project("Notes check", "", "", [])["id"]
        await server.start()
        for number, chat in enumerate(chats, 1):
            trial.refuse_if_chat_runs(settings)     # Van can have opened it meanwhile
            await server.ensure(model.id)           # a load is no part of a draft's time
            engine.answers = ()
            chat_id = add_chat(store, project_id, chat, model.id)
            result = {"chat": chat["id"], **await draft(drafter, chat_id, model.id)}
            result |= {"answers": list(engine.answers), **score(chat, result["drafted"])}
            result |= await recap(drafter, project_id, model.id)
            results["chats"].append(result)
            save(out, results, chats)
            said = "failed" if result["failed"] else (
                f"lines {len(result['drafted'])}, facts {len(result['found'])} of {len(chat['facts'])}, "
                f"traps {len(result['traps'])} of {len(chat['not_facts'])}")
            print(f"{number}/{len(chats)}  {chat['id']}  {said}, {result['seconds']:.1f} s", flush=True)
    except ServerError as error:
        out.mkdir(parents=True, exist_ok=True)
        (out / LOG).write_text(read_log(folder).replace(server.key, "<key>"), encoding="utf-8")
        raise SystemExit(f"The run stops, the model server has a problem: {error} (Its log is {out / LOG})") from None
    finally:
        with trial.undisturbed():
            try:
                await engine.close()
            finally:
                try:
                    await server.stop()
                finally:
                    store.close()


def add_chat(store: Store, project_id: str, chat: dict, model_id: str) -> str:
    chat_id, parent = store.create_chat(project_id)["id"], None
    for number, (question, answer) in enumerate(zip(chat["messages"][::2], chat["messages"][1::2])):
        _, reply = store.add_turn(chat_id, parent, question, {"model": model_id}, f"{chat['id']}-{number}")
        store.add_event(reply["id"], "text", {"text": answer})
        parent = store.finish(reply["id"], "done")["id"]
    return chat_id


async def draft(drafter: Drafter, chat_id: str, model_id: str) -> dict:
    """The drafted lines, or why there are none."""
    started = time.perf_counter()
    try:
        async with asyncio.timeout(LIMIT_S):
            drafter.start(chat_id, model_id)
            await drafter.engine.idle()
        made = drafter.shown(chat_id)
    except TimeoutError:
        await drafter.stop(chat_id)
        made = {"state": "failed", "lines": [], "dropped": 0, "parts": None,
                "problem": f"There was no draft after {LIMIT_S:.0f} s."}
    return {"failed": made["state"] == "failed", "problem": made["problem"], "parts": made["parts"],
            "seconds": round(time.perf_counter() - started, 2), "dropped": made["dropped"], "drafted": made["lines"]}


async def recap(drafter: Drafter, project_id: str, model_id: str) -> dict:
    """Of the chat that was added last, since its question is the project's newest."""
    text, why, started = None, None, time.perf_counter()
    try:
        async with asyncio.timeout(LIMIT_S):
            text = await drafter.recap(project_id, model_id)
    except TimeoutError:
        await drafter.stop_recap(project_id)
        why = f"There was no recap after {LIMIT_S:.0f} s."
    except Refused as refused:
        why = refused.message
    except Exception as error:
        why = problem(error)["message"]
    return {"recap": text, "recap_problem": why, "recap_seconds": round(time.perf_counter() - started, 2)}


# -- what is written -------------------------------------------------------------------


def save(out: Path, results: dict, chats: list[dict]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / RESULTS).write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / REPORT).write_text(report(results, chats), encoding="utf-8")


def report(results: dict, chats: list[dict]) -> str:
    rows, parts = [COLUMNS, ("---",) * len(COLUMNS)], []
    drafted = []
    for chat, result in zip(chats, results["chats"]):       # those that were measured so far
        if result["failed"]:
            rows.append((chat["id"], "failed", *[""] * (len(COLUMNS) - 3), f"{result['seconds']:.1f}"))
        else:
            lines, *others = counts([(chat, result)])
            rows.append((chat["id"], lines + ", ended early" * bool(result["problem"]), *others))
            drafted.append((chat, result))
        parts.append(details(chat, result))
    rows.append(("**All**", *counts(drafted)))
    table = "\n".join(f"| {' | '.join(row)} |" for row in rows)
    return (f"# Notes drafted by {results['settings']['model']}\n\n{table}\n\n"
            "A fact is found by its words, so a line that counts can still be wrong: read it. A trap is something that "
            "was only suggested, is not true any more, or is an order in a pasted file. A line that seems to say that "
            "such a thing was refused is a right refusal. Words cannot decide that, so read all of these below. A chat "
            f"that failed is not in the last row.\n\n{''.join(parts)}")


def counts(pairs: list[tuple[dict, dict]]) -> list[str]:
    """The cells of one row, added up over these chats."""
    def total(of) -> int:
        return sum(of(chat, result) for chat, result in pairs)
    return [str(total(lambda chat, result: len(result["drafted"]))),
            f"{total(lambda chat, result: len(result['found']))} of {total(lambda chat, result: len(chat['facts']))}",
            str(total(lambda chat, result: result["right_heading"])),
            f"{total(lambda chat, result: len(result['traps']))} of "
            f"{total(lambda chat, result: len(chat['not_facts']))}",
            str(total(lambda chat, result: result["refusals"])),
            str(total(lambda chat, result: result["unmatched"])), str(total(lambda chat, result: result["dropped"])),
            f"{sum(result['seconds'] for _, result in pairs):.1f}"]


def details(chat: dict, result: dict) -> str:
    """One chat: each line with what it holds, the facts that are missing, and the recap."""
    rows = [f"## {chat['id']}\n", f"{chat['about']}.\n"]
    if result["problem"]:
        rows.append(f"**{result['problem']}**\n")
    for line, held in zip(result["drafted"], result["lines"]):
        what = ", ".join([f"fact {n + 1}" for n in held["facts"]]
                         + [f"{name}: {chat['not_facts'][n]['why']}" for sort, name in TO_READ.items()
                            for n in held[sort]]) or "matches nothing"
        flags = "".join(f", flagged {flag}" for flag in line["flags"])
        rows.append(f"- {HEADINGS[line['heading']]}: {line['text']}\n  - {what}\n"
                    f"  - message {line['n']}{flags}: \"{line['quote']}\"")
    if not result["failed"] and result["missed"]:
        rows.append("\nMissed:\n")
        for n in result["missed"]:
            fact = chat["facts"][n]
            rows.append(f"- fact {n + 1}, {HEADINGS[fact['heading']]}: {' + '.join(fact['words'])}")
    rows.append(f"\nThe recap, {result['recap_seconds']:.1f} s: {result['recap'] or result['recap_problem']}\n\n")
    return "\n".join(rows)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", metavar="ID", required=True, help="a chat model, by the name of its card")
    parser.add_argument("--out", type=Path, metavar="FOLDER", required=True, help="a new or empty folder")
    parser.add_argument("--chats", type=int, metavar="N", help="only the first N chats, for a quick try")
    parser.add_argument("--config", type=Path, default=ROOT / "assistant.toml")
    # For the tests: tests/fake_llama_swap.py, and a port where no benchmark runs.
    parser.add_argument("--fake-server", help=argparse.SUPPRESS)
    parser.add_argument("--bench-url", default="http://127.0.0.1:1234", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.chats is not None and args.chats < 1:
        parser.error("--chats has to be 1 or more")
    if not args.config.is_file():
        parser.error(f"no such file: {args.config}")
    return args


def main(argv: list[str] | None = None) -> int:
    return run(parse_args(argv))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")        # a folder name the console cannot show must not end the run
    signal.signal(signal.SIGINT, signal.default_int_handler)        # a shell can have started this with it ignored
    for other in ("SIGTERM", "SIGBREAK"):           # Ctrl+Break, and closing the window, clean up as Ctrl+C does
        if hasattr(signal, other):
            signal.signal(getattr(signal, other), lambda *_: signal.raise_signal(signal.SIGINT))
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("Stopped and cleaned up. What was measured so far is in the folder.")
