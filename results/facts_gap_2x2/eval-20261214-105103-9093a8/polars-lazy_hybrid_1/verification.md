# Citation check

- Claims: 19
- Citation coverage: 100% (0 uncited)
- Citation accuracy: 100% (19 supported, 0 partial, 0 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 7 (decider errors: 0 of 37 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: passes

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **supported** (2 of 3 sources) Eager API: Operations are executed immediately, step-by-step, as soon as each method or function is called . [1][5][7]
  - [1] supported. The passage explicitly states that every step using the eager API is executed immediately.
  - [5] supported. The passage confirms that eager mode executes operations step-by-step immediately upon method calls.
  - [7] unsupported. The source states that Eager execution happens immediately and produces intermediate results, whereas the claim describes immediate step-by-step execution for both methods/functions which contradicts the 'lazy' nature of the other route described.
- **supported** (0 of 2 (together) sources) Eager API: Executes code sequentially in the exact order written without global query optimization, though individual operations under the hood may sometimes utilize internal optimizations . [1][7]
  - [1] partial. the decider doubts it (p 0.67, confidence 0.08); The passage confirms that the Eager API executes operations sequentially via immediate collection but still allows internal optimizations from the query planner.
  - [7] unsupported. The source states that Lazy API has automatic optimizations like predicate pushdown while Eager executes immediately without such global query optimization, contradicting the claim that Eager executes sequentially without any internal optimizations.
  - [1+7] supported. The sources confirm that the Eager API executes operations sequentially (immediately/step-by-step) without global query optimization compared to the Lazy API, while also noting it calls the lazy API under the hood allowing for internal optimizations like predicate pushdown.
- **supported** (1 of 2 sources) Operation fusion: Combining and simplifying operations (such as merging consecutive filters) . [6][7]
  - [6] supported. The passage explicitly states that using a lazy API allows Polars to combine and simplify operations, which matches the claim.
  - [7] unsupported. The provided text discusses Lazy API optimizations like predicate pushdown and projection pushdown but does not mention 'Operation fusion' or merging consecutive filters.
- **supported** (0 of 2 (together) sources) Eager API: Straightforward, intuitive, and offers an interactive "what you see is what you get" experience . [3][7]
  - [3] partial. the decider doubts it (p 0.68, confidence 0.09); The text explicitly states that the Eager API should be used for data exploration, which aligns with the claim of offering an interactive experience suitable for such tasks.
  - [7] unsupported. The source text discusses the Polars Rust Lazy API and compares Eager vs Lazy execution models, but never mentions an 'Eager API' product or describes it as having an interactive 'what you see is what you get' experience.
  - [3+7] supported. The sources collectively describe the Eager API as immediate, intuitive for interactive exploration, and offering a straightforward 'what you see is what you get' experience compared to the optimized Lazy API.
