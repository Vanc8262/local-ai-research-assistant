# Bench v2 check: kinds-dev

**PASS**: 0 labels and 94 gaps listed from 50 local reports; Van reads them next

Run on 2026-12-25 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- Evals: eval-20261224-192134-78b119, eval-20261225-033237-dab525.
- PASS here only means the list is complete. Check 5 passes when Van has read it and none is a claim.
- A sentence that holds a gap and a claim is listed with its gap part; the claim is still judged.

## Labels

None.

## Gaps

- eval-20261224-192134-78b119, python-315 (20261224-192227-b372bf): The sources do not say what specific deprecations were removed in Python 3.15.
- eval-20261224-192134-78b119, python-315 (20261224-192227-b372bf): The sources do not say which exact bug fixes were included in Python 3.15.
- eval-20261224-192134-78b119, python-315 (20261224-192227-b372bf): The sources do not say how much memory usage changed in Python 3.15.
- eval-20261224-192134-78b119, lora-vs-qlora (20261224-192612-6a92dd): The sources do not say exactly how much faster QLoRA training is compared to LoRA in terms of wall-clock time.
- eval-20261224-192134-78b119, lora-vs-qlora (20261224-192612-6a92dd): The sources do not say the specific algorithmic differences in gradient computation between QLoRA and LoRA beyond mentioning dequantization steps.
- eval-20261224-192134-78b119, lora-vs-qlora (20261224-192612-6a92dd): The sources do not say how QLoRA handles memory differently than LoRA regarding optimizer states other than the mention of paged optimizers.
- eval-20261224-192134-78b119, aws-pillars (20261224-192846-49e6ac): The sources do not say which specific services belong exclusively to each pillar beyond general mentions like IAM for Security or CloudWatch for Operational Excellence.
- eval-20261224-192134-78b119, aws-pillars (20261224-192846-49e6ac): The sources do not say the exact number of design principles for each pillar beyond general counts like 8 for Operational Excellence and 7 for Security.
- eval-20261224-192134-78b119, aws-pillars (20261224-192846-49e6ac): The sources do not say how to perform a Well-Architected Review step-by-step beyond mentioning the tool and checklists exist.
- eval-20261224-192134-78b119, aws-pillars (20261224-192846-49e6ac): The sources do not say the specific trade-offs between pillars in detail beyond stating they exist.
- eval-20261224-192134-78b119, aws-pillars (20261224-192846-49e6ac): The sources do not say the history of when the Sustainability pillar was added to the framework.
- eval-20261224-192134-78b119, gguf-quants (20261224-193243-859a32): The sources do not say what specific bit-per-weight numbers correspond exactly to the "M" suffix in Q4_K_M and Q5_K_M beyond general descriptions of mixed precision.
- eval-20261224-192134-78b119, gguf-quants (20261224-193243-859a32): The sources do not say how the exact perplexity loss percentages differ specifically between Q4_K_M and Q5_K_M for models other than those explicitly tested in benchmarks.
- eval-20261224-192134-78b119, gguf-quants (20261224-193243-859a32): The sources do not say the precise algorithmic steps used inside llama.cpp to determine the block-based scheme for K-quants versus uniform quantization for Q8_0.
- eval-20261224-192134-78b119, self-rag (20261224-193507-8ba741): The sources do not say how Self-RAG specifically handles vector database indexing strategies compared to standard RAG.
- eval-20261224-192134-78b119, self-rag (20261224-193507-8ba741): The sources do not say the exact mathematical formulas used for calculating reflection token probabilities in Self-RAG.
- eval-20261224-192134-78b119, self-rag (20261224-193507-8ba741): The sources do not say specific hardware requirements for deploying Self-RAG versus standard RAG.
- eval-20261224-192134-78b119, bm25 (20261224-193731-434524): The sources do not say what specific mathematical equations define the IDF component of the BM25 score.
- eval-20261224-192134-78b119, bm25 (20261224-193731-434524): The sources do not say the exact year BM25 was originally born out of information retrieval research.
- eval-20261224-192134-78b119, hnsw (20261224-194037-6c3b36): The sources do not say how the initial entry point is selected during the search phase other than describing it as a random node or the approximate center node.
- eval-20261224-192134-78b119, hnsw (20261224-194037-6c3b36): The sources do not say how the specific distance metric like cosine or euclidean distance is applied internally during the comparison steps without referencing user specification.
- eval-20261224-192134-78b119, hnsw (20261224-194037-6c3b36): The sources do not say how the graph handles dynamic updates or deletions of vectors beyond stating that no training step is required for insertion.
- eval-20261224-192134-78b119, hnsw (20261224-194037-6c3b36): The sources do not say how the index performs filtering operations on the results unless explicitly mentioned as a complication requiring separate measurement.
- eval-20261224-192134-78b119, hnsw (20261224-194037-6c3b36): The sources do not say how memory management specifically handles the case where the index exceeds the machine's memory budget when loaded and queried.
- eval-20261224-192134-78b119, flash-attention (20261224-194609-699715): The sources do not say exactly how FlashAttention changes the mathematical definition of self-attention beyond IO awareness.
- eval-20261224-192134-78b119, flash-attention (20261224-194609-699715): The sources do not explain the specific hardware constraints of older GPU architectures other than mentioning A100.
- eval-20261224-192134-78b119, kv-cache (20261224-195130-f94ff3): The sources do not say exactly how much memory is saved by using Multi-query Attention or Grouped-query Attention.
- eval-20261224-192134-78b119, kv-cache (20261224-195130-f94ff3): The sources do not say the specific formula for calculating KV cache size includes the number of multi attention layers as a multiplicative factor in the final byte count.
- eval-20261224-192134-78b119, speculative-decoding (20261224-195434-40ab78): The sources do not say exactly how speculative decoding handles cases where the target model has extremely few layers compared to the draft model.
- eval-20261224-192134-78b119, speculative-decoding (20261224-195434-40ab78): The sources do not say how speculative decoding performs when the prompt consists entirely of padding tokens without any history for n-gram matching.
- eval-20261224-192134-78b119, speculative-decoding (20261224-195434-40ab78): The sources do not say whether speculative decoding works effectively for non-transformer-based language models.
- eval-20261224-192134-78b119, speculative-decoding (20261224-195434-40ab78): The sources do not say if speculative decoding can accelerate the prefill phase of generation where the entire input prompt is processed in parallel.
- eval-20261224-192134-78b119, moe-routing (20261224-195808-061e28): The sources do not say exactly which mathematical formula or algorithm determines the score used by the gate to select the top-k experts without further specification beyond using Softmax as the router score function in traditional MoEs.
- eval-20261224-192134-78b119, moe-routing (20261224-195808-061e28): The sources do not say how the real-time router in GPT 5 specifically differs from the mixture of experts approach GPT 4 uses beyond stating that GPT 5 analyzes the prompt with an LLM to select which LLM model to use.
- eval-20261224-192134-78b119, moe-routing (20261224-195808-061e28): The sources do not say the specific threshold or mechanism for determining when training slows down compared to non-MoE models regarding the number of experts.
- eval-20261224-192134-78b119, moe-routing (20261224-195808-061e28): The sources do not say how the router in OpenAI's ChatGPT 5 differs from the mixture of experts approach GPT 4 uses beyond stating that GPT 5 uses a real-time router that selects between different LLM models.
- eval-20261224-192134-78b119, dpo (20261224-200046-893c61): The sources do not say how Direct Preference Optimization handles specific types of hallucinations differently from PPO.
- eval-20261224-192134-78b119, dpo (20261224-200046-893c61): The sources do not say how Direct Preference Optimization compares to other non-RL alignment methods like KTO or ORPO in terms of accuracy.
- eval-20261224-192134-78b119, dpo (20261224-200046-893c61): The sources do not say what specific tasks require PPO over DPO based on empirical benchmarks beyond general statements about online exploration.
- eval-20261224-192134-78b119, react-pattern (20261224-200419-88696e): The sources do not say exactly which version of Python is used to implement the ReAct loop in production environments.
- eval-20261224-192134-78b119, react-pattern (20261224-200419-88696e): The sources do not say how much faster ReAct agents are compared to non-agentic chatbots in terms of raw inference speed.
- eval-20261224-192134-78b119, react-pattern (20261224-200419-88696e): The sources do not say whether ReAct prompting is mandatory for all AI agents or if it can be adapted for non-tool-using models.
- eval-20261224-192134-78b119, free-threaded-python (20261224-200812-aea838): The sources do not say exactly when PEP 703's third phase will be implemented.
- eval-20261224-192134-78b119, free-threaded-python (20261224-200812-aea838): The sources do not say how much faster CPU-bound Python code runs in free-threaded mode compared to multiprocessing.
- eval-20261224-192134-78b119, free-threaded-python (20261224-200812-aea838): The sources do not say whether the free-threaded build will ever become the default installation.
- eval-20261224-192134-78b119, pandas-arrow (20261224-201216-12d9b5): The sources do not say how the transition from NumPy-backed to PyArrow-backed data types affects existing codebases without explicit enabling steps.
- eval-20261224-192134-78b119, pandas-arrow (20261224-201216-12d9b5): The sources do not say whether there are any automatic conversion mechanisms between NumPy and PyArrow backends in pandas 2.0.
- eval-20261224-192134-78b119, polars-lazy (20261224-201616-274439): The sources do not say how the lazy API differs from the eager API regarding specific function signatures or return types beyond the mention of LazyFrame vs DataFrame.
- eval-20261224-192134-78b119, polars-lazy (20261224-201616-274439): The sources do not say how the lazy API differs from the eager API regarding error handling mechanisms specifically triggered by lazy evaluation states.
- eval-20261224-192134-78b119, polars-lazy (20261224-201616-274439): The sources do not say how the lazy API differs from the eager API regarding serialization formats for the intermediate query plans themselves.
- eval-20261224-192134-78b119, polars-lazy (20261224-201616-274439): The sources do not say how the lazy API differs from the eager API regarding debugging tools available specifically for inspecting intermediate steps before collection.
- eval-20261224-192134-78b119, cap-theorem (20261224-202041-5d9d7f): The sources do not say what specific industries use the CAP theorem most frequently.
- eval-20261224-192134-78b119, cap-theorem (20261224-202041-5d9d7f): The sources do not say how the cost of implementing CAP-compliant systems compares to non-CAP systems.
- eval-20261224-192134-78b119, cap-theorem (20261224-202041-5d9d7f): The sources do not say which specific programming languages are best suited for building CAP-compliant systems.
- eval-20261224-192134-78b119, cap-theorem (20261224-202041-5d9d7f): The sources do not say whether the CAP theorem applies to blockchain technologies specifically.
- eval-20261224-192134-78b119, k8s-hpa (20261224-202433-6c5fc1): The sources do not say exactly how the Kubernetes Horizontal Pod Autoscaler decides how many replicas to run if the question implies including the decision-making logic for custom external metrics beyond the basic ratio calculation described.
- eval-20261224-192134-78b119, k8s-hpa (20261224-202433-6c5fc1): The sources do not say how the HPA handles scenarios where the calculated desired replicas would be less than the minReplicas configuration during a scale-down event.
- eval-20261224-192134-78b119, k8s-hpa (20261224-202433-6c5fc1): The sources do not say how the HPA accounts for the warm-up time of new pods when calculating whether to scale down further.
- eval-20261224-192134-78b119, terraform-state (20261224-202850-74ffd0): The sources do not say what Terraform state is beyond its role in being locked for operations that could write state.
- eval-20261224-192134-78b119, terraform-state (20261224-202850-74ffd0): The sources do not say why locking is needed specifically for local state files without mentioning remote backends.
- eval-20261224-192134-78b119, terraform-state (20261224-202850-74ffd0): The sources do not say how to configure state locking for non-AWS backends like Azure Blob or Consul beyond naming them.
- eval-20261224-192134-78b119, terraform-state (20261224-202850-74ffd0): The sources do not say what specific error messages appear when state locking fails versus times out.
- eval-20261224-192134-78b119, terraform-state (20261224-202850-74ffd0): The sources do not say exactly which Terraform versions introduced native S3 locking.
- eval-20261224-192134-78b119, k-fold-cv (20261224-203530-bac449): The sources do not say why k-fold cross-validation was invented historically.
- eval-20261224-192134-78b119, k-fold-cv (20261224-203530-bac449): The sources do not say what software packages were available before 2026.
- eval-20261224-192134-78b119, k-fold-cv (20261224-203530-bac449): The sources do not say how to implement k-fold cross-validation manually without libraries.
- eval-20261224-192134-78b119, k-fold-cv (20261224-203530-bac449): The sources do not say what happens if the number of samples is less than k.
- eval-20261224-192134-78b119, hyde (20261224-203915-9a5d17): The sources do not say how much faster HyDE is compared to traditional methods.
- eval-20261224-192134-78b119, hyde (20261224-203915-9a5d17): The sources do not say the specific computational cost of generating hypothetical documents versus direct embedding.
- eval-20261224-192134-78b119, hyde (20261224-203915-9a5d17): The sources do not explain the internal mechanics of how the language model constructs the hypothetical document text.
- eval-20261224-192134-78b119, cross-encoder-rerank (20261224-204119-5ebc75): The sources do not say exactly what a cross-encoder reranker adds to a retrieval pipeline beyond improving relevancy and scoring candidates.
- eval-20261224-192134-78b119, cross-encoder-rerank (20261224-204119-5ebc75): The sources do not say how much faster a cross-encoder is compared to a bi-encoder specifically for small document sets.
- eval-20261224-192134-78b119, cross-encoder-rerank (20261224-204119-5ebc75): The sources do not say whether a cross-encoder reranker can replace the initial retrieval stage entirely for small corpora.
- eval-20261224-192134-78b119, gptq-awq (20261224-204401-837773): The sources do not say if GPTQ or AWQ supports specific hardware architectures older than Ampere directly.
- eval-20261224-192134-78b119, gptq-awq (20261224-204401-837773): The sources do not say which method is better for mixed-precision training scenarios specifically.
- eval-20261224-192134-78b119, gptq-awq (20261224-204401-837773): The sources do not say how to combine GPTQ and AWQ into a single pipeline for optimal results.
- eval-20261225-033237-dab525, lora-vs-qlora (20261225-034457-9ca362): The sources do not say if QLoRA is faster or slower than LoRA during the fine-tuning process.
- eval-20261225-033237-dab525, lora-vs-qlora (20261225-034457-9ca362): The sources do not say what the performance degradation or accuracy delta is when using QLoRA compared to full 16-bit fine-tuning.
- eval-20261225-033237-dab525, aws-pillars (20261225-035112-2436a3): The sources do not say what the specific relationship is between the pillars and business goals.
- eval-20261225-033237-dab525, gguf-quants (20261225-040218-c27e6e): The sources do not say how the loss of quality is measured when moving between the three specific quantization types.
- eval-20261225-033237-dab525, bm25 (20261225-041521-b4c891): The sources do not say the specific numerical ranges for $k_1$ and $b$ that represent the theoretical maximum or minimum operational values.
- eval-20261225-033237-dab525, bm25 (20261225-041521-b4c891): The sources do not say the specific relationship between the final BM25 score and the probability of relevance.
- eval-20261225-033237-dab525, hnsw (20261225-042114-80617d): The sources do not say how to handle the removal or deletion of vectors from the HNSW index.
- eval-20261225-033237-dab525, rope (20261225-043857-f717fa): The sources do not say the exact computational overhead or performance gain percentages when RoPE is applied to a specific LLM architecture.
- eval-20261225-033237-dab525, moe-routing (20261225-050231-4755f2): The sources do not say how the model utilizes the routing decisions at inference time other than stating that the noise term is set to zero, making gating deterministic .
- eval-20261225-033237-dab525, pandas-arrow (20261225-053900-7da74a): The sources do not say if the PyArrow-backed data types are faster than NumPy-backed data types overall.
- eval-20261225-033237-dab525, pandas-arrow (20261225-053900-7da74a): The sources do not say how to enable PyArrow-backed data types by default across all functions outside of I/O or Series creation.
- eval-20261225-033237-dab525, pandas-arrow (20261225-053900-7da74a): The sources do not say what the exact nature of the API changes is outside of the introduction of the PyArrow backend.
- eval-20261225-033237-dab525, pandas-arrow (20261225-053900-7da74a): The sources do not say what the specific version of pandas is required to utilize the PyArrow-backed data types.
- eval-20261225-033237-dab525, polars-lazy (20261225-054632-c9e5e4): The sources do not say the specific memory or CPU savings achieved when using the lazy API.
- eval-20261225-033237-dab525, k8s-hpa (20261225-055636-f447b3): The sources do not say how the HPA responds to general scheduling pressure.
- eval-20261225-033237-dab525, shap (20261225-060620-87b917): The sources do not say how SHAP values are used for causal inference.
- eval-20261225-033237-dab525, k-fold-cv (20261225-061254-a55018): The sources do not say the specific mathematical criteria for choosing which model to use when parameters change across folds in k-fold cross-validation.
- eval-20261225-033237-dab525, gptq-awq (20261225-062612-1976c8): The sources do not say which method is universally superior across all tasks and model scales.

A referee pass means the referee accepted the report, not that every sentence is true.
