# What is free-threaded Python, and what does PEP 703 change?

Free-threaded Python is a specific build of CPython where the Global Interpreter Lock (GIL) is removed, allowing multiple OS threads to execute Python bytecode truly in parallel on multi-core CPUs [1]. This build replaces the coarse-grained global locking mechanism with finer-grained per-object synchronization, including biased reference counting and atomic operations [13].

Because removing the GIL alters the Python object header to support biased reference counting, the free-threaded build is not ABI-compatible with the standard build, requiring C extensions to be rebuilt and published under a separate ABI tag carrying a 't' suffix [2]. The primary goal of these changes is to enable real multi-core speedups for CPU-bound Python code, which was previously impossible to achieve efficiently with threading due to the GIL restricting execution to a single thread at a time [1].

The implementation involves significant architectural shifts, including the adoption of biased reference counting where the owning thread updates its local count without atomics while non-owning threads use atomic compare-and-swap instructions on a separate shared counter [12]. To further improve performance, the free-threaded build integrates mimalloc, a high-performance allocator designed for parallel workloads, replacing the traditional pymalloc which relied on the GIL [22]. Additionally, the garbage collector switches from a three-generation system to a single non-generational generation to reduce the impact of stop-the-world pauses in multithreaded applications [14].

As of Python 3.14, PEP 779 has moved the free-threaded build from an experimental status to officially supported, though it remains an opt-in variant alongside the default GIL-enabled build [3]. While the initial experimental phase in Python 3.13 carried a higher single-threaded performance cost, optimizations in Python 3.14 reduced the penalty on single-threaded workloads to roughly 5–10% through the re-enabling of the specializing adaptive interpreter [8]. Consequently, while multi-threaded CPU-bound workloads can see significant speedups like ~4x or even ~6–8× depending on the core count and workload, single-threaded code runs slightly slower due to the overhead of per-object locks and thread-safe variants of reference counting [5].

## Sources

[1] What is PEP 703 (free-threaded / no-GIL Python), and what does it change? | Python Interview Question | Interview Stacks  
    https://interviewstacks.com/stacks/python/concurrency-parallelism-async/what-is-pep-703-free-threaded-no-gil-python-and-what-does-it-change
[2] https://pydevtools.com/handbook/explanation/what-is-pep-703.md  
    https://pydevtools.com/handbook/explanation/what-is-pep-703.md
[3] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[4] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[5] PEP 703 Free-Threaded Python: What It Means and When It Lands | CodeGym  
    https://codegym.cc/groups/posts/python-pep-703-free-threaded-explained
[6] PEP 703 Free-Threaded Python: What It Means and When It Lands | CodeGym  
    https://codegym.cc/groups/posts/python-pep-703-free-threaded-explained
[7] Understanding Free-Threading - Python Concurrency: Asyncio & Free-Threading | Stanza  
    https://www.stanza.dev/courses/python-concurrency/free-threading/python-concurrency-no-gil-explained
[8] Free-Threaded Python: What Backend Devs Need to Know  
    https://www.refontelearning.com/blog/free-threaded-python-backend-developers
[9] Free-Threaded Python: What Backend Devs Need to Know  
    https://www.refontelearning.com/blog/free-threaded-python-backend-developers
[10] Race Conditions in Free-Threaded Python (PEP 703) C-Extensions  
    https://tech-champion.com/programming/python-programming/race-conditions-in-free-threaded-python-pep-703-c-extensions/feed
[11] Python 3.13 Free-Threaded Mode: What No-GIL Means for You - Java Code Geeks  
    https://www.javacodegeeks.com/2026/06/python-3-13s-free-threaded-mode-what-no-gil-actually-means-for-your-code.html
[12] Free-Threaded CPython (No-GIL / PEP 703) in Production: Architecture, Mimalloc Internals & True Multi-Core Python Scaling | devManue  
    https://devmanue.com/blog/free-threaded-cpython-no-gil-pep-703-production-scaling
[13] Python Free-Threading Deep Dive: Parallelism Without the GIL  
    https://www.w3computing.com/articles/python-free-threading-deep-dive-building-truly-parallel-multicore-applications-without-the-gil
[14] PEP 703 – Making the Global Interpreter Lock Optional in CPython | peps.python.org  
    https://peps.python.org/pep-0703
[15] Python Free-Threaded Build (PEP 703): No-GIL CPython Explained — ResumeLens Python Blog  
    https://www.resumelens.org/blog/python/python-free-threaded-pep-703
[16] Goodbye GIL: Exploring free-threaded mode in Python 3.14  
    https://www.linkedin.com/pulse/goodbye-gil-exploring-free-threaded-mode-python-314-adarsh-divakaran-a93ac
[17] Python support for free threading — Python 3.15.3 documentation  
    https://docs.python.org/3/howto/free-threading-python.html
[18] Python 3.14 PEP 703: Free-threaded mode improvements — Python versions  
    https://gdevops.frama.io/python/versions/3.14.0/free-threaded-mode-improvements/free-threaded-mode-improvements.html
[19] How free are threads in Python now?  
    https://blog.changs.co.uk/how-free-are-threads-in-python-now.html
[20] Python's GIL Is Finally Optional — Free Threading Explained (PEP 703)  
    https://www.youtube.com/watch?v=B6BKJHmhs9Y
[21] Python Software Foundation News: The Python Language Summit 2025: State of Free-Threaded Python  
    https://pyfound.blogspot.com/2025/06/python-language-summit-2025-state-of-free-threaded-python.html
[22] Python 3.14 and the free-threaded runtime — BuzzinTech  
    https://buzzintechhub.com/blog-detail.php?slug=python-3-14-free-threaded-nogil-architecture-guide
[23] PEP 703 Explained: How Python Finally Removes the GIL - DEV Community  
    https://dev.to/epam_india_python/pep-703-explained-how-python-finally-removes-the-gil-49d
[24] Python Complete Guide 2026: Free-Threading, JIT, uv & Asyncio  
    https://ecn-apps.com/pages/articles/python-complete-guide.html
[25] Python Threads vs Multiprocessing: When to Use Each? Guidelines for Efficiency & Code Clarity — w3reference.com  
    https://www.w3reference.com/blog/python-when-to-use-threads-vs-multiprocessing
[26] Free-Threaded Python Is Now Officially Supported: What PEP 779 Changes and What It Costs – WorthPosting  
    https://blog.teliaz.com/2026/09/25/free-threaded-python-is-now-officially-supported-what-pep-779-changes-and-what-it-costs
[27] Medium  
    https://medium.com/codecodecode/understand-cpython-like-a-theater-from-ticketing-to-stage-then-gil-nogil-and-what-3-13-3-14-3-1-eed05a662c74
[28] Compare Python 3.15's Free-Threaded Builds With Standard CPython  
    https://www.c-sharpcorner.com/article/compare-python-3-15s-free-threaded-builds-with-standard-cpython
