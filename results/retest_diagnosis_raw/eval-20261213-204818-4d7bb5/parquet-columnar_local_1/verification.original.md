# Citation check

- Claims: 12
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 67% (8 supported, 4 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 9 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (4 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) The skip rate for sorted Parquet was approximately 94% under those conditions . [5]
  - [5] partial. the model's quote is not in the source: The passage explicitly states the skip rate for sorted Parquet under the described conditions is approximately 94%.
- **partial** (0 of 1 sources) An experimental embedded SQL engine demonstrates side-by-side timing against DuckDB for files including both CSV and Parquet . [4]
  - [4] partial. the decider doubts it (p 0.45, confidence 0.01); The passage explicitly confirms that the demo generates a CSV file and displays side-by-side timing results against DuckDB.
- **partial** (0 of 1 sources) A simplified columnar file format enables selective column reads where reading 3/6 columns is approximately 2x faster than a full read compared to parsing the same column from the original CSV file . [6]
  - [6] partial. The source confirms the specific performance metric but does not explicitly mention 'parsing the same column from the original CSV file' within that exact phrase, though it is implied as the baseline for comparison in the project description.
- **partial** (0 of 1 sources) Tools to perform SQL analytics on large volumes of CSV data exist but face challenges regarding efficiency and tool selection for ad hoc queries . [1]
  - [1] partial. The passage identifies the existence of tools for SQL analytics on large CSV data but does not explicitly state that these tools face challenges regarding efficiency and tool selection.
