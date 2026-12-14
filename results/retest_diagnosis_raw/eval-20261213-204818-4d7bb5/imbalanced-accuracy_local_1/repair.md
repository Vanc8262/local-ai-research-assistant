# Report repair

- Claims: 27 before, 25 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 82% before, 100% after
- Changes: 1 cited, 2 rewritten, 2 removed

## Changes

- **rewritten** GNUS produced inconsistent results compared to SMOTE and ADASYN .
  - now: GNUS produced inconsistent results [4].
  - why: the decider doubts it (p 0.04, confidence 0.74); The source explicitly states that GNUS produced inconsistent results while noting significant fluctuations in specific performance metrics.
- **removed** Tuned_XGB_SMOTE significantly outperformed Tuned_RF_GNUS, establishing itself as the most effective strategy for datasets with extreme class imbalance .
  - why: the decider doubts it (p 0.21, confidence 0.25); The source explicitly states that SMOTE-enhanced XGBoost is the most effective strategy for datasets with extreme class imbalance (1% churn rate).
- **removed** All three strategies generally outperform the baseline scenario of no-intervention in handling class imbalance .
  - why: The provided text lists the methods and experimental setup but does not state the result that all three strategies outperform the baseline.
- **cited** ROC AUC is insensitive to changes in class composition, which can make it misleadingly high as a metric choice for very unbalanced classes .
  - now: ROC AUC is insensitive to changes in class composition, which can make it misleadingly high as a metric choice for very unbalanced classes [4].
  - why: The passage explicitly states that ROC AUC is less reliable than PR AUC for severe class imbalance, supporting the claim that it can be misleading in such scenarios.
- **rewritten** Don't use accuracy, precision, recall, sensitivity, specificity, or the F1 score without considering their limitations in imbalanced contexts .
  - now: Don't use accuracy, precision, recall, sensitivity, specificity, or the F1 score [6].
  - why: the decider doubts it (p 0.13, confidence 0.46); The source explicitly advises against using these specific metrics in the context of imbalanced data discussions.
