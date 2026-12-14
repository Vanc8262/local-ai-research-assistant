# Report repair

- Claims: 14 before, 13 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 93% before, 100% after
- Changes: 0 cited, 0 rewritten, 1 removed

## Changes

- **removed** The Human-Authored Solution as a Rubric: The pipeline splits the merged human pull request to construct the test environment and grading rubric .
  - why: the model's quote is not in the source: The source explicitly states that the pipeline splits a merged human PR into the 'gold patch' (source changes) and the 'test patch', noting that 'The human PR provides both the answer key and the grader for free' and that SWE-bench 'reuses the maintainers' own tests as the rubric.'
