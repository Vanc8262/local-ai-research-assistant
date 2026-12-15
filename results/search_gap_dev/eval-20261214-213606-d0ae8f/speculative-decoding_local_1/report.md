# How does speculative decoding speed up LLM text generation?

Speculative decoding accelerates large language model text generation by allowing the system to predict several tokens at once rather than generating them one by one [2]. A small fast draft model first predicts several likely next tokens, which are then verified in parallel with a single pass through the larger target model [2]. Correct guesses are kept and the first wrong one is fixed, so the final output matches what the large model would have produced on its own [2]. This technique moves from sequential token generation to predicting multiple tokens per iteration, thereby reducing the total number of decoding iterations required [7]. By having the draft model propose multiple tokens that a larger target model verifies in parallel, speculative decoding reduces decoding iterations while preserving output accuracy [7]. Standard autoregressive generation processes tokens sequentially, requiring a full forward pass for each single token, whereas speculative decoding avoids this bottleneck by proposing continuations using either a separate draft model or internal heads like Multi-Token Prediction (MTP) [1].

The mechanism involves a draft-verify workflow where the verification step preserves the target model's sampling distribution, ensuring that temperature and top-p settings behave exactly as they would without speculation [2]. Typical reported speedups range from 2x to 3x for latency-sensitive, low-concurrency generation, with some implementations achieving 20-50% speedups with zero quality loss [1][2]. Newer methods such as QuantSpec maintain high acceptance rates above 90% and reliably provide consistent end-to-end speedups up to approximately 2.5 times [5][6]. In specific benchmarks, CXL-SpecKV achieves up to 3.2 times higher throughput compared to GPU-only baselines when utilizing disaggregated KV-cache architectures [10].

The effectiveness of speculative decoding depends heavily on the acceptance rate, which is the ratio of accepted draft tokens to the total number of tokens generated [2]. If the acceptance rate drops below 40%, the overhead becomes significant enough that speculative decoding should be disabled for that request [1]. The draft model forward pass time should ideally remain below 20% of the target model time to ensure the speedup is beneficial [1]. Verification time typically accounts for 42-95% of the cycle time, indicating that the bulk of the computational effort still lies in verifying the draft predictions [1]. While speculative decoding significantly improves time-to-first-token for interactive applications, it offers minimal cost benefit for batch processing where GPUs are already saturated [1]. Advanced implementations utilize techniques like hierarchical quantized KV caches to accelerate self-speculative decoding and reduce memory requirements [5]. Other strategies include leveraging Compute Express Link interconnects and FPGA accelerators to offload KV-caches to remote memory, which can reduce memory bandwidth requirements by up to 4 times [10]. Model design choices such as embedding MTP heads directly into the target model allow for speculative decoding without managing a separate draft model [1].

## Sources

[1] Speculative Decoding: 20-50% Faster LLM Inference  
    https://www.glukhov.org/llm-performance/optimization/speculative-decoding/
[2] Speculative Decoding: Faster LLM Inference | Levelop  
    https://levelop.dev/blog/speculative-decoding-speed-up-llm-inference
[3] Boosting LLM Inference Speed Using Speculative Decoding  
    https://towardsdatascience.com/boosting-llm-inference-speed-using-speculative-decoding-0cb0bf36d001/
[4] Inference Acceleration for AI Agent Loops: Speculative Decoding, KV ...  
    https://zylos.ai/research/2026-04-03-inference-acceleration-ai-agent-loops/
[5] [2502.10424] QuantSpec: Self-Speculative Decoding with Hierarchical ...  
    https://arxiv.org/abs/2502.10424
[6] QuantSpec: Self-Speculative Decoding with Hierarchical Quantized KV Cache  
    https://proceedings.mlr.press/v267/tiwari25b.html
[7] Co-Designing AI Models Using Speculative Decoding for Faster LLM ...  
    https://developer.nvidia.com/blog/co-designing-ai-models-using-speculative-decoding-for-faster-llm-inference/
[8] Co-Designing AI Models Using Speculative Decoding for Faster LLM ...  
    https://developer.nvidia.com/blog/co-designing-ai-models-using-speculative-decoding-for-faster-llm-inference/
[9] Speculative Decoding — TensorRT LLM  
    https://nvidia.github.io/TensorRT-LLM/examples/llm_speculative_decoding.html
[10] CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter LLM Serving  
    https://doi.org/10.1145/3748173.3779188
[11] CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter ...  
    https://arxiv.org/pdf/2512.11920
[12] CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter ...  
    https://arxiv.org/abs/2512.11920
[13] CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter ...  
    https://dl.acm.org/doi/10.1145/3748173.3779188
[14] CXL-SpecKV: A Disaggregated FPGA Speculative KV-Cache for Datacenter ...  
    https://arxiv.org/pdf/2512.11920
[15] Why does LLM inference cost scale in both input tokens and output tokens?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/41352/why-does-llm-inference-cost-scale-in-both-input-tokens-and-output-tokens
[16] LLM-as-a-Judge  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LLM-as-a-Judge
[17] Vicuna LLM  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Vicuna_LLM
[18] Vicuna LLM  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Vicuna_LLM
[19] Speculative Decoding: 20-50% Faster LLM Inference  
    https://www.glukhov.org/llm-performance/optimization/speculative-decoding/
