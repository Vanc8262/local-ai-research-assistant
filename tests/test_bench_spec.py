import re
from dataclasses import replace
from pathlib import Path

import pytest

import httpx

from assistant.bench_spec import (BenchSpecError, REFEREE_CAVEAT, candidate_key, check_referee_pin,
                                  check_served_model, load_bench, pin_problems, question_file_problems, same_model_file,
                                  served_model_path, tier_settings_hash)
from assistant.config import Tier
from assistant.manifest import sha256_file

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "evals" / "bench_v1.toml"


def _variant(tmp_path, old, new):
    text = SPEC.read_text(encoding="utf-8")
    assert old in text
    path = tmp_path / "bench.toml"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return path


def test_load_bench_v1():
    spec = load_bench(ROOT / "evals/bench_v1.toml")
    assert spec.version == 1 and spec.frozen is True and spec.frozen_on == "2026-12-13"
    assert spec.fit.min_free_ram_mb == 2048 and spec.fit.max_report_minutes == 60
    assert spec.pass_line.min_facts_right == 0.75 and spec.pass_line.max_errors_through == 0.10
    assert spec.referee.min_supported_recall == 0.90 and spec.referee.min_not_supported_recall == 0.85
    assert set(spec.questions) == {"dev", "test"}
    assert spec.questions["test"] == ["evals/bench_test_questions.toml"]
    assert spec.candidates["qwen-9b"].tier == "local-backup"
    assert spec.runs == 1 and spec.search == "searxng" and spec.tavily_fallback is False


def _frozen(tmp_path, **drop):
    """The real spec with frozen = true and the named [referee] keys emptied."""
    text = SPEC.read_text(encoding="utf-8").replace("frozen = false", "frozen = true")
    for key in drop:
        text = re.sub(rf'^{key} = ".*?"', f'{key} = ""', text, flags=re.M)
    path = tmp_path / "bench.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_pinned_spec_loads_frozen_once_all_pins_are_there(tmp_path):
    assert load_bench(_frozen(tmp_path)).frozen is True


def test_frozen_needs_referee_hash(tmp_path):
    with pytest.raises(BenchSpecError, match="sha256"):
        load_bench(_frozen(tmp_path, sha256=""))


def test_frozen_needs_the_prompt_hash(tmp_path):
    with pytest.raises(BenchSpecError, match="prompt_hash"):
        load_bench(_frozen(tmp_path, prompt_hash=""))


def test_frozen_needs_the_measured_error_rates(tmp_path):
    with pytest.raises(BenchSpecError, match="measured error rates"):
        load_bench(_frozen(tmp_path, measured_on=""))
    path = tmp_path / "unfrozen.toml"
    text = SPEC.read_text(encoding="utf-8").replace("frozen = true", "frozen = false")
    path.write_text(re.sub(r'^measured_on = ".*?"', 'measured_on = ""', text, flags=re.M),
                    encoding="utf-8")
    assert load_bench(path).referee.measured_on == ""   # fine while frozen = false


@pytest.mark.parametrize("key", ["measured_supported_recall", "measured_not_supported_recall"])
@pytest.mark.parametrize("value", ["1.5", "-0.1", '"0.9"', "true"])
def test_measured_rates_must_be_numbers_between_0_and_1(tmp_path, key, value):
    path = tmp_path / "bench.toml"
    path.write_text(re.sub(rf"^{key} = [^\s#]+", f"{key} = {value}", SPEC.read_text(encoding="utf-8"), flags=re.M),
                    encoding="utf-8")
    with pytest.raises(BenchSpecError, match=key):
        load_bench(path)


def test_measured_on_must_be_a_string(tmp_path):
    path = tmp_path / "bench.toml"
    path.write_text(re.sub(r'^measured_on = ".*?"', "measured_on = 5", SPEC.read_text(encoding="utf-8"), flags=re.M),
                    encoding="utf-8")
    with pytest.raises(BenchSpecError, match="measured_on must be a string"):
        load_bench(path)


@pytest.mark.parametrize("key", ["measured_supported_recall", "measured_not_supported_recall"])
def test_measured_on_set_needs_both_rates_above_zero(tmp_path, key):
    path = tmp_path / "bench.toml"
    path.write_text(re.sub(rf"^{key} = [^\s#]+", f"{key} = 0.0", SPEC.read_text(encoding="utf-8"), flags=re.M),
                    encoding="utf-8")
    with pytest.raises(BenchSpecError, match="measured rate is 0"):
        load_bench(path)


def test_the_shipped_spec_pins_minicheck_with_its_measured_rates():
    from assistant.referee import PROMPT_HASH, setup_hash
    ref = load_bench(SPEC).referee
    assert (ref.tier, ref.gguf_env, ref.kind) == ("referee-minicheck", "MINICHECK_GGUF", "checker")
    assert (ref.checker_format, ref.checker_context, ref.threshold) == ("minicheck", "doc_prefix", 0.219902)
    assert ref.sha256 == "807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1"
    assert ref.prompt_version == 3 and ref.prompt_hash == PROMPT_HASH == (
        "0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63")
    assert setup_hash(ref) == "7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268"
    assert (ref.measured_supported_recall, ref.measured_not_supported_recall) == (0.929, 0.600)
    assert "referee calibration v3 holdout look 1" in ref.measured_on and "140 pairs" in ref.measured_on
    assert (ref.min_supported_recall, ref.min_not_supported_recall) == (0.90, 0.85)
    assert load_bench(SPEC).frozen is True


def test_referee_table_defaults_and_hash_normalisation(tmp_path):
    spec = load_bench(SPEC)
    assert spec.referee.max_referee_failed == 0.02
    text = SPEC.read_text(encoding="utf-8").replace("frozen = true", "frozen = false")   # an old, unpinned spec
    text = re.sub(r"^(prompt_hash|max_referee_failed|measured_\w+|measured_on) =.*\n", "", text, flags=re.M)
    assert "prompt_hash" not in text and "max_referee_failed" not in text and "measured_on" not in text
    text = re.sub(r'^sha256 = ".*?"', 'sha256 = " ' + "AB" * 32 + ' "', text, flags=re.M)
    path = tmp_path / "bench.toml"
    path.write_text(text, encoding="utf-8")
    old = load_bench(path)   # both keys are optional; the pin is kept in lower case
    assert old.referee.prompt_hash == "" and old.referee.max_referee_failed == 0.02
    assert (old.referee.measured_supported_recall, old.referee.measured_not_supported_recall,
            old.referee.measured_on) == (0.0, 0.0, "")
    assert old.referee.sha256 == "ab" * 32


def test_unknown_split_rejected(tmp_path):
    path = _variant(tmp_path, "[questions]\n", '[questions]\ntrain = ["x.toml"]\n')
    with pytest.raises(BenchSpecError, match="train"):
        load_bench(path)


def test_missing_key_rejected(tmp_path):
    path = _variant(tmp_path, "runs = 1\n", "")
    with pytest.raises(BenchSpecError, match="runs"):
        load_bench(path)


def test_referee_pin_mismatch(tmp_path):
    gguf = tmp_path / "r.gguf"
    gguf.write_bytes(b"x")
    spec = load_bench(SPEC)
    env = {"MINICHECK_GGUF": str(gguf)}
    spec = replace(spec, referee=replace(spec.referee, sha256=""))
    check_referee_pin(spec, env)  # empty sha256: only the file must exist
    bad = replace(spec, referee=replace(spec.referee, sha256="0" * 64))
    with pytest.raises(BenchSpecError, match="hash"):
        check_referee_pin(bad, env)
    good = replace(spec, referee=replace(spec.referee, sha256=sha256_file(gguf)))
    check_referee_pin(good, env)
    upper = replace(spec, referee=replace(spec.referee, sha256=" " + sha256_file(gguf).upper() + " "))
    check_referee_pin(upper, env)   # Get-FileHash prints upper case
    check_referee_pin(good, env, hasher=lambda path: sha256_file(path).upper())


def test_referee_pin_unset_or_missing(tmp_path):
    spec = load_bench(SPEC)
    with pytest.raises(BenchSpecError, match="MINICHECK_GGUF"):
        check_referee_pin(spec, {})
    with pytest.raises(BenchSpecError, match="missing|exist"):
        check_referee_pin(spec, {"MINICHECK_GGUF": str(tmp_path / "nope.gguf")})


def test_candidate_key_changes_with_settings():
    a = Tier(name="local", kind="local", base_url="http://127.0.0.1:1234/v1", model="m", temperature=1.0)
    b = replace(a, temperature=0.5)
    assert candidate_key("a" * 64, "c" * 40, a) != candidate_key("a" * 64, "c" * 40, b)
    assert candidate_key("a" * 64, "c" * 40, a).startswith("aaaaaaaaaaaa-ccccccccc-")
    assert re.fullmatch(r"a{12}-c{9}-[0-9a-f]{12}", candidate_key("a" * 64, "c" * 40, a))


def test_caveat_text():
    assert REFEREE_CAVEAT.startswith("A referee pass means the referee accepted the report")


# --- the served model file (llama-swap's /upstream/<model>/props) -------------------------------

class Reply:
    def __init__(self, status, data):
        self.status_code, self._data = status, data

    def json(self):
        if isinstance(self._data, Exception):
            raise self._data
        return self._data


def test_served_model_path_reads_props():
    seen = []
    get = lambda url, **kw: seen.append(url) or Reply(200, {"model_path": "D:\\models\\r.gguf", "n_ctx": 1})
    assert served_model_path("http://127.0.0.1:1234/v1", "referee", get=get) == "D:\\models\\r.gguf"
    assert seen == ["http://127.0.0.1:1234/upstream/referee/props"]


@pytest.mark.parametrize("get", [
    lambda url, **kw: Reply(404, {}),
    lambda url, **kw: Reply(200, {"n_ctx": 1}),
    lambda url, **kw: Reply(200, ValueError("not json")),
    lambda url, **kw: (_ for _ in ()).throw(httpx.ConnectError("refused")),
])
def test_served_model_path_fails_when_it_cannot_tell(get):
    with pytest.raises(BenchSpecError, match="served"):
        served_model_path("http://127.0.0.1:1234/v1", "referee", get=get)


def test_same_model_file(tmp_path):
    a = tmp_path / "a" / "Model.gguf"
    a.parent.mkdir()
    a.write_bytes(b"12345")
    assert same_model_file(str(a), str(a))
    assert same_model_file(str(tmp_path / "a" / "." / "Model.gguf"), str(a))
    link = tmp_path / "link.gguf"
    link.symlink_to(a)
    assert same_model_file(str(link), str(a))
    other = tmp_path / "b" / "model.GGUF"   # another copy: same name (any case) and size
    other.parent.mkdir()
    other.write_bytes(b"54321")
    assert same_model_file(str(other), str(a))
    other.write_bytes(b"123456")
    assert not same_model_file(str(other), str(a))
    different = tmp_path / "a" / "other.gguf"
    different.write_bytes(b"12345")
    assert not same_model_file(str(different), str(a))
    assert not same_model_file(str(tmp_path / "gone.gguf"), str(a))   # not a file here: can't be the same


def test_check_served_model_fails_closed_or_warns(tmp_path):
    tier = Tier(name="referee", kind="local", base_url="http://127.0.0.1:1234/v1", model="referee")
    want = tmp_path / "r.gguf"
    want.write_bytes(b"r")
    wrong = tmp_path / "w.gguf"
    wrong.write_bytes(b"w")
    assert check_served_model(tier, str(want), "referee", strict=True, fetch=lambda b, m: str(want)) is None
    with pytest.raises(BenchSpecError, match="w.gguf") as exc:
        check_served_model(tier, str(want), "referee", strict=True, fetch=lambda b, m: str(wrong))
    assert "r.gguf" in str(exc.value)

    def down(base, model):
        raise BenchSpecError("could not read the served model file: refused")
    with pytest.raises(BenchSpecError, match="refused") as exc:
        check_served_model(tier, str(want), "referee", strict=True, fetch=down)
    assert "override" not in str(exc.value) and "--" not in str(exc.value)   # no way around it is offered
    warning = check_served_model(tier, str(want), "candidate", strict=False, fetch=down)
    assert "refused" in warning and "not checked" in warning
    assert "w.gguf" in check_served_model(tier, str(want), "candidate", strict=False, fetch=lambda b, m: str(wrong))


def test_question_file_problems(tmp_path):
    good = tmp_path / "evals" / "a.toml"
    good.parent.mkdir()
    good.write_text("x", encoding="utf-8")
    bench = {"question_files": {"evals/a.toml": sha256_file(good)}}
    assert question_file_problems(bench, tmp_path) == []
    bench["question_files"]["evals/a.toml"] = sha256_file(good).upper()
    assert question_file_problems(bench, tmp_path) == []
    good.write_text("y", encoding="utf-8")
    (problem,) = question_file_problems(bench, tmp_path)
    assert "evals/a.toml" in problem and "changed" in problem
    assert "gone" in question_file_problems({"question_files": {"evals/b.toml": "0" * 64}}, tmp_path)[0]
    assert question_file_problems({"question_files": {str(good): sha256_file(good)}}, tmp_path / "x") == []
    assert "question_files" in question_file_problems({}, tmp_path)[0]


def _referee_variant(tmp_path, kind, fmt, threshold):
    text = SPEC.read_text(encoding="utf-8")
    text = re.sub(r'^kind = .*$', f'kind = "{kind}"', text, flags=re.M)
    text = re.sub(r'^checker_format = .*$', f'checker_format = "{fmt}"', text, flags=re.M)
    text = re.sub(r'^threshold = .*$', f'threshold = {threshold}', text, flags=re.M)
    path = tmp_path / "bench.toml"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("kind,fmt,threshold", [("checker", "minicheck", 0.5), ("checker", "granite-guardian", 0.37)])
def test_checker_referees_load(tmp_path, kind, fmt, threshold):
    ref = load_bench(_referee_variant(tmp_path, kind, fmt, threshold)).referee
    assert (ref.kind, ref.checker_format, ref.threshold) == (kind, fmt, threshold)


@pytest.mark.parametrize("kind,fmt,threshold,match", [
    ("judge", "", 0.5, "kind"), ("checker", "", 0.5, "checker_format"), ("checker", "hhem", 0.5, "checker_format"),
    ("chat", "minicheck", 0.5, "only for"), ("checker", "minicheck", 1.0, "threshold"),
    ("checker", "minicheck", 0, "threshold"), ("checker", "minicheck", '"0.5"', "threshold")])
def test_bad_referee_kinds_are_refused(tmp_path, kind, fmt, threshold, match):
    with pytest.raises(BenchSpecError, match=match):
        load_bench(_referee_variant(tmp_path, kind, fmt, threshold))


def test_settings_hash_unchanged_without_steps():
    import hashlib, json
    t = Tier(name="t", kind="local", base_url="http://localhost/v1", model="m", extra_body={"a": 1})
    old = {"model": "m", "temperature": 0.0, "max_tokens": 4000, "extra_body": {"a": 1}}
    assert tier_settings_hash(t) == hashlib.sha256(
        json.dumps(old, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def test_settings_hash_changes_with_steps():
    base = Tier(name="t", kind="local", base_url="http://localhost/v1", model="m")
    with_steps = replace(base, steps={"check": {"thinking": False}})
    assert tier_settings_hash(base) != tier_settings_hash(with_steps)


def test_scoring_defaults_to_1_and_takes_only_known_versions(tmp_path):
    assert load_bench(SPEC).scoring == 1
    text = SPEC.read_text(encoding="utf-8")
    path = tmp_path / "bench.toml"
    path.write_text("scoring = 2\n" + text, encoding="utf-8")
    assert load_bench(path).scoring == 2
    for bad in ("0", "3", '"2"', "true", "2.0"):
        path.write_text(f"scoring = {bad}\n" + text, encoding="utf-8")
        with pytest.raises(BenchSpecError, match="scoring"):
            load_bench(path)


def test_gaps_section_defaults_off_and_takes_only_a_boolean(tmp_path):
    assert load_bench(SPEC).gaps_section is False
    text = SPEC.read_text(encoding="utf-8")
    path = tmp_path / "bench.toml"
    path.write_text("gaps_section = true\n" + text, encoding="utf-8")
    assert load_bench(path).gaps_section is True
    for bad in ("0", "1", '"true"'):
        path.write_text(f"gaps_section = {bad}\n" + text, encoding="utf-8")
        with pytest.raises(BenchSpecError, match="gaps_section"):
            load_bench(path)


# --- pins ----------------------------------------------------------------------------------

SERVER = {"llama_cpp_build": "b1-abc", "commands_resolved": {"gemma": "srv -lm mmap"}}
# the models of the shipped spec's candidate and referee tiers
TIERS = {"local": "gemma", "local-backup": "gemma", "referee-minicheck": "gemma"}
HASHES = {"evals/q.toml": "a" * 64}


def _pinned_text(scoring=2, **changes):
    from assistant.detail_check import DETAIL_CHECK_VERSION
    from assistant.referee import DETAIL_CHECK_V2
    from assistant.remarks import REMARK_RULE_VERSION
    from assistant.scoring import REMARK_RULE_V2, SPLITTER_VERSION
    v2 = scoring == 2
    pins = {"llama_cpp_build": '"b1-abc"', "seed": "20261221",
            "question_files": '{ "evals/q.toml" = "' + "A" * 64 + '" }',
            "commands": '{ gemma = "srv  -lm mmap" }',
            "detail_check": str(DETAIL_CHECK_V2 if v2 else DETAIL_CHECK_VERSION),
            "remark_rule": str(REMARK_RULE_V2 if v2 else REMARK_RULE_VERSION),
            "splitter": str(SPLITTER_VERSION if v2 else 1), **changes}
    text = SPEC.read_text(encoding="utf-8").replace("version = 1", f"version = 2\nscoring = {scoring}", 1)
    return text + "\n[pins]\n" + "".join(f"{k} = {v}\n" for k, v in pins.items() if v is not None)


def _load_text(tmp_path, text):
    path = tmp_path / "pinned.toml"
    path.write_text(text, encoding="utf-8")
    return load_bench(path)


def test_a_frozen_v2_spec_needs_pins_and_v1_does_not(tmp_path):
    assert load_bench(SPEC).pins is None
    text = SPEC.read_text(encoding="utf-8").replace("version = 1", "version = 2", 1)
    with pytest.raises(BenchSpecError, match=r"\[pins\]"):
        _load_text(tmp_path, text)
    assert _load_text(tmp_path, text.replace("frozen = true", "frozen = false")).pins is None
    assert _load_text(tmp_path, _pinned_text()).pins.seed == 20261221


@pytest.mark.parametrize("key, value", [
    ("llama_cpp_build", '""'), ("llama_cpp_build", None), ("seed", '"1"'), ("seed", "true"),
    ("question_files", "{}"), ("commands", '"x"'), ("commands", "{ gemma = 1 }"), ("splitter", None),
])
def test_bad_pins_are_refused(tmp_path, key, value):
    with pytest.raises(BenchSpecError, match=key):
        _load_text(tmp_path, _pinned_text(**{key: value}))


@pytest.mark.parametrize("scoring", [1, 2])
def test_matching_pins_give_no_problem(tmp_path, scoring):
    spec = _load_text(tmp_path, _pinned_text(scoring))
    assert pin_problems(spec, server=SERVER, seed=20261221, question_hashes=HASHES, tier_models=TIERS) == []


@pytest.mark.parametrize("change, needles", [
    ({"server": {**SERVER, "llama_cpp_build": "b2"}}, ("llama.cpp build", "b1-abc", "b2")),
    ({"server": {**SERVER, "llama_cpp_build": ""}}, ("llama.cpp build", "b1-abc", "could not be read")),
    ({"server": {**SERVER, "commands_resolved": {"gemma": "srv -lm none"}}}, ("gemma", "-lm mmap", "-lm none")),
    ({"server": {"llama_cpp_build": "b1-abc"}}, ("gemma", "-lm mmap", "none")),
    ({"seed": 7}, ("seed", "20261221", "7")),
    ({"question_hashes": {"evals/q.toml": "b" * 64}}, ("evals/q.toml", "a" * 64, "b" * 64)),
    ({"question_hashes": {"evals/new.toml": "b" * 64}}, ("evals/new.toml", "not pinned", "b" * 64)),
    ({"tier_models": {**TIERS, "local-backup": "qwen"}}, ("qwen", "not pinned")),
    ({"tier_models": {**TIERS, "referee-minicheck": "mini"}}, ("mini", "not pinned")),
    ({"tier_models": {"local": "gemma", "local-backup": "gemma"}}, ("referee-minicheck", "no model")),
])
def test_each_broken_pin_is_one_problem(tmp_path, change, needles):
    args = {"server": SERVER, "seed": 20261221, "question_hashes": HASHES, "tier_models": TIERS, **change}
    problems = pin_problems(_load_text(tmp_path, _pinned_text()), **args)
    assert len(problems) == 1 and all(n in problems[0] for n in needles), problems


@pytest.mark.parametrize("key", ["detail_check", "remark_rule", "splitter"])
def test_another_rule_version_is_a_problem(tmp_path, key):
    spec = _load_text(tmp_path, _pinned_text(**{key: "99"}))
    [problem] = pin_problems(spec, server=SERVER, seed=20261221, question_hashes=HASHES)
    assert key in problem and "99" in problem


@pytest.mark.parametrize("macro", ["${nowhere}", "${env.QWEN_DRAFT_ARGS}", "${env.QWEN4_ARGS}"])
def test_an_unfilled_macro_is_a_problem_even_when_pinned_so(tmp_path, macro):
    spec = _load_text(tmp_path, _pinned_text(commands="{ gemma = 'srv " + macro + "' }"))
    server = {**SERVER, "commands_resolved": {"gemma": f"srv {macro}"}}
    [problem] = pin_problems(spec, server=server, seed=20261221, question_hashes=HASHES)
    assert macro in problem
    assert ("start llama-swap with scripts/start_llama_swap.ps1" in problem) == ("env." in macro)


def test_pinned_question_hashes_cover_every_pinned_file_the_spec_lists(tmp_path):
    from assistant.bench_spec import pinned_question_hashes
    (tmp_path / "evals").mkdir()
    (tmp_path / "evals" / "dev.toml").write_text("x", encoding="utf-8")
    spec = _load_text(tmp_path, _pinned_text(question_files='{ "evals/dev.toml" = "a", "evals/gone.toml" = "b", '
                                                             '"evals/other.toml" = "c" }'))
    spec.questions = {"dev": ["evals/dev.toml", "evals/unpinned.toml"], "test": [str(tmp_path / "evals/gone.toml")]}
    assert pinned_question_hashes(spec, tmp_path) == {
        "evals/dev.toml": sha256_file(tmp_path / "evals" / "dev.toml"), "evals/gone.toml": "missing"}


def test_the_pin_hash_of_a_question_file_ignores_crlf(tmp_path):
    from assistant.bench_spec import pinned_question_hashes, question_file_hash
    spec = _load_text(tmp_path, _pinned_text(question_files='{ "evals/dev.toml" = "a" }'))
    path = tmp_path / "evals" / "dev.toml"
    path.parent.mkdir()
    spec.questions = {"dev": ["evals/dev.toml"]}
    path.write_bytes(b'[[question]]\nid = "q1"\n')
    lf = question_file_hash(path)
    assert lf == sha256_file(path)
    recorded = {"evals/dev.toml": sha256_file(path)}
    path.write_bytes(b'[[question]]\r\nid = "q1"\r\n')
    assert question_file_hash(path) == lf
    assert pinned_question_hashes(spec, tmp_path) == {"evals/dev.toml": lf}
    # the raw hash a run records (v1 included) still tells the two apart
    assert question_file_problems({"question_files": recorded}, tmp_path) != []
    assert question_file_problems({"question_files": {"evals/dev.toml": sha256_file(path)}}, tmp_path) == []


def test_pinned_question_hashes_take_the_files_a_run_read_the_same_way(tmp_path):
    from assistant.bench_spec import pinned_question_hashes, question_file_hash
    spec = _load_text(tmp_path, _pinned_text())
    extra = tmp_path / "extra.toml"
    extra.write_bytes(b"a\r\n")
    hashes = pinned_question_hashes(spec, tmp_path, ["extra.toml", "gone.toml"])
    assert hashes["extra.toml"] == question_file_hash(extra) != sha256_file(extra)
    assert hashes["gone.toml"] == "missing"
