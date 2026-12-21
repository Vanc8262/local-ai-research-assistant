import json

import httpx

import fake_model
from assistant.config import Settings, Tier
from assistant.gateway import Gateway
from assistant.runlog import RunLog, read_run


def test_model_step_logs_sent_settings(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1",
                                   model="gemma", extra_body={"top_k": 20})
    transport = httpx.MockTransport(lambda r: httpx.Response(200, content=fake_model.sse({"content": "ok"})))
    log = RunLog(tmp_path)
    Gateway(settings, log, transport=transport).ask(
        "local", [{"role": "user", "content": "hi"}], temperature=0.0, max_tokens=1500, extra_body={"x": 1})
    (step,) = [r for r in read_run(log.path) if r["event"] == "step"]
    assert step["sent"] == {"temperature": 0.0, "max_tokens": 1500,
                            "extra_body": {"top_k": 20, "x": 1}, "seed": None, "step": None}


def test_gateway_ask_uses_step(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(
        name="local", kind="local", base_url="http://localhost/v1", model="gemma",
        steps={"check": {"temperature": 0.7, "max_tokens": 2000, "thinking": False}})
    transport = httpx.MockTransport(lambda r: httpx.Response(200, content=fake_model.sse({"content": "ok"})))
    log = RunLog(tmp_path)
    gw = Gateway(settings, log, transport=transport)
    msgs = [{"role": "user", "content": "hi"}]
    gw.ask("local", msgs, step="check")
    gw.ask("local", msgs, step="check", max_tokens=3000)
    first, second = [r["sent"] for r in read_run(log.path) if r["event"] == "step"]
    assert first == {"temperature": 0.7, "max_tokens": 2000, "step": "check", "seed": None,
                     "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}
    assert second["max_tokens"] == 3000 and second["temperature"] == 0.7


def _seen_bodies(tmp_path, settings, **asks):
    bodies = []

    def handler(request):
        bodies.append(json.loads(request.content))
        return httpx.Response(200, content=fake_model.sse({"content": "ok"}))
    log = RunLog(tmp_path)
    gw = Gateway(settings, log, transport=httpx.MockTransport(handler))
    for tier, kw in asks.items():
        gw.ask(tier, [{"role": "user", "content": "hi"}], private=(tier == "local"), **kw)
    return bodies, [r["sent"] for r in read_run(log.path) if r["event"] == "step"]


def test_local_tier_gets_the_run_seed_and_cloud_tier_does_not(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_CLOUD_KEY", "k")
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["cloud"] = Tier(name="cloud", kind="cloud", base_url="http://cloud/v1", model="g",
                                   api_key_env="TEST_CLOUD_KEY")
    bodies, sent = _seen_bodies(tmp_path, settings, local={}, cloud={})
    assert bodies[0]["seed"] == 20261221 and "seed" not in bodies[1]
    assert sent[0]["seed"] == 20261221 and sent[1]["seed"] is None
    assert "seed" not in sent[0]["extra_body"]


def test_no_run_seed_sends_none(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    bodies, sent = _seen_bodies(tmp_path, settings, local={})
    assert "seed" not in bodies[0] and sent[0]["seed"] is None


def test_a_tier_seed_wins_and_is_sent_once(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma",
                                   extra_body={"seed": 20261115, "top_k": 20})
    bodies, sent = _seen_bodies(tmp_path, settings, local={})
    assert bodies[0]["seed"] == 20261115 and bodies[0]["top_k"] == 20
    assert sent[0]["seed"] == 20261115 and sent[0]["extra_body"] == {"top_k": 20}


def test_cloud_tier_sends_no_seed_even_from_its_extra_body(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_CLOUD_KEY", "k")
    settings = Settings(runs_dir=tmp_path, default_tier="local", seed=20261221)
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["cloud"] = Tier(name="cloud", kind="cloud", base_url="http://cloud/v1", model="g",
                                   api_key_env="TEST_CLOUD_KEY", extra_body={"seed": 5, "top_k": 3})
    bodies, sent = _seen_bodies(tmp_path, settings, cloud={})
    assert "seed" not in bodies[0] and bodies[0]["top_k"] == 3
    assert sent[0]["seed"] is None and "seed" not in sent[0]["extra_body"]
