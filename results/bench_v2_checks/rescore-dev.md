# Bench v2 check: rescore-dev

**PASS**: qwen-9b, Tavily fallback on, 25 questions: facts right 84.7% under scoring 2

Run on 2026-12-24 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- Eval: eval-20261215-064249-2628e8, local mode. Candidate, search setup and questions: qwen-9b, Tavily fallback on, 25 questions.
- Errors through: 1.8%.
- Check 6 needs facts right of at least 74.7% from this candidate's new dev run with the full v2 setup (10 points below this run). This file doesn't make that comparison.
- A re-scored dev run is not a v2 bench score.

| Question | Facts right | Errors through | Sentences |
|---|---|---|---|
| aws-pillars | 100.0% | 2.5% | 40 |
| bm25 | 100.0% | 3.4% | 29 |
| cap-theorem | 75.0% | 0.0% | 16 |
| cross-encoder-rerank | 100.0% | 0.0% | 7 |
| dpo | 75.0% | 4.3% | 23 |
| flash-attention | 75.0% | 2.9% | 35 |
| free-threaded-python | 100.0% | 3.7% | 27 |
| gguf-quants | 75.0% | 0.0% | 14 |
| gptq-awq | 100.0% | 7.1% | 14 |
| hnsw | 50.0% | 0.0% | 14 |
| hyde | 66.7% | 0.0% | 20 |
| k-fold-cv | 100.0% | 4.5% | 22 |
| k8s-hpa | 50.0% | 9.1% | 11 |
| kv-cache | 100.0% | 0.0% | 13 |
| lora-vs-qlora | 100.0% | 0.0% | 19 |
| moe-routing | 66.7% | 0.0% | 10 |
| pandas-arrow | 66.7% | 1.4% | 70 |
| polars-lazy | 100.0% | 0.0% | 20 |
| python-315 | 66.7% | 0.0% | 1 |
| react-pattern | 100.0% | 3.1% | 32 |
| rope | 100.0% | 0.0% | 19 |
| self-rag | 100.0% | 0.0% | 15 |
| shap | 100.0% | 0.0% | 12 |
| speculative-decoding | 100.0% | 0.0% | 19 |
| terraform-state | 50.0% | 0.0% | 41 |

A referee pass means the referee accepted the report, not that every sentence is true.
