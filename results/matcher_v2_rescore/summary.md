# Matcher v2 re-score

Bench v1 ledger scores are not changed by this tool. Matcher v2 numbers are not comparable with v1 numbers under the bench rules (a scoring change is a new bench version).

| eval | mode | runs | facts_right v1 (referee) | facts_right v2 (referee) | body v1 | body v2 | new matches by kind |
|---|---|---|---|---|---|---|---|
| eval-20261212-223816-5d9520 | hybrid | 25 | 0.791 | 0.791 | 0.871 | 0.871 | none |
| eval-20261212-223816-5d9520 | local | 25 | 0.529 | 0.553 | 0.529 | 0.553 | lemma: 1, normalized: 1 |
| eval-20261213-162847-f7a825 | hybrid | 25 | 0.861 | 0.861 | 0.901 | 0.901 | none |
| eval-20261213-162847-f7a825 | local | 25 | 0.492 | 0.492 | 0.505 | 0.505 | none |
| eval-20261213-204818-4d7bb5 | hybrid | 25 | 0.823 | 0.823 | 0.891 | 0.891 | none |
| eval-20261213-204818-4d7bb5 | local | 25 | 0.569 | 0.569 | 0.569 | 0.569 | none |

Means are over the runs with a referee.json whose facts_right is not null.

v1 recompute equals referee.json facts_right: 150 of 150 runs agree.

Runs skipped (question id not in evals/*questions*.toml): 0
