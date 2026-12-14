# What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?

According to the "Lost in the Middle" study, language models make the best use of relevant information when it is placed at the very beginning (the start) or the very end (near the final tokens) of a long input context [1, 2, 4].

Specifically, the study found the following regarding information positioning in long contexts:
* **Optimal Performance at the Edges:** Model accuracy and retrieval performance are highest when the necessary information or key facts sit at the edges of the input prompt [1, 2, 3, 4]. This behavior is driven by a combination of primacy bias (favoring the first content) and recency bias (favoring the last content) [4, 7, 8, 14].
* **Degradation in the Middle:** When relevant information is buried in the middle of extended contexts, model performance and accuracy degrade significantly, often forming a distinct U-shaped performance curve [1, 2, 4, 7]. In some cases, performance when the answer is placed in the middle drops below even the closed-book setting (where no documents are provided at all) [4, 7].
* **Persistence in Long-Context Models:** These limitations are not solved simply by larger context windows; the degradation in the middle occurs even in models that are explicitly designed and trained for long-context processing [1, 2, 3, 9].

## Sources

[1] What is Lost in the Middle?  
    https://www.youtube.com/watch?v=qDfTO9i4iSg
[2] Lost in the Middle: How Language Models Use Long Contexts | Zeuik's Claude Code Docs  
    https://zeuikli.github.io/cc-workspace-docs/research/papers/2026-05-12-lost-in-the-middle-2307-03172
[3] Please stop saying long context windows will replace RAG  
    https://www.kore.ai/blog/please-stop-saying-long-context-windows-will-replace-rag?utm_src=aihome.run
[4] Lost in the Middle: Why LLMs Ignore Mid-Context Info | MemX  
    https://memx.app/glossary/lost-in-the-middle
[5] Lost in the Middle: How LLMs Use Long Contexts  
    https://arize.com/blog/lost-in-the-middle-how-language-models-use-long-contexts-paper-reading
[6] Lost in the Middle: meaning and examples  
    https://tokalator.ai/dictionary/lost-in-the-middle
[7] Lost in the Middle: How Language Models Use Long Contexts | Transactions of the Association for Computational Linguistics | MIT Press  
    https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630
[8] Lost in the Middle: How Language Models Use Long Contexts [Quick Review]  
    https://liner.com/review/lost-in-middle-how-language-models-use-long-contexts
[9] Position bias and "lost in the middle" | LLMVisibility.wiki  
    https://llmvisibility.wiki/position-bias
[10] Lost in the Middle: How Language Models Use Long Contexts | CenterConsulting  
    https://www.centerconsulting.com/ai-library/papers/lost-in-the-middle
[11] Lost in the Middle: How Language Models Use Long Contexts - ACL Anthology  
    https://aclanthology.org/2024.tacl-1.9
[12] What is lost in the middle?  
    https://glossary.cloud/terms/lost-in-the-middle
[13] Lost in the Middle: How Language Models Use Long Contexts | Transactions of the Association for Computational Linguistics | MIT Press  
    https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630/Lost-in-the-Middle-How-Language-Models-Use-Long
[14] Lost in the Middle: LMs and Long Contexts  
    https://www.emergentmind.com/papers/2307.03172
[15] https://www.researchgate.net/publication/372162904_Lost_in_the_Middle_How_Language_Models_Use_Long_Contexts  
    https://www.researchgate.net/publication/372162904_Lost_in_the_Middle_How_Language_Models_Use_Long_Contexts
[16] Liu: Lost in the middle: How language models use... - Google Scholar  
    https://scholar.google.com/scholar_lookup?title=Lost+in+the+middle%3A+how+language+models+use+long+contexts&author=N.+F.+Liu&publication_year=2024&journal=Transactions+of+the+Association+for+Computational+Linguistics&pages=157-173&doi=10.1162%2Ftacl_a_00638
[17] [2307.03172] Lost in the Middle: How Language Models Use Long Contexts  
    https://arxiv.org/abs/2307.03172
