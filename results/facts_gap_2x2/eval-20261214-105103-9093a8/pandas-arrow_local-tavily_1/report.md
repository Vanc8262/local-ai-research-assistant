# What does pandas 2.0 add with its PyArrow-backed data types?

Pandas 2.0 introduces PyArrow-backed DataFrames that utilize extension arrays to provide significant improvements over the previous NumPy object representation, particularly for string columns [1]. Users can now create columns with any PyArrow dtype and/or use PyArrow nullable semantics, which come out of the box when using PyArrow dtypes [1]. A PyArrow-backed column can be requested specifically by casting to or specifying a column's dtype as `f"{dtype}[pyarrow]"`, such as `"int64[pyarrow]"` for an integer column [1]. Alternatively, a PyArrow dtype can be created through the `pd.ArrowDtype(pa.int64)` method [1]. With pandas 2.0 and an increased minimum version of PyArrow (7.0), the library can now utilize corresponding PyArrow compute functions in many more methods, which improves performance significantly and gets rid of many `PerformanceWarnings` that were raised before when falling back to NumPy [1]. Similarly to the nullable dtypes, most I/O methods can return PyArrow-backed DataFrames through the keyword `dtype_backend="pyarrow"` [1].

Pandas 2.0 restructured the library's memory model after nearly a decade of NumPy-only internals, replacing NumPy arrays for string and nullable numeric storage with a PyArrow backend [3]. Strings store as dictionary-encoded Arrow arrays, which results in 3–8× less memory than Python object arrays [3]. The PyArrow backend provides native null support without sentinel NaN values [3]. Columns backed by PyArrow arrays instead of NumPy allow for storing strings as dictionary-encoded or contiguous byte arrays with 4–8 bytes of overhead per entry [3]. Apache Arrow offers broader and better support for data types compared to NumPy, including improved support for dates and times with different precision and sizes [5]. The boolean type in Arrow uses a single bit per value, consuming one eighth of the memory required by the 8-bit boolean type in NumPy [4]. It also supports other types like decimals, binary data, and complex types such as lists [4]. As of pandas 2.0, all I/O readers have the option to return PyArrow-backed data types, and many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data, notably string and datetime types [25]. Advantages include consistent `NA` support for all data types and broader support for data types such as decimal, date, and nested types [13].

To use PyArrow-backed data, users can set the `dtype_backend` parameter to "pyarrow" in I/O operators that support creating Arrow-backed data [4]. When this option is set to "pyarrow", these functions will return pyarrow-backed nullable `ArrowDtype` DataFrames [7]. The change of the Arrow type results in an extension of the type pyarrow, chosen to avoid breaking changes to existing code [15]. Using the new backend makes reading data nearly 35x faster in some cases [6]. Without the `pyarrow` backend, each column/feature is stored as its own unique data type, whereas with `pyarrow`, all features use the Arrow dtypes [6]. Arrow has more and better support for data types needed outside of a numerical scope, such as dates, times, duration, binary, decimals, lists, and maps [6]. By using Arrow, pandas can rely on a standard method for handling missing values that is consistent across all data types, without having to create separate solutions for each type [10]. Since pandas 2.0.0, many methods now utilize PyArrow compute functions to accelerate PyArrow-backed data in pandas, notably string and datetime types [26]. The integration with Apache Arrow brings enhanced support for string, date, and categorical data types, along with improved internal memory management [7]. These updates boost performance and reduce memory overhead, making it easier to work with large-scale datasets [7]. When creating the DataFrame, setting the `dtype_backend` parameter to "pyarrow" requests a PyArrow-backed DataFrame, which is especially beneficial for string columns [18]. PyArrow arrays have a `string` datatype that is far faster and more memory efficient than storing strings in `object` dtypes [22]. Historically, list and structs were represented as NumPy object dtype, but the Arrow dtype backend now enables tailored accessors for lists and structs, making working with these objects a lot easier [23].

## Sources

[1] Welcoming pandas 2.0 | Patrick Hoefler  
    https://phofl.github.io/pandas-20.html
[3] Pandas 2.x Performance Guide — Copy-on-Write, PyArrow Backends, and Memory Efficiency | datasops Blog  
    https://www.datasops.com/blog/pandas-2-performance
[4] pandas 2.0 and the Arrow revolution (part I)  
    https://datapythonista.me/blog/pandas-20-and-the-arrow-revolution-part-i
[5] pandas 2.0 and the Arrow revolution (part I)  
    https://datapythonista.me/blog/pandas-20-and-the-arrow-revolution-part-i.html
[6] Medium  
    https://medium.com/data-science/pandas-2-0-a-game-changer-for-data-scientists-3cd281fcc4b4
[7] Medium  
    https://medium.com/@HeCanThink/pandas-2-0-review-modern-more-faster-efficient-and-forward-looking-pandas-b2967a0d7e51
[8] pandas 2.0 Features Cheat Sheet | IT Flashcards  
    https://www.itflashcards.com/cheatsheets/pandas/2.0
[9] https://github.com/pandas-dev/pandas/pull/54104.diff  
    https://github.com/pandas-dev/pandas/pull/54104.diff
[10] Eidos Blog - 5 things you should know about pandas 2.0  
    https://www.eidos.ai/blog-posts/5-things-you-should-know-about-pandas-2-0
[11] LernerPython on Facebook: "Want PyArrow dtypes in your #Python #Pandas data frame? df = pd.read_csv(filename, dtype_backend='py…"  
    https://www.facebook.com/lernerpython/posts/want-pyarrow-dtypes-in-your-python-pandas-data-framedf-pdread_csvfilename-dtype_/1677961633967054
[13] PDEP-10: PyArrow as a required dependency for default string inference implementation — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/docs/dev/pdeps/0010-required-pyarrow-dependency.html
[14] Pandas 2.0 guide: everything you need to know for seamless upgrading and adaptation | Shakudo Blog  
    https://www.shakudo.io/blog/pandas-2-upgrade-and-adapt-guide
[15] Pandas 2.0 and its Ecosystem (Arrow, Polars, DuckDB) | ssp.sh  
    https://www.ssp.sh/blog/pandas-2-0-ecosystem-arrow-polars-duckdb
[16] Pandas 2.0 and its Ecosystem (Arrow, Polars, DuckDB) - HackMD  
    https://hackmd.io/UleLZN_QScmI7_ymEDFNpg
[17] Medium  
    https://medium.com/artificial-corner/pandas-2-0-a-faster-version-of-pandas-with-apache-arrow-backend-57d13b838a97
[18] Pandas 2.0 Guide: Everything You Need to Know for Seamless Upgrading and Adaptation | Shakudo  
    https://shakudo.io/blog/pandas-2-upgrade-and-adapt-guide
[19] PyArrow Functionality — pandas 2.0.3 documentation  
    https://pandas.pydata.org/pandas-docs/version/2.0.3/user_guide/pyarrow.html
[20] Pandas 2.x Performance Guide — Copy-on-Write, PyArrow Backends, and Memory Efficiency | datasops Blog  
    https://www.datasops.com/blog/pandas-2-performance
[21] PyArrow Functionality — pandas 2.0.3 documentation  
    https://pandas.pydata.org/pandas-docs/version/2.0/user_guide/pyarrow.html
[22] PyArrow: An Alternative to Numpy as Pandas Backend — Practical Data Science with Python  
    https://practicaldatascience.org/notebooks/class_3/week_2/50_pandas_pyarrow.html
[23] What's new in pandas 2.2 | Patrick Hoefler  
    https://phofl.github.io/pandas-whatsnew-22.html
[24] Pandas 2.0: A Game-Changer for Data Scientists? | Towards Data Science  
    https://towardsdatascience.com/pandas-2-0-a-game-changer-for-data-scientists-3cd281fcc4b4
[25] pandas - Python Data Analysis Library  
    https://pandas.pydata.org/pdeps/0010-required-pyarrow-dependency.html
[26] pandas - Python Data Analysis Library  
    https://pandas.pydata.org///pdeps/0010-required-pyarrow-dependency.html
[27] Pandas 2.0: New Features that You Must Know – Kanaries  
    https://docs.kanaries.net/topics/Pandas/pandas-2-0-new-features-guide
[28] 【重磅】Pandas 2.0发布！更快的速度更低的内存占用！-阿里云开发者社区  
    https://developer.aliyun.com/article/1219158
[29] Pandas 2.0 is Here (Coming Soon). Python Pandas 2.0 just got released and… | by Darshil Parmar | Medium  
    https://medium.com/@darshilp/pandas-2-0-is-here-427b026ab913
