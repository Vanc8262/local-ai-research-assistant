import csv
import json
import math
import sys
from pathlib import Path

import httpx
import pytest

import fake_model
from assistant.config import Settings, Tier
from assistant.runlog import RunLog
from assistant.evaluate import Question, load_questions, report_body, rescore, run_eval

ROOT = Path(__file__).resolve().parent.parent

# Stands in for LDR: one model call through the proxy, then a one-claim report citing [1].
FAKE_LDR = r'''
import json, sys, urllib.request
job = json.load(sys.stdin)
o = job["overrides"]
body = json.dumps({"model": o["llm.model"], "messages": [{"role": "user", "content": job["query"]}]}).encode()
req = urllib.request.Request(o["llm.openai_endpoint.url"] + "/chat/completions", body,
                             {"Content-Type": "application/json"})
json.load(urllib.request.urlopen(req))
# six claims: the gate wants at least GATE_MIN_CLAIMS
claims = ["Python 3.15 adds lazy imports [1].", "The release came out in October [1].",
          "It speeds up the interpreter start [1].", "Free threading is more stable [1].",
          "The standard library gained new modules [1].", "Error messages got clearer [1]."]
result = {"summary": " ".join(claims), "sources": [
    {"index": "1", "title": "What's new", "link": "https://docs.python.org/3/whatsnew/3.15.html"}]}
json.dump({"result": result, "error": None, "elapsed_s": 1.0}, open(job["out"], "w"))
'''


def settings_for(tmp_path) -> Settings:
    # codex_dir in tmp_path: the default is this PC's real codex, which a test must not read
    settings = Settings(runs_dir=tmp_path / "runs", default_tier="local", codex_dir=tmp_path / "codex")
    settings.tiers["local"] = Tier(name="local", kind="local", base_url="http://localhost/v1", model="gemma")
    settings.tiers["gemini"] = Tier(name="gemini", kind="cloud", base_url="http://cloud/v1",
                                    model="gemini-2.5-flash", api_key_env="TEST_GEMINI_KEY")
    return settings


def decider_reply(request, p_true: float = 0.95):
    """The decider's logprob request: a noul whose option A is "true"."""
    weights = {"A": p_true, "B": 1 - p_true}
    best = max(weights, key=weights.get)
    entry = {"token": best, "logprob": math.log(weights[best]),
             "top_logprobs": [{"token": k, "logprob": math.log(v)} for k, v in weights.items()]}
    return httpx.Response(200, json={"choices": [{"message": {"content": best}, "logprobs": {"content": [entry]}}]})


def transport(seen: list):
    def handler(request):
        if request.url.host == "localhost" and json.loads(request.content).get("logprobs"):
            return decider_reply(request)
        if request.url.host in ("localhost", "cloud"):
            seen.append(request.url.host)
            prompt = json.loads(request.content)["messages"][0]["content"]
            answer = (json.dumps({"verdict": "supported", "quote": "Python 3.15 adds lazy imports."})
                      if "Claim:" in prompt else "research step")
            return httpx.Response(200, content=fake_model.sse({"content": answer}))
        return httpx.Response(200, text="<p>Python 3.15 adds lazy imports.</p>", headers={"content-type": "text/html"})
    return httpx.MockTransport(handler)


def test_eval_runs_each_mode_verifies_locally_and_scores(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_GEMINI_KEY", "gemini-test-key")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-key")
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    seen = []
    question = Question(id="py", text="What is new in Python 3.15?", expect=[["3.15"], ["lazy import"]], public=True)
    out_dir, rows = run_eval(settings_for(tmp_path), [question], ["local", "hybrid"],
                             runner=[sys.executable, str(script)], transport=transport(seen), runs=1)

    assert [(r["mode"], r["outcome"], r["coverage"], r["accuracy"], r["gate"]) for r in rows] == [
        ("local", "ok", 1.0, 1.0, "pass"), ("hybrid", "ok", 1.0, 1.0, "pass")]
    assert rows[0]["facts"] == 1.0
    # research went to the mode's tier; the citation check always ran locally
    cloud = seen.index("cloud")
    assert seen.count("cloud") == 1 and set(seen[:cloud]) == set(seen[cloud + 1:]) == {"localhost"} and cloud > 1
    assert rows[0]["local_tokens"] > 0 and rows[0]["cloud_tokens"] == 0
    assert rows[1]["cloud_tokens"] > 0 and rows[1]["local_tokens"] == 0
    assert [r["writer_tier"] for r in rows] == ["local", "gemini"]   # the check and repair after it are always local
    with (out_dir / "summary.csv").open(encoding="utf-8") as handle:
        assert len(list(csv.DictReader(handle))) == 2
    summary = (out_dir / "summary.md").read_text()
    assert "**local:** 1 reports" in summary and "1 pass the gate" in summary
    assert "**local vs hybrid, paired by question and run:** 1 pairs; both pass 1" in summary
    assert "95% Wilson interval" in summary


def test_a_mode_that_cannot_run_is_recorded_not_fatal(tmp_path, monkeypatch):
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    question = Question(id="q", text="q", public=True)
    _, rows = run_eval(settings_for(tmp_path), [question], ["hybrid"], runner=["never-run"], transport=transport([]))
    assert rows[0]["outcome"] == "not_run" and "TAVILY_API_KEY" in rows[0]["error"]


def test_a_private_question_never_runs_hybrid_or_reaches_tavily(tmp_path, monkeypatch):
    """A question without public = true counts as private: no Gemini, no Tavily fallback."""
    from assistant import evaluate
    monkeypatch.setenv("TEST_GEMINI_KEY", "gemini-test-key")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-key")
    calls = []
    def fake_research(settings, text, log, **options):
        calls.append(options)
        raise RuntimeError("stop here")
    monkeypatch.setattr(evaluate, "run_research", fake_research)
    question = Question(id="secret", text="q")
    _, rows = run_eval(settings_for(tmp_path), [question], ["local", "hybrid"], runner=["never-run"],
                       transport=transport([]), runs=1)
    assert [r["mode"] for r in rows] == ["local"]
    assert [(c["public"], c["public_search"]) for c in calls] == [(False, False)]


def test_the_diagnostic_modes_split_writer_from_search():
    from assistant.evaluate import MODES
    assert MODES["local-tavily"] == (None, "tavily", True)
    assert MODES["hybrid-local"] == ("gemini", "searxng", True)


@pytest.mark.parametrize("mode, tier, search", [("local-tavily", "local", "tavily"), ("hybrid-local", "gemini", "searxng")])
def test_diagnostic_modes_pass_their_tier_and_search_and_skip_private_questions(tmp_path, monkeypatch, mode, tier, search):
    from assistant import evaluate
    calls = []
    def fake_research(settings, text, log, **options):
        calls.append(options)
        raise RuntimeError("stop here")
    monkeypatch.setattr(evaluate, "run_research", fake_research)
    questions = [Question(id="pub", text="q", public=True), Question(id="priv", text="q")]
    _, rows = run_eval(settings_for(tmp_path), questions, [mode], runner=["never-run"], transport=transport([]),
                       runs=1, candidate_tier="local", reload=False)
    assert [r["question"] for r in rows] == ["pub"]
    assert [(c["tier"], c["search"], c["public"]) for c in calls] == [(tier, search, True)]


def test_shipped_questions_load():
    questions = load_questions(ROOT / "evals" / "research_questions.toml")
    assert len(questions) == 5 and all(q.expect for q in questions)
    assert all(q.public for q in questions)   # all five are public; hybrid mode needs that


def test_model_is_reloaded_before_each_question(tmp_path, monkeypatch):
    from assistant.evaluate import reload_model
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    settings = settings_for(tmp_path)
    settings.tiers["local"].lms_key = "gemma-4-e4b-it-qat"
    reloads, calls = [], []
    questions = [Question(id="a", text="a"), Question(id="b", text="b")]
    run_eval(settings, questions, ["hybrid"], reload=True, runner=["never-run"], transport=transport([]),
             reloader=lambda s, tier: reloads.append(tier))
    assert reloads == [None, None, None, None]   # before each run of each question

    reload_model(settings, run=lambda cmd, **kw: calls.append(cmd[1:]))
    assert calls == [["unload", "--all"], ["load", "gemma-4-e4b-it-qat", "--context-length", "32768",
                                           "--gpu", "max", "--identifier", "gemma", "-y"]]



def test_reload_under_llama_swap_asks_it_to_unload(tmp_path):
    from assistant.evaluate import reload_model
    settings = settings_for(tmp_path)
    settings.model_server = "llama-swap"
    settings.tiers["local"].base_url = "http://127.0.0.1:1234/v1"
    posts = []

    def post(url, **kw):
        posts.append(url)
        return httpx.Response(404 if url.endswith("/api/models/unload") else 200, request=httpx.Request("POST", url))

    reload_model(settings, run=lambda *a, **kw: posts.append("lms called"), post=post)
    assert posts == ["http://127.0.0.1:1234/api/models/unload", "http://127.0.0.1:1234/unload"]


def test_shipped_llama_swap_config_serves_the_local_tiers():
    import re
    from assistant.config import load_settings
    settings = load_settings(ROOT / "assistant.toml")
    config = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    served = set(re.findall(r'^  "([^"]+)":\n    cmd:', config, flags=re.M))
    wanted = {t.model for t in settings.tiers.values() if t.kind == "local"} | {settings.research.embed_model}
    assert wanted <= served
    assert "-cram 0" in config and "-np 1" in config and "--no-mmproj" in config

FLAGGED_LDR = FAKE_LDR.replace('" ".join(claims)',
                               '"Python 3.15 adds lazy imports [1]. It also adds flying cars for every programmer [1]."')


def flagged_transport():
    def handler(request):
        if request.url.host == "localhost" and json.loads(request.content).get("logprobs"):
            return decider_reply(request)
        if request.url.host == "localhost":
            prompt = json.loads(request.content)["messages"][0]["content"]
            if "failed a citation check" in prompt:
                answer = {"action": "remove", "sentence": ""}
            elif "flying cars" in prompt:
                answer = {"verdict": "unsupported", "quote": "", "reason": "not stated"}
            elif "Claim:" in prompt:
                answer = {"verdict": "supported", "quote": "Python 3.15 adds lazy imports."}
            else:
                answer = "research step"
            content = answer if isinstance(answer, str) else json.dumps(answer)
            return httpx.Response(200, content=fake_model.sse({"content": content}))
        return httpx.Response(200, text="<p>Python 3.15 adds lazy imports.</p>", headers={"content-type": "text/html"})
    return httpx.MockTransport(handler)


def test_eval_scores_the_repaired_report_and_fails_one_that_lost_too_much(tmp_path):
    script = tmp_path / "fake_ldr.py"
    script.write_text(FLAGGED_LDR, encoding="utf-8")
    question = Question(id="py", text="What is new?", expect=[["flying cars"], ["lazy imports"]])
    out_dir, (row,) = run_eval(settings_for(tmp_path), [question], ["local"],
                               runner=[sys.executable, str(script)], transport=flagged_transport(), runs=1)

    assert (row["accuracy_before"], row["accuracy"]) == (0.5, 1.0)
    assert (row["claims_before"], row["claims"], row["removed"]) == (2, 1, 1)
    assert (row["facts_before"], row["facts"]) == (1.0, 0.5)
    assert row["removed_share"] == 0.5 and row["gate"] == "fail"   # clean, but half the report is gone
    assert row["gate_failures"] == "few_claims accuracy_before changed_share facts"
    assert "mean claims removed 50%" in (out_dir / "summary.md").read_text(encoding="utf-8")


def test_each_question_runs_twice_codex_only_where_marked_and_ram_is_logged(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_GEMINI_KEY", "gemini-test-key")
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    questions = [Question(id="plain", text="q", expect=[["lazy imports"]]),
                 Question(id="paper", text="q", expect=[["lazy imports"]], codex=True)]
    out_dir, rows = run_eval(settings_for(tmp_path), questions, ["local", "codex"],
                             runner=[sys.executable, str(script)], transport=transport([]), ram_interval_s=60)
    assert [(r["question"], r["mode"], r["run"]) for r in rows] == [
        ("plain", "local", 1), ("plain", "local", 2),
        ("paper", "local", 1), ("paper", "codex", 1), ("paper", "local", 2), ("paper", "codex", 2)]
    assert rows[0]["gate"] == "pass" and rows[0]["min_free_ram_mb"] > 0
    assert rows[3]["outcome"] == "not_run"     # no codex index in the test settings
    ram = (out_dir / "ram.csv").read_text(encoding="utf-8").splitlines()
    assert ram[0].startswith("at_s,label,ram_available_mb") and len(ram) >= 3
    summary = (out_dir / "summary.md").read_text(encoding="utf-8")
    assert "Questions that passed on every run: 2 of 2." in summary and "Lowest free RAM" in summary


def test_a_clean_report_missing_expected_facts_fails_the_gate(tmp_path):
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    question = Question(id="py", text="q", expect=[["lazy imports"], ["UTF-8"]])   # half the facts
    _, (row,) = run_eval(settings_for(tmp_path), [question], ["local"],
                         runner=[sys.executable, str(script)], transport=transport([]), runs=1)
    assert (row["coverage"], row["accuracy"], row["facts"], row["gate"]) == (1.0, 1.0, 0.5, "fail")


def test_facts_count_only_in_the_report_body_not_the_title_or_sources():
    question = Question(id="gguf", text="What do Q4_K_M and Q8_0 mean?", expect=[["Q4_K_M"], ["Q8_0"], ["perplexity"]])
    report = ("# What do Q4_K_M and Q8_0 mean?\n\nLower bits raise perplexity [1].\n\n"
              "## Sources\n\n[1] Q4_K_M vs Q8_0 explained https://example.org\n")
    assert report_body(report).strip() == "Lower bits raise perplexity [1]."
    assert question.facts_found(report) == 0.333


def test_rescore_counts_facts_again_on_the_body_and_reapplies_the_gate(tmp_path):
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    settings = settings_for(tmp_path)
    question = Question(id="py", text="Does Python 3.15 add lazy imports?", expect=[["3.15"], ["lazy import"]])
    out_dir, (row,) = run_eval(settings, [question], ["local"], runner=[sys.executable, str(script)],
                               transport=transport([]), runs=1)
    assert row["gate"] == "pass"
    # "lazy import" is now only in the title, as with gguf-quants in the 2026-11-14 eval review
    report = settings.runs_dir / row["run_id"] / "report.md"
    report.write_text(report.read_text(encoding="utf-8").replace("adds lazy imports", "adds things"), encoding="utf-8")
    (new,) = rescore(out_dir, [question])
    assert (new["gate"], new["gate_body"], new["gate_new"], new["facts_new"]) == ("pass", "fail", "fail", 0.5)
    assert new["gate_failures"] == "facts"
    assert "of 1, 1 passed as run, 0 with body-only facts, 0 under the current gate" in \
        (out_dir / "rescore.md").read_text(encoding="utf-8")


def test_eval_writes_a_manifest_without_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_GEMINI_KEY", "gemini-test-key")
    gguf = tmp_path / "gemma.gguf"
    gguf.write_bytes(b"GGUF" + bytes(100))
    monkeypatch.setenv("GEMMA_GGUF", str(gguf))
    monkeypatch.delenv("QWEN_GGUF", raising=False)
    monkeypatch.delenv("NOMIC_GGUF", raising=False)
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    questions = ROOT / "evals" / "research_questions.toml"
    out_dir, _ = run_eval(settings_for(tmp_path), [Question(id="py", text="q")], ["local"],
                          runner=[sys.executable, str(script)], transport=transport([]), runs=1,
                          questions_path=questions)
    text = (out_dir / "manifest.json").read_text(encoding="utf-8")
    manifest = json.loads(text)
    assert manifest["questions"] == ["py"] and manifest["modes"] == ["local"] and manifest["runs"] == 1
    assert manifest["tiers"]["gemini"]["model"] == "gemini-2.5-flash"
    assert manifest["gguf"]["GEMMA_GGUF"]["bytes"] == 104 and len(manifest["gguf"]["GEMMA_GGUF"]["sha256"]) == 64
    assert len(manifest["questions_file"]["sha256"]) == 64 and "search_cache_version" in manifest
    assert "gemini-test-key" not in text


def test_facts_match_whole_words_only():
    question = Question(id="aws", text="q", expect=[["security"], ["lazy import"]])
    assert question.facts_found("# q\n\nInsecurity grows. Lazy imports help [1].") == 0.5
    assert question.facts_found("# q\n\nInsecurity grows. Lazy imports help [1].", exact=False) == 1.0


def summary_of(claims, accuracy, unchecked=0, coverage=1.0, dangling=0):
    return {"claims": claims, "citation_coverage": coverage, "citation_accuracy": accuracy,
            "unchecked": unchecked, "dangling_citations": dangling}


def test_gate_fails_unchecked_few_claims_low_accuracy_before_and_too_many_changes():
    from assistant.evaluate import gate_failures
    clean = summary_of(20, 1.0)
    assert gate_failures(clean, summary_of(20, 0.9), removed=1, rewritten=1, facts=1.0) == []
    assert gate_failures(summary_of(20, 1.0, unchecked=1), summary_of(20, 0.9), removed=0, rewritten=0,
                         facts=1.0) == ["unchecked"]
    assert gate_failures(summary_of(5, 1.0), summary_of(5, 1.0), removed=0, rewritten=0, facts=1.0) == ["few_claims"]
    assert gate_failures(clean, summary_of(20, 0.69), removed=0, rewritten=0, facts=1.0) == ["accuracy_before"]
    # rewrites count: 2 removed + 2 rewritten of 20 is 20%, over the 15% share cap
    assert gate_failures(clean, summary_of(20, 0.9), removed=2, rewritten=2, facts=1.0) == ["changed_share"]
    # a long report: 6 of 65 is 9%, under the share cap but over the count cap
    assert gate_failures(summary_of(59, 1.0), summary_of(65, 0.9), removed=6, rewritten=0, facts=1.0) == ["changed_count"]


def test_heldout_questions_load_and_are_new():
    heldout = load_questions(ROOT / "evals" / "heldout_questions.toml")
    tuned = load_questions(ROOT / "evals" / "research_questions.toml")
    assert len(heldout) == 20 and len({q.id for q in heldout}) == 20
    assert not {q.id for q in heldout} & {q.id for q in tuned}
    assert all(q.public and not q.codex and len(q.expect) >= 3 for q in heldout)


def test_claim_sample_draws_passed_and_removed_claims_and_scores_labels(tmp_path):
    import csv as csv_module
    from assistant import claim_sample
    script = tmp_path / "fake_ldr.py"
    script.write_text(FLAGGED_LDR, encoding="utf-8")
    question = Question(id="py", text="q")
    out_dir, (row,) = run_eval(settings_for(tmp_path), [question], ["local"],
                               runner=[sys.executable, str(script)], transport=flagged_transport(), runs=1)
    out = tmp_path / "sample.csv"
    rows = claim_sample.sample([out_dir], out, n_passed=5, n_removed=5)
    assert sorted(r["group"] for r in rows) == ["passed", "removed"]
    removed = next(r for r in rows if r["group"] == "removed")
    assert "flying cars" in removed["claim"] and "[1] What's new <https://docs.python.org" in removed["sources"]

    with out.open(encoding="utf-8") as handle:
        labelled = list(csv_module.DictReader(handle))
    for r in labelled:
        r["label"], r["labeller"] = ("true" if r["group"] == "passed" else "false"), "test"
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv_module.DictWriter(handle, fieldnames=claim_sample.FIELDS)
        writer.writeheader()
        writer.writerows(labelled)
    result = claim_sample.score(out)
    assert (result["passed"]["wrong"], result["passed"]["labelled"]) == (0, 1)
    assert (result["removed"]["wrong"], result["removed"]["labelled"]) == (0, 1)
    assert "False passes" in claim_sample.score_markdown(result)


def model_transport(models: list):
    """transport() that also records the model each local model request names."""
    inner = transport([])

    def handler(request):
        if request.url.host == "localhost":
            body = json.loads(request.content)
            models.append(("decide" if body.get("logprobs") else "chat", body["model"]))
        return inner.handle_request(request)
    return httpx.MockTransport(handler)


def test_candidate_tier_used_for_writer_and_checker(tmp_path):
    settings = settings_for(tmp_path)
    settings.tiers["cand"] = Tier(name="cand", kind="local", base_url="http://localhost/v1", model="cand")
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    models = []
    question = Question(id="py", text="What is new in Python 3.15?", expect=[["lazy import"]])
    _, (row,) = run_eval(settings, [question], ["local"], runner=[sys.executable, str(script)],
                         transport=model_transport(models), runs=1, candidate_tier="cand")
    assert row["outcome"] == "ok" and row["gate"] == "pass"
    # the proxy call from the writer, the six claim checks and the decider's second opinions
    assert {kind for kind, _ in models} == {"chat", "decide"} and len(models) > 7
    assert {model for _, model in models} == {"cand"}


def test_candidate_tier_does_not_take_over_an_explicit_verify_tier(tmp_path):
    settings = settings_for(tmp_path)
    settings.tiers["cand"] = Tier(name="cand", kind="local", base_url="http://localhost/v1", model="cand")
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    models = []
    run_eval(settings, [Question(id="py", text="q")], ["local"], runner=[sys.executable, str(script)],
             transport=model_transport(models), runs=1, candidate_tier="cand", verify_tier="local")
    assert models[0] == ("chat", "cand") and {model for _, model in models[1:]} == {"gemma"}


def test_manifest_has_bench_block(tmp_path):
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    bench = {"version": 1, "split": "dev", "candidate": "gemma-e4b", "candidate_key": "abc-def-123",
             "candidate_gguf_sha256": "f" * 64}
    out_dir, _ = run_eval(settings_for(tmp_path), [Question(id="py", text="q")], ["local"],
                          runner=[sys.executable, str(script)], transport=transport([]), runs=1,
                          candidate_tier="local", bench=bench, eval_id="20261115-000000-abcdef")
    assert out_dir.name == "eval-20261115-000000-abcdef"
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["bench"] == bench
    plain, _ = run_eval(settings_for(tmp_path), [Question(id="py", text="q")], ["local"],
                        runner=[sys.executable, str(script)], transport=transport([]), runs=1)
    assert "bench" not in json.loads((plain / "manifest.json").read_text(encoding="utf-8"))


def _assigned_on_every_path(script: str, var: str) -> bool:
    """True when start_llama_swap.ps1 sets $env:<var> unconditionally (an unindented assignment), or
    in an `if (-not $env:<var>) { ... $env:<var> = ... }` block, so it is set whichever way the script goes."""
    import re
    if re.search(rf"^\$env:{var}\s*=", script, flags=re.M):
        return True
    guard = re.search(rf"^if \(-not \$env:{var}\) \{{(.*?)^\}}", script, flags=re.M | re.S)
    return bool(guard and re.search(rf"^\s+\$env:{var}\s*=\s*\S", guard.group(1), flags=re.M))


def test_every_env_macro_in_the_llama_swap_config_is_set_by_the_start_script():
    """llama-swap substitutes ${env.X} across the whole file and refuses to load the config when X is
    unset, so a missing REFEREE_GGUF would stop every model, not just the referee."""
    import re
    config = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    script = (ROOT / "scripts" / "start_llama_swap.ps1").read_text(encoding="utf-8")
    used = set(re.findall(r"\$\{env\.([A-Z0-9_]+)\}", config))
    assert {"LLAMA_SERVER", "GEMMA_GGUF", "QWEN_GGUF", "NOMIC_GGUF", "REFEREE_GGUF"} <= used
    assert [var for var in sorted(used) if not _assigned_on_every_path(script, var)] == []


def test_the_referee_placeholder_is_a_non_empty_path():
    """An empty string would delete the variable in PowerShell; the placeholder must be a path."""
    import re
    script = (ROOT / "scripts" / "start_llama_swap.ps1").read_text(encoding="utf-8")
    guard = re.search(r"^if \(-not \$env:REFEREE_GGUF\) \{(.*?)^\}", script, flags=re.M | re.S)
    assert guard, "the script must give REFEREE_GGUF a placeholder when it is unset"
    (value,) = re.findall(r"^\s+\$env:REFEREE_GGUF\s*=\s*(.+)$", guard.group(1), flags=re.M)
    assert value.strip() not in ('""', "''", "$null") and ".gguf" in value


@pytest.fixture
def stub_manifest(monkeypatch):
    """The manifest probes the tier's server and hashes the GGUF files; either can stall a stubbed eval."""
    monkeypatch.setattr("assistant.manifest._fetch_props", lambda url: {})
    monkeypatch.setattr("assistant.manifest.gguf_files", lambda env, hash_files: {})   # no multi-GB hashing


def _stub_row(question, mode, claims, check_errors):
    """A finished run with the numbers summary.md needs, and these claim and check-error counts."""
    return {"question": question.id, "mode": mode, "outcome": "ok", "claims_before": claims,
            "check_errors": check_errors, "gate": "pass", "coverage": 1.0, "accuracy": 1.0,
            "coverage_before": 1.0, "accuracy_before": 1.0, "facts": 1.0, "facts_before": 1.0,
            "removed_share": 0}


def _stub_rows(monkeypatch, errors_by_mode: dict):
    """Make every run 10 claims with the mode's number of check errors."""
    monkeypatch.setattr("assistant.evaluate._one", lambda settings, question, mode, *a, **k:
                        _stub_row(question, mode, 10, errors_by_mode[mode]))


def test_eval_aborts_above_two_percent(tmp_path, monkeypatch, stub_manifest):
    from assistant.evaluate import EvalAborted
    _stub_rows(monkeypatch, {"local": 1})   # 1 in 10 claims is 10%
    with pytest.raises(EvalAborted, match="1 of 10 claims"):
        run_eval(settings_for(tmp_path), [Question(id="q", text="q")], ["local"], runs=1, ram_interval_s=60)
    # 1 error in 100 claims is under the limit
    monkeypatch.setattr("assistant.evaluate._one", lambda settings, question, mode, *a, **k:
                        _stub_row(question, mode, 100, 1 if question.id == "q0" else 0))
    questions = [Question(id=f"q{i}", text="q") for i in range(2)]
    run_eval(settings_for(tmp_path), questions, ["local"], runs=1, ram_interval_s=60)


def test_hybrid_check_errors_do_not_abort_a_candidate_eval(tmp_path, monkeypatch, stub_manifest):
    from assistant.evaluate import EvalAborted
    settings = settings_for(tmp_path)
    settings.tiers["cand"] = Tier(name="cand", kind="local", base_url="http://localhost/v1", model="cand")
    _stub_rows(monkeypatch, {"local": 0, "hybrid": 5})
    question = Question(id="q", text="q", public=True)
    run_eval(settings, [question], ["local", "hybrid"], runs=1, ram_interval_s=60, candidate_tier="cand")
    with pytest.raises(EvalAborted):   # without a candidate every row counts
        run_eval(settings, [question], ["local", "hybrid"], runs=1, ram_interval_s=60)


def test_a_repair_failed_run_still_counts_its_check_errors(tmp_path, monkeypatch, stub_manifest):
    from types import SimpleNamespace
    from assistant import evaluate
    from assistant.evaluate import EvalAborted
    from assistant.repair import RepairError
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "report.md").write_text("# q\n", encoding="utf-8")
    found = SimpleNamespace(summary="s", sources=[1], tavily_sources=0, layer_sources={}, error=None,
                            run_dir=run_dir, report_path=run_dir / "report.md")
    monkeypatch.setattr(evaluate, "run_research", lambda *a, **k: found)
    monkeypatch.setattr(evaluate, "verify_run", lambda *a, **k: SimpleNamespace(
        summary=lambda: {"claims": 10, "check_errors": 10}))

    def fail(*a, **k):
        raise RepairError("nothing to repair")
    monkeypatch.setattr(evaluate, "repair_run", fail)
    with pytest.raises(EvalAborted, match="10 of 10 claims"):
        run_eval(settings_for(tmp_path), [Question(id="q", text="q")], ["local"], runs=1, ram_interval_s=60)


def test_abort_waits_for_100_claims_mid_eval_but_not_at_the_end(tmp_path, monkeypatch, stub_manifest):
    from assistant.evaluate import EvalAborted, _abort_on_check_errors
    rows = [_stub_row(Question(id="q", text="q"), "local", 40, 1)]   # 2.5% of 40 claims
    _abort_on_check_errors(rows, False)   # too few claims to judge mid-eval
    with pytest.raises(EvalAborted):
        _abort_on_check_errors(rows, False, final=True)
    with pytest.raises(EvalAborted):   # 3 in 100 is over the limit even mid-eval
        _abort_on_check_errors([_stub_row(Question(id="q", text="q"), "local", 100, 3)], False)


def test_summary_counts_searches(tmp_path):
    from assistant.evaluate import search_counts
    log = RunLog(tmp_path, task="counts")
    log.step("search", query="a", hits=4, sources=[{"source": "kiwix_wikipedia", "hits": 4}])
    tavily = lambda outcome, hits: {"source": "tavily", "outcome": outcome, "hits": hits, "reason": "thin"}
    log.step("search", query="b", hits=5, sources=[{"source": "github", "hits": 1}, tavily("ok", 4)])
    log.step("search", query="c", hits=0, sources=[])
    log.step("search", query="d", hits=2, sources=[])
    log.step("search", query="e", hits=2, sources=[tavily("error: HTTPStatusError: 429", 0)])
    log.step("search", query="f", hits=2, sources=[tavily("empty", 0)])
    log.step("search", query="g", hits=2, sources=[tavily("ok", 0)])   # only pages the router already had
    log.step("model", purpose="proxy")
    assert search_counts(log) == {"searches": 7, "fallback_searches": 1, "empty_searches": 1, "tavily_failed": 1}


def test_the_new_summary_columns_come_last():
    from assistant.evaluate import FIELDS
    assert FIELDS[-3:] == ("matcher_version", "tavily_failed", "writer_tier")


def test_the_writer_is_the_tier_of_the_last_research_call_that_answered(tmp_path):
    from assistant.evaluate import _tokens, report_writer
    log = RunLog(tmp_path, task="writer")
    assert report_writer(log) == ""

    def call(tier, answer="text", purpose="proxy", outcome="ok"):
        log.step("model", tier=tier, tier_kind="cloud" if tier == "gemini" else "local", purpose=purpose,
                 outcome=outcome, answer=answer, prompt_tokens=1, completion_tokens=1)
    call("gemini", "", outcome="error")
    call("local", purpose="proxy (fallback from gemini)")   # one search query, not the report
    call("gemini", "the report")
    call("local", purpose="verify")
    call("local", purpose="repair")
    assert report_writer(log) == "gemini" and _tokens(log)["local_tokens"] == 2
    call("gemini", "", outcome="error")
    call("local", "the report", purpose="proxy (fallback from gemini)")
    call("local", "", purpose="proxy")
    assert report_writer(log) == "local"


def test_a_hybrid_report_the_fallback_wrote_is_recorded_as_local(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_GEMINI_KEY", "gemini-test-key")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-key")
    script = tmp_path / "fake_ldr.py"
    script.write_text(FAKE_LDR, encoding="utf-8")
    usual = transport([])

    def cloud_down(request):
        return httpx.Response(429, text="quota") if request.url.host == "cloud" else usual.handle_request(request)
    out_dir, (row,) = run_eval(settings_for(tmp_path), [Question(id="py", text="q", public=True)], ["hybrid"],
                               runner=[sys.executable, str(script)], transport=httpx.MockTransport(cloud_down), runs=1)
    assert row["outcome"] == "ok" and row["writer_tier"] == "local" and row["local_tokens"] > 0
    with (out_dir / "summary.csv").open(encoding="utf-8") as handle:
        assert next(csv.DictReader(handle))["writer_tier"] == "local"


def test_dead_search_abort():
    from assistant.evaluate import EvalAborted, _abort_on_dead_search
    with pytest.raises(EvalAborted, match="6 of 10"):
        _abort_on_dead_search([{"searches": 4, "empty_searches": 3}, {"searches": 6, "empty_searches": 3}])
    _abort_on_dead_search([{"searches": 10, "empty_searches": 5}])
    _abort_on_dead_search([{"searches": 9, "empty_searches": 9}])
    _abort_on_dead_search([{}])


def test_summary_shows_the_fallback_share_per_mode():
    from assistant.evaluate import summary_markdown
    row = {**_stub_row(Question(id="q", text="q"), "local", 10, 0), "searches": 12, "fallback_searches": 3, "empty_searches": 1}
    old = _stub_row(Question(id="q", text="q"), "codex", 10, 0)   # no search counts: no line
    text = summary_markdown([row, old])
    assert "Tavily topped up 3 of 12 searches; 1 of 12 came back empty." in text
    assert text.count("topped up") == 1 and "failed" not in text.split("Tavily topped up")[1]
    text = summary_markdown([{**row, "tavily_failed": 2}])
    assert "1 of 12 came back empty. 2 Tavily calls failed and added nothing." in text


def test_manifest_gets_calls_seed_and_draft_lines_also_when_the_eval_aborts(tmp_path, monkeypatch, stub_manifest):
    from assistant.evaluate import EvalAborted
    from assistant.runlog import RunLog
    monkeypatch.setattr("assistant.manifest.server_draft_lines", lambda base_url, fetch=None: ["mtp on"])
    settings = settings_for(tmp_path)
    settings.seed = 20261221
    logs = []

    def fake_one(settings, question, mode, *a, **k):
        log = RunLog(settings.runs_dir)
        log.step("model", tier="local", sent={"temperature": 0.0, "max_tokens": 9, "extra_body": {}, "seed": 20261221,
                                              "step": "check"}, draft_n=10, draft_n_accepted=8)
        logs.append(log.path)
        return {**_stub_row(question, mode, 10, 1), "run_id": log.run_id}
    monkeypatch.setattr("assistant.evaluate._one", fake_one)
    with pytest.raises(EvalAborted):
        run_eval(settings, [Question(id="q", text="q")], ["local"], runs=1, ram_interval_s=60, candidate_tier="local")
    (out_dir,) = settings.runs_dir.glob("eval-*")
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["seed"] == 20261221 and manifest["server"]["draft_lines"] == ["mtp on"]
    assert manifest["calls"]["local/check"]["calls"] == 1 and manifest["calls"]["local/check"]["acceptance"] == 0.8
