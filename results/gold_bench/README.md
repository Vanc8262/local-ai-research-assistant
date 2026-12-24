# Gold bench labels

150 (sentence, source) pairs from the local-mode final reports of bench v1, drawn with seed 20261221.

- `gold_bench_labels.csv`: one label per pair (`pair_id,label`): 123 `supported`, 25 `not_supported`, 2 `unclear`.
  The labels were AI-assisted and Van reviewed each one by hand. The label notes are left out.
- `gold_bench_key.csv`: how each pair was drawn (stratum, run, question, sentence) and the referee's verdict on it.
- `gold_bench_sheet.md`: the blind labelling sheet, with the labelling rule and each pair's sentence and source
  passages. It is kept as written, so it names the working label file, not `gold_bench_labels.csv`.

One personal email address in a passage of the sheet was replaced with `[email removed]`.
