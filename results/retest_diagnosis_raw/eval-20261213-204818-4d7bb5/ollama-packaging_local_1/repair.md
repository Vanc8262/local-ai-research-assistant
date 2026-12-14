# Report repair

- Claims: 9 before, 9 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 33% before, 100% after
- Changes: 6 cited, 0 rewritten, 0 removed

## Changes

- **cited** Ollama serves models using the GGUF file format, which is self-contained and holds tensors, tokenizers, and all metadata needed to load and run the model in a single file .
  - now: Ollama serves models using the GGUF file format, which is self-contained and holds tensors, tokenizers, and all metadata needed to load and run the model in a single file [1].
  - why: The source explicitly states that GGUF is self-contained and holds tensors, tokenizer, and metadata in a single file.
- **cited** This format focuses on quantization, the act of reducing precision in the model weights, which can lead to reduced memory usage and increased speed .
  - now: This format focuses on quantization, the act of reducing precision in the model weights, which can lead to reduced memory usage and increased speed [1].
  - why: The passage explicitly states that GGUF focuses on quantization to reduce memory usage and increase speed.
- **cited** GGUF supports various data types including float32, float16, bfloat16, and quantized integer types ranging from 2-bit to 8-bit .
  - now: GGUF supports various data types including float32, float16, bfloat16, and quantized integer types ranging from 2-bit to 8-bit [1].
  - why: The passage explicitly lists all the data types mentioned in the claim.
- **cited** It also supports mixed-precision K-quants such as Q4_K, Q5_K, and Q6_K which use a block-based scheme with separate scale and minimum values per super-block .
  - now: It also supports mixed-precision K-quants such as Q4_K, Q5_K, and Q6_K which use a block-based scheme with separate scale and minimum values per super-block [1].
  - why: The passage explicitly confirms the claim regarding specific K-quant variants using a block-based scheme with separate scale and minimum values.
- **cited** The format superseded previous formats used by the project such as GGML and is typically produced by converting models developed with a different machine-learning library such as PyTorch .
  - now: The format superseded previous formats used by the project such as GGML and is typically produced by converting models developed with a different machine-learning library such as PyTorch [1].
  - why: The source explicitly states that GGUF superseded GGML and is produced by converting models from libraries like PyTorch.
- **cited** The system allows models larger than available memory to be served through operating-system paging because tensor data are aligned so that weights can be accessed directly through pointers without loading the entire file into RAM .
  - now: The system allows models larger than available memory to be served through operating-system paging because tensor data are aligned so that weights can be accessed directly through pointers without loading the entire file into RAM [1].
  - why: The passage explicitly states that GGUF aligns tensor data to allow direct pointer access for serving models larger than available memory via OS paging.
