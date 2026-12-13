# Qwen3.5 9B thinking loops under llama.cpp + LDR: research report

Research date 2026-12-13. Skill used: ecc:search-first. Sources are web pages fetched or searched this session. "UNVERIFIED" marks anything I could not confirm.

## 1. Budget problem or reasoning problem?

Most likely both, but the loops point at a reasoning/config problem first.

- Qwen's own guidance for thinking mode is an output length of 32,768 tokens for most queries and 81,920 for hard math/code. A 6000-token cap is far below that. Source: https://huggingface.co/Qwen/Qwen3.5-9B and https://unsloth.ai/docs/models/qwen3.5.md
- Qwen's thinking sampling table:
  - General: temp 1.0, top_p 0.95, top_k 20, min_p 0, presence_penalty 1.5.
  - Precise coding: temp 0.6, top_p 0.95, top_k 20, presence_penalty 0.0.
  - repetition_penalty is 1.0 in all modes.
  - Your settings (0.6 / 0.95 / 20 / 0 / presence 0) match the "precise coding" row, which has no repetition suppression. Sources: same two links.
- The model card says: "adjust presence_penalty between 0 and 2 to reduce endless repetitions", and higher values may cause language mixing and slightly lower performance. Source: https://huggingface.co/Qwen/Qwen3.5-9B
- Reasoning that reaches 17-26k characters and loops ("Wait... No...") is the endless-repetition mode Qwen warns about. More budget alone would probably not fix it. Some runs would finish, others would loop to the new cap.
- Users report 9B thinking loops across quants, including Q6_K_XL, and say changing sampling did not always stop them. Source: https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/discussions/2
- Ollama issue about penalties being silently discarded: https://github.com/ollama/ollama/issues/14493. That is Ollama, not llama.cpp. Still, check that llama-server actually applies presence_penalty from the request (UNVERIFIED for your build; test it).

Conflict to resolve: Unsloth says "For Qwen3.5 0.8B, 2B, 4B and 9B, reasoning is disabled by default" (https://unsloth.ai/docs/models/qwen3.5.md). The Qwen card for 9B says thinking is the default. Your runs show reasoning_content, so thinking is on with your GGUF/template. Check the lmstudio-community GGUF's embedded chat template and what llama-server logs for its reasoning detection.

## 2. Disabling or capping thinking in llama.cpp

Documented in the llama-server README (https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md):
- `--reasoning on|off|auto` (`-rea`). Default auto, which detects from the template.
- `--reasoning-budget N`: "-1 for unrestricted, 0 for immediate end, N>0 for token budget (default: -1)".
- `--reasoning-budget-message`: "message injected before the end-of-thinking tag when reasoning budget is exhausted (default: none)".
- `--reasoning-format none|deepseek|deepseek-legacy`: where thoughts are put. This only changes extraction. It does not change thinking length.
- `--chat-template-kwargs '{"enable_thinking":false}'`: server-wide.

What works per request:
- `chat_template_kwargs: {"enable_thinking": false}` is the Qwen-documented method for open-source servers. Source: https://huggingface.co/Qwen/Qwen3.5-9B
- Qwen3.5 does not officially support `/think` and `/nothink`. Source: same card. Do not rely on `/no_think`.
- `reasoning_effort: "none"` worked for you earlier (your own memory note from the PR #19 decider test). I found no doc confirming it in the README fetch. The README fetch was truncated, so UNVERIFIED in docs.
- A release note says a per-request budget field in chat completions was previously ignored. Only the server-level default and an Anthropic-style alias were read, and not the canonical `reasoning_budget_tokens`. This was fixed in a recent build (release b9982 per search snippet: https://newreleases.io/project/github/ggml-org/llama.cpp/release/b9982). Your build b12292 should be newer, but test it.

Does N>0 truncate cleanly?
- Not guaranteed. A maintainer (aldehir) explained in https://github.com/ggml-org/llama.cpp/issues/22717 that the model does not know its window is limited. Without a message, llama.cpp forcibly emits `</think>` and the model may keep reasoning inside the answer. The budget message nudges it to stop.
- In the same issue, `--reasoning-budget 0` was reported not to disable thinking after the fix. aldehir recommended `--reasoning off` or the template variable instead. In that issue `--reasoning auto` plus `enable_thinking:false` worked, but `--reasoning on` did not.
- A bug in build b9020 made the budget produce garbage (`'/'''/`), fixed by PR #22740 (same issue). Another report: builds after 2026-04-10 enabled the budget sampler and a Qwen 3.5 27B run hung for 50+ minutes (https://github.com/antoinezambelli/forge/issues/54). Both predate b12292, but budget handling has churned. Test on the dev split before trusting it.
- Conclusion: N>0 plus `--reasoning-budget-message` is supported and usually yields an answer. It is a mitigation, not clean. Treat it as an experiment arm, not a default.

## 3. Known issues

- Loops across Qwen3.5/3.6 in llama.cpp and LM Studio. Examples: https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1604 (qwen3.5-9b Q4_K_M, reported by a user), https://forum.level1techs.com/t/llama-cpp-qwen-devolves-into-repeating-s/254357, https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/discussions/2.
- Quantization: one NVIDIA forum case says Q5_K_XL ran a prompt 50/50 fine (https://forums.developer.nvidia.com/t/qwen-qwen3-6-35b-a3b-and-fp8-has-landed/366822/180). That is weak evidence. I found no source proving Q4_K_M makes loops worse. UNVERIFIED. Unsloth suggests `--cache-type-k bf16 --cache-type-v bf16` for gibberish output (https://unsloth.ai/docs/models/qwen3.5.md). Your KV cache type is not in your flags, so it is default f16.
- Speculative decoding/MTP: MTP landed in llama.cpp in PR #22673 (https://github.com/ggml-org/llama.cpp/pull/22673). PR #23269 notes parallel decoding with MTP is suboptimal and was fixed for correctness (https://github.com/ggml-org/llama.cpp/pull/23269). I found no report tying Qwen3.5 reasoning loops to MTP. Verification of the draft path is lossless in theory, so it should not change the output distribution, but this is UNVERIFIED for this build. Cheap check: run one failing prompt with and without the draft flags, same seed.
- Long RAG prompts: no specific source found. The "need to check if..." tail is typical of the model re-verifying source text. UNVERIFIED as a cause. A tight, source-heavy prompt plus a thinking model makes long deliberation likely.
- Windows quoting for `--chat-template-kwargs` needs escaped quotes in PowerShell (https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/discussions/2).

## 4. LDR specifics

From https://raw.githubusercontent.com/LearningCircuit/local-deep-research/main/src/local_deep_research/config/llm_config.py:
- `ProcessingLLMWrapper._normalize_response` strips `<think>` tags from string `.content` with `remove_think_tags`. It only looks at content. If content is empty because llama-server moved everything to `reasoning_content`, LDR gets an empty string. LDR does not read `reasoning_content`.
- `get_llm` has no `max_tokens` parameter. The cap comes from each provider's `compute_max_tokens` in `providers/_helpers`. Your 6000 is set there or via settings, so check it.
- `reasoning_effort` and `thinking_budget` are normalized in config (thinking_budget has a minimum of 1024). Per-provider translation lives in provider code, which I did not read. Whether the openai_endpoint provider forwards them is UNVERIFIED.
- `extra_body` and `model_kwargs` are forwarded to factories that accept them. This is a likely route for `chat_template_kwargs`, but I did not confirm the openai_endpoint provider accepts it. UNVERIFIED.
- The README (https://github.com/LearningCircuit/local-deep-research) says the llama.cpp provider uses HTTP to llama-server's OpenAI endpoint. Its headline benchmarks used Qwen3.5-9B through Ollama. No LDR doc on thinking-model settings was found.
- Simplest robust path: disable thinking server-side, so LDR never sees a reasoning-only response. Options: llama-swap per-model flags `--reasoning off` or `--chat-template-kwargs '{"enable_thinking":false}'`.

## 5. Recommendation, ranked

1. Turn thinking off for the LDR pipeline (llama-swap entry for this role: `--reasoning off`, or `--chat-template-kwargs "{\"enable_thinking\":false}"`). Gemma 4 E4B without thinking already gives 50/50 reports, so the pipeline works without thinking. Also keep a non-thinking sampling set: Qwen's non-thinking general is temp 0.7, top_p 0.8, top_k 20, presence_penalty 1.5.
2. If thinking is wanted: presence_penalty 1.0-1.5 with temp 1.0 (Qwen's general thinking row), and raise max_tokens to 16k-32k, with `-c` big enough (prompt several thousand tokens plus 32k output fits in 32768 only barely, so raise `-c` or cap at about 16k).
3. If a cap is wanted: `--reasoning-budget 3000` with a `--reasoning-budget-message` such as "Considering the limited time, I must answer now." Verify an answer appears.
4. Make LDR treat empty content plus finish_reason length as a hard failure (log it) rather than silently producing no report. Do not edit LDR; that is a note for later.
5. Quantization (Q5/Q6 instead of Q4_K_M) and MTP off are the last suspects. Test only if 1-3 do not separate the cause.

## Dev-split experiment (reasoning vs budget)

Same dev questions, same seed where possible, one change per arm. Measure: share of calls with finish_reason length, empty-content rate, reports produced, completion tokens, and verify results. Do not use the held-out/frozen split, and do not add models to vault.toml.

| Arm | Change | If it fixes length-hits |
|---|---|---|
| A | baseline (6000, temp 0.6, pp 0) | reference |
| B | thinking off | pipeline works without thinking; thinking was the cost |
| C | max_tokens 16000 (or 32000 with larger -c) | budget problem: loops disappear and calls end on stop |
| D | presence_penalty 1.5, temp 1.0, max 6000 | reasoning/sampling problem: fewer loops at the same budget |
| E | `--reasoning-budget 3000` plus message | clean cap works; answers appear |
| F | baseline minus draft flags | MTP interaction (only if A still looks odd) |

Reading the results: if C ends on stop for most calls while the length tails stay below about 15k tokens, it is budget. If C still loops to the new cap and D fixes it, it is a reasoning/sampling issue. If B is best on cost and quality, adopt B for this pipeline.

Caveat for the user: passing verification only shows the checker accepts a report, not that every sentence is true.

## Not verified

- Per-request `reasoning_effort` and `reasoning_budget_tokens` behavior in b12292 (README fetch was truncated).
- Whether LDR's openai_endpoint provider forwards extra_body/chat_template_kwargs.
- Any causal link of Q4_K_M or MTP to the loops.
- Whether llama-server applies request presence_penalty with your settings.
