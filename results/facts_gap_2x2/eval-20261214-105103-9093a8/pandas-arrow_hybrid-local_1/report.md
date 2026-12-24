# What does pandas 2.0 add with its PyArrow-backed data types?

Based on the provided sources, Pandas 2.0 introduces a new PyArrow backend [1] that extends functionality and improves the performance of various APIs [2]. Specifically, the PyArrow-backed data types add the following capabilities and features:

* **More extensive data types:** They provide a broader range of data types compared to standard NumPy [2].
* **Interoperability:** They make it easier to interoperate with other dataframe libraries that are based on the Apache Arrow specification, such as Polars and cuDF [2].
* **Performance changes:** Performance-wise, using the PyArrow backend results in significant speedups for string processing and null value handling, though it can be slower for numeric processing and aggregations compared to Pandas 1 [1].
* **Compute acceleration and integration:** PyArrow data structure integration is implemented via Pandas' `ExtensionArray` interface and is further accelerated through PyArrow compute functions [2].

## Sources

[1] PyCoder’s Weekly | Issue #573  
    https://pycoders.com/issues/573
[2] PyArrow Functionality — pandas 3.2.0.dev0 documentation  
    https://pandas.pydata.org/docs/dev/user_guide/pyarrow.html
[3] What kind of data does pandas handle? — pandas 2.0.0 documentati…  
    https://pandas.pydata.org/pandas-docs/version/2.0.0/getting_started/intro_tutorials/01_table_oriented.html
[4] What kind of data does pandas handle? — pandas 2.0.3 documentati…  
    https://pandas.pydata.org/pandas-docs/version/2.0/getting_started/intro_tutorials/01_table_oriented.html
[5] wesm/pandas2  
    https://github.com/wesm/pandas2
[6] Error installing scikit-fda in Github Codespace (fdasrsf build issue)  
    https://stackoverflow.com/questions/78395786/error-installing-scikit-fda-in-github-codespace-fdasrsf-build-issue
[7] moyix/panda  
    https://github.com/moyix/panda
[8] moyix/panda  
    https://github.com/moyix/panda
