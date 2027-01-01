"""A stand-in for llama-swap: `python fake_llama_swap.py -config <file> -listen 127.0.0.1:<port>`.

It answers like llama-swap v272 on the paths the chat app uses, with no model behind it. Everything but
/health needs LLAMA_API_KEY as bearer. Each loaded model holds a real child process, as llama-server
would be, so a test can see whether stopping the server leaves one behind.

The first word of the last user message steers the reply:
  slow   sends one word every 0.2 s
  think  sends reasoning first
  silent sends reasoning and no answer
  cut    ends as if the reply limit was reached
  die    drops the connection after two words
  hang   never sends anything
  backwards  sends the message's letters from the last to the first, so that the answer holds words nobody wrote
Any other message is echoed after the model's id. POST /fake/last returns the last chat request's body.

A request with a schema gets the next of the answers that POST /fake/answers was given as a list, in one
piece. "die" and "hang" among them do the same as above, and without an answer left the reply is empty.

Environment: FAKE_LOAD_S, seconds a load takes (0.05). FAKE_LOAD_FAILS=1, every load answers 502.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

KEY = os.environ.get("LLAMA_API_KEY", "")
LOAD_S = float(os.environ.get("FAKE_LOAD_S", "0.05"))
LOAD_FAILS = os.environ.get("FAKE_LOAD_FAILS") == "1"
SLOW_S = 0.2
# In a venv on Windows, sys.executable only starts the real Python as a second process. This is the real one.
PYTHON = sys._base_executable
# Ends by itself after a minute, so a test that kills this server outright leaves nothing for long.
MODEL_PROCESS = [PYTHON, "-S", "-c", "import time; time.sleep(60)"]


class Models:
    """At most one loaded model, as in the chat config's swap group."""

    def __init__(self, ids: list[str]) -> None:
        self.ids = ids
        self.loading = threading.Lock()
        self.unloading = threading.Event()
        self.model = ""
        self.state = ""
        self.process: subprocess.Popen | None = None

    def load(self, model: str) -> bool:
        with self.loading:
            if self.model == model:
                return True
            self._drop()
            if LOAD_FAILS:
                return False
            self.model, self.state = model, "starting"
            self.process = subprocess.Popen(MODEL_PROCESS)
            if self.unloading.wait(LOAD_S):
                self._drop()
                return False
            self.state = "ready"
            return True

    def unload(self) -> None:
        """Also ends a load under way, which otherwise goes on when the client that asked for it leaves."""
        self.unloading.set()
        with self.loading:
            self._drop()
            self.unloading.clear()

    def _drop(self) -> None:
        self.model = self.state = ""
        if self.process:
            self.process.kill()
            self.process.wait()
            self.process = None

    def running(self) -> list[dict]:
        return [{"model": self.model, "state": self.state, "cmd": "fake", "ttl": 900}] if self.model else []


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    models: Models
    last: dict = {}
    answers: list[str] = []

    def do_GET(self) -> None:
        self._route()

    def do_POST(self) -> None:
        self._route()

    def _route(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/health":
            return self._answer(200, b"OK", "text/plain")
        if self.headers.get("Authorization") != f"Bearer {KEY}":
            return self._json(401, {"error": "unauthorized"})
        upstream = re.fullmatch(r"/upstream/([^/]+)/health", self.path)
        if self.command == "GET" and self.path == "/running":
            return self._json(200, {"running": self.models.running()})
        if self.command == "GET" and upstream:
            return self._load(upstream[1])
        if self.command == "POST" and self.path == "/api/models/unload":
            self.models.unload()
            return self._json(200, {"msg": "ok"})
        if self.command == "POST" and self.path == "/v1/chat/completions":
            return self._chat(json.loads(body))
        if self.command == "POST" and self.path == "/fake/last":
            return self._json(200, Handler.last)
        if self.command == "POST" and self.path == "/fake/answers":
            Handler.answers = json.loads(body)
            return self._json(200, {})
        self._json(404, {"error": "not found"})

    def _load(self, model: str) -> None:
        if model not in self.models.ids:
            return self._json(404, {"error": "model not found"})
        if not self.models.load(model):
            return self._json(502, {"error": "upstream command exited prematurely"})
        self._json(200, {"status": "ok"})

    def _chat(self, body: dict) -> None:
        Handler.last = body
        model = body["model"]
        if model not in self.models.ids:
            return self._json(404, {"error": "model not found"})
        if not self.models.load(model):
            return self._json(502, {"error": "upstream command exited prematurely"})
        text = next((m["content"] for m in reversed(body["messages"]) if m["role"] == "user"), "")
        by_schema = "response_format" in body
        if by_schema:
            text = Handler.answers.pop(0) if Handler.answers else ""
        how = (text.split() or [""])[0].lower()
        if how == "hang":
            while True:                     # until this server is stopped
                time.sleep(1)

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        self._event(delta={"role": "assistant", "content": None})
        if how in ("think", "silent"):
            for word in ("Let ", "me ", "think."):
                self._event(delta={"reasoning_content": word})
        if how == "backwards":
            text = text[::-1]
        words = [] if how == "silent" else [text] if by_schema else re.findall(r"\S+\s*", f"{model}: {text}")
        for count, word in enumerate(words):
            if how == "die" and count == (0 if by_schema else 2):
                self.close_connection = True        # no last chunk: the client sees a broken reply
                return
            self._event(delta={"content": word})
            if how == "slow":
                time.sleep(SLOW_S)
        self._event(delta={}, finish="length" if how == "cut" else "stop")
        self._data({"choices": [], "usage": {"prompt_tokens": 12, "completion_tokens": len(words)},
                    "timings": {"prompt_n": 12, "prompt_ms": 10.0, "predicted_n": len(words),
                                "predicted_ms": 20.0}})
        self._chunk(b"data: [DONE]\n\n")
        self._chunk(b"")

    def _event(self, delta: dict, finish: str | None = None) -> None:
        self._data({"choices": [{"index": 0, "delta": delta, "finish_reason": finish}]})

    def _data(self, value: dict) -> None:
        self._chunk(f"data: {json.dumps(value)}\n\n".encode())

    def _chunk(self, data: bytes) -> None:
        self.wfile.write(b"%x\r\n%s\r\n" % (len(data), data))
        self.wfile.flush()

    def _json(self, status: int, value: dict) -> None:
        self._answer(status, json.dumps(value).encode(), "application/json")

    def _answer(self, status: int, data: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address) -> None:
        """A client that leaves mid-reply is normal here; anything else is worth a traceback."""
        if not isinstance(sys.exception(), ConnectionError):
            super().handle_error(request, client_address)


def main() -> None:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("-config", required=True)
    parser.add_argument("-listen", required=True)
    args = parser.parse_args()
    config = Path(args.config).read_text(encoding="utf-8")
    unset = [name for name in re.findall(r"\$\{env\.(\w+)\}", config) if not os.environ.get(name)]
    if unset or not KEY:
        sys.exit(f"environment variable not set: {', '.join(unset) or 'LLAMA_API_KEY'}")
    Handler.models = Models(re.findall(r'^  "([^"]+)":\n    ttl:', config, re.MULTILINE))
    host, port = args.listen.rsplit(":", 1)
    Server((host, int(port)), Handler).serve_forever()


if __name__ == "__main__":
    main()
