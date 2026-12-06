---
title: "Can a local referee meet the bench v1 minimums if we change the kind of model and the calibration method, instead of adding more prompt variants?"
type: design
created: 2026-12-05
updated: 2026-12-05
tags: [research-bench, referee, llm-as-judge, calibration, grounding]
status: approved
author: mixed
---

# Rework referee calibration for research bench v1

## Research Question

Can a pinned local referee on the RTX 3060 reach supported recall >= 0.90 and not_supported recall >= 0.85 on
**held-out** labelled pairs under the agreed "middle" rule, if we (a) use a purpose-built grounding checker plus a
code check for specific details, and (b) calibrate on a dev half and measure once on a holdout half, instead of
tuning more prompt variants on all 150 pairs?

It can be answered no: if no candidate clears both lines on the holdout, we stop and Van decides between the
fallbacks in "Expected Results".

## Where we are (what keeps failing and why)

Task 9 has run six prompt variants on three general chat models (Gemma 4 12B, Qwen3.5 9B, Granite 4.2 8B). None
cleared both lines. Best so far: Qwen Q4 on v4, 0.78 / 0.89. Gemma v6 (short v1 wording, thinking on, 12,000
tokens) is tracking about 0.76 / 0.81 with 12 loops, after 4+ hours for one model.

Six causes, from the results and the code (`assistant/referee.py`, `calibration_v1_summary.md`):

1. **The rule's hard part is the part small models are worst at.** The middle rule has two steps: does the source
   back the main point, and does the sentence add a specific checkable fact (number, version, named feature, tool,
   quoted phrase) the source lacks. Without thinking, models wave details through (v2: not_supported 0.43 to 0.63).
   When the rule is spelled out, they fail good sentences over wording (v3/v4: supported 0.51 to 0.78). With
   thinking, Gemma loops on whether a word like "Large" is a "named feature". Prompt wording only moves the model
   between these two failures. It doesn't fix them.
2. **The minimums sit close to how often people agree.** Van and Claude agreed on 23 of 25 pairs in spot check 2
   (0.92, 95% interval 0.75 to 0.98) and on 12 of 25 in spot check 1, before the rule was settled. A referee can't
   be expected to agree with the labels more often than two people agree with each other.
3. **150 pairs can't tell the variants apart.** With 46 not_supported pairs, a measured 0.85 has a 95% interval of
   0.72 to 0.93. A measured 0.90 on 104 supported pairs has 0.83 to 0.94. Most of the differences between v3, v4
   and Q6 are inside that noise.
4. **Every variant was tuned and scored on the same 150 pairs.** There is no holdout, so a variant that passes would
   overstate how good it is. This is the same tune-and-retest loop that the bench was built to stop.
5. **Thinking runs with greedy decoding (temperature 0).** Qwen's documentation says not to use greedy decoding in
   thinking mode because it "can lead to performance degradation and endless repetitions". Google's defaults for
   Gemma 4 are temperature 1.0, top_p 0.95, top_k 64, and users report loops stop with a light repeat penalty.
   Some of the v1, v5 and v6 loops and cut-offs are caused by these settings, not by the models.
6. **The quote check may count good answers as misses.** A `supported` verdict whose quote isn't copied exactly
   becomes `unclear` and counts against supported recall. We haven't counted how many supported misses are quote
   failures rather than wrong verdicts. The verdict CSVs on the desktop would show this.

## State of the field (short)

- **Purpose-built grounding checkers beat general chat models of the same size at this task.** On LLM-AggreFact
  (11 human-labelled "does this document support this sentence" sets), Bespoke-MiniCheck-7B scores about 77.4
  balanced accuracy, Granite Guardian 3.3 8B about 76.5, GPT-4o 75.9, and Qwen3-4B 73.8 (HalluGuard paper). Both
  checkers are trained to answer one question, read the document and give one yes/no probability, with no thinking
  and no looping. MiniCheck is on Ollama and Granite Guardian 3.3 has an IBM Ollama build, so a GGUF exists for each.
- **Decomposing a claim helps weak verifiers and hurts strong ones.** Hu et al. 2024 ("Decomposition Dilemmas"):
  splitting into atomic claims lifted a weak verifier but cut MiniCheck from 80.0 to 71 to 77 balanced accuracy. So
  we shouldn't make the model split sentences up. Taking the "specific detail" part out of the model and doing it
  in code is a different thing, and it is the part the models get wrong.
- **Panels of small judges from different families beat one large judge, and cost less** (Verga et al. 2024, PoLL).
  This is a fallback if a single checker falls short.
- **Calibration practice** (MLflow judge-calibration guide, judge-agreement literature): label with what the judge
  sees, measure human-human agreement first, tune on a dev split and measure once on an untouched holdout, report
  kappa and the confusion matrix, and size the label set for the interval width you need, oversampling the rare
  class.

## Approaches considered

**A. Purpose-built checker plus a code check for details (recommended).** Replace the chat-model referee with
MiniCheck-7B or Granite Guardian 3.3 8B as the main-point judge. It gives one probability per (sentence, passages)
pair. Add a deterministic detail check: numbers, ranges, versions and quoted phrases in the sentence must appear in
the passages, or the verdict is not_supported. Tune one number, the probability threshold, on the dev half. Pros:
seconds per pair instead of minutes, nothing to loop, and the fuzzy part of the rule becomes code that doesn't drift.
Cons: "named feature or tool" isn't fully checkable in code. MiniCheck is CC BY-NC (non-commercial; fine for a
personal or portfolio bench, a problem if the project is ever sold); Granite Guardian is Apache 2.0. Both were trained
on a general idea of "supported" that may be stricter about vague wording than our rule, which is what the threshold
corrects for.

**B. Keep the chat models, fix the decoding and the setup.** Use the makers' sampling settings for thinking plus a
repeat penalty, cap thinking and force an answer, ask two small questions instead of one long rule, and take a
majority over 3 samples or a Gemma + Qwen + Granite panel. Pros: no new model. Cons: 3x the time of runs that already
take 4+ hours per model, and it is still prompt tuning on a fuzzy rule.

**C. Change the bar instead of the referee.** Replace the fixed recalls with an agreement target set against the
human ceiling (for example Cohen's kappa >= 0.70 plus a cap on false passes), and correct bench scores using the
referee's measured error rates. Pros: honest about label noise. Cons: it changes a pre-registered minimum. Van said
the minimums are not lowered, so this only goes ahead if Van agrees.

Recommended and chosen by Van (2026-12-05): **A, with B's decoding fix as one cheap control run**, under the new process below. C stays a fallback
that only Van can choose.

## Method (process changes that apply whichever approach is chosen)

1. **Count the quote failures first.** On the desktop, from the existing verdict CSVs: how many supported misses are
   `quote not in source` rather than a wrong verdict. This takes no model time and could change the picture for
   v1 and v4.
2. **Split the labels.** Stratified split of the 150 pairs into dev (75) and holdout (75), with a fixed seed. Label
   about 60 more pairs (oversampling likely not_supported sentences) so the holdout has at least about 50
   not_supported pairs. Van spot-checks 15 of the new ones.
3. **Write the pass line down before measuring.** Holdout pass = both recalls at or above the minimums (0.90 / 0.85)
   as point estimates, with the 95% intervals reported next to them. At most 2 holdout runs, the same retest cap as
   the bench.
4. **All tuning on dev only:** threshold, the detail-check patterns, sampling settings. The holdout is scored once per
   final setup.
5. **Candidates, run in this order (cheapest first):** MiniCheck-7B + detail check; Granite Guardian 3.3 8B + detail
   check; Qwen3.5 9B or Gemma 12B on the v1 wording with makers' sampling, repeat penalty and a thinking cap (the
   control). If two pass, pick on holdout balanced accuracy, then speed. The two checkers each output one
   yes/no token, so all 150 pairs should take a few minutes on the 3060 (to be measured).
6. **Freeze as planned.** The chosen referee's GGUF hash, prompt or threshold, and the detail-check code version go
   into `bench_v1.toml` (prompt_hash covers them). Then round 1, as in the plan.

## Data sources

- `calibration_v1.csv` (150 labelled pairs, middle rule), both spot-check files, and the verdict CSVs from v1 to v6
  on Van-Desktop.
- Dev evals 2026-11-14/15 for the extra pairs. Test question ids stay excluded.
- GGUFs: Bespoke-MiniCheck-7B (Ollama library build or HF GGUF), Granite Guardian 3.3 8B (IBM Ollama build); both to
  be checked for llama.cpp / llama-swap loading on the PC.

## Output target

☒ Other: a pre-registered calibration plan, then the chosen referee pinned in `bench_v1.toml` and a short
calibration report. A PR with the code changes (checker client, detail check, split, report).

## Expected results

- **Positive:** a checker + detail check clears both lines on the holdout, in minutes not hours. Bench v1 freezes
  and round 1 runs.
- **Null:** nothing clears on the holdout. That would show the middle rule asks for more than a local referee on
  this PC can give at this label quality. Fallbacks for Van: (1) approach C, an agreement-based bar; (2) a panel of
  local referees (approach B with voting); (3) narrow the rule so "named feature or tool" is dropped or made
  checkable in code.
- The quote count (step 1) may also show that the earlier variants were closer than they looked.

## Risks

- **Rule mismatch.** The checkers' training sense of "supported" isn't our middle rule. The threshold and the
  detail check are meant to close the gap, and the holdout shows whether they did.
- **Licence.** MiniCheck is non-commercial. If that matters, Granite Guardian is the pick.
- **GGUF fidelity.** Community GGUF and Ollama builds can differ from the reference weights. The holdout measures the
  build we actually pin, so this is accepted.
- **Label quality.** Claude labelled the pairs and Van spot-checked. Two people disagreeing on 2 of 25 is the noise
  floor, and the report states it.
- **PC time.** The desktop is busy with the Gemma v6 run. Nothing here starts there until that run and Van's call on
  it are done.

## Feasibility

Code: about a day of work (checker call through llama-swap, detail check, dev/holdout split, report), with tests,
done in the cloud. PC: the quote count plus 3 calibration runs, the checkers in minutes, the control run in
hours. Labelling: about 60 new pairs by Claude, with 15 spot-checked by Van.

## Scope boundaries (not investigated)

- Not changing the test questions, the pass line, or the bench's scoring of candidates.
- Not using a cloud referee. Van chose a pinned local referee, and a cloud model can't be pinned.
- Not fine-tuning our own checker (HalluGuard-style). Out of scope unless every option above fails.
- Not testing Qwen4-35B-A3B as referee (it is a bench candidate, and the Qwen4 plan keeps it off the referee).

## Next step

On Van's approval, write the plan with writing-research-plan at
`research/ideas/referee-calibration-rework-plan.md`.

## Sources

- Qwen quickstart, sampling for thinking mode: https://qwen.readthedocs.io/en/latest/getting_started/quickstart.html
- Gemma 4 sampling defaults (Unsloth): https://unsloth.ai/docs/models/gemma-4
- Gemma 4 thinking loops thread: https://discuss.ai.google.dev/t/gemma4-how-to-prevent-looping-output-in-thinking/173205
- Bespoke-MiniCheck-7B: https://huggingface.co/bespokelabs/Bespoke-MiniCheck-7B ; Ollama: https://ollama.com/library/bespoke-minicheck
- LLM-AggreFact: https://llm-aggrefact.github.io/blog ; MiniCheck paper: https://arxiv.org/abs/2404.10774v2
- HalluGuard (scores for MiniCheck-7B, Granite Guardian 3.3, GPT-4o, Qwen3-4B): https://arxiv.org/pdf/2510.00880
- Granite Guardian 3.3 on Ollama: https://ollama.com/ibm/granite3.3-guardian
- Decomposition Dilemmas: https://arxiv.org/html/2411.02400v2
- Replacing Judges with Juries (PoLL): https://arxiv.org/abs/2404.18796v2
- LLM judge calibration guide (MLflow): https://mlflow.org/articles/llm-judge-calibration/
