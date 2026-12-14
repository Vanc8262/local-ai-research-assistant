# What does the SWE-bench benchmark ask coding agents to do, and where do its tasks come from?

### What SWE-bench Asks Coding Agents to Do

SWE-bench evaluates whether an autonomous coding agent or language model can resolve real-world software engineering issues within a complete, large-scale codebase [3, 9, 16]. Specifically, a coding agent is given:
1. The full repository codebase at the precise commit state right before the bug was filed or fixed [2, 5, 8].
2. The original natural-language GitHub issue description, which may be a bug report, feature request, or question [2, 4, 16].
3. Access to exploration and editing tools to read code, navigate files, and modify modules [2, 4, 14].

To complete a task, the agent must autonomously navigate the repository, identify the root cause of the problem across multiple files, and produce a code patch (a set of file edits/diffs) that fixes the issue [4, 8, 14]. The patch is then evaluated inside an isolated Docker container by running the project's automated test suite—specifically testing whether the fix makes previously failing tests pass without introducing regressions in existing code [2, 4, 5].

### Where SWE-bench Tasks Come From

The tasks are derived from real GitHub issues and their corresponding merged pull requests from popular open-source Python repositories [1, 3, 4].

* **The Source Repositories:** The original benchmark contains 2,294 tasks drawn from 12 mature, heavily used Python codebases (such as Django, scikit-learn, SymPy, Sphinx, pytest, Flask, Requests, and Pylint) that span decades of real-world engineering decisions and complex interdependencies [2, 3, 8]. (Additionally, curated variants like SWE-bench Verified provide smaller, human-reviewed subsets such as 500 tasks) [5, 14].
* **The Data Pipeline:** The benchmark's construction pipeline works backward from real GitHub history [1]:
  1. Researchers look for merged pull requests that successfully closed a GitHub issue and modified at least one test file [1, 12].
  2. The merged pull request's diff is split: modifications to non-test source files serve as the "gold patch" (the human reference solution), while changes to test files provide the test rubric [1].
  3. A validation filter checks out the base commit, applies the test patch, and confirms that the relevant tests fail before the fix and pass after the gold patch is applied [1, 12]. This ensures the task is genuinely solvable and that the maintainers' own tests accurately discriminate a correct fix [1].

## Sources

[1] SWE-bench Explained: The Coding Agent Benchmark (2026) | QASkills.sh  
    https://qaskills.sh/blog/swe-bench-explained-guide-2026
[2] SWE-bench Explained: Why It Matters for Coding Agent Rankings | AgentMarketCap  
    https://agentmarketcap.ai/blog/2026/04/06/swe-bench-explained-why-it-matters-coding-agent-rankings
[3] SWE-Bench: How the Coding Agent Benchmark Works | Hugo Inc.  
    https://ai.hugoinc.com/glossary-post/swe-bench
[4] SWE-bench Leaderboard: AI Coding Agent SOTA Results | CodeSOTA | CodeSOTA  
    https://www.codesota.com/browse/agentic/swe-bench
[5] SWE-bench Leaderboard: AI Coding Agent SOTA Results | CodeSOTA | CodeSOTA  
    https://www.codesota.com/browse/agentic/swe-bench
[6] SWE-bench and Evaluation | EngineersOfAI - Technical Education for AI Engineers  
    https://engineersofai.com/docs/agentic-ai/coding-agents/SWE-bench-and-Evaluation
[7] SWE-bench Explained: Verified, Pro & Leaderboards (2026)  
    https://www.pristren.com/blog/swe-bench-explained
[8] SWE-bench Verified: How 500 Tasks Grade Coding Agents  
    https://mashop.app/blog/swe-bench-verified-explained
[9] What is SWE-bench? Benchmark for real GitHub issue resoluti…  
    https://www.promptlayer.com/glossary/swe-bench
[10] Agentic Coding Weekly Quiz #2: SWE-bench  
    https://www.agenticcodingweekly.com/p/agentic-coding-weekly-quiz-2-swe-bench
[11] SWE-bench - AI & Developer Glossary - Developers Digest  
    https://www.developersdigest.tech/glossary/swe-bench
[12] What is SWE-bench? The coding agent benchmark explained  
    https://theaiengineering.com/glossary/swe-bench
[13] SWE-bench — Benchmarks & Datasets — Agents-OSS  
    https://agents-oss.com/projects/swe-bench
[14] What is SWE-bench? | AI21  
    https://www.ai21.com/glossary/tech/what-is-swe-bench
[15] What is SWE-bench? | SWE-bench Verified and Pro | SpecStory  
    https://specstory.com/learning/verification/swe-bench
[16] What Is SWE-bench? Definition, Methodology, and Why It Matters for AI Coding – Forkast  
    https://forkast.news/glossary/swe-bench
