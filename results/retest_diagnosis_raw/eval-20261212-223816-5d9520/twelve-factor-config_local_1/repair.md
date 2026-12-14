# Report repair

- Claims: 5 before, 4 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 80% before, 100% after
- Changes: 0 cited, 0 rewritten, 1 removed

## Changes

- **removed** The variables in the configuration might change with different app versions, including additions, removals, or modifications . specifies that a twelve-factor application must have deployment-specific configuration stored in environment variables and not in the code .
  - why: the decider doubts it (p 0.43, confidence 0.01); The source states that twelve-factor apps use environment variables for configuration and that these variables can change with different app versions.; The source supports the requirement for environment variables but does not mention that configuration variables change with different app versions.; the decider doubts it (p 0.62, confidence 0.04); The sources confirm that configuration variables can change across versions and that twelve-factor applications must use environment variables for deployment-specific configuration.
