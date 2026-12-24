# How does Polars' lazy API differ from its eager API?

Polars provides both lazy and eager execution modes. [1] In the eager API, the expression is evaluated immediately. [2] The eager API produces results immediately after execution, similar to pandas. [2] In the lazy API, a plan is formed upon execution of a query, but the plan does not actually access the data until the collect method is called. [2] Lazy execution means that an expression is not immediately evaluated. [2]

## Sources

[1] api-evangelist/polars  
    https://github.com/api-evangelist/polars
[2] How to show full column width of a Polars dataframe?  
    https://stackoverflow.com/questions/75929721/how-to-show-full-column-width-of-a-polars-dataframe
[3] Qore (programming language)  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Qore_(programming_language)
[4] Robinishear/golang-fundamentals  
    https://github.com/Robinishear/golang-fundamentals
[5] Windows Fundamentals for Legacy PCs  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Windows_Fundamentals_for_Legacy_PCs
[6] ANSANJAY/MemoryLayoutofLinuxProcess  
    https://github.com/ANSANJAY/MemoryLayoutofLinuxProcess
