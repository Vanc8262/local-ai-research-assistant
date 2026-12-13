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
                            "extra_body": {"top_k": 20, "x": 1}, "step": None}
