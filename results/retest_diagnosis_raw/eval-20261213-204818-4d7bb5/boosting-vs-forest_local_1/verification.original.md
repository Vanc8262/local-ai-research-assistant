# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 79% (11 supported, 0 partial, 3 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 11 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (3 unsupported)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unsupported** (0 of 1 sources) This approach differs from Random Forest primarily in how the models are combined and trained. [2] (inherited)
  - [2] unsupported. The provided text discusses Gradient Boosting and Random Forest differences regarding model combination and training style (additive vs bagging), but the specific passages are fragmented and do not explicitly state the claim comparing the two approaches.
- **unsupported** (0 of 1 sources) Bagging involves taking random samples of features and samples, fitting the model on each, and averaging the predictions . [3]
  - [3] unsupported. The source distinguishes between Bagged Boosted Trees and Boosted Bagged Trees, describing the latter (used by XGBoost/LightGBM) as fitting trees sequentially on residuals rather than independently on random samples.
- **unsupported** (0 of 2 sources) While XGBoost and LightGBM are often compared for their performance in specific domains like phishing detection or flight delay prediction, the fundamental mechanism of building an ensemble remains the sequential correction of residuals via gradient descent principles . [4][8]
  - [4] unsupported. The source explicitly states that gradient descent is not used in XGBoost, directly contradicting the claim that it relies on gradient descent principles for residual correction.
  - [8] unsupported. The provided passages discuss phishing detection applications and SHAP explainability but do not mention sequential correction of residuals or gradient descent principles.
