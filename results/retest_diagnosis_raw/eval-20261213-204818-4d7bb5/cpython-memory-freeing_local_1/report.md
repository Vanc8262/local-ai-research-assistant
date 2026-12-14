# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

Based on the provided sources, the following information regarding how CPython frees memory and handles object cycles can be extracted:

Two essential garbage collection techniques exist: tracing and reference counting [1]. This combination allows for the detection of cycles on partially reference-counted heaps [1]. A final algorithm influenced by Jython's JyNI integration can identify these cycles while keeping the impact on integrated technologies and their existing garbage collector low [1]. The implementations verified using sophisticated tests show that a fully incremental version of the algorithm compensates for much of the overhead created by integrating both approaches [1]. Additionally, research indicates that removing CPython's Global Interpreter Lock exposes native code to concurrency absent from ordinary C types [6]. In the Pyrona project, a cyclic garbage collector has been designed and implemented for regions [8]. This collector collects entire region trees and can release the Global Interpreter Lock during the garbage identification phase [8]. Furthermore, a thread-safe mechanism manages weak references pointing to shared deeply immutable objects to handle concurrent deallocations and callbacks without crashes or deadlocks [8]. A Home Assistant integration manages CPython's garbage collector to keep event-loop pauses small on large instances [3]. This integration uses `gc.freeze()` to move current long-lived objects into a permanent set the collector skips, so subsequent gen-2 sweeps only scan what has been allocated since [3]. Daily maintenance optionally runs `unfreeze()`, `collect()`, and `freeze()` to reclaim anything frozen earlier that has since become garbage [3]. Research by Muhammad Mehdi checked QSBR point placement and native memory experiments for free-threaded CPython [5]. One long native Python call can delay reclaiming arrays retired by other threads, which can increase a service's memory footprint even when the busy thread does not use those arrays [5]. An artificial benchmark tool stresses the CPython garbage collector under controlled conditions to measure runtime, peak RSS, GC pause distribution, and uncollected-garbage object count [2]. The study identified 144 distinct bugs across free-threaded and conventional-GIL builds, including 95 previously unreported in public sources [6].

## Sources

[1] Efficient Cycle Collection in a Hybrid Garbage Collector with Reference Counting and Mark-and-Sweep  
    https://resolver.obvsg.at/urn:nbn:at:at-ubtuw:1-136061
[2] nascheme/cyclotron  
    https://github.com/nascheme/cyclotron
[3] bakerkj/ha-gc-manager  
    https://github.com/bakerkj/ha-gc-manager
[4] An In-memory Embedding of CPython for Offensive Use  
    https://doi.org/10.1109/spw53761.2021.00055
[5] mehdipanjwani7-glitch/qsbr-cut  
    https://github.com/mehdipanjwani7-glitch/qsbr-cut
[6] CONCURDEP: Event-Guided Analysis of Dependency Invalidation in CPython Concurrency  
    https://arxiv.org/abs/2609.28608
[7] initial-d/pymm-artifact  
    https://github.com/initial-d/pymm-artifact
[8] Memory Management for Pyrona-Enabled CPython  
    http://urn.kb.se/resolve?urn=urn:nbn:se:uu:diva-593587
