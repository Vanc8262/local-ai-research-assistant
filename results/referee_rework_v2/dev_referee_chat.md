# Referee calibration: referee

**PASS**

- supported recall: 129 of 134 = 0.963; 95% interval 0.916 to 0.984; minimum 0.9 (pass)
- not_supported recall: 66 of 76 = 0.868; 95% interval 0.774 to 0.927; minimum 0.85 (pass)
- supported recall per distinct sentence (first pair by pair_id): 118 of 122 = 0.967; 95% interval 0.919 to 0.987
- not_supported recall per distinct sentence (first pair by pair_id): 33 of 41 = 0.805; 95% interval 0.660 to 0.898
- labelled unclear (excluded): 0
- judgements that failed (gateway or reply errors, counted as misses): 0
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: chat (setup hash a68f317aa16b680a09cd382f71a57072148fef76b316a111eb6f37d8a164bfa6)
- referee GGUF sha256: cd76ec205963b3b33350093e6904d9de16c4e666fd104e1f632d25c7f15f2a13

## Agreement with the labels

- judged pairs: 210 (pairs labelled unclear are not judged)
- Cohen's kappa (labels vs verdicts): 0.843 (over supported, not_supported, unclear)
- balanced accuracy: 0.916 (mean of the two recalls)
- minutes per 100 judged pairs (remark-rule pairs excluded): 142.4 (summed judge time)
- referee_failed: 0 of 210 (0.0%)
- quote_unmatched: 3
- caught by the remark rule ("remark about sources"): 13 of 210 (6.2%); 13 of them labelled not_supported

Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)

| label \ verdict | supported | not_supported | unclear |
|---|---|---|---|
| supported | 129 | 5 | 0 |
| not_supported | 10 | 66 | 0 |
| unclear | 0 | 0 | 0 |

A referee pass means the referee accepted the report, not that every sentence is true.
