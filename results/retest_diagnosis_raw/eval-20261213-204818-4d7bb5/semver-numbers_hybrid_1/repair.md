# Report repair

- Claims: 18 before, 16 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 89% before, 100% after
- Changes: 0 cited, 1 rewritten, 1 removed

## Changes

- **rewritten** Per the specification, marking public API functionality as deprecated also requires a minor version increment .
  - now: marking public API functionality as deprecated also requires a minor version increment [6].
  - why: the model's quote is not in the source: The passage explicitly states that deprecating public API functionality requires a minor version increment.
- **removed** Upgrading is typically risk-free and can be automated safely since nothing else moves or breaks .
  - why: The source states that patch upgrades involve no changes that break existing code ('nothing else moves'), but does not confirm that all types of upgrades are typically risk-free or can always be automated safely.; The source explicitly states that upgrading to a MAJOR version involves breaking changes where 'nothing else moves or breaks' is false.; The claim asserts that upgrading is typically risk-free and can be automated safely regardless of type, which contradicts Source 13 stating that MAJOR upgrades require manual migration and carry high risk.
