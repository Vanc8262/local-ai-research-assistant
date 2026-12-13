import pytest

from assistant.config import Tier, load_settings


def tier(**kw):
    return Tier(name="t", kind="local", base_url="http://localhost/v1", model="m", **kw)


def test_for_step_defaults_without_steps():
    t = tier(temperature=0.3, max_tokens=4000, extra_body={"top_k": 20})
    assert t.for_step("check") == (0.0, 1500, {"top_k": 20})
    assert t.for_step("repair") == (0.0, 1000, {"top_k": 20})
    assert t.for_step("research") == (0.3, 4000, {"top_k": 20})


def test_for_step_overrides_and_thinking():
    t = tier(extra_body={"top_k": 20},
             steps={"check": {"temperature": 0.7, "max_tokens": 2000, "thinking": False}})
    assert t.for_step("check") == (0.7, 2000, {
        "top_k": 20, "chat_template_kwargs": {"enable_thinking": False}})
    assert t.for_step("repair") == (0.0, 1000, {"top_k": 20})   # other steps keep the defaults


def test_unknown_step_key_raises():
    with pytest.raises(ValueError, match="'t'"):
        tier(steps={"check": {"top_p": 0.9}})
    with pytest.raises(ValueError, match="'t'"):
        tier(steps={"nap": {"max_tokens": 5}})


def test_load_settings_reads_steps(tmp_path):
    p = tmp_path / "a.toml"
    p.write_text('[assistant]\ndefault_tier = "x"\n[tiers.x]\nkind = "local"\n'
                 'base_url = "http://localhost/v1"\nmodel = "m"\n'
                 '[tiers.x.steps.check]\nmax_tokens = 2500\nthinking = false\n', encoding="utf-8")
    assert load_settings(p).tier("x").steps == {"check": {"max_tokens": 2500, "thinking": False}}


def test_for_step_merges_chat_template_kwargs():
    t = tier(extra_body={"chat_template_kwargs": {"x": 1}}, steps={"check": {"thinking": False}})
    assert t.for_step("check")[2] == {"chat_template_kwargs": {"x": 1, "enable_thinking": False}}


def test_non_bool_thinking_raises():
    with pytest.raises(ValueError, match="'t'.*thinking"):
        tier(steps={"check": {"thinking": "no"}})


def test_for_step_unknown_step_raises():
    with pytest.raises(ValueError, match="nope"):
        tier().for_step("nope")
