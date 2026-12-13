# Referee calibration: referee-minicheck

**FAIL**

- supported recall: 107 of 134 = 0.799; 95% interval 0.723 to 0.858; minimum 0.9 (fail)
- not_supported recall: 71 of 76 = 0.934; 95% interval 0.855 to 0.972; minimum 0.85 (pass)
- supported recall per distinct sentence (first pair by pair_id): 99 of 122 = 0.811; 95% interval 0.733 to 0.871
- not_supported recall per distinct sentence (first pair by pair_id): 36 of 41 = 0.878; 95% interval 0.745 to 0.947
- labelled unclear (excluded): 0
- judgements that failed (gateway or reply errors, counted as misses): 0
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: checker minicheck at 0.5 with doc_prefix (setup hash 1df51a11b206ce94da88277099c0a22f3a1cdbc418f5e21d0a5259fedcbae038)
- referee GGUF sha256: 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1

## Agreement with the labels

- judged pairs: 210 (pairs labelled unclear are not judged)
- Cohen's kappa (labels vs verdicts): 0.690 (over supported, not_supported, unclear)
- balanced accuracy: 0.866 (mean of the two recalls)
- minutes per 100 judged pairs (remark-rule pairs excluded): 1.0 (summed judge time)
- referee_failed: 0 of 210 (0.0%)
- quote_unmatched: 0
- caught by the remark rule ("remark about sources"): 13 of 210 (6.2%); 13 of them labelled not_supported

Confusion matrix (rows: label, columns: referee verdict; a verdict outside the three is unclear)

| label \ verdict | supported | not_supported | unclear |
|---|---|---|---|
| supported | 107 | 27 | 0 |
| not_supported | 5 | 71 | 0 |
| unclear | 0 | 0 | 0 |

A referee pass means the referee accepted the report, not that every sentence is true.
