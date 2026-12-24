# How do the GPTQ and AWQ quantization methods for LLM weights differ?

Existing post-training weight-only quantization to 4 bits is widely used to reduce memory and compute costs of large language model inference [1]. Existing PTQ methods, such as AWQ and GPTQ, improve how weights are mapped onto a fixed 4-bit grid through scaling, clipping, or error compensation [1]. AWQ uses the insight that weights are not equally important and chooses how to quantize based on activation magnitude rather than weight magnitude [2]. Specifically, AWQ leaves salient parameters almost untouched by searching for optimal per-channel scaling that protects these salient weights by observing the activation, not weights [3]. AWQ does not rely on any backpropagation or reconstruction, so it can preserve LLMs' generalization ability without overfitting to the calibration set [3]. GPTQ emerged as one of the standard methods for one-shot post-training quantization at LLM scale [5]. When executed back-to-front for a linear layer, GPTQ is mathematically identical to Babai's nearest plane algorithm for the classical closest vector problem on a lattice defined by the Hessian matrix of the layer's inputs [5]. This equivalence provides GPTQ with an intuitive geometric interpretation for its error propagation step and inherits the error upper bound of Babai's algorithm under the no-clipping condition [5]. In evaluations across open-weight models, the residual quantization damage is budget-limited, and global granularity via finer quantization granularity beats locally repairing the most recoverable layers for all group-128-compatible models [7]. At 4 bits, RTN, AWQ, and GPTQ match or exceed specialized VLA-specific PTQ methods like ActQuant and QuantVLA [14]. AWQ tends to outperform GPTQ in weight-only quantization according to comprehensive evaluations of instruction-tuned models [10]. However, smaller models can suffer severe accuracy drops at 4-bit quantization, while 70B-scale models maintain stable performance [10].

## Sources

[1] AAAC: Activation-Aware Adaptive Codebooks for 4-bit LLM Weight Quantization  
    http://arxiv.org/abs/2605.08692v2
[2] Efficient LLM Deployment with AWQ Quantization — Picovoice  
    http://picovoice.ai/blog/efficient-llm-deployment-with-awq/
[3] AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration  
    https://huggingface.co/papers/2306.00978
[4] Not All Frames Are Equal:Difference-Aware Quantization for Ultra-Low-Bit ASR  
    http://arxiv.org/abs/2610.22395v1
[5] The Geometry of LLM Quantization: GPTQ as Babai's Nearest Plane Algorithm  
    https://huggingface.co/papers/2507.18553
[6] When Lower Reconstruction Loss Hurts: Distributionally Robust Refinement for Low-Bit LLM Quantization  
    https://huggingface.co/papers/2610.11226
[7] The Structure of Quantization Damage in LLMs: Why the Next Bit Should Be Spent Globally  
    https://huggingface.co/papers/2609.01587
[8] Quantization Meets Reasoning: Exploring and Mitigating Degradation of Low-Bit LLMs in Mathematical Reasoning  
    https://huggingface.co/papers/2505.11574
[9] GSQ: Highly-Accurate Low-Precision Scalar Quantization for LLMs via Gumbel-Softmax Sampling  
    http://arxiv.org/abs/2604.18556v3
[10] Exploring the Trade-Offs: Quantization Methods, Task Difficulty, and Model Size in Large Language Models From Edge to Giant  
    http://arxiv.org/abs/2409.11055v6
[11] BPDQ: Bit-Plane Decomposition Quantization on a Variable Grid for Large Language Models  
    https://huggingface.co/papers/2602.04163
[12] FASQ: Flexible Accelerated Subspace Quantization for Calibration-Free LLM Compression  
    http://arxiv.org/abs/2605.04084v1
[13] FIGFLEX: A Mixed-Precision FP-INT GEMM Accelerator Co-Designed with Low-Bit LLM Quantization  
    http://arxiv.org/abs/2610.30480v1
[14] LoopQ: Fair, Closed-Loop Evaluation of Quantized Vision-Language-Action Models  
    http://arxiv.org/abs/2611.05093v1
[15] Quality Is Not a Safety Proxy Under Quantization  
    https://huggingface.co/papers/2606.10154
[16] Are there any studies on the actual loss of quality in a quantized GPT model? (eg GPTQ)  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/122347/are-there-any-studies-on-the-actual-loss-of-quality-in-a-quantized-gpt-model-e
