# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

To handle groups of objects that point to each other, the goal of one work was to find an algorithm that efficiently combines both tracing and reference counting approaches to collect cycles in partially reference counted heaps [1].

Regarding general memory management, CPython's periodic gen-2 garbage collection walks the set of long-lived objects [2]. An integration that manages CPython's garbage collector can keep event-loop pauses small on large instances [2]. This integration can schedule a daily maintenance process which performs a full reset that reclaims anything frozen earlier that has since become garbage [2].

## Sources

[1] Efficient Cycle Collection in a Hybrid Garbage Collector with Reference Counting and Mark-and-Sweep  
    https://resolver.obvsg.at/urn:nbn:at:at-ubtuw:1-136061
[2] bakerkj/ha-gc-manager  
    https://github.com/bakerkj/ha-gc-manager
[3] nascheme/cyclotron  
    https://github.com/nascheme/cyclotron
[4] zpoint/CPython-Internals  
    https://github.com/zpoint/CPython-Internals
[5] CONCURDEP: Event-Guided Analysis of Dependency Invalidation in CPython Concurrency  
    https://arxiv.org/abs/2609.28608
[6] An In-memory Embedding of CPython for Offensive Use  
    https://doi.org/10.1109/spw53761.2021.00055
[7] mehdipanjwani7-glitch/qsbr-cut  
    https://github.com/mehdipanjwani7-glitch/qsbr-cut
[8] initial-d/pymm-artifact  
    https://github.com/initial-d/pymm-artifact
