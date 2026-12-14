# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

Based on the provided sources, Ollama packages and serves models on a local machine in the following ways:

* **Defining a Model:** Models are defined and customized using a **Modelfile**, which reads similarly to a Dockerfile [1]. A Modelfile uses commands like `FROM` (to pick a base model), `PARAMETER` (to set runtime options like temperature or the context window `num_ctx`), and `SYSTEM` (to set the system message) [1]. Under the hood, Ollama organizes models using registries and manifests where layers are content-addressed blobs (such as a large GGUF weights layer and smaller layers for prompt templates, system messages, parameters, adapters, and licenses) [1]. You can build a new model configuration using the `ollama create` command [1].
* **Weight Format:** Ollama uses **GGUF**, the standard quantized weight format, and can also run any GGUF file directly from Hugging Face alongside its own model library [2].
* **Engine:** Newer models run on Ollama's own engine, which calls the GGML tensor library directly from Go [1]. Additionally, Ollama relies on `llama.cpp`-based backends (and mentions MLX support on Apple Silicon) to run inference [3, 7].
* **Port and Server:** Ollama runs a background service/Go REST server that listens by default on **port 11434** (typically bound to `127.0.0.1` unless reconfigured via `OLLAMA_HOST`) [1, 3, 7]. Its REST API supports endpoints for tasks such as chat, generation, pulling, and creating models [1, 3], and it offers OpenAI-compatible (and Anthropic-compatible) endpoints for client applications [2, 4].

## Sources

[1] 35. Ollama Explained: How Local Models Load, Run and Unload  
    https://www.youtube.com/watch?v=Ax4ZAcS6Ug8
[2] LM Studio vs Ollama 2026: Which to Run LLMs Locally  
    https://klymentiev.com/blog/lm-studio-vs-ollama
[3] How to Run AI Locally With Ollama: Complete 2026 Guide  
    https://vucense.com/ai-intelligence/local-llms/how-to-run-ai-locally-ollama-guide
[4] Ollama Guide: Install, Run, REST API, Modelfiles (2026)  
    https://www.cohorte.co/blog/a-comprehensive-guide-to-ollama
[5] GitHub - Ralpberry-Labs/ollama-local-llm-guide: Ollama local LLM guide: run LLMs locally on Mac, Windows and Linux. RAM/VRAM sizing, tokens-per-second math, best open-weight models by memory, Ollama vs LM Studio vs llama.cpp vs MLX vs vLLM, setup steps, OpenAI-compatible APIs, local RAG, tuning and troubleshooting. · GitHub  
    https://github.com/Ralpberry-Labs/ollama-local-llm-guide
[6] Ollama for Managing Local Language Models: A KDnuggets Cheat Sheet - KDnuggets  
    https://www.kdnuggets.com/ollama-for-managing-local-language-models-a-kdnuggets-cheat-sheet
[7] What is Ollama? Local model runtime, API and settings | HoneyHive  
    https://www.honeyhive.ai/learn/ollama
[8] Run LLMs Locally with Ollama: 2026 Production Guide (with Code) — Cohorte  
    https://www.cohorte.co/blog/run-llms-locally-with-ollama-privacy-first-ai-for-developers-in-2025
