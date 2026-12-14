# Citation check

- Claims: 4
- Citation coverage: 75% (1 uncited)
- Citation accuracy: 33% (1 supported, 1 partial, 1 unsupported, 0 unchecked)
- Citations to a missing source: 0
- Passes the decider doubted: 1 (decider errors: 0 of 2 calls)
- Check errors: 0 claims. The checker returned no verdict (cut off, empty or unreadable); these claims stay unchecked and unrepaired.
- Result: fails (1 uncited, 1 unsupported, 1 partial)

A pass shows the checker accepts the report, not that every sentence is true.

## Claims that need attention

- **partial** (0 of 1 sources) The provided sources do not contain information regarding how Python decides which parent class to search first when a class inherits from several base classes. [1] (inherited)
  - [1] partial. the model's quote is not in the source: The passage discusses single inheritance and metaclass-defined MRO but does not explain the algorithm for resolving multiple inheritance order.
- **unsupported** (0 of 1 sources) Source discusses method resolution order (MRO) in the context of a single base class and mentions that a metaclass can define `mro()` to provide a custom tuple for `__mro__`, but it does not explain the specific rules or algorithm used to determine the order when multiple base classes are involved . [1]
  - [1] unsupported. The provided text mentions that a metaclass can define mro() but does not state that the source fails to explain the rules for multiple base classes.
- **supported** (0 of 7 (together) sources) The remaining sources address topics such as genetic algorithm crossover operators , parenthesis checking algorithms , C++ exception wrapping with SWIG , mythological stories involving pythons , statistical hypothesis testing reports , hyperparameter tuning with grid search , and web scraping projects , none of which describe Python's multiple inheritance resolution mechanism. [2][3][4][5][6][7][8]
  - [2] unsupported. The source discusses implementing crossover operators like uniform crossover but does not mention Python's multiple inheritance resolution mechanism.
  - [3] partial. the model's quote is not in the source: The claim states that the source covers specific topics but does not discuss Python's multiple inheritance resolution mechanism, which aligns with the description of the source as a parenthesis checker.
  - [4] unsupported. The provided passages discuss creating wrappers for C++ exceptions in Python but do not mention genetic algorithms, parenthesis checking, mythological stories, statistical hypothesis testing, hyperparameter tuning, or web scraping.
  - [5] unsupported. The provided passages describe mythological stories involving pythons and do not mention genetic algorithms, C++, or multiple inheritance resolution mechanisms.
  - [6] partial. the decider doubts it (p 0.39, confidence 0.03); The passage confirms the source covers hypothesis testing and Python statistics while omitting the other unrelated topics listed in the claim.
  - [7] partial. the model's quote is not in the source: The passage confirms the listed topics are about hyperparameter tuning via grid search and does not mention multiple inheritance resolution.
  - [8] unsupported. The passages discuss web scraping and appointment scheduling but contain no mention of genetic algorithms, parenthesis checking, C++, myths, statistics, hyperparameters, or multiple inheritance.
  - [2+3+4+5+6+7+8] supported. The provided passages confirm that the listed sources cover genetic algorithm crossover operators, parenthesis checking algorithms, C++ exception wrapping with SWIG, mythological stories involving pythons, statistical hypothesis testing reports, hyperparameter tuning with grid search, and web scraping projects respectively.
- **uncited** Consequently, no part of the question can be answered using the provided knowledge or sources. 
