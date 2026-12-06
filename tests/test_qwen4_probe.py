"""Qwen4 fit probe (scripts/qwen4_probe.py): loop rule, timings, pass line, and a full run
against a fake llama-swap. No model needed."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("qwen4_probe", ROOT / "scripts" / "qwen4_probe.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def words(n: int, start: int = 0) -> str:
    return " ".join(f"w{i}" for i in range(start, start + n))


def test_loop_rule_flags_a_repeated_span():
    span = words(50)
    assert probe.is_looping(" ".join([words(20, 1000), span, span, span]), "stop")


def test_loop_rule_needs_three_copies():
    span = words(50)
    assert not probe.is_looping(" ".join([span, words(60, 500), span]), "stop")


def test_loop_rule_ignores_overlapping_self_matches():
    # One long run of a single repeated word holds many overlapping 50-word windows, but only
    # 120 // 50 = 2 non-overlapping copies.
    assert not probe.is_looping(" ".join(["x"] * 120), "stop")
    assert probe.is_looping(" ".join(["x"] * 150), "stop")


def test_loop_rule_counts_a_cut_off_reply():
    assert probe.is_looping("short answer", "length")
    assert not probe.is_looping(words(400), "stop")


def test_parse_timings_reads_llama_server_fields():
    reply = {"timings": {"prompt_n": 16012, "prompt_per_second": 812.5, "predicted_n": 256,
                         "predicted_per_second": 41.2, "draft_n": 90, "draft_n_accepted": 70}}
    t = probe.parse_timings(reply)
    assert (t["prompt_n"], t["prefill_tps"], t["decode_tps"], t["draft_n_accepted"]) == (16012, 812.5, 41.2, 70)
    assert probe.parse_timings({})["decode_tps"] is None


def test_build_prompt_is_about_the_requested_size():
    text = probe.build_prompt(16_000)
    assert 16_000 * probe.CHARS_PER_TOKEN <= len(text) < 16_000 * probe.CHARS_PER_TOKEN + 1000


def good_summary(**changes) -> dict:
    summary = {"label": "A", "min_free_ram_mb": 2500,
               "speed": {"16k": {"decode_tps": 30.0, "prefill_tps": 400.0, "errors": 0}},
               "loop_prompts": 10, "looping_prompts": 1, "cycles": 3, "cycles_ok": 3}
    summary.update(changes)
    return summary


def test_pass_line_passes_at_the_limits():
    edge = good_summary(min_free_ram_mb=2048, speed={"16k": {"decode_tps": 25.0, "prefill_tps": 300.0, "errors": 0}})
    assert probe.pass_line(edge, 0.90)["passes"]


def test_pass_line_fails_each_item():
    assert not probe.pass_line(good_summary(min_free_ram_mb=2047), 0.95)["items"]["1_free_ram"]
    slow = good_summary(speed={"16k": {"decode_tps": 24.9, "prefill_tps": 900.0, "errors": 0}})
    assert not probe.pass_line(slow, 0.95)["items"]["2_speed_16k"]
    assert not probe.pass_line(good_summary(), 0.89)["items"]["3_tools"]
    assert not probe.pass_line(good_summary(looping_prompts=2), 0.95)["items"]["4_loops"]
    assert not probe.pass_line(good_summary(cycles_ok=2), 0.95)["items"]["5_cycles"]


def test_unmeasured_items_fail():
    result = probe.pass_line(good_summary(min_free_ram_mb=None, loop_prompts=5), None)
    assert not result["items"]["1_free_ram"] and not result["items"]["3_tools"]
    assert not result["items"]["4_loops"] and not result["passes"]


def fake_swap(loop_text: str = "A fine answer. " * 20):
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path == "/unload":
            return httpx.Response(200, text="OK")
        body = json.loads(request.content)
        short = body["max_tokens"] <= 256
        return httpx.Response(200, json={
            "choices": [{"message": {"content": "ready" if short else loop_text}, "finish_reason": "stop"}],
            "timings": {"prompt_n": len(body["messages"][0]["content"]) // 4, "prompt_per_second": 650.0,
                        "predicted_n": 200, "predicted_per_second": 33.0}})
    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_full_run_and_decide(tmp_path):
    client, calls = fake_swap()
    out = tmp_path / "probe" / "A"
    p = probe.Probe("http://swap", "qwen4-35b-a3b", out, {"temperature": 1.0}, 4000, client=client, interval_s=60)
    summary = p.run("A", repeats=2)
    assert summary["speed"]["16k"]["decode_tps"] == 33.0 and summary["speed"]["16k"]["errors"] == 0
    assert summary["loop_prompts"] == 10 and summary["looping_prompts"] == 0
    assert summary["cycles_ok"] == 3 and calls.count("/unload") == 3
    assert (out / "ram.csv").exists() and len((out / "probe.jsonl").read_text().splitlines()) == 6 + 10 + 3

    bench = tmp_path / "bench_summary.json"
    bench.write_text(json.dumps({"tools": {"score": 0.93, "skipped": None}}))
    decision = probe.decide(tmp_path / "probe", {"A": bench})
    (config,) = decision["configurations"]
    assert config["items"]["2_speed_16k"] and config["items"]["3_tools"] and config["items"]["5_cycles"]
    assert decision["h1_met"] == config["items"]["1_free_ram"]  # free RAM depends on the test machine
    assert (tmp_path / "probe" / "decision.json").exists()


def test_a_looping_model_fails_item_four(tmp_path):
    client, _ = fake_swap(loop_text=" ".join([words(50)] * 4))
    p = probe.Probe("http://swap", "m", tmp_path / "L", {}, 4000, client=client, interval_s=60)
    summary = p.run("L", repeats=1)
    assert summary["looping_prompts"] == 10
    assert not probe.pass_line(summary, 1.0)["items"]["4_loops"]


def test_server_errors_are_recorded_not_raised(tmp_path):
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    p = probe.Probe("http://swap", "m", tmp_path / "E", {}, 4000, client=client, interval_s=60)
    summary = p.run("E", repeats=1)
    assert summary["errors"] == 3 + 10 + 3 and summary["cycles_ok"] == 0
    assert not probe.pass_line(summary, 1.0)["passes"]


def test_gpu_snapshot_reads_decimal_temperature(monkeypatch):
    """Driver 621 prints the temperature as 42.28; that must not drop the whole snapshot."""
    import subprocess
    from assistant import sysmon
    monkeypatch.setattr(sysmon.shutil, "which", lambda _: "nvidia-smi")
    monkeypatch.setattr(sysmon.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(
        a, 0, stdout="NVIDIA GeForce RTX 3060, 12288, 401, 11713, 6, 42.28\n"))
    assert sysmon.gpu_snapshot()["vram_free_mb"] == 11713


def test_qwen_backup_is_served_with_its_mtp_draft():
    """S1 met (2026-12-05) and Van chose to switch: the qwen3.5-9b entry carries QWEN_DRAFT_ARGS, and the
    start script falls back to a no-op flag (never "") when the draft file is missing."""
    import re
    config = (ROOT / "services" / "llama-swap" / "config.yaml").read_text(encoding="utf-8")
    entry = re.search(r'^  "qwen3\.5-9b":\n    cmd: \|\n      (.+)$', config, flags=re.M).group(1)
    assert "${env.QWEN_DRAFT_ARGS}" in entry
    script = (ROOT / "scripts" / "start_llama_swap.ps1").read_text(encoding="utf-8")
    assert "--spec-type draft-mtp --spec-draft-n-max 2" in script
    assert '$env:QWEN_DRAFT_ARGS = "-np 1"' in script
    # llama-swap keeps quotes inside an env macro literally, so the draft path must not be quoted
    assert '--model-draft `"' not in script
