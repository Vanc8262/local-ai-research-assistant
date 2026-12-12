# Referee calibration v2: Van's blind check (Task 9)

20 holdout pairs (seed 20261207), labelled by Van on 2026-12-12 without seeing mine
(results/calibration_v2_blind_van.csv).

**Agreement: 17 of 20. Cohen's kappa 0.583.** The plan's limit is at most 3 differences, so the check passes.

All three differences go the same way: Van said not_supported where I said supported.

| pair | sentence (short) | Claude | Van | my second look |
|---|---|---|---|---|
| v052 | Self-RAG focuses on the process (reflection tokens), "rather than the construction of a knowledge graph" | supported | not_supported | Van is right by my own convention (v090, v093): the knowledge-graph contrast is a co-equal claim the source never makes. |
| v077 | AWQ "quantizes everything in a single pass after scaling" | supported | not_supported | Borderline. The source says AWQ scales salient channels and then quantises everything, with no backpropagation or reconstruction. "Single pass" is a fair reading but isn't stated. |
| v104 | 7B base weights "from ~14 GB to ~3.5-4 GB" | supported | not_supported | Van is right: the source gives 3.5 GB for base weights and ~4 GB for the total, so the 3.5-4 range for base weights isn't in it. The detail check can't see this, because both numbers appear in the page. |

Every difference shows me as the more lenient labeller. If that holds across the holdout, some of its 135
supported pairs would be not_supported under Van's reading.
