"""fake_llama_swap.py with models that act more like llama-server, for scripts/chat_server_check.py.

Each model's process gets the arguments from the config and listens on its own port behind the key. It
answers /props, /slots (the last temperature sent) and /tokenize. On top of the plain stand-in:
  enable_thinking    a reply has reasoning first
  a very long prompt takes a minute to read, without blocking the next request
  ttl                an unused model is unloaded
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
READ_S = 60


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


class Handler(fake.Handler):
    def _chat(self, body: dict) -> None:
        message = body["messages"][-1]
        if len(message["content"]) > LONG:
            time.sleep(READ_S)
        if body.get("chat_template_kwargs", {}).get("enable_thinking"):
            message["content"] = "think " + message["content"]
        self.models.load(body["model"])
        url = f"http://127.0.0.1:{self.models.port(body['model'])}/fake/temperature"
        request = urllib.request.Request(url, json.dumps(body.get("temperature")).encode(),
                                         {"Authorization": f"Bearer {fake.KEY}"})
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request).close()
        super()._chat(body)


class Model(fake.Handler):
    """The model's own process."""
    temperature: float | None = None

    def _route(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.headers.get("Authorization") != f"Bearer {fake.KEY}":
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
    fake.Models, fake.Handler = Models, Handler
    fake.main()


if __name__ == "__main__":
    main()
