# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

CPython uses a hybrid memory management strategy that combines **reference counting** as its primary mechanism with a **cyclic garbage collector (GC)** to handle edge cases that reference counting cannot resolve on its own [1], [8], [11].

### 1. Primary Mechanism: Reference Counting
* **How it works:** Every Python object has a reference count that tracks how many pointers or references point to it [8], [9]. This counter increments whenever a new reference is created and decrements when a reference is deleted or goes out of scope [3].
* **Freeing memory:** The moment an object’s reference count drops to zero, CPython immediately deallocates its memory and releases any references that object was holding to other objects [3], [9].
* **The Limitation:** Reference counting alone cannot handle **circular (or cyclic) references**—situations where a group of objects reference each other (e.g., Object A references Object B, and Object B references Object A) [2], [10]. Even if the program drops all external access to these objects, their internal references keep their reference counts above zero, preventing them from being cleared [2], [10].

### 2. Handling Circular References: The Cyclic Garbage Collector
To solve the problem of unreachable reference cycles, CPython uses a complementary cyclic garbage collector (implemented via the `gc` module) [2], [5], [10]. Rather than tracking standard variables, the GC tracks container objects and organizes them using mechanisms like doubly-linked lists (in default builds) [1], [6], [12].

CPython’s cyclic garbage collector detects and clears unreachable groups of objects using a mark-and-sweep style cycle-detection algorithm [6], [11]. The algorithm operates in distinct phases:
* **Initial Marking / Reference Copying:** The collector copies each candidate object's true reference count into a temporary field (often called `gc_ref`) [8], [9].
* **Subtracting Internal References:** It traverses the objects and subtracts references that originate *within* the collected generation (internal references pointing between the grouped objects), leaving behind a count of references coming strictly from *outside* the group [8], [9].
* **Propagation and Identification:**
  * Objects whose temporary `gc_ref` drops to zero are marked as "tentatively unreachable" because their remaining references are entirely internal to the cycle [8], [11].
  * Objects with a `gc_ref` greater than zero are recognized as directly or indirectly reachable from outside the cycle (such as via an active global or local variable) [8], [11]. The collector then traces outward from these objects, moving any connected objects back to a "reachable" list [8].
* **Sweep / Deallocation Phase:** Once unreachable objects and cycles are isolated from the reachable ones, the garbage collector deallocates them and frees their memory [6], [9].

In default builds of CPython, this cyclic collector is optimized using a **generational** approach (spanning multiple generations like 0, 1, and 2) to minimize performance overhead, while alternative or free-threaded builds may utilize different heap-scanning strategies [1], [2], [12]. Additionally, developers can bypass or assist the garbage collector manually using functions like `gc.collect()` or prevent cycles altogether by utilizing weak references (`weakref` module), which do not increment an object's reference count [5], [6].

## Sources

[1] https://www.diva-portal.org/smash/get/diva2:2083762/FULLTEXT01.pdf  
    https://www.diva-portal.org/smash/get/diva2:2083762/FULLTEXT01.pdf
[2] How Does Python Manage Memory?  
    https://www.c-sharpcorner.com/article/how-does-python-manage-memory
[3] Learning CPython Memory Management: Mechanisms and How to Observe Memory Growth  
    https://zenn.dev/mima_ita/articles/dcded635106e63?locale=en
[4] Can Python's garbage collection guarantee the reclaiming of circular referenced objects under all circumstances? - Stack Overflow  
    https://stackoverflow.com/questions/10629004/can-pythons-garbage-collection-guarantee-the-reclaiming-of-circular-referenced
[5] Understanding Python's Garbage Collection and Memory Optimization - DEV Community  
    https://dev.to/pragativerma18/understanding-pythons-garbage-collection-and-memory-optimization-4mi2
[6] Garbage Collection Internals | PYTHON Tutorial | Spark Code Hub  
    https://www.sparkcodehub.com/python/advanced/garbage-collection-internals
[7] CPython's Garbage Collector and its Impact on Application Performance  
    https://blog.codingconfessions.com/p/connecting-cpythons-gc-internals
[8] Garbage Collector Design - CPython  
    https://mintlify.com/python/cpython/internals/garbage-collector
[9] Reference Counting and Garbage Collection | python/cpython | DeepWiki  
    https://deepwiki.com/python/cpython/4.3-reference-counting-and-garbage-collection
[10] Soumendra Kumar Sahoo • Garbage Collection in Python  
    https://www.soumendrak.com/blog/garbage-collection-in-python
[11] CPython Reference Counting and Garbage Collection Internals  
    https://blog.codingconfessions.com/p/cpython-garbage-collection-internals
[12] cpython/InternalDocs/garbage_collector.md at main · python/cpython · GitHub  
    https://github.com/python/cpython/blob/main/InternalDocs/garbage_collector.md
