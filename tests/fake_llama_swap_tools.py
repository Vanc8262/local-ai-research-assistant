"""fake_llama_swap.py with replies from a script, for scripts/project_trial.py.

FAKE_SCRIPT names a JSON list, and each chat request takes the next reply in it. After the last one comes DEFAULT.
  {"text": "..."}                     an answer
  {"calls": [["name", "arguments"]]}  tool calls, with the arguments as the raw text a model would write
  {"text": "...", "calls": [], "wait": 0.5}   both, and that many seconds between the text and what follows
  {"error": "..."}                    an error in the stream
  {"status": 500, "error": "..."}     an error instead of a stream
  {"hang": true}                      nothing, until this server is stopped
  {"exit": true}                      this server ends
FAKE_ASKED names a file that gets each request's body as a line.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import fake_llama_swap as fake

DEFAULT = {"text": "It is so [1]."}
SCRIPT = json.loads(Path(os.environ["FAKE_SCRIPT"]).read_text(encoding="utf-8"))


class Handler(fake.Handler):
    def _chat(self, body: dict) -> None:
        with open(os.environ["FAKE_ASKED"], "a", encoding="utf-8") as asked:
            asked.write(json.dumps(body) + "\n")
        reply = SCRIPT.pop(0) if SCRIPT else DEFAULT
        self.models.load(body["model"])
        if reply.get("exit"):
            self.models.unload()
            os._exit(1)
        while reply.get("hang"):
            time.sleep(1)
        if "status" in reply:
            return self._json(reply["status"], {"error": {"message": reply["error"]}})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        if "error" in reply:
            self._data({"error": {"message": reply["error"]}})
        else:
            for word in reply.get("text", "").split(" "):
                self._event(delta={"content": word + " "})
            time.sleep(reply.get("wait", 0))
            for index, (name, arguments) in enumerate(reply.get("calls", [])):
                half = len(arguments) // 2
                self._event(delta={"tool_calls": [{"index": index, "id": f"id{index}", "type": "function",
                                                   "function": {"name": name, "arguments": arguments[:half]}}]})
                self._event(delta={"tool_calls": [{"index": index, "function": {"arguments": arguments[half:]}}]})
            self._event(delta={}, finish="tool_calls" if "calls" in reply else "stop")
            size = sum(len(message["content"]) for message in body["messages"]) // 4
            self._data({"choices": [], "usage": {"prompt_tokens": size, "completion_tokens": 7}})
            self._chunk(b"data: [DONE]\n\n")
        self._chunk(b"")


if __name__ == "__main__":
    fake.Handler = Handler
    fake.main()
