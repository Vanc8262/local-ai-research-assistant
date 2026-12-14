# How do SQL window functions differ from GROUP BY aggregation, and what are they typically used for?

SQL window functions are used to add a row number to each row within a partition, ranking the row by specified fields [4]. They can be used to select values that are relative to the latest timestamp within a group, such as selecting a `location` and `direction` based on the latest timestamp within a partition defined by an `id` [2]. Additionally, window functions can be utilized to generate attendance rankings [5].

In contrast, `GROUP BY` aggregation is used for standard aggregation, such as calculating `sum(actlabcost)` or `count(id)` [3, 6]. It has been observed that in some database engines, it is not possible to use window functions and `GROUP BY` aggregation simultaneously [2].

## Sources

[1] Mehulsaini80/SQL-window-group-by-functions-  
    https://github.com/Mehulsaini80/SQL-window-group-by-functions-
[2] SQL (Hive): using window functions while aggregating with GROUP BY  
    https://stackoverflow.com/questions/63619460/sql-hive-using-window-functions-while-aggregating-with-group-by
[3] Group BY query utilizes indexes, but window function query doesn't  
    https://stackoverflow.com/questions/69677819/group-by-query-utilizes-indexes-but-window-function-query-doesnt
[4] SQL-like window functions in PANDAS: Row Numbering in Python Pandas Dataframe  
    https://stackoverflow.com/questions/17775935/sql-like-window-functions-in-pandas-row-numbering-in-python-pandas-dataframe
[5] segikwiyeanord-spec/group-assignment-27  
    https://github.com/segikwiyeanord-spec/group-assignment-27
[6] Spotfire: How to write SQL in Data Functions?  
    https://stackoverflow.com/questions/38356055/spotfire-how-to-write-sql-in-data-functions
[7] ORA-00937: not a single-group group function PL/SQL issue  
    https://stackoverflow.com/questions/24489543/ora-00937-not-a-single-group-group-function-pl-sql-issue
[8] chikaalex/sql-fundamentals-practice  
    https://github.com/chikaalex/sql-fundamentals-practice
