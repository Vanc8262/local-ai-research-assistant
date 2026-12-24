# Matcher v2 re-score of bench v1 round 1 and the retests (2026-12-21)

No model, eval, referee or llama-swap was run. The tool read saved files only:
`python -m assistant matcher rescore <3 eval dirs> --out results/matcher_v2_rescore --trace facts_trace_groups.csv`
and `python -m assistant matcher audit`. Inputs: the raw copies on branch `claude/project-thread-lgyybh`
(`results/retest_diagnosis_raw/`: Gemma round 1 `eval-20261212-223816-5d9520`, Gemma retest
`eval-20261213-162847-f7a825`, Qwen retest `eval-20261213-204818-4d7bb5`) and the per-fact trace on
`claude/project-thread-kdb8w6` (`results/retest_diagnosis/facts_trace_groups.csv`).

Bench v1 scores and the ledger are not changed. Matcher v2 is opt-in (`matcher_version = 2` in a bench toml,
or `matcher_version=2` from code). Under the bench rules a scoring change is a new bench version, so v2
numbers are not compared with v1.

## Files

- `per_fact.csv`: one row per expect group per run (588), with v1 and v2 hits under the referee rule
  (supported statements, the facts_right score) and the body rule (Stage 2), the v2 match kind, term and
  snippet, `matcher_version_old`/`matcher_version_new`, and the trace's v1 category.
- `new_matches.csv`: the rows where v2 hits and v1 doesn't, with an empty `van_verdict` column for Van.
- `summary.md`: facts right under v1 and v2 per eval and mode.
- `single_spelling_audit.md`: the 46 single-spelling groups (18 in the test split) with proposed extra
  spellings for the 18 test-split groups, and the v2 leak check.

## Findings

1. **The matcher is not why local facts right is low.** v2 adds 2 matches out of 588 facts, both in
   Gemma round 1 local. Recomputing v1 matches every run's saved facts_right (150 of 150).
   - mutation-testing: "killing them" now matches `kill` (lemma). This looks right.
   - sql-window-functions: "a row number to each row" now matches `ROW_NUMBER` (the underscore becomes a
     space). This looks wrong to me: the sentence is plain English, not the SQL function.
   - Gemma round 1 local facts right would go from 52.9% to 55.3% if both are accepted, or to 53.9% if only
     the first is. The Gemma and Qwen retests don't change at all.
2. **Most single-spelling misses are real content gaps.** In the local runs, `softmax`, `Modelfile`,
   `11434` and `Metal` are missed in 3 of 3 runs, `await` and `2020` in 2 of 3, and `PARTITION BY` in 2 of 3. I checked the
   proposed aliases against every statement. Only "partitions" or "partitioned" would add hits (they appear in supported statements of the
   missed sql-window-functions runs), and those describe the idea of partitioning, not the SQL clause. That one is Van's call.
3. **Something outside the matcher costs the hybrid reference row.** On ragas-metrics, all three hybrid reports name faithfulness, answer relevancy, context precision and context recall. The facts_right count is 0 of 4 anyway, because the names sit in list items or headings that the statement parser doesn't treat as statements (trace category `in_report_rejected:not_a_statement`). The body rule finds all four. This affects
   the hybrid reference row on that question. The candidate scores aren't affected.
4. **Leaks.** The test split has no expected term that appears in its own question, under v1 or v2. v2 adds one leak, on a dev question:
   `folds` matches "k-fold" (k-fold-cv). The other 7 listed leaks already match under v1.
5. **The matcher code.** `fact_pattern` already ran `re.escape` on every term, and matcher v2 escapes every term and form too.
   `assistant/referee.py:446` uses the shared pattern for the bench's facts right: a group counts when any
   term matches any statement the referee judged supported. The other users are Stage 2's
   `Question.facts_found` (report body) and the test-split leak test.
6. **Repair is not broken.** It acts only on claims the verify step failed. When verify flags a claim, repair makes a model call (Gemma retest
   python-mro local: one repair call, one removal). When verify flags nothing, it makes none (apple-mlx local). In 15 of 25 Gemma
   retest local runs verify flagged nothing, which is why the median repair time is 1 s. The 4.5% "flagged" is the
   referee's not_supported share. A different checker (MiniCheck) measures it after repair, so repair never sees
   it. Nothing was changed in repair. Tests now pin both cases.

A referee pass means the referee accepted the report, not that every sentence is true.
