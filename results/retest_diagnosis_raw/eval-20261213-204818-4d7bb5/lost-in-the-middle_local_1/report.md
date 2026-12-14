# What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?

The "Lost in the Middle" study finds that LLMs make the best use of relevant information located at the beginning and end of a long input context [1]. According to [1], the U-shaped performance curve where LLMs retrieve well from the beginning and end of a context but fail in the middle is widely attributed to learned Softmax artifacts or the distance-decay of positional encodings like RoPE. Source [1] makes a single, precise claim that the U-shape is already present at initialization, before any training or positional encoding takes effect. It is an inherent geometric property of the causal decoder with residual connections [1]. Between these extremes lies a factorial dead zone of order $\mathcal{O}(1/(H{-}1)!)$, where $H$ is the network depth, making middle-context retrieval and training structurally hostile [1]. Comparing initialized and pretrained networks, source [1] shows that standard training does not overcome the topological valley, confirming that the U-shape persists as an architectural baseline under standard pretraining objectives. According to [2], the recency effect directly aligns with short-term memory demand in the training data, while the primacy effect is induced by the uniform long-term memory demand and is additionally influenced by the model's autoregressive properties and the formation of attention sinks. This U-shaped performance curve emerges when LLMs are trained from scratch on two simple human memory paradigms simulating long-term and short-term memory demands [2]. Source [4] establishes a connection between lost-in-the-middle to LLMs' intrinsic attention bias, noting that LLMs exhibit a U-shaped attention bias where the tokens at the beginning and at the end of its input receive higher attention, regardless of their relevance. In contrast, source [11] investigates whether the "Lost in the Middle" phenomenon exists for attribution and does not find this, indicating that evidence quality can predict response quality on datasets with simple responses, but not so for complex responses.

## Sources

[1] Lost in the Middle at Birth: An Exact Theory of Transformer Position Bias  
    http://arxiv.org/abs/2603.10123v1
[2] Lost in the Middle: An Emergent Property from Information Retrieval Demands in LLMs  
    http://arxiv.org/abs/2510.10276v1
[3] Never Lost in the Middle: Improving Large Language Models via Attention Strengthening Question Answering  
    https://huggingface.co/papers/2311.09198
[4] Found in the Middle: Calibrating Positional Attention Bias Improves Long Context Utilization  
    http://arxiv.org/abs/2406.16008v2
[5] Pause-Tuning for Long-Context Comprehension: A Lightweight Approach to LLM Attention Recalibration  
    https://huggingface.co/papers/2502.20405
[6] What Works for 'Lost-in-the-Middle' in LLMs? A Study on GM-Extract and Mitigations  
    http://arxiv.org/abs/2511.13900
[7] Markov-Enhanced Clustering for Long Document Summarization: Tackling the 'Lost in the Middle' Challenge with Large Language Models  
    http://arxiv.org/abs/2506.18036v1
[8] Lost-in-the-Middle in Long-Text Generation: Synthetic Dataset, Evaluation Framework, and Mitigation  
    http://arxiv.org/abs/2503.06868v2
[9] Query-Guided RoPE Modulation for Lost-in-the-Middle Mitigation in Long-Context LLMs  
    http://arxiv.org/abs/2611.09554v1
[10] ∞Bench: Extending Long Context Evaluation Beyond 100K Tokens  
    https://doi.org/10.18653/v1/2024.acl-long.814
[11] Attribute or Abstain: Large Language Models as Long Document Assistants  
    https://huggingface.co/papers/2407.07799
