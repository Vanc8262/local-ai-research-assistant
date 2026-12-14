# What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?

Based on the "Lost in the Middle" study, large language models (LLMs) exhibit a distinct "U-shaped" performance curve regarding where they make the best use of relevant information within a long input context [1], [5].

Specifically, the study found the following:
* **Best Performance at the Edges:** Model performance and accuracy are highest when the relevant information is placed at the very beginning (demonstrating a primacy bias) or at the very end (demonstrating a recency bias) of the input context [1], [6], [25].
* **Significant Degradation in the Middle:** Performance drops sharply and becomes severely underutilized when models must access or retrieve relevant information located in the middle of extended contexts [2], [9], [12]. In some instances, performance can even drop below a closed-book baseline when crucial text sits mid-prompt [25].
* **Persistence in Long-Context Models:** These positional limitations are not restricted to standard models; they persist even in models explicitly designed, trained, or built for long-context processing and larger window capacities [1], [2], [6].

## Sources

[1] Lost in the Middle: How Language Models Use Long Contexts | Papers | HyperAI  
    https://hyper.ai/en/papers/2307.03172
[2] Lost in the Middle: How Language Models Use Long Contexts | Zeuik's Claude Code Docs  
    https://zeuikli.github.io/cc-workspace-docs/research/papers/2026-05-12-lost-in-the-middle-2307-03172
[3] Lost in the Middle: How LLMs Use Long Contexts  
    https://arize.com/blog/lost-in-the-middle-how-language-models-use-long-contexts-paper-reading
[4] Brian Ho on Facebook: "# Lost in the Middle: How Language Models Use Long Contexts https://www.arxiv-vanity.com/papers/2307…"  
    https://www.facebook.com/groups/AIUGM/posts/3573925252888444
[5] Lost in the Middle: How Language Models Use Long Contexts | CenterConsulting  
    https://www.centerconsulting.com/ai-library/papers/lost-in-the-middle
[6] Lost in the Middle: How Language Models Use Long Contexts [Quick Review]  
    https://liner.com/review/lost-in-middle-how-language-models-use-long-contexts
[7] 【编译】迷失在中间：语言模型如何使用长上下文 Lost in the Middle: How Language Models Use Long Contexts | 第三大脑  
    https://temberature.github.io/post/c8tMLvMG7
[8] Position bias and "lost in the middle" | LLMVisibility.wiki  
    https://llmvisibility.wiki/position-bias
[9] Lost in the Middle: LMs and Long Contexts  
    https://www.emergentmind.com/articles/2307.03172
[10] Lost in the Middle: How Language Models Use Long  
    https://teapot123.github.io/files/CSE_5610_Fall25/Lecture_12_Long_Context.pdf
[11] How Language Models Use Long Contexts (Lost-in-the-Middle) | DAIR.AI Academy | DAIR.AI Academy  
    https://academy.dair.ai/papers/how-language-models-use-long-contexts-lost-in-the-middle
[12] Paper: Lost in the Middle: How Language Models Use Long Contexts  
    https://yijia.ws/papers/2026-09-02-067.html
[13] Paper page - Lost in the Middle: How Language Models Use Long Contexts  
    https://huggingface.co/papers/2307.03172
[14] Lost in the Middle: How Language Models Use Long Contexts — Context Bleed  
    https://contextbleed.com/research/lost-in-the-middle
[15] Lost in the Middle: How Language Models Use Long Contexts | by Andreas Stöckl | DataDrivenInvestor  
    https://medium.datadriveninvestor.com/lost-in-the-middle-how-language-models-use-long-contexts-9dd599d465be
[16] Why long-context LLMs get lost in the middle  
    https://vanleke.com/blog/2026-08-23-why-long-context-llms-get-lost-in-the-middle.html
[17] Liu: Lost in the middle: How language models use... - Google Scholar  
    https://scholar.google.com/scholar_lookup?title=Lost+in+the+middle%3A+how+language+models+use+long+contexts&author=N.+F.+Liu&publication_year=2024&journal=Transactions+of+the+Association+for+Computational+Linguistics&pages=157-173&doi=10.1162%2Ftacl_a_00638
[18] Lost in the Middle: How Language Models Use Long Contexts | Fairy Khimani  
    https://www.linkedin.com/posts/fairy-khimani_lost-in-the-middle-how-language-models-use-activity-7535221527621918720-ArZd
[19] Information overload: the challenges of expanding context windows in large language models | Samaya  
    https://samaya.ai/blog/information-overload-the-challenges-of-expanding-context-windows-in-large-language-models
[20] Lost in the Middle: LMs and Long Contexts  
    https://www.emergentmind.com/papers/2307.03172
[24] What is Lost in the Middle?  
    https://www.youtube.com/watch?v=qDfTO9i4iSg
[25] Lost in the Middle: How Language Models Use Long  
    https://teapot123.github.io/files/CSE_5610_Fall25/Lecture_12_Long_Context.pdf
[27] https://www.researchgate.net/publication/372162904_Lost_in_the_Middle_How_Language_Models_Use_Long_Contexts  
    https://www.researchgate.net/publication/372162904_Lost_in_the_Middle_How_Language_Models_Use_Long_Contexts
[28] Lost in the Middle: How Language Models Use Long Contexts | by Andreas Stöckl | DataDrivenInvestor  
    https://medium.datadriveninvestor.com/lost-in-the-middle-how-language-models-use-long-contexts-9dd599d465be
