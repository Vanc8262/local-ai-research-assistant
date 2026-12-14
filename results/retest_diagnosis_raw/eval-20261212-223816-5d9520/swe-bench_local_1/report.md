# What does the SWE-bench benchmark ask coding agents to do, and where do its tasks come from?

The SWE-bench benchmark is designed to evaluate repair systems using real issues mined from popular open-source Python repositories [4]. It assesses the ability of autonomous systems to solve software issues from GitHub repositories [3]. Specifically, the benchmark involves the issue-resolving task, where a model generates patches to fix real-world bugs [1].

The tasks for SWE-bench and its variants originate from various sources:
*   The initial release of SWE-bench-Live consists of 1,319 tasks derived from real GitHub issues created since 2024 [1].
*   SWE-Bench++ generates repository-level coding tasks from live GitHub pull requests [6].
*   SWE-bench M, a variant, features 617 task instances collected from 17 JavaScript libraries [3].
*   The submissions to SWE-Bench leaderboards often originate from industry, including small companies and large publicly traded companies [4].
*   SWE-Bench~5G collects task instances from three open-source 5G projects to investigate whether AI coding agents can resolve real-world bugs in 5G core network software [7].

## Sources

[1] SWE-bench Goes Live!  
    https://doi.org/10.52202/085713-4923
[2] SWE-bench Goes Live!  
    https://huggingface.co/papers/2505.23419
[3] SWE-bench Multimodal: Do AI Systems Generalize to Visual Software Domains?  
    https://huggingface.co/papers/2410.03859
[4] What’s in a Benchmark? The Case of SWE-Bench in Automated Program Repair  
    https://doi.org/10.1145/3786583.3786904
[5] Coding-Agent Benchmarks Should Match Their Users' Task Flows  
    http://arxiv.org/abs/2610.09633v2
[6] SWE-Bench++: A Framework for the Scalable Generation of Software Engineering Benchmarks from Open-Source Repositories  
    https://huggingface.co/papers/2512.17419
[7] SWE-Bench 5G: Benchmarking AI Coding Agents on Telecom Network Engineering Tasks  
    http://arxiv.org/abs/2604.26278v1
[8] Code Understanding is a Bottleneck for Coding Agents  
    https://huggingface.co/papers/2610.10610
