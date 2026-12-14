# How does mutation testing judge the quality of a test suite?

Mutation testing is a white box testing process that analyzes the quality of test cases by making mutants of the original code and then by killing them [1]. In traditional software testing, mutation testing is a well-established technique for quality evaluation of test suites, which analyzes to what extent a test suite detects the injected faults [8].

The process involves automatically generating code mutants, running the test suite against each one, and calculating a mutation score [2]. This mutation score is the fraction of injected faults that the tests actually catch [2]. Mutation testing works by deliberately introducing bugs, such as changing `+` to `-`, or `>` to `>=`, and then checking whether the tests fail [2].

The mutation score judges the quality of the test suite in the following ways:
*   A high mutation score means the testing process is effective [2].
*   A low score indicates that the competence is fragile [2].
*   If a test suite passes despite a mutant, the tests are considered inadequate because they would miss that exact bug in production [2].
*   It reveals the difference between "100% line coverage" and "100% fault detection" [2].

## Sources

[1] Analyzing test case quality with mutation testing approach  
    https://doi.org/10.1109/sai.2015.7237249
[2] SuperInstance/test-mutator  
    https://github.com/SuperInstance/test-mutator
[3] quark-sri/qestack  
    https://github.com/quark-sri/qestack
[4] robertfeldt/CodeTracer.jl  
    https://github.com/robertfeldt/CodeTracer.jl
[5] Who Judges the Judge: An Empirical Study on Online Judge Tests  
    https://doi.org/10.1145/3597926.3598060
[6] csmoya/open-harness-code  
    https://github.com/csmoya/open-harness-code
[7] Higher Order Mutation Testing  
    https://doi.org/10.1016/j.infsof.2009.04.016
[8] DeepMutation: Mutation Testing of Deep Learning Systems  
    https://doi.org/10.1109/issre.2018.00021
