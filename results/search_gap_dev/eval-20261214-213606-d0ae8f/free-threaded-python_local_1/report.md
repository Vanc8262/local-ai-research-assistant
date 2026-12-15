# What is free-threaded Python, and what does PEP 703 change?

PEP 703 (Making the Global Interpreter Lock Optional in CPython) was accepted for Python 3.13 as an explicitly experimental feature [1]. This acceptance describes three phases of development for the work to remove the Global Interpreter Lock [2]. Phase I started early in the development of Python 3.13 and included making the free-threaded (GIL-less) Python build available but explicitly experimental [2]. Phase II would make the free-threaded build officially supported but still optional [2]. Phase III would make the free-threaded build the default [2].

PEP 779 establishes clear expectations and requirements for moving to Phase II, making the free-threaded Python build officially supported [2]. A whole bunch of people have been working on doing so, on both fronts, and it's going quite well [1]. The implementation details of, for example, lockless list and dict APIs, which rely on QSBR, and deadlock-avoiding critical sections, may be complex and difficult to get right [2]. Making more of CPython free-threading-safe is a relatively simple process, although more documentation on the basic guarantees the new APIs provide is probably needed [2].

The acceptance of PEP 703 was announced by the Steering Council, but the specific PEP establishing criteria for supported status does not come from the Steering Council itself [1]. Note Eagle-eyed readers may have noticed an overlap in authors of this PEP and the Steering Council at the time of PEP 703 acceptance [5]. The SC makeup has since changed [5]. Whether to move forward with PEP 703 (as well as ultimately making it the default) is a question of whether the costs outweigh the benefits [5]. Making free-threaded Python an officially supported build is important to signal that we're now at a stage where the design is finalised, the APIs are usable and stable, and we're satisfied the performance is acceptable [5]. We expect to use phase II to show clear benefits in real-world applications, as well as clearly define the cost in terms of performance, support burden, and ecosystem complexity [5].

## Sources

[1] PEP 779: Criteria for supported status for free-threaded Python  
    https://discuss.python.org/t/84319
[2] PEP 779 – Criteria for supported status for free-threaded Python…  
    http://www.python.org/dev/peps/pep-0779/
[3] Please decide a name for PEP 703 (nogil) · Issue #221 · python/s…  
    https://github.com/python/steering-council/issues/221
[4] PEP 779: Criteria for supported status for free-threaded Python  
    https://discuss.python.org/t/84319
[5] PEP 779 – Criteria for supported status for free-threaded Python…  
    http://www.python.org/dev/peps/pep-0779/
[6] smero7799/smero7799-pep-project  
    https://github.com/smero7799/smero7799-pep-project
