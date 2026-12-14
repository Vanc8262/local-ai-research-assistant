# Why do analytics queries usually run faster on Apache Parquet files than on CSV files?

File and record formats are often treated as interchangeable substrates for analytics, yet query cost is strongly shaped by format-level mechanisms such as predicate pushdown, column projection, statistics, and parse overhead [5]. Sorted Parquet with 8 MB row-groups and ZSTD compressed ~23 MB at approximately 1% selectivity versus 0.77 GB for CSV and 2.35 GB for NDJSON [5]. In those same refreshed runs, sorted Parquet achieved a P95 latency of 2–3 ms versus 226–239 ms for CSV [5]. Traditional row-based storage requires reading all data from disk, parsing every row, and extracting only the desired field before discarding the rest [6]. Columnar byte savings are only realized as latency savings when the analytical engine has a native scanner with predicate pushdown support [5]. Loading benchmarks measure how faithfully a reader reproduces a file, not whether answers computed from it are right [2]. This study shows that a clean load is weak evidence of a correct answer [2]. File formats such as JSON, CSV, and binary formats are commonly ingested into the cloud [7].

## Sources

[1] Tools to perform SQL analytics on 350TB of csv data  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/9662/tools-to-perform-sql-analytics-on-350tb-of-csv-data
[2] Loaded But Wrong: Silent Analytical Errors in CSV Files That Load Successfully in Pandas, DuckDB and Polars  
    https://doi.org/10.14569/ijacsa.2026.0171176
[3] EliasLahham/Advanced-YouTube-Analytics  
    https://github.com/EliasLahham/Advanced-YouTube-Analytics
[4] SouravRoy-ETL/slothdb  
    https://github.com/SouravRoy-ETL/slothdb
[5] Measuring Format Effects on Scan Efficiency:A Minimal, Reproducible Methodology  
    https://ijisae.org/index.php/IJISAE/article/view/8485
[6] SabbellaLaharika/GPP-Task2-Build-a-Simple-Columnar-File-Format-from-Scratch  
    https://github.com/SabbellaLaharika/GPP-Task2-Build-a-Simple-Columnar-File-Format-from-Scratch
[7] FishStore: Faster Ingestion with Subset Hashing  
    https://doi.org/10.1145/3299869.3319896
[8] JosephItopa/file-compresser-converter  
    https://github.com/JosephItopa/file-compresser-converter
