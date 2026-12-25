# Bench v2 check: distractor

**PASS**: 3 of 57 flipped to accepted

Run on 2026-12-24 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- Flipped to accepted: g027, w113, w135.
- Each sentence was read with the best 3 passages of its own source and of one source of another question (drawn with seed 20261221), the way scoring 2 reads two sources together.
- The added passages were picked for another sentence. In a real report they would be the ones closest to this sentence, so this check is somewhat easier than real use.

## All pairs

| Pair | Unrelated source from | Now | P(supported) |
|---|---|---|---|
| g002 | g015 (parquet-columnar) | rejected | 0.051 |
| g007 | g022 (imbalanced-accuracy) | rejected | 0.187 |
| g012 | g136 (boosting-vs-forest) | rejected | 0.007 |
| g013 | g020 (batch-norm-train-vs-infer) | rejected | 0.142 |
| g023 | g065 (ragas-metrics) | rejected | 0.067 |
| g025 | g069 (s3-read-after-write) | rejected | 0.053 |
| g027 | g041 (imbalanced-accuracy) | accepted | 0.265 |
| g028 | g014 (rrf-fusion) | rejected | 0.002 |
| g039 | g058 (s3-read-after-write) | rejected | 0.060 |
| g044 | g073 (semver-numbers) | rejected | 0.021 |
| g047 | g132 (swe-bench) | rejected | 0.930 |
| g053 | g149 (imbalanced-accuracy) | rejected | 0.118 |
| g054 | g061 (temperature-top-p) | rejected | 0.009 |
| g071 | g032 (temperature-top-p) | rejected | 0.011 |
| g082 | g045 (bpe-tokenizer) | rejected | 0.006 |
| g086 | g143 (circuit-breaker) | rejected | 0.011 |
| g087 | g132 (swe-bench) | rejected | 0.005 |
| g091 | g005 (twelve-factor-config) | rejected | 0.024 |
| g103 | g112 (rrf-fusion) | rejected | 0.055 |
| g111 | g083 (lost-in-the-middle) | rejected | 0.735 |
| g114 | g053 (rrf-fusion) | rejected | 0.139 |
| g121 | g021 (boosting-vs-forest) | rejected | 0.071 |
| g144 | g047 (solid-l-principle) | rejected | 0.112 |
| g149 | g131 (sql-window-functions) | rejected | 0.014 |
| w007 | w027 (gguf-quants) | rejected | 0.010 |
| w010 | w102 (aws-pillars) | rejected | 0.057 |
| w015 | w110 (python-315) | rejected | 0.106 |
| w021 | w078 (lora-vs-qlora) | rejected | 0.027 |
| w025 | w087 (python-315) | rejected | 0.059 |
| w026 | w126 (aws-pillars) | rejected | 0.185 |
| w032 | w022 (aws-pillars) | rejected | 0.001 |
| w033 | w099 (python-315) | rejected | 0.147 |
| w039 | w105 (self-rag) | rejected | 0.022 |
| w042 | w043 (lora-vs-qlora) | rejected | 0.136 |
| w047 | w084 (dpo) | rejected | 0.905 |
| w048 | w043 (lora-vs-qlora) | rejected | 0.196 |
| w055 | w002 (python-315) | rejected | 0.007 |
| w060 | w106 (self-rag) | rejected | 0.070 |
| w069 | w006 (pandas-arrow) | rejected | 0.247 |
| w071 | w061 (aws-pillars) | rejected | 0.247 |
| w072 | w107 (self-rag) | rejected | 0.103 |
| w075 | w108 (gguf-quants) | rejected | 0.004 |
| w078 | w025 (aws-pillars) | rejected | 0.003 |
| w089 | w013 (aws-pillars) | rejected | 0.078 |
| w091 | w105 (self-rag) | rejected | 0.036 |
| w092 | w039 (python-315) | rejected | 0.085 |
| w103 | w120 (gguf-quants) | rejected | 0.003 |
| w105 | w087 (python-315) | rejected | 0.255 |
| w109 | w140 (lora-vs-qlora) | rejected | 0.428 |
| w113 | w119 (python-315) | accepted | 0.456 |
| w116 | w029 (dpo) | rejected | 0.005 |
| w123 | w090 (python-315) | rejected | 0.028 |
| w129 | w124 (python-315) | rejected | 0.008 |
| w133 | w053 (aws-pillars) | rejected | 0.811 |
| w135 | w028 (polars-lazy) | accepted | 0.324 |
| w136 | w017 (aws-pillars) | rejected | 0.012 |
| w139 | w014 (aws-pillars) | rejected | 0.559 |

A referee pass means the referee accepted the report, not that every sentence is true.
