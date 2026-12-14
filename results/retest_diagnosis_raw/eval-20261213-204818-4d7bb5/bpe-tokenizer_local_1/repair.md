# Report repair

- Claims: 20 before, 18 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 90% before, 100% after
- Changes: 0 cited, 0 rewritten, 2 removed

## Changes

- **removed** In terms of selection criteria, standard BPE relies on the frequency of symbol pairs to choose which pairs are added to the vocabulary .
  - why: The source states that WordPiece relies on frequency while BPE does not, contradicting the claim.
- **removed** The vocabulary building process can be adapted for specific domains or constraints.
  - why: the decider doubts it (p 0.48, confidence 0.00); The passage explicitly states that the BPE algorithm was adapted for a specific domain (text-to-SQL), which supports the claim that the process can be adapted for specific domains.
