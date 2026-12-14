# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (19 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0)
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 2 sources) Instead of sitting blocked while waiting for an I/O operation (like a network request or database query) to finish, non-blocking I/O requests return immediately . [6][9]
  - [6] unsupported. The passages describe tasks yielding control and being suspended while waiting for I/O, rather than returning immediately.
  - [9] supported. The passage explicitly states that making a non-blocking I/O request returns immediately.
- **supported** (1 of 2 sources) When the original I/O operation eventually completes, the event loop resumes the waiting coroutine where it left off . [2][9]
  - [2] unsupported. The passage describes how the event loop switches tasks during waiting but does not explicitly state that it resumes the waiting coroutine upon I/O completion.
  - [9] supported. The passage explicitly states that the event loop resumes awakened coroutines when I/O becomes ready.
