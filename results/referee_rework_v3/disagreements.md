# Disagreements: referee calibration v3

Fill in `final:` (supported, not_supported or unclear) and `reason:` for every pair, then run
`referee calibrate adjudicate --round v3` again. Don't edit anything else in this file.

## w002

Question: What are the main new features in the latest stable Python release?
Sentence: Both Python 3.14 and Python 3.15 introduce library changes, with Python 3.15 notably including a new profiling package featuring Tachyon , .
Source: What 's new in Python 3.15 — Python 3.15.1 documentation https://docs.python.org/3/whatsnew/3.15.html

- Van: supported
- Claude: not_supported (3.15's profiling package with Tachyon is there; the co-equal claim that 3.14 also introduced library changes is not)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w010

Question: How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?
Sentence: QLoRA reduces memory usage significantly compared to standard LoRA through a combination of advanced quantization techniques, data type optimizations, and efficient memory management strategies.
Source: LoRA vs. QLoRA : Efficient fine-tuning techniques for LLMs - Modal https://modal.com/blog/lora-qlora

- Van: supported
- Claude: not_supported (source credits quantising the low-rank matrices (4x); data type optimisations and memory management strategies are not there)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w014

Question: What are the pillars of the AWS Well-Architected Framework and what does each one cover?
Sentence: This pillar emphasizes the ability of a system to recover from infrastructure or service disruptions, dynamically acquire computing resources to meet demand, and mitigate disruptions .
Source: The AWS Well-Architected Framework Explained | StratusGrid https://stratusgrid.com/blog/aws-well-architected-framework-explained

- Van: supported
- Claude: not_supported (the passages' reliability text has recovery and horizontal scaling; dynamically acquiring resources to meet demand is not there)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w015

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: The "K_M" (Mosty) versions are specifically designed to push the quality boundary of lower bit-depth models by selectively applying higher-bit quantization to the most sensitive parts of the neural network architecture .
Source: llama.cpp pull request 1684: k-quants (new quantization types, sizes and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/k-quants-pr.pdf#page=4

- Van: supported
- Claude: not_supported (K_M uses Q6_K for half of attention.wv/feed_forward.w2 is there; "Mosty" as what K_M stands for, and "most sensitive parts", are not)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w024

Question: What are the pillars of the AWS Well-Architected Framework and what does each one cover?
Sentence: It emphasizes achieving high availability, effectively monitoring systems, and learning from operational events .
Source: AWS Well-Architected Framework: Six Key Pillars | Cloudticity https://blog.cloudticity.com/aws-war-pillars

- Van: supported
- Claude: not_supported (the reliability text gives high availability and recovery; monitoring and learning from operational events are operational excellence here)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w038

Question: How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?
Sentence: The primary difference lies in how QLoRA handles the base model weights during fine-tuning .
Source: LoRA vs. QLoRA : Efficient fine-tuning techniques for LLMs - Modal https://modal.com/blog/lora-qlora

- Van: supported
- Claude: not_supported (this source says QLoRA quantises the low-rank matrices, not the base model weights)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w040

Question: How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?
Sentence: While quantization reduces the storage size of the model weights, training large models still generates significant memory overhead from activations and gradients.
Source: QLoRA: Efficient Finetuning of Quantized LLMs (p. 2) file:///C:/Users/vanc8/Desktop/local-ai-codex/ai-llm/qlora.pdf#page=2

- Van: supported
- Claude: not_supported (page 2 mentions gradient checkpointing spikes, not activation and gradient overhead after quantisation)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w047

Question: What are the main new features in the latest stable Python release?
Sentence: Stable ABI for Free-threaded Builds (`abi3t`): A crucial development for C extensions, Python 3.15 introduces a new stable ABI (`abi3t`) for free-threaded Python builds (also known as "no-GIL" builds) .
Source: Python 3.15: Cool New Features for You to Try – Real Python https://realpython.com/python315-new-features

- Van: not_supported
- Claude: supported (abi3t, a new stable ABI for free-threaded builds (PEP 803))

final: not_supported
reason: Van's final call (02:37 UTC), Claude agreed: the 'no-GIL' gloss and 'crucial' are not in the source

## w048

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: Trade-off: By using the higher precision 6-bit quantization (`GGML_TYPE_Q6_K`) on crucial attention and feed-forward components, `Q4_K_M` aims to mitigate the quality degradation typically associated with aggressive 4-bit quantization, resulting in a relatively small file size with improved performance compared to a uniform Q4 quantization .
Source: llama.cpp pull request 1684: k-quants (new quantization types, sizes and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/k-quants-pr.pdf#page=4

- Van: supported
- Claude: not_supported (Q6_K for half of attention.wv/feed_forward.w2 is there; less quality loss than uniform Q4 is not stated)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w051

Question: How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?
Sentence: While standard LoRA is effective at reducing the trainable parameter count by only introducing small adapter matrices, QLoRA attacks the memory bottleneck associated with storing the enormous base model itself .
Source: LoRA vs. QLoRA : Efficient fine-tuning techniques for LLMs - Modal https://modal.com/blog/lora-qlora

- Van: supported
- Claude: not_supported (this source has QLoRA quantising the low-rank matrices, not tackling base-model storage)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w054

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: The primary function of these types is to allow users to choose a model that fits their hardware constraints while minimizing the loss of performance.
Source: llama.cpp quantize README (quantization types, size and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/llama-quantize-readme.pdf#page=4

- Van: supported
- Claude: not_supported (the README page has only the table and links; the purpose claim is not there)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w060

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: If the primary constraint is maximizing output quality and minimizing potential loss of accuracy, Q8_0 is the preferred choice, despite its larger size (7.95 GiB) and lower generation speed (50.93 t/s) .
Source: llama.cpp quantize README (quantization types, size and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/llama-quantize-readme.pdf#page=4

- Van: supported
- Claude: not_supported (7.95 GiB and 50.93 t/s are there; Q8_0 as the preferred choice for quality is not stated in this table)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w065

Question: What are the pillars of the AWS Well-Architected Framework and what does each one cover?
Sentence: The Cost Optimization pillar is concerned with avoiding unnecessary costs and maximizing business value .
Source: AWS Well-Architected Framework: The 6 Pillars Explained in Detail https://k21academy.com/aws-cloud/6-pillars-of-aws-well-architected-framework

- Van: supported
- Claude: not_supported (eliminating unnecessary costs is there; maximising business value is not in this source)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w069

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: Trade-off: This method is designed to achieve a smaller file size (due to the use of 4-bit quantization) while mitigating quality loss by applying higher precision (6-bit) to the most critical parts of the model's architecture .
Source: llama.cpp pull request 1684: k-quants (new quantization types, sizes and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/k-quants-pr.pdf#page=4

- Van: supported
- Claude: not_supported (Q6_K for half of attention.wv/feed_forward.w2 is there; "most critical parts" and mitigating quality loss are not stated)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w071

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: Q8\_0 represents a higher level of precision compared to the mixed Q4 or Q5 types.
Source: llama.cpp pull request 1684: k-quants (new quantization types, sizes and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/k-quants-pr.pdf#page=4

- Van: supported
- Claude: not_supported (the PR page names Q8_0 only for block size; it doesn't compare its precision with the Q4/Q5 mixes)

final: not_supported
reason: Van's final call (02:37 UTC): the PR never compares Q8_0's precision with the Q4/Q5 mixes

## w073

Question: What are the pillars of the AWS Well-Architected Framework and what does each one cover?
Sentence: Design Principles and Best Practices: The framework provides guidance on general architecture principles as well as specific implementation advice for different workloads .
Source: PDF AWS Well-Architected Framework https://pages.awscloud.com/rs/112-TZM-766/images/AWS_Well-Architected_Framework.pdf

- Van: supported
- Claude: not_supported (general design principles and specific best practices are there; advice for different workloads is not (the guidance is by pillar))

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w085

Question: How does Self-RAG differ from standard retrieval-augmented generation?
Sentence: Self-RAG can retrieve multiple times throughout the generation process or even re-trigger retrieval if initial grounding is insufficient , , .
Source: Self-RAG: Learning to Retrieve, Generate and Critique through Self-Reflection https://selfrag.github.io

- Van: supported
- Claude: not_supported (retrieving multiple times is there; re-triggering when grounding is insufficient is not in this source)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w106

Question: How does Self-RAG differ from standard retrieval-augmented generation?
Sentence: If it deems retrieval unnecessary (for instance, when factual knowledge isn't required), it can proceed without retrieving documents .
Source: Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection (p. 2) file:///C:/Users/vanc8/Desktop/local-ai-codex/rag/self-rag.pdf#page=2

- Van: not_supported
- Claude: supported (conventional RAG retrieves regardless of need (example needs no factual knowledge); Self-RAG retrieves on demand (borderline))

final: not_supported
reason: Van's final call (02:37 UTC), Claude agreed: the source does not say Self-RAG skips retrieval when facts aren't needed

## w113

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: The GGUF quantization types Q4_K_M, Q5_K_M, and Q8_0 have specific characteristics regarding size, bits per weight, and quality loss , .
Source: llama.cpp quantize README (quantization types, size and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/llama-quantize-readme.pdf#page=4

- Van: supported
- Claude: not_supported (the table gives size and bits/weight; no quality-loss figures on this page)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w122

Question: How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?
Sentence: Compression: In standard LoRA, the original pre-trained weights are typically maintained in a higher precision (e.g., 16-bit).
Source: QLoRA: Efficient Finetuning of Quantized LLMs - arXiv https://arxiv.org/html/2305.14314v1

- Van: supported
- Claude: not_supported (this excerpt doesn't say standard LoRA keeps the base weights in 16-bit)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)

## w133

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: It typically saves around 70-75% of memory compared to FP16 , .
Source: LLM Quantization Explained: Run Bigger Models on Less RAM - Enclave AI - Private, Local, Offline AI Assistant for MacOS and iOS https://enclaveai.app/blog/2026/03/15/llm-quantization-explained-gguf-guide

- Van: supported
- Claude: not_supported (Q4 is 73% smaller than FP16 here; the 70-75% range is not stated (borderline))

final: not_supported
reason: Van's final call (02:37 UTC): the source says 73%; the 70-75% range is not stated

## w135

Question: What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?
Sentence: However, this high fidelity comes with the largest file size and highest memory usage compared to the 4-bit or 5-bit hybrid schemes .
Source: llama.cpp pull request 1684: k-quants (new quantization types, sizes and perplexity) (p. 4) file:///C:/Users/vanc8/Desktop/local-ai-codex/local-models/k-quants-pr.pdf#page=4

- Van: supported
- Claude: not_supported (the PR page gives no Q8_0 size or memory figure; largest-file claim is not on it)

final: not_supported
reason: Van accepted Claude's suggestion (strict rule: claim not stated in the source)
