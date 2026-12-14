# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 95% (18 supported, 1 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 8 (decider errors: 0 of 39 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (0 of 3 (together) sources) The Model Context Protocol (MCP) is an open standard introduced by Anthropic in November 2024 to solve the "MxN" integration problem—the combinatorial complexity of connecting various Large Language Models (LLMs) with diverse external data sources, tools, and prompts . [3][9][11]
  - [3] partial. the decider doubts it (p 0.51, confidence 0.00); The passage confirms Anthropic introduced the protocol in November 2024 to connect AI applications to tools and data, addressing integration complexity.
  - [9] unsupported. The source confirms the protocol name, purpose, and definition of the 'MxN' problem, but explicitly states the release date was December 2024, contradicting the claim that it was introduced in November 2024.
  - [11] partial. the decider doubts it (p 0.60, confidence 0.03); The source confirms the protocol is open, introduced by Anthropic in November 2024, and addresses the integration problem.
  - [3+9+11] supported. Sources [3] and [9] confirm the claim regarding the creator, date, purpose (solving MxN), and the specific integration complexity described.
- **supported** (2 of 3 sources) Servers: Lightweight programs that expose data and functionality to the clients through standardized building blocks known as primitives . [2][5][6]
  - [2] unsupported. The source describes MCP servers as systems providing context, tools, and prompts without mentioning them being lightweight programs using standardized primitives.
  - [5] supported. The source defines an MCP server as a small program that exposes data/functionality through standardized protocols.
  - [6] supported. The passage explicitly defines servers within the MCP context as components that expose data and functionality (via resources, prompts, and tools) through standardized primitives.
- **partial** (0 of 2 sources) Streamable HTTP / HTTP with Server-Sent Events (SSE): Used for remote servers communicating over a network (often utilizing HTTP POST with optional SSE and OAuth 2.0 authentication) . [3][10]
  - [3] partial. the decider doubts it (p 0.75, confidence 0.19); The passage explicitly states that Streamable HTTP is used for remote servers using HTTP POST with optional Server-Sent Events, matching the claim's description.
  - [10] partial. The source confirms Streamable HTTP uses HTTP POST with optional SSE and OAuth 2.0 for remote servers but omits the mention of 'remote servers communicating over a network' found in the claim.
  - [3+10] partial. The claim is partially supported because the sources confirm the use of HTTP POST, SSE, and OAuth 2.0, but they do not explicitly state that authentication 'often' utilizes HTTP POST specifically for the OAuth component, nor do they mention the specific phrasing 'optional SSE and OAuth 2.0 authentication' as a combined unit in the way the claim presents it.
