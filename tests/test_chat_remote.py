"""The switch for phone and laptop: Tailscale Serve as our child, staying awake, and starting with Windows."""
import asyncio
import copy
import json
import logging
import os
import re
import signal
import sqlite3
import subprocess
import sys
import threading
import time
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import httpx
import psutil
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")

from assistant import __main__ as cli
from assistant.chat import remote as chat_remote, run
from assistant.chat.locks import Locks
from assistant.chat.engine import Refused
from assistant.chat.remote import MESSAGES, Remote
from assistant.chat.server import ServerError
from assistant.config import ChatSettings
from assistant.manifest import REPO_ROOT
from test_chat_api import (  # noqa: F401  (the fixtures: the app in this process, and the whole app on a port)
    HOME, HOST, anyio_backend, browser, catalog, chat, free_port, no_adder, no_real_machine, page, problem, sign_in,
    started, store, until)

DESK = "desk.example.ts.net"
LOGIN = "van@example.com"
TARGET = f"http://{HOST}"
LINK = "https://login.tailscale.com/f/serve?node=abc"
FAKE = [sys._base_executable, str(Path(__file__).with_name("fake_tailscale.py"))]      # see test_chat_server.py
STATUS = {"BackendState": "Running", "CertDomains": [DESK],
          "Self": {"DNSName": f"{DESK}.", "UserID": 7, "KeyExpiry": "2027-06-01T10:00:00.123456789Z"},
          "User": {"7": {"ID": 7, "LoginName": LOGIN}, "8": {"ID": 8, "LoginName": "friend@example.com"}}}
OURS = {"TCP": {"443": {"HTTPS": True}}, "Web": {f"{DESK}:443": {"Handlers": {"/": {"Proxy": TARGET}}}}}
OTHER = {"TCP": {"443": {"HTTPS": True}},
         "Web": {f"{DESK}:443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:3000"}}}}}
NAMES = (LOGIN, DESK, "desk.", "van@")

pytestmark = pytest.mark.anyio


class Child:
    """A process that does what the test says. `answer` None: it hangs until it is ended."""
    pid = 2 ** 30       # nobody's
    in_job = False      # it was given to the function that makes it end with the app

    def __init__(self, answer=None, code=0, on_end=lambda: None):
        self.returncode = None
        self._answer, self._code, self._on_end, self._over = answer, code, on_end, threading.Event()
        read, self._write = os.pipe()
        self.stdout = os.fdopen(read, "rb")

    def say(self, text):
        os.write(self._write, text.encode())

    def finish(self, code=0):
        if self.returncode is None:
            self.returncode = code
            self._on_end()
            os.close(self._write)
            self._over.set()

    def communicate(self, timeout=None):
        if self._answer is None:
            self.wait(timeout)
            return b"", None
        self.finish(self._code)
        return self._answer, None

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        if not self._over.wait(timeout):
            raise subprocess.TimeoutExpired("tailscale", timeout)
        return self.returncode

    def terminate(self):
        self.finish(1)
    kill = terminate


class Tailscale:
    """Tailscale on this PC. `serves` are the Serve children, `asks` every question in turn."""

    def __init__(self):
        self.status, self.config = copy.deepcopy(STATUS), {}
        self.serves, self.asks, self.most = [], [], 0
        self.installed = True
        self.starts = True          # Serve shows up in the settings as soon as it runs
        self.hangs = False
        self.leaves = True          # and goes with its program
        self.raw = {}               # what a question gets instead of JSON: text, exit code

    def __call__(self, args, stderr):
        if not self.installed:
            raise FileNotFoundError
        if args[0] == "serve" and args[1] != "status":
            assert args == ["serve", "--https=443", TARGET] and stderr == subprocess.STDOUT
            child = Child(on_end=self.gone)
            self.serves.append(child)
            self.most = max(self.most, len(self.running))
            if self.starts:
                self.show()
            return child
        assert args in (["status", "--json"], ["serve", "status", "--json"]) and stderr == subprocess.DEVNULL
        self.asks.append(args[0])
        if self.hangs:
            return Child()
        text, code = self.raw.get(args[0], (json.dumps(self.status if args[0] == "status" else self.config), 0))
        return Child(text.encode(), code)

    @property
    def running(self):
        return [child for child in self.serves if child.returncode is None]

    def show(self, session=OURS):
        self.config = {**self.config, "Foreground": {"s1": session}}

    def gone(self):
        if self.leaves and isinstance(self.config, dict):
            self.config = {name: value for name, value in self.config.items() if name != "Foreground"}


@pytest.fixture
def tailscale():
    return Tailscale()


@pytest.fixture(autouse=True)
def awake(no_real_machine, monkeypatch):
    """What Windows is told about sleep, as (thread, flags). And nothing takes long."""
    told, job = [], chat_remote._end_with_this_process

    def job_for(child):
        if not isinstance(child, Child):
            return job(child)       # a real process gets the real job
        child.in_job = True         # Windows has nothing to put in one
    monkeypatch.setattr(chat_remote, "_end_with_this_process", job_for)
    monkeypatch.setattr(chat_remote, "_set_execution_state", lambda flags: told.append((threading.get_ident(), flags)) or True)
    monkeypatch.setattr(chat_remote, "POLL_S", 0.01)
    monkeypatch.setattr(chat_remote, "CHECK_S", 0.02)
    monkeypatch.setattr(chat_remote, "LEAVE_S", 0.1)
    return told


@pytest.fixture
async def make(store, tailscale):
    """`make()` is the switch of a new start of the app. Its waits between tries are in `pauses`, and end only
    when the test calls `next_try()`."""
    made = []

    def new():
        locks = Locks(store, frozenset({HOST}), frozenset({HOME}))
        remote = Remote(ChatSettings(), store, locks, tailscale)
        remote.pauses, go_on = [], asyncio.Event()

        async def pause(seconds):
            remote.pauses.append(seconds)
            waits = [asyncio.create_task(event.wait()) for event in (go_on, remote._try_now)]
            try:
                await asyncio.wait(waits, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for wait in waits:
                    wait.cancel()
            go_on.clear()
            remote._try_now.clear()
        remote._pause, remote.next_try = pause, go_on.set
        made.append(remote)
        return remote
    yield new
    for remote in made:
        await remote.close()
    assert tailscale.running == [] and tailscale.most <= 1


@pytest.fixture
def remote(make):
    return make()


async def shows(remote, state, code=None, **names):
    message = MESSAGES[code].format(**names) if code else None
    try:
        await until(lambda: (remote._state, remote._message) == (state, message))
    except TimeoutError:
        pytest.fail(f"{remote._state}: {remote._message}")
    assert (remote.locks.door is not None) == (state == "on")


# -- on and off ------------------------------------------------------------------------


async def test_on_and_off(remote, tailscale, store):
    off = {"state": "off", "wanted": False, "message": None, "address": None, "key_expires": None, "code": None,
           "starts_with_windows": None}
    assert remote.state() == off
    remote.turn_on()
    assert remote.state() == {**off, "state": "starting", "wanted": True} and remote.locks.door is None
    await shows(remote, "on")
    assert (remote.locks.door.host, remote.locks.door.login) == (DESK, LOGIN)
    assert tailscale.serves[0].in_job
    code = remote.locks.new_code()
    assert remote.state() == {**off, "state": "on", "wanted": True, "address": f"https://{DESK}",
                              "key_expires": "2027-06-01T10:00:00+00:00",
                              "code": {"code": code.code, "expires_at": code.expires_at}}
    assert store.get_setting("remote") == "on"
    remote.turn_off()
    assert remote.state() == off and remote.locks.door is None      # at once
    assert store.get_setting("remote") == "off"
    await until(lambda: not tailscale.running)
    with pytest.raises(Refused, match="remote_off"):
        remote.locks.new_code()


async def test_the_door_opens_only_once_serve_shows_up(remote, tailscale):
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: len(tailscale.asks) > 8)
    assert remote.state()["state"] == "starting" and remote.locks.door is None
    tailscale.show()
    await shows(remote, "on")


async def test_the_wish_outlives_the_app(make, tailscale, store):
    first = make()
    first.start()
    assert first.state()["state"] == "off" and first._keeping is None       # never without Van
    first.turn_on()
    await shows(first, "on")
    await first.close()
    assert tailscale.running == [] and first.locks.door is None and store.get_setting("remote") == "on"
    second = make()
    second.start()
    assert second.state()["state"] == "starting"
    await shows(second, "on")
    second.turn_off()
    third = make()
    third.start()
    assert third._keeping is None


@pytest.mark.parametrize("presses", ["10", "101", "1010", "10101", "11", "110"])
async def test_a_switch_flipped_quickly(remote, tailscale, presses):
    """One Serve at a time, and the last press counts."""
    for pause in (0, 0.005, 0.05):
        for press in presses:
            remote.turn_on() if press == "1" else remote.turn_off()
            if pause:
                await asyncio.sleep(pause)
        if presses[-1] == "1":
            await shows(remote, "on")
            assert len(tailscale.running) == 1
        else:
            await until(lambda: not remote._tasks)
            assert remote.state()["state"] == "off" and remote.locks.door is None and tailscale.running == []
        remote.turn_off()
    assert tailscale.most <= 1


async def test_on_again_waits_for_the_serve_before_to_leave(remote, tailscale, monkeypatch):
    monkeypatch.setattr(chat_remote, "LEAVE_S", 60)
    remote.turn_on()
    await shows(remote, "on")
    tailscale.leaves = False
    remote.turn_off()
    remote.turn_on()
    await asyncio.sleep(0.03)
    assert remote.state()["state"] == "starting" and len(tailscale.serves) == 1
    tailscale.leaves = True
    tailscale.gone()
    await shows(remote, "on")


@pytest.mark.parametrize("closes", [False, True])
@pytest.mark.parametrize("stage", ["asking", "serve"])
async def test_off_or_closing_while_it_starts(remote, tailscale, stage, closes):
    tailscale.hangs, tailscale.starts = stage == "asking", False
    remote.turn_on()
    await until(lambda: tailscale.asks if stage == "asking" else tailscale.serves)
    began = time.monotonic()
    if closes:
        await remote.close()
        remote.turn_on()        # a press that comes too late
        remote.start()
    else:
        remote.turn_off()
        await until(lambda: not remote._tasks)
    tailscale.show()
    await asyncio.sleep(0.05)
    assert remote.locks.door is None and tailscale.running == [] and remote._keeping is None
    assert time.monotonic() - began < chat_remote.ASK_S / 2     # it did not wait for the question


async def test_closing_waits_for_a_serve_that_ends_slowly(remote, tailscale, monkeypatch):
    remote.turn_on()
    await shows(remote, "on")
    stop, begun, go_on = chat_remote._stop_tree, threading.Event(), threading.Event()
    monkeypatch.setattr(chat_remote, "_stop_tree", lambda *a: (begun.set(), go_on.wait(5), stop(*a)))
    tailscale.config = {}       # a problem, whose tidying is under way when the app closes
    await asyncio.to_thread(begun.wait, 5)
    assert remote.locks.door is None and remote.state()["message"] == MESSAGES["ended"]
    closing = asyncio.create_task(remote.close())
    await asyncio.sleep(0.05)
    assert not closing.done()
    go_on.set()
    await closing
    assert tailscale.running == []


async def test_on_again_waits_for_a_failed_serve_that_ends_slowly(remote, tailscale, monkeypatch):
    remote.turn_on()
    await shows(remote, "on")
    stop, begun, go_on = chat_remote._stop_tree, threading.Event(), threading.Event()
    monkeypatch.setattr(chat_remote, "_stop_tree", lambda *a: (begun.set(), go_on.wait(5), stop(*a)))
    tailscale.config = {}
    await asyncio.to_thread(begun.wait, 5)
    for _ in range(2):
        remote.turn_off()
        await asyncio.sleep(0.02)
        remote.turn_on()
        await asyncio.sleep(0.05)
        assert len(tailscale.serves) == 1 and remote.state()["state"] == "starting"
    go_on.set()
    await shows(remote, "on")
    assert tailscale.most == 1


async def test_off_that_cannot_be_saved_closes_and_says_so(remote, tailscale, monkeypatch):
    remote.turn_on()
    await shows(remote, "on")

    def full(*args):
        raise sqlite3.OperationalError("database or disk is full")
    monkeypatch.setattr(remote.store, "set_setting", full)
    with pytest.raises(Refused) as refused:
        remote.turn_off()
    assert (refused.value.code, refused.value.message) == ("not_saved", chat_remote.NOT_SAVED)
    assert remote.state()["state"] == "off" and remote.locks.door is None
    await until(lambda: not tailscale.running)


# -- what can be wrong -----------------------------------------------------------------


def changed(**changes):
    status = copy.deepcopy(STATUS)
    for name, value in changes.items():
        (status["Self"] if name in ("Tags", "DNSName", "UserID", "Expired") else status)[name] = value
    return status


@pytest.mark.parametrize("code, status", [
    ("disconnected", changed(BackendState="Stopped")), ("connecting", changed(BackendState="Starting")),
    ("signed_out", changed(BackendState="NeedsLogin")), ("signed_out", changed(Expired=True)),
    ("not_approved", changed(BackendState="NeedsMachineAuth")), ("not_running", changed(BackendState="NoState")),
    ("other_user", changed(BackendState="InUseOtherUser")),
    ("tagged", changed(Tags=["tag:server"])),
    ("tagged", changed(User={"7": {"LoginName": "tagged-devices"}})),
    ("unreadable", changed(BackendState="Something new")), ("unreadable", {}), ("unreadable", []),
    ("unreadable", None), ("unreadable", changed(Self=None)), ("unreadable", changed(Self="x")),
    ("unreadable", changed(User={})), ("unreadable", changed(UserID=9)), ("unreadable", changed(UserID=None)),
    ("unreadable", changed(User={"7": {"LoginName": ""}})), ("unreadable", changed(User={"7": {"LoginName": 7}})),
    ("unreadable", changed(DNSName="")), ("unreadable", changed(DNSName=None)),
    ("unreadable", changed(DNSName="evil.test/x.ts.net")), ("unreadable", changed(DNSName="desk.example.com"))])
async def test_a_status_that_keeps_the_door_closed(remote, tailscale, code, status):
    tailscale.status = status
    remote.turn_on()
    await shows(remote, "problem", code)
    assert tailscale.serves == []
    tailscale.status = STATUS
    remote.next_try()
    await shows(remote, "on")
    tailscale.status = status       # and while it is on
    await shows(remote, "problem", code)
    await until(lambda: not tailscale.running)


@pytest.mark.parametrize("code, config", [
    ("occupied", OTHER), ("occupied", OURS), ("occupied", {"TCP": {"443": {"TCPForward": "127.0.0.1:1"}}}),
    ("occupied", {"Web": {"old.example.ts.net:443": {}}}), ("occupied", {"Foreground": {"x": OTHER}}),
    ("occupied", {"Foreground": {"x": OURS, "y": OTHER}}),
    ("funnel", {"AllowFunnel": {f"{DESK}:443": True}}), ("funnel", {"AllowFunnel": {f"{DESK.upper()}:8443": True}}),
    ("funnel", {"Foreground": {"x": {**OURS, "AllowFunnel": {f"{DESK}:443": True}}}}),
    ("unreadable", []), ("unreadable", {"Foreground": []}), ("unreadable", {"Foreground": {"x": 1}}),
    ("unreadable", {"TCP": "x"}), ("unreadable", {"AllowFunnel": [1]})])
async def test_serve_settings_that_keep_the_door_closed(remote, tailscale, code, config):
    before = tailscale.config = config
    remote.turn_on()
    await shows(remote, "problem", code)
    assert tailscale.serves == [] and tailscale.config is before
    tailscale.config = {}
    remote.next_try()
    await shows(remote, "on")
    tailscale.config = config if "Foreground" in config else {**config, **tailscale.config} if isinstance(
        config, dict) else config
    if config != {"Foreground": {"x": OURS}}:
        await shows(remote, "problem", code)


@pytest.mark.parametrize("config", [
    {}, None, {"TCP": None, "Web": None, "AllowFunnel": None, "Foreground": None},
    {"TCP": {"8443": {"HTTPS": True}}, "Web": {f"{DESK}:8443": OTHER["Web"][f"{DESK}:443"]}},
    {"AllowFunnel": {f"{DESK}:443": False, "other.example.ts.net:443": True}},
    {"Services": {"svc:x": {"TCP": {"443": {"HTTPS": True}}}}}])
async def test_other_settings_are_let_be(remote, tailscale, config):
    tailscale.config = config
    if config is None:
        tailscale.starts = False
        remote.turn_on()
        await until(lambda: tailscale.serves)
        tailscale.config = {}
        tailscale.show()
    else:
        remote.turn_on()
    await shows(remote, "on")


@pytest.mark.parametrize("change", [
    {"TCP": {"443": {"HTTP": True}}}, {"TCP": {}}, {"Web": {}},
    {"Web": {f"{DESK}:443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:3000"}}}}},
    {"Web": {f"{DESK}:443": {"Handlers": {"/": {"Text": "x"}}}}},
    {"Web": {f"{DESK}:443": {"Handlers": {"/chat": {"Proxy": TARGET}}}}},
    {"Web": {f"{DESK}:443": {"Handlers": {"/": {"Proxy": TARGET}, "/x": {"Path": "C:\\"}}}}},
    {"Web": {"other.example.ts.net:443": OURS["Web"][f"{DESK}:443"]}}])
async def test_a_serve_that_is_not_quite_ours_opens_nothing(remote, tailscale, change):
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: tailscale.serves)
    tailscale.show({**OURS, **change})
    await shows(remote, "problem", "occupied")


async def test_not_installed(remote, tailscale):
    tailscale.installed = False
    remote.turn_on()
    await shows(remote, "problem", "not_installed")


@pytest.mark.parametrize("raw, code", [
    ({"status": ("failed to connect to van@example.com", 1)}, "not_running"), ({"status": ("", 0)}, "unreadable"),
    ({"status": ("{", 0)}, "unreadable"), ({"serve": ("unknown command", 1)}, "no_answer"),
    ({"serve": ("[" * 100_000, 0)}, "unreadable")])
async def test_answers_that_are_not_json(remote, tailscale, raw, code):
    tailscale.raw = raw
    remote.turn_on()
    await shows(remote, "problem", code)


async def test_a_question_that_hangs_has_a_limit(remote, tailscale, monkeypatch):
    remote.turn_on()
    await shows(remote, "on")
    monkeypatch.setattr(chat_remote, "ASK_S", 0.05)
    tailscale.hangs = True
    await shows(remote, "problem", "no_answer")


async def test_an_error_of_our_own_closes_the_door_and_names_no_text(remote, tailscale, monkeypatch, caplog):
    remote.turn_on()
    await shows(remote, "on")

    def broken(*args):
        raise RuntimeError(LOGIN)
    monkeypatch.setattr(chat_remote, "_read_serve", broken)
    await shows(remote, "problem", "failed")
    assert caplog.messages == ["RuntimeError in phone and laptop access"]


async def test_no_message_names_the_account_or_the_pc(remote, tailscale, caplog, capfd):
    caplog.set_level(logging.DEBUG)
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: tailscale.serves)
    tailscale.serves[0].say(f"error: {LOGIN} at {DESK} may not\n")
    tailscale.serves[0].finish(1)
    await shows(remote, "problem", "refused")
    said = str(remote.state()) + caplog.text + "".join(capfd.readouterr())
    assert not any(name in said for name in NAMES)
    found = chat_remote._read_status(STATUS)
    assert not any(name in repr(found) for name in NAMES)


# -- what Tailscale asks of Van ----------------------------------------------------------


async def test_the_address_tailscale_asks_to_open_is_shown_and_waited_for(remote, tailscale, monkeypatch):
    tailscale.starts, tailscale.status = False, changed(CertDomains=None)
    remote.turn_on()
    await shows(remote, "problem", "no_certificates")       # it prints nothing yet
    child = tailscale.serves[0]
    child.say(f"Serve is not enabled for {LOGIN}.\nTo enable, visit:\n\n    {LINK[:30]}")
    await asyncio.sleep(0.03)
    assert remote._message == MESSAGES["no_certificates"]       # not half an address
    child.say(f"{LINK[30:]}\n\n")
    await shows(remote, "problem", "permission", link=LINK)
    monkeypatch.setattr(chat_remote, "START_S", 0)
    await asyncio.sleep(0.15)       # longer than that
    assert tailscale.running == [child] and remote.pauses == []
    tailscale.show()
    await asyncio.sleep(0.05)
    assert remote.locks.door is None        # the certificates are still missing
    tailscale.status = STATUS
    await shows(remote, "on")


async def test_a_serve_that_ends_at_once_without_certificates(remote, tailscale):
    tailscale.starts, tailscale.status = False, changed(CertDomains=[])
    start = remote._run

    def start_and_end(args, stderr):
        child = start(args, stderr)
        if "--https=443" in args:
            child.finish(1)
        return child
    remote._run = start_and_end
    remote.turn_on()
    await until(lambda: remote.pauses)
    await shows(remote, "problem", "no_certificates")


async def test_a_refusal_with_an_address_keeps_it(remote, tailscale):
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: tailscale.serves)
    tailscale.serves[0].say(f"visit {LINK}")
    tailscale.serves[0].finish(1)
    await shows(remote, "problem", "permission", link=LINK)
    await until(lambda: remote.pauses == [10])


@pytest.mark.parametrize("text", ["https://evil.test/x ", "http://login.tailscale.com/x ",
                                  "https://login.tailscale.com.evil.test/x ", "https://login.tailscale.com@evil.test/ "])
async def test_no_other_address_is_passed_on(remote, tailscale, monkeypatch, text):
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: tailscale.serves)
    tailscale.serves[0].say(text)
    tailscale.serves[0].finish(1)
    await shows(remote, "problem", "refused")


@pytest.mark.parametrize("certificates, code", [([DESK], "slow"), (["other.example.ts.net"], "no_certificates")])
async def test_a_serve_that_says_nothing_and_waits(remote, tailscale, monkeypatch, certificates, code):
    monkeypatch.setattr(chat_remote, "START_S", 0.05)
    tailscale.starts, tailscale.status = False, changed(CertDomains=certificates)
    remote.turn_on()
    await until(lambda: remote.pauses)
    await shows(remote, "problem", code)
    assert tailscale.running == []


# -- while it is on ----------------------------------------------------------------------


async def test_serve_that_ends_closes_the_door_at_once_even_during_a_question(remote, tailscale):
    remote.turn_on()
    await shows(remote, "on")
    remote.locks.new_code()
    tailscale.hangs = True
    asked = len(tailscale.asks)
    await until(lambda: len(tailscale.asks) > asked)
    began = time.monotonic()
    tailscale.serves[0].finish(1)
    await shows(remote, "problem", "ended")
    assert time.monotonic() - began < chat_remote.ASK_S / 2 and remote.locks.code is None
    assert remote.state()["address"] is None and remote.state()["wanted"] is True


async def test_it_tries_again_after_10_30_and_then_every_60_seconds(remote, tailscale):
    tailscale.status = changed(BackendState="Stopped")
    remote.turn_on()
    for expected in (10, 30, 60, 60):
        await until(lambda: remote.pauses and remote.pauses[-1] == expected)
        asked = len(tailscale.asks)
        remote.next_try()
        await until(lambda: len(tailscale.asks) > asked)
        assert remote.state()["state"] == "problem"     # not back and forth with each try
    tailscale.status = STATUS
    remote.next_try()
    await shows(remote, "on")


async def test_a_serve_that_ran_for_a_while_starts_the_waits_over(remote, tailscale, monkeypatch):
    later = 0
    monkeypatch.setattr(chat_remote, "time", SimpleNamespace(monotonic=lambda: time.monotonic() + later))
    tailscale.status = changed(BackendState="Stopped")
    remote.turn_on()
    await until(lambda: remote.pauses == [10])
    tailscale.status = STATUS
    remote.next_try()
    await shows(remote, "on")
    tailscale.serves[-1].finish(1)
    await until(lambda: remote.pauses == [10, 30])      # it ended right away
    remote.next_try()
    await shows(remote, "on")
    later = chat_remote.CHECK_S + chat_remote.START_S
    tailscale.serves[-1].finish(1)
    await until(lambda: remote.pauses == [10, 30, 10])


async def test_the_wait_ends_by_itself_and_with_a_press(store, tailscale):
    remote = Remote(ChatSettings(), store, Locks(store, frozenset({HOST}), frozenset({HOME})), tailscale)
    await asyncio.wait_for(remote._pause(0.01), 1)
    remote._try_now.set()
    await asyncio.wait_for(remote._pause(60), 1)
    assert not remote._try_now.is_set()


async def test_on_again_during_a_problem_tries_now(remote, tailscale):
    tailscale.installed = False
    remote.turn_on()
    await shows(remote, "problem", "not_installed")
    await until(lambda: remote.pauses)
    tailscale.installed = True
    remote.turn_on()
    assert remote.state()["state"] == "starting" and remote.state()["message"] is None
    await shows(remote, "on")


async def test_another_account_needs_a_yes_from_van(make, tailscale):
    remote = make()
    remote.turn_on()
    await shows(remote, "on")
    tailscale.status = changed(UserID=8)
    await shows(remote, "problem", "other_account")
    await until(lambda: remote.pauses)
    remote.next_try()
    await until(lambda: len(remote.pauses) == 2)
    assert remote.locks.door is None
    await remote.close()
    after = make()          # a new start is no yes
    after.start()
    await shows(after, "problem", "other_account")
    after.turn_off()
    after.turn_on()
    await shows(after, "on")
    assert after.locks.door.login == "friend@example.com"


async def test_on_while_on_is_no_yes_to_another_account(remote, tailscale):
    remote.turn_on()
    await shows(remote, "on")
    remote.turn_on()
    tailscale.status = changed(UserID=8)
    await shows(remote, "problem", "other_account")


async def test_another_name_closes_the_door_and_opens_it_again(remote, tailscale):
    remote.turn_on()
    await shows(remote, "on")
    new = "pc.example.ts.net"
    tailscale.starts = False
    tailscale.status = changed(DNSName=f"{new}.", CertDomains=[new])
    await shows(remote, "problem", "renamed")
    await until(lambda: remote.pauses)
    remote.next_try()
    await until(lambda: len(tailscale.serves) == 2)
    tailscale.show({**OURS, "Web": {f"{new}:443": OURS["Web"][f"{DESK}:443"]}})
    await until(lambda: remote._state == "on")
    assert remote.state()["address"] == f"https://{new}"
    assert remote.state()["message"] == chat_remote.RENAMED         # it stays, or Van would miss it
    tailscale.serves[-1].finish(1)
    await shows(remote, "problem", "ended")
    await until(lambda: len(remote.pauses) == 2)
    remote.next_try()
    await until(lambda: len(tailscale.serves) == 3)
    tailscale.show({**OURS, "Web": {f"{new}:443": OURS["Web"][f"{DESK}:443"]}})
    await until(lambda: remote._state == "on")
    assert remote.state()["message"] == chat_remote.RENAMED
    remote.turn_off()
    remote.turn_on()
    await until(lambda: len(tailscale.serves) == 4)
    tailscale.show({**OURS, "Web": {f"{new}:443": OURS["Web"][f"{DESK}:443"]}})
    await shows(remote, "on")


@pytest.mark.parametrize("given, expected", [
    ("2027-06-01T10:00:00Z", "2027-06-01T10:00:00+00:00"), ("0001-01-01T00:00:00Z", None), (None, None), (5, None),
    ("soon", None), ("2027-06-01T10:00:00", None)])
def test_when_the_key_expires(given, expected):
    status = changed()
    status["Self"]["KeyExpiry"] = given
    assert chat_remote._read_status(status).key_expires == expected


# -- a real process ----------------------------------------------------------------------


@pytest.fixture
async def real(store, tmp_path, monkeypatch):
    """The switch with real processes: `children` are all it started, `serves()` those that run Serve."""
    monkeypatch.setenv("SOME_API_KEY", "secret")
    monkeypatch.setattr(chat_remote, "POLL_S", 0.05)
    monkeypatch.setattr(chat_remote, "RETRY_S", (0.05,))
    (tmp_path / "status.json").write_text(json.dumps(STATUS), encoding="utf-8")
    children = []

    def start(args, stderr):
        children.append(chat_remote._launch([*FAKE, str(tmp_path), *args], stderr))
        return children[-1]
    remote = Remote(ChatSettings(), store, Locks(store, frozenset({HOST}), frozenset({HOME})), start)
    try:
        yield SimpleNamespace(remote=remote, start=start, folder=tmp_path,
                              serves=lambda: [child for child in children if "--https=443" in child.args])
        await remote.close()
        assert all(child.poll() is not None for child in children)
    finally:
        for child in children:
            if child.poll() is None:
                child.kill()


async def test_a_real_child_that_prints_more_than_a_pipe_holds(real):
    (real.folder / "flood").touch()
    real.remote.turn_on()
    await until(lambda: real.remote.locks.door)
    serve, = real.serves()
    assert "SOME_API_KEY" not in psutil.Process(serve.pid).environ()


async def test_a_real_serve_that_is_killed_leaves_nothing_and_starts_again(real):
    real.remote.turn_on()
    await until(lambda: real.remote.locks.door)
    first, = real.serves()
    first.kill()
    await until(lambda: real.remote.locks.door is None)
    await until(lambda: real.remote.locks.door)
    assert len(real.serves()) == 2 and first.poll() is not None


async def test_a_real_serve_of_somebody_else(real):
    other = real.start(["serve", "--https=443", "http://127.0.0.1:3000"], subprocess.STDOUT)
    await until((real.folder / "session.json").exists)
    real.remote.turn_on()
    await shows(real.remote, "problem", "occupied")
    assert real.serves() == [other]
    second = real.start(["serve", "--https=443", TARGET], subprocess.STDOUT)
    assert b"listener already exists for port 443" in await chat_remote._output(second, 5) and second.returncode == 1
    other.kill()
    await shows(real.remote, "on")


async def test_a_real_question_that_hangs_is_ended():
    child = chat_remote._launch([sys._base_executable, "-c", "import time; time.sleep(60)"], subprocess.DEVNULL)
    with pytest.raises(subprocess.TimeoutExpired):
        await chat_remote._output(child, 0.1)
    assert child.poll() is not None
    child = chat_remote._launch([sys._base_executable, "-c", "import time; time.sleep(60)"], subprocess.DEVNULL)
    asking = asyncio.create_task(chat_remote._output(child, 60))
    await asyncio.sleep(0.05)
    asking.cancel()
    await asyncio.wait({asking})
    await until(lambda: child.poll() is not None)


async def test_a_serve_that_gets_no_job_does_not_run_on(remote, tailscale, monkeypatch):
    def no_job(child):
        raise OSError("no job")
    monkeypatch.setattr(chat_remote, "_end_with_this_process", no_job)
    remote.turn_on()
    await shows(remote, "problem", "refused")
    assert tailscale.running == []


def test_where_the_program_is_looked_for(monkeypatch, tmp_path):
    """Never in the current folder, where Windows and shutil.which look first."""
    started = []
    monkeypatch.setattr(chat_remote, "_launch", lambda command, stderr: started.append(command[0]))
    installed, here, there = tmp_path / "installed.exe", tmp_path / "here", tmp_path / "there"
    monkeypatch.setattr(chat_remote, "INSTALLED", installed)
    name = "tailscale.exe" if sys.platform == "win32" else "tailscale"
    for folder in (here, there):
        folder.mkdir()
    (here / name).touch(0o755)
    monkeypatch.chdir(here)
    monkeypatch.setenv("PATH", os.pathsep.join(["", ".", str(here), str(there)]))
    with pytest.raises(FileNotFoundError):
        chat_remote._tailscale(["status"], 0)
    (there / name).touch(0o755)
    chat_remote._tailscale(["status"], 0)
    installed.touch()
    chat_remote._tailscale(["status"], 0)
    assert started == [str(there / name), str(installed)]


def test_the_commands_in_messages_say_where_and_stand_alone():
    for code in ("occupied", "funnel"):
        assert re.search(r"run this in PowerShell: tailscale (serve|funnel) status$", MESSAGES[code])


# -- staying awake -------------------------------------------------------------------------


async def test_the_pc_stays_awake_only_while_on_and_from_one_thread(remote, tailscale, awake):
    tailscale.starts = False
    remote.turn_on()
    await until(lambda: tailscale.serves)
    assert awake == []
    tailscale.show()
    await shows(remote, "on")
    await until(lambda: awake)
    (thread, flags), = awake
    assert flags == 0x80000001 and thread != threading.get_ident()     # continuous, and no word of the screen
    assert thread in [t.ident for t in threading.enumerate()]      # Windows forgets the wish with its thread
    tailscale.serves[0].finish(1)
    await until(lambda: len(awake) == 2)
    assert awake[1] == (thread, 0x80000000)
    remote.next_try()
    await until(lambda: len(tailscale.serves) == 2)
    tailscale.show()
    await until(lambda: len(awake) == 3)
    remote.turn_off()
    await until(lambda: len(awake) == 4)
    assert awake[3] == (awake[2][0], 0x80000000)


@pytest.mark.parametrize("taken", [True, False])
async def test_a_wish_that_windows_refuses_is_logged_once(monkeypatch, caplog, taken):
    monkeypatch.setattr(chat_remote, "_set_execution_state", lambda flags: taken)
    done = threading.Event()
    done.set()
    chat_remote._stay_awake(done)
    assert caplog.messages == [] if taken else len(caplog.messages) == 1 and "sleep" in caplog.messages[0]


# -- starting with Windows -------------------------------------------------------------------


@pytest.fixture
def windows(tmp_path, monkeypatch):
    """A Startup folder, and a stand-in for the script that makes the shortcut in it."""
    link = tmp_path / "Startup" / "Local chat.lnk"
    link.parent.mkdir()
    monkeypatch.setattr(chat_remote, "_startup_folder", lambda: link.parent)
    monkeypatch.setattr(chat_remote, "_make_shortcut", lambda: link.write_bytes(b"x") and Child(b""))
    return link


async def test_the_shortcut_is_made_and_removed(remote, windows, monkeypatch):
    assert remote.state()["starts_with_windows"] is False
    for on in (True, True, False, False):
        await remote.start_with_windows(on)
        assert windows.exists() is on and remote.state()["starts_with_windows"] is on
    for script in (Child(b"C:\\Users\\van", 1), Child()):
        monkeypatch.setattr(chat_remote, "SHORTCUT_S", 0.05)
        monkeypatch.setattr(chat_remote, "_make_shortcut", lambda: script)
        with pytest.raises(Refused) as refused:
            await remote.start_with_windows(True)
        assert (refused.value.code, refused.value.message) == ("no_shortcut", chat_remote.NO_SHORTCUT)
    assert script.returncode is not None


async def test_elsewhere_it_cannot_be_set(remote):
    with pytest.raises(Refused, match="not_windows"):
        await remote.start_with_windows(True)


def test_the_script_makes_the_startup_shortcut_that_opens_no_browser(monkeypatch):
    text = chat_remote.SCRIPT.read_text(encoding="ascii")
    assert "param([switch]$Startup)" in text and 'GetFolderPath("Startup")' in text
    assert '$link.Arguments += " --no-page"' in text
    assert "if ($Startup -or (Test-Path -LiteralPath (Join-Path $startupFolder $name)))" in text    # one that is there
    started = []
    monkeypatch.setattr(chat_remote.subprocess, "Popen", lambda command, **how: started.append((command, how["env"])))
    monkeypatch.setenv("PSModulePath", "PowerShell 7's")        # its modules break Windows' own PowerShell
    chat_remote._make_shortcut()
    (command, env), = started
    assert command[-3:] == ["-File", str(REPO_ROOT / "scripts" / "make_shortcut.ps1"), "-Startup"]
    assert command[0].endswith("powershell.exe") and "System32" in command[0]
    assert "PATH" in map(str.upper, env) and "PSMODULEPATH" not in map(str.upper, env)


@pytest.mark.parametrize("more, expected", [((), False), (("--no-page",), True)])
def test_the_command_takes_no_page(monkeypatch, more, expected):
    seen = []
    monkeypatch.setattr(cli, "load_settings", lambda path: None)
    monkeypatch.setattr(cli, "cmd_app", lambda settings, args: seen.append(args.no_page) or 0)
    assert cli.main(["app", "--from-shortcut", *more]) == 0 and seen == [expected]


def no_page(settings):
    return run.cmd_app(settings, SimpleNamespace(from_shortcut=True, no_page=True))


async def test_no_page_never_opens_a_browser(tmp_path, catalog, page, monkeypatch, capsys):
    from test_chat_api import LoadedServer
    boxes = []

    class Server(LoadedServer):
        def __init__(self, models, chat):
            super().__init__()

        async def start(self):
            pass
        stop = start
    monkeypatch.setattr(run, "ModelServer", Server)
    monkeypatch.setattr(run, "PAGE_DIR", page)
    monkeypatch.setattr(run, "message_box", lambda *a, **k: boxes.append(a))
    monkeypatch.setattr(run.webbrowser, "open", lambda url: pytest.fail("opened"))
    settings = SimpleNamespace(chat=ChatSettings(port=free_port(), data_dir=tmp_path / "data"))
    with run._listen(settings.chat.port) as sock:
        app = asyncio.create_task(run._run(settings.chat, catalog, sock, no_adder, open_page=False))
        said = ""
        async with asyncio.timeout(20):
            while "Chat is running." not in said:
                await asyncio.sleep(0.01)
                said += capsys.readouterr().out
        assert await asyncio.to_thread(no_page, settings) == 0      # the app runs already
        signal.raise_signal(signal.SIGINT)
        await asyncio.wait_for(app, 20)
    assert boxes == [] and "Opening" not in capsys.readouterr().out


def test_no_page_leaves_an_app_that_is_still_starting_alone(tmp_path, page, monkeypatch):
    boxes = []

    def starting(path):
        raise run._StillStarting
    monkeypatch.setattr(run, "PAGE_DIR", page)
    monkeypatch.setattr(run, "_link_from_running_app", starting)
    monkeypatch.setattr(run, "message_box", lambda *a, **k: boxes.append(a))
    settings = SimpleNamespace(chat=ChatSettings(data_dir=tmp_path))
    assert no_page(settings) == 0 and boxes == []

    def broken(path):
        raise ServerError("not_installed")
    monkeypatch.setattr(run, "_link_from_running_app", broken)
    assert no_page(settings) == 1 and len(boxes) == 1       # what goes wrong is still said


# -- the routes, and the whole app ---------------------------------------------------------------


@pytest.fixture
def switch(chat, tailscale, monkeypatch):
    """The app's own switch, with the stand-in for Tailscale."""
    monkeypatch.setattr(chat.remote, "_run", tailscale)
    return chat.remote


async def test_the_routes(chat, switch, browser, windows):
    assert (await browser.get("/api/remote")).json() == {
        "state": "off", "wanted": False, "message": None, "address": None, "key_expires": None, "code": None,
        "starts_with_windows": False}
    refused = await browser.change("POST", "/api/remote/code")
    assert problem(refused) == (409, "remote_off")
    assert (await browser.change("POST", "/api/remote/on")).status_code == 202
    await shows(switch, "on")
    made = await browser.change("POST", "/api/remote/code")
    assert made.status_code == 201 and set(made.json()) == {"code", "expires_at"}
    state = (await browser.get("/api/remote")).json()
    assert state["code"] == made.json() and state["address"] == f"https://{DESK}"
    assert (await browser.change("POST", "/api/remote/startup", {"on": True})).status_code == 204
    assert (await browser.get("/api/remote")).json()["starts_with_windows"] is True
    for body in ({}, {"on": "yes"}, {"on": 1}):
        assert problem(await browser.change("POST", "/api/remote/startup", body)) == (422, "bad_request")
    assert (await browser.change("POST", "/api/remote/off")).status_code == 202
    assert (await browser.get("/api/remote")).json()["state"] == "off" and chat.locks.door is None


async def test_off_works_when_nothing_can_be_written(chat, switch, browser):
    """Such as on a full disk. The device was last seen long ago, so the lock wants to write too."""
    await browser.change("POST", "/api/remote/on")
    await shows(switch, "on")
    chat.store._db.execute("UPDATE devices SET last_seen = '2026-01-01'")
    chat.store._db.execute("PRAGMA query_only = ON")
    assert problem(await browser.change("POST", "/api/remote/off")) == (409, "not_saved")
    assert chat.locks.door is None and (await browser.get("/api/remote")).json()["state"] == "off"


async def test_the_app_turns_it_on_at_its_start_and_ends_serve_before_the_web_server(
        started, tmp_path, tailscale, monkeypatch, capfd):
    from assistant.chat.store import Store
    (tmp_path / "data").mkdir()
    before = Store(tmp_path / "data" / "chat.db")
    before.set_setting("remote", "on")
    before.close()
    made, answered = [], []

    class Switch(Remote):
        def __init__(self, chat, store, locks):
            super().__init__(chat, store, locks, self.run)
            self.target, self.locks = self._target, locks
            made.append(self)

        def run(self, args, stderr):
            return tailscale([TARGET if arg == self.target else arg for arg in args], stderr)

        async def close(self):
            await super().close()
            async with httpx.AsyncClient(trust_env=False) as client:
                answered.append((await client.get(self.target)).status_code)
            answered.append(list(tailscale.running))
    monkeypatch.setattr(chat_remote, "Remote", Switch)
    tailscale.hangs = True          # the start waits for nothing
    async with started() as app:
        await sign_in(app.client, app.link)
        assert (await app.client.get("/api/remote")).json()["state"] == "starting"
        tailscale.show(json.loads(json.dumps(OURS).replace(TARGET, made[0].target)))
        app.stop()
        await asyncio.wait_for(app.task, 10)
    assert answered == [401, []] and made[0].locks.door is None
    out, err = capfd.readouterr()
    assert err == "" and DESK not in out
