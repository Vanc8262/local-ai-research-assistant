# Search gap dev runs (qwen-9b, plain and with Tavily fallback)

Two runs of the 25 public dev questions, one run per question, at commit 6033a58 (PR #45, the search gap fix) with a clean tree. They used no test attempts and did not touch `results/bench_ledger.csv`.

| | R: plain | RF: `--tavily-fallback` |
|---|---|---|
| Eval | `eval-20261214-213606-d0ae8f` | `eval-20261215-064249-2628e8` |
| Finished (New York time) | 2026-12-14 22:44 | 2026-12-15 08:03 |
| Reports finished / eval aborted | 25 of 25 / no | 25 of 25 / no |
| **Facts right (95% CI)** | **79.0% (66.3–89.7)** | **84.7% (77.3–91.7)** |
| Errors through, pooled (95% CI) | 3.9% (1.2–8.5), 20 of 514 | 2.6% (1.4–4.1), 14 of 543 |
| Check errors | 0 of 573 claims | 0 of 587 claims |
| Median minutes per report | 2.4 | 2.9 |
| Lowest free RAM | 2,094 MB | 1,875 MB (under the 2,048 MB fit limit) |
| Tavily topped up | 0 of 125 searches | 55 of 125 searches (44%) |
| Came back empty | 3 of 125 | 0 of 125 |
| Largest research prompt | 8,502 tokens | 20,259 tokens |

Against the target (RF facts right at least 85%, Tavily topping up fewer than half of the searches): facts right is 84.67%, just under; the Tavily share is met.

RF minus R is +5.7 points, paired bootstrap 95% CI -5.0 to +17.7, so 25 questions with one run each do not show that the fallback helps. 6 questions went up, 5 went down and 14 stayed the same.

A referee pass means the referee accepted the report, not that every sentence is true.

## Commands

`QWEN_GGUF`, `GEMMA_GGUF` and `NOMIC_GGUF` were set to the files `scripts/start_llama_swap.ps1` serves.

```powershell
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev --preflight
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev
.\.venv\Scripts\python.exe -m assistant eval --bench evals/bench_v1.toml --candidate qwen-9b --split dev --tavily-fallback
.\.venv\Scripts\python.exe -m assistant referee runs/eval-<id> --bench evals/bench_v1.toml
.\.venv\Scripts\python.exe -m assistant scorecard runs/eval-<id> --bench evals/bench_v1.toml --out results/search_gap_dev/scorecard_<R|RF>.md
```

The preflight failed on RAM only (1,955 MB and 2,029 MB on two of its three questions). Van chose to run anyway.

## Facts right per question

| Question | R | RF |
|---|---|---|
| python-315 | 100% | 67% |
| lora-vs-qlora | 75% | 100% |
| aws-pillars | 100% | 100% |
| gguf-quants | 75% | 75% |
| self-rag | 100% | 100% |
| bm25 | 100% | 100% |
| hnsw | 75% | 50% |
| flash-attention | 75% | 75% |
| rope | 75% | 100% |
| kv-cache | 100% | 100% |
| speculative-decoding | 100% | 100% |
| moe-routing | 0% | 67% |
| dpo | 75% | 75% |
| react-pattern | 100% | 100% |
| free-threaded-python | 100% | 100% |
| pandas-arrow | 33% | 67% |
| polars-lazy | 67% | 100% |
| cap-theorem | 100% | 75% |
| k8s-hpa | 75% | 50% |
| terraform-state | 50% | 50% |
| shap | 100% | 100% |
| k-fold-cv | 100% | 100% |
| hyde | 100% | 67% |
| cross-encoder-rerank | 0% | 100% |
| gptq-awq | 100% | 100% |

## Kept sources

| Source | R | RF |
|---|---|---|
| tavily | 0 | 186 |
| searxng | 182 | 184 |
| kiwix_wikipedia | 25 | 43 |
| kiwix: ai.stackexchange | 7 | 10 |
| kiwix: datascience.stackexchange | 10 | 9 |
| kiwix: stats.stackexchange | 7 | 7 |
| kiwix: devdocs (python, terraform, kubernetes, pytorch) | 7 | 12 |
| stackexchange (live) | 10 | 7 |
| github | 8 | 9 |
| openalex | 3 | 2 |
| hackernews | 1 | 0 |
| arxiv | 0 | 0 |
| Total | 260 | 469 |

## Does LDR cut hits?

The "Retriever 'pages' returned N previews" lines were not available: LDR prints them to stderr, and `assistant/research.py` drops stderr when a run succeeds. The run logs give this instead:

- **At `search.max_results = 26`: no cut.** A single search returned at most 8 hits (R) and 9 hits (RF). The largest batch, a first search plus the seed search, is at most 16 (R) and 18 (RF). In RF, `rope` kept 30 results, which a cap of 10 per batch could not produce. This is worked out from the logs and LDR's code, not read from LDR's own count.
- **A later limit does bind.** LDR's relevance filter reads only the first 30 pooled results of a question (`search.cross_engine_max_context_items`, default 30). In RF its list was exactly 30 long on 16 of 25 questions; in R it never reached 30 (at most 26). Results past the 30th, which come from the last searches, are not shown to the filter. How many were lost is not logged.

## Other notes

- The runs are not independent: RF reused cached results for 57 of its 125 SearXNG and Kiwix lookups.
- Live Stack Exchange returned nothing for 107 of 125 searches in R and 89 in RF. RF also had 20 Stack Exchange errors (8 HTTP 400, 11 HTTP 429, 1 timeout).
- 1 of the 55 Tavily top-ups failed with a connection error, so 54 returned results.
- The RF scorecard row says `fail: ram` and `miss`. On the dev split the pass line doesn't count.
- `scorecard_R.*` and `scorecard_RF.*` are the scorecards. Each eval folder holds `summary`, `referee`, `ram.csv` and `manifest.json`. Each run folder holds report.md, referee.json, sources.json (strings over 4,000 characters are cut), repair.json, verification.md and run_log.jsonl. pages/ and result.json are left out.
