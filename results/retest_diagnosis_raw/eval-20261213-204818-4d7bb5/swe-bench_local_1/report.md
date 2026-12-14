# What does the SWE-bench benchmark ask coding agents to do, and where do its tasks come from?

According to [6], SWE-bench is a benchmark for evaluating large language models on real world software issues collected from GitHub. Given a codebase and an issue, a language model is tasked with generating a patch that resolves the described problem [1]. As a widely used benchmark for evaluating the code generation capabilities of these agents, SWE-Bench uses real-world problems based on GitHub issues and their corresponding pull requests [1]. However, the manually written test cases included in these pull requests are often insufficient, allowing generated patches to pass the tests without resolving the underlying issue [1]. Roughly half of test-passing SWE-bench Verified PRs written by mid-2024 to mid/late-2025 agents would not be merged into main by repo maintainers, even after adjusting for noise in maintainer merge decisions [4]. One in five "solved" patches from the top-30 agents are semantically incorrect, passing only because weak test suites fail to expose their errors [5]. Frontier models perform 3× better on SWE-Bench-Verified than on benchmarks built from training-cutoff-fresh PRs, suggesting heavy training-data overlap [7]. Public benchmarks tell you which agent wins on curated, generic tasks but do not tell you which agent works on the codebase you actually maintain [7]. Recent research argues those benchmarks are increasingly compromised [7]. Saving SWE-Bench suggests public benchmarks overestimate agent capability by 20–50% [7].

## Sources

[1] UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench  
    https://doi.org/10.18653/v1/2025.acl-long.189
[2] SWE-Explore: Benchmarking How Coding Agents Explore Repositories  
    https://arxiv.org/abs/2606.07297
[3] CUHK-Shenzhen-SE/UTBoost  
    https://github.com/CUHK-Shenzhen-SE/UTBoost
[4] Many SWE-bench-Passing PRs Would Not Be Merged into Main  
    https://dspace.mit.edu/handle/1721.1/176768
[5] SWE-ABS: Adversarial Benchmark Strengthening Exposes Inflated Success Rates on Test-based Benchmark  
    https://proceedings.mlr.press/v306/yu26b.html
[6] coreyyangsmith/swe-bench-prs  
    https://github.com/coreyyangsmith/swe-bench-prs
[7] HumphreySun98/repoagentbench  
    https://github.com/HumphreySun98/repoagentbench
[8] Cashcoin123/Cashcoin123  
    https://github.com/Cashcoin123/Cashcoin123
