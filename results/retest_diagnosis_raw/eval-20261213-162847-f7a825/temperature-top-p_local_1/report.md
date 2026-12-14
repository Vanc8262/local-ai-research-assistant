# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

LLMs generate longform text by successively sampling the next token based on the probability distribution of the token vocabulary at each decoding step [3]. LLMs generate text by sampling the next token from a probability distribution over the vocabulary at each decoding step [1], [2]. The LLM determines which word should come next by using a statistical distribution of potential words whose probabilities are derived from contextual prevalence in the training data [6].

The way an LLM selects tokens is influenced by the temperature setting to generate randomness [4], [5]. A higher sampling temperature can cause a model to choose less likely words, which are still in the realm of possibility, for the task of completion [6]. Top-p and top-k are methods used for sampling from a probability distribution [6]. Top-p is distinct because it looks at which tokens are required to make up a top percentage, such as 90% [6].

Popular sampling methods, like top-p (nucleus sampling), often struggle to balance quality and diversity [1], [2]. Using higher temperatures can lead to repetitive or incoherent outputs [1], [2]. The qualitative behaviors of LLMs have been found to be consistent across manipulations of temperature and top-p, indicating that the behaviors are robust to these two decoding parameters [7].

## Sources

[1] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    http://arxiv.org/abs/2407.01082v8
[2] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    https://proceedings.iclr.cc/paper_files/paper/2025/hash/afa5f124e36bed5cc2125067005d43f5-Abstract-Conference.html
[3] Min P Sampling: Balancing Creativity and Coherence at High Temperature  
    https://huggingface.co/papers/2407.01082
[4] What reason could exist that a LLM outputs different text even at zero temperature?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48168/what-reason-could-exist-that-a-llm-outputs-different-text-even-at-zero-tempera
[5] What reason could exist that a LLM outputs different text even at zero temperature?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48168/what-reason-could-exist-that-a-llm-outputs-different-text-even-at-zero-tempera
[6] Why would LLM generative AI produce certain words with higher frequency than normal?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48692/why-would-llm-generative-ai-produce-certain-words-with-higher-frequency-than-n
[7] Rigidity in LLM Bandits with Implications for Human-AI Dyads  
    http://arxiv.org/abs/2603.07717v1
[8] Why is the softmax used to represent a probability distribution?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/189331/why-is-the-softmax-used-to-represent-a-probability-distribution
