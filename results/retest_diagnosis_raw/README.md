# Retest diagnosis: raw per-run files

A read-only copy of the bench v1 retest evals, collected on 2026-12-14 for the "facts right" gap
(local about 50 to 57%, hybrid 82 to 86%). No model, eval, referee or llama-swap was run to make it.

- Copied from the working tree at commit `58f0224` (branch `claude/project-thread-n3aejp`, clean apart from
  5 untracked `results/preflight/*.json`). The branch for this copy starts at `origin/main` `307cd4b`; the
  config files are the same in both.
- Each eval's `manifest.json` records the commit the eval ran on.

## Evals

| Eval | Local model | Runs | Size |
|---|---|---|---|
| `eval-20261213-162847-f7a825` | gemma-e4b (retest) | 50 (25 local, 25 hybrid) | 26.1 MB |
| `eval-20261213-204818-4d7bb5` | qwen-9b (retest) | 50 (25 local, 25 hybrid) | 27.4 MB |
| `eval-20261212-223816-5d9520` | gemma-e4b (round 1) | 50 (25 local, 25 hybrid) | 25.8 MB |

None was missing, and no run folder was missing. Total: 79.3 MB in about 1,800 files.

## What each folder holds

- Eval level: `summary.csv`, `summary.md`, `manifest.json`, `referee.csv`, `referee.md`, `ram.csv`.
- `<question>_<mode>_<run>/`: `report.md`, `referee.json`, `verification.json`, `verification.md`,
  `verification.original.md`, `repair.json`, `repair.md`, `sources.json`, `result.json`, `run_id.txt`,
  `run_log.jsonl` (the `runs/<run_id>.jsonl` step log, with prompts and answers; every log was under 2 MB), and
  `pages_index.csv` (index, bytes, first_200_chars for each `pages/<n>.txt`; the pages themselves are not copied).
- `config/`: `assistant.toml`, `llama-swap.config.yaml` (services/llama-swap/config.yaml),
  `start_llama_swap.ps1`, `searxng.settings.yml`. These are the files on disk now; the evals ran with the same
  files unless a manifest says `git_dirty` and the dirty part was one of them. None holds a key: they name
  environment variables only, and the SearXNG settings have no `secret_key`. Nothing needed redacting.

## What was cut to stay under about 80 MB

- In `result.json` and `sources.json`, every string longer than 4,000 characters was cut to its first 4,000
  characters plus `...[cut N chars]` (3,665 strings in all, mostly LDR `findings` and source `full_content`).
  This went beyond the brief's rule for `sources.json` alone, because `result.json` carried 46 MB of page text.
- `report.original.md` and `verification.original.json` were dropped (3.4 MB). The pre-repair numbers are
  still in `summary.csv` (`claims_before`, `accuracy_before`, `facts_before`) and in
  `verification.original.md`. The full files stay in `runs/<run_id>/` on the PC.

## Services at copy time

Docker was up. `docker ps`:

```
CONTAINER ID   IMAGE                              STATUS        PORTS                      NAMES
2618e0677591   ghcr.io/kiwix/kiwix-serve:latest   Up 12 hours   127.0.0.1:8090->8080/tcp   kiwix
9160d6aa9498   searxng/searxng:latest             Up 12 hours   127.0.0.1:8888->8080/tcp   searxng
```
