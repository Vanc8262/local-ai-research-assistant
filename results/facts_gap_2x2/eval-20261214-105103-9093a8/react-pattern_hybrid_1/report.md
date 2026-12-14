# What is the ReAct prompting pattern for LLM agents?

The **ReAct (Reasoning and Acting) prompting pattern** is a foundational framework and control flow convention used for LLM agents [10, 21, 27]. First introduced in a 2022 research paper by Yao et al., ReAct fuses two previously distinct concepts: internal chain-of-thought (CoT) reasoning and external action execution (such as tool or API calls) [14, 20, 28].

Instead of generating an answer in a single, isolated pass—which often leads to hallucinations when the model lacks necessary data—ReAct guides the model through an iterative, multi-step loop [4, 9, 14].

### Core Components of the ReAct Loop
The ReAct pattern operates through a repeating cycle of three core phases (often supplemented by planning, reflection, and final answer steps) [11, 17, 26]:

1. **Thought:** The model engages in an internal monologue or natural language reasoning trace to analyze the current state, plan its next steps, identify sub-goals, and determine which tool or information is required [5, 11, 16, 20]. This explicitly surfaces chain-of-thought reasoning within the agent loop [17].
2. **Action:** Based on its reasoning, the model executes a structured command to interact with the external environment or tools (such as invoking an API, running a search query, or using a calculator) [4, 5, 21].
3. **Observation:** The environment or tool returns a result (data, an error message, or an API response) which is then fed back into the model's context for the next cycle [5, 16].

This cycle repeats continuously—*Thought → Action → Observation → Thought*—until the agent determines it has sufficient information to formulate a final answer [10, 17, 19].

### Key Benefits of ReAct Prompting
* **Grounding and Reduced Hallucinations:** By forcing the model to retrieve real-world data via external tools rather than relying entirely on its internal memory, ReAct grounds its reasoning and drastically cuts down on confident fabrication [1, 14, 26].
* **Traceability and Debugability:** Because the model externalizes its step-by-step reasoning and tool calls, the entire trajectory is transparent, making it much easier for developers to debug than a opaque single-pass output [1, 26].
* **Dynamic Adaptation and Error Recovery:** Each observation updates the model's understanding, allowing it to course-correct mid-task if a tool errors or if initial approaches fail [1, 16, 26].

### Implementation Context
While classic implementations rely on explicit system prompts, few-shot examples, or custom formatting strings to teach models how to structure their `Thought`, `Action`, and `Observation` text blocks [2, 8, 20], many modern agent frameworks (such as LangChain, LangGraph, and native LLM function-calling capabilities) abstract these loops under the hood [4, 10, 14, 26].

## Sources

[1] What is ReAct prompting?  
    https://www.promptlayer.com/glossary/react-prompting
[2] What is a ReAct Agent? | IBM  
    https://www.ibm.com/think/topics/react-agent
[3] What is a ReAct Agent? | IBM  
    https://www.ibm.com/think/topics/react-agent#1996048488
[4] ReAct Prompting in LLM Agents: A Literature Review  
    https://www.rohan-paul.com/p/react-prompting-in-llm-agents-a-literature
[5] What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon  
    https://decagon.ai/glossary/what-is-react-agent-pattern
[6] What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon  
    https://decagon.ai/glossary/what-is-react-agent-pattern
[7] The ReAct Pattern for Agents  
    https://apxml.com/courses/getting-started-with-llm-toolkit/chapter-8-developing-autonomous-agents/react-pattern-for-agents
[8] ReAct Pattern for AI Agents | Reasoning & Acting Guide  
    https://artificial-intelligence-wiki.com/agentic-ai/agent-architectures-and-components/agent-react-pattern
[9] What Is the ReAct Pattern? | TrueFoundry  
    https://www.truefoundry.com/glossary/react-pattern
[10] The ReAct Pattern: Thought, Action, Observation | Blck Alpaca  
    https://blckalpaca.at/en/knowledge-base/ai-agents/agent-architectures-overview/react-pattern-explained
[11] 🔶 ReAct Agentic Pattern — The Architecture Behind Modern AI Agents  
    https://www.linkedin.com/pulse/react-agentic-pattern-architecture-behind-modern-ai-agents-paleru-8ieic
[12] react-framework · NemoClaw  
    https://digifella.github.io/ai-wiki/concepts/react-framework
[13] ReAct Prompting Framework  
    https://www.emergentmind.com/topics/react-prompting
[14] ReAct Pattern (Reasoning + Acting) — LLM Concepts — Brain Drip  
    https://www.braindrip.blog/courses/llm-concepts/08-practical-applications/react-pattern
[15] ReAct (prompting) | AI Wiki  
    https://aiwiki.ai/wiki/react_prompting
[16] The ReAct Pattern Reasoning and Acting with LLM Agents  
    https://www.youtube.com/watch?v=jLCbC9NcFyY
[17] What is a ReAct Agent? How It Thinks and Acts, Explained  
    https://outcomeschool.com/blog/react-agent
[18] ReAct Prompting Strategies — ReAct: Reasoning and Action for LLM Agents  
    https://mbrenndoerfer.com/writing/react-pattern-llm-reasoning-action-agents/react-prompting-strategies
[19] ReAct: The Prompting Pattern That Powers Modern AI Agents  
    https://pristren.com/blog/react-reasoning-acting-llm
[20] ReAct: Reasoning and Action for LLM Agents - Interactive  
    https://mbrenndoerfer.com/writing/react-pattern-llm-reasoning-action-agents
[21] What is the ReAct pattern for LLM agents · n4n AI  
    https://n4n.ai/blog/what-is-the-react-pattern-for-llm-agents
[22] The ReAct Pattern Deep Dive - Arun Baby  
    https://www.arunbaby.com/ai-agents/0014-react-pattern-deep-dive
[23] ReAct Prompting for Iterative Problem-Solving | Grasp  
    https://grasp.study/courses/8d2a4918-e476-4e1b-9c42-5f572e7fb9d0/modules/b3336d99-d7f4-405a-b767-63629a5f8034/lessons/964ef55b-7989-4830-931b-d6e72440632b
[24] Thought: Internal Reasoning and the ReAct Approach · Hugging Face  
    https://huggingface.co/learn/agents-course/en/unit1/thoughts
[25] ReAct Prompting: The Framework Behind AI Agents (2026 Guide)  
    https://aipromptarchitect.co.uk/guides/react-prompting
[26] BE THE CODER > Generative AI > Effective prompting techniques for LLMs > Using the ReAct pattern to make LLMs reason step-by-step and take actions before giving a final answer  
    https://www.bethecoder.com/applications/tutorials/generative-ai/prompt-engineering/react-prompting-pattern.html
[27] What is the ReAct pattern for LLM agents · n4n AI  
    https://n4n.ai/blog/what-is-the-react-pattern-for-llm-agents
[28] ReAct Prompting Guide: How LLMs Reason & Act (2026)  
    https://pristren.com/blog/react-prompting-guide
[29] ReAct Pattern for AI Agents - AI Agents Tutorial  
    http://agentsfromscratch.com/react-agent.html
