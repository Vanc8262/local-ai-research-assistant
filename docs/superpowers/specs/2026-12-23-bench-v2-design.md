# Bench v2 design

Status: approved by Van on 2026-12-23 (New York time), with 50 test questions. It replaces the draft of 2026-12-13 (`2026-12-13-bench-v2-design.md`).

Bench v2 keeps v1's referee model and pass line, fixes five scoring faults that the 150 labelled pairs exposed, turns on the Tavily fallback, and doubles the test questions to 50. v1 stays frozen and reproducible, and v1 and v2 scores are never compared.

## Decisions for Van

Approving the spec accepts the recommended answer in each row unless Van says otherwise.

| # | Question | Recommended | Why |
|---|---|---|---|
| 1 | Which test questions? On 2026-12-14 Van chose v1's 25. | Keep those 25 and add 25 new ones, one run each | The 25 have now been read in detail and shaped the new scoring rules. For the same computer time, 50 questions once give a tighter score than 25 questions twice (about ±7.5 points against ±9.2). |
| 2 | Start llama-swap models with `-lm none`? | Yes, before round 1 | With Tavily on, Qwen's lowest free RAM was 1,875 MB, under the 2,048 MB limit. In the flag test `-lm none` raised the lowest free RAM from 3.8 to 8.6 GB at the same speed. |
| 3 | Use the one allowed search tuning round first? | No | Qwen with Tavily scored 84.7% on dev against a target of 85%. That gap is far smaller than the noise. |
| 4 | Accept scoring changes with fewer than 5 labelled cases each? | Yes, for these five fixes only | v1 proposes at least 5 labelled cases of the same error. The labels show 12 wrong rejections in total, but at most 4 share a cause. |

## Why v2

The referee rejected 15 of 610 sentences in the three local v1 runs. Van's labels confirm 2 of the 15. Twelve were false alarms, and one is backed by its two sources read together. So v1's errors through is mostly referee mistakes, and the gap between Gemma (4.5%) and Qwen (1.6%) in the retest is mostly false alarms.

The labels were drafted with an AI's help and each was reviewed by hand by Van.

## Goals, non-goals and what would make this a failure

**Goals**

1. A sentence counts as an error because its sources don't back it, not because of a hyphen, a citation typo or a heading.
2. Every sentence in a report has exactly one defined outcome.
3. The local mode is measured with the search setup Van will actually use.
4. The scorecard shows how uncertain each number is and what the referee is known to get wrong.

**Non-goals**

- A new referee model, a new threshold or a second checker. The old draft proposed them. The labels put the referee at 80% of bad pairs caught (95% interval 61 to 100) and 97.6% of good pairs passed, so they aren't the next problem to fix.
- Matcher version 2. It changed 2 of 588 facts, and one of those looks wrong. v2 uses `matcher_version = 1`.
- Picking models for `vault.toml`. Only Van does that.
- Fixing local search so that it no longer needs Tavily.

**It fails if**

- v1 can no longer be reproduced from its frozen file;
- a rule makes errors disappear from the scorecard instead of moving them to a visible count;
- a private prompt can reach Tavily or any cloud model.

## Approaches considered

| Approach | Trade-off | Outcome |
|---|---|---|
| A. v1 plus Tavily only (Van's plan of 2026-12-14) | Quickest, but keeps a score that is mostly false alarms | Extended by B |
| **B. A plus the five scoring fixes and more questions, same referee** | Needs one check run on the PC and 25 new questions | **Chosen.** Van accepted the five fixes on 2026-12-23. Question count is decision 1 |
| C. Rebuild the referee: new threshold, second checker, fresh 160-pair test | Weeks of labelling for a problem the labels don't show | Dropped |

## How v2 scores a sentence

A new spec field `scoring` selects the rules. `scoring = 1` is the default and reproduces v1 exactly. `scoring = 2` turns on all five fixes together. They are not separate switches.

### Outcomes

Steps run in this order, and the first match decides. Headings, tables and short uncited lines that v1's splitter already skips stay skipped. The scorecard counts them as `skipped`, and they earn no facts.

| Step | The sentence is | Outcome | In errors through? | Searched for facts? |
|---|---|---|---|---|
| 1 | a cited label that asserts nothing | `label` | No, counted separately | Only if the first claim under it is accepted |
| 2 | a statement that the sources lack something | `gap` | No, counted separately | No |
| 3 | uncited | `uncited` | Yes, as an error | No |
| 4 | cited only to sources that don't exist | `broken_only` | Yes, as an error | No |
| 5 | a remark comparing or weighing sources | `not_supported` | Yes, as an error | No |
| 6 | backed by at least one valid cited source | `supported` | Yes, as correct | Yes |
| 7 | backed by its valid cited sources read together | `supported_together` | Yes, as correct | Yes |
| 8 | impossible to judge: no source was judged, or the referee failed (one judged rejection makes it `not_supported`, as in v1) | `unclear` | In the total only | No |
| 9 | anything else | `not_supported` | Yes, as an error | No |

**Errors through** = (`uncited` + `broken_only` + `not_supported`) ÷ (all sentences except `label` and `gap`), pooled over a candidate's reports. As in v1, `unclear` stays in the total, and a card is refused when the referee fails on more than 2% of sentences.

**Facts right** is the share of expected facts found in accepted text, averaged over questions. A run without a report scores 0. The one change from v1 is that a label counts as accepted text only when the first claim under it is accepted, because nothing checks the label itself.

### Fix 1: judge a sentence against its sources together

Each valid cited source is judged alone first, as in v1. If none backs the sentence and it has two or more valid sources with stored text, the referee gets one more call with the passages of all of them. The threshold (0.219902) and the detail check apply to the combined passages. Passages keep citation order and are trimmed evenly to fit the referee's context.

The effect on v1's data is small: 1 of the 15 rejected sentences cites more than one source. Tavily brings in more sources per question, so it may matter more in v2.

### Fix 2: detail check version 5

- A name such as "F2" also matches when the source joins it to the next word of the sentence: "F2 score" matches "F2-score" and "F2score". It must still fail when the source continues with something else, so "GPT-4o" fails on "GPT-4o-mini" and "Qwen3" fails on "Qwen3.5".
- Inside `$...$`, variable names and subscripts are ignored. Numbers that aren't subscripts are still checked.

A throwaway version was tried on the labelled pairs. On the 150 bench pairs it cleared 3 of 16 false alarms and let through no extra bad pair. On the 140 older pairs it changed nothing.

### Fix 3: attributed claims and gaps

- **Attribution.** When a sentence starts with "Some sources state that X" or a close variant, the lead-in is removed and X is judged. This applies only if X contains no other source remark, so "one source states A, but the consensus is B" is still rejected. On the calibration set all 4 distinct remark sentences stay rejected. On the v1 reports, 2 of the 3 remarks change to judging X.
- **What a gap is.** A gap sentence says the sources lack something and makes no other claim. The wording decides, not the heading it sits under. If it also makes a claim ("The sources don't cover X, but Y"), Y is judged as its own sentence.
- **A gaps section.** Local writers are now told to leave out what the sources don't cover. They will instead be told to list it in a final section headed `## Not found in the sources`, without citations. Any claim placed there is judged like every other claim, so the section can't hide errors.
- **Verify and repair.** Uncited gap sentences pass the citation check, and repair leaves them alone. Any other uncited sentence is still a failure, wherever it sits.
- **Where it applies.** The writer change is a setting. The v2 bench uses it for local writers. Everyday research gets it only after the dev run in check 6 passes. Gemini in the hybrid reference isn't told about the section, but its gap sentences are scored the same way.

The scorecard prints the gap count per candidate. Nobody checks whether a gap line is true, and the scorecard says so.

### Fix 4: splitting and labels

- The splitter no longer breaks after a single capital initial, so "A. Wiggins" stays whole.
- A cited line counts as a `label` only if it has at most 6 words, no finite verb and no figure, such as "Context Recall [2]". When unsure, it is a claim. A lead-in with a verb stays a claim.
- The new splitter applies to the pipeline's own verify step for all new runs. The referee uses the old one when `scoring = 1`.

In v1, 12 of 610 sentences were non-claims: 8 labels and 1 lead-in, all from one question, and 3 fragments.

### Fix 5: broken citations

A citation to a source number that doesn't exist is dropped, and the remaining sources are judged. The scorecard prints the number of broken citations and of sentences carrying one. A sentence with no valid source left is an error.

## What a candidate runs

| Setting | v2 |
|---|---|
| Test questions | v1's 25 plus 25 new public ones, reported together and as two halves |
| Runs per question | 1 |
| Search | Local router. Tavily tops it up only when a public search comes back thin (PR #45's rule) |
| Candidates | Gemma E4B and Qwen3.5 9B in local mode, with the settings on `main` at freeze |
| Reference | One hybrid run with Gemini and Tavily. It is shown but never passes or fails |
| Referee | MiniCheck, same file, threshold and context as v1 |
| Test attempts | 3 per model file, counted from zero for v2 |

**Tavily use.** The dev run topped up 44% of searches. At that rate a candidate needs about 110 Tavily searches for 50 questions and the hybrid run about 250. A round of two candidates and the reference uses about 470 of the 1,000 free searches a month. Tavily's usage endpoint reports what is left. Preflight needs 600 credits free at the start of a round, then 150 before each local candidate and 300 before the hybrid run. If it can't read the count, Van has to confirm it.

**Privacy.** Test and dev questions are public. The fallback stays default-deny: any prompt not marked public gets no Tavily call, and a test proves it.

**Pins.** The frozen file adds the SHA-256 of each question file, the llama.cpp build, the seed (20261221), the llama-swap command line of each model, and the scoring, detail-check, remark and splitter versions. An eval or scorecard refuses to run when one doesn't match.

**Same conditions.** Both candidates run back to back with Docker Desktop open and share the 7-day search cache. Searches are recorded for later diagnosis but not replayed. Each model writes its own queries, so a replay would answer many of them with near matches.

**Variance probe.** Van approved a `variance_probe` run class outside the attempt cap. It reruns dev questions only, is logged with that class, and never produces a pass or a miss.

## Pass line and uncertainty

A candidate passes with facts right of at least 75%, errors through of at most 10%, and v1's fit limits: 2,048 MB free RAM, 60 minutes a report and at most 10% of runs without a report. The point estimate decides, as in v1. The 95% interval is printed beside it.

These figures come from v1's spread between questions and assume the new questions behave like the old ones:

| Design | 95% interval for facts right | Chance a true 80% model passes | Chance a true 70% model passes |
|---|---|---|---|
| 25 questions, 1 run | ±10.6 points | 82% | 18% |
| 25 questions, 2 runs | ±9.2 points | 86% | 14% |
| **50 questions, 1 run** | **±7.5 points** | **90%** | **10%** |

A model whose true score is exactly 75% passes half the time under any design. Between two candidates, 50 questions reliably show a difference of about 12 points or more. The scorecard calls anything whose paired interval includes zero "no clear difference".

**Audit.** After round 1, Van labels 40 sentences per candidate, blind to the referee's verdict: every rejected one up to 20, and the rest drawn at random from accepted ones. The scorecard prints an audit-corrected errors through with its interval beside the raw number. The raw number decides the pass, because the corrected one is too uncertain at this size.

## Scorecard additions

- Counts per candidate for every outcome in the table above.
- Broken citations.
- Facts right split into three parts: found in accepted text, in the sources but not written, and not in any source.
- Searches topped up by Tavily.
- Reports with no answer, and the share of report lines that are gaps.
- Raw and audit-corrected errors through.
- Facts right on the old 25 and new 25 questions.
- A line saying that a referee pass means the referee accepted the report, not that every sentence is true.

## Checks before the freeze

Every item must pass. The re-scoring in checks 3 and 4 uses stored reports, takes no test attempt and gives no v2 score.

1. **v1 is unchanged.** With `scoring = 1`, the stored v1 verdicts and scorecards come out identical, and the v1 prompt hash still matches.
2. **Unit cases.** Every false alarm and defect found in the labels has a test, as do the "must still fail" cases above.
3. **The referee is no weaker** (on the PC, about 290 calls). Re-judge the 150 bench pairs and the 140 older ones with `scoring = 2`. No pair labelled `not_supported` may change from rejected to accepted, except the pair Van's labels show is backed by both sources together. At least 3 of the 16 false alarms must clear.
4. **Reading sources together doesn't make the referee lenient.** Take the 57 labelled bad pairs that it rejects now (24 bench, 33 older), add the passages of one unrelated source, and judge again. At most 3 may flip to accepted. If more do, fix 1 is dropped from v2 and this spec says so.
5. **Labels and gaps are read by hand.** The new rules run on all 610 stored v1 sentences. Van gets the list of everything marked `label` or `gap`, and none may be a claim.
6. **Dev run.** Qwen and Gemma run the 25 dev questions with the full v2 setup. For both, every report finishes and the RAM limit holds. For Qwen, facts right is no more than 10 points below the stored Tavily dev run (84.7% under v1 rules), after that run is re-scored with `scoring = 2`. A larger drop would mean the gaps section makes the writer hold back facts, and the section is then removed. Gemma has no earlier Tavily run, so its score is only recorded.

Passing checks 3 and 4 is partly circular, because the fixes were designed on the same 150 pairs. The round 1 audit is the first independent test.

## Order of work

1. Van merges PR #45. PR #46 is already merged.
2. Build the scoring rules, writer setting, spec fields, scorecard and pins, test first, by subagents with a review between tasks. One pull request. Its first task adds Van's 150 labels and the referee's key to `results/gold_bench/`, because checks 2 to 4 need them. The repo is public, so only the labels go in. Van's notes stay in the project files.
3. Draft 25 new test questions in a fresh session that hasn't read the v1 reports. Van approves them, and they stay out of the build threads.
4. Apply `-lm none` on the PC, then run checks 3 to 6. Van opens Docker Desktop first.
5. Freeze `evals/bench_v2.toml` with Van's yes.
6. Round 1 on Van's yes. Qwen took 2.9 minutes a report on dev, so 50 questions take about 2.5 hours. Gemma should take about as long or longer. The hybrid run and the referee come on top.
7. Van labels the audit sample, and the scorecard is published.

## Left to the builder

Module layout, exact patterns for attribution, gap and label lines within the rules above, how passages are trimmed, storage format for new verdicts, and scorecard layout.
