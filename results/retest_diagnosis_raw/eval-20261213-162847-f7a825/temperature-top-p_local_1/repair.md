# Report repair

- Claims: 10 before, 10 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 80% before, 100% after
- Changes: 1 cited, 1 rewritten, 0 removed

## Changes

- **cited** The LLM determines which word should come next by using a statistical distribution of potential words whose probabilities are derived from contextual prevalence in the training data , .
  - now: The LLM determines which word should come next by using a statistical distribution of potential words whose probabilities are derived from contextual prevalence in the training data [6].
  - why: The passage directly states that LLMs use a statistical distribution whose probabilities are derived from contextual prevalence in training data to choose the next word.
- **rewritten** Top-p (nucleus sampling) and top-k are methods used for sampling from a probability distribution .
  - now: Top-p and top-k are methods used for sampling from a probability distribution [6].
  - why: the model's quote is not in the source: The source states that LLMs typically sample from a probability distribution and names top-k and top-p as methods used.
