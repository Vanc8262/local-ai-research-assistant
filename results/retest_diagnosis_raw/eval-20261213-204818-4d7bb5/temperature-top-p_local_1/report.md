# How do temperature and top-p (nucleus) sampling change which tokens an LLM picks when it generates text?

Large Language Models generate text by sampling the next token from a probability distribution over the vocabulary at each decoding step [1]. Popular sampling methods like top-p (nucleus sampling) often struggle to balance quality and diversity, especially at higher temperatures which lead to incoherent or repetitive outputs [1]. High temperatures encourage diverse but noisy outputs, while low temperatures produce focused outputs but may cause premature convergence [4]. Top-p sampling looks at which tokens are required to make up a top percentage, such as the top 90%, to determine the sampling pool [7]. Min-p sampling adjusts the sampling threshold based on the model's confidence by using the top token's probability as a scaling factor [1]. This method improves both the quality and diversity of generated text across different model families and sizes, especially at higher temperatures [1]. Min-p establishes a minimum base percentage threshold for tokens, which scales according to the probability of the top candidate token [3]. Moving beyond descriptive metrics, computational modelling reveals that low learning rates and very high inverse temperatures explain both noise-to-bias amplification and rigid exploitation in LLMs [8]. Temperature is a crucial hyperparameter controlling the trade-off between exploration and exploitation during text generation [5]. Static or heuristic temperature schedules fail to adapt to the dynamic demands of reinforcement learning throughout training, often limiting policy improvement [4]. Large language models use a statistical distribution of potential words with their respective probabilities derived from contextual prevalence in training data to determine which word should come next [7]. Even with the temperature set to 0, the chat can differ because exact numerical results might differ slightly in practice between runs due to processing in parallel along with numerous third-party libraries [6]. These minuscule differences can lead to different predicted tokens, especially when probabilities for some tokens are extremely close to cause tie-breaking [6]. There are situations where even if you supply the same user prompt, the system may prepend or append hidden system context tokens, session metadata, or subtle adjustments based on session interaction history, all of which might slightly alter the internal state of the LLM [6].

## Sources

[1] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    http://arxiv.org/abs/2407.01082v8
[2] Turning Up the Heat: Min-p Sampling for Creative and Coherent LLM Outputs  
    https://proceedings.iclr.cc/paper_files/paper/2025/hash/afa5f124e36bed5cc2125067005d43f5-Abstract-Conference.html
[3] Min P Sampling: Balancing Creativity and Coherence at High Temperature  
    https://huggingface.co/papers/2407.01082
[4] Temperature as a Meta-Policy: Adaptive Temperature in LLM Reinforcement Learning  
    http://arxiv.org/abs/2602.11779v1
[5] Temperature as a Meta-Policy: Adaptive Temperature in LLM Reinforcement Learning  
    https://proceedings.iclr.cc/paper_files/paper/2026/hash/fac53ffd015140927453fa7b00ceb329-Abstract-Conference.html
[6] What reason could exist that a LLM outputs different text even at zero temperature?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48168/what-reason-could-exist-that-a-llm-outputs-different-text-even-at-zero-tempera
[7] Why would LLM generative AI produce certain words with higher frequency than normal?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48692/why-would-llm-generative-ai-produce-certain-words-with-higher-frequency-than-n
[8] Rigidity in LLM Bandits with Implications for Human-AI Dyads  
    http://arxiv.org/abs/2603.07717v1
