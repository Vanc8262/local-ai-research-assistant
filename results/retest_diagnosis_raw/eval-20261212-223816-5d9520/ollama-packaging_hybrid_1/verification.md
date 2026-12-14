# Citation check

- Claims: 14
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (14 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0)
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (1 of 4 sources) This server exposes both its native REST API and an OpenAI-compatible interface, which can be modified via the `OLLAMA_HOST` environment variable if network-wide exposure is needed , , , . [5][7][13][25]
  - [5] partial. the model's quote is not in the source: The passages confirm the existence of both a native API and an OpenAI-compatible interface, and specify that OLLAMA_HOST is used for network exposure.
  - [7] unsupported. The source confirms the existence of both APIs but does not mention the OLLAMA_HOST environment variable or network exposure settings.
  - [13] partial. The passages confirm the existence of a REST API and the use of OLLAMA_HOST for network exposure, but they do not mention an OpenAI-compatible interface.
  - [25] supported. The source confirms the existence of both a REST API and an OpenAI-compatible endpoint, and another passage details the use of OLLAMA_HOST for network exposure.
