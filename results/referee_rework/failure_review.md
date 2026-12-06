# Referee rework: review of misses and hits (after holdout look 1)

2026-12-06, at Van's request, before he picks a fallback. I read every pair that any setup got wrong (dev at the
frozen thresholds, holdout look 1): 72 of 210 pairs, with each setup's verdict, P(supported), detail-check output
and stated reason. Nothing was rerun or changed.

**Caution on look 2.** This review reads holdout errors. The plan allows look 2 only after a dev-only change that
is written up first. A change justified only by the holdout pairs below would leak the holdout into tuning. For
each issue I note whether the dev set shows it too.

## Summary

The test has real problems, and they are in the setup and the labels, not only in the referees:

1. The referees are judged against a labelling rule they are never told. (Dev and holdout.)
2. One sentence often makes several pairs, and the same sentences sit on both sides of the split. (Both.)
3. My labels apply the quoted-phrase part of the rule inconsistently. (Both.)
4. The detail check has one more real bug: superscripts. (Holdout only.)
5. The chat referee's quote check turns some right verdicts into failures. (Both.)
6. A few labels are debatable, and the label check was weak: 15 pairs, not blind. (Both.)

None of these alone would have made a setup pass, but together they make the measured recalls noisy and biased.
The control missed by 1 not_supported pair, and MiniCheck by 4 supported pairs.

## 1. Rule mismatch: the referees are scored on a rule they are not told

Labels follow the agreed "middle" rule. Under that rule, vague wording, emphasis and incompleteness don't count
against a sentence. But a remark about what *other* sources say, a specific checkable detail the source lacks, or a
quoted phrase the source lacks makes it not_supported. None of the three setups is given this rule:

- **The control's prompt** (v1 wording) says "supported means the passages state the sentence, including any
  version numbers and figures in it". That is stricter than the rule on wording. The control's reasons show it:
  - Supported pairs marked not_supported for wording ("lacks the phrase 'multi-layered graph'", "does not
    explicitly state that ReAct is robust, factual, or a cornerstone", "does not contain the exact sentence"):
    p006, p029, p077, p136 on the holdout; p040, p053, p062, p075 on dev.
  - The prompt also never says that a remark about other sources is not_supported. The control marked supported
    the SHAP sentence "(...one source states... but the overwhelming consensus from other sources...)" (p092, x039)
    and the meta remark p083 on the holdout, and p038 on dev.
  - Those 3 holdout not_supported pairs alone exceed its 1-pair shortfall.
- **MiniCheck's** fixed system prompt asks whether "all information presented in the claim is substantiated". That
  is also stricter on wording than the rule. Its supported misses are mostly long sentences with descriptive
  extras: p003, p022, p040, p075, x056.
- **Guardian's** groundedness test is lenient. It gives P above 0.6 to most meta remarks: all 5 holdout copies of
  the SHAP sentence.

So the minimums measure agreement with one specific rule, which the chat prompt could state but does not, and
which the checkers cannot be told at all. For the control this is a prompt issue that dev shows as well.

## 2. Duplicate sentences and a split that ignores them

The 210 pairs hold only 163 distinct sentences: 29 sentences appear in 76 pairs, cited to different sources.

- The SHAP meta-remark sentence is 7 pairs (2 dev, 5 holdout). The FlashAttention speed-up sentence is 7.
- Errors on these repeats are correlated. Guardian missed all 5 holdout SHAP pairs, which is 5 of its 17
  not_supported misses.
- The effective sample is smaller than 136, so the Wilson intervals are too narrow.
- The split was stratified by label and stratum but not grouped by sentence. Several sentences sit on both sides
  (p010/p052, p029/p149 and others), so dev tuning partly saw holdout sentences.
- Fix for any next round: group by sentence when splitting, or count one pair per sentence and source.

## 3. Quoted phrases: my labels apply the rule inconsistently

The rule says a quoted phrase the source lacks makes a sentence not_supported. The detail check enforces that
literally. My labels did not do so consistently:

- I labelled supported several sentences whose scare-quoted phrase is not in the passages: p072 "K-quants" (dev),
  x021 "semantic gap", x058 "approximate nearest neighbors" (holdout). Both checkers then failed them through the
  detail check alone.
- I labelled x040 not_supported for its quoted "think critically", which is the same situation.
- The rule needs one reading: either any quoted phrase must be in the source, or only quotations attributed to the
  source count, and scare quotes do not. Then those labels should be fixed.
- On the holdout this moves 3 MiniCheck supported misses. That gives 75/84 = 0.893, still under 0.90.

## 4. Detail check: superscripts (holdout only)

p124 "O(n²)": NFKC turns "²" into "2", so the detail check looks for an identifier "n2", and both checkers fail a
supported pair. This is a real pattern error. It is round 2 of the 3 allowed, but it was found on the holdout, so
using it before look 2 needs care.

## 5. Chat referee: the quote check costs right answers

The control fails a judgement when its quote is not in the source. On dev, p017 and p051 had the right verdict
(supported) with a quote the model had lightly reworded or stitched from two places, so they counted as misses. On
the holdout, x037 had the wrong verdict anyway. The quote check guards against invented support, but it charges
every reworded quote as a miss: 2 of the control's 8 dev supported misses.

## 6. Labels: some are debatable, and the check on them was weak

- All three setups disagree with some labels:
  - **p029/p149** (supported): the 50.93 tokens per second is for Q8_0 only, and the sentence drops that.
    Arguably misattributed.
  - **p136** (supported): a sentence fragment ending in ":" over several citations.
  - **p015** (not_supported; changed from unclear at Van's request): "it is associated with the long-term vision".
  - **p069** (not_supported): all three call it supported.
  - **x027** (supported): the control says the source contradicts the sentence ("repeated occurrences continue to
    add score" against "frequency doesn't matter beyond 1"). My label read "barely cares" as backing it.
- I labelled all 210 pairs myself. Van's spot check covered 15 of the 60 new pairs. It was not blind (he saw my
  labels and evidence) and was recorded as matching. So the labels have no independent agreement measure, and
  label noise of a few pairs is enough to move a setup across a minimum.

## Things I checked that look fine

- **No truncation:** every control reply ended with "stop". The median was about 4,200 completion tokens and the
  maximum 9,125, under the 12,000 limit. There were no empty replies.
- **Prompt wording:** the control prompt is the v1 wording, unchanged since 18bec06.
- **Passages:** the referees saw the same passages I labelled from, so labels and referees had the same evidence.
- **Guardian's failed replies:** 3 on the holdout and 1 on dev. The reply was prose instead of the think block,
  so there was no yes/no token. That is a minor mechanics issue (2.2% failed).
- **MiniCheck:** its misses are not caused by formatting. The claim text has citations and markdown escapes removed.

## What this means for the fallback

- The hypothesis was tested as pre-registered, and it failed; that stands.
- The miss margins are small (control 1 pair, MiniCheck 4) next to the issues above. These are, mainly:
  - an unstated rule;
  - sentence duplication and leakage across the split;
  - inconsistent quoted-phrase labels;
  - weak label validation.
- So the result says more about the test than about the referees.
- Dev-justifiable changes, if Van chooses a written-up dev-only change before look 2:
  - put the labelling rule into the chat prompt;
  - settle the quoted-phrase reading and relabel to match;
  - relax or drop the quote check;
  - fix the superscript bug, noting it was found on the holdout.
- Two changes would need new data rather than look 2: grouping the split by sentence, and a blind label check by
  Van.

A referee pass means the referee accepted the report, not that every sentence is true.
