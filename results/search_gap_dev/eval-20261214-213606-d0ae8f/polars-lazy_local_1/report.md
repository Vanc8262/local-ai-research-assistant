# How does Polars' lazy API differ from its eager API?

Polars supports two modes of operation: lazy and eager [1]. In the eager API, the query is executed immediately [1]. In the lazy API, the query is only evaluated once it is collected [1]. Deferring the execution to the last minute can have significant performance advantages and is why the lazy API is preferred in most cases [1]. In the eager API, operations execute immediately and produce results right away, similar to how pandas works [2]. In the lazy API, a plan is formed upon execution of a query, but the plan does not actually access the data until the collect method is called to execute the query [4]. Lazy execution means that an expression is not immediately evaluated [4]. Eager execution is simple to debug because you can inspect results immediately [2]. Lazy can reorder operations while eager cannot [2]. Lazy uses less memory for large data whereas eager loads everything [2]. When using the lazy API, predicate pushdown applies filters as early as possible [1]. Both APIs support method chaining [2]. The lazy API should be preferred unless you are interested in intermediate results or are doing exploratory analysis [1]. Use the eager API when exploring data interactively or when your dataset is small enough to fit in memory [2]. Use the lazy API for large datasets and complex pipelines [2]. Chaining many .collect() calls defeats lazy optimization [2]. Debugging lazy queries can be tricky and may require using methods like .explain() or .show_graph() [2]. For those cases where the Python language itself prescribes that a specific type must be returned, it is not possible to return a lazy/delayed kind of object to avoid computing a value [6]. Each implementation has only two choices when one of these methods is called: compute a value of the required type or raise an exception [6]. A common code construct where this happens is conditional logic [6].

## Sources

[1] Lazy API - Polars user guide  
    https://docs.pola.rs/user-guide/concepts/lazy-api/
[2] Polars Lazy vs Eager API: When to Use - PyTutorial  
    https://pytutorial.com/polars-lazy-vs-eager-api-when-to-use/
[3] Lazy - Polars user guide - GitHub Pages  
    https://docs.pola.rs/user-guide/lazy/
[4] How to show full column width of a Polars dataframe?  
    https://stackoverflow.com/questions/75929721/how-to-show-full-column-width-of-a-polars-dataframe
[5] api-evangelist/polars  
    https://github.com/api-evangelist/polars
[6] Lazy vs. eager execution — Python array API standard 2023.12 doc…  
    https://data-apis.org/array-api/latest/design_topics/lazy_eager.html
[7] GPU virtualization  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GPU_virtualization
[8] questions/tagged/gpu_page=10  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/tagged/gpu_page%3D10
