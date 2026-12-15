# How does Polars' lazy API differ from its eager API?

Polars supports two distinct modes of operation: the eager API and the lazy API [1]. In the eager API, a query is executed immediately when a method is called, returning intermediate results after each step [1]. Conversely, in the lazy API, the query is only evaluated once a specific action, such as `collect`, is invoked [1]. This deferral of execution until the final step provides significant performance advantages, making the lazy API preferred in most cases [1]. While the eager API executes operations right away, the lazy API waits until you explicitly call `collect()` to trigger execution [3].

The fundamental difference lies in how data is processed during these operations [5]. In contrast, the lazy API creates a `LazyFrame`, which represents a recipe or query plan rather than loading data [5]. When using the lazy API, methods like `.filter()` or `.select()` simply add another step to this plan without performing computation or using much memory [5]. The entire optimized plan is executed only when `.collect()` or `.sink_parquet()` is called [5].

Because the lazy API builds a complete logical plan before execution, the query planner can perform various optimizations that are not possible in the eager API [1]. These optimizations include predicate pushdown, where filters are applied as early as possible to reduce data read [2]. Projection pushdown also occurs, selecting only the needed columns to eliminate the need to load additional data [2]. Furthermore, the query optimizer can reorder operations, such as performing column selection and row filtering before a join, thereby reducing the amount of work done [9]. Implicit type casts may also be added to the plan to prevent type errors during execution [10].

The lazy API supports a subset of the operations available in the eager API [9]. It replaces the standard `DataFrame` with a `LazyFrame` to expose these lazy capabilities [9]. Most operations on a `LazyFrame` consume the current frame and return a new `LazyFrame` with an updated plan [9]. If a `LazyFrame` needs to be used multiple times, it should be cloned or cached beforehand [9]. The lazy API is particularly useful for large datasets that do not fit in memory, complex queries with multiple steps, repeated operations on the same data, and production pipelines [3]. For simple, one-off operations or interactive data exploration, the eager API remains suitable [3].

## Sources

[1] Lazy API - Polars user guide  
    https://docs.pola.rs/user-guide/concepts/lazy-api/
[2] Lets get lazy with Polars - by Prashanth Xavier  
    https://urbandataengineer.substack.com/p/lets-get-lazy-with-polars
[3] Polars LazyFrame Query Optimization  
    https://pytutorial.com/polars-lazyframe-query-optimization
[4] Polars Lazy vs Eager API: When to Use - PyTutorial  
    https://pytutorial.com/polars-lazy-vs-eager-api-when-to-use/
[5] Polars vs Pandas: Maximize Data Processing Speed with Lazy Evaluation  
    https://openillumi.com/en/en-polars-pandas-memory-efficiency-lazy
[6] Lazy - Polars user guide - GitHub Pages  
    https://docs.pola.rs/user-guide/lazy/
[7] Polars vs Pandas: Performance and Memory Benchmarks | Locionic  
    https://www.locionic.com/en/blog/polars-vs-pandas-python-performance
[8] polars_lazy - Rust  
    https://docs.rs/polars-lazy
[9] polars_lazy - Rust  
    https://docs.pola.rs/api/rust/dev/polars_lazy/index.html
[10] lib.rs - source  
    https://docs.pola.rs/api/rust/dev/src/polars_lazy/lib.rs.html
