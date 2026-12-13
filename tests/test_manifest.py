from assistant.config import Settings, Tier
from assistant.manifest import build_manifest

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
    assert manifest["server"] == {"llama_cpp_build": "", "commands": {}}


def test_manifest_probes_only_the_tier_in_use(tmp_path):
    settings = _settings(tmp_path)
    settings.tiers["other"] = Tier(name="other", kind="local", base_url="http://127.0.0.1:1234/v1", model="gemma")
    urls = []
    manifest = build_manifest(settings, modes=[], runs=1, question_ids=[], hash_files=False, server_tier="other",
                              fetch_props=lambda url: urls.append(url) or {"build_info": ""},
                              llama_swap_config=tmp_path / "missing.yaml")
    assert urls == ["http://127.0.0.1:1234/upstream/gemma/props"]
    assert manifest["server"]["llama_cpp_build"] == ""
