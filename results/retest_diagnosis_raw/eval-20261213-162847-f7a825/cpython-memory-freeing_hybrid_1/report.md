# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

CPython frees the memory of unused objects using two cooperating, primary mechanisms: **reference counting** and a **cyclic garbage collector** [3], [9].

### 1. The Fast Path: Reference Counting
Reference counting is CPython's primary memory management mechanism [3]. Every time an object is created, assigned, passed to a function, or added to a container (like a list), its reference count increases [2]. Conversely, when a reference goes out of scope, is deleted using `del`, or is reassigned, the reference count decreases [10].
* **Prompt Deallocation:** The moment an object's reference count drops to zero, CPython knows it is no longer used and immediately reclaims its memory [3], [4].
* **Limitation:** Reference counting alone cannot handle **reference cycles** (or circular references), which occur when two or more objects point to each other (e.g., Object A points to Object B, and Object B points to Object A) [10]. Even if these objects become completely unreachable from your code, their internal reference counts remain at least 1, preventing deterministic deallocation through reference counting alone [1], [8].

### 2. The Safety Net: The Cyclic Garbage Collector
To clean up isolated groups of objects stuck in reference cycles, CPython uses a secondary, generational cyclic garbage collector [1], [3]. This tracing collector tracks container objects (such as lists, dictionaries, and class instances) and organizes them into three generations (Gen 0, Gen 1, and Gen 2) to optimize performance, focusing primarily on younger generations where objects typically die young [1], [3], [6], [10].

The cyclic garbage collector identifies and breaks unreachable cycles using a trial deletion and tracking algorithm [1], [9]:
* **Trial Deletion / Subtracting Internal References:** Periodically, the collector runs a trial algorithm across generations [1]. It copies the reference counts of tracked containers (often called `gc_refs`) and traverses internal pointers [1], [6]. For every reference found pointing from one object in the isolated group to another, it decrements the target object's trial count [1], [6].
* **Isolation:** If an object's trial count drops to zero, CPython deduces that all of its remaining references originated exclusively from inside the isolated group—meaning no outside variables or code can reach it [1].
* **Breaking the Cycle and Reclaiming Memory:** The garbage collector calls a special internal method (`tp_clear`) to break the internal pointers and references within the dead cycle [6]. Once these internal links are severed, the objects' true reference counts naturally drop to zero, allowing standard reference counting to deallocate them and reclaim their memory [6].

*(Note: While these mechanisms free the memory for Python's internal use, Python does not necessarily return that reclaimed memory immediately to the operating system; instead, it may retain it within Python's allocator for future object allocations [7].)*

## Sources

[1] Where Python's reference counting fails to handle circular references, the cyclic garbage collector steps in as a safety net. A reference cycle occurs when two or more objects reference each other… | Metin Senturk  
    https://www.linkedin.com/posts/metinsenturk_where-pythons-reference-counting-fails-to-activity-7510341333451186176-xD0q
[2] Python Reference Cycles: The Memory Leak Two Garbage Collectors Exist to Catch · SpaceComplexity  
    https://spacecomplexity.ai/blog/python-reference-cycle
[3] Python Garbage Collection Explained — Reference Counting, Cycle Detection, and the gc Module  
    https://interview-prep.coderboi.com/blog/python-garbage-collection-explained
[4] Dhanian 🗯️ on X: "How Python's garbage collector frees memory (clearly explained in under 1 min) You create objects in Python, and they occupy memory. When those objects are no longer needed, Python manages their memory so it can be reused. Python primarily uses reference counting, supported by … / X  
    https://x.com/e_opore/status/2105932188612968896
[5] Garbage Collection Internals | PYTHON Tutorial | Spark Code Hub  
    https://sparkcodehub.com/python/advanced/garbage-collection-internals
[6] Unraveling Reference Cycles with Python's GC | Grasp  
    https://grasp.study/courses/11574ba0-a56c-43e6-b0ed-43dce9f69250/modules/edb99939-da43-4992-9cad-88d058308cb3/lessons/aef3bb1a-9862-4384-9788-4b538cb24fdd
[7] Python Memory Management: What Happens Behind the Scenes? - CloudThat Resources  
    https://www.cloudthat.com/resources/blog/python-memory-management-what-happens-behind-the-scenes
[8] Soumendra Kumar Sahoo • Garbage Collection in Python  
    https://www.soumendrak.com/blog/garbage-collection-in-python
[9] Python Garbage Collection | Abhik Sarkar  
    https://abhik.xyz/concepts/language-internals/garbage-collection
[10] How Does Python Manage Memory?  
    https://www.c-sharpcorner.com/article/how-does-python-manage-memory
