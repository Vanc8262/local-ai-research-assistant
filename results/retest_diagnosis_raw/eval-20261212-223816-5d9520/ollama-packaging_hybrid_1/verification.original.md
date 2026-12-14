# Citation check

- Claims: 15
- Citation coverage: 93% (1 uncited)
- Citation accuracy: 93% (13 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0)
- Result: fails (1 uncited, 1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **uncited** Ollama packages and serves models on a local machine through an architecture that combines container-like registries, explicit configuration text files, standardized weight containers, and a background server. 
- **partial** (0 of 4 sources) Inference Engine: Ollama primarily runs models through a backend derived from llama.cpp (which directly utilizes the GGML/GGUF tensor framework and can interact natively with Go or C++ layers) , , , . [4][8][10][18]
  - [4] partial. The source confirms Ollama uses llama.cpp as its backend and utilizes GGUF files, but it does not mention interaction with Go or C++ layers.
  - [8] partial. The source confirms that Ollama uses llama.cpp and the GGML/GGUF pipeline for inference, but does not mention interaction with Go or C++ layers.
  - [10] partial. The source confirms Ollama uses llama.cpp to run GGUF models but does not explicitly state that llama.cpp interacts natively with Go or C++ layers.
  - [18] partial. The source confirms Ollama uses a llama.cpp-derived backend and GGUF models, but does not mention interaction with Go or C++ layers.
  - [4+8+10+18] unsupported. The claim states the backend can interact natively with Go or C++ layers, but none of the provided passages mention Go or C++.
- **supported** (1 of 4 sources) This server exposes both its native REST API and an OpenAI-compatible interface, which can be modified via the `OLLAMA_HOST` environment variable if network-wide exposure is needed , , , . [5][7][13][25]
  - [5] partial. the model's quote is not in the source: The passages confirm the existence of both a native API and an OpenAI-compatible interface, and specify that OLLAMA_HOST is used for network exposure.
  - [7] unsupported. The source confirms the existence of both APIs but does not mention the OLLAMA_HOST environment variable or network exposure settings.
  - [13] partial. The passages confirm the existence of a REST API and the use of OLLAMA_HOST for network exposure, but they do not mention an OpenAI-compatible interface.
  - [25] supported. The source confirms the existence of both a REST API and an OpenAI-compatible endpoint, and another passage details the use of OLLAMA_HOST for network exposure.
