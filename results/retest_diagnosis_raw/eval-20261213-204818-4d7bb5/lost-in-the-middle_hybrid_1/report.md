# What did the 'Lost in the Middle' study find about where in a long input LLMs make the best use of relevant information?

According to the "Lost in the Middle" study, large language models (LLMs) do not make uniform or robust use of information across extended input contexts [3, 10, 14]. Instead, when the position of relevant information is varied within a long prompt, model accuracy follows a distinct "U-shaped" performance curve [1, 5, 6].

Specifically, the study found the following regarding where LLMs make the best use of information:
* **The Beginning and End (Highest Performance):** Models make the best use of relevant information when it is placed at the very beginning of the input context (exhibiting a *primacy bias*) or at the very end of the input context (exhibiting a *recency bias*) [1, 5, 6].
* **The Middle (Significant Degradation):** Performance degrades substantially when models are required to access, retrieve, or reason over relevant information situated in the middle of long contexts [1, 3, 5]. In tasks like multi-document question answering and key-value retrieval, accuracy can drop sharply (with some architectures seeing drops of 20% to 40%) when the crucial facts are buried in the center of the prompt [5, 10, 22].

Crucially, the study demonstrated that this limitation is not resolved simply by using models explicitly built or trained for long-context processing (such as extended-context versions of GPT-3.5 or Claude) [1, 4, 14]. Even with larger nominal context windows, these models still suffer from the same positional bias and U-shaped performance drop when information is placed in the middle [4, 7, 22].

## Sources

[1] Lost in the Middle: How Language Models Use Long Contexts [Quick Review]  
    https://liner.com/review/lost-in-middle-how-language-models-use-long-contexts
[2] Lost in the Middle: How LLMs Use Long Contexts  
    https://arize.com/blog/lost-in-the-middle-how-language-models-use-long-contexts-paper-reading
[3] Position bias and "lost in the middle" | LLMVisibility.wiki  
    https://llmvisibility.wiki/position-bias
[4] LLM Long Context Accuracy: What the Research Shows | Foundational  
    https://www.foundational.io/blog/research-lost-in-the-middle
[5] Lost-in-the-Middle: LLM Context Failure Mode | Inference Systems  
    https://inferensys.com/glossary/generative-engine-optimization/llm-context-window-optimization/lost-in-the-middle
[6] What Is the Lost in the Middle Problem in LLMs? | Tacnode Glossary  
    https://tacnode.io/glossary/lost-in-the-middle
[7] Lost in the Middle: How Language Models Use Long Contexts [Quick Review]  
    https://liner.com/review/lost-in-middle-how-language-models-use-long-contexts
[8] Lost in the Middle: How Language Models Use Long Contexts | Zeuik's Claude Code Docs  
    https://zeuikli.github.io/cc-workspace-docs/research/papers/2026-05-12-lost-in-the-middle-2307-03172
[9] Lost in the Middle: How Language Models Use Long Contexts | CenterConsulting  
    https://www.centerconsulting.com/ai-library/papers/lost-in-the-middle
[10] Lost in the Middle: How Language Models Use Long Contexts  
    https://cs.stanford.edu/~nfliu/papers/lost-in-the-middle.arxiv2023.pdf
[11] [2307.03172] Lost in the Middle: How Language Models Use Long Contexts  
    https://arxiv.org/abs/2307.03172
[12] Lost in the Middle: How Language Models Use Long  
    https://teapot123.github.io/files/CSE_5610_Fall25/Lecture_12_Long_Context.pdf
[13] Lost in the Middle: How Language Models Use Long Contexts | Zeuik's Claude Code Docs  
    https://zeuikli.github.io/cc-workspace-docs/research/papers/2026-05-12-lost-in-the-middle-2307-03172
[14] Lost in the middle, or just lost? Evaluating LLMs on information retrieval with long input contexts | Casual Inference  
    https://www.ycmak.net/how-lost-in-the-middle
[15] Lost in the Middle | GEO Glossary  
    https://aisearchglossary.com/terms/lost-in-the-middle
[16] Lost in the Middle: Positional Bias in LLMs  
    https://www.emergentmind.com/topics/lost-in-the-middle
[17] Lost in the Middle: Why AI Models Sometimes Forget What They Read in Long Contexts  
    https://www.linkedin.com/pulse/lost-middle-why-ai-models-sometimes-forget-what-read-long-saket-kumar-rlnkc
[18] AI with Sagar on Facebook: "This is known as the “Lost in the Middle” problem. Research has shown that LLMs often pay more atten…"  
    https://www.facebook.com/61595205569505/posts/this-is-known-as-the-lost-in-the-middle-problemresearch-has-shown-that-llms-ofte/122120039385506852
[19] 1 Introduction — Lost in the Middle: How Language Models Use Long Contexts — flashcards · learn.ifs.name  
    https://learn.ifs.name/d/liu2024/s/1-introduction
[20] Why AI Misreads The Middle Of Your Best Pages  
    https://www.searchenginejournal.com/why-ai-misreads-the-middle-of-your-best-pages/567486
[21] Lost in the Middle: Why AI Misses Facts in Long Prompts | LLMs Blog  
    https://www.llms.blog/posts/lost-in-the-middle-llm-long-context-explained
[22] Mitigate Lost-in-the-Middle in Long-Context LLMs | LLMs Blog  
    https://www.llms.blog/posts/context-structuring-and-attention-placement-in-long-context-llms-mitigating-position-bias-attention-dispersion-and-information-loss-in-production
[23] Lost in the Middle: How Language Models Use Long Contexts  
    https://cs.stanford.edu/~nfliu/papers/lost-in-the-middle.arxiv2023.pdf
[24] Lost in the Middle: How Language Models Use Long Contexts | Transactions of the Association for Computational Linguistics | MIT Press  
    https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630/Lost-in-the-Middle-How-Language-Models-Use-Long
[25] Lost in the Middle: How Language Models Use Long  
    https://teapot123.github.io/files/CSE_5610_Fall25/Lecture_12_Long_Context.pdf
[26] How Language Models Use Long Contexts (Lost-in-the-Middle) | DAIR.AI Academy | DAIR.AI Academy  
    https://academy.dair.ai/papers/how-language-models-use-long-contexts-lost-in-the-middle
[28] Paper page - Lost in the Middle: How Language Models Use Long Contexts  
    https://huggingface.co/papers/2307.03172
[29] Lost in the Middle: How Language Models Use Long Contexts | by Andreas Stöckl | DataDrivenInvestor  
    https://medium.datadriveninvestor.com/lost-in-the-middle-how-language-models-use-long-contexts-9dd599d465be
