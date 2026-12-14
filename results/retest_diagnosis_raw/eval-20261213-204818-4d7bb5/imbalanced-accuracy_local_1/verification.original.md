# Citation check

- Claims: 27
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 82% (22 supported, 4 partial, 1 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0 of 25 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 unsupported, 4 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) GNUS produced inconsistent results compared to SMOTE and ADASYN . [4]
  - [4] partial. the decider doubts it (p 0.04, confidence 0.74); The source explicitly states that GNUS produced inconsistent results while noting significant fluctuations in specific performance metrics.
- **partial** (0 of 1 sources) Tuned_XGB_SMOTE significantly outperformed Tuned_RF_GNUS, establishing itself as the most effective strategy for datasets with extreme class imbalance . [4]
  - [4] partial. the decider doubts it (p 0.21, confidence 0.25); The source explicitly states that SMOTE-enhanced XGBoost is the most effective strategy for datasets with extreme class imbalance (1% churn rate).
- **unsupported** (0 of 1 sources) All three strategies generally outperform the baseline scenario of no-intervention in handling class imbalance . [5]
  - [5] unsupported. The provided text lists the methods and experimental setup but does not state the result that all three strategies outperform the baseline.
- **partial** (0 of 1 sources) ROC AUC is insensitive to changes in class composition, which can make it misleadingly high as a metric choice for very unbalanced classes . [7]
  - [7] partial. The passage confirms the insensitivity claim but relies on a reference rather than stating directly that this makes the metric misleadingly high for unbalanced classes.
- **partial** (0 of 1 sources) Don't use accuracy, precision, recall, sensitivity, specificity, or the F1 score without considering their limitations in imbalanced contexts . [6]
  - [6] partial. the decider doubts it (p 0.13, confidence 0.46); The source explicitly advises against using these specific metrics in the context of imbalanced data discussions.
