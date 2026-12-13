# Referee calibration: referee

**FAIL**

- supported recall: 121 of 126 = 0.960; 95% interval 0.910 to 0.983; minimum 0.9 (pass)
- not_supported recall: 21 of 34 = 0.618; 95% interval 0.450 to 0.761; minimum 0.85 (fail)
- supported recall per distinct sentence (first pair by pair_id): 121 of 126 = 0.960; 95% interval 0.910 to 0.983
- not_supported recall per distinct sentence (first pair by pair_id): 21 of 34 = 0.618; 95% interval 0.450 to 0.761
- labelled unclear (excluded): 0
- judgements that failed (gateway or reply errors, counted as misses): 0
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: chat (setup hash a68f317aa16b680a09cd382f71a57072148fef76b316a111eb6f37d8a164bfa6)
- referee GGUF sha256: cd76ec205963b3b33350093e6904d9de16c4e666fd104e1f632d25c7f15f2a13

## Agreement with the labels

- judged pairs: 160 (pairs labelled unclear are not judged)
- Cohen's kappa (labels vs verdicts): 0.632 (over supported, not_supported, unclear)
- balanced accuracy: 0.789 (mean of the two recalls)
- minutes per 100 judged pairs (remark-rule pairs excluded): 122.3 (summed judge time)
- referee_failed: 0 of 160 (0.0%)
- quote_unmatched: 0
- caught by the remark rule ("remark about sources"): 0 of 160 (0.0%); 0 of them labelled not_supported

Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)

| label \ verdict | supported | not_supported | unclear |
|---|---|---|---|
| supported | 121 | 5 | 0 |
| not_supported | 13 | 21 | 0 |
| unclear | 0 | 0 | 0 |

A referee pass means the referee accepted the report, not that every sentence is true.
