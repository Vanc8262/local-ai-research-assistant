# What is the ReAct prompting pattern for LLM agents?

The **ReAct** (Reasoning and Acting) prompting pattern is a strategy designed for Large Language Models (LLMs) to synergize reasoning and action generation in an interleaved manner for agentic and decision-making tasks [1].

### Core Mechanics of ReAct
Traditionally, reasoning techniques (such as chain-of-thought prompting) and acting capabilities (such as action plan generation) were studied as separate topics [1]. This creates a cooperative cycle:
* **Reasoning traces** help the model induce, track, and update action plans, as well as handle unexpected exceptions [1].
* **Actions** allow the model to interface with external environments or information sources (such as knowledge bases or APIs like Wikipedia) to gather extra data [1].

By utilizing this loop, ReAct aims to mitigate issues common to standalone reasoning methods, such as hallucination and error propagation [1].

### Limitations and Critical Perspectives

1. **Susceptibility to Loops and Loss of Focus:** In standard implementations, ReAct can encounter difficulties such as losing track of the original question or getting trapped in repetitive action loops [6]. Enhanced variations, like "Focused ReAct," attempt to fix this by introducing reiteration and early-stop mechanisms [6].
2. **Debated Foundations of "Reasoning":** Some critical studies question whether ReAct truly enhances inherent reasoning capabilities [3, 4]. A sensitivity analysis of ReAct-based prompting found that model performance can be minimally influenced by the actual interleaving of reasoning traces or the content of those traces [3, 4]. Instead, performance is often heavily driven by the similarity between input example tasks and queries—meaning success relies heavily on the quality of instance-specific examples provided by the human prompt designer rather than genuine model deduction [3, 4].
3. **Task-Specific Trade-offs:** When applied to domains like task-oriented dialogue (TOD), ReAct-based LLMs have been observed to underperform compared to state-of-the-art simulation success rates, though human evaluators often report higher subjective satisfaction due to the model's natural and confident phrasing [5].

## Sources

[1] ReAct: Synergizing Reasoning and Acting in Language Models  
    https://huggingface.co/papers/2210.03629
[2] ReAct: Synergizing Reasoning and Acting in Language Models | Ope…  
    https://openreview.net/forum?id=WE_vluYUL-X
[3] On the Brittle Foundations of ReAct Prompting for Agentic Large Language Models  
    http://arxiv.org/abs/2405.13966v1
[4] On the Brittle Foundations of ReAct Prompting for Agentic Large Language Models  
    https://huggingface.co/papers/2405.13966
[5] Exploring ReAct Prompting for Task-Oriented Dialogue: Insights and Shortcomings  
    http://arxiv.org/abs/2412.01262v2
[6] Focused ReAct: Improving ReAct through Reiterate and Early Stop  
    http://arxiv.org/abs/2410.10779v1
[7] LLM - Reviews, Pros & Cons | Companies using LLM  
    http://stackshare.io/llm
[8] A Prompt Pattern Catalog to Enhance Prompt Engineering with ChatGPT  
    https://huggingface.co/papers/2302.11382
