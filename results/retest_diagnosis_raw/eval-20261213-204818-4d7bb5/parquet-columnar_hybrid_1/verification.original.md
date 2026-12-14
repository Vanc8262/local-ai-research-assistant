# Citation check

- Claims: 14
- Citation coverage: 93% (1 uncited)
- Citation accuracy: 100% (13 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 0 (decider errors: 0 of 31 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **uncited** Analytics queries usually run significantly faster on Apache Parquet files than on CSV files due to several key architectural differences in how the formats store, organize, and compress data: 
- **supported** (1 of 3 sources) Row-Based Storage: CSV is a row-based format, meaning data is stored sequentially line by line . [1][8][11]
  - [1] unsupported. The source states that CSV is a 'row-based text format' but does not define what that means or confirm that data is stored sequentially line by line.
  - [8] supported. The source explicitly states that CSV stores data row by row.
  - [11] unsupported. The source explicitly states that CSV stores data 'row by row' but does not describe this structure as 'sequentially line by line'.
- **supported** (3 of 4 sources) While CSV files remain useful for small datasets, human readability, and simple data interchange , these combined optimizations make Parquet 10 to 100 times faster for analytical workloads . [1][12][21][18]
  - [1] supported. The passage explicitly states that Parquet reads 10-100x faster for analytical queries while noting that CSV is preferred for small datasets, human readability, and simple data interchange.
  - [12] unsupported. missing: 100. The source mentions 'far more efficient' but does not provide the specific '10 to 100 times' speed increase figure found in the claim.
  - [21] supported. The source explicitly endorses using CSV for small, readable interchange and Parquet for analytics, citing a specific benchmark rule stating Parquet is 10–100× faster for analytics.
  - [18] supported. The passage explicitly states that Parquet is 10–100x faster for analytical queries while acknowledging CSV remains simpler and human-readable.
