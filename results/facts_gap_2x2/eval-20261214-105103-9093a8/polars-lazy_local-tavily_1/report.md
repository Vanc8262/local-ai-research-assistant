# How does Polars' lazy API differ from its eager API?

In Polars, the Eager API executes queries immediately, whereas the Lazy API defers execution until an action like `.collect()` is called [2]. The Eager API processes data step-by-step, returning a new DataFrame after every method call, while the Lazy API records operations as nodes in a query plan without touching the data until explicitly requested [3]. Specifically, in Eager mode, operations like `pl.read_csv()` load data into RAM immediately, and subsequent filters create new DataFrames in memory at each step [5]. Conversely, in Lazy mode, scanning a file (e.g., `pl.scan_csv()`) loads no data initially, and filtering operations do not consume memory until the final `.collect()` call triggers execution of the optimized plan [5].

The Lazy API constructs a logical plan—a tree structure or directed acyclic graph (DAG)—representing the sequence of operations before any computation occurs [11]. Because execution is postponed, Polars can inspect, optimize, and streamline the entire pipeline before running a single row through memory [6]. This optimization includes predicate pushdown, where filters are applied as early as possible to reduce data flow, and projection pushdown, which eliminates the need to load unused columns [2]. The optimizer may also reorder operations, such as performing selection and filtering before a join, thereby reducing the amount of work done compared to an eager API that would process larger intermediate tables [11].

Regarding memory usage, the Eager API incurs peak RAM proportional to the product of rows and intermediates created at each step ($O(n \times \# \text{intermediates})$) [17]. In contrast, the Lazy API reduces memory footprint by avoiding intermediate allocations, resulting in a cost proportional to the chunk size times the number of operators plus the final result size [17]. Consequently, Lazy mode allows handling datasets larger than available RAM by only loading the necessary data during the final execution phase [5]. While the Eager API offers simple, intuitive debugging with immediate feedback ("what you see is what you get"), the Lazy API requires viewing the execution plan to understand behavior but provides significant performance advantages for large datasets and complex pipelines [14].

Finally, the Lazy API operates declaratively, meaning users define *what* they want to compute rather than *how*, leaving the specific calculation order to the engine [1]. This approach supports global optimizations like operator fusion and reordering, which are not possible in the imperative, line-by-line execution of the Eager API [13]. Although the Lazy API supports a subset of the Eager API features and is preferred for production pipelines, the Eager API remains suitable for interactive data exploration and small datasets where immediate results aid in debugging [2].

## Sources

[1] Polars Rust 第 8 课：Lazy API 进阶、性能优化-腾讯云开发者社区-腾讯云  
    https://cloud.tencent.com/developer/article/2659227
[2] Lets get lazy with Polars - by Prashanth Xavier  
    https://urbandataengineer.substack.com/p/lets-get-lazy-with-polars
[3] 4 Lazy API – A tidyverse user's guide to polars library  
    https://chuvanan.github.io/cookbook-python-polars/lazy_execution.html
[4] Polars LazyFrame Query Optimization  
    https://pytutorial.com/polars-lazyframe-query-optimization
[5] Polars Lazy API: collect(), fetch(), and describe_plan() - Python Pro Hub  
    https://pythonprohub.com/data-science/polars-lazy-api-collect-fetch-guide
[6] Medium  
    https://dean-joseph-murphy.medium.com/eager-mode-versus-lazy-mode-for-polars-1829da92b113
[7] Optimizations · Hugging Face  
    https://huggingface.co/docs/hub/datasets-polars-optimizations
[8] hub-docs/docs/hub/datasets-polars-optimizations.md at main · huggingface/hub-docs · GitHub  
    https://github.com/huggingface/hub-docs/blob/main/docs/hub/datasets-polars-optimizations.md
[9] Introduction to Polars.NET | Polars.NET  
    https://errorlsc.github.io/Polars.NET/articles/intro
[10] Polars DataFrame Library Overview  
    https://www.emergentmind.com/topics/polars-dataframe-library
[11] polars_lazy - Rust  
    https://docs.pola.rs/api/rust/dev/polars_lazy/index.html
[12] polars-lazy — Rust database // Lib.rs  
    https://lib.rs/crates/polars-lazy
[13] Polars and Lazy Query Engines, Explained | Quant Memo  
    https://quantmemo.com/concepts/polars-and-lazy-query-engines
[14] Python • Basic transforms • Polars lazy API • Palantir  
    https://palantir.com/docs/foundry/transforms-python/polars-lazy
[15] Polars supports lazy evaluation to optimize query execution. Explain how query optimization works under the hood in Polars' lazy API. | SuperDataScience  
    https://community.superdatascience.com/c/ds-question/question-of-the-week-week-35
[17] Polars DataFrame Library Overview  
    https://www.emergentmind.com/topics/polars-dataframe-library
[19] Optimize polars performance - Polars R Package  
    https://pola-rs.github.io/r-polars/vignettes/performance.html
[20] Weighing Polars speed on large datasets against Pandas familiarity to guide migration decisions - DEV Community  
    https://dev.to/romdevin/weighing-polars-speed-on-large-datasets-against-pandas-familiarity-to-guide-migration-decisions-3p9h
[21] Lazy Evaluation in Polars vs Immediate Execution in Pandas — Why It Changes Everything | CodeCraftPython  
    https://www.codecraftpython.com/en/blog/lazy-evaluation-in-polars-vs-immediate-execution-in-pandas
