# How does Ollama package and serve models on a local machine: what file defines a model, what weight format does it use, and what engine and port does it run on?

Ollama utilizes GGUF files to serve models internally, as GGUF has become the native model format of Ollama [4]. The GGUF file is a single binary file format that holds both tensors and metadata in one file, which makes it a self-contained format that stores the tensors, the tokenizer, and all the metadata needed to run the model [4].

This format is designed to support various data types, including common floating-point data formats such as float32, float16, and bfloat16, alongside quantized integer types ranging from 2-bit to 8-bit and 1.58-bit quantization [4].

Ollama runs with `llama.cpp` acting as its inference backend [4].

## Sources

[1] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[2] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[3] aiguy110/omp-hf  
    https://github.com/aiguy110/omp-hf
[4] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[5] d33bs/ollama-serve  
    https://github.com/d33bs/ollama-serve
[6] Optimizing RAG Techniques for Automotive Industry PDF Chatbots: A Case Study with Locally Deployed Ollama ModelsOptimizing RAG Techniques Based on Locally Deployed Ollama ModelsA Case Study with Locally Deployed Ollama Models  
    https://doi.org/10.1145/3707292.3707358
[7] Lists of open-source artificial intelligence software  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Lists_of_open-source_artificial_intelligence_software
[8] Smart Prompt Analyzer and Recommendation System: An Ollama-Based Local LLM Platform for Prompt Quality Analysis and Optimization  
    https://doi.org/10.55248/gengpi.07.0726.2264
