import pytest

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


def test_call_summary_skips_a_half_written_line_keeps_good_ones(tmp_path):
    log = tmp_path / "a.jsonl"
    good = json.dumps(_step("local", "check", {}, 10, 5))
    log.write_text(good + "\n" + good + '\n{"event": "step", "kind": "mo', encoding="utf-8")
    other = tmp_path / "b.jsonl"
    other.write_text(good, encoding="utf-8")
    summary = call_summary([log, other])
    assert summary["local/check"]["calls"] == 1   # the log with the bad line is skipped, the other still counts


def test_server_info_fetches_logs_after_props(tmp_path):
    from assistant.manifest import server_info
    settings = Settings(runs_dir=tmp_path, default_tier="local")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    order = []

    def props(url):
        order.append("props")
        return {"build_info": "b1"}

    def logs(url):
        order.append("logs")
        return "draft acceptance 0.7"
    info = server_info(settings, fetch_props=props, config_path=tmp_path / "none.yaml", fetch_logs=logs)
    assert order == ["props", "logs"] and info["llama_cpp_build"] == "b1" and info["draft_lines"]


MACRO_YAML = '''macros:
  server: '"${env.LLAMA_SERVER}" --host 127.0.0.1 --port ${PORT}'
  lean: "-ngl 99 -lm mmap ${slots}"   # nested
  slots: -np 1   # unquoted

models:
  "qwen3.5-9b":
    cmd: |
      ${server}   -m "${env.QWEN_GGUF}"
      ${lean} ${env.QWEN_DRAFT_ARGS} ${nowhere}
'''


def _resolved(tmp_path, yaml=MACRO_YAML, env=None):
    from assistant.manifest import server_info
    config = tmp_path / "config.yaml"
    config.write_text(yaml, encoding="utf-8")
    info = server_info(_settings(tmp_path), fetch_props=lambda url: {}, config_path=config,
                       fetch_logs=lambda url: "", env=env or {})
    return info["commands_resolved"]["qwen3.5-9b"]


def test_commands_resolved_fills_macros_and_the_draft_args(tmp_path):
    env = {"QWEN_DRAFT_ARGS": "--model-draft D:\\models\\mtp\\d.gguf --spec-type draft-mtp",
           "QWEN_GGUF": "D:\\models\\q.gguf"}
    command = _resolved(tmp_path, env=env)
    assert command == ('"${env.LLAMA_SERVER}" --host 127.0.0.1 --port ${PORT} -m "${env.QWEN_GGUF}" -ngl 99 '
                       '-lm mmap -np 1 --model-draft d.gguf --spec-type draft-mtp ${nowhere}')
    assert "${env.QWEN_DRAFT_ARGS}" in _resolved(tmp_path)   # not set: stays as written
    changed = _resolved(tmp_path, MACRO_YAML.replace("-lm mmap", "-lm none"), env)
    assert changed != command and "-lm none" in changed


@pytest.mark.parametrize("args, expected", [
    ("-m C:\\Users\\Jane Doe\\my models\\a.gguf -np 1", "-m a.gguf -np 1"),
    ('-m "C:\\Users\\Jane Doe\\a b.gguf" -np 1', '-m "a b.gguf" -np 1'),
    ("-m 'C:\\Users\\Jane Doe\\a.gguf' -np 1", "-m 'a.gguf' -np 1"),
    ("--model-draft=C:\\Users\\O'Brien\\a.gguf", "--model-draft=a.gguf"),
    ("-m /home/janedoe/models/a.gguf --jinja", "-m a.gguf --jinja"),
    ("-m \\\\nas\\janedoe\\a.gguf", "-m a.gguf"),
    ("--slot-save-path D:/janedoe/slots/", "--slot-save-path slots"),
    ("--api-key abc/def+janedoe -np 1", "--api-key *** -np 1"),
    ('--hf-token="janedoe secret"', "--hf-token=***"),
    ("--x hf_janedoe1234567890", "--x ***"),
    ("--x 0123456789abcdef0123456789abcdefjanedoe", "--x ***"),
    ("-ot per_layer_token_embd=CPU --reasoning-tokens 512", "-ot per_layer_token_embd=CPU --reasoning-tokens 512"),
])
def test_commands_resolved_holds_no_folder_name_or_key(tmp_path, args, expected):
    yaml = 'models:\n  "qwen3.5-9b":\n    cmd: |\n      ${env.QWEN_DRAFT_ARGS}\n'
    command = _resolved(tmp_path, yaml, {"QWEN_DRAFT_ARGS": args})
    assert command == expected
    assert "jane" not in command.lower() and "O'Brien" not in command


def test_commands_resolved_of_the_shipped_config(tmp_path):
    from assistant.manifest import REPO_ROOT
    text = (REPO_ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    command = _resolved(tmp_path, text, {"QWEN_DRAFT_ARGS": "-np 1"})
    assert command == ('"${env.LLAMA_SERVER}" --host 127.0.0.1 --port ${PORT} -m "${env.QWEN_GGUF}" -c 32768 '
                       '-ngl 99 -lm mmap -cram 0 -np 1 -kvu -fa auto -t 4 --no-mmproj -np 1')
