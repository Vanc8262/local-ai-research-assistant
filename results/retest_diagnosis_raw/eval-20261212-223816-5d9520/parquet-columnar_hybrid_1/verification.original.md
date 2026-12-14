# Citation check

- Claims: 14
- Citation coverage: 93% (1 uncited)
- Citation accuracy: 100% (13 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0)
- Result: fails (1 uncited)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **uncited** Analytics queries typically run significantly faster on Apache Parquet files than on CSV files due to several core architectural advantages of columnar storage and file organization: 
- **supported** (1 of 2 sources) Columnar Storage and Projection Efficiency: CSV is a row-oriented text format where data is stored row by row . [12][20]
  - [12] unsupported. The source describes Parquet as columnar but does not explicitly state that CSV is row-oriented.
  - [20] supported. The source explicitly states that CSV files store data row by row.
- **supported** (2 of 3 sources) Consequently, to answer a query that only touches a few fields out of a wide table, a query engine reading a CSV file must scan and parse every single row and column, resulting in massive I/O overhead . [1][3][16]
  - [1] supported. The source explicitly states that Parquet avoids scanning every row and field, implying CSV must do so.
  - [3] unsupported. The passages explain why Parquet is efficient (columnar storage and skipping columns) but do not explicitly state that CSV must scan and parse every single row and column.
  - [16] supported. The passage explains that in row-oriented storage like CSV, even when only specific columns are required, the engine must access and read every row, causing I/O overhead.
- **supported** (1 of 4 sources) When an analytical query requests specific columns, the Parquet reader can pull only those required column chunks and completely ignore the rest, reducing disk and network I/O by 80% to 95% . [1][3][9][21]
  - [1] unsupported. missing: 80%, 95%. The source mentions a cost reduction of 30% to 90% but does not specify an 80% to 95% reduction in disk and network I/O.
  - [3] partial. missing: 80%, 95%. The passages confirm that Parquet readers pull only required columns but do not provide the specific quantitative reduction of 80% to 95% in I/O.
  - [9] supported. The table explicitly states that reading only requested columns results in an 80% - 95% reduction in disk/network I/O.
  - [21] partial. missing: 80%, 95%. The source confirms that Parquet allows reading only required column chunks, but it does not provide the specific I/O reduction percentages (80% to 95%).
