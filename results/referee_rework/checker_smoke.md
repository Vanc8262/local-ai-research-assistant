# Grounding checkers: downloads and 5-pair mechanics check (plan Task 8)

2026-12-06, Van-Desktop (RTX 3060 12 GB, 16 GB RAM), llama.cpp b12292 via llama-swap.

## Files

| checker | file | quant | size (bytes) | sha256 | source |
|---|---|---|---|---|---|
| Bespoke-MiniCheck-7B | `D:\models\bespokelabs\bespoke-minicheck-7b-q8_0.gguf` | Q8_0 | 8224293184 | `807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1` | Ollama library `bespoke-minicheck:7b-q8_0`, blob https://registry.ollama.ai/v2/library/bespoke-minicheck/blobs/sha256:807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1 (no Hugging Face GGUF exists) |
| Granite Guardian 3.3 8B | `D:\models\ibm-granite\granite-guardian-3.3-8b-Q6_K.gguf` | Q6_K | 6705466464 | `4b4da519efeaa6681d700a437b16a263f813376151c2a2a4a8dd7bb03623e34f` | https://huggingface.co/ibm-granite/granite-guardian-3.3-8b-GGUF/resolve/main/granite-guardian-3.3-8b-Q6_K.gguf (repo revision 8c87479a2dc329e4e362a6e5dda7e7de3e0372b2) |

Both hashes match the published digests (the Ollama blob name and the Hugging Face LFS oid).
Guardian is Q6_K rather than Q8_0 (8.68 GB), which with the 8K context would need about 10.5 of the 12 GB.
`MINICHECK_GGUF` and `GUARDIAN_GGUF` are set as user environment variables to these paths.

## Mechanics check

Five pairs from `results/calibration_v1.csv`, `random.Random(20261206).sample(rows, 5)`, passages built
the way the referee builds them (`referee_passages` over `stored_source_text`), requests as in
`referee.CHECKER_REQUESTS` (temperature 0, seed, logprobs, top_logprobs 10), sent straight to llama-swap.
No verdicts or probabilities were printed or compared with labels; only the shape of the reply.

### Bespoke-MiniCheck-7B: works only with the system prompt added

The GGUF's chat template is plain ChatML with no system prompt. Ollama ships MiniCheck with this system
message (blob `016aea4b`), which llama-server does not add:

> Determine whether the provided claim is consistent with the corresponding document. Consistency in this context implies that all information presented in the claim is substantiated by the document. If not, it should be considered inconsistent. Please assess the claim's consistency with the document by responding with either "Yes" or "No".

| request | first token yes/no | yes and no both in top_logprobs |
|---|---|---|
| as coded (user message `Document: ...\nClaim: ...` only) | 4 of 5 (pair 3 answered "The claim ...") | 4 of 5 |
| same user message plus the system message above | 5 of 5 | 5 of 5 |

The reply is "Yes," or "No," (yes/no token first, a comma second), so `max_tokens = 2` is enough.
Fix needed in code: add that system message to `CHECKER_REQUESTS["minicheck"]["messages"]`.

### Granite Guardian 3.3 8B: format accepted, `max_tokens` too small

With `--jinja`, the `context` role plus `chat_template_kwargs = {"guardian_config": {"criteria_id": "groundedness"}, "think": false}`
is accepted (HTTP 200), and the template's scoring schema confirms the meaning: "If the last assistant's text
meets the criteria, return 'yes'", where the groundedness criterion describes an ungrounded text. So "yes" means
ungrounded, as coded (`yes_means = "not_supported"`).

The reply has an empty think block first:
`\n<think>\n</think>\n<score> yes|no </score>`. The yes/no token is the 12th or 13th token, so with
the coded `max_tokens = 5` the answer never arrives: 0 of 5 pairs had a yes/no token. With `max_tokens = 40`,
5 of 5 had it, with both yes and no in its top_logprobs (16-17 completion tokens).
Fix needed in code: `CHECKER_REQUESTS["granite-guardian"]["max_tokens"]` (and the referee-guardian tier's
`max_tokens = 5` in assistant.toml) to about 20. `support_probability` already skips to the first yes/no token.

## Resources

| | VRAM in use (of 12288 MiB) | free RAM | seconds per pair (after load) | first call (load) |
|---|---|---|---|---|
| before (nothing loaded) | 460 MiB | 10.1 GB | | |
| MiniCheck Q8_0, -c 8192 | 9193 MiB | 2.4 GB (the mmapped file sits in page cache) | 0.8-1.1 s (320-1970 prompt tokens, 2 out) | 20 s |
| Guardian Q6_K, -c 8192 | 8378 MiB | 3.4 GB | 1.1-2.0 s (470-2360 prompt tokens, 17 out) | 20 s |
