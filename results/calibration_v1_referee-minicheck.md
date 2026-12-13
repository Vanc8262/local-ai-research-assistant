# Referee calibration: referee-minicheck

**PINNED WITH DOCUMENTED ERROR RATES (Van, 2026-12-13): the calibration minimums were not met.**

- supported recall: 79 of 85 = 0.929; 95% interval 0.85 to 0.97; minimum 0.9 (pass)
- not_supported recall: 33 of 55 = 0.600; 95% interval 0.47 to 0.72; minimum 0.85 (fail)
- measured on: referee calibration v3 holdout look 1 (2026-12-13), 140 fresh pairs labelled blind by Van and Claude, disagreements settled by Van (results/referee_rework_v3/report.md)
- agreement: kappa(referee, Van) 0.523, kappa(referee, Claude) 0.552, kappa(Van, Claude) 0.642 before adjudication; the v3 agreement bar missed by 0.005
- second measurement: v2 holdout look 1 (2026-12-12), 160 pairs, Claude's labels: supported 121 of 126 = 0.960, not_supported 22 of 34 = 0.647, kappa 0.657 (results/referee_rework_v2/report.md)
- judgements that failed (gateway or reply errors): 0 of 140
- what it means: about 4 in 10 unsupported statements pass as supported and about 1 in 14 supported statements is counted as an error, so errors through can be off in either direction; with these rates it reads high when the true share is below about 15%. Facts right is also judged by the referee. Every candidate is judged by the same pinned referee, so they are compared on equal terms.
- prompt version: 3
- prompt hash: 0e33e55ed7475788f7bcfffdf62106972ade64fd8e71e8531d239489a018fb63
- referee setup: checker minicheck at 0.219902 with doc_prefix (setup hash 7d0b1bc185664c3d423264a41f518e529ab31cc64ca9904428f19ba8a3429268)
- referee GGUF sha256: 807273d259a9cd3005310f264d5944cb46752c31ca0f57870fc641158b983cd1

A referee pass means the referee accepted the report, not that every sentence is true.
