---
name: referee-calibration-rework-log
description: deviations from the pre-registered referee rework plan
---

# Deviations log

- 2026-12-05 21:29 UTC: plan pre-registered by Van. No deviations yet.
- 2026-12-05: implementation choices in the code PR (plan Tasks 2-5), none touching the hypothesis or pass line:
  - Task 5: chat sampling stays in code (`CHAT_SAMPLING`, `TEMPERATURE`, `MAX_TOKENS` in assistant/referee.py) instead of the tier, so the prompt hash pins it.
  - Task 4: kind, checker_format and threshold are tied to saved judgements through a separate `setup_hash` (the spec pins them by being in the frozen spec file); `prompt_hash` covers the code side. Granite Guardian max_tokens 5.
  - Task 3: detail-check tests use made-up sentences in the style of dev reports, because the split did not exist yet. Tests on real dev pairs come in Task 9 after the split.
  - Task 10: the frozen setups are `results/referee_rework/frozen_setups.toml` (machine-readable, read by the holdout run) rather than a .md file. One holdout look scores every setup in it in one command; look numbers can't be reused or added to.
  - Task 8 prep done early in the PR: llama-swap entries `referee-minicheck` / `referee-guardian`, tiers of the same names, MINICHECK_GGUF / GUARDIAN_GGUF in the start script.
- 2026-12-06: Task 7 sampling: the four dev evals hold no "doubtful" pairs, so the 2/3 oversample came from "removed" only (40 removed + 20 supported, seed 20261206). Claude labelled 31 supported / 29 not_supported; the holdout projects to ~52 not_supported, so no extra draw. Earlier v1-v4 calibration data (only on branch claude/project-thread-0374kp) and v5/v6 results (stash) copied unchanged to branch claude/referee-rework-pc-1.
- 2026-12-06: Task 8 mechanics fixes (before any checker judged labelled pairs): MiniCheck request gets Ollama's system prompt (GGUF template has none); Granite Guardian max_tokens 5 -> 20 (empty think block first). Files: MiniCheck-7B Q8_0 from the Ollama registry (sha256 807273d2...), Granite Guardian 3.3 8B Q6_K from ibm-granite (sha256 4b4da519...).
