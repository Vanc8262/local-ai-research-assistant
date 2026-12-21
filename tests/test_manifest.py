from assistant.config import Settings, Tier
import json

from assistant.manifest import build_manifest, call_summary, server_draft_lines

YAML = '''models:
  "qwen3.5-9b":
    cmd: |
      ${server} -m "${env.QWEN_GGUF}" -c 32768
  "referee":
    cmd: |
      ${server} -m "${env.REFEREE_GGUF}"
'''


def _settings(tmp_path):
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://127.0.0.1:1234/v1",
                                   model="qwen3.5-9b")
    return settings


def test_manifest_records_server(tmp_path):
    config = tmp_path / "config.yaml"
    config.write_text(YAML, encoding="utf-8")
    manifest = build_manifest(_settings(tmp_path), modes=[], runs=1, question_ids=[], hash_files=False,
                              fetch_props=lambda url: {"build_info": "b12292-abc"}, llama_swap_config=config)
    assert manifest["server"]["llama_cpp_build"] == "b12292-abc"
    assert "QWEN_GGUF" in manifest["server"]["commands"]["qwen3.5-9b"]
    assert "referee" not in manifest["server"]["commands"]   # only models a tier uses


def test_manifest_server_survives_a_failed_fetch(tmp_path):
    def boom(url):
        raise OSError("down")
    manifest = build_manifest(_settings(tmp_path), modes=[], runs=1, question_ids=[], hash_files=False,
                              fetch_props=boom, llama_swap_config=tmp_path / "missing.yaml")
    assert manifest["server"] == {"llama_cpp_build": "", "commands": {}, "draft_lines": []}


def test_manifest_probes_only_the_tier_in_use(tmp_path):
    settings = _settings(tmp_path)
    settings.tiers["other"] = Tier(name="other", kind="local", base_url="http://127.0.0.1:1234/v1", model="gemma")
    urls = []
    manifest = build_manifest(settings, modes=[], runs=1, question_ids=[], hash_files=False, server_tier="other",
                              fetch_props=lambda url: urls.append(url) or {"build_info": ""},
                              llama_swap_config=tmp_path / "missing.yaml")
    assert urls == ["http://127.0.0.1:1234/upstream/gemma/props"]
    assert manifest["server"]["llama_cpp_build"] == ""


def test_server_draft_lines_filters_and_caps(tmp_path):
    urls = []
    lines = [f"srv: speculative decoding on {i}" for i in range(30)] + ["load ok", "MTP head loaded"]
    assert len(server_draft_lines("http://h:8080/v1", lambda url: urls.append(url) or "\n".join(lines))) == 20
    assert urls == ["http://h:8080/logs"]
    assert server_draft_lines("http://h:8080", lambda url: "load ok\nDraft model: x\nmtp on") == [
        "Draft model: x", "mtp on"]


def test_server_draft_lines_is_empty_on_error():
    def boom(url):
        raise OSError("down")
    assert server_draft_lines("http://h/v1", boom) == []


def test_manifest_server_has_draft_lines_from_the_injected_fetch(tmp_path):
    manifest = build_manifest(_settings(tmp_path), modes=[], runs=1, question_ids=[], hash_files=False,
                              fetch_props=lambda url: {}, fetch_logs=lambda url: "x\nspeculative on",
                              llama_swap_config=tmp_path / "missing.yaml")
    assert manifest["server"]["draft_lines"] == ["speculative on"]


def _step(tier, step, sent_extra, draft_n=None, accepted=None, kind="model"):
    sent = {"temperature": 0.0, "max_tokens": 100, "extra_body": {}, "seed": 5, "step": step, **sent_extra}
    return {"event": "step", "kind": kind, "tier": tier, "sent": sent, "draft_n": draft_n, "draft_n_accepted": accepted}


def test_call_summary_groups_by_tier_and_step(tmp_path):
    one, two = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    rows_a = [_step("local", "check", {}, 10, 7), _step("local", "check", {}, 10, 6),
              _step("local", None, {"max_tokens": 50}), _step("local", "check", {}, kind="tool")]
    rows_b = [_step("local", "check", {"max_tokens": 200}, None, None), _step("local", "check", {}, 20, 10)]
    one.write_text("\n".join(json.dumps(r) for r in rows_a), encoding="utf-8")
    two.write_text("\n".join(json.dumps(r) for r in rows_b), encoding="utf-8")
    summary = call_summary([one, two, tmp_path / "missing.jsonl"])
    check = summary["local/check"]
    assert check["calls"] == 4 and check["draft_n"] == 40 and check["draft_n_accepted"] == 23
    assert check["acceptance"] == 0.575
    assert sorted(e["count"] for e in check["sent"]) == [1, 3] and len(check["sent"]) == 2
    assert {"max_tokens": 200} .items() <= [e for e in check["sent"] if e["count"] == 1][0]["sent"].items()
    bare = summary["local/-"]
    assert bare["calls"] == 1 and bare["draft_n"] == 0 and bare["acceptance"] is None
