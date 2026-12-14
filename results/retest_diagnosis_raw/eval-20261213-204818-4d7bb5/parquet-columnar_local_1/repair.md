# Report repair

- Claims: 12 before, 8 after
- Citation coverage: 100% before, 100% after
- Citation accuracy: 67% before, 100% after
- Changes: 0 cited, 0 rewritten, 4 removed

## Changes

- **removed** The skip rate for sorted Parquet was approximately 94% under those conditions .
  - why: the model's quote is not in the source: The passage explicitly states the skip rate for sorted Parquet under the described conditions is approximately 94%.
- **removed** An experimental embedded SQL engine demonstrates side-by-side timing against DuckDB for files including both CSV and Parquet .
  - why: the decider doubts it (p 0.45, confidence 0.01); The passage explicitly confirms that the demo generates a CSV file and displays side-by-side timing results against DuckDB.
- **removed** A simplified columnar file format enables selective column reads where reading 3/6 columns is approximately 2x faster than a full read compared to parsing the same column from the original CSV file .
  - why: The source confirms the specific performance metric but does not explicitly mention 'parsing the same column from the original CSV file' within that exact phrase, though it is implied as the baseline for comparison in the project description.
- **removed** Tools to perform SQL analytics on large volumes of CSV data exist but face challenges regarding efficiency and tool selection for ad hoc queries .
  - why: The passage identifies the existence of tools for SQL analytics on large CSV data but does not explicitly state that these tools face challenges regarding efficiency and tool selection.
