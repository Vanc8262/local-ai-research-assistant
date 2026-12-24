# What does pandas 2.0 add with its PyArrow-backed data types?

Pandas 2.0 introduces official support for PyArrow-backed data types as an alternative to the traditional NumPy-backed storage [1, 4]. These data types can be utilized by explicitly specifying a column's dtype using the `"[pyarrow]"` suffix (such as `"int64[pyarrow]"` or `"string[pyarrow]"`) or by using `pd.ArrowDtype` [1]. Alternatively, users can leverage the `dtype_backend="pyarrow"` keyword argument in various I/O and conversion functions [1, 5], or set it globally [11].

The key additions and improvements brought by PyArrow-backed data types in pandas 2.0 include:

* **Enhanced Support for Non-Numeric and Complex Data Types:** NumPy was originally built primarily for scientific and numerical data, making it less efficient for other formats [2, 4, 12]. PyArrow introduces robust, native support for data types outside the numerical scope, including strings, dates and times (with various precisions), durations, binary data, decimals, lists, and maps [2, 9, 11, 12].
* **Significant Performance and Memory Improvements for Strings:** Operating on string columns sees vast improvements [1, 3].
* **Native Nullable Semantics:** PyArrow allows pandas to handle missing values consistently across all data types using a native implementation, eliminating the need to coerce integer columns containing missing values into floating-point types [2, 4, 7, 11]. For instance, a nullable integer column can maintain its integer representation while properly displaying missing values as `<NA>` rather than `NaN` [11].
* **Broader Compute Function Integration and Reduced Warnings:** Building on experimental features from version 1.5, pandas 2.0 (with a minimum PyArrow requirement of version 7.0) can utilize underlying PyArrow compute functions across many more methods [1]. This significantly boosts performance and removes many of the `PerformanceWarnings` that previously occurred when operations fell back to NumPy [1].
* **Optimized Storage Efficiency:** PyArrow data types are generally more compact and structured with performance in mind; for example, Arrow's boolean type uses 1 bit per value compared to NumPy's 8 bits, lowering memory overhead for large-scale datasets [11, 12].

## Sources

[1] Welcoming pandas 2.0 | Patrick Hoefler  
    https://phofl.github.io/pandas-20.html
[2] Pandas 2.0: A Game-Changer for Data Scientists? | Towards Data Science  
    https://towardsdatascience.com/pandas-2-0-a-game-changer-for-data-scientists-3cd281fcc4b4
[3] Pandas 2.0 guide: everything you need to know for seamless upgrading and adaptation | Shakudo Blog  
    https://www.shakudo.io/blog/pandas-2-upgrade-and-adapt-guide
[4] Eidos Blog - 5 things you should know about pandas 2.0  
    https://www.eidos.ai/blog-posts/5-things-you-should-know-about-pandas-2-0
[5] Medium  
    https://medium.com/@HeCanThink/pandas-2-0-review-modern-more-faster-efficient-and-forward-looking-pandas-b2967a0d7e51
[6] pandas 2.0 Features Cheat Sheet | IT Flashcards  
    https://www.itflashcards.com/cheatsheets/pandas/2.0
[7] Pandas 2.x: Copy-on-Write, PyArrow Backend, and What Changed | Pristren Blog  
    https://pristren.com/blog/pandas-20-copy-on-write
[8] Pandas 2.0 guide: everything you need to know for seamless upgrading and adaptation | Shakudo Blog  
    https://www.shakudo.io/blog/pandas-2-upgrade-and-adapt-guide
[9] Medium  
    https://medium.com/data-science/pandas-2-0-a-game-changer-for-data-scientists-3cd281fcc4b4
[10] Pandas 2.0 and its Ecosystem (Arrow, Polars, DuckDB) | ssp.sh  
    https://www.ssp.sh/blog/pandas-2-0-ecosystem-arrow-polars-duckdb
[11] Medium  
    https://medium.com/artificial-corner/pandas-2-0-a-faster-version-of-pandas-with-apache-arrow-backend-57d13b838a97
[12] pandas 2.0 and the Arrow revolution (part I)  
    https://datapythonista.me/blog/pandas-20-and-the-arrow-revolution-part-i
