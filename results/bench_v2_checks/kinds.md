# Bench v2 check: kinds

**PASS**: 8 labels and 4 gaps listed from 75 local reports; Van reads them next

Run on 2026-12-24 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- Evals: eval-20261212-223816-5d9520, eval-20261213-162847-f7a825, eval-20261213-204818-4d7bb5, with 610 sentences as v1 counts them.
- PASS here only means the list is complete. Check 5 passes when Van has read it and none is a claim.
- A sentence that holds a gap and a claim is listed with its gap part; the claim is still judged.

## Labels

- eval-20261212-223816-5d9520, ragas-metrics (20261213-012555-3f6115): Faithfulness
- eval-20261212-223816-5d9520, ragas-metrics (20261213-012555-3f6115): Answer relevancy ,
- eval-20261212-223816-5d9520, ragas-metrics (20261213-012555-3f6115): Context precision and context recall
- eval-20261213-162847-f7a825, ragas-metrics (20261213-192156-5372c5): Context Precision
- eval-20261213-162847-f7a825, ragas-metrics (20261213-192156-5372c5): Context Recall
- eval-20261213-162847-f7a825, ragas-metrics (20261213-192156-5372c5): Context Entities Recall
- eval-20261213-162847-f7a825, ragas-metrics (20261213-192156-5372c5): Noise Sensitivity
- eval-20261213-162847-f7a825, ragas-metrics (20261213-192156-5372c5): Recall@K and MRR

## Gaps

- eval-20261213-162847-f7a825, solid-l-principle (20261213-170510-5049f4): The provided sources do not specify what the 'L' in the SOLID object-oriented design principles requires .
- eval-20261213-162847-f7a825, boosting-vs-forest (20261213-175425-784655): The sources do not provide a detailed description of how random forest constructs its ensemble compared to gradient boosting
- eval-20261213-204818-4d7bb5, semver-numbers (20261213-210012-3513eb): The provided sources do not contain information explaining what the three numbers of a semantic version such as 2.4.1 mean or when each should be increased .
- eval-20261213-204818-4d7bb5, solid-l-principle (20261213-210400-5e2be4): The provided sources do not state what the 'L' in the SOLID acronym requires, nor do they state who first stated the principle .

A referee pass means the referee accepted the report, not that every sentence is true.
