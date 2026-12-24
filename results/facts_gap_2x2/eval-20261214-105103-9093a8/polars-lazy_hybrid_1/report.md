# How does Polars' lazy API differ from its eager API?

Polars provides two modes of operation: an **eager API** and a **lazy API** [1]. Their core differences lie in execution timing, memory handling, query optimization, and ideal use cases [1, 2, 7]:

### 1. Execution Timing and Behavior
* **Eager API:** Operations are executed immediately, step-by-step, as soon as each method or function is called [1, 5, 7]. Entry points typically include functions like `pl.read_csv()` or `pl.DataFrame` [2].
* **Lazy API:** Operations are deferred and not evaluated until explicitly triggered by calling an action method, such as `.collect()` [1, 2, 3]. Instead of computing intermediate data frames in real time, calling methods like `.filter()`, `.select()`, or `.group_by()` merely appends a node to a logical query plan (represented as a `LazyFrame`) [2, 5]. Entry points include functions like `pl.scan_csv()` or converting an existing data frame via `.lazy()` [2, 10].

### 2. Query Optimization
* **Eager API:** Executes code sequentially in the exact order written without global query optimization, though individual operations under the hood may sometimes utilize internal optimizations [1, 7].
* **Lazy API:** Allows Polars to inspect, streamline, and optimize the entire query plan before running a single row through memory [1, 5, 9].
  * **Predicate pushdown:** Applying filters as early as possible to minimize data flow [3, 6].
  * **Projection pushdown:** Eliminating the need to load unrequested columns or extra data from files [3, 7].
  * **Operation fusion:** Combining and simplifying operations (such as merging consecutive filters) [6, 7].

### 3. Memory Usage and Performance
* **Eager API:** Tends to have a higher memory footprint because every step materializes intermediate results and holds them in RAM (e.g., loading an entire 10GB dataset into memory before filtering it down) [4, 7]. This can be wasteful if it loads data or performs work that is ultimately unused [1].
* **Lazy API:** Highly memory-efficient and performant, making it the preferred mode for production pipelines and working with datasets larger than available RAM [1, 3, 4, 8]. Because execution is deferred and optimized, Polars only reads the exact rows and columns needed to satisfy the final query [4, 9].

### 4. Usability and Debugging
* **Eager API:** Straightforward, intuitive, and offers an interactive "what you see is what you get" experience [3, 7].

### Summary: When to Use Which
* **Use the Eager API** for exploratory work, interactive programming, data exploration, simple one-off operations, or when you need to inspect intermediate results and do not yet know what your query will look like [1, 3, 6, 7].
* **Use the Lazy API** for serious data work, production pipelines, handling large datasets, and scenarios where maximum performance and optimized resource consumption are required [1, 3, 6, 7].

## Sources

[1] Lazy API - Polars user guide  
    https://docs.pola.rs/user-guide/concepts/lazy-api
[2] 4 Lazy API – A tidyverse user's guide to polars library  
    https://chuvanan.github.io/cookbook-python-polars/lazy_execution.html
[3] Lets get lazy with Polars - by Prashanth Xavier  
    https://urbandataengineer.substack.com/p/lets-get-lazy-with-polars
[4] Polars Lazy API: collect(), fetch(), and describe_plan() - Python Pro Hub  
    https://pythonprohub.com/data-science/polars-lazy-api-collect-fetch-guide
[5] Medium  
    https://dean-joseph-murphy.medium.com/eager-mode-versus-lazy-mode-for-polars-1829da92b113
[6] Polars LazyFrame Query Optimization  
    https://pytutorial.com/polars-lazyframe-query-optimization
[7] Polars Rust 第 8 课：Lazy API 进阶、性能优化-腾讯云开发者社区-腾讯云  
    https://cloud.tencent.com/developer/article/2659227
[8] LazyFrame — Polars documentation  
    https://docs.pola.rs/api/python/stable/reference/lazyframe/index.html
[9] Coming from Pandas - Polars user guide  
    https://docs.pola.rs/user-guide/migration/pandas
[10] Usage - Polars user guide  
    https://docs.pola.rs/user-guide/lazy/using
[11] Pivots - Polars user guide  
    https://docs.pola.rs/user-guide/transformations/pivot
