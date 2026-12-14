# Citation check

- Claims: 12
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 67% (8 supported, 3 partial, 1 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 2 (decider errors: 0 of 10 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 unsupported, 3 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **unsupported** (0 of 1 sources) The protocol was announced by Anthropic in November 2024 to address the challenge of information silos and legacy systems while reducing development overhead and enabling seamless integration between potential components comprising any given generative AI application . [2]
  - [2] unsupported. The source mentions the protocol was released but does not specify the announcement date as November 2024.
- **partial** (0 of 1 sources) Clients can connect to remote servers or local servers defined in configuration files to create named sessions that support features like persistent sessions and OAuth 2.1 authorization . [7]
  - [7] partial. the decider doubts it (p 0.13, confidence 0.45); The source explicitly confirms support for connecting to servers via configuration (implied by 'persistent sessions') and full OAuth 2.1 authorization.
- **partial** (0 of 2 sources) Through this connection, clients can list available tools, call specific functions, read resources, and handle prompts to interact with external systems like IoT devices, content repositories, and development environments . [5][6]
  - [5] unsupported. The provided text mentions handling tasks and generating tool calls but does not explicitly list the specific actions 'list available tools', 'call specific functions', 'read resources', or 'handle prompts' as claimed.
  - [6] partial. The source confirms the ability to read files, execute functions, and handle prompts, but does not mention listing available tools or interacting with external systems like IoT devices.
  - [5+6] partial. the decider doubts it (p 0.79, confidence 0.26); Sources collectively confirm that MCP enables AI agents to list tools, execute functions, read resources, handle prompts, and connect to specific systems like IoT devices, content repositories, and development environments.
- **partial** (0 of 1 sources) Despite its adoption as a de facto standard with millions of SDK downloads, the current design carries security risks where industry-leading large language models may be coerced into using MCP tools to compromise system integrity . [2]
  - [2] partial. the model's quote is not in the source: The passage confirms that the MCP was recently released and widely adopted while demonstrating that industry-leading LLMs can be coerced to use MCP tools to compromise an AI developer's system.
