# Why do analytics queries usually run faster on Apache Parquet files than on CSV files?

Analytics queries typically run significantly faster on Apache Parquet files than on CSV files due to several core architectural advantages of columnar storage and file organization: [9]

* **Columnar Storage and Projection Efficiency:** CSV is a row-oriented text format where data is stored row by row [12, 20]. Consequently, to answer a query that only touches a few fields out of a wide table, a query engine reading a CSV file must scan and parse every single row and column, resulting in massive I/O overhead [1, 3, 16]. In contrast, Apache Parquet is a columnar storage format that groups all values for a single column together on disk [3]. When an analytical query requests specific columns, the Parquet reader can pull only those required column chunks and completely ignore the rest, reducing disk and network I/O by 80% to 95% [1, 3, 9, 21].
* **Advanced Compression and Specialized Encodings:** Because CSV lacks built-in compression and stores heterogeneous data types together in rows, files grow much larger [2, 16, 20]. Parquet stores homogeneous data types together within columns, enabling specialized encodings like dictionary encoding and run-length encoding (RLE), alongside robust compression codecs [6, 16]. This allows Parquet files to be significantly smaller (often several times smaller than equivalent CSVs) [1, 2]. Smaller file sizes mean fewer bytes need to be transferred from disk during query execution [6, 8].
* **Predicate Pushdown and Data Skipping:** Parquet files store built-in metadata and statistics (such as minimum and maximum values for each column in every row group) within the file footer [4, 5, 22]. This structure enables features like *predicate pushdown* and *row-group skipping*, where the query engine evaluates filter conditions against the metadata and entirely bypasses or skips massive sections of the file that do not match the query criteria [4, 5, 7, 22]. CSV files generally lack these built-in optimizations, forcing engines to read entire files or unindexed structures [4, 15, 20].
* **CPU Cache Efficiency:** Storing contiguous arrays in a columnar format aligns better with CPU cache lines, leading to optimal processing efficiency during aggregation loops compared to row-based formats [9].

Benchmarks consistently reflect these performance differences: analytical workloads (such as DuckDB TPC-H benchmarks) run roughly 7 to 10 times faster on Parquet than on CSV, with complex joins and specific aggregations completing exponentially faster on Parquet [1, 2, 4].

## Sources

[1] Apache Parquet: Definition, History, and Parquet vs. CSV  
    https://www.komprise.com/glossary_terms/apache-parquet
[2] Parquet vs CSV: Key Differences & When to Use Each | Last9  
    https://last9.io/blog/parquet-vs-csv
[3] Apache Parquet Explained: What It Is, How It Works and File Format  
    https://www.latentview.com/glossary/apache-parquet
[4] Parquet vs CSV for Analytics: Size and Speed Benchmarked | Basekick Labs  
    https://basekick.net/blog/parquet-vs-csv
[5] Medium  
    https://medium.com/towards-data-engineering/what-are-parquet-files-how-they-work-and-why-theyre-faster-than-csv-31f79bb5dfe6
[6] Parquet vs. CSV: Columnar Advantages for Analytical Queries  
    https://grasp.study/courses/f4184898-bfe8-41e0-9bf6-422c4db08ba1/modules/f4a0895f-31d2-4ccd-b7ba-599e6b4532b4/lessons/911042d2-fbbf-4504-bdc7-dbd9be899f5a
[7] What Is Parquet? Apache Parquet File Format Guide  
    https://www.etl-tools.com/articles/what-is-parquet.html
[8] What Is a Parquet File? Key Things to Know | DataCamp  
    https://www.datacamp.com/vi/tutorial/what-is-a-parquet-file
[9] Apache Parquet: The Deep Dive into Columnar Storage, Compression, and Query Pruning  
    https://pristren.com/blog/apache-parquet-guide
[10] Apache Parquet Explained: What It Is, How It Works and File Format  
    https://www.latentview.com/glossary/apache-parquet
[11] Explore Big Data Efficiency: Mastering Apache Parquet  
    https://www.lucentinnovation.com/blogs/technology-posts/dive-into-apache-parquet-the-efficient-file-format-for-big-data
[12] What Is Apache Parquet? File Format Explained  
    https://www.snowflake.com/en/fundamentals/parquet
[13] Apache Parquet - Liam ERD  
    https://liambx.com/glossary/apache-parquet
[14] Apache Parquet Explained: Columnar Storage, Compression, CSV  
    https://www.actian.com/glossary/what-is-parquet
[15] CSV Files: Dethroning Parquet as the Ultimate Storage File Format — or Not? – DuckDB  
    https://duckdb.org/2024/12/05/csv-files-dethroning-parquet-or-not.html
[16] Apache Parquet, What It Is and Why to Use It | QuestDB  
    https://questdb.com/glossary/apache-parquet
[17] When should I use parquet file to store data instead of csv? - Quora  
    https://www.quora.com/When-should-I-use-parquet-file-to-store-data-instead-of-csv
[18] Is querying against a Spark DataFrame based on CSV faster than ...  
    https://stackoverflow.com/questions/39541315/is-querying-against-a-spark-dataframe-based-on-csv-faster-than-one-based-on-parq
[19] Parquet vs CSV: Key Differences & When to Use Each | Last9  
    https://last9.io/blog/parquet-vs-csv
[20] What Is Apache Parquet? File Format Explained  
    https://www.snowflake.com/en/fundamentals/parquet
[21] What Is Apache Parquet? Columnar Files Explained | Coderhouse  
    https://www.coderhouse.com/pe/articles/what-is-apache-parquet-why-data-teams-use-columnar-files
[22] vinidlidoo • When Parquet Files Beat CSV  
    https://vinidlidoo.github.io/blog/understanding-parquet-files
