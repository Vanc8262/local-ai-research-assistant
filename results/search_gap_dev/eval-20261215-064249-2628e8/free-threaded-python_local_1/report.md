# What is free-threaded Python, and what does PEP 703 change?

Free-threaded Python is an implementation of CPython that removes the Global Interpreter Lock (GIL), allowing multiple threads to execute Python bytecode truly in parallel on different CPU cores [1]. PEP 703 proposes adding a build configuration flag (`--disable-gil`) to CPython to compile an interpreter without the GIL [3]. Because removing the lock changes the Python object header to support biased reference counting, the free-threaded build is not ABI-compatible with the standard build [3]. To use this feature, wheels must be rebuilt and published under a separate ABI tag carrying a `t` suffix [3]. The proposal aims to make threading a viable path to real multi-core speedups for CPU-bound Python code [1].

The implementation began experimentally in Python 3.13, where the build was designated with a `t` suffix (e.g., `python3.13t`) and required explicit opt-in via a new build slot or environment variable [2]. In Python 3.13, the feature was experimental, carried a single-threaded performance cost, and had a C-extension ecosystem that was still catching up [1]. PEP 703 introduces finer-grained synchronization mechanisms, including biased reference counting plus targeted locking, replacing coarse-grained global locking [1]. Removing the GIL lets threaded Python code run in parallel on multiple cores without leaving the Python runtime [3].

PEP 703 marks the first phase toward a no-GIL Python, implemented in CPython 3.13 (released October 2024) [2]. The Steering Council formally accepted PEP 703 on 24 October 2023 with a phased rollout plan [3]. Phase I included making the free-threaded build available but explicitly experimental in Python 3.13 [16]. Phase II involves making the free-threaded build officially supported but still optional, which occurred in Python 3.14 (released October 2025) under criteria set by PEP 779 [2]. As of Python 3.14, the free-threaded build is officially supported and no longer experimental, though it remains optional and separate from the default interpreter [14]. The default Python build still ships with the GIL on every supported version; the free-threaded build is an opt-in variant [3].

Removing the GIL allows multiple CPU cores to execute raw Python bytecode simultaneously within a single process, dramatically improving scalability for CPU-bound workloads [5]. Single-threaded performance may be slightly slower (typically 5–10%) due to the overhead of atomic operations and thread-safe memory management [6]. Existing workarounds like multiprocessing add process overhead or runtime complexity without helping CPU-bound pure-Python code, whereas removing the GIL eliminates these issues for such code [3]. The GIL has been a major bottleneck for Python’s performance on multi-core CPUs, preventing true parallelism in CPU-bound workloads [6]. Libraries that depend on the current C API need updates for thread safety, and async IO remains the best tool for high concurrency networking [6].

CPython gained a build flag, `--disable-gil`, that compiles an interpreter without the GIL [8]. When built with `--disable-gil`, CPython defines the `Py_GIL_DISABLED` macro and adds a `t` to the ABI tag [10]. The free-threaded build is a separate artifact, and both GIL-enabled and no-GIL builds can coexist on the same machine [4]. Version managers like `uv` allow installing them side by side [4]. C extensions must be rebuilt, and wheels are published under a separate ABI tag carrying a `t` suffix [11]. If extension modules do not declare they support free-threaded Python, they can still be used – they just re-enable the GIL when imported [15]. The transition takes time, and the ecosystem must adapt gradually [2].

## Sources

[1] What is PEP 703 (free-threaded / no-GIL Python), and what does it change? | Python Interview Question | Interview Stacks  
    https://interviewstacks.com/stacks/python/concurrency-parallelism-async/what-is-pep-703-free-threaded-no-gil-python-and-what-does-it-change
[2] Free-Threaded Python: What Backend Devs Need to Know  
    https://www.refontelearning.com/blog/free-threaded-python-backend-developers
[3] https://pydevtools.com/handbook/explanation/what-is-pep-703.md  
    https://pydevtools.com/handbook/explanation/what-is-pep-703.md
[4] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[5] Why PEP 703?  
    https://prinzpiuz.in/post/pep-703
[6] What is PEP 703 and why is it important for Python? | Mohammad Khaki posted on the topic | LinkedIn  
    https://www.linkedin.com/posts/moekhaki_pep-703-making-the-global-interpreter-lock-activity-7384773591495790592-Ykjr
[7] PEP 703 - Making the Global Interpreter Lock Optional in CPython | peps ...  
    https://peps.python.org/pep-0703/
[8] PEP 703 - Making the Global Interpreter Lock Optional in CPython | peps ...  
    https://peps.pythonlang.net/pep-0703/
[9] Free-Threaded CPython (No-GIL / PEP 703) in Production: Architecture ...  
    https://devmanue.com/blog/free-threaded-cpython-no-gil-pep-703-production-scaling/
[10] PEP 703 - Making the Global Interpreter Lock Optional in CPython | peps ...  
    https://peps.python.org/pep-0703/
[11] What is PEP 703? | pydevtools  
    https://pydevtools.com/handbook/explanation/what-is-pep-703
[12] PEP 779: Criteria for supported status for free-threaded Python  
    https://discuss.python.org/t/84319
[13] PEP 779 – Criteria for supported status for free-threaded Python…  
    http://www.python.org/dev/peps/pep-0779/
[14] Free-threaded Python is no longer an experiment. Here's what it unlocked in my workload  
    https://tech.yahoo.com/computing/articles/free-threaded-python-no-longer-210017585.html#1
[15] PEP 779: Criteria for supported status for free-threaded Python  
    https://discuss.python.org/t/84319
[16] PEP 779 – Criteria for supported status for free-threaded Python…  
    http://www.python.org/dev/peps/pep-0779/
[17] Please decide a name for PEP 703 (nogil) · Issue #221 · python/s…  
    https://github.com/python/steering-council/issues/221
