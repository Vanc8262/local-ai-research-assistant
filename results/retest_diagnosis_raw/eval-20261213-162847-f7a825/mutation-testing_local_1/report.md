# How does mutation testing judge the quality of a test suite?

Mutation testing is a white box testing process used to evaluate the quality of existing software tests [1], [2]. The process involves making small changes to the program being tested, where each changed version is known as a mutant [2]. To judge the test suite's quality, the process analyzes test cases by creating mutants of the original code and then "killing" them [1]. A test is said to detect or reject a mutant upon test failure, which indicates that the test successfully discerned that the mutant's behavior differs from the original code's behavior [2]. The rejection of a mutant is called "killing the mutant" [2].

The quality of a test suite is measured by the percentage of mutants that are killed [2]. In the context of software development, the concept of "strong mutation testing" is more powerful because it ensures the test suite can catch problems [2]. Additionally, a "mutation score" is utilized in quality gates to help harden tests [4].

## Sources

[1] Analyzing test case quality with mutation testing approach  
    https://doi.org/10.1109/sai.2015.7237249
[2] Mutation testing  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Mutation_testing
[3] LZBiala/agent-mutation-lab  
    https://github.com/LZBiala/agent-mutation-lab
[4] quark-sri/qestack  
    https://github.com/quark-sri/qestack
[5] questions/tagged/fishers-exact-test_page=5  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/tagged/fishers-exact-test_page%3D5
[6] How does mutation affect transcription? | Socratic  
    https://socratic.org/answers/106842
[7] Hyperkalemic periodic paralysis (equine)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Hyperkalemic_periodic_paralysis_(equine)
[8] Who Judges the Judge: An Empirical Study on Online Judge Tests  
    https://doi.org/10.1145/3597926.3598060
