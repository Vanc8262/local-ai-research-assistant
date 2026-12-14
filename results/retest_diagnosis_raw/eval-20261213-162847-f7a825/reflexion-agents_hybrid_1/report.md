# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

The Reflexion framework allows an LLM agent to perform better on subsequent attempts without updating its underlying model weights by replacing traditional gradient-based learning with a verbal feedback and memory loop [1], [5].

Instead of modifying the network's parameters ($\theta$), the system keeps the LLM's weights completely frozen and treats the agent's policy as a combination of the fixed model parameters and a mutable memory buffer ($\theta = \{M_a, \text{mem}\}$) [2], [10]. The mechanism operates through a cyclical process across trials:

1. **Execution (Actor):** An actor model generates actions, code, or responses for a given task [5], [15].
2. **Assessment (Evaluator):** An evaluator assesses the attempt using environment signals, binary success/failure statuses, scalar rewards, or test outcomes [4], [7].
3. **Verbal Reflection (Self-Reflection):** If an attempt fails, the framework converts the sparse reward or failure signal into a semantic "gradient" [3], [25]. The model writes a short, natural-language critique analyzing what went wrong and prescribing what to do differently next time [4], [15].
4. **Memory Storage:** This reflective text is stored in an episodic memory buffer (typically bounded to the last few reflections to fit within the context window) [8], [15].
5. **Contextual Conditioning:** On the next trial, these stored reflections are prepended or provided as context in the agent's prompt [6], [8].

By reading and reasoning about its past mistakes in plain text, the agent dynamically updates its situational context rather than its internal mathematics, allowing it to improve its decision-making, coding, and reasoning across retries without expensive fine-tuning [1], [6], [10], [13].

## Sources

[1] Reflexion: Language Agents with Verbal Reinforcement Learning (Shinn et al., 2023) Agents critique their own failed attempts in natural language rather than updating weights, storing these self-reflections as an episodic memory of mistakes for future attempts. Showed real performance gains on coding and reasoning tasks purely through this verbal feedback loop, with no fine-tuning required — the core idea behind "retry with reflection" agent designs.  
    https://www.threads.com/@codingmermaid.ai/post/DbYv-kCkTs_/reflexion-language-agents-with-verbal-reinforcement-learning-shinn-et-al-agents
[2] Reflexion: Write Verbal Reflections into Memory — Do Not Mistake Retries for Weight Learning | Bloss0m  
    https://www.bloss0m.com/en/paper-reading/27-reflexion-verbal-reinforcement
[3] Reflexion: Verbal Reinforcement for Language Agents — Wiki — Ashita Orbis  
    https://ashitaorbis.com/understanding-ai/wiki/reflexion
[4] Reflexion: Language Agents with Verbal Reinforcement Learning — omnipedia.tech  
    https://omnipedia.tech/library/reflexion-language-agents-with-verbal-reinforcement-learning
[5] Reflexion (Verbal Reinforcement Learning) Meaning | Bitcoin Mining Glossary  
    https://d-central.tech/mining-glossary/reflexion-verbal-reinforcement-learning
[6] Reflexion: Language Agents with Verbal Reinforcement Learning · wikillm  
    https://wikillm.com/papers/2303.11366
[7] Reflexion | AI Wiki  
    https://aiwiki.ai/wiki/reflexion
[8] The Reflexion Pattern: Agents That Learn From Their Mistakes  
    https://blckalpaca.at/en/knowledge-base/ai-agents/agent-architectures-overview/reflexion-pattern-agents
[9] Reflexion: Language Agents with Verbal Reinforcement Learning — The Agent Atlas  
    https://agent-atlas.blackarcindustrial.com/papers/reflexion-language-agents-with-verbal-reinforcement-learning
[10] Reflexion: Language Agents with Verbal Reinforcement Learning · السَّمْت Azimuth  
    https://azimuth.plus/en/paper/reflexion
[11] agent-readings · Reflexion: Language Agents with Verbal Reinforcement Learning  
    https://onehr.github.io/agent-readings/reviews/reflexion-shinn-2023
[12] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
[13] Reflexion: Train an LLM Agent Without Touching Its Weights  
    https://www.youtube.com/watch?v=oRN64_0ynRs
[14] Medium  
    https://medium.com/@himanishprakash23/reflexion-revolutionizing-language-agents-with-verbal-feedback-f23192a13138
[15] A review of Reflexion: Language agents with verbal reinforcement learning  
    https://www.chriswirz.com/reviews/reflexion-language-agents-with-verbal-reinforcement-learning/index.html
[16] Reflexion: Language Agents with Verbal Reinforcement Learning — Colendi AI Research  
    https://colendiai.com/intelligence-papers/reflexion-language-agents-with-verbal-reinforcement-learning
[17] Reflexion: Verbal RL for LLM Agents - U深搜  
    https://unifuncs.com/s/n7XJPVFu
[18] Reflexion - Reflective Agent - Wiki | clawbot  
    https://clawbot.ai/wiki/apis/reflexion-reflective-agent.html
[19] Reflexion: Language Agents with Verbal Reinforcement Learning - Princeton University  
    https://collaborate.princeton.edu/en/publications/reflexion-language-agents-with-verbal-reinforcement-learning-2
[20] NeurIPS Poster Reflexion: language agents with verbal reinforcement learning  
    https://neurips.cc/virtual/2023/poster/70114
[21] Reflexion: language agents with verbal reinforcement learning | OpenReview  
    https://openreview.net/forum?id=vAElhFcKW6
[22] Reflexion: Language Agents with Verbal Reinforcement Learning | MachinoAI Research  
    https://www.machinoai.in/research/reflexion-language-agents-verbal-reinforcement-learning
[23] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
[24] Self-Reflection and Reflexion — LLM Concepts — Brain Drip  
    https://www.braindrip.blog/courses/llm-concepts/08-practical-applications/self-reflection
[25] Reflection (LLMs): Learning from Verbal Feedback Across Episodes  
    https://www.sandgarden.com/learn/reflection-llms
[26] Reflexion Prompting: Guide, Template & Examples  
    https://www.promptedit.app/prompt-framework/reflexion
[27] Reflexion / Self-Critique: Build Reliable LLM Agents | 123ofAI  
    https://123ofai.com/articles/blocks/reflexion
[29] What is Reflexion in AI agents?  
    https://www.promptlayer.com/glossary/reflexion
