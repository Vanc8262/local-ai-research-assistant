# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

The Reflexion framework allows an LLM agent to improve through the incorporation of self-evaluation and iterative refinement with minimal code changes [1, 2]. The system features an actor that generates responses accompanied by a reflection context [1]. During this process, an evaluator can be employed to judge outputs, such as an LLM evaluator, a PythonCodeEvaluator, or a FunctionEvaluator [1]. A Reflector component is specifically designed to generate verbal feedback when the agent fails [1].

By providing the agent with the "failed reasoning or trajectory" and the "submitted answer," the system enables improvement [3]. Furthermore, related methodologies such as the Experiential Learning (ExpeL) agent achieve learning from agent experiences and extract knowledge from training tasks using natural language [4]. When making decisions during inference, this agent recalls its extracted insights and past experiences to make informed decisions [4].

## Sources

[1] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[2] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[3] KrishnaHPatel/reflexion-llm  
    https://github.com/KrishnaHPatel/reflexion-llm
[4] ExpeL: LLM Agents Are Experiential Learners  
    https://doi.org/10.1609/aaai.v38i17.29936
[5] AgentBench: Evaluating LLMs as Agents  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html
[6] How to force LLM (like OpenAI ChatGPT) to output a variable list of values?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/43728/how-to-force-llm-like-openai-chatgpt-to-output-a-variable-list-of-values
[7] yeasy/prompt_engineering_guide  
    https://github.com/yeasy/prompt_engineering_guide
[8] How much reasoning is true reasoning in LLM reasoning models?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/48069/how-much-reasoning-is-true-reasoning-in-llm-reasoning-models
