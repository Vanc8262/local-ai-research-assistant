# Referee calibration: referee-minicheck

**FAIL**

- supported recall: 121 of 126 = 0.960; 95% interval 0.910 to 0.983; minimum 0.9 (pass)
- not_supported recall: 22 of 34 = 0.647; 95% interval 0.479 to 0.785; minimum 0.85 (fail)
- supported recall per distinct sentence (first pair by pair_id): 121 of 126 = 0.960; 95% interval 0.910 to 0.983
- not_supported recall per distinct sentence (first pair by pair_id): 22 of 34 = 0.647; 95% interval 0.479 to 0.785
- labelled unclear (excluded): 0
- judgements that failed (gateway or reply errors, counted as misses): 0
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: checker minicheck at 0.219902 with doc_prefix (setup hash 7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268)
- referee GGUF sha256: 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1

## Agreement with the labels

- judged pairs: 160 (pairs labelled unclear are not judged)
- Cohen's kappa (labels vs verdicts): 0.657 (over supported, not_supported, unclear)
- balanced accuracy: 0.804 (mean of the two recalls)
- minutes per 100 judged pairs (remark-rule pairs excluded): 1.1 (summed judge time)
- referee_failed: 0 of 160 (0.0%)
- quote_unmatched: 0
- caught by the remark rule ("remark about sources"): 0 of 160 (0.0%); 0 of them labelled not_supported

Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)

| label \ verdict | supported | not_supported | unclear |
|---|---|---|---|
| supported | 121 | 5 | 0 |
| not_supported | 12 | 22 | 0 |
| unclear | 0 | 0 | 0 |

A referee pass means the referee accepted the report, not that every sentence is true.
