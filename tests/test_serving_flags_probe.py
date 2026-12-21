"""Serving flags probe (scripts/serving_flags_probe.py): command assembly, flag check, summary math, table. No model."""
from __future__ import annotations

import importlib.util
import json
import re
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("serving_flags_probe", ROOT / "scripts" / "serving_flags_probe.py")
sfp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sfp)


def command(extra):
    return sfp.build_command(Path("llama-server.exe"), Path("q.gguf"), Path("d.gguf"), 10099, extra)


def test_baseline_matches_swap_config_and_start_script():
    config = (ROOT / "services/llama-swap/config.yaml").read_text(encoding="utf-8")
    lean = re.search(r'^\s*lean: "(.+)"', config, re.M).group(1)
    assert sfp.LEAN == lean
    assert f"-c 32768 {lean}" in " ".join(command([]))
    script = (ROOT / "scripts/start_llama_swap.ps1").read_text(encoding="utf-8")
    draft = re.search(r"--model-draft \$\(\$qwenDraft\.FullName\) (--spec-type .+?)\"", script).group(1)
    assert sfp.DRAFT_ARGS == draft
    assert " ".join(command([])).endswith(draft)


def test_variant_args_come_last_and_last_context_wins():
    cmd = command(["-c", "65536"])
    assert cmd[-2:] == ["-c", "65536"]
    assert sfp.effective_ctx(cmd) == 65536
    assert sfp.effective_ctx(command([])) == 32768


def test_flag_check_finds_missing_flags_and_help_lines():
    help_text = "-lm, --load-mode {none,mmap}   how to load\n--cache-ram N   host cache\n-c N  context"
    missing, lines = sfp.check_flags(["--cache-disk", "x", "--cache-ram", "512", "-lm", "none"], help_text)
    assert missing == ["--cache-disk"]
    assert lines == ["-lm, --load-mode {none,mmap}   how to load", "--cache-ram N   host cache"]
    assert sfp.check_flags(["-c", "49152"], help_text)[0] == []
    assert sfp.check_flags(["--cache"], help_text)[0] == ["--cache"]  # not a prefix match


def test_summary_math(tmp_path):
    rows = [
        {"step": "speed-2k-1", "decode_tps": 80, "prefill_tps": 900, "draft_n": 10, "draft_n_accepted": 6, "vram_used_mb": 7000},
        {"step": "speed-2k-2", "decode_tps": 90, "prefill_tps": 1000, "draft_n": 10, "draft_n_accepted": 8, "vram_used_mb": 7100},
        {"step": "speed-16k-1", "decode_tps": 60, "prefill_tps": 500, "draft_n": 0, "draft_n_accepted": 0, "vram_used_mb": 7600},
        {"step": "sanity-math", "pass": True, "draft_n": 99, "draft_n_accepted": 99},
        {"step": "sanity-code", "pass": False, "error": "boom"},
    ]
    out = sfp.rollup(rows)
    assert out["draft_accept_rate"] == 14 / 20  # sanity rows are not speed rows
    assert out["decode_tps_2k"] == 85 and out["prefill_tps_16k"] == 500 and out["decode_tps_long"] is None
    assert out["peak_vram_mb"] == 7600 and out["sanity_passed"] == 1 and len(out["errors"]) == 1
    assert sfp.rollup([{"step": "speed-2k-1"}])["draft_accept_rate"] is None

    ram = tmp_path / "ram.csv"
    ram.write_text("at_s,swap_used_mb\n0,100\n1,450\n2,300\n", encoding="utf-8")
    assert sfp.swap_growth(ram, 100) == 350
    assert sfp.swap_growth(ram, None) is None
    ram.write_text("at_s,swap_used_mb\n0,\n", encoding="utf-8")
    assert sfp.swap_growth(ram, 100) is None


def test_table_rows_in_default_order_with_dashes():
    ok = {"name": "lazy", "status": "ok", "load_s": 20.5, "decode_tps_2k": 80, "draft_accept_rate": 0.7,
          "sanity_passed": 3, "seed_identical": False, "swap_growth_mb": 0}
    bad = {"name": "cache-disk", "status": "flag_unknown"}
    extra = {"name": "zzz", "status": "ok"}
    lines = sfp.render_table([extra, ok, bad]).splitlines()
    assert lines[0].startswith("| variant | status | load s |") and lines[0].endswith("| sanity | seed same |")
    assert [ln.split(" | ")[0] for ln in lines[2:]] == ["| lazy", "| cache-disk", "| zzz"]
    assert lines[3] == "| cache-disk | flag_unknown | - | - | - | - | - | - | - | - | - | - | - | - |"
    assert lines[2] == "| lazy | ok | 20.5 | - | - | - | 0 | 80 | - | - | - | 70.0 | 3/3 | no |"


def test_refuses_when_llama_processes_run_or_port_busy():
    assert sfp.refuse_reasons(["chrome.exe", "python.exe"], 10099, False) == []
    reasons = sfp.refuse_reasons(["LLAMA-SERVER.exe", "llama-swap.exe", "llama-server.exe"], 10099, True)
    assert reasons == ["LLAMA-SERVER.exe is running", "llama-server.exe is running", "llama-swap.exe is running",
                       "port 10099 is in use"]


def test_seed_identical_is_none_when_it_proves_nothing():
    ok = {"step": "seed-1"}
    assert sfp.seed_identical([(ok, "a sea"), (ok, "a sea")]) is True
    assert sfp.seed_identical([(ok, "a sea"), (ok, "the sea")]) is False
    assert sfp.seed_identical([(ok, ""), (ok, "")]) is None
    assert sfp.seed_identical([(ok, "a sea"), ({"error": "x"}, "")]) is None


def test_a_crashing_variant_is_recorded_and_the_rest_still_run(tmp_path):
    seen = []

    def runner(name, extra):
        seen.append(name)
        if name == "lazy":
            raise RuntimeError("boom")

    sfp.run_all(["base", "lazy", "seed"], {"base": [], "lazy": [], "seed": []}, tmp_path, runner)
    assert seen == ["base", "lazy", "seed"]
    crashed = json.loads((tmp_path / "lazy" / "summary.json").read_text(encoding="utf-8"))
    assert crashed["status"] == "crashed" and "boom" in crashed["error"]
    assert sfp.render_table([crashed]).splitlines()[2].startswith("| lazy | crashed | - |")


def test_failed_load_shows_no_sanity_and_stale_files_are_cleared(tmp_path):
    (tmp_path / "base").mkdir()
    for f in ("ram.csv", "probe.jsonl", "server.log"):
        (tmp_path / "base" / f).write_text("stale", encoding="utf-8")
    args = types.SimpleNamespace(port=10099)
    # flag_unknown returns before any server starts, but the stale files must already be gone
    summary = sfp.run_variant("base", ["--nope"], tmp_path, args, Path("s"), Path("q"), Path("d"), "-c", {}, [])
    assert summary["status"] == "flag_unknown"
    assert not (tmp_path / "base" / "ram.csv").exists() and not (tmp_path / "base" / "probe.jsonl").exists()
    row = sfp.render_table([{"name": "base", "status": "load_failed", "sanity_passed": None}]).splitlines()[2]
    assert row.split(" | ")[-2] == "-"
