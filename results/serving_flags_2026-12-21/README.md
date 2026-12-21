# Serving flags probe, Qwen3.5 9B + MTP draft (2026-12-21, dev only)

`scripts/serving_flags_probe.py run`, llama.cpp b12292, RTX 3060 12 GB, 16 GB RAM. Each variant is the
llama-swap `qwen3.5-9b` entry (32K, `lean`, MTP draft n-max 2) with one change. One run per variant; Edge
was open throughout. Decode speeds vary by about ±5% between runs, so differences that small are noise.
No bench split, no ledger attempt, no defaults changed.

See `table.md` for the full table. Notes:

- **lm-none**: lowest free RAM 8.6 GB against 3.8 to 4.2 GB for mmap, and no swap growth. Speed is unchanged (prefill 16K -1%).
- **lazy**: no effect. Qwen3.5 9B has no tensors large enough for it to matter.
- **cache-disk**: the flag is missing from b12292. Upstream added it in b13372 ("server: implement disk cache", #32303).
- **cram512-ctxcp2**: no measurable change. The probe never resends a prompt, so it doesn't exercise the prompt cache.
- **ctx-48k**: +590 MB VRAM (8.4 GB peak). At a 41,919-token prompt, decode ran at 56 tok/s and prefill at 1,394 tok/s.
- **ctx-64k**: +1.2 GB VRAM (9.0 GB peak). At a 55,863-token prompt, decode ran at 51.5 tok/s and prefill at 1,319 tok/s.
- **reasoning-off**: no thinking at all. The sanity answers took 3 to 16 tokens instead of 131 to 384. The speed columns there are measured on short replies, and draft acceptance falls to 55%.
- **seed**: two identical requests gave identical text. Without it they don't.
- Every variant loaded and passed sanity 3/3. MTP was active in all of them: draft acceptance lines appear in each server.log, at 73 to 80% with thinking on.
- The base variant's 19 s load was a cold file cache, because it ran first. The others loaded in 6 to 8 s.
