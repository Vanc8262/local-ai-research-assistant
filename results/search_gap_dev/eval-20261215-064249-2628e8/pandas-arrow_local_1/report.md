# What does pandas 2.0 add with its PyArrow-backed data types?

In pandas 2.0, PyArrow-backed data types allow columns to be backed by PyArrow arrays instead of NumPy arrays [5]. Users can create these columns by specifying a dtype as `"int64[pyarrow]"` or by creating a `pd.ArrowDtype` object [1]. When using PyArrow dtypes, users can utilize PyArrow nullable semantics out of the box [1]. A PyArrow-backed column can be requested specifically by casting to or specifying a column's dtype as `"f"{dtype}[pyarrow]""`, such as `"int64[pyarrow]"` for an integer column [1]. Alternatively, a PyArrow dtype can be created through `import pandas as pd import pyarrow as pa dtype = pd.ArrowDtype(pa.int64)` [1]. With pandas 2.0 and an increased minimum version of PyArrow (7.0), pandas can now utilize corresponding PyArrow compute functions in many more methods [1]. This utilization improves performance significantly and gets rid of many `PerformanceWarnings` that were raised before when falling back to NumPy [1]. Similarly to nullable dtypes, most I/O methods can return PyArrow-backed DataFrames through the keyword `dtype_backend="pyarrow"` [1]. Before the 2.0 release, an Index only supported int64, float64, and uint64 dtypes, but this limitation is addressed with the new functionality [1]. Starting with version 1.5, Apache Arrow support for all data types was added to pandas though it was deemed experimental at the time [2]. In pandas 2.0, this support was made official, with the pyarrow backend providing substantial memory usage reduction and performance improvements when dealing with non-numeric data types [2]. This is especially true when compared to the numpy backend, which was not optimized for these types [2]. By using Arrow, pandas can rely on a standard method for handling missing values that is consistent across all data types, without having to create separate solutions for each type [2]. In Pandas 2.0, new options were added to specify the data type backend for the returned DataFrame [2]. By setting `dtype_backend` to `"numpy_nullable"`, a DataFrame backed by NumPy nullable dtypes will be returned, whereas setting it to `"pyarrow"` will return a pyarrow-backed nullable `ArrowDtype` DataFrame [2]. These options provide a more flexible and powerful way to work with missing values across all data types consistently [2]. The advantage of using nullable types is that it avoids cases or operations where None and NaN are treated differently [2]. Apache Arrow provides better support for data types such as strings and missing values, which were limitations in NumPy [3]. Pandas has been decoupling from its initial reliance on NumPy and gradually incorporating Apache Arrow as a backend for DataFrame and Series operations [3]. With the addition of Apache Arrow support for all data types in pandas 2.0, it marks a major milestone in the evolution of pandas [3]. Starting with version 1.5, Apache Arrow support for all data types was added to pandas (though it was deemed experimental at the time) [3]. In pandas 2.0, this support was made official, with the pyarrow backend providing substantial memory usage reduction and performance improvements when dealing with non-numeric data types [3]. This is especially true when compared to the numpy backend, which was not optimized for these types [3]. Pandas 2.0 introduces the option to use PyArrow as the backend rather than NumPy [4]. As of version 2.0, using it seems to require either calling one of the `pd.read_xxx()` methods with `type_backend='pyarrow'`, or else constructing a DataFrame that's NumPy-backed and then calling `.convert_dtypes` on it [4]. Columns backed by PyArrow arrays instead of NumPy store strings as dictionary-encoded Arrow arrays, consuming 3–8× less memory than Python object arrays [5]. Native null support is available without sentinel NaN values [5]. The pandas nullable types use a separate boolean mask array alongside the NumPy integer array, while the PyArrow-backed types use Arrow's native validity bitmap [5]. The Arrow approach is more memory efficient and integrates better with Parquet [5]. Using `dtype_backend='pyarrow'` eliminates float upcasting of nullable integers, reduces string column memory by 5–15×, and enables zero-copy data exchange with DuckDB, Apache Arrow Flight, and other Arrow-native consumers without intermediate conversion [5]. Strings store as dictionary-encoded Arrow arrays — 3–8× less memory than Python object arrays [5]. Native null support without sentinel NaN values is provided [5]. For I/O operators that support creating Arrow-backed data, the `dtype_backend='pyarrow'` parameter ensures that the DataFrame's internal data representation uses Apache Arrow's native types directly [9]. This not only offers further performance gains but dramatically reduces memory consumption, especially for string columns and columns with missing values, where Arrow's bit-packed booleans and variable-length strings are far more efficient [9]. Since pandas 2.0.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types [14]. Starting in pandas 3.0, the default type inferred for string data will be `ArrowDtype` with `pyarrow.string` instead of object [14]. Additionally, we will infer all dtypes that are listed below as well instead of storing as object [14]. A Series, Index, or the columns of a DataFrame can be directly backed by a `pyarrow.ChunkedArray` which is similar to a NumPy array [17]. To construct these from the main pandas data structures, you can pass in a string of the type followed by `[pyarrow]`, e.g., `"int64[pyarrow]"` into the dtype parameter [17]. Generally, operations on the data will behave similarly except `pd.StringDtype("pyarrow")` can return NumPy-backed nullable types while `pd.ArrowDtype(pa.string())` will return `ArrowDtype` [17]. The string alias `"string[pyarrow]"` maps to `pd.StringDtype("pyarrow")` which is not equivalent to specifying `dtype=pd.ArrowDtype(pa.string())` [17]. The reference guide contains a detailed description of the pandas API [16]. The user guide provides in-depth information on the key concepts of pandas with useful background information and explanation [16]. The API reference contains a detailed description of the pandas API [16]. The reference describes how the methods work and which parameters can be used [16]. It assumes that you have an understanding of the key concepts [16].

**Speed Improvements:**
Some examples show that read parquet (50Mb) takes 141 ms with NumPy versus 87 ms with Arrow (1.6x speedup) [6]. Mean (int64) takes 2.03 ms with NumPy versus 1.11 ms with Arrow (1.8x speedup) [6]. Mean (float64) takes 3.56 ms with NumPy versus 1.73 ms with Arrow (2.1x speedup) [6]. Endswith (string) takes 471 ms with NumPy versus 14.9 ms with Arrow (31.6x speedup) [6]. We can see how Arrow seems to be consistently faster [6]. And in the case of dealing with strings, the difference is huge, since NumPy is not really designed to work with strings (even if it can support them) [6]. The PyArrow backend provides a huge performance improvement [12]. PyArrow strings consume significantly less memory and provide a huge performance improvement [12]. The string based comparisons are significantly faster when performed on PyArrow strings [13]. Most string accessors should provide a huge performance improvement [13]. The combination of `PyArrow Engine` and `PyArrow Backend` shows the fastest speed [28]. Using `PyArrow Engine` also significantly speeds up data handling process [28]. Compared with Pandas default NumPy backend, PyArrow Engine, PyArrow Backend, both PyArrow Engine and PyArrow Backend, it shows that using combination of `PyArrow Engine` and `PyArrow Backend` has the fastest speed [28].

**Memory Efficiency:**
PyArrow backed string columns consume up to 70% less memory compared to NumPy object columns [12]. An average Dask DataFrame with PyArrow strings consumes around 33-50% of the original memory compared to NumPy object [12]. This solves the biggest pain point for Dask users that is running out of memory when operating on large datasets [12]. PyArrow strings consume significantly less memory [13]. Another interesting observation is memory usage, it is reduced by roughly 50% compared to NumPy object dtype [13]. This not only offers further performance gains but dramatically reduces memory consumption, especially for string columns and columns with missing values, where Arrow's bit-packed booleans and variable-length strings are far more efficient [9]. Strings store as dictionary-encoded Arrow arrays — 3–8× less memory than Python object arrays [5].

**Missing Values Support:**
Apache Arrow provides better support for data types such as strings and missing values, which were limitations in NumPy [3]. By using Arrow, pandas can rely on a standard method for handling missing values that is consistent across all data types, without having to create separate solutions for each type [2]. Native null support without sentinel NaN values is provided [5]. The advantage of using nullable types is that it avoids cases or operations where None and NaN are treated differently [2]. The pandas nullable types use a separate boolean mask array alongside the NumPy integer array, while the PyArrow-backed types use Arrow's native validity bitmap [5]. The Arrow approach is more memory efficient and integrates better with Parquet [5]. In contrast, by using Arrow, pandas can deal with missing values without having to implement its own version for each data type [11]. Let's see the same example, but now using Arrow backed types [11]. `<NA>` is returned instead of NaN for missing values in integer columns [11].

**Interoperability:**
It enables efficient, high-performance interactions between different systems and programming languages [3]. PyArrow is the Python implementation of Apache Arrow and provides a set of APIs for working with Arrow data structures, as well as for reading and writing Arrow data from various data sources, such as CSV and Parquet [3]. Facilitate interoperability with other dataframe libraries based on the Apache Arrow specification (e.g., polars, cuDF) [8]. Arrow is also a program independent format [6]. Interoperability: Arrow provides a common data format that can be used across different programming languages and platforms, making it easier to share data between different systems [28]. Enables zero-copy data exchange with DuckDB, Apache Arrow Flight, and other Arrow-native consumers without intermediate conversion [5].

## Sources

[1] Welcoming pandas 2.0 | Patrick Hoefler  
    https://phofl.github.io/pandas-20.html
[2] Eidos Blog - 5 things you should know about pandas 2.0  
    https://www.eidos.ai/blog-posts/5-things-you-should-know-about-pandas-2-0
[3] Eidos Blog - 5 things you should know about pandas 2.0  
    https://www.eidos.ai/blog-posts/5-things-you-should-know-about-pandas-2-0
[4] How can I construct a DataFrame that uses the PyArrow backend directly ...  
    https://stackoverflow.com/questions/75939770/how-can-i-construct-a-dataframe-that-uses-the-pyarrow-backend-directly-i-e-wi
[5] Pandas 2.x Performance Guide — Copy-on-Write, PyArrow Backends, and Memory Efficiency | datasops Blog  
    https://www.datasops.com/blog/pandas-2-performance
[6] pandas 2.0 and the Arrow revolution (part I)  
    https://datapythonista.me/blog/pandas-20-and-the-arrow-revolution-part-i.html
[7] pandas 2.0 and the Arrow revolution (part I)  
    https://datapythonista.me/blog/pandas-20-and-the-arrow-revolution-part-i
[8] PyArrow Functionality — pandas 2.0.3 documentation  
    https://pandas.pydata.org/pandas-docs/version/2.0/user_guide/pyarrow.html
[9] Python Data Processing 2026: Deep Dive into Pandas, Polars, and DuckDB - DEV Community  
    https://dev.to/dataformathub/python-data-processing-2026-deep-dive-into-pandas-polars-and-duckdb-2c1
[10] Pandas 2.0: A Game-Changer for Data Scientists? | Towards Data Science  
    https://towardsdatascience.com/pandas-2-0-a-game-changer-for-data-scientists-3cd281fcc4b4
[11] Medium  
    https://medium.com/artificial-corner/pandas-2-0-a-faster-version-of-pandas-with-apache-arrow-backend-57d13b838a97
[12] Utilizing PyArrow to improve pandas and Dask workflows — Coiled documentation  
    https://docs.coiled.io/blog/pyarrow-in-pandas-and-dask.html
[13] Utilizing PyArrow to improve pandas and Dask workflows | Patrick Hoefler  
    https://phofl.github.io/pyarrow-pandas-dask.html
[14] pandas - Python Data Analysis Library  
    https://pandas.pydata.org///pdeps/0010-required-pyarrow-dependency.html
[15] pandas - Python Data Analysis Library  
    https://pandas.pydata.org/pdeps/0010-required-pyarrow-dependency.html
[16] pandas documentation — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/docs/dev/
[17] PyArrow Functionality — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/docs/dev/user_guide/pyarrow.html
[18] Library 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Library_2.0
[19] Web 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Web_2.0
[20] SAML 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/SAML_2.0
[21] Memory Sandbox 2.0: A Framework for Enabling HBM2e vs HBM2 Performance ...  
    https://dl.acm.org/doi/10.1145/3767110.3767114
[22] VBench-2.0: Advancing Video Generation Benchmark Suite for Intrinsic Faithfulness  
    http://arxiv.org/abs/2503.21755
[23] JalaalW/JalaalStorageAccountAzureLab  
    https://github.com/JalaalW/JalaalStorageAccountAzureLab
[24] Getting the Best Performance on MLPerf Inference 2.0  
    https://developer.nvidia.com/blog/getting-the-best-performance-on-mlperf-inference-2-0/
[25] Terminal-Bench 2.0: The AI Agent Benchmark That Actually Matters  
    https://explainx.ai/blog/terminal-bench-2-0-ai-agent-benchmark-evaluation
[26] TGB 2.0: A Benchmark for Learning on Temporal Knowledge Graphs and Heterogeneous Graphs  
    https://doi.org/10.52202/079017-4450
[27] lo2cin4/lo2cin4bt-2.0-beta  
    https://github.com/lo2cin4/lo2cin4bt-2.0-beta
[28] How to Easily Use Pandas 2.0 for Large Data - Deepsim Insights  
    https://insights.deepsim.ca/pandas-2-large-data
