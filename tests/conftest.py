import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))          # for fake_model
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # for bench

import pytest


@pytest.fixture(autouse=True)
def no_search_pacing(monkeypatch):
    """The search router spaces requests to each public API; tests talk to mock transports."""
    from assistant import sources
    for name, gate in sources.GATES.items():
        monkeypatch.setattr(gate, "gap_s", 0.0)


@pytest.fixture(autouse=True)
def no_server_probe(monkeypatch):
    """The manifest asks llama-swap for its build; tests must never reach a real server."""
    from assistant import manifest
    monkeypatch.setattr(manifest, "_fetch_props", lambda url: {})


@pytest.fixture(autouse=True)
def no_real_gguf_hashing(monkeypatch):
    """The user's shell names multi-GB GGUF files; a test that needs one sets it itself."""
    from assistant import manifest
    for name in manifest.GGUF_ENVS:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    """A test that would reach the internet fails: a client without a mock transport gets no further than this PC."""
    import httpx
    from assistant.config import LOOPBACK

    def only_this_pc(send):
        def guarded(self, request):
            if request.url.host not in LOOPBACK:
                pytest.fail("a test tried to reach the internet")
            return send(self, request)
        return guarded

    for transport, name in ((httpx.HTTPTransport, "handle_request"),
                            (httpx.AsyncHTTPTransport, "handle_async_request")):
        monkeypatch.setattr(transport, name, only_this_pc(getattr(transport, name)))
