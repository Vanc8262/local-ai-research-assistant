# Citation check

- Claims: 1
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (1 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 3 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 8 sources) Python 3.15 introduces explicit lazy imports, a built-in frozendict, a new sentinel type, unpacking inside comprehensions, a new profiling package, improvements to the JIT, stronger typing features, and several changes that make Python applications easier to observe and maintain . [1][2][5][7][9][14][12][13]
  - [1] partial. the decider doubts it (p 0.40, confidence 0.03); The passages list all specific features mentioned in the claim, including explicit lazy imports, frozendict, sentinel, unpacking in comprehensions, JIT improvements, and stronger typing features.
  - [2] partial. The source confirms most listed features but does not mention improvements to the JIT or changes making applications easier to observe and maintain.
  - [5] supported. The passage contains the exact sentence matching the claim word-for-word.
  - [7] partial. The source confirms lazy imports, frozendict, and the sentinel type but does not mention unpacking inside comprehensions, the new profiling package, JIT improvements, or stronger typing features.
  - [9] partial. The source confirms the existence of a new profiling tool ('Python 3.15's sampling profiler') but does not mention explicit lazy imports, frozendict, sentinel types, unpacking in comprehensions, JIT improvements beyond 'rebuilt tracing frontend', or stronger typing features.
  - [14] partial. the decider doubts it (p 0.18, confidence 0.32); The source text explicitly lists all the specific features mentioned in the claim, including explicit lazy imports, frozendict, sentinel type, unpacking in comprehensions, JIT improvements, and general standard library enhancements.
  - [12] unsupported. The provided passages only list deprecations and items pending removal in Python 3.15, without mentioning the new features like lazy imports, frozendict, or the new profiling package claimed.
  - [13] unsupported. The provided passages list API deprecation notices and initialization changes for Python 3.15 but do not mention any of the claimed new features like lazy imports, frozendict, or the new profiling package.
