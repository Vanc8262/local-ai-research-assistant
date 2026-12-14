# How does Python's asyncio library run many concurrent tasks on a single thread?

Python's `asyncio` library achieves concurrency on a single thread through a combination of an event loop, coroutines, cooperative multitasking, and operating system polling primitives [1, 2, 8]. Rather than executing tasks in parallel, `asyncio` interleaves tasks so that waiting periods (such as for network I/O) overlap, maximizing throughput without the memory and context-switching overhead of OS threads [2, 3, 10].

The mechanism relies on several key components:

* **The Single-Threaded Event Loop:** At the core of `asyncio` is the event loop, which acts as a scheduler running entirely within a single OS thread [1, 8]. Because everything runs on one thread, it completely sidesteps the complexities and bottlenecks of Python's Global Interpreter Lock (GIL) [8].
* **Coroutines and Cooperative Multitasking:** Unlike preemptive multithreading—where the operating system interrupts tasks arbitrarily—`asyncio` uses **cooperative multitasking** [1, 4]. Coroutines (defined with `async def`) run until they explicitly yield control by using the `await` keyword [1, 6, 9].
* **Suspending and Switching:** When a coroutine encounters an `await` expression (such as waiting for an HTTP request, a database query, or a timer), it suspends execution rather than blocking the thread [3, 9, 18]. Control is handed back to the event loop, which inspects its ready queue and selects another ready task to run [1, 4, 13].
* **OS-Level I/O Multiplexing:** While tasks are waiting on I/O, they are parked behind futures or tasks while the event loop leverages operating system polling primitives—such as `epoll` on Linux, `kqueue` on macOS, and `IOCP` on Windows—to monitor file descriptors [2, 5, 13]. When the OS indicates that socket data is ready or a timer has fired, the event loop resolves the futures and schedules the corresponding task back onto the ready queue [1, 5, 13].

Through this continuous cycle of running ready tasks, suspending at `await` boundaries, polling the OS, and resuming completed work, `asyncio` can manage thousands of active connections concurrently on a single thread [2, 8, 12]. However, sources critically note that this model is strictly designed for I/O-bound workloads [1, 14]. If a coroutine performs a long-running CPU-bound calculation or a synchronous blocking call (like `time.sleep()`), it freezes the entire event loop and halts all concurrent tasks [9, 11, 17].

## Sources

[1] How asyncio works — Python 3.15.3 documentation  
    https://docs.python.org/3/howto/a-conceptual-overview-of-asyncio.html#event-loop
[2] Python Asyncio Deep Dive: Coroutines, Tasks, and Event Loops  
    https://www.locionic.com/en/blog/python-asyncio-deep-dive
[3] Python asyncio Event Loop | Abhik Sarkar  
    https://www.abhik.ai/concepts/language-internals/asyncio-event-loop
[4] Explain event loop in asyncio. – Python Interview Q&A | Interview Remedy  
    https://interviewremedy.com/interview-questions/python/explain-event-loop-in-asyncio-787
[5] Python Green Threads vs OS Threads | Abhik Sarkar  
    https://www.abhik.ai/concepts/python/green-threads-vs-os-threads
[6] The Event Loop & Coroutines - Python Concurrency: Asyncio & Free-Threading | Stanza  
    https://www.stanza.dev/courses/python-concurrency/mastering-asyncio/python-concurrency-event-loop-coroutines
[7] asyncio Event Loop Internals: Tasks, Futures, and the Run Cycle — ResumeLens Python Blog  
    https://www.resumelens.org/blog/python/python-asyncio-event-loop-internals
[8] Understanding the `asyncio` Event Loop | Grasp  
    https://paths.grasp.study/modules/07a7764f-3eba-4ed2-b57b-bc534d7666de/lessons/bfa753aa-ac3d-49a5-a25b-0b8bcfcc7937
[9] Python asyncio Shutdown Hangs — CancelledError Swallowing  
    https://thecodeforge.io/python/coroutines-asyncio-python
[10] Python Asyncio Tutorial: Coroutines, Tasks, and Scraping  
    https://dzone.com/articles/python-asyncio-concurrency-scraper-tutorial
[11] Event Loop in Python: How asyncio Enables Concurrent Execution - PyLand Blog  
    https://pylandschool.com/en/blog/article/asyncio-event-loop
[12] Python asyncio Event Loop: Complete Guide | Application Architect  
    https://www.application-architect.com/posts/python-asyncio-event-loop-complete-guide
[13] Python Asyncio Event Loop - Interview | HireMe AI | HireMe AI  
    https://interviewasssistant.com/en/interview-questions/python-asyncio-event-loop
[14] Async Internals in Python: Event Loop, Coroutines & What Actually Happens Under the Hood  
    https://www.linkedin.com/pulse/async-internals-python-event-loop-coroutines-what-actually-aswani-hxvfc
[15] How Python Asyncio Works: Event Loop, Coroutines, and Performance…  
    https://pythonskillset.com/articles/how-asyncio-works-and-powers-high-performance-python-applications
[16] The Ultimate Guide to Mastering Python’s Asyncio Loop (Without Common Bugs) | AI Systems Design From Scratch  
    https://aminblm.github.io/ai_systems_design_from_scratch/the-ultimate-guide-to-mastering-pythons-asyncio-loop-without-common-bugs
[17] Python Async & Concurrency Reference | Locionic  
    https://www.locionic.com/en/blog/python-async-complete-reference
[18] Complete Guide to Python Asyncio | Guide | StackPractices  
    https://stackpractices.com/guides/complete-guide-python-asyncio
[19] Understanding Asyncio and Threads in Python - Backendmesh  
    https://www.backendmesh.com/understanding-asyncio-vs-threads-in-python
[20] One Thread, Many Tasks: A Practical Deep Dive into Python's asyncio  
    https://www.pykit.org/one-thread-many-tasks-a-practical-deep-dive-into-pythons-asyncio
