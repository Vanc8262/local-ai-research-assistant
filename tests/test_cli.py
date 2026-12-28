"""Exit codes of the command line, run through `assistant.__main__.main` with mock servers."""
import re
import json
from types import SimpleNamespace

import httpx
import pytest

import fake_model
from assistant import __main__ as cli
from assistant import vault
from assistant.cards import load_cards
from assistant.gateway import Gateway
from assistant.verify import CAVEAT, failures
from test_vault import gguf, hub

CONFIG = """
[assistant]
default_tier = "local"
runs_dir = "{runs}"

[tiers.local]
kind = "local"
base_url = "http://127.0.0.1:1234/v1"
model = "gemma"
"""
REPORT = """# Lazy imports

Python 3.15 adds lazy imports through the new lazy keyword [1].

## Sources

[1] Codex chunk
"""
SOURCES = [{"index": "1", "title": "Codex chunk", "link": "file:///codex/python.pdf#page=3",
            "full_content": "Python 3.15 introduces lazy imports: the new lazy keyword defers loading a module."}]


class NoDecider:
    """Stands in for the decider, which asks for logprobs; it never overrules a verdict."""

    def __init__(self, *args, **kwargs):
        pass

    def ask(self, *args, **kwargs):
        return SimpleNamespace(error="no decider in this test")

    def close(self):
        pass


def model(answer: str | None):
    """A local model that gives `answer`, or is down (HTTP 503) when it is None."""
    def handler(request):
        if answer is None:
            return httpx.Response(503, text="model not loaded")
        return httpx.Response(200, content=fake_model.sse({"content": answer}))
    return httpx.MockTransport(handler)


SUPPORTED = json.dumps({"verdict": "supported", "quote": "the new lazy keyword defers loading a module",
                        "reason": "stated"})


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Writes the config and one research run, and returns a function that runs the CLI on it
    with the given mock model."""
    runs = tmp_path / "runs"
    run_dir = runs / "r1"
    run_dir.mkdir(parents=True)
    (run_dir / "report.md").write_text(REPORT, encoding="utf-8")
    (run_dir / "sources.json").write_text(json.dumps(SOURCES), encoding="utf-8")
    config = tmp_path / "assistant.toml"
    config.write_text(CONFIG.format(runs=runs.as_posix()), encoding="utf-8")
    monkeypatch.setattr(cli, "Decider", NoDecider)
    monkeypatch.setattr(cli, "reload_model", lambda settings, tier=None: None)   # no lms or llama-swap here

    def go(answer, *argv):
        transport = model(answer)
        monkeypatch.setattr(cli, "Gateway", lambda settings, log: Gateway(settings, log, transport=transport))
        return cli.main(["--config", str(config), *argv])
    go.run_dir = run_dir
    return go


def test_verify_passes_when_every_claim_is_supported(run, capsys):
    assert run(SUPPORTED, "verify", str(run.run_dir)) == 0
    out = capsys.readouterr().out
    assert "Citation check: pass" in out and CAVEAT in out


def test_verify_fails_when_the_model_is_down(run, capsys):
    """Every claim is unchecked, so nothing was shown; this used to exit 0."""
    assert run(None, "verify", str(run.run_dir)) == 1
    assert "1 unchecked" in capsys.readouterr().out


def test_verify_fails_on_a_partial_claim(run):
    partial = json.dumps({"verdict": "partial", "quote": "", "reason": "only part"})
    assert run(partial, "verify", str(run.run_dir)) == 1


def test_verify_fails_a_report_with_no_claims(run, capsys):
    (run.run_dir / "report.md").write_text("# Empty\n\n## Sources\n", encoding="utf-8")
    assert run(SUPPORTED, "verify", str(run.run_dir)) == 1
    assert "no claims to check" in capsys.readouterr().out


def test_verification_md_carries_the_caveat(run):
    run(SUPPORTED, "verify", str(run.run_dir))
    assert CAVEAT in (run.run_dir / "verification.md").read_text(encoding="utf-8")


def test_failures_names_each_reason():
    summary = {"claims": 4, "uncited": 1, "unsupported": 0, "partial": 2, "unchecked": 1, "dangling_citations": 0}
    assert failures(summary) == ["1 uncited", "2 partial", "1 unchecked"]
    assert failures({**summary, "uncited": 0, "partial": 0, "unchecked": 0}) == []


def test_repair_passes_a_report_that_needs_nothing(run, capsys):
    assert run(SUPPORTED, "repair", str(run.run_dir)) == 0
    assert "Citation check: pass" in capsys.readouterr().out


def test_repair_stops_with_the_report_unchanged_when_the_model_is_down(run, capsys):
    assert run(None, "repair", str(run.run_dir)) == 1
    assert "repair stopped, report unchanged" in capsys.readouterr().out
    assert (run.run_dir / "report.md").read_text(encoding="utf-8") == REPORT


def test_repair_puts_the_report_back_when_the_reload_fails_too(run, monkeypatch, capsys):
    """With llama-swap down, the reload after a failed call raises; that must not leave a half-repaired report."""
    def down(settings, tier=None):
        raise httpx.ConnectError("connection refused")
    monkeypatch.setattr(cli, "reload_model", down)
    assert run(None, "repair", str(run.run_dir)) == 1
    assert "reloading the model failed" in capsys.readouterr().out
    assert (run.run_dir / "report.md").read_text(encoding="utf-8") == REPORT


def test_repair_that_removes_every_claim_fails(run, capsys):
    unsupported = json.dumps({"verdict": "unsupported", "quote": "", "reason": "not stated"})
    assert run(unsupported, "repair", str(run.run_dir)) == 1
    assert "no claims to check" in capsys.readouterr().out


def test_verify_and_repair_need_a_report(run, tmp_path, capsys):
    assert run(SUPPORTED, "verify", str(tmp_path / "nowhere")) == 1
    assert run(SUPPORTED, "repair", "no-such-run") == 1
    assert capsys.readouterr().out.count("no report.md") == 2


@pytest.mark.parametrize("flag", ["--verify", "--repair"])
@pytest.mark.parametrize("answer, code", [(SUPPORTED, 0), (None, 1)])
def test_research_with_a_check_exits_by_the_check(run, monkeypatch, flag, answer, code):
    from assistant.research import ResearchResult

    def fake_research(settings, question, log, **options):
        assert options["public"] is False   # research --verify runs private unless --public
        result = ResearchResult(run_dir=run.run_dir, summary="Lazy imports [1]", sources=SOURCES)
        return result
    monkeypatch.setattr(cli, "run_research", fake_research)
    assert run(answer, "research", flag, "What is new in Python 3.15?") == code


def test_research_without_a_report_fails(run, monkeypatch):
    from assistant.research import ResearchResult
    monkeypatch.setattr(cli, "run_research", lambda settings, question, log, **options:
                        ResearchResult(run_dir=run.run_dir, error="LDR exited 1"))
    assert run(SUPPORTED, "research", "q") == 1


@pytest.mark.parametrize("rows, code", [([{"gate": "pass"}, {"gate": "pass"}], 0),
                                        ([{"gate": "pass"}, {"gate": "fail"}], 1),
                                        ([{"outcome": "not_run"}], 1),
                                        ([], 1)])
def test_eval_exits_0_only_when_every_run_passes(run, monkeypatch, tmp_path, rows, code):
    questions = tmp_path / "questions.toml"
    questions.write_text('[[question]]\nid = "q"\ntext = "q"\npublic = true\n', encoding="utf-8")
    out = tmp_path / "eval-out"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text("# summary\n", encoding="utf-8")
    monkeypatch.setattr(cli, "run_eval", lambda *args, **kwargs: (out, rows))
    assert run(SUPPORTED, "eval", "--questions", str(questions), "--mode", "local") == code


@pytest.mark.parametrize("rows, code", [([{"run_id": "r1", "complete": True}], 0),
                                    ([{"run_id": "r1", "complete": True}, {"run_id": "r2", "complete": False}], 1),
                                    ([], 1)])
def test_cli_referee_exit_codes(run, monkeypatch, tmp_path, rows, code):
    eval_dir = tmp_path / "runs" / "eval-1"
    eval_dir.mkdir()
    (eval_dir / "summary.csv").write_text("question,run_id,outcome\n", encoding="utf-8")
    (eval_dir / "referee.md").write_text("# referee\n", encoding="utf-8")
    seen = {}

    def fake_score(eval_dir, spec, settings, gateway, **kwargs):
        seen["tier"] = spec.referee.tier
        return rows
    monkeypatch.setattr(cli, "score_eval", fake_score)
    assert run(SUPPORTED, "referee", str(eval_dir), "--bench", "evals/bench_v1.toml") == code
    assert seen["tier"] == "referee-minicheck"


def test_cli_referee_pin_error_exits_1(run, monkeypatch, tmp_path, capsys):
    eval_dir = tmp_path / "runs" / "eval-1"
    eval_dir.mkdir()
    (eval_dir / "summary.csv").write_text("question,run_id,outcome\n", encoding="utf-8")
    monkeypatch.delenv("MINICHECK_GGUF", raising=False)
    assert run(SUPPORTED, "referee", str(eval_dir), "--bench", "evals/bench_v1.toml") == 1
    assert "MINICHECK_GGUF" in capsys.readouterr().out


def _labels(path, labels):
    path.write_text("pair_id,label\n" + "".join(f"{k},{v}\n" for k, v in labels.items()), encoding="utf-8")
    return str(path)


@pytest.mark.parametrize("flips, code", [(3, 0), (4, 1)])
def test_cli_calibrate_agree_exit_codes(run, tmp_path, capsys, flips, code):
    ids = {f"p{i}": "supported" for i in range(25)}
    van = {k: ("not_supported" if i < flips else "supported") for i, k in enumerate(ids)}
    assert run(SUPPORTED, "referee", "calibrate", "agree", _labels(tmp_path / "c.csv", ids),
               _labels(tmp_path / "v.csv", van)) == code
    assert f"Van disagrees on {flips} of 25" in capsys.readouterr().out


def _unpinned_bench(tmp_path):
    """The real spec without the GGUF hash, so a stand-in file passes the pin check."""
    from pathlib import Path
    text = (Path(__file__).resolve().parent.parent / "evals" / "bench_v1.toml").read_text(encoding="utf-8")
    path = tmp_path / "bench_unpinned.toml"
    text = text.replace("frozen = true", "frozen = false")   # no pin, so not frozen
    path.write_text(re.sub(r'^sha256 = ".*"$', 'sha256 = ""', text, flags=re.M), encoding="utf-8")
    return path


def test_cli_calibrate_run_writes_report(run, monkeypatch, tmp_path, capsys):
    from pathlib import Path
    from assistant import calibration
    rows = ([{"label": "supported", "referee_verdict": "supported"}] * 19 + [{"label": "supported", "referee_verdict": "not_supported"}]
            + [{"label": "not_supported", "referee_verdict": "not_supported"}] * 9 + [{"label": "not_supported", "referee_verdict": "supported"}])
    monkeypatch.setattr(calibration, "judge_pairs", lambda *a, **k: rows)
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    gguf = tmp_path / "ref.gguf"
    gguf.write_bytes(b"gguf")
    monkeypatch.setenv("MINICHECK_GGUF", str(gguf))
    monkeypatch.setattr(cli, "served_model_path", lambda base_url, model: str(gguf))
    bench = _unpinned_bench(tmp_path)
    assert run(SUPPORTED, "referee", "calibrate", "run", "x.csv", "--bench", str(bench), "--tier", "local") == 0
    text = (tmp_path / "results" / "calibration_v1_local.md").read_text(encoding="utf-8")   # the tier judged
    assert cli.sha256_file(gguf) in text and "judgements that failed" in text
    assert "PASS" in text and "95% interval" in text and "not that every sentence is true" in text
    assert "PASS" in capsys.readouterr().out


def test_cli_calibrate_run_without_referee_file_judges_nothing(run, monkeypatch, tmp_path, capsys):
    from pathlib import Path
    from assistant import calibration
    called = []
    monkeypatch.setattr(calibration, "judge_pairs", lambda *a, **k: called.append(1) or [])
    monkeypatch.delenv("MINICHECK_GGUF", raising=False)
    bench = Path(__file__).resolve().parent.parent / "evals" / "bench_v1.toml"
    assert run(SUPPORTED, "referee", "calibrate", "run", "x.csv", "--bench", str(bench)) == 1
    assert not called and "MINICHECK_GGUF" in capsys.readouterr().out


def test_cli_calibrate_run_bad_label_exits_1(run, monkeypatch, tmp_path, capsys):
    from pathlib import Path
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)   # a stand-in repo with no holdout files: the holdout guard
    #                                                  (which reads the real results/) must not decide this test
    gguf = tmp_path / "ref.gguf"
    gguf.write_bytes(b"gguf")
    monkeypatch.setenv("MINICHECK_GGUF", str(gguf))
    csv_path = tmp_path / "l.csv"
    csv_path.write_text("pair_id,run_id,statement,index,label\np007,r1,s,1,suported\n", encoding="utf-8")
    monkeypatch.setattr(cli, "served_model_path", lambda base_url, model: str(gguf))
    bench = _unpinned_bench(tmp_path)
    assert run(SUPPORTED, "referee", "calibrate", "run", str(csv_path), "--bench", str(bench), "--tier", "local") == 1
    out = capsys.readouterr().out
    assert "p007" in out and "labels must be one of" in out and "holdout" not in out


# ---------- vault add and vault import by hand ----------

COMMIT = "c" * 40
EXISTING = "# keep me\r\n"


@pytest.fixture
def by_hand(tmp_path, monkeypatch):
    """A temp config, vault.toml and model_cards folder, and a fake Hugging Face."""
    config = tmp_path / "assistant.toml"
    config.write_text(CONFIG.format(runs=(tmp_path / "runs").as_posix()).replace(
        "[assistant]", f'[assistant]\nvault_dir = "{(tmp_path / "v").as_posix()}"'), encoding="utf-8")
    picks = tmp_path / "vault.toml"
    picks.write_bytes(EXISTING.encode())
    monkeypatch.setattr(cli, "REPO_ROOT", tmp_path)
    files = {"Model-Q4_K_M.gguf": gguf(), "Model-Q8_0.gguf": gguf(), "mmproj-Q4_K_M.gguf": gguf(),
             "LICENSE": b"Apache", "evil\x1b[2J.txt": b"x"}
    client = vault._client
    monkeypatch.setattr(vault, "_client", lambda transport=None: client(hub(files, license_="apa\x1bche")))

    def go(*argv):
        return cli.main(["--config", str(config), "vault", *argv, "--picks", str(picks)])
    go.picks, go.root, go.cards, go.files = picks, tmp_path / "v", tmp_path / "model_cards", files
    return go


def answer(monkeypatch, value, seen=None):
    def confirm(summary):
        if seen is not None:
            seen.append(summary)
        return value
    monkeypatch.setattr(vault, "confirm_pick", confirm)


ADD = ("add", "acme/My_Model-GGUF", "--why", "bench 1", "--include", "*Q4_K_M.gguf")


def test_cli_vault_add_declined_changes_nothing(by_hand, monkeypatch, capsys):
    monkeypatch.setattr(vault, "_repo_info", lambda client, repo, revision: {
        "sha": COMMIT, "siblings": [{"rfilename": "m.gguf", "size": 2_000_000_000}]})
    monkeypatch.setattr(vault, "sync", lambda *a, **k: pytest.fail("sync was called"))
    answer(monkeypatch, False)
    assert by_hand("add", "acme/m", "--why", "w") == 1
    assert by_hand.picks.read_bytes() == EXISTING.encode()
    assert not by_hand.root.exists() and not by_hand.cards.exists()
    assert "Nothing was added" in capsys.readouterr().out


def test_cli_vault_add_without_keyboard_changes_nothing(by_hand, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin.isatty", lambda: False, raising=False)
    assert by_hand(*ADD) == 1
    assert by_hand.picks.read_bytes() == EXISTING.encode() and not by_hand.root.exists()
    assert "needs you at the keyboard" in capsys.readouterr().out


def test_cli_vault_add_shows_what_it_stores_then_writes_a_card(by_hand, monkeypatch, capsys):
    seen = []
    answer(monkeypatch, True, seen)
    assert by_hand(*ADD) == 0
    (summary,) = seen
    stored = vault.read_manifest(by_hand.root)["models"]["acme/My_Model-GGUF"]["files"]
    assert set(stored) == {"Model-Q4_K_M.gguf", "mmproj-Q4_K_M.gguf", "LICENSE"}   # not the evil name
    for name in stored:
        assert name in summary
    assert "evil" not in summary
    assert "Model-Q8_0" not in summary and "apache" in summary and COMMIT[:1] in summary
    assert f"{sum(f['bytes'] for f in stored.values()) / 1e9:.2f} GB in all" in summary
    assert "\x1b" not in summary + capsys.readouterr().out

    (pick,) = vault.load_picks(by_hand.picks)
    assert (pick.name, pick.why, pick.include) == ("acme/My_Model-GGUF", "bench 1", ["*Q4_K_M.gguf"])
    assert by_hand.picks.read_bytes().startswith(EXISTING.encode())
    card = load_cards(by_hand.cards)["my-model"]
    assert (card.vault, card.file) == ("acme/My_Model-GGUF", "Model-Q4_K_M.gguf")

    before = by_hand.picks.read_bytes()
    assert by_hand(*ADD) == 1
    assert "already picked" in capsys.readouterr().out and len(seen) == 1
    assert by_hand.picks.read_bytes() == before


def test_cli_vault_add_never_overwrites_a_card(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    by_hand.cards.mkdir()
    (by_hand.cards / "my-model.toml").write_bytes(b"# mine\n")
    assert by_hand(*ADD) == 0
    assert (by_hand.cards / "my-model.toml").read_bytes() == b"# mine\n"
    assert "already exists" in capsys.readouterr().out


def test_cli_vault_add_without_a_top_level_gguf_writes_no_card(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    by_hand.files.clear()
    by_hand.files.update({"sub/m.gguf": gguf(), "mmproj-x.gguf": gguf()})
    assert by_hand("add", "acme/m", "--why", "w") == 0
    assert not by_hand.cards.exists() and "No model card" in capsys.readouterr().out


@pytest.mark.parametrize("argv, message", [
    (("add", "acme/m", "--why", "w", "--include", "*nope*"), "check include"),
    (("add", "acme/m"), "say why"),
    (("add", "acme/m", "--why", "a\nb"), "control character"),
    (("add", "acme/m?x", "--why", "w"), "letters, digits"),
    (("add", "--why", "w"), "one repo"),
    (("add", "acme/m", "--why", "w", "--license", "mit"), "--license"),
])
def test_cli_vault_add_refuses_before_asking(by_hand, monkeypatch, capsys, argv, message):
    monkeypatch.setattr(vault, "confirm_pick", lambda summary: pytest.fail("asked"))
    assert by_hand(*argv) == 1
    assert message in capsys.readouterr().out
    assert by_hand.picks.read_bytes() == EXISTING.encode()


def test_cli_vault_add_failed_download_keeps_the_pick(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)

    def fail(*args, **kwargs):
        raise vault.VaultError("cannot reach Hugging Face")
    monkeypatch.setattr(vault, "sync", fail)
    assert by_hand(*ADD) == 1
    assert [p.name for p in vault.load_picks(by_hand.picks)] == ["acme/My_Model-GGUF"]
    out = capsys.readouterr().out
    assert "cannot reach" in out and "vault sync --only acme/My_Model-GGUF" in out


def test_cli_vault_import(by_hand, monkeypatch, tmp_path, capsys):
    seen = []
    answer(monkeypatch, True, seen)
    source = tmp_path / "lm studio" / "gemma"
    source.mkdir(parents=True)
    (source / "gemma.gguf").write_bytes(gguf())
    (source / "stray.pt").write_bytes(b"x")
    argv = ("import", str(source), "--name", "google/gemma-GGUF", "--license", "apache-2.0", "--why", "w")
    assert by_hand(*argv) == 0
    assert "gemma.gguf" in seen[0] and "stray.pt" not in seen[0] and "apache-2.0" in seen[0]
    (pick,) = vault.load_picks(by_hand.picks)
    assert (pick.source, pick.path, pick.license) == ("import", source.resolve().as_posix(), "apache-2.0")
    assert load_cards(by_hand.cards)["gemma"].file == "gemma.gguf"


def test_cli_vault_import_refuses_a_folder_without_weights(by_hand, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(vault, "confirm_pick", lambda summary: pytest.fail("asked"))
    argv = ("--name", "a/b", "--license", "mit", "--why", "w")
    assert by_hand("import", str(tmp_path / "nowhere"), *argv) == 1
    assert by_hand("import", str(tmp_path), *argv) == 1
    assert by_hand.picks.read_bytes() == EXISTING.encode()
    out = capsys.readouterr().out
    assert "not a folder" in out
