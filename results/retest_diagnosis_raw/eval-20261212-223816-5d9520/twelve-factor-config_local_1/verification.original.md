# Citation check

- Claims: 5
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 80% (4 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 2
- Passes the decider doubted: 2 (decider errors: 0)
- Result: fails (1 partial, 2 dangling citations)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 2 sources) The variables in the configuration might change with different app versions, including additions, removals, or modifications . specifies that a twelve-factor application must have deployment-specific configuration stored in environment variables and not in the code . [1][4]
  - [1] partial. the decider doubts it (p 0.43, confidence 0.01); The source states that twelve-factor apps use environment variables for configuration and that these variables can change with different app versions.
  - [4] partial. The source supports the requirement for environment variables but does not mention that configuration variables change with different app versions.
  - [1+4] partial. the decider doubts it (p 0.62, confidence 0.04); The sources confirm that configuration variables can change across versions and that twelve-factor applications must use environment variables for deployment-specific configuration.
- **supported** (1 of 3 sources) The methodology was introduced in 2011 . and cite A. [3][2][9]
  - [3] supported. The source explicitly states that the Twelve-Factor app methodology was introduced in 2011.
  - [2] unsupported. The provided passages do not mention when the methodology was introduced.
  - [9] unsupported. no source has this number
- **supported** (1 of 2 sources) Wiggins, The Twelve-Factor App, Heroku, 2011 as a reference , . [2][9]
  - [2] supported. The source explicitly lists the cited work in its reference section.
  - [9] unsupported. no source has this number
