# Citation check

- Claims: 18
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 89% (16 supported, 2 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 40 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (2 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Impact: Upgrading requires caution and manual migration, as old code may no longer work . [13][15]
  - [13] unsupported. The source states that a MINOR bump means 'we added something new, but we didn't break anything old' and is 'safe to upgrade', whereas the claim asserts that upgrading requires caution and manual migration.
  - [15] supported. The source explicitly states that major version bumps involve breaking changes where old code no longer works.
- **partial** (0 of 1 sources) Per the specification, marking public API functionality as deprecated also requires a minor version increment . [6]
  - [6] partial. the model's quote is not in the source: The passage explicitly states that deprecating public API functionality requires a minor version increment.
- **partial** (0 of 2 sources) Upgrading is typically risk-free and can be automated safely since nothing else moves or breaks . [5][13]
  - [5] partial. The source states that patch upgrades involve no changes that break existing code ('nothing else moves'), but does not confirm that all types of upgrades are typically risk-free or can always be automated safely.
  - [13] unsupported. The source explicitly states that upgrading to a MAJOR version involves breaking changes where 'nothing else moves or breaks' is false.
  - [5+13] unsupported. The claim asserts that upgrading is typically risk-free and can be automated safely regardless of type, which contradicts Source 13 stating that MAJOR upgrades require manual migration and carry high risk.
