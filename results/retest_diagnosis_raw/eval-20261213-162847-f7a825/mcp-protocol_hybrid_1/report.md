# What is Anthropic's Model Context Protocol, and how do its clients and servers talk to each other?

### What is Anthropic's Model Context Protocol (MCP)?

The Model Context Protocol (MCP) is an open standard introduced by Anthropic in November 2024 to standardize how AI applications (such as LLMs) securely connect to external data sources, tools, and prompts [3, 4, 11]. MCP is designed to solve the "MxN" integration problem—the combinatorial difficulty of having *M* different LLMs build custom integrations for *N* different tools and data sources—by providing a universal protocol that both LLM vendors and tool builders can follow [4].

Under MCP's architecture, AI applications act as hosts (e.g., Claude Desktop, IDEs like Cursor) that manage one or more **MCP clients** [3, 7, 8]. Each client maintains a strict one-to-one connection with a specific **MCP server** [5, 8, 11]. Servers are lightweight programs that expose capabilities through standardized building blocks called primitives:
* **Servers** provide *Resources* (files, documents, data), *Tools* (API integrations, executable actions), and *Prompts* (reusable templates) [3, 5, 7].
* **Clients** provide *Roots* (entry points to give servers access to client-side files) and *Sampling* (allowing servers to request completions or generations from a client-side LLM) [4, 6].

Critically, security and boundaries are built directly into the protocol: servers control their own resources without requiring users to share sensitive API keys with LLM providers, and servers cannot read the entire conversation history or peer into other servers [5, 11].

### How do MCP Clients and Servers Talk to Each Other?

Clients and servers communicate using **JSON-RPC 2.0 message conventions** over a defined transport layer [3, 10].

* **Message Format & Protocol:** Communication is structured around JSON-RPC requests, responses, and notifications [3, 7, 9]. Depending on the specification revision and implementation, connections may handle things like initialization handshakes, version negotiations, and capability advertisements [3, 8].
* **Transport Layers:** MCP traffic typically flows through one of two primary transport mechanisms:
  1. **Local Subprocesses (Stdio):** Servers run locally as subprocesses, exchanging messages directly over standard input (`stdin`) and standard output (`stdout`) [3, 9].
  2. **Remote HTTP Services (HTTP / SSE):** Servers operate remotely, communicating via HTTP or Server-Sent Events (SSE) [3, 7, 9].
* **State Management:** While earlier versions or specific implementations relied on stateful behavior (where servers maintained context across multiple requests) [9], updated architectural specifications have moved toward stateless models where requests carry their own versioning and capabilities context [8].

## Sources

[1] Anthropic's new Model Context Protocol In 2 Minutes  
    https://www.aihero.dev/anthropics-new-model-context-protocol-in-2-minutes~hc0tx
[2] Introducing the Model Context Protocol \ Anthropic  
    https://www.anthropic.com/research/model-context-protocol
[3] What is Model Context Protocol? | Sistava AI Glossary  
    https://sistava.com/en/glossary/model-context-protocol
[4] Anthropic Publishes Model Context Protocol Specification for LLM App Integration - InfoQ  
    https://www.infoq.com/news/2024/12/anthropic-model-context-protocol
[5] Anthropic introduces the Model Context Protocol | InfoWorld  
    https://www.infoworld.com/article/3613143/anthropic-introduces-the-model-context-protocol.html
[6] Anthropic Publishes Model Context Protocol Specification for LLM App Integration - InfoQ  
    https://www.infoq.com/news/2024/12/anthropic-model-context-protocol
[7] MCP - Model Context Protocol | Pattern & Architectures | AI Technology Radar  
    https://ai-radar.aoe.com/architecture-pattern/mcp_model_context_protocol
[8] MCP Architecture: Hosts, Clients, Servers, Layers | Bifrost  
    https://www.getmaxim.ai/topics/mcp-architecture
[9] What is MCP? The Model Context Protocol Explained | Elegant Software Solutions  
    https://www.elegantsoftwaresolutions.com/blog/what-is-mcp-model-context-protocol
[10] All about MCP (Model Context Protocol)  
    https://www.linkedin.com/pulse/all-mcp-model-context-protocol-pankaj-kumar-yadav-sdu1c
[11] Model Context Protocol (MCP): Architecture & Guide | LLMs Blog  
    https://www.llms.blog/posts/model-context-protocol-mcp-architecture-json-rpc-primitives-host-client-server-topology-and-standardization-in-ai-agents
