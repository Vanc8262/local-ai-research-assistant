# Report repair

- Claims: 4 before, 2 after
- Citation coverage: 75% before, 100% after
- Citation accuracy: 33% before, 100% after
- Changes: 0 cited, 1 rewritten, 2 removed

## Changes

- **removed** The provided sources do not contain information regarding how Python decides which parent class to search first when a class inherits from several base classes.
  - why: the model's quote is not in the source: The passage discusses single inheritance and metaclass-defined MRO but does not explain the algorithm for resolving multiple inheritance order.
- **rewritten** Source discusses method resolution order (MRO) in the context of a single base class and mentions that a metaclass can define `mro()` to provide a custom tuple for `__mro__`, but it does not explain the specific rules or algorithm used to determine the order when multiple base classes are involved .
  - now: Source discusses method resolution order (MRO) in the context of a single base class and mentions that a metaclass can define `mro()` to provide a custom tuple for `__mro__` [1].
  - why: The provided text mentions that a metaclass can define mro() but does not state that the source fails to explain the rules for multiple base classes.
- **removed** Consequently, no part of the question can be answered using the provided knowledge or sources.
  - why: no likely source supports it
