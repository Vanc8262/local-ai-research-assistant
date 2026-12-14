# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 94% (17 supported, 1 partial, 0 unsupported, 1 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0)
- Result: fails (1 partial, 1 unchecked)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unchecked** (0 of 2 sources) The final prediction is updated by scaling the new tree's output by the learning rate before adding it to the cumulative model sum ($\hat{f}_m(x) = \hat{f}_{m-1}(x) + \eta \cdot h_m(x)$) . [1][4]
  - [1] unchecked. model reply was not a verdict: ```json { "verdict": "supported", "quote": "The ensemble update at step m is: \hat{f}_m(x) = \hat{f}_{m-1}(x) + \eta \cdot h_m(x) where \eta is the learning rate (shrinkage) and h_m(x) is the new tree fit to the pseudo-residuals.", "reason": "The source provides the exact mathematical formula and de
  - [4] unchecked. model reply was not a verdict: ```json { "verdict": "supported", "quote": "The ensemble update at step m is: \hat{f}_m(x) = \hat{f}_{m-1}(x) + \eta \cdot h_m(x) where \eta is the learning rate (shrinkage) and h_m(x) is the new tree fit to the pseudo-residuals.", "reason": "The source provides the exact mathematical formula descri
- **partial** (0 of 2 sources) *Random Forest* usually builds deeper trees because its bagging mechanism naturally helps control variance without sacrificing individual tree complexity . [2][5]
  - [2] partial. the decider doubts it (p 0.07, confidence 0.65); The passage states that Random Forest trains hundreds of deep trees to reduce variance.
  - [5] partial. the decider doubts it (p 0.01, confidence 0.94); The source states that Random Forest typically uses deeper trees and its main statistical tendency is to reduce variance.
  - [2+5] partial. the decider doubts it (p 0.35, confidence 0.07); The source explicitly states that Random Forest trains deep trees and uses averaging to reduce variance.
