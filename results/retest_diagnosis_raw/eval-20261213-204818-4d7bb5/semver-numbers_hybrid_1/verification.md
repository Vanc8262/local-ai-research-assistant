# Citation check

- Claims: 16
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (16 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 39 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Impact: Upgrading requires caution and manual migration, as old code may no longer work . [13][15]
  - [13] unsupported. The source states that a MINOR bump means 'we added something new, but we didn't break anything old' and is 'safe to upgrade', whereas the claim asserts that upgrading requires caution and manual migration.
  - [15] supported. The source explicitly states that major version bumps involve breaking changes where old code no longer works.
- **supported** (1 of 3 sources) Existing code will continue to work exactly as before without being disrupted . marking public API functionality as deprecated also requires a minor version increment . [13][14][6]
  - [13] supported. The passage explicitly states that a minor version bump ensures existing code continues to function identically while adding optional new features.
  - [14] partial. the model's quote is not in the source: The claim is explicitly supported by the statement regarding marking public API functionality as deprecated requiring a minor version increment.
  - [6] unsupported. The source explicitly states that marking public API functionality as deprecated requires a minor version increment, which contradicts the claim that existing code will continue to work exactly as before.
