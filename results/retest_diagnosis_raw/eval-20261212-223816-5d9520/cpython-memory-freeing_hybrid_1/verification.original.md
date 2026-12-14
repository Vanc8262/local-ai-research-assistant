# Citation check

- Claims: 17
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (17 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 3 (decider errors: 0)
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 3 (together) sources) In default builds of CPython, this cyclic collector is optimized using a generational approach (spanning multiple generations like 0, 1, and 2) to minimize performance overhead, while alternative or free-threaded builds may utilize different heap-scanning strategies , , . [1][2][12]
  - [1] unsupported. The source describes the general function of the cyclic collector but does not mention generational optimization or strategies for alternative builds.
  - [2] partial. The source confirms the generational approach used in default CPython but does not mention alternative or free-threaded builds.
  - [12] partial. the decider doubts it (p 0.70, confidence 0.12); The source explicitly states that the default build is a generational collector and that the free-threaded build uses a different, non-generational scanning strategy.
  - [1+2+12] supported. The sources confirm the default build uses a generational collector with three generations, and that free-threaded builds use different heap-scanning strategies.
