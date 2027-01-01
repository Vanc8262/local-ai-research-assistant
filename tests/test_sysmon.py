"""Memory readings must not crash when Windows performance counters are disabled."""
import json
import shutil
import subprocess

import psutil
import pytest

import bench.__main__ as cli
import fake_model
from assistant import sysmon
from assistant.client import ChatClient


def broken_swap():
    raise RuntimeError("PdhAddEnglishCounterW failed. Performance counters may be disabled.")


@pytest.fixture
def no_swap_counter(monkeypatch):
    monkeypatch.setattr(psutil, "swap_memory", broken_swap)


def test_snapshot_skips_swap_when_the_counter_fails(no_swap_counter):
    snap = sysmon.snapshot()
    assert "swap_used_mb" not in snap
    assert snap["ram_total_mb"] > 0 and "ram_available_mb" in snap


def test_peak_sampler_works_without_swap(no_swap_counter):
    with sysmon.PeakSampler(interval_s=0.05) as sampler:
        pass
    assert "peak_ram_used_mb" in sampler.peak and "peak_swap_used_mb" not in sampler.peak


def test_run_and_headroom_work_without_swap(no_swap_counter, tmp_path, monkeypatch, capsys):
    (tmp_path / "bench.toml").write_text(
        '[[models]]\nid = "fake-model"\nlabel = "Fake"\n', encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("BENCH_BASE_URL", raising=False)
    monkeypatch.setattr(cli, "ChatClient",
                        lambda *args, **kwargs: ChatClient(*args, **kwargs, transport=fake_model.transport()))
    assert cli.main(["run", "--model", "fake-model", "--suites", "tools,headroom", "--limit", "1"]) == 0
    assert "swap use not measured" in capsys.readouterr().out
    run_dir = next(p for p in (tmp_path / "results").iterdir() if p.is_dir())
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    assert "swap" not in " ".join(summary["headroom"]["metrics"]["warnings"])


def test_gpu_snapshot_opens_no_console_window(monkeypatch):
    # Windows only: without the flag, nvidia-smi run from pythonw opens a window that takes the keyboard
    monkeypatch.setattr(subprocess, "CREATE_NO_WINDOW", 0x08000000, raising=False)
    monkeypatch.setattr(shutil, "which", lambda name: name)
    seen = {}

    def run(command, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(command, 0, stdout="Fake GPU, 8192, 330, 7862, 5, 42.28\n")

    monkeypatch.setattr(subprocess, "run", run)
    snap = sysmon.gpu_snapshot()
    assert seen.get("creationflags") == 0x08000000
    assert snap == {"gpu": "Fake GPU", "vram_total_mb": 8192, "vram_used_mb": 330,
                    "vram_free_mb": 7862, "gpu_util_pct": 5, "gpu_temp_c": 42}
