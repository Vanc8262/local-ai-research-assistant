# What is Anthropic's Model Context Protocol, and how do its clients and servers talk to each other?

### What is Anthropic's Model Context Protocol (MCP)?

The Model Context Protocol (MCP) is an open standard introduced by Anthropic in November 2024 to solve the "MxN" integration problem—the combinatorial complexity of connecting various Large Language Models (LLMs) with diverse external data sources, tools, and prompts [3, 9, 11]. Rather than requiring developers to build custom, one-off connectors for every AI application and data source combination, MCP provides a standardized client-server architecture that allows any compatible AI application to securely interface with external systems [6, 9, 14].

The architecture revolves around three core components [2, 10]:
*   **Hosts:** AI applications (such as Claude Desktop, Cursor, VS Code, or Claude Code) that embed an LLM and initiate connections [2, 3, 4].
*   **Clients:** Components residing inside the host application that maintain dedicated, 1:1 connections with individual MCP servers, handling capability negotiation, message routing, and security boundaries [2, 3, 7].
*   **Servers:** Lightweight programs that expose data and functionality to the clients through standardized building blocks known as primitives [2, 5, 6].

MCP servers provide three primary server-side primitives: **resources** (files, documents, or context data to read), **tools** (actions or API integrations the model can invoke), and **prompts** (reusable interaction templates) [2, 3, 6]. Additionally, servers can interact with clients via features like sampling (requesting completions from the host LLM) and elicitation or logging [6, 10].

### How Clients and Servers Talk to Each Other

MCP clients and servers communicate bidirectionally using a structured, standardized approach split across a data layer and a transport layer [2, 3, 7].

1. **The Data Layer (JSON-RPC 2.0):**
   All communications between clients and servers are formatted as JSON-RPC 2.0 messages [3, 5]. This layer handles version and capability discovery, session management, and the execution of primitives [3, 7]. For example, when an LLM decides to use a tool, the client sends a structured JSON-RPC request (such as `tools/list` or `tools/call`) to the server, which processes the action and returns the result back through the client into the model's context [3, 11, 12].

2. **The Transport Layer:**
   The transport layer manages how connections are established, how messages are framed, and how authorization is handled [3]. MCP supports two primary transport mechanisms depending on the deployment context:
   * **Stdio (Standard Input/Output):** Used primarily for local communication when the MCP host and server run on the same machine [3, 4, 5]. The server runs as a local process, communicating via standard input/output streams [4, 5]. This method provides ultra-fast, low-latency performance and makes local debugging straightforward [4].
   * Streamable HTTP is used for remote servers using HTTP POST with optional Server-Sent Events [3][10]. This setup is typically designed to serve multiple clients [3].

Security and isolation are deeply embedded into this communication flow: the host application enforces strict system boundaries, ensuring that servers only receive necessary contextual data, lack access to the full conversation history, and cannot peek into other servers [7, 8, 14].

## Sources

[1] Anthropic's new Model Context Protocol In 2 Minutes  
    https://www.aihero.dev/anthropics-new-model-context-protocol-in-2-minutes~hc0tx
[2] Anthropic introduces the Model Context Protocol | InfoWorld  
    https://www.infoworld.com/article/3613143/anthropic-introduces-the-model-context-protocol.html
[3] What is the Model Context Protocol (MCP)? Glossary | Sanity  
    https://www.sanity.io/glossary/model-context-protocol-mcp
[4] Visually Explained: What is the Model Context Protocol (MCP)?  
    https://neurlcreators.substack.com/p/how-ai-agents-use-tools-mcp-architecture-visual-explainer
[5] Anthropic's Model Context Protocol (MCP): The Complete Guide | Fabrício Carraro  
    https://fabriciocarraro.com.br/posts/anthropic-model-context-protocol-mcp-complete-guide
[6] Anthropic Publishes Model Context Protocol Specification for LLM App Integration - InfoQ  
    https://www.infoq.com/news/2024/12/anthropic-model-context-protocol
[7] Architecture - Model Context Protocol  
    https://modelcontextprotocol.io/specification/2025-11-25/architecture#core-components
[8] Architecture - Model Context Protocol  
    https://modelcontextprotocol.io/specification/2026-07-28/architecture
[9] Anthropic Publishes Model Context Protocol Specification for LLM App Integration - InfoQ  
    https://www.infoq.com/news/2024/12/anthropic-model-context-protocol
[10] What Is MCP (Model Context Protocol)? Complete Guide 2026  
    https://atlan.com/know/what-is-model-context-protocol
[11] What Is MCP? The Model Context Protocol, Explained (Without the Hype)  
    https://www.youtube.com/watch?v=ka1LD3S-eAw
[12] What is MCP? The Model Context Protocol Explained | Elegant Software Solutions  
    https://www.elegantsoftwaresolutions.com/blog/what-is-mcp-model-context-protocol
[13] Introducing the Model Context Protocol \ Anthropic  
    https://www.anthropic.com/research/model-context-protocol
[14] Model Context Protocol (MCP): Architecture & Guide | LLMs Blog  
    https://www.llms.blog/posts/model-context-protocol-mcp-architecture-json-rpc-primitives-host-client-server-topology-and-standardization-in-ai-agents
