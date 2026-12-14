# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

GGUF is used in the popular llama.cpp and ollama frameworks [3]. The GGUF format supports storage types such as f32, f16, and q8\_0 [1].

To serve models locally, a specific file, such as M.gguf, is required when using the Goldfish server [1]. The Goldfish server can be run using the command `goldfish serve -m M.gguf` [1]. This server can be configured to run on a specific port, such as 8080, and can use a host address like 127.0.0.1 [1].

The GGUF format utilizes mixed-precision K-quants, which are commonly used for post-training quantization of open-weight language models to reach consumer hardware [2]. In addition to GGUF, the conversion process from a Hugging Face directory to GGUF uses files like `config.json`, `tokenizer.json`, `pytorch_model.bin`, or `model.safetensors` [1].

## Sources

[1] rzafiamy/goldfish-rs  
    https://github.com/rzafiamy/goldfish-rs
[2] Saying, Not Knowing: Aggressively GGUF-Quantized Small Language Models Still Write Rare Words They Can No Longer Define  
    https://arxiv.org/abs/2610.04403
[3] Mind the Gap: A Practical Attack on GGUF Quantization  
    https://proceedings.mlr.press/v267/egashira25a.html
[4] d33bs/ollama-serve  
    https://github.com/d33bs/ollama-serve
[5] Z33MScEssex/offline-llm-gateway  
    https://github.com/Z33MScEssex/offline-llm-gateway
[6] Optimizing RAG Techniques for Automotive Industry PDF Chatbots: A Case Study with Locally Deployed Ollama ModelsOptimizing RAG Techniques Based on Locally Deployed Ollama ModelsA Case Study with Locally Deployed Ollama Models  
    https://doi.org/10.1145/3707292.3707358
[7] Smart Prompt Analyzer and Recommendation System: An Ollama-Based Local LLM Platform for Prompt Quality Analysis and Optimization  
    https://doi.org/10.55248/gengpi.07.0726.2264
[8] Local-First AI Inference: Architectural Patterns for Fully Offline LLM Deployment — API Gateway, AI Routing, Distributed Systems, Sovereign AI, and Post-Cloud Architecture (Api-Oss-Fixed)  
    https://osf.io/my5we
