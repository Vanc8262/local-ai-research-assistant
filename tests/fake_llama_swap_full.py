"""fake_llama_swap.py with models that act more like llama-server, for scripts/chat_server_check.py.

Each model's process gets the arguments from the config and listens on its own port behind the key. It
answers /props, /slots (the last temperature sent) and /tokenize. On top of the plain stand-in:
  enable_thinking    a reply has reasoning first
  a very long prompt takes FAKE_READ_S seconds (8) to read, without blocking the next request
  ttl                an unused model is unloaded
  CORS               the config's origins get the header; /v1/models and /upstream/<model>/props answer

Switches that open a door, so a test can see the script report it:
  FAKE_OPEN=1            nothing asks for the key
  FAKE_RELAYS_ORIGIN=1   replies from a model allow any origin, as llama-server does by itself
  FAKE_LOG_PROMPTS=1     prompts are written to the log
"""
from __future__ import annotations

import json
import os
import re
import shlex
import socket
import sys
import threading
import time
import urllib.request
from contextlib import suppress
from pathlib import Path

import fake_llama_swap as fake

LONG = 20_000           # characters
READ_S = float(os.environ.get("FAKE_READ_S", "8"))
OPEN = os.environ.get("FAKE_OPEN") == "1"
RELAYS_ORIGIN = os.environ.get("FAKE_RELAYS_ORIGIN") == "1"
LOG_PROMPTS = os.environ.get("FAKE_LOG_PROMPTS") == "1"


class Models(fake.Models):
    def __init__(self, ids: list[str]) -> None:
        super().__init__(ids)
        config = Path(sys.argv[sys.argv.index("-config") + 1]).read_text(encoding="utf-8")
        self.first_port = int(re.search(r"^startPort: (\d+)", config, re.MULTILINE)[1])
        self.commands = re.findall(r"cmd: \|\n +(.+)", config)
        self.ttl = int(re.search(r"ttl: (\d+)", config)[1])
        self.used = time.monotonic()
        threading.Thread(target=self._unload_unused, daemon=True).start()

    def port(self, model: str) -> int:
        return self.first_port + self.ids.index(model)

    def load(self, model: str) -> bool:
        self.used = time.monotonic()
        command = self.commands[self.ids.index(model)].replace("${PORT}", str(self.port(model)))
        fake.MODEL_PROCESS = [sys.executable, __file__, "model", *shlex.split(command)[1:]]
        loaded = super().load(model)
        while loaded:
            with suppress(OSError):
                socket.create_connection(("127.0.0.1", self.port(model)), timeout=1).close()
                break
            time.sleep(0.02)
        return loaded

    def _unload_unused(self) -> None:
        while True:
            time.sleep(0.1)
            if self.state == "ready" and time.monotonic() - self.used > self.ttl:
                self.unload()


def ask_model(port: int, path: str, body: bytes | None = None) -> tuple[bytes, str | None]:
    """The reply of a model's process and the origin it allowed, as llama-swap would fetch it."""
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", body,
                                     {"Authorization": f"Bearer {fake.KEY}", "Origin": "relayed"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request) as response:
        return response.read(), response.headers.get("Access-Control-Allow-Origin")


class Handler(fake.Handler):
    """The server in front. Like llama-swap, it gives the header to the config's origins only."""
    allowed: str = ""

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.end_headers()

    def end_headers(self) -> None:
        origin = self.headers.get("Origin")
        relayed = RELAYS_ORIGIN and self.command != "OPTIONS" and \
            (self.path == "/v1/chat/completions" or self.path.endswith("/props"))
        if origin and (relayed or f'"{origin}"' in self.allowed):
            self.send_header("Access-Control-Allow-Origin", origin)
        super().end_headers()

    def _route(self) -> None:
        if OPEN:
            del self.headers["Authorization"]
            self.headers["Authorization"] = f"Bearer {fake.KEY}"
        props = re.fullmatch(r"/upstream/([^/]+)/props", self.path)
        if self.headers.get("Authorization") == f"Bearer {fake.KEY}":
            if self.path == "/v1/models":
                return self._json(200, {"data": [{"id": model} for model in self.models.ids]})
            if self.path == "/logs/stream/upstream":
                return self._answer(200, f"the model's own output, {fake.KEY}\n".encode(), "text/plain")
            if props:
                self.models.load(props[1])
                data = ask_model(self.models.port(props[1]), "/props")[0]
                return self._answer(200, data, "application/json")
        super()._route()

    def _chat(self, body: dict) -> None:
        message = body["messages"][-1]
        if len(message["content"]) > LONG:
            time.sleep(READ_S)
        if LOG_PROMPTS:
            print(message["content"], flush=True)
        if body.get("chat_template_kwargs", {}).get("enable_thinking"):
            message["content"] = "think " + message["content"]
        self.models.load(body["model"])
        ask_model(self.models.port(body["model"]), "/fake/temperature",
                  json.dumps(body.get("temperature")).encode())
        super()._chat(body)


class Model(fake.Handler):
    """The model's own process."""
    temperature: float | None = None

    def end_headers(self) -> None:
        if origin := self.headers.get("Origin"):       # llama-server allows every origin by itself
            self.send_header("Access-Control-Allow-Origin", origin)
        super().end_headers()

    def _route(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not OPEN and self.headers.get("Authorization") != f"Bearer {fake.KEY}":
            return self._json(401, {"error": "unauthorized"})
        if self.path == "/fake/temperature":
            Model.temperature = json.loads(body)
        self._json(200, {"/slots": [{"id": 0, "params": {"temperature": Model.temperature}}],
                         "/tokenize": {"tokens": body.decode().split()}}.get(self.path, {}))


def main() -> None:
    if sys.argv[1] == "model":
        threading.Timer(120, os._exit, (0,)).start()        # leaves nothing for long
        port = int(sys.argv[sys.argv.index("--port") + 1])
        fake.Server(("127.0.0.1", port), Model).serve_forever()
    Handler.allowed = Path(sys.argv[sys.argv.index("-config") + 1]).read_text(encoding="utf-8")
    fake.Models, fake.Handler = Models, Handler
    fake.main()


if __name__ == "__main__":
    main()
