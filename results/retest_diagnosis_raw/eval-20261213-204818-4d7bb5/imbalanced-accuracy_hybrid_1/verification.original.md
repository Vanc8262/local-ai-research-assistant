# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 90% (17 supported, 2 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 33 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 4 sources) The "Lazy" Majority Model: A model that completely ignores the minority class and always predicts the majority class can look statistically impressive on paper—achieving 99% or 99.9% accuracy—while entirely failing to catch a single instance of the rare event . [2][3][13][17]
  - [2] partial. missing: 99.9. source does not mention 99.9; The passage explicitly describes a model that ignores the minority class, achieving 99% accuracy while detecting zero instances of the rare event.
  - [3] partial. missing: 99%, 99.9. source does not mention 99%, 99.9; The passage confirms that ignoring the minority class allows a model to appear good despite failing to detect the rare event.
  - [13] partial. missing: 99%, 99.9. source does not mention 99%, 99.9; The passage explicitly states that a naive model predicting the majority class achieves high accuracy while failing to detect the minority class events.
  - [17] partial. missing: 99.9. source does not mention 99.9; The passage explicitly states that high accuracy occurs when the majority class dominates, which implies the model ignores the minority class.
  - [2+3+13+17] partial. missing: 99.9. no source mentions 99.9; Sources collectively confirm that ignoring the minority class yields high accuracy (e.g., 99%) while failing to detect any minority instances.
- **partial** (0 of 3 sources) F1-Score: The harmonic mean of precision and recall, providing a single metric that evaluates minority class performance without being inflated by true negatives . [2][5][11]
  - [2] partial. The source confirms the definition regarding true negatives but omits the specific claim about evaluating minority class performance.
  - [5] partial. The passage confirms F1 is a harmonic mean balancing precision and recall for imbalanced data but does not explicitly state it evaluates minority class performance 'without being inflated by true negatives' as claimed.
  - [11] partial. The source confirms F1 is the harmonic mean of precision and recall and addresses imbalance, but does not explicitly state that it provides a single metric evaluating minority class performance 'without being inflated by true negatives'.
  - [2+5+11] partial. the decider doubts it (p 0.03, confidence 0.79); Sources 2, 5, and 11 collectively define the F1-score as the harmonic mean of precision and recall and explicitly state that it does not account for true negatives while reflecting false positives/negatives.
