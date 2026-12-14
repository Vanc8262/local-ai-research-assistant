# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

Ollama serves models using the GGUF file format, which is self-contained and holds tensors, tokenizers, and all metadata needed to load and run the model in a single file [1]. This format focuses on quantization, the act of reducing precision in the model weights, which can lead to reduced memory usage and increased speed [1]. GGUF supports various data types including float32, float16, bfloat16, and quantized integer types ranging from 2-bit to 8-bit [1]. It also supports mixed-precision K-quants such as Q4_K, Q5_K, and Q6_K which use a block-based scheme with separate scale and minimum values per super-block [1]. The format superseded previous formats used by the project such as GGML and is typically produced by converting models developed with a different machine-learning library such as PyTorch [1]. Ollama runs as a software platform that enables easy deployment and interaction with many large language models locally [4]. Models served by Ollama can run on CPU or GPU depending on the configuration, with specific implementations like vLLM being used for high-throughput inference on GPUs [6]. While the specific default port is not explicitly stated in the provided text, related tools and interfaces often operate on localhost ports (e.g., http://localhost:7861 mentioned for a similar Python package) [9]. The system allows models larger than available memory to be served through operating-system paging because tensor data are aligned so that weights can be accessed directly through pointers without loading the entire file into RAM [1].

## Sources

[1] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[2] Optimizing RAG Techniques for Automotive Industry PDF Chatbots: A Case Study with Locally Deployed Ollama ModelsOptimizing RAG Techniques Based on Locally Deployed Ollama ModelsA Case Study with Locally Deployed Ollama Models  
    https://doi.org/10.1145/3707292.3707358
[3] d33bs/ollama-serve  
    https://github.com/d33bs/ollama-serve
[4] Lists of open-source artificial intelligence software  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Lists_of_open-source_artificial_intelligence_software
[5] Smart Prompt Analyzer and Recommendation System: An Ollama-Based Local LLM Platform for Prompt Quality Analysis and Optimization  
    https://doi.org/10.55248/gengpi.07.0726.2264
[6] Z33MScEssex/offline-llm-gateway  
    https://github.com/Z33MScEssex/offline-llm-gateway
[7] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[8] Saying, Not Knowing: Aggressively GGUF-Quantized Small Language Models Still Write Rare Words They Can No Longer Define  
    https://arxiv.org/abs/2610.04403
[9] QKV-Core/QKV-Core  
    https://github.com/QKV-Core/QKV-Core
[10] FADA: Fetal Ultrasound Interpretation Dataset — 56,805 Expert Sonographer Clinical Descriptions  
    https://doi.org/10.5281/zenodo.20104810
