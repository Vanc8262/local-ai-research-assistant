# Referee calibration: referee-minicheck

**FAIL**

- supported recall: 95 of 134 = 0.709; 95% interval 0.627 to 0.779; minimum 0.9 (fail)
- not_supported recall: 73 of 76 = 0.961; 95% interval 0.890 to 0.986; minimum 0.85 (pass)
- supported recall per distinct sentence (first pair by pair_id): 86 of 122 = 0.705; 95% interval 0.619 to 0.779
- not_supported recall per distinct sentence (first pair by pair_id): 38 of 41 = 0.927; 95% interval 0.806 to 0.975
- labelled unclear (excluded): 0
- judgements that failed (gateway or reply errors, counted as misses): 0
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: checker minicheck at 0.5 with claim_prefix (setup hash b425693290ca8c08d63778ad91bb8f4e0b78f58c82fb4de3eb568029c8d09b43)
- referee GGUF sha256: 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1

## Agreement with the labels

- judged pairs: 210 (pairs labelled unclear are not judged)
- Cohen's kappa (labels vs verdicts): 0.607 (over supported, not_supported, unclear)
- balanced accuracy: 0.835 (mean of the two recalls)
- minutes per 100 judged pairs (remark-rule pairs excluded): 1.1 (summed judge time)
- referee_failed: 0 of 210 (0.0%)
- quote_unmatched: 0
- caught by the remark rule ("remark about sources"): 13 of 210 (6.2%); 13 of them labelled not_supported

Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)

| label \ verdict | supported | not_supported | unclear |
|---|---|---|---|
| supported | 95 | 39 | 0 |
| not_supported | 3 | 73 | 0 |
| unclear | 0 | 0 | 0 |

A referee pass means the referee accepted the report, not that every sentence is true.
