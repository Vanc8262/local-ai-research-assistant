# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

Ollama packages and serves large language models locally on consumer hardware through a combination of a model registry, container-like content-addressed layers, and a local runtime [5, 11, 12].

### What file defines a model?
A model in Ollama is primarily defined and customized using a **Modelfile** [1, 5, 11]. Similar to a Dockerfile [5], a Modelfile is a plain-text recipe that dictates the runtime behavior of a model [11]. It uses commands like `FROM` to specify the base model or weight source (such as a GGUF file or Safetensors directory), `PARAMETER` to configure runtime settings (like temperature or context window size), `SYSTEM` to set the system prompt, and `TEMPLATE` to define the prompt format [5, 9, 11]. When a model is created or pulled, Ollama resolves this configuration into a registry manifest alongside the underlying weight layers [5, 11].

### What weight format does it use?
Ollama primarily uses the **GGUF** (GPT-Generated Unified Format) binary format for storing and running quantized model weights [6, 7, 15]. GGUF is an efficient single-file standard optimized for fast loading and inference, allowing models to be compressed via quantization (such as the default `Q4_K_M` format) to fit onto consumer hardware [6, 7, 15]. Additionally, Ollama supports Apple's **MLX** format via its MLX engine on Apple Silicon [13]. Under the hood, models are stored as content-addressed SHA-256 blobs, meaning that models sharing the same base weights deduplicate storage on disk [5, 15].

### What engine and port does it run on?
* **Engine:** Ollama relies primarily on **`llama.cpp`** (and its GGML/C++ heritage) as its core inference backend across macOS, Windows, and Linux to execute GGUF models [5, 8, 13]. On Apple Silicon, Ollama also features a native **MLX** engine option to run MLX-formatted models [13].
* **Port:** The local background server runs natively on **port 11434** (typically bound to `127.0.0.1`, though configurable via `OLLAMA_HOST`) [2, 8, 9, 10]. It exposes a local REST API that includes OpenAI-compatible and Anthropic-compatible endpoints [1, 2, 4].

## Sources

[1] LM Studio vs Ollama 2026: Which to Run LLMs Locally  
    https://klymentiev.com/blog/lm-studio-vs-ollama
[2] Ollama Guide: Install, Run, REST API, Modelfiles (2026)  
    https://www.cohorte.co/blog/a-comprehensive-guide-to-ollama
[3] GitHub - Ralpberry-Labs/ollama-local-llm-guide: Ollama local LLM guide: run LLMs locally on Mac, Windows and Linux. RAM/VRAM sizing, tokens-per-second math, best open-weight models by memory, Ollama vs LM Studio vs llama.cpp vs MLX vs vLLM, setup steps, OpenAI-compatible APIs, local RAG, tuning and troubleshooting. · GitHub  
    https://github.com/Ralpberry-Labs/ollama-local-llm-guide
[4] Ollama for Managing Local Language Models: A KDnuggets Cheat Sheet - KDnuggets  
    https://www.kdnuggets.com/ollama-for-managing-local-language-models-a-kdnuggets-cheat-sheet
[5] 35. Ollama Explained: How Local Models Load, Run and Unload  
    https://www.youtube.com/watch?v=Ax4ZAcS6Ug8
[6] What Is Ollama? Run Your First Local LLM in Minutes | AI/TLDR  
    https://ai-tldr.dev/learn/local-open-models/running-models-locally/what-is-ollama
[7] Models - Ollama  
    https://www.mintlify.com/ollama/ollama/models
[8] How to Run AI Locally With Ollama: Complete 2026 Guide  
    https://vucense.com/ai-intelligence/local-llms/how-to-run-ai-locally-ollama-guide
[9] What is Ollama? Local model runtime, API and settings | HoneyHive  
    https://www.honeyhive.ai/learn/ollama
[10] Ollama Review 2026: Run Local LLMs | OpenSourcesAI  
    https://opensourcesai.com/tools/ollama
[11] Ollama Local Models Tutorial: Setup to First Run — Enterprise DNA  
    https://enterprisedna.co/resources/guides/guide-ollama-local-models
[12] What Is Ollama? How It Works, Models and Use Cases – centron  
    https://www.centron.de/tutorials/what-is-ollama-how-it-works
[13] Ollama Review: CLI, API et installation locale LLM  
    https://www.promptquorum.com/power-local-llm/ollama-review
[14] Medium  
    https://dejanualex.medium.com/run-slms-locally-with-ollama-34c17a75b3c0
[15] What is Ollama? | Jeff Bailey  
    https://jeffbailey.us/blog/2026/04/27/what-is-ollama
[16] Medium  
    https://medium.com/@dejanualex/run-slms-locally-with-ollama-34c17a75b3c0
