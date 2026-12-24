# How does speculative decoding speed up LLM text generation?

Speculative decoding accelerates autoregressive LLM generation by having a small, fast draft mechanism propose several candidate tokens ahead of time, and then the full target model verifies all of them in a single parallel forward pass [1]. This process reclaims memory bandwidth that one-token-at-a-time decoding wastes because standard decoding requires the GPU to read all model weights for every single token, leaving compute units mostly idle [1][7]. Instead of running the large model to produce one token per forward pass, a fast draft model predicts the next several tokens and hands them to the large target model to score in parallel [14]. Verification is much cheaper than generation because checking if a token belongs in a sequence requires only the output layer computation, whereas generating that token requires the full forward pass [2]. A modern LLM might spend 80 percent of its compute on the forward pass and 20 percent on output layer calculations, meaning verification can happen 4 to 5 times cheaper than generation [2]. By employing a fast, lightweight draft mechanism to propose sequences of candidate tokens and verifying them concurrently in a single forward pass of the larger target model, speculative decoding achieves 2x to 4x latency reductions [22]. The intuition behind the core idea is to "draft first, verify after," where a much smaller and faster draft model proposes a handful of future tokens in one shot [4]. Normally the target model computes one token per step, but during verification it processes the entire candidate sequence as known input in one forward pass, collapsing multiple serial weight loads into a single parallel load [4]. The draft model plays the recall role by quickly proposing candidate tokens, while the target model plays the reranking role by making the authoritative call [4]. The technique relies on a draft-target model pair where the draft model is a smaller, faster model that proposes a sequence of future tokens [5]. Instead of generating tokens one-by-one, the target model performs a single forward pass on the draft's proposed sequence and uses the Jacobian to check each token in parallel [5]. The draft model's rapid proposals hide the latency of the target model's larger forward pass, amortizing the cost of the target model's single pass over multiple tokens [5]. In practice, speculative decoding can achieve 2x-3x latency reduction for models like Llama 2 and GPT-3, with the exact gain depending on the draft model's quality and the task's predictability [5]. The critical insight is that verifying D tokens in parallel costs nearly the same wall-clock time as generating one because the memory bandwidth cost dominates and the weights are loaded just once [6]. The algorithm has three phases: first, a small draft model autoregressively generates D candidate tokens; second, the large target model processes the entire draft sequence in a single forward pass; and third, a verification step walks through the draft tokens from left to right, accepting each token whose probability under the target model passes a modified rejection sampling criterion [6]. Output stays statistically identical to normal decoding, but fewer expensive passes are needed because the acceptance rule preserves the target model's output distribution [7][17]. When the draft model's guesses align with what the target model would have produced, we get multiple tokens for the cost of one large-model forward pass [13]. The result is 2 to 4 times faster inference with mathematically identical output quality and no retraining or parameter changes [1][2]. Because verifying several tokens costs roughly the same as generating one, each expensive pass of the large model can produce several tokens instead of one whenever the draft guesses well [10]. The most important takeaway is that speculative decoding is an optimization of the process of text generation, not the result, ensuring the output quality is perfectly preserved [21]. Even if every guess is wrong, the round still produces one correct token from the full model, which means the worst case is mild [18]. Acceptance depends on how predictable the text is, as boilerplate, structured output, and text that repeats the input are easy to guess [18]. When the target model verifies multiple draft tokens at once, it makes better use of GPU resources and reduces inter-token latency [27]. Speculative decoding specifically targets the sequential Decode bottleneck to reduce the number of sequential Target Model Decode steps required to produce the same output sequence [15]. These technologies solve different problems and can often be used together with KV Cache, Paged Attention, Continuous Batching, and Quantization [15]. Adaptive speculative decoding can modify aspects of the speculation process, such as relaxing the acceptance criterion to let more "close enough" tokens through, which accelerates generation but allows the output to drift from the exact distribution [27]. In vLLM, speculative decoding is integrated with continuous batching architecture where different requests are processed together in a single batch, enabling higher throughput [29]. Some methods add additional layers or heads to the large model itself to predict multiple tokens in a single forward pass, reducing the need for a separate draft model [29].

## Sources

[1] Speculative Decoding: How It Works & vLLM Guide | Inference.net  
    https://inference.net/content/speculative-decoding
[2] How Speculative Decoding Makes AI 4× Faster  
    https://www.mayhemcode.com/2025/11/how-speculative-decoding-makes-ai-4.html
[3] Speculative Decoding: Math, Speedup & Distribution Proof | LLMs Blog  
    https://www.llms.blog/posts/speculative-decoding-mathematical-foundations-distribution-preservation-proofs-tree-structured-verification-and-memory-bandwidth-amortization
[4] Speculative Decoding: How Large Language Model Inference Gets Faster  
    https://intl.cloud.baidu.com/en/article/10394785
[5] Speculative Decoding: LLM Inference Speedup Technique | Inference Systems  
    https://inferensys.com/glossary/large-language-model-operations/inference-optimization/speculative-decoding
[6] Speculative Decoding: How a Small Draft Model Makes Large LLMs 2 to 3x Faster · PromptingIndex  
    https://promptingindex.com/blog/speculative-decoding-draft-verify-llm-inference
[7] Speculative Decoding: Accelerating LLM Inference Using Draft Models  
    https://www.cloudraft.io/what-is/speculative-decoding
[8] Speculative Decoding: Accelerating LLM Inference Using Draft Models  
    https://www.cloudraft.io/what-is/speculative-decoding
[9] What Is Speculative Decoding? | TrueFoundry  
    https://www.truefoundry.com/glossary/speculative-decoding
[10] Speculative decoding: faster LLM generation, same output  
    https://artifipedia.com/blog/what-is-speculative-decoding
[11] Speculative Decoding: A Guide With Implementation Examples  
    https://www.datacamp.com/tutorial/speculative-decoding
[12] Speculative Decoding for Faster LLM Token Generation - ML Journey  
    https://mljourney.com/speculative-decoding-for-faster-llm-token-generation
[13] Speculative Decoding - Interactive  
    https://mbrenndoerfer.com/writing/speculative-decoding-accelerating-llm-inference
[14] Speculative Decoding: How It Works & vLLM Guide | Inference.net  
    https://inference.net/content/speculative-decoding
[15] What Is Speculative Decoding? How LLMs Accelerate Text Generation｜Gate.AI  
    https://gate.ai/blog/what-is-speculative-decoding-how-llms-accelerate-text-generation
[16] What is speculative decoding, and how does it accelerate…  
    https://www.machinoai.in/concepts/large-language-models/what-is-speculative-decoding-and-how-does-it-accelerate-llm-inference
[17] Speculative Decoding: Faster LLM Inference | Levelop  
    https://levelop.dev/blog/speculative-decoding-speed-up-llm-inference
[18] What is speculative decoding? Faster LLM token generation | Decagon  
    https://decagon.ai/glossary/what-is-speculative-decoding
[19] An Introduction to Speculative Decoding for Reducing Latency in AI Inference | NVIDIA Technical Blog  
    https://developer.nvidia.com/blog/an-introduction-to-speculative-decoding-for-reducing-latency-in-ai-inference
[20] Speculative Decoding: 20-50% Faster LLM Inference - Rost Glukhov | AI Systems & Infrastructure  
    https://www.glukhov.org/pl/llm-performance/optimization/speculative-decoding
[21] Medium  
    https://medium.com/@mkyush/the-magic-of-thinking-ahead-how-speculative-decoding-makes-ai-faster-7cca5e1e3c45
[22] Make Every Draft Count: Hidden State based Speculative Decoding  
    https://arxiv.org/html/2602.21224v1
[23] Looking back at speculative decoding  
    https://www.research.google/blog/looking-back-at-speculative-decoding
[24] Faster, cheaper, just as smart: Improving the economics of LLM inference with speculative decoding  
    https://www.redhat.com/en/blog/solving-economics-llm-inference-speculative-decoding
[25] Speculative Decoding: how LLMs Generate Text 2 3x Faster  
    https://www.youtube.com/watch?v=-rAMooWHQgo&vl=en
[26] Faster LLMs: Accelerate Inference with Speculative Decoding  
    https://www.youtube.com/watch?v=VkWlLSTdHs8
[27] Speculative decoding | LLM Inference Handbook  
    https://handbook.modular.com/inference-optimization/speculative-decoding
[28] How Speculative Decoding Boosts vLLM Performance by up to 2.8x | vLLM Blog  
    https://vllm.ai/blog/2024-10-17-spec-decode
[29] How Speculative Decoding Boosts vLLM Performance by up to 2.8x | vLLM Blog  
    https://vllm.ai/blog/2024-10-17-spec-decode#38;utm_medium=email
