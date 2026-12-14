# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

Reflexion gives an LLM agent the ability to learn from its own mistakes without gradient updates or fine-tuning [3]. The framework orchestrates a loop where an actor generates responses using reflection context, an evaluator scores the output and provides binary feedback like whether an answer is incorrect, and a reflector generates verbal feedback on failure [1]. If the score falls below a threshold, the system injects this verbal reflection into the next actor call [3]. Each iteration the agent sees its prior attempt plus a verbal reflection on why it failed, which compounds over time so that by later iterations the agent has accumulated detailed feedback from previous failures [3]. The evaluator receives only the question, the failed reasoning or trajectory, the submitted answer, and binary feedback, which avoids leaking the correct answer into the next trial [2]. The implementation bolts self-evaluation and iterative refinement onto any LLM framework with minimal code changes [1]. This approach allows the agent to improve on later attempts by leveraging external memory of past failures and reflections rather than updating the model's weights [3].

Source [5] mentions the need for methodologies that allow learning from agent experiences without parametric updates but introduces a different agent called ExpeL rather than describing how Reflexion achieves this.

## Sources

[1] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[2] KrishnaHPatel/reflexion-llm  
    https://github.com/KrishnaHPatel/reflexion-llm
[3] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[4] AgentBench: Evaluating LLMs as Agents  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html
[5] ExpeL: LLM Agents Are Experiential Learners  
    https://doi.org/10.1609/aaai.v38i17.29936
[6] Surrogation  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Surrogation
[7] GraceMayujie/Quantitative-strategy-backtesting-framework-AI-assisted-factor-research  
    https://github.com/GraceMayujie/Quantitative-strategy-backtesting-framework-AI-assisted-factor-research
[8] Organizational dissent  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Organizational_dissent
