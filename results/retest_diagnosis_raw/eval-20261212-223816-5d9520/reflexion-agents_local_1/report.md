# How does the Reflexion framework let an LLM agent do better on later attempts without updating the model's weights?

Reflexion provides an LLM agent with the capacity to learn from its own errors [1]. This capability is achieved through self-reflection and self-improvement [1], [2]. The framework allows the agent to learn from its mistakes without requiring gradient updates or fine-tuning [1]. The agent receives the question, the submitted answer, the failed reasoning or trajectory, and binary feedback indicating whether the answer is incorrect [3]. This process utilizes self-evaluation and iterative refinement [1], [2].

## Sources

[1] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[2] danieleschmidt/reflexion-agent-boilerplate  
    https://github.com/danieleschmidt/reflexion-agent-boilerplate
[3] KrishnaHPatel/reflexion-llm  
    https://github.com/KrishnaHPatel/reflexion-llm
[4] AgentBench: Evaluating LLMs as Agents  
    https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html
[5] ExpeL: LLM Agents Are Experiential Learners  
    https://doi.org/10.1609/aaai.v38i17.29936
[6] The Prompt Report: A Systematic Survey of Prompt Engineering Techniques  
    http://arxiv.org/abs/2406.06608
[7] yeasy/prompt_engineering_guide  
    https://github.com/yeasy/prompt_engineering_guide
[8] ChainForge: A Visual Toolkit for Prompt Engineering and LLM Hypothesis Testing  
    https://doi.org/10.1145/3613904.3642016
