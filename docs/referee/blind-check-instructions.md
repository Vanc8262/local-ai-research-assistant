# How to do the blind check (v2 plan, Task 9)

## What this is for

The referee is scored against my labels on the v2 holdout. If my labels are off, the score is off too. You label
20 of the 160 pairs on your own, without seeing my labels. Then we compare. If more than 3 of the 20 differ, we
settle the rule and I relabel the holdout before any referee sees it.

## What you need

- The sheet: `results/calibration_v2_blind_van_passages.md` (on branch `claude/referee-v2-pc`). It holds 20 pairs.
- About 30 to 45 minutes, so 1 to 2 minutes a pair.
- Don't open `results/calibration_v2_holdout.csv` before you're done: it has my labels.

## Each pair has three parts

1. **Question:** what the report was answering. It gives context only, so don't judge the question.
2. **Sentence:** one sentence from a report. The `, , ,` and ` .` at the end are where citation numbers were cut
   out. Ignore them.
3. **Passages** (the `>` blocks): pieces of the one source the sentence cites. Judge against these only, not
   against what you know is true. They often repeat, and they may stop mid-word. That is normal.

## How to decide, in order

1. **Find the main point.** What is the sentence mainly claiming? Ignore lead-ins like "Key practices:" or
   "Furthermore,".
2. **Is the main point in the passages?** Different wording is fine. If it isn't there, the label is
   **not_supported**. That includes sentences about what *other* sources say.
3. **Scan for specific, checkable details.** Each one must be in the passages:
   - a number, range, size, percentage or date ("4.8 GB", "15-20%", "June 2025")
   - a version or identifier ("Python 3.15", "PEP 810", "Q8_0")
   - a named product, feature or tool ("AWS CloudFormation", "StatefulSets")
   - a phrase in quotation marks. It must appear in the passages, give or take capitals, punctuation and a
     plural "s".
   - anything the passages contradict

   If any of these is missing, the label is **not_supported**, even when the main point is fine.
4. **Otherwise the label is supported.** These don't count against a sentence:
   - vague or stronger wording ("crucial", "significantly", "often")
   - a sentence that says less than the source
   - plain-word examples that add nothing checkable ("such as drift detection jobs")
5. **unclear** is only for pairs where you really can't tell. Use it rarely.

## Made-up examples

None of these comes from the holdout.

| Passages say | Sentence | Label | Why |
|---|---|---|---|
| "The cache keeps the last 100 entries." | "The cache holds recent entries, which greatly speeds up repeat lookups." | supported | Main point is there; "greatly" is just emphasis. The speed-up is a plain-word consequence. |
| "The cache keeps the last 100 entries." | "The cache keeps the last 500 entries." | not_supported | The number is wrong. |
| "Version 2 added streaming." | "Version 2.1 added streaming." | not_supported | The version isn't in the passages. |
| "Tool X logs every request." | "Tool X logs every request to Splunk." | not_supported | Splunk is a named tool the passages don't mention. |
| "It is a simple, fast filter." | "It acts as a \"cheap gatekeeper\" stage." | not_supported | The quoted phrase isn't in the passages. |
| "Lower k makes the score ignore repeats." | "k controls how much repeats count." | supported | Says less than the source, and nothing checkable is added. |
| "k sets how quickly repeats saturate." | "A higher k makes repeats saturate more slowly." | not_supported | The direction (higher means slower) is a claim the passages don't make. |
| (passages about topic A) | "Other sources disagree on this point." | not_supported | A remark about other sources; its main point isn't in this source. |

## How to send your answers

Reply in the project thread with one line per pair, in any order:

```
v040 supported
v027 not_supported
...
```

I'll put them into `results/calibration_v2_blind_van.csv` and compare them with mine. I'll report how many
agree, the kappa, and each pair where we differ with both reasons. Don't worry about matching me: a
disagreement means the rule needs settling, which is the point of the check.
