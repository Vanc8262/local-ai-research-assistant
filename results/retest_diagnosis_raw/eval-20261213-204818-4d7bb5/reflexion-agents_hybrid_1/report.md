# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

The Reflexion framework enables an LLM agent to improve its performance across subsequent attempts without altering the underlying model's weights through a process known as **verbal reinforcement learning** [3, 6]. Instead of using traditional gradient descent updates, the framework redefines the agent's policy parameters as a combination of a frozen language model and an episodic memory buffer ($\theta = \{M_a, \text{mem}\}$) [3, 10].

The mechanism operates through an iterative loop consisting of the following key steps:

1. **Execution and Evaluation:** An Actor (the LLM) attempts a task, producing a solution or trajectory [8, 12]. An Evaluator then assesses this attempt, generating environmental feedback—which can take the form of scalar rewards, binary success/failure signals, test failures, or free-form text [4, 7, 12].
2. **Verbal Self-Reflection:** Following a failed trial, a self-reflection model analyzes the trajectory and the feedback to generate a short, natural-language critique or summary detailing what went wrong and what to do differently next time [1, 3, 12].
3. **Memory Storage:** This verbal reflection is stored in an episodic memory buffer (typically bounded to the last one to three reflections to fit within the context window) [1, 8, 12].
4. **In-Context Prompting for Future Trials:** On the next attempt, the accumulated reflection text is prepended or appended to the agent's prompt as additional context [1, 3, 8]. By reading and reasoning about its past mistakes, the agent steers its future decisions and adjusts its behavior purely through linguistic self-instructions rather than weight modifications [1, 4, 7, 8].

## Sources

[1] Reflexion (Verbal Reinforcement Learning) Meaning | Bitcoin Mining Glossary  
    https://d-central.tech/mining-glossary/reflexion-verbal-reinforcement-learning
[2] agent-readings · Reflexion: Language Agents with Verbal Reinforcement Learning  
    https://onehr.github.io/agent-readings/reviews/reflexion-shinn-2023
[3] Reflexion: Language Agents with Verbal Reinforcement Learning · السَّمْت Azimuth  
    https://azimuth.plus/en/paper/reflexion
[4] Reflexion | AI Wiki  
    https://aiwiki.ai/wiki/reflexion
[6] Self-Reflection and Reflexion — LLM Concepts — Brain Drip  
    https://www.braindrip.blog/courses/llm-concepts/08-practical-applications/self-reflection
[7] agent-research-book/docs/14-reflexion.md at main · kannguyen1/agent-research-book · GitHub  
    https://github.com/ndqkhanh/agent-research-book/blob/main/docs/14-reflexion.md
[8] The Reflexion Pattern: Agents That Learn From Their Mistakes  
    https://blckalpaca.at/en/knowledge-base/ai-agents/agent-architectures-overview/reflexion-pattern-agents
[10] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
[11] LLM Reasoning Series: Verbal Reinforcement Learning – Policy Gradient Lab  
    https://policy-gradient-lab.github.io/posts/2026/llm-reasoning-series-reflexion
[12] A review of Reflexion: Language agents with verbal reinforcement learning  
    https://www.chriswirz.com/reviews/reflexion-language-agents-with-verbal-reinforcement-learning/index.html
[13] 论文理解【LLM-Agent】—— 【Reflexion】Language Agents with Verbal Reinforcement Learning - 云端fff的博客  
    https://wxc971231.github.io/MyBlog/2026/06/09/论文理解LLM_Agent_ReflexionLanguageAgentswithVerbalReinforcementLearning
[14] Reflexion: Language Agents with Verbal Reinforcement Learning  
    https://proceedings.neurips.cc/paper/2023/file/1b44b878bb782e6954cd888628510e90-Paper-Conference.pdf
[15] Reflexion: language agents with verbal reinforcement learning | OpenReview  
    https://openreview.net/forum?id=vAElhFcKW6
