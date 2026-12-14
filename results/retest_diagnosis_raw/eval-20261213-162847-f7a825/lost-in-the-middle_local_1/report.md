# What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?

The "lost-in-the-middle" phenomenon is described as a U-shaped performance curve where Large Language Models (LLMs) retrieve information well from the beginning and end of a context but fail in the middle [1], [2]. This U-shaped phenomenon is widely attributed to the distance-decay of positional encodings like RoPE or learned Softmax artifacts [1].

Key findings regarding where LLMs perform best include the following:
*   The primacy effect is induced by the uniform long-term memory demand [2].
*   **End of Context:** The recency effect is aligned with the short-term memory demand in the training data [2].

Furthermore, standard training objectives do not overcome this topological valley, confirming that the U-shape persists as an architectural baseline [1].

However, one evaluation study, which introduced the GM-Extract benchmark dataset, reported that a distinct U-shaped curve was not consistently observed in its analysis [4].

## Sources

[1] Lost in the Middle at Birth: An Exact Theory of Transformer Position Bias  
    http://arxiv.org/abs/2603.10123v1
[2] Lost in the Middle: An Emergent Property from Information Retrieval Demands in LLMs  
    http://arxiv.org/abs/2510.10276v1
[3] Never Lost in the Middle: Improving Large Language Models via Attention Strengthening Question Answering  
    https://huggingface.co/papers/2311.09198
[4] What Works for 'Lost-in-the-Middle' in LLMs? A Study on GM-Extract and Mitigations  
    http://arxiv.org/abs/2511.13900
[5] Pause-Tuning for Long-Context Comprehension: A Lightweight Approach to LLM Attention Recalibration  
    https://huggingface.co/papers/2502.20405
[6] LLMs Get Lost In Multi-Turn Conversation  
    https://proceedings.iclr.cc/paper_files/paper/2026/hash/59f6421e64707225fdf5b28840679a07-Abstract-Conference.html
[7] Attribute or Abstain: Large Language Models as Long Document Assistants  
    https://huggingface.co/papers/2407.07799
[8] Condensing Law of Security Information  
    http://arxiv.org/abs/2611.17918v1
