# Report repair

- Claims: 14 before, 11 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 79% before, 100% after
- Changes: 0 cited, 0 rewritten, 3 removed

## Changes

- **removed** This approach differs from Random Forest primarily in how the models are combined and trained.
  - why: The provided text discusses Gradient Boosting and Random Forest differences regarding model combination and training style (additive vs bagging), but the specific passages are fragmented and do not explicitly state the claim comparing the two approaches.
- **removed** Bagging involves taking random samples of features and samples, fitting the model on each, and averaging the predictions .
  - why: The source distinguishes between Bagged Boosted Trees and Boosted Bagged Trees, describing the latter (used by XGBoost/LightGBM) as fitting trees sequentially on residuals rather than independently on random samples.
- **removed** While XGBoost and LightGBM are often compared for their performance in specific domains like phishing detection or flight delay prediction, the fundamental mechanism of building an ensemble remains the sequential correction of residuals via gradient descent principles .
  - why: its rewrite failed too: The passage explicitly states that gradient descent is NOT used in XGBoost, which contradicts the implication in the claim that compares their performance mechanisms in a way supported by the text.; The source discusses the comparison of these models but does not explicitly mention that they are compared 'for their performance in specific domains like phishing detection' in the provided text.
