# What is free-threaded Python, and what does PEP 703 change?

Free-threaded Python refers to a version of CPython built or configured without the Global Interpreter Lock (GIL), enabling true multi-threaded parallelism where multiple threads can execute Python bytecode concurrently [1, 2, 6, 8].

**What PEP 703 Changes:**
PEP 703 ("Making the Global Interpreter Lock Optional in CPython") changes CPython by introducing an option to make the GIL optional [2, 8]. Accepted as an explicitly experimental feature starting in Python 3.13, PEP 703 lays out a multi-phase rollout to reshape CPython internals, semantics, APIs, and ABIs [1, 2].

Key aspects of the changes introduced by PEP 703 include:
* **True Parallelism:** By removing the GIL, CPU-bound tasks can achieve significant speedups (e.g., running multiple times faster than sequential counterparts) through multi-threading instead of being restricted to a single thread at a time [6].
* **Implementation Complexity:** Under the hood, PEP 703 incorporates complex internal mechanisms to manage thread-safety safely without the GIL, such as lockless list and dictionary APIs relying on QSBR (Quiescent State Based Reclamation) and deadlock-avoiding critical sections [2].
* **Ecosystem and Concurrency Shifts:** While the GIL previously provided implicit safety (such as preventing memory corruption, though it still allowed silent lost updates during multi-bytecode operations like `counter += 1`), free-threaded Python requires developers and AI tools to be much more careful with explicit locks and thread-safe data structures to prevent race conditions and deadlocks [3, 6].
* **Phased Rollout:** The proposal established an experimental phase (starting with a build-time option in Python 3.13) so that core developers, package maintainers, and the scientific/ML/AI ecosystem could test compatibility, adapt third-party packages, and resolve thread-related issues before it becomes a fully supported default [1, 2, 4].

## Sources

[1] PEP 703 (Making the Global Interpreter Lock Optional in CPython)…  
    https://discuss.python.org/t/37075
[2] PEP 779: Criteria for supported status for free-threaded Python  
    https://discuss.python.org/t/84319
[3] rowan-rb/cpython-concurrency-research  
    https://github.com/rowan-rb/cpython-concurrency-research
[4] Quansight-Labs/free-threaded-compatibility  
    https://github.com/Quansight-Labs/free-threaded-compatibility
[5] Quansight-Labs/free-threaded-compatibility  
    https://github.com/Quansight-Labs/free-threaded-compatibility
[6] buabaj/csync  
    https://github.com/buabaj/csync
[7] Free-threaded Python Community  
    https://discord.gg/rqgHCDqdRr
[8] CPython  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/CPython
