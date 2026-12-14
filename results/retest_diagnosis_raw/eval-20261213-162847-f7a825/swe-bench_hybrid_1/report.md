# What does the SWE-bench benchmark ask coding agents to do, and where do its tasks come from?

### What SWE-bench Asks Coding Agents to Do

SWE-bench is designed to evaluate whether language models and autonomous coding agents can resolve real-world software engineering problems within a full repository context, moving beyond isolated code generation or small snippet writing [1, 3, 6, 11].

For each task, an agent is provided with:
* A natural language description of a GitHub issue (such as a bug report or feature request) [3, 8, 10].
* A sandbox environment containing the target codebase checked out at the specific pre-fix commit version [3, 8, 10].
* Access to tools (such as file navigation, code editing, and execution of test suites) to autonomously explore the repository, identify the root cause, write a working code patch, and ensure existing behavior is preserved without breaking anything [3, 6, 8, 12].

To successfully "resolve" a task, the agent's generated patch must pass the project's test suite, including specific evaluation tests associated with the fix [3, 12].

### Where SWE-bench Tasks Come From

The tasks are mined from the real history of popular open-source Python projects (such as `django`, `sympy`, `scikit-learn`, `matplotlib`, `flask`, `requests`, `pytest`, and `Sphinx`) [2, 3, 7].

The data construction pipeline operates backward from actual merged pull requests (PRs) using the following process [2, 4]:
1. **Filtering PRs:** The creators look for merged pull requests that successfully closed a GitHub issue and modified at least one test file [2, 4].
2. **Splitting the Diff:** The PR diff is split into two halves: the source code changes become the hidden "gold patch" (the answer key), while the test file changes become the grading rubric [2, 4].
3. **Task Validation:** The task is checked out at the base commit, the test patch is applied, and the system confirms that the relevant tests fail before the fix and pass after the gold patch is applied [2][4]. This guarantees that the task is genuinely solvable and that the tests effectively discriminate a correct fix [2, 4].

Originally, the benchmark introduced 2,294 tasks drawn across 12 popular Python repositories [1]. Since then, curated subsets like **SWE-bench Lite** (focused on single-file fixes) and **SWE-bench Verified** (a human-screened subset of 500 tasks validated by professional developers and OpenAI) have been developed to provide cleaner, less ambiguous evaluations [10, 11, 12]. Additionally, variants like **SWE-bench Pro** introduce harder, multi-file software engineering tasks with stricter contamination controls [5, 7].

## Sources

[1] SWE-Bench: How the Coding Agent Benchmark Works | Hugo Inc.  
    https://ai.hugoinc.com/glossary-post/swe-bench
[2] SWE-bench Explained: The Coding Agent Benchmark (2026) | QASkills.sh  
    https://qaskills.sh/blog/swe-bench-explained-guide-2026
[3] SWE-bench Leaderboard: AI Coding Agent SOTA Results | CodeSOTA | CodeSOTA  
    https://www.codesota.com/browse/agentic/swe-bench
[4] SWE-bench Explained: The Coding Agent Benchmark (2026) | QASkills.sh  
    https://qaskills.sh/blog/swe-bench-explained-guide-2026
[5] SWE-bench Leaderboard: AI Coding Agent SOTA Results | CodeSOTA | CodeSOTA  
    https://www.codesota.com/browse/agentic/swe-bench
[6] What is SWE-bench? Benchmark for real GitHub issue resoluti…  
    https://www.promptlayer.com/glossary/swe-bench
[7] SWE-bench Explained: Why It Matters for Coding Agent Rankings | AgentMarketCap  
    https://agentmarketcap.ai/blog/2026/04/06/swe-bench-explained-why-it-matters-coding-agent-rankings
[8] Understanding Agent Benchmarks and SWE-Bench Performance  
    https://azmx.ai/blog/understanding-agent-benchmarks-swe-bench-performance
[9] What Is SWE-bench? The Agentic Coding Benchmark | AI/TLDR  
    https://ai-tldr.dev/learn/evaluation-safety/benchmarks-leaderboards/what-is-swe-bench
[10] What is SWE-bench? The coding agent benchmark explained  
    https://theaiengineering.com/glossary/swe-bench
[11] SWE-bench - AI & Developer Glossary - Developers Digest  
    https://www.developersdigest.tech/glossary/swe-bench
[12] What is SWE-bench? | AI21  
    https://www.ai21.com/glossary/tech/what-is-swe-bench
