# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

The Reflexion framework allows an LLM agent to improve on subsequent attempts without modifying its model weights by utilizing a process known as **verbal reinforcement learning** [1], [4]. Instead of relying on traditional gradient descent and parameter updates, which are computationally expensive and slow for large-scale models, Reflexion operates entirely through in-context linguistic feedback and runtime memory updates [4], [13], [17].

The mechanism functions through an iterative loop involving three primary components: an **Actor** (the LLM generating the actions or solutions), an **Evaluator** (which scores the trial using environment signals or test outcomes), and a **Self-Reflection model** (which analyzes the trajectory and feedback upon failure) [7], [16], [20].

Specifically, the process unfolds through the following steps:
1. **Execution and Evaluation:** The Actor attempts a task and generates a trajectory, which is then scored by the Evaluator (yielding binary success/failure or sparse scalar rewards) [12], [17].
2. **Verbal Self-Critique:** When an attempt fails, a self-reflection component translates the environmental feedback and trajectory into a short, natural-language critique or summary detailing what went wrong and what actions should be taken differently next time [4], [6], [16].
3. **Episodic Memory Storage:** This critique is stored in a lightweight episodic memory buffer (typically bounded to retain the last one to three reflections to fit within the context window) [2], [16].
4. **Contextual Prompting for Retries:** On the next attempt, this stored reflection text is prepended or injected directly into the Actor's context or prompt [2], [4], [13].

By redefining the agent's effective policy as a combination of the frozen base model and the accumulated textual memory ($\theta = \{M_a, \text{mem}$}), the "policy update" is rendered purely linguistic [2], [29]. The model weights remain entirely unchanged ($\Delta \theta = 0$), and the agent improves simply by conditioning its next-token predictions on its own past lessons [11], [17].

## Sources

[1] ReAct vs Reflexion: Two Agent Loops, and When Each One Earns Its Cost  
    https://www.dreaming.press/posts/react-vs-reflexion-agent-reasoning-loops.html
[2] The Reflexion Pattern: Agents That Learn From Their Mistakes  
    https://blckalpaca.at/en/knowledge-base/ai-agents/agent-architectures-overview/reflexion-pattern-agenten
[3] agent-readings · Reflexion: Language Agents with Verbal Reinforcement Learning  
    https://onehr.github.io/agent-readings/reviews/reflexion-shinn-2023
[4] datasets/public_ai_memory/papers/03_reflexion.md · quantellence/public_ai_memory_slice at main  
    https://huggingface.co/datasets/quantellence/public_ai_memory_slice/blob/main/datasets/public_ai_memory/papers/03_reflexion.md
[5] https://raw.githubusercontent.com/rohitg00/ai-engineering-from-scratch/main/phases/14-agent-engineering/03-reflexion-verbal-rl/docs/en.md  
    https://raw.githubusercontent.com/rohitg00/ai-engineering-from-scratch/main/phases/14-agent-engineering/03-reflexion-verbal-rl/docs/en.md
[6] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
[7] The Reflexion Pattern: Agents That Learn From Their Mistakes  
    https://blckalpaca.at/en/knowledge-base/ai-agents/agent-architectures-overview/reflexion-pattern-agents
[8] What is Reflexion in AI agents?  
    https://www.promptlayer.com/glossary/reflexion
[9] Reflexion: Verbal Reinforcement Learning — Veanors  
    https://www.engineermaxxing.com/veanors/papers/reflexion.html
[10] agent-research-book/docs/14-reflexion.md at main · kannguyen1/agent-research-book · GitHub  
    https://github.com/ndqkhanh/agent-research-book/blob/main/docs/14-reflexion.md
[11] Reflexion: Verbal Self-Critique After Failure for LLM Agents | Subodh Jena  
    https://www.subodhjena.com/blog/reflexion-verbal-self-critique
[12] Reflexion — Grokipedia  
    https://grokipedia.com/page/Reflexion
[13] Reflexion: Language Agents with Verbal Reinforcement Learning — The Agent Atlas  
    https://agent-atlas.blackarcindustrial.com/papers/reflexion-language-agents-with-verbal-reinforcement-learning
[14] Self-Reflection and Reflexion — LLM Concepts — Brain Drip  
    https://www.braindrip.blog/courses/llm-concepts/08-practical-applications/self-reflection
[15] Reflexion (Verbal Reinforcement Learning) Meaning | Bitcoin Mining Glossary  
    https://d-central.tech/mining-glossary/reflexion-verbal-reinforcement-learning
[16] A review of Reflexion: Language agents with verbal reinforcement learning  
    https://www.chriswirz.com/reviews/reflexion-language-agents-with-verbal-reinforcement-learning/index.html
[17] Reflexion: Train an LLM Agent Without Touching Its Weights  
    https://www.youtube.com/watch?v=oRN64_0ynRs
[18] Reflexion | AI Wiki  
    https://aiwiki.ai/wiki/reflexion
[19] Self-Reflection and Reflexion — LLM Concepts — Brain Drip  
    https://www.braindrip.blog/courses/llm-concepts/08-practical-applications/self-reflection
[20] Reflexion Prompting: Guide, Template & Examples  
    https://www.promptedit.app/prompt-framework/reflexion
[21] Reflexion / Self-Critique: Build Reliable LLM Agents | 123ofAI  
    https://123ofai.com/articles/blocks/reflexion
[22] Reflexion - Reflective Agent - Wiki | clawbot  
    https://clawbot.ai/wiki/apis/reflexion-reflective-agent.html
[23] Medium  
    https://medium.com/@vikram40441/implementing-reflexion-language-agents-with-verbal-reinforcement-learning-e4cb300278b6
[24] 论文理解【LLM-Agent】—— 【Reflexion】Language Agents with Verbal Reinforcement Learning - 云端fff的博客  
    https://wxc971231.github.io/MyBlog/2026/06/09/论文理解LLM_Agent_ReflexionLanguageAgentswithVerbalReinforcementLearning
[25] agent-readings · Reflexion: Language Agents with Verbal Reinforcement Learning  
    https://onehr.github.io/agent-readings/reviews/reflexion-shinn-2023
[29] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
