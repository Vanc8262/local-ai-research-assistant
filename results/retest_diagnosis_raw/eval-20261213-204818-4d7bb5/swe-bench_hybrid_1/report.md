# What does the SWE-bench benchmark ask coding agents to do, and where do its tasks come from?

### What SWE-bench Asks Coding Agents to Do

SWE-bench is designed to measure repository-level software engineering capabilities and real-world problem-solving, rather than isolated code completion or small, synthetic function generation (such as HumanEval) [2, 5].

When evaluating a coding agent, SWE-bench provides:
1. The full repository codebase at the specific commit state from right before the bug was fixed or the feature request was handled [3, 9, 13].
2. The original, natural-language GitHub issue description, which functions as a bug report, question, or feature request [3, 13, 17].
3. Access to tools that allow the agent to autonomously navigate through complex codebases, read files, execute code, and write changes [3, 16].

To complete a task, the agent must reason across multiple files, locate the root cause of the issue, and produce a code patch (a set of file edits/diffs) that resolves the problem [3, 5, 16]. The submitted patch is subsequently evaluated inside an isolated Docker container by running the repository's test suite [3, 18]. The agent succeeds only if its patch passes both the specific tests added to prove the fix (fail-to-pass tests) and the pre-existing regression tests (pass-to-pass tests) without breaking unrelated functionality [1, 8, 15].

### Where SWE-bench Tasks Come From

The tasks for SWE-bench are derived from real-world software engineering data rather than artificial prompts [5]. Specifically, they originate from:

* **Real GitHub Issues and Pull Requests:** The benchmark's data pipeline works backward by scraping tens of thousands of pull requests from open-source repositories to find instances where a merged pull request successfully resolved a GitHub issue and modified test files [1, 3, 4].
* **Mature Python Repositories:** The original dataset features 2,294 tasks drawn from 12 popular, large-scale Python repositories (such as Django, scikit-learn, SymPy, Matplotlib, pytest, Sphinx, and Flask) [3, 11, 12]. These codebases span years of real-world engineering decisions and complex interdependencies [3].
* Changes made to non-test source files become the reference human solution (the "gold patch"), while changes made to test files become the test patch used to grade the agent's work [1]. A task is only validated and admitted into the dataset if it is genuinely solvable and the repository's tests reliably discriminate a correct fix [1, 4].

## Sources

[1] SWE-bench Explained: The Coding Agent Benchmark (2026) | QASkills.sh  
    https://qaskills.sh/blog/swe-bench-explained-guide-2026
[2] SWE-Bench: How the Coding Agent Benchmark Works | Hugo Inc.  
    https://ai.hugoinc.com/glossary-post/swe-bench
[3] SWE-bench Explained: Why It Matters for Coding Agent Rankings | AgentMarketCap  
    https://agentmarketcap.ai/blog/2026/04/06/swe-bench-explained-why-it-matters-coding-agent-rankings
[4] SWE-Bench: How the Coding Agent Benchmark Works | Hugo Inc.  
    https://ai.hugoinc.com/glossary-post/swe-bench
[5] What is SWE-bench? Benchmark for real GitHub issue resoluti…  
    https://www.promptlayer.com/glossary/swe-bench
[6] SWE-bench Leaderboard: AI Coding Agent SOTA Results | CodeSOTA | CodeSOTA  
    https://www.codesota.com/browse/agentic/swe-bench
[7] SWE-bench - AI & Developer Glossary - Developers Digest  
    https://www.developersdigest.tech/glossary/swe-bench
[8] SWE-bench — Benchmarks & Datasets — Agents-OSS  
    https://agents-oss.com/projects/swe-bench
[9] What is SWE-bench? | SWE-bench Verified and Pro | SpecStory  
    https://specstory.com/learning/verification/swe-bench
[10] SWE-bench, Agentic Coding, and What Actually Changed from Claude Sonnet 4.5 to 4.6 - DEV Community  
    https://dev.to/blamsa0mine/swe-bench-agentic-coding-and-what-actually-changed-from-claude-sonnet-45-to-46-1gig
[11] SWE-Bench Explained: The Hardest Benchmark for AI Coding (2026)  
    https://pristren.com/blog/swe-bench-explained
[12] SWE-bench Verified: How 500 Tasks Grade Coding Agents  
    https://mashop.app/blog/swe-bench-verified-explained
[13] SWE-bench Deep Dive — AI Agent Evaluation — Brain Drip  
    https://braindrip.blog/courses/ai-agent-evaluation/02-benchmark-ecosystem/swe-bench-deep-dive
[14] Agentic Coding Weekly Quiz #2: SWE-bench  
    https://www.agenticcodingweekly.com/p/agentic-coding-weekly-quiz-2-swe-bench
[15] What is SWE-bench? The coding agent benchmark explained  
    https://theaiengineering.com/glossary/swe-bench
[16] What is SWE-bench? | AI21  
    https://www.ai21.com/glossary/tech/what-is-swe-bench
[17] What Is SWE-bench? Definition, Methodology, and Why It Matters for AI Coding – Forkast  
    https://forkast.news/glossary/swe-bench
[18] What is SWE-bench? | AI21  
    https://www.ai21.com/glossary/tech/what-is-swe-bench
