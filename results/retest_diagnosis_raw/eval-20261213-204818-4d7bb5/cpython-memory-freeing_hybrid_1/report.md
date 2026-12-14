# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

CPython uses a hybrid memory management strategy primarily driven by **reference counting**, supplemented by a **cyclic garbage collector** to handle complex scenarios like object groups referencing each other [1, 3, 7].

### 1. Primary Mechanism: Reference Counting
The foundational way CPython manages memory is through reference counting [5]. Every object in Python maintains a count of how many references point to it [5].
* **Immediate Deallocation:** The instant an object's reference count drops to zero—such as when a variable goes out of scope or is explicitly deleted—CPython immediately invokes the object's deallocation function (`tp_dealloc`) to free its memory [7, 8].
* **Limitations with Reference Cycles:** Reference counting fails when dealing with circular references (or reference cycles) [1, 5]. A reference cycle occurs when two or more container objects (such as lists, dictionaries, or class instances) reference each other in a closed loop (e.g., Object A points to Object B, and Object B points to Object A) [1, 8]. Even if the entire group of objects becomes completely unreachable from the user's program, their internal reference counts remain at least `1` because they point to each other [1][2]. As a result, reference counting alone cannot recognize that they are dead, causing them to consume memory indefinitely [1, 2].

### 2. The Safety Net: The Cyclic Garbage Collector
To solve the problem of circular references, CPython relies on a cyclic garbage collector (GC) built into the `gc` module [1, 5, 10].

* **Tracking Containers:** The cyclic GC does not track every single object; it focuses specifically on **container objects** (objects that can hold references to other objects) [1, 8]. It organizes these tracked containers into three distinct generational lists (Generation 0, 1, and 2) to optimize performance, focusing most of its effort on the youngest generation where objects are most likely to die young [1, 5, 7].
* **Trial Deletion and Mark-and-Sweep Algorithm:** Periodically, the cyclic GC executes a trial deletion or mark-and-sweep algorithm to detect and break isolated reference cycles [1, 6, 10]. The process generally works through the following steps:
  1. **Snapshot/Trial Counts:** The GC creates a copy or snapshot of the reference counts for each tracked container (often called `gc_ref` or trial counts) [1, 4, 9].
  2. **Traversing Internal Pointers:** It iterates over the container objects and uses the container's `tp_traverse` slot to inspect internal pointers, decrementing the trial reference counts for any referenced objects found within the scan list [1, 4].
  3. **Isolating Unreachable Groups:** After scanning, objects whose trial reference counts drop to zero mean that all of their remaining references originate exclusively from *inside* the isolated group, rather than from external code roots [1, 4, 9]. The algorithm moves these tentatively unreachable objects into an unreachable list [2, 4].
  4. **Restoring Reachable Objects:** Conversely, if an object has a non-zero trial count (implying an external reference points to it), the GC marks it as reachable (`GC_REACHABLE`), traverses its references using `tp_traverse`, and moves it and its connected objects back to the safe reachable list [2, 4, 9].
  5. **Sweeping and Reclaiming:** For the isolated dead cycles that remain truly unreachable, CPython performs any necessary finalizer/weakref callbacks and frees their memory, while surviving reachable objects may be promoted to older generations [1, 2, 6].

## Sources

[1] Where Python's reference counting fails to handle circular references, the cyclic garbage collector steps in as a safety net. A reference cycle occurs when two or more objects reference each other… | Metin Senturk  
    https://www.linkedin.com/posts/metinsenturk_where-pythons-reference-counting-fails-to-activity-7510341333451186176-xD0q
[2] Python 中的垃圾回收机制是如何工作的？ | Python优质外文翻译 | Python 技术论坛  
    https://learnku.com/python/t/22977/how-does-the-garbage-collection-mechanism-work-in-python
[3] https://www.diva-portal.org/smash/get/diva2:2083762/FULLTEXT01.pdf  
    https://www.diva-portal.org/smash/get/diva2:2083762/FULLTEXT01.pdf
[4] Design of CPython’s Garbage Collector - Python Developer's Guide  
    https://daobook.github.io/devguide/garbage_collector.html
[5] How Does Python Manage Memory?  
    https://www.c-sharpcorner.com/article/how-does-python-manage-memory
[6] Garbage Collection Internals | PYTHON Tutorial | Spark Code Hub  
    https://sparkcodehub.com/python/advanced/garbage-collection-internals
[7] Python Garbage Collection Explained — Reference Counting, Cycle Detection, and the gc Module  
    https://interview-prep.coderboi.com/blog/python-garbage-collection-explained
[8] Python del vs Garbage Collection: Key Differences Explained  
    https://www.ryuslog.com/blog/python-del-vs-garbage-collection
[9] Garbage collector – CPython wiki | Factory  
    https://factory.com/open-source-wikis/cpython?page=systems%2Fgarbage-collector.md
[10] Benjamin Peterson: Garbage Collection in Python - PyCon 2014  
    https://www.youtube.com/watch?v=iHVs_HkjdmI
