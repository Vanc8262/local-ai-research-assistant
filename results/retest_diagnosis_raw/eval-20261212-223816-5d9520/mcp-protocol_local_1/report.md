# What is Anthropic's Model Context Protocol, and how do its clients and servers talk to each other?

The Model Context Protocol (MCP) is an open standard and framework introduced by Anthropic in November 2024 [1, 2, 7]. It functions as a standardized interface for connecting large language models (LLMs) to external tools, data sources, and services [1, 2, 7]. MCP standardizes API calls to LLMs, data sources, and agentic tools to reduce development overhead and enable seamless integration between components of a generative AI application [8].

The protocol defines a common language for LLM applications, which act as clients, to request data or actions from external services, which act as servers [2]. MCP proposes a standardized framework for integrating LLMs with dynamic external systems [3].

Regarding the interaction between clients and servers:
*   The original MCP implementation relies on a Large Language Model (LLM) to decompose tasks and issue instructions to servers [6].
*   Users can define automated workflows fully driven by LLMs by connecting multiple MCP servers, where each server is defined with a set of tools, resources, and prompts [8].
*   In the original design, the agents, models, and servers are stateless and do not have access to a global context [6].
*   The protocol includes a client-server model and standardized messaging protocols [3].

## Sources

[1] MCP Server Architecture Patterns for LLM-Integrated Applications  
    http://arxiv.org/abs/2606.30317v2
[2] FAIRsharing record for: Model Context Protocol  
    https://doi.org/10.25504/fairsharing.eb1175
[3] A Survey of the Model Context Protocol (MCP): Standardizing Context to Enhance Large Language Models (LLMs)  
    https://doi.org/10.20944/preprints202504.0245.v1
[4] From REST to MCP: An Empirical Study of API Wrapping and Automated Server Generation for LLM Agents  
    http://arxiv.org/abs/2507.16044
[5] A Systematic Review of the Application of the Model Context Protocol (MCP) in Systems Integration Environments  
    https://doi.org/10.22533/at.ed.153222529044
[6] Enhancing Model Context Protocol (MCP) with Context-Aware Server Collaboration  
    https://huggingface.co/papers/2601.11595
[7] Model Context Protocol (MCP) at First Glance: Studying the Security and Maintainability of MCP Servers  
    https://doi.org/10.1145/3814959
[8] MCP Safety Audit: LLMs with the Model Context Protocol Allow Major Security Exploits  
    https://huggingface.co/papers/2504.03767
