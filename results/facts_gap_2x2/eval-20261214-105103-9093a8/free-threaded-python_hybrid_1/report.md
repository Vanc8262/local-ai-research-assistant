# What is free-threaded Python, and what does PEP 703 change?

### What is Free-Threaded Python?

Free-threaded Python (often referred to as no-GIL Python) is an alternative build configuration of CPython that removes the Global Interpreter Lock (GIL) [1, 2]. Historically, the GIL acted as a coarse-grained mutex ensuring that only a single thread could execute Python bytecode at any given moment, which prevented true multi-threaded parallelism for CPU-bound tasks [1, 5].

The free-threaded build eliminates this global bottleneck, allowing multiple OS threads to execute Python bytecode truly in parallel on multi-core CPUs [1, 5, 29].

### What does PEP 703 change?

Authored by Sam Gross at Meta, **PEP 703** (*Making the Global Interpreter Lock Optional in CPython*) established the core architectural blueprint to make the GIL optional and remove it safely [2, 8, 30]. To achieve thread safety without the global lock, PEP 703 introduces several fundamental changes to CPython's internals [11, 14, 15]:

* **Finer-Grained Synchronization & Reference Counting:** It replaces global locking with biased and deferred reference counting, alongside targeted per-object synchronization locks and atomic operations, preventing race conditions during memory management without catastrophic performance penalties [1, 5, 11, 13].
* **Memory Allocation:** Because standard memory allocators (`pymalloc`) assume the presence of the GIL, the free-threaded build introduces optional support for alternative high-performance allocators designed for parallel workloads, such as `mimalloc` [11, 12].
* **ABI Incompatibility & C-Extensions:** Because removing the lock alters internal object headers, the free-threaded build is not ABI-compatible with the standard GIL-enabled build [8]. C-extensions must be explicitly recompiled to support free-threading, and wheels for these builds are published with a distinct `t` suffix (e.g., `3.13t`, `3.14t`) [3, 5, 8]. If a loaded C-extension does not declare free-threading support, the runtime can automatically re-enable the GIL [7, 28].

### Evolution and Rollout Status

The rollout of free-threaded Python follows a deliberate, multi-phase trajectory [10, 18]:
* **Python 3.13 (October 2024):** Implemented PEP 703 as an experimental, opt-in build configuration [1, 2, 9].
* **Python 3.14 (October 2025):** Advanced the build to an officially supported status under **PEP 779** (*Criteria for supported status for free-threaded Python*), though it remains an opt-in variant alongside the default GIL-enabled interpreter [2, 4, 5].

While single-threaded workloads incur a minor performance overhead (ranging roughly between 1% and 10% depending on the OS and benchmark suite) [28], CPU-bound multi-threaded applications can achieve significant speedups [5, 11]. However, making free-threading the default behavior across all installations remains planned for future phases, pending broader ecosystem readiness and telemetry data [3, 4, 17, 21].

## Sources

[1] What is PEP 703 (free-threaded / no-GIL Python), and what does it change? | Python Interview Question | Interview Stacks  
    https://interviewstacks.com/stacks/python/concurrency-parallelism-async/what-is-pep-703-free-threaded-no-gil-python-and-what-does-it-change
[2] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[3] Python: GIL, Free-Threaded Python (PEP 703), Subinterpreters — Concurrent and Parallel Programming | Socratopia Library  
    https://www.socratopia.app/library/concurrent-parallel-programming-en/chapter-22
[4] PEP 703 Free-Threaded Python: What It Means and When It Lands | CodeGym  
    https://codegym.cc/groups/posts/python-pep-703-free-threaded-explained
[5] PEP 703 Free-Threaded Python: What It Means and When It Lands | CodeGym  
    https://codegym.cc/groups/posts/python-pep-703-free-threaded-explained
[6] Goodbye GIL: Exploring free-threaded mode in Python 3.14  
    https://www.linkedin.com/pulse/goodbye-gil-exploring-free-threaded-mode-python-314-adarsh-divakaran-a93ac
[7] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[8] https://pydevtools.com/handbook/explanation/what-is-pep-703.md  
    https://pydevtools.com/handbook/explanation/what-is-pep-703.md
[9] Free-Threaded Python: What Backend Devs Need to Know  
    https://www.refontelearning.com/blog/free-threaded-python-backend-developers
[10] Python 3.13 Free-Threaded Mode: What No-GIL Means for You - Java Code Geeks  
    https://www.javacodegeeks.com/2026/06/python-3-13s-free-threaded-mode-what-no-gil-actually-means-for-your-code.html
[11] PEP 703 Explained: How Python Finally Removes the GIL - DEV Community  
    https://dev.to/epam_india_python/pep-703-explained-how-python-finally-removes-the-gil-49d
[12] PEP 703 Explained: How Python Finally Removes the GIL - DEV Community  
    https://dev.to/epam_india_python/pep-703-explained-how-python-finally-removes-the-gil-49d
[13] Python Free-Threaded Build (PEP 703): No-GIL CPython Explained — ResumeLens Python Blog  
    https://www.resumelens.org/blog/python/python-free-threaded-pep-703
[14] Race Conditions in Free-Threaded Python (PEP 703) C-Extensions  
    https://tech-champion.com/programming/python-programming/race-conditions-in-free-threaded-python-pep-703-c-extensions/feed
[15] Are we free-threaded ready? Looking at where free-threaded Python fails [PyCon DE & PyData 2026]  
    https://www.youtube.com/watch?v=Fj7KlGEcS8Q
[16] [Feature] Free-Threaded Python (3.14t / nogil) Support for SGLang · Issue #22889 · sgl-project/sglang · GitHub  
    https://github.com/sgl-project/sglang/issues/22889
[17] Python 3.14 Free-Threading True Parallelism Without the GIL - DEV Community  
    https://dev.to/edgar_montano/python-314-free-threading-true-parallelism-without-the-gil-a12
[18] The GIL Is Finally Dead: Free-Threaded Python Is Production-Ready in 2026 | BirJob  
    https://www.birjob.com/blog/python-free-threaded-gil-dead-production-ready
[19] Python 3.14 PEP 703: Free-threaded mode improvements — Python versions  
    https://gdevops.frama.io/python/versions/3.14.0/free-threaded-mode-improvements/free-threaded-mode-improvements.html
[20] Python GIL explained: free-threading and concurrency choices - Arc Employer Blog  
    https://arc.dev/employer-blog/python-gil
[21] PEP 779 – Criteria for supported status for free-threaded Python | peps.python.org  
    https://peps.python.org/pep-0779
[22] peps/peps/pep-0779.rst at 607ffe357b48bf45e4043b8ef173ec6cdf42b159 · python/peps · GitHub  
    https://github.com/python/peps/blob/607ffe357b48bf45e4043b8ef173ec6cdf42b159/peps/pep-0779.rst
[23] Python Software Foundation News: The Python Language Summit 2025: State of Free-Threaded Python  
    https://pyfound.blogspot.com/2025/06/python-language-summit-2025-state-of-free-threaded-python.html
[24] Python Software Foundation News: The Python Language Summit 2025: State of Free-Threaded Python  
    https://pyfound.blogspot.com/2025/06/python-language-summit-2025-state-of-free-threaded-python.html?featured_on=pythonbytes
[25] Python Free-Threading Guide  
    https://py-free-threading.github.io
[26] PEP 779: Free-threaded Python is officially supported | Hacker News  
    https://news.ycombinator.com/item?id=44520678
[27] Medium  
    https://levelup.gitconnected.com/the-gil-is-officially-gone-here-is-what-actually-changes-for-your-backend-2e07f44a4b15
[28] Python support for free threading — Python 3.15.3 documentation  
    https://docs.python.org/3/howto/free-threading-python.html
[29] Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza  
    https://www.stanza.dev/courses/python-concurrency/free-threading/python-concurrency-no-gil-explained
[30] Medium  
    https://medium.com/codecodecode/understand-cpython-like-a-theater-from-ticketing-to-stage-then-gil-nogil-and-what-3-13-3-14-3-1-eed05a662c74
