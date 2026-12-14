# Citation check

- Claims: 13
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (13 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 27 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 3 sources) When the OS indicates that socket data is ready or a timer has fired, the event loop resolves the futures and schedules the corresponding task back onto the ready queue . [1][5][13]
  - [1] unsupported. The passages discuss the general function of the event loop but do not explain the specific mechanism of handling socket data or timer events.
  - [5] supported. The passage directly states that upon I/O completion, the loop resolves Futures and schedules tasks onto the ready queue.
  - [13] partial. The passage confirms the loop responds to I/O and timer events by resuming coroutines, which is functionally equivalent to resolving futures and scheduling tasks.
- **supported** (2 of 3 sources) If a coroutine performs a long-running CPU-bound calculation or a synchronous blocking call (like `time.sleep()`), it freezes the entire event loop and halts all concurrent tasks . [9][11][17]
  - [9] supported. The source states that CPU-bound coroutines block the entire loop, which aligns with the claim that such actions halt all concurrent tasks.
  - [11] unsupported. The passage mentions that async won't help with CPU bound tasks and warns about coroutines holding the CPU, but it does not explicitly state that the event loop will freeze or halt all concurrent tasks.
  - [17] supported. The source explicitly warns that blocking operations halt all concurrent requests within the worker process.
