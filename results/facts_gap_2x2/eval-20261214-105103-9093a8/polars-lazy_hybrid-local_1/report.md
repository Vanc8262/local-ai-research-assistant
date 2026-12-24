# How does Polars' lazy API differ from its eager API?

Based on the provided sources, Polars’ lazy API differs from its eager API in the following key ways:

* **Immediate vs. Deferred Evaluation:** In the eager API, expressions are evaluated immediately, producing results right after execution (similar to libraries like pandas) [2]. In contrast, lazy execution means that expressions are not evaluated immediately [2].
* **Execution Plans and Data Access:** When using the lazy API, a query plan is formed upon execution of a query, but the plan does not actually access or evaluate the underlying data right away [2].
* **Triggering Execution:** To actually execute a lazy query, the `.collect()` method must be called [2]. Once triggered, the lazy API executes the query in parallel across all available CPU cores [2].

## Sources

[1] api-evangelist/polars  
    https://github.com/api-evangelist/polars
[2] How to show full column width of a Polars dataframe?  
    https://stackoverflow.com/questions/75929721/how-to-show-full-column-width-of-a-polars-dataframe
[3] 13.1. Pandas/Polars Output for Transformers with set_output API#  
    http://127.0.0.1:8090/content/devdocs_en_scikit-learn_2026-10/modules/df_output_transform
[4] vivxk1/polarsphere-360-api  
    https://github.com/vivxk1/polarsphere-360-api
[5] Caractur/openFDA-Semaglutide-Pipeline  
    https://github.com/Caractur/openFDA-Semaglutide-Pipeline
[6] Nate158s/digital-marketing-  
    https://github.com/Nate158s/digital-marketing-
[7] jettbrains/-L-  
    https://github.com/jettbrains/-L-
[8] Syntactic category  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Syntactic_category
[9] Unsupervised Learning of Syntactic Structure with Invertible Neural Projections  
    http://arxiv.org/abs/1808.09111v1
[10] Different types of syntactic agreement recruit the same units within large language models  
    https://huggingface.co/papers/2512.03676
