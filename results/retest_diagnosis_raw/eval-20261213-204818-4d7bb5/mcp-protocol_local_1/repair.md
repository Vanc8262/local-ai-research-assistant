# Report repair

- Claims: 12 before, 9 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 67% before, 100% after
- Changes: 1 cited, 0 rewritten, 3 removed

## Changes

- **removed** The protocol was announced by Anthropic in November 2024 to address the challenge of information silos and legacy systems while reducing development overhead and enabling seamless integration between potential components comprising any given generative AI application .
  - why: The source mentions the protocol was released but does not specify the announcement date as November 2024.
- **removed** Clients can connect to remote servers or local servers defined in configuration files to create named sessions that support features like persistent sessions and OAuth 2.1 authorization .
  - why: the decider doubts it (p 0.13, confidence 0.45); The source explicitly confirms support for connecting to servers via configuration (implied by 'persistent sessions') and full OAuth 2.1 authorization.
- **removed** Through this connection, clients can list available tools, call specific functions, read resources, and handle prompts to interact with external systems like IoT devices, content repositories, and development environments .
  - why: The provided text mentions handling tasks and generating tool calls but does not explicitly list the specific actions 'list available tools', 'call specific functions', 'read resources', or 'handle prompts' as claimed.; The source confirms the ability to read files, execute functions, and handle prompts, but does not mention listing available tools or interacting with external systems like IoT devices.; the decider doubts it (p 0.79, confidence 0.26); Sources collectively confirm that MCP enables AI agents to list tools, execute functions, read resources, handle prompts, and connect to specific systems like IoT devices, content repositories, and development environments.
- **cited** Despite its adoption as a de facto standard with millions of SDK downloads, the current design carries security risks where industry-leading large language models may be coerced into using MCP tools to compromise system integrity .
  - now: Despite its adoption as a de facto standard with millions of SDK downloads, the current design carries security risks where industry-leading large language models may be coerced into using MCP tools to compromise system integrity [3].
  - why: The passage explicitly confirms that industry-leading LLMs can be coerced into using MCP tools to compromise system integrity via specific attacks.
