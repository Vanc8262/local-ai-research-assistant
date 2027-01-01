"""Exit codes of the command line, run through `assistant.__main__.main` with mock servers."""
import re
import json
import os
import socket
import sqlite3
import sys
from types import SimpleNamespace

import httpx
import pytest

import fake_model
from assistant import __main__ as cli
from assistant import vault
from assistant.cards import load_cards
from assistant.chat.server import ServerError
from assistant.chat.store import StoreError
from assistant.gateway import Gateway
from assistant.verify import CAVEAT, failures
from test_vault import COMMIT, gguf, hub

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
    assert "Model-Q8_0" not in summary and "apache" in summary and COMMIT in summary
    assert f"{sum(f['bytes'] for f in stored.values()) / 1e9:.2f} GB in all" in summary
    assert "\x1b" not in summary + capsys.readouterr().out

    (pick,) = vault.load_picks(by_hand.picks)
    assert (pick.name, pick.why, pick.include) == ("acme/My_Model-GGUF", "bench 1", ["*Q4_K_M.gguf"])
    assert pick.revision == COMMIT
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


# ---------- a repo that is already in the vault ----------

def stored_then_unpicked(by_hand, monkeypatch, capsys, argv=ADD):
    """Add a model, then take its pick out of vault.toml again; the files stay in the vault."""
    answer(monkeypatch, True)
    assert by_hand(*argv) == 0
    by_hand.picks.write_bytes(EXISTING.encode())
    capsys.readouterr()
    return (by_hand.root / "manifest.json").read_bytes()


def refused_as_stored(by_hand, monkeypatch, capsys, manifest, argv):
    monkeypatch.setattr(vault, "confirm_pick", lambda summary: pytest.fail("asked"))
    assert by_hand(*argv) == 1
    out = capsys.readouterr().out
    assert "one entry per repo" in out
    assert by_hand.picks.read_bytes() == EXISTING.encode()
    assert (by_hand.root / "manifest.json").read_bytes() == manifest
    return out


@pytest.mark.parametrize("name", ["acme/My_Model-GGUF", "ACME/my_model-gguf"])
def test_cli_vault_add_refuses_other_files_of_a_stored_repo(by_hand, monkeypatch, capsys, name):
    manifest = stored_then_unpicked(by_hand, monkeypatch, capsys)
    out = refused_as_stored(by_hand, monkeypatch, capsys, manifest,
                            ("add", name, "--why", "w", "--include", "*Q8_0.gguf"))
    assert "acme/My_Model-GGUF" in out and "Model-Q4_K_M.gguf" in out and COMMIT in out


def test_cli_vault_add_refuses_a_stored_repo_at_another_commit(by_hand, monkeypatch, capsys):
    stored_then_unpicked(by_hand, monkeypatch, capsys)
    manifest = vault.read_manifest(by_hand.root)
    manifest["models"]["acme/My_Model-GGUF"]["revision"] = "b" * 40
    vault.write_manifest(by_hand.root, manifest)
    out = refused_as_stored(by_hand, monkeypatch, capsys, (by_hand.root / "manifest.json").read_bytes(), ADD)
    assert "b" * 40 in out


def test_cli_vault_add_refuses_a_stored_file_with_another_hash(by_hand, monkeypatch, capsys):
    manifest = stored_then_unpicked(by_hand, monkeypatch, capsys)
    old = by_hand.files["Model-Q4_K_M.gguf"]
    by_hand.files["Model-Q4_K_M.gguf"] = old[:-1] + b"X"     # same name and size
    refused_as_stored(by_hand, monkeypatch, capsys, manifest, ADD)


@pytest.mark.parametrize("name", ["acme/My_Model-GGUF", "ACME/my_model-gguf"])
def test_cli_vault_add_of_what_is_stored_records_only_the_pick(by_hand, monkeypatch, capsys, name):
    manifest = stored_then_unpicked(by_hand, monkeypatch, capsys)
    seen = []
    answer(monkeypatch, True, seen)
    assert by_hand("add", name, "--why", "again", "--include", "*Q4_K_M.gguf") == 0
    assert "already stored" in seen[0] and "only the pick is recorded" in seen[0]
    (pick,) = vault.load_picks(by_hand.picks)
    assert pick.name == "acme/My_Model-GGUF"     # the vault's spelling, so sync sees it as stored
    assert (by_hand.root / "manifest.json").read_bytes() == manifest
    assert "nothing was downloaded" in capsys.readouterr().out


@pytest.mark.parametrize("change, code", [(None, 0), ("content", 1), ("extra", 1)])
def test_cli_vault_import_of_a_stored_name(by_hand, monkeypatch, tmp_path, capsys, change, code):
    source = tmp_path / "gemma"
    source.mkdir()
    (source / "gemma.gguf").write_bytes(gguf())
    argv = ("import", str(source), "--name", "google/gemma-GGUF", "--license", "apache-2.0", "--why", "w")
    manifest = stored_then_unpicked(by_hand, monkeypatch, capsys, argv)
    if change == "content":
        (source / "gemma.gguf").write_bytes(gguf()[:-1] + b"X")
    if change == "extra":
        (source / "other.gguf").write_bytes(gguf())
    if code:
        refused_as_stored(by_hand, monkeypatch, capsys, manifest, argv)
        return
    seen = []
    answer(monkeypatch, True, seen)
    assert by_hand(*argv) == 0
    assert "already stored" in seen[0]
    assert (by_hand.root / "manifest.json").read_bytes() == manifest


# ---------- model cards from sync, and failures after the pick is written ----------

def test_cli_vault_sync_writes_the_card_after_a_failed_download(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    good = vault._client
    monkeypatch.setattr(vault, "_client", lambda transport=None: httpx.Client(
        transport=hub(by_hand.files, tamper="Model-Q4_K_M.gguf")))
    assert by_hand(*ADD) == 1
    assert not by_hand.cards.exists()
    monkeypatch.setattr(vault, "_client", good)
    assert by_hand("sync") == 0
    assert load_cards(by_hand.cards)["my-model"].file == "Model-Q4_K_M.gguf"

    (by_hand.cards / "my-model.toml").write_bytes(b"# mine\n")
    assert by_hand("sync") == 0                   # nothing to store, so no card is touched
    assert (by_hand.cards / "my-model.toml").read_bytes() == b"# mine\n"


def test_cli_vault_sync_cards_what_it_stored_before_a_later_pick_fails(by_hand, capsys):
    by_hand.picks.write_text(
        f'[[model]]\nname = "acme/first"\nrevision = "{COMMIT}"\nwhy = "w"\n\n'
        f'[[model]]\nname = "acme/second"\nrevision = "{COMMIT}"\ninclude = ["*nope*"]\nwhy = "w"\n',
        encoding="utf-8")
    assert by_hand("sync") == 1
    assert list(load_cards(by_hand.cards)) == ["first"]


@pytest.mark.parametrize("files, expected", [
    ({"Aaa-mtp-ONLY-Q4.gguf": gguf(), "Model.gguf": gguf()}, "Model.gguf"),
    ({"Aaa-MTP-ONLY-Q4.gguf": gguf()}, None),
])
def test_cli_vault_add_never_cards_a_draft_head(by_hand, monkeypatch, capsys, files, expected):
    answer(monkeypatch, True)
    by_hand.files.clear()
    by_hand.files.update(files)
    assert by_hand("add", "acme/m", "--why", "w") == 0
    if expected:
        assert load_cards(by_hand.cards)["m"].file == expected
    else:
        assert not by_hand.cards.exists() and "No model card" in capsys.readouterr().out


def test_cli_vault_add_says_when_a_card_id_belongs_to_another_model(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    assert by_hand(*ADD) == 0
    before = (by_hand.cards / "my-model.toml").read_bytes()
    capsys.readouterr()
    assert by_hand("add", "other/My_Model-GGUF", "--why", "w", "--include", "*Q4_K_M.gguf") == 0
    out = capsys.readouterr().out
    assert "card for acme/My_Model-GGUF" in out and "other/My_Model-GGUF has no model card yet" in out
    assert (by_hand.cards / "my-model.toml").read_bytes() == before


def check_rerun_message(by_hand, capsys):
    assert [p.name for p in vault.load_picks(by_hand.picks)] == ["acme/My_Model-GGUF"]
    assert "vault sync --only acme/My_Model-GGUF" in capsys.readouterr().out


def test_cli_vault_add_truncated_gguf_prints_the_rerun_message(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    by_hand.files["Model-Q4_K_M.gguf"] = b"GGUF\x03\x00"
    assert by_hand(*ADD) == 1
    check_rerun_message(by_hand, capsys)


def test_cli_vault_add_ctrl_c_prints_the_rerun_message(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)

    def stop(*args, **kwargs):
        raise KeyboardInterrupt
    monkeypatch.setattr(vault, "sync", stop)
    assert by_hand(*ADD) == 1
    check_rerun_message(by_hand, capsys)


def test_cli_vault_list_strips_the_license(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    assert by_hand(*ADD) == 0                     # the fake hub's license holds an ESC
    capsys.readouterr()
    assert by_hand("list") == 0
    out = capsys.readouterr().out
    assert "apache" in out and "\x1b" not in out


# ---------- a card that already names the model ----------

def existing_card(by_hand, card_id, name, file):
    by_hand.cards.mkdir(exist_ok=True)
    (by_hand.cards / f"{card_id}.toml").write_text(f'vault = "{name}"\nfile = "{file}"\n', encoding="utf-8")


def test_cli_vault_add_writes_no_second_card_for_a_model(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    existing_card(by_hand, "starter", "ACME/my_model-gguf", "model-q4_k_m.gguf")
    (by_hand.cards / "aaa.toml").write_bytes(b"not = = toml")     # broken cards are skipped, not fatal
    (by_hand.cards / "bbb.toml").write_bytes(b"\xff\xfe")
    assert by_hand(*ADD) == 0
    out = capsys.readouterr().out
    assert "starter.toml" in out and "not served" not in out
    assert not (by_hand.cards / "my-model.toml").exists()


def test_cli_vault_add_says_when_the_models_card_names_a_file_not_stored(by_hand, monkeypatch, capsys):
    answer(monkeypatch, True)
    existing_card(by_hand, "starter", "acme/My_Model-GGUF", "Model-Q8_0.gguf")
    assert by_hand(*ADD) == 0
    out = capsys.readouterr().out
    assert "starter.toml" in out and "Model-Q8_0.gguf" in out and "not served" in out
    assert not (by_hand.cards / "my-model.toml").exists()


def test_cli_vault_sync_goes_on_after_an_import_without_weights(by_hand, tmp_path, capsys):
    source = tmp_path / "empty"
    source.mkdir()
    (source / "LICENSE").write_bytes(b"x")
    by_hand.picks.write_text(
        f'[[model]]\nname = "acme/empty"\nsource = "import"\npath = "{source.as_posix()}"\n'
        f'license = "mit"\nwhy = "w"\n\n[[model]]\nname = "acme/second"\nrevision = "{COMMIT}"\nwhy = "w"\n',
        encoding="utf-8")
    assert by_hand("sync") == 1
    assert list(vault.read_manifest(by_hand.root)["models"]) == ["acme/second"]
    assert "no safetensors or GGUF weights" in capsys.readouterr().out


@pytest.mark.parametrize("where", ["after sync", "at the card"])
def test_cli_vault_add_ctrl_c_after_storing_does_not_say_rerun(by_hand, monkeypatch, capsys, where):
    answer(monkeypatch, True)
    real = vault.sync

    def stop(*args, **kwargs):
        if where == "after sync":
            real(*args, **kwargs)
        raise KeyboardInterrupt
    monkeypatch.setattr(*((vault, "sync") if where == "after sync" else (cli, "_write_card")), stop)
    assert by_hand(*ADD) == 1
    out = capsys.readouterr().out
    assert "are stored" in out and "by hand" in out
    assert "vault sync --only" not in out and "No model card was written" not in out


# models, serve, up and chat. Every process, port and server is faked: nothing is started.

LLAMA_UP = 1234


class Machine:
    """What `up`, `serve` and `chat` see of the PC."""

    def __init__(self, monkeypatch, *, ports=(), running=(), served=("vault/gemma-4-e4b@general",), answer="n"):
        self.ports, self.running, self.served = set(ports), running, served
        self.windows, self.commands, self.asked, self.opened = [], [], [], []
        monkeypatch.setattr(cli, "port_answers", lambda port: port in self.ports)
        monkeypatch.setattr(cli.httpx, "get", self.get)
        monkeypatch.setattr("builtins.input", lambda prompt="": self.asked.append(prompt) or answer)
        monkeypatch.setattr(cli.subprocess, "run", self.run)
        monkeypatch.setattr(cli, "start_in_new_window", self.window)
        monkeypatch.setattr(cli.webbrowser, "open", lambda url: self.opened.append(url) or True)
        monkeypatch.setattr(cli, "not_ready", lambda name, settings: "")
        monkeypatch.setattr(cli, "has_mcp", lambda: True)
        monkeypatch.setattr(cli.time, "sleep", lambda s: None)
        monkeypatch.delenv("OPENWEBUI_API_KEY", raising=False)

    def get(self, url, **kwargs):
        if url.endswith("/running"):
            if self.running is None:
                return httpx.Response(200, text="?")
            return httpx.Response(200, json={"running": [{"model": m, "state": "ready"} for m in self.running]})
        if url.endswith("/v1/models"):
            return httpx.Response(200, json={"data": [{"id": m} for m in self.served]})
        return httpx.Response(200, json={"status": True})

    def run(self, command, **kwargs):
        self.commands.append(command)
        return SimpleNamespace(returncode=0)

    def window(self, command):
        self.windows.append(command)
        if command[-1] == "serve":
            self.ports.add(LLAMA_UP)
        return SimpleNamespace(poll=lambda: None)

    def started(self):
        return [" ".join(c[c.index("assistant") + 3:]) for c in self.windows]   # after -m assistant --config X


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A small project folder: one card stored in the vault, one not, and three agents."""
    root = tmp_path / "project"
    for folder in ("model_cards", "agents/prompts", "agents/rules", "services/llama-swap", "scripts"):
        (root / folder).mkdir(parents=True)
    for card_id in ("small", "absent"):
        (root / "model_cards" / f"{card_id}.toml").write_text(
            f'id = "{card_id}"\nvault = "me/{card_id}"\nfile = "m.gguf"\ncontext = 4096\n'
            "[modes.general]\nthinking = false\n", encoding="utf-8")
    (root / "agents" / "rules" / "core.md").write_text("Rules.", encoding="utf-8")
    (root / "agents" / "prompts" / "p.md").write_text("Prompt.", encoding="utf-8")
    for name, front_end in (("chat", "chat"), ("coder", "opencode")):
        (root / "agents" / f"{name}.toml").write_text(
            f'name = "{name}"\nfront_end = "{front_end}"\nmodel = "small"\nmode = "general"\n'
            'prompt = "agents/prompts/p.md"\ntools = ["codex"]\n', encoding="utf-8")
    (root / "services" / "llama-swap" / "config.yaml").write_bytes(b"models:\r\n\r\ngroups:\r\n")
    vault_dir = tmp_path / "vault"
    vault_dir.mkdir()
    vault.write_manifest(vault_dir, {"models": {"me/small": {"files": {"m.gguf": {"bytes": 2_500_000_000}}}}})
    config = tmp_path / "assistant.toml"
    config.write_text(CONFIG.format(runs=(tmp_path / "runs").as_posix()).replace(
        "[assistant]", f'[assistant]\nvault_dir = "{vault_dir.as_posix()}"'), encoding="utf-8")
    monkeypatch.setattr(cli, "REPO_ROOT", root)
    return SimpleNamespace(root=root, vault=vault_dir, run=lambda *a: cli.main(["--config", str(config), *a]))


def test_models_lists_each_card(project, capsys):
    assert project.run("models") == 0
    lines = capsys.readouterr().out.splitlines()
    small = next(line for line in lines if line.startswith("small"))
    assert all(part in small for part in ("general", "yes", "2.50 GB", "chat, coder"))
    assert " no " in next(line for line in lines if line.startswith("absent"))


def test_models_and_serve_agree_on_a_file_stored_in_another_case(project, monkeypatch, capsys):
    vault.write_manifest(project.vault, {"models": {"Me/Small": {"files": {"M.gguf": {"bytes": 2_500_000_000}}}}})
    assert project.run("models") == 0
    small = next(line for line in capsys.readouterr().out.splitlines() if line.startswith("small"))
    assert " yes " in small and "2.50 GB" in small
    Machine(monkeypatch)
    assert project.run("serve") == 0
    generated = project.root / "services" / "llama-swap" / "config.generated.yaml"
    assert "/Me/Small/M.gguf" in generated.read_text(encoding="utf-8")


def test_models_shows_the_size_of_an_entry_that_lacks_the_cards_file(project, capsys):
    vault.write_manifest(project.vault, {"models": {"me/small": {"files": {"other.gguf": {"bytes": 1_000_000_000}}}}})
    assert project.run("models") == 0
    small = next(line for line in capsys.readouterr().out.splitlines() if line.startswith("small"))
    assert " no " in small and "1.00 GB" in small


def test_serve_writes_the_config_and_runs_the_start_script(project, monkeypatch, capsys):
    pc = Machine(monkeypatch)
    assert project.run("serve") == 0
    generated = project.root / "services" / "llama-swap" / "config.generated.yaml"
    assert generated.read_bytes().startswith(b"models:\r\n\r\n")          # the bench part, byte for byte
    [command] = pc.commands
    assert command[:4] == ["powershell", "-ExecutionPolicy", "Bypass", "-File"]
    assert command[-2:] == ["-Config", str(generated)]
    out = capsys.readouterr().out
    assert "vault/small@general" in out and "absent" in out and "not in the vault" in out


def test_serve_stops_when_port_1234_already_answers(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP])
    assert project.run("serve") == 1
    assert not pc.commands and "already answers" in capsys.readouterr().out


@pytest.mark.parametrize("command", ["serve", "up"])
def test_nothing_is_started_when_no_vault_model_can_be_served(project, monkeypatch, capsys, command):
    pc = Machine(monkeypatch)
    vault.write_manifest(project.vault, {"models": {}})
    assert project.run(command) == 1
    assert not pc.commands and not pc.windows
    assert "assistant vault add" in capsys.readouterr().out


def test_serve_without_powershell_says_so(project, monkeypatch, capsys):
    Machine(monkeypatch)

    def missing(*args, **kwargs):
        raise FileNotFoundError("powershell")
    monkeypatch.setattr(cli.subprocess, "run", missing)
    assert project.run("serve") == 1
    assert "PowerShell" in capsys.readouterr().out


def test_up_asks_when_bench_model_loaded(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP], running=["gemma-4-e4b-qat"], answer="n")
    assert project.run("up") != 0
    assert len(pc.asked) == 1 and "[y/N]" in pc.asked[0]
    assert not pc.commands and not pc.windows
    assert "gemma-4-e4b-qat" in capsys.readouterr().out


def test_up_asks_when_it_cannot_tell_what_is_loaded(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP], running=None, answer="")
    assert project.run("up") == 1
    assert len(pc.asked) == 1 and not pc.commands
    assert "Could not tell" in capsys.readouterr().out


def test_up_says_restart_when_the_bench_config_is_running(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP], served=["gemma-4-e4b-qat"])
    assert project.run("up") == 1
    assert not pc.asked and not pc.commands
    assert "bench config" in capsys.readouterr().out


def test_up_goes_on_after_a_yes(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP], running=["qwen3.5-9b"], answer="y")
    assert project.run("up") == 0
    assert pc.commands == [["docker", "compose", "--profile", "chat", "up", "-d"]]
    assert pc.started() == ["tools serve codex", "tools serve offline-docs"]
    out = capsys.readouterr().out
    assert "Open Docker Desktop first" in out and "OPENWEBUI_API_KEY" in out


def test_up_starts_serve_and_skips_tool_servers_that_answer(project, monkeypatch):
    pc = Machine(monkeypatch, ports=[8771])
    assert project.run("up") == 0
    assert pc.started() == ["serve", "tools serve offline-docs"]
    assert pc.windows[0][:3] == [sys.executable, "-m", "assistant"]


def test_up_starts_web_search_only_for_a_public_opencode_profile(project, monkeypatch):
    def add(name, front_end):
        (project.root / "agents" / f"{name}.toml").write_text(
            f'name = "{name}"\nfront_end = "{front_end}"\nmodel = "small"\nmode = "general"\n'
            'prompt = "agents/prompts/p.md"\nprivacy = "public"\ntools = ["web-search"]\n', encoding="utf-8")
    add("webchat", "chat")
    pc = Machine(monkeypatch, ports=[LLAMA_UP])
    assert project.run("up") == 0 and "tools serve web-search" not in pc.started()
    add("webcoder", "opencode")
    pc = Machine(monkeypatch, ports=[LLAMA_UP])
    assert project.run("up") == 0 and "tools serve web-search" in pc.started()


def test_up_stops_when_docker_is_missing_or_not_started(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP])

    def missing(*args, **kwargs):
        raise FileNotFoundError("docker")
    monkeypatch.setattr(cli.subprocess, "run", missing)
    assert project.run("up") == 1
    monkeypatch.setattr(cli.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1))
    assert project.run("up") == 1
    out = capsys.readouterr().out
    assert "docker was not found" in out and "Is Docker Desktop open" in out and not pc.windows


def test_up_stops_when_the_serve_window_closes(project, monkeypatch, capsys):
    pc = Machine(monkeypatch)
    monkeypatch.setattr(cli, "start_in_new_window", lambda command: SimpleNamespace(poll=lambda: 1))
    assert project.run("up") == 1
    assert not pc.commands and "python -m assistant serve" in capsys.readouterr().out


def test_up_names_a_tool_server_that_cannot_start(project, monkeypatch, capsys):
    pc = Machine(monkeypatch, ports=[LLAMA_UP])
    monkeypatch.setattr(cli, "not_ready", lambda name, settings: "no index yet" if name == "codex" else "")
    assert project.run("up") == 1
    assert pc.started() == ["tools serve offline-docs"] and "no index yet" in capsys.readouterr().out


def test_up_syncs_the_presets_when_the_key_is_set(project, monkeypatch, capsys):
    Machine(monkeypatch, ports=[LLAMA_UP])
    seen = []
    monkeypatch.setenv("OPENWEBUI_API_KEY", "sk-test")
    monkeypatch.setattr(cli.webui, "sync_presets",
                        lambda url, key, profiles, client: seen.append((url, key)) or ["created agent-chat"])
    assert project.run("up") == 0
    assert seen == [("http://127.0.0.1:3000", "sk-test")]
    out = capsys.readouterr().out
    assert "created agent-chat" in out and "sk-test" not in out


def test_chat_opens_the_preset_and_sync_needs_the_key(project, monkeypatch, capsys):
    pc = Machine(monkeypatch)
    assert project.run("chat", "chat") == 0
    assert pc.opened == ["http://127.0.0.1:3000/?model=agent-chat"]
    assert project.run("chat", "coder") == 1 and project.run("chat", "sync") == 1
    assert len(pc.opened) == 1 and "OPENWEBUI_API_KEY" in capsys.readouterr().out


def test_new_window_uses_an_argument_list_in_the_repo(monkeypatch):
    seen = {}
    monkeypatch.setattr(cli.subprocess, "Popen", lambda args, **kwargs: seen.update(args=args, **kwargs))
    cli.start_in_new_window(["x", "y"])
    assert seen["args"] == ["x", "y"] and seen["cwd"] == cli.REPO_ROOT and "shell" not in seen
    assert seen["creationflags"] == getattr(cli.subprocess, "CREATE_NEW_CONSOLE", 0)


# app: the local chat page. How it runs is tested in test_chat_api.py.

@pytest.fixture
def app(project, tmp_path, monkeypatch):
    """`app.run()` is the command, with the part that runs until Ctrl+C replaced."""
    from assistant.chat import run
    data = tmp_path / "data"
    data.mkdir()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    with (tmp_path / "assistant.toml").open("a", encoding="utf-8") as config:
        config.write(f'\n[chat]\nport = {port}\ndata_dir = "{data.as_posix()}"\n'
                     f'models_dir = "{(tmp_path / "models").as_posix()}"\n')
    seen = SimpleNamespace(run=lambda *more: project.run("app", *more), file=data / "app.json", port=port, module=run,
                           opened=[], started=[], opens_page=[])

    async def start(chat, catalog, sock, make_adder, open_page):
        seen.opens_page.append(open_page)
        seen.started.append((chat.port, sock.getsockname()[1], sorted(catalog.missing)))
    real = run._run
    seen.really_run = lambda: monkeypatch.setattr(run, "_run", real)
    monkeypatch.setattr(run, "_run", start)
    monkeypatch.setattr(run, "REPO_ROOT", project.root)
    monkeypatch.setattr(run.webbrowser, "open", lambda url: seen.opened.append(url) or True)
    monkeypatch.setattr(run.importlib.util, "find_spec", lambda name: object())
    return seen


@pytest.mark.parametrize("missing", ["fastapi", "uvicorn", "pypdf", "cryptography"])
def test_app_without_a_package_says_what_to_install(app, monkeypatch, capsys, missing):
    monkeypatch.setattr(app.module.importlib.util, "find_spec", lambda name: None if name == missing else object())
    assert app.run() == 1
    assert 'pip install -e ".[app]"' in capsys.readouterr().out and app.started == []


def test_app_starts_without_any_model(app):
    assert app.run() == 0
    assert app.started == [(app.port, app.port, ["absent", "small"])] and app.opened == []


def test_app_opens_its_page_unless_told_not_to(app):
    assert app.run() == app.run("--no-page") == 0
    assert app.opens_page == [True, False]


def test_second_start_opens_the_running_app(app, monkeypatch, capsys):
    url = f"http://127.0.0.1:{app.port}"
    app.file.write_text(json.dumps({"url": url, "pid": 1, "control": "c"}), encoding="utf-8")
    asked = []

    def post(address, **options):
        asked.append((address, options["headers"], options["trust_env"]))
        return httpx.Response(200, json={"url": f"{url}/start?t=fresh"})
    monkeypatch.setattr(app.module.httpx, "post", post)
    assert app.run() == 0
    assert asked == [(f"{url}/local/link", {"X-Local-Control": "c"}, False)]
    assert app.opened == [f"{url}/start?t=fresh"] and app.started == []
    assert "fresh" not in capsys.readouterr().out


@pytest.mark.parametrize("answer", [
    httpx.ConnectError("refused"), httpx.Response(403, json={"code": "refused", "message": ""}),
    httpx.Response(200, text="another program"), httpx.Response(200, json={"url": "http://evil.test/start?t=x"}),
    httpx.Response(200, json=[]), httpx.Response(200, json={"url": 5})])
def test_stale_app_json_is_replaced(app, monkeypatch, answer):
    app.file.write_text(json.dumps({"url": "http://127.0.0.1:9", "pid": 1, "control": "c"}), encoding="utf-8")

    def post(address, **options):
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(app.module.httpx, "post", post)
    assert app.run() == 0 and len(app.started) == 1 and app.opened == []
    app.module._write_app_file(app.file, "http://127.0.0.1:8770", "new")
    assert json.loads(app.file.read_text(encoding="utf-8"))["control"] == "new"


@pytest.mark.parametrize("text", ["", "{", "[]", "{}", "[" * 200_000, "9" * 5_000, '{"url": "http://127.0.0.1:9"}', '{"url": 5, "control": "c"}',
                                  '{"url": "http://evil.test:80", "control": "c"}',
                                  '{"url": "http://127.0.0.1:80@evil.test", "control": "c"}'])
def test_app_never_asks_an_odd_address(app, monkeypatch, text):
    app.file.write_text(text, encoding="utf-8")
    monkeypatch.setattr(app.module.httpx, "post", lambda *a, **k: pytest.fail("asked"))
    assert app.run() == 0 and len(app.started) == 1


@pytest.mark.parametrize("error, message", [
    (ServerError("not_installed"), "llama-swap or llama.cpp was not found"),
    (StoreError("made by a newer version"), "made by a newer version"),
    (sqlite3.DatabaseError("file is not a database"), "could not be opened: file is not a database."),
    (PermissionError(13, "Permission denied", "/x/app.json"), "/x/app.json could not be opened or written: Permission denied.")])
def test_app_says_why_it_cannot_start(app, monkeypatch, capsys, error, message):
    async def fail(*args):
        raise error
    monkeypatch.setattr(app.module, "_run", fail)
    assert app.run() == 1 and message in capsys.readouterr().out


@pytest.mark.parametrize("where", ["file/data", "file"])
def test_app_without_its_data_folder(app, project, tmp_path, capsys, where):
    """Such as a folder on an encrypted drive that is not open. The real start, up to the store."""
    (tmp_path / "file").write_text("", encoding="utf-8")
    config = tmp_path / "assistant.toml"
    config.write_text(config.read_text(encoding="utf-8").replace(app.file.parent.as_posix(), (tmp_path / where).as_posix()),
                      encoding="utf-8")
    pytest.importorskip("fastapi")
    pytest.importorskip("uvicorn")
    app.really_run()
    assert app.run() == 1
    out = capsys.readouterr().out
    assert str(tmp_path / "file") in out and "encrypted drive" in out and "Error" not in out


@pytest.mark.parametrize("exclusive", [None, 77])
def test_the_port_is_not_shared(app, monkeypatch, exclusive):
    """77 stands for Windows' SO_EXCLUSIVEADDRUSE, which this system may not have."""
    options = []

    class Socket:
        setsockopt = lambda self, *option: options.append(option)
        bind = listen = lambda self, *address: None
    monkeypatch.setattr(app.module.socket, "socket", Socket)
    monkeypatch.setattr(app.module.socket, "SO_EXCLUSIVEADDRUSE", exclusive, raising=False)
    app.module._listen(1)
    assert options == [(socket.SOL_SOCKET, exclusive or socket.SO_REUSEADDR, 1)]


def test_app_waits_for_a_first_start_that_has_the_port_but_no_file_yet(app, monkeypatch, capsys):
    links = iter([None, None, "http://127.0.0.1:1/start?t=x"])
    monkeypatch.setattr(app.module, "_link_from_running_app", lambda path: next(links))
    with socket.socket() as first:
        first.bind(("127.0.0.1", app.port))
        first.listen()
        assert app.run() == 0
    assert app.opened == ["http://127.0.0.1:1/start?t=x"] and app.started == []


def test_app_takes_the_port_that_comes_free_while_it_waits(app, monkeypatch):
    """The first app is ending: app.json is gone already, and its port is not free yet."""
    with socket.socket() as first:
        first.bind(("127.0.0.1", app.port))
        first.listen()
        asked = []

        def link(path):
            asked.append(path)
            if len(asked) == 3:         # the first look, before the port, and two while waiting
                first.close()
        monkeypatch.setattr(app.module, "_link_from_running_app", link)
        assert app.run() == 0
    assert app.started == [(app.port, app.port, ["absent", "small"])] and app.opened == []


@pytest.mark.parametrize("pid, code", [(os.getpid(), 1), (2**22 + 1, 0), ("x", 0), (10**30, 0)])
def test_app_that_does_not_answer_is_starting_only_if_it_runs(app, monkeypatch, capsys, pid, code):
    app.file.write_text(json.dumps({"url": "http://127.0.0.1:9", "pid": pid, "control": "c"}), encoding="utf-8")

    now = 0

    def post(address, **options):
        nonlocal now
        now += app.module.STARTING_S        # as long as the real one waits, on a clock that costs no time
        raise httpx.ReadTimeout("")
    monkeypatch.setattr(app.module, "time", SimpleNamespace(monotonic=lambda: now, sleep=lambda seconds: None))
    monkeypatch.setattr(app.module.httpx, "post", post)
    assert app.run() == code and len(app.started) == 1 - code
    assert now == (app.module.WAIT_S if code else app.module.STARTING_S)
    assert ("still starting" in capsys.readouterr().out) == bool(code)


def test_app_with_a_broken_card_starts_and_lists_it(app, project):
    (project.root / "model_cards" / "small.toml").write_text("not = = toml", encoding="utf-8")
    assert app.run() == 0 and "small" in app.started[0][2]


def test_app_with_a_broken_manifest_or_a_taken_port(app, monkeypatch, capsys):
    with monkeypatch.context() as patch:
        patch.setattr(app.module.vault, "read_manifest", lambda folder: json.loads("{"))
        assert app.run() == 1 and capsys.readouterr().out.startswith("app: ")
    with socket.socket() as other:
        other.bind(("127.0.0.1", app.port))
        other.listen()
        monkeypatch.setattr(app.module, "PORT_WAIT_S", 0.1)
        assert app.run() == 1
    assert f"Another program is using port {app.port}" in capsys.readouterr().out and app.started == []
