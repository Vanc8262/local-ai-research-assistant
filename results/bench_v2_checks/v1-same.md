# Bench v2 check: v1-same

**PASS**: 150 of 150 runs (1621 stored sentences) reproduced; the v1 scorecard is identical

Run on 2026-12-24 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- Evals: eval-20261212-223816-5d9520, eval-20261213-162847-f7a825, eval-20261213-204818-4d7bb5.
- The v1 prompt hash still matches: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63.
- The model was not asked: each stored P(supported) was replayed, and the splitter, remark rule, detail check, verdicts, facts and scorecard were worked out again. The stored files don't hold the passages the model read, so a change in the passages would show only through the detail check.

A referee pass means the referee accepted the report, not that every sentence is true.
