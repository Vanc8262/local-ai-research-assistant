# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

### How Models Are Defined and Packaged
To Ollama, a model is not just a single file, but rather a small OCI-style JSON manifest paired with content-addressed blobs stored locally under `~/.ollama/models` [1], [6].
* **The Manifest and Blobs:** A registry entry (such as a model name and tag) resolves to a manifest that lists various layers by their SHA-256 digests [1], [6]. These layers are content-addressed and deduped so that models sharing weights do not duplicate files on disk [1], [6]. The layers include a configuration blob, small metadata blobs (handling things like prompts, parameters, system messages, templates, licenses, and adapters), and a large weights blob [1], [6].
* **The Modelfile:** A model is built or customized using a plain-text recipe called a **Modelfile** (similar in design to a Dockerfile) [3], [6]. Compiled using the `ollama create` command, a Modelfile uses instructions like `FROM` to designate base weights (from the Ollama library, a local GGUF file, or a Safetensors folder/directory), alongside `PARAMETER`, `SYSTEM`, `MESSAGE`, and `TEMPLATE` instructions to configure runtime behaviors, context lengths, and system prompts [3], [4], [14].

### Weight Format
Ollama uses the **GGUF** (GPT-Generated Unified Format) file format as its standard container for model weights [2], [12]. GGUF is a single-file binary format designed for efficient inference that embeds typed key/value KV metadata, tensor descriptors, and raw quantized tensor bytes (such as Q4_0 or Q4_K_M) directly within the file [1], [5], [12], [22]. While Ollama natively handles GGUF weights, it can also transparently import and convert other formats like Safetensors internally during the `ollama create` process via a Modelfile [16], [18]. On Apple Silicon, Ollama also supports Apple's MLX format through its MLX-based engine [21], [27].

### Engine and Port
* **Inference Engine:** Ollama primarily runs models through a backend derived from **llama.cpp** (which directly utilizes the GGML/GGUF tensor framework and can interact natively with Go or C++ layers) [26]. Additionally, Ollama features an MLX-based engine specifically for handling MLX-format models on Apple Silicon hardware [21], [27].
* **Port:** Ollama runs as a background server daemon that listens by default on **port 11434** (`127.0.0.1:11434`) [4], [5], [13], [24]. This server exposes both its native REST API and an OpenAI-compatible interface, which can be modified via the `OLLAMA_HOST` environment variable if network-wide exposure is needed [5], [7], [13], [25].

## Sources

[1] ollama-book/02-models-modelfiles-and-gguf.md at main · rumitvn/ollama-book · GitHub  
    https://github.com/rumitvn/ollama-book/blob/main/02-models-modelfiles-and-gguf.md
[2] LM Studio vs Ollama 2026: Which to Run LLMs Locally  
    https://klymentiev.com/blog/lm-studio-vs-ollama
[3] Ollama Modelfile: Instructions, Templates and GGUF Import | Refusal Rate  
    https://refusalrate.com/ollama-modelfile
[4] What Is Ollama? Models, GPU Requirements, Setup (2026)  
    https://www.aquanode.io/blog/what-is-ollama
[5] Why did Ollama become the de facto standard for local LLMs? — Understanding how to choose based on VRAM, GGUF, and runtimes｜Bunny  
    https://note.com/keen_weasel38/n/nb548e189ec28?hl=en
[6] 35. Ollama Explained: How Local Models Load, Run and Unload  
    https://www.youtube.com/watch?v=Ax4ZAcS6Ug8
[7] How to Set Up and Use Ollama for Local LLM Inference  
    https://www.adaptiverecall.com/open-source-llms/ollama-setup.php
[8] The Complete Guide to Ollama: Local LLM Inference Made Simple (VIDEO)  
    https://multimodalai.substack.com/p/the-complete-guide-to-ollama-local
[9] How to Run AI Locally With Ollama: Complete 2026 Guide  
    https://vucense.com/ai-intelligence/local-llms/how-to-run-ai-locally-ollama-guide
[10] Medium  
    https://pub.towardsai.net/overview-of-ollama-architecture-deep-dive-8c03097d6996
[12] Models - Ollama  
    https://www.mintlify.com/ollama/ollama/models
[13] How to Run AI Locally With Ollama: Complete 2026 Guide  
    https://vucense.com/ai-intelligence/local-llms/how-to-run-ai-locally-ollama-guide
[14] Ollama Review 2026: Run Local LLMs | OpenSourcesAI  
    https://opensourcesai.com/tools/ollama
[15] Ollama Local Models Tutorial: Setup to First Run — Enterprise DNA  
    https://enterprisedna.co/resources/guides/guide-ollama-local-models
[16] From LoRA Adapter to One File: Packaging a Local Model for Ollama and LM Studio — Joche Ojeda  
    https://www.jocheojeda.com/2026/08/22/one-file-model-ollama-lmstudio
[17] What Is Ollama? How It Runs and Manages Local AI Models  
    https://www.cognativ.com/blogs/post/what-is-ollama-local-ai-and-language-model-management/322
[18] vLLM vs Ollama (2026): Performance, Concurrency, llama.cpp, and Which to Pick  
    https://www.morphllm.com/comparisons/vllm-vs-ollama
[19] LLM Fine-Tuning with Ollama and llama.cpp in 2026 | Local AI Ops  
    https://localaiops.com/posts/llm-fine-tuning-with-ollama-and-llama-cpp-in-2026
[20] How to Run a GGUF Model from Hugging Face in Ollama (2026)  
    https://webscraft.org/blog/yak-zapuskati-ggufmodeli-z-hugging-face-v-ollama?lang=en
[21] Ollama Review: Local LLM CLI, API & Install Guide  
    https://www.promptquorum.com/power-local-llm/ollama-review
[22] Ollama GGUF Import: Load Fine-Tuned Models Locally (2026) | ADHDecode  
    https://adhdecode.com/articles/ollama/ollama-fine-tuned-model-gguf-import
[23] How to Run LLMs Locally With Ollama (2026 Setup Guide) | AI Weekly  
    https://aiweekly.co/learning-ai/generative-ai/how-to-run-llms-locally-with-ollama
[24] Ollama Review 2026: Run Local LLMs | OpenSourcesAI  
    https://opensourcesai.com/tools/ollama
[25] What Is Ollama? How to Use Ollama to Run LLMs Locally | FreeAPIHub  
    https://freeapihub.com/blog/run-customize-open-source-llms-locally-using-ollama
[26] What Is Ollama? Run Your First Local LLM in Minutes | AI/TLDR  
    https://ai-tldr.dev/learn/local-open-models/running-models-locally/what-is-ollama
[27] Ollama Review: Local LLM CLI, API & Install Guide  
    https://www.promptquorum.com/power-local-llm/ollama-review
[28] Ollama vs vLLM vs llama.cpp: Which Local LLM Engine? - DEV Community  
    https://yo+challenge@dev.to/amareswer/ollama-vs-vllm-vs-llamacpp-which-local-llm-engine-58h6
[29] What Is Ollama? How It Works, Models and Use Cases – centron  
    https://www.centron.de/tutorials/what-is-ollama-how-it-works
