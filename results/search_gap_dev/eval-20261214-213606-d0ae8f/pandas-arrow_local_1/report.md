# What does pandas 2.0 add with its PyArrow-backed data types?

Pandas 2.0 introduces the option to use PyArrow as the backend rather than NumPy [1]. Pandas can utilize PyArrow to extend functionality and improve the performance of various APIs [2]. These improvements include more extensive data types compared to NumPy [2]. The framework offers performant IO reader integration [2]. It facilitates interoperability with other dataframe libraries based on the Apache Arrow specification, such as polars and cuDF [2]. Data Structure Integration allows a Series, Index, or the columns of a DataFrame to be directly backed by a pyarrow.ChunkedArray which is similar to a NumPy array [2]. To construct these from the main pandas data structures, you can pass in a string of the type followed by [pyarrow], e.g [2]. "int64[pyarrow]" into the dtype parameter [2]. Several non-IO reader functions can also use the dtype_backend argument to return PyArrow-backed data including to_numeric(), DataFrame.convert_dtypes(), and Series.convert_dtypes() [2]. A reader does not need to set engine="pyarrow" to necessarily return PyArrow-backed data; instead, it can return PyArrow-backed data by specifying the parameter dtype_backend="pyarrow" [4]. Reading also provides IO reading functionality that has been integrated into several pandas IO readers, allowing them to return PyArrow-backed data by specifying the parameter dtype_backend="pyarrow" [4]. PyArrow data structure integration is implemented through pandas' ExtensionArray interface [7]. Supported functionality exists where this interface is integrated within the pandas API [7]. This functionality is accelerated with PyArrow compute functions [7].

## Sources

[1] Pandas 2.0: PyArrow Backend Deep Dive | InsPyration Blog  
    https://www.inspyration.org/en/pandas-2-0-pyarrow/
[2] PyArrow Functionality — pandas 2.0.3 documentation  
    https://pandas.pydata.org/pandas-docs/version/2.0/user_guide/pyarrow.html
[3] How can I construct a DataFrame that uses the PyArrow backend directly ...  
    https://stackoverflow.com/questions/75939770/how-can-i-construct-a-dataframe-that-uses-the-pyarrow-backend-directly-i-e-wi
[4] PyArrow Functionality — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/docs/dev/user_guide/pyarrow.html
[5] Library 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Library_2.0
[6] Web 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Web_2.0
[7] PyArrow Functionality — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/pandas-docs/stable/dev/user_guide/pyarrow.html
[8] SAML 2.0  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/SAML_2.0
