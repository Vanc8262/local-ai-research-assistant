# Facts gap 2x2 dev run (qwen-9b)

`eval-20261214-105103-9093a8`: 25 public dev questions x 4 modes, one run each, at commit 10216f0
(PR #45, "Add the two dev-only diagnostic eval modes"). The working tree was clean (`git_dirty: false`). The run used no test attempts and did not touch `results/bench_ledger.csv`.

- Eval: started 2026-12-14 15:51 UTC, ended 18:59 UTC (3 h 8 min).
- Referee: pinned MiniCheck, run after the eval on all 100 rows (`referee.csv`, `referee.md`).
- Scorecard: `scorecard.md` / `scorecard.csv` (dev split).

| Mode | Writer | Search | Outcomes | Facts right (95% CI) | Errors through, pooled (95% CI) | Median min |
|---|---|---|---|---|---|---|
| local | Qwen | local (SearXNG + Kiwix) | 25 ok | 69.7% (56.7–81.3) | 2.6% (1.1–4.8) | 1.5 |
| local-tavily | Qwen | Tavily | 25 ok | 91.3% (85.3–96.7) | 3.3% (1.5–6.7) | 2.0 |
| hybrid-local | Gemini | local | 25 ok | 70.3% (59.7–80.0) | 13.5% (8.9–18.5) | 1.2 |
| hybrid | Gemini | Tavily | 25 ok | 88.3% (80.7–95.3) | 9.4% (6.3–12.7) | 2.1 |

In all four modes Qwen does the checking and repair. A referee pass means the referee accepted the report, not that every sentence is true.

Anything odd:
- The scorecard still prints `fail: ram` and `miss` for the qwen-9b row, even though this is the dev split, where the pass line doesn't count. The RAM failure comes from the lowest free RAM, 1,130 MB, recorded during the first run while Edge was still open. Edge was closed at about 15:55 UTC. NordVPN kept running: its service refused to stop without admin rights.
- `QWEN_GGUF` was not in the shell environment. I set it for the eval to the file that `scripts/start_llama_swap.ps1` serves (`Qwen3.5-9B-Q4_K_M.gguf`).
- The `tavily_sources` column counts only the Tavily fallback. It reads 0 in the `local-tavily` rows even though that mode searches with Tavily.
- Each run folder holds report.md, referee.json, sources.json (strings over 4,000 characters are cut), repair.json, verification.md and run_log.jsonl. pages/ and result.json are left out.
