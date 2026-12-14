# How does Python's asyncio library run many concurrent tasks on a single thread?

Python's `asyncio` library achieves concurrency by allowing one single thread to manage multiple tasks or coroutines that multitask cooperatively [2]. In this asynchronous programming model, tasks begin executing without waiting for a different task to finish, and at any given time, a single task is executed [3]. The event loop manages this process, and when one non-blocking I/O bound task is happening, the Python interpreter can be used by another coroutine [2]. Event-driven architectures, including `asyncio`, handle tens of thousands of concurrent connections on a single thread by multiplexing I/O readiness via `epoll`, `kqueue`, or `io_uring` [1]. For this to function, the critical invariant is that callbacks must never block, because a single blocking callback will freeze every connection on the loop [1].

## Sources

[1] Governed Event Loops  
    https://doi.org/10.5281/zenodo.22769072
[2] Use cases for threading and asyncio in python  
    https://stackoverflow.com/questions/75471729/use-cases-for-threading-and-asyncio-in-python
[3] Real World Gevent and Asyncio usecase  
    https://stackoverflow.com/questions/58521927/real-world-gevent-and-asyncio-usecase
[4] Concurrent http requests using a blocking http library with Python in a single thread  
    https://stackoverflow.com/questions/32225538/concurrent-http-requests-using-a-blocking-http-library-with-python-in-a-single-t
[5] MagicStack/uvloop  
    https://github.com/MagicStack/uvloop
[6] Narasimha1997/aio-eth  
    https://github.com/Narasimha1997/aio-eth
[7] How to create Python3 Asynchronous Web Requests with asyncio & aiohttp?  
    https://stackoverflow.com/questions/64655186/how-to-create-python3-asynchronous-web-requests-with-asyncio-aiohttp
[8] runtime-config/runtime-config-py  
    https://github.com/runtime-config/runtime-config-py
