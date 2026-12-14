# Report repair

- Claims: 15 before, 14 after
- Citation coverage: 93% before, 100% after
- Citation accuracy: 93% before, 100% after
- Changes: 1 cited, 0 rewritten, 1 removed

## Changes

- **removed** Ollama packages and serves models on a local machine through an architecture that combines container-like registries, explicit configuration text files, standardized weight containers, and a background server.
  - why: no likely source supports it
- **cited** Inference Engine: Ollama primarily runs models through a backend derived from llama.cpp (which directly utilizes the GGML/GGUF tensor framework and can interact natively with Go or C++ layers) , , , .
  - now: **Inference Engine:** Ollama primarily runs models through a backend derived from **llama.cpp** (which directly utilizes the GGML/GGUF tensor framework and can interact natively with Go or C++ layers) [26].
  - why: The passages confirm that Ollama is a Go application that wraps the C++ inference engine llama.cpp, which uses the GGUF format.
