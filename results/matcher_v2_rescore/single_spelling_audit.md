# Single-spelling expect groups

single-spelling groups: 46

| file | question | term | v2 rules that can widen it | proposed extra spellings |
|---|---|---|---|---|
| bench_test_questions.toml | asyncio-single-thread | event loop | plural, lemma | asyncio loop (event-loop now covered by v2) |
| bench_test_questions.toml | asyncio-single-thread | await | plural, lemma | none (awaits/awaiting covered by v2) |
| bench_test_questions.toml | mutation-testing | mutant | plural, lemma | mutated version, mutated copy |
| bench_test_questions.toml | mutation-testing | mutation score | plural, lemma | mutation coverage, kill rate, kill ratio |
| bench_test_questions.toml | s3-read-after-write | 2020 | number | none |
| bench_test_questions.toml | temperature-top-p | softmax | plural, lemma | none (soft-max covered by v2) |
| bench_test_questions.toml | mcp-protocol | 2024 | number | none |
| bench_test_questions.toml | swe-bench | GitHub | plural, lemma | none |
| bench_test_questions.toml | ragas-metrics | faithfulness | plural, lemma | faithful, factual consistency |
| bench_test_questions.toml | ragas-metrics | context precision | plural, lemma | none (context_precision covered by v2) |
| bench_test_questions.toml | ragas-metrics | context recall | plural, lemma | none (context_recall covered by v2) |
| bench_test_questions.toml | ollama-packaging | Modelfile | plural, lemma | model file |
| bench_test_questions.toml | ollama-packaging | GGUF | plural, lemma | none |
| bench_test_questions.toml | ollama-packaging | 11434 | number | none (11,434 covered by v2) |
| bench_test_questions.toml | apple-mlx | unified memory | plural, lemma | UMA, shared CPU and GPU memory |
| bench_test_questions.toml | apple-mlx | NumPy | plural, lemma | none |
| bench_test_questions.toml | apple-mlx | Metal | plural, lemma | MPS, Metal Performance Shaders |
| bench_test_questions.toml | sql-window-functions | PARTITION BY | plural, lemma | partitioned by, within partitions (Van to decide: describes the idea, not the SQL clause) |
| heldout_questions.toml | bm25 | term frequency | plural, lemma |  |
| heldout_questions.toml | hnsw | greedy | plural, lemma |  |
| heldout_questions.toml | flash-attention | SRAM | plural, lemma |  |
| heldout_questions.toml | dpo | reward model | plural, lemma |  |
| heldout_questions.toml | dpo | reinforcement learning | plural, lemma |  |
| heldout_questions.toml | react-pattern | reasoning | plural, lemma |  |
| heldout_questions.toml | react-pattern | observation | plural, lemma |  |
| heldout_questions.toml | react-pattern | thought | plural, lemma |  |
| heldout_questions.toml | free-threaded-python | 3.13 | number |  |
| heldout_questions.toml | polars-lazy | collect | plural, lemma |  |
| heldout_questions.toml | cap-theorem | consistency | plural, lemma |  |
| heldout_questions.toml | cap-theorem | availability | plural, lemma |  |
| heldout_questions.toml | shap | Shapley | plural, lemma |  |
| heldout_questions.toml | shap | additive | plural, lemma |  |
| heldout_questions.toml | hyde | zero-shot | normalized, plural, lemma |  |
| research_questions.toml | python-315 | 3.15 | number |  |
| research_questions.toml | python-315 | UTF-8 | normalized, plural, number |  |
| research_questions.toml | lora-vs-qlora | double quantization | plural, lemma |  |
| research_questions.toml | lora-vs-qlora | paged optimizer | plural, lemma |  |
| research_questions.toml | aws-pillars | operational excellence | plural, lemma |  |
| research_questions.toml | aws-pillars | security | plural, lemma |  |
| research_questions.toml | aws-pillars | reliability | plural, lemma |  |
| research_questions.toml | aws-pillars | performance efficiency | plural, lemma |  |
| research_questions.toml | aws-pillars | cost optimization | plural, lemma |  |
| research_questions.toml | aws-pillars | sustainability | plural, lemma |  |
| research_questions.toml | gguf-quants | Q4_K_M | normalized, number |  |
| research_questions.toml | gguf-quants | Q8_0 | normalized, number |  |
| research_questions.toml | self-rag | reflection token | plural, lemma |  |

Proposals are filled in for the 18 test-split groups only. They are proposals for a later bench version (bench v1 is frozen: rule 4), not edits.

## v2 leaks (a term matches its own question text under v2)

- heldout_questions.toml: pandas-arrow: pyarrow
- heldout_questions.toml: k-fold-cv: folds
- heldout_questions.toml: hyde: hypothetical document
- heldout_questions.toml: hyde: embedding
- heldout_questions.toml: hyde: embeddings
- research_questions.toml: python-315: 3.15
- research_questions.toml: gguf-quants: Q4_K_M
- research_questions.toml: gguf-quants: Q8_0

All of these except `folds` (k-fold-cv) already match under v1, so v2 adds one leak, on a dev question. The test split has no leak under v1 or v2.
