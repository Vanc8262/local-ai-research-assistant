# Why do analytics queries usually run faster on Apache Parquet files than on CSV files?

Analytics queries can run faster on Apache Parquet than on CSV files because of several architectural advantages and processing efficiencies:

*   Columnar formats allow subsequent analyses to exploit column pruning and vectorized scans, which reduces query time compared to re-parsing row-oriented text formats [8].
*   The design choices of columnar formats impact I/O overhead, CPU usage, and analytics queries [3].
*   Inefficient decompression in data lakes can make scans CPU-bound, thereby increasing query time and cost [5].
*   Benchmarking studies have evaluated the performance of various data formats, including CSV and Parquet, using tools such as PySpark and Pandas [2].
*   When comparing SQL query performance on CSV and Parquet datasets, it is necessary to note that `read_csv` and `read_parquet` have different parsing costs, meaning the comparison is not an apples-to-apples comparison of only the internal query operators [1].

## Sources

[1] work0077/Columnar-Query-Performance-Benchmark  
    https://github.com/work0077/Columnar-Query-Performance-Benchmark
[2] Eric-dev100/Trabalho-de-Analise-Comparativa-de-tipos-de-Arquivos  
    https://github.com/Eric-dev100/Trabalho-de-Analise-Comparativa-de-tipos-de-Arquivos
[3] High-Performance Data Storage: A Comparative Analysis of AVRO, Parquet, and ORC Formats in Modern Data Systems  
    https://doi.org/10.56472/25832646/jeta-v4i3p117
[4] SouravRoy-ETL/slothdb  
    https://github.com/SouravRoy-ETL/slothdb
[5] BtrBlocks: Efficient Columnar Compression for Data Lakes  
    https://doi.org/10.1145/3589263
[6] Publishing Financial Data in Multi‑Format Outputs: XML, JSON, CSV, APIs  
    https://doi.org/10.63282/3050-9416.ijaibdcms-v7i1p119
[7] JackyJoh/jackydb  
    https://github.com/JackyJoh/jackydb
[8] Columnar Packet Traces for Scalable Encrypted-Internet Measurement  
    https://doi.org/10.1109/wowmom69805.2026.00040
