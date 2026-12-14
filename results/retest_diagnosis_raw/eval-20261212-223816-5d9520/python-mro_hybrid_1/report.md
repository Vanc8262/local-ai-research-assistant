# How does Python decide which parent class to search first when a class inherits from several base classes?

When a class inherits from multiple base classes, Python determines the search order for methods and attributes—known as the Method Resolution Order (MRO)—using an algorithm called **C3 Linearization** (or C3 superclass linearization) [1], [9].

Python does not simply use a naive depth-first or breadth-first search; instead, it computes a predictable, linear sequence of classes by following a specific formula and a set of core rules [1], [14]:

### 1. The Core Formula
The C3 linearization of a class $C$ with base classes $B_1, B_2, \dots, B_n$ is defined recursively as the class itself plus the result of merging the linearizations of its parent classes along with the list of parents [3], [6]:

### 2. How the `merge` Process Decides the Order
During the merge step, Python evaluates the lists using a strict selection rule:
1. It looks at the first element (the **head**) of each input list from left to right [3], [12].
2. It checks if that head element appears in the **tail** (anywhere after the first element) of *any* other list [3], [12].
3. If a head is **not** found in any other list's tail, it is considered valid, selected as the next class in the MRO, removed from all lists, and the search restarts from the beginning [3], [12].
4. If a valid head cannot be found because of a conflict, Python raises an exception and refuses to create the class [3], [16].

### 3. Key Principles and Rules Governing the Order
The C3 algorithm enforces several critical constraints to ensure consistency:
* **Children Before Parents (Local Precedence):** A subclass always appears before its parent classes in the MRO [1], [4]. Furthermore, a class always comes before its own superclasses [1].
* **Left-to-Right Inheritance Ordering:** If a class is declared with multiple base classes (e.g., `class D(B, C):`), Python preserves the order in which they are listed [1], [2]. Therefore, parent classes listed earlier (like `B`) will be searched before parents listed later (like `C`) [9], [10].
* **Monotonicity:** The relative ordering of classes must remain consistent across the hierarchy [1], [2]. If class A appears before class B in a parent's MRO, A must also appear before B in the child's MRO [1], [11].
* **Single Appearance (No Duplicates):** Even if a base class can be reached through multiple inheritance paths (such as in the classic "diamond problem" where two parents share a common grandparent like `object` or class `A`), that base class will appear only once in the final MRO, deferred until after all of its subclasses have been checked [4], [11].

You can inspect the resulting decision-making order for any class at runtime by accessing its `__mro__` attribute or calling its `.mro()` method [10], [14].

## Sources

[1] The Secret Life of Python: super() and the Method Resolution Order - DEV Community  
    https://dev.to/aaron_rose_0787cc8b4775a0/the-secret-life-of-python-super-and-the-method-resolution-order-1jdg
[2] Method Resolution Order in Python  
    https://www.naukri.com/code360/library/method-resolution-order-in-python
[3] Medium  
    https://medium.com/@ruitcatarino/understanding-pythons-method-resolution-order-mro-f7cbcec36993
[4] Method Resolution Order (MRO) | Python | AlgoMaster.io  
    https://algomaster.io/learn/python/method-resolution-order
[5] Understanding Method Resolution Order in Python  
    https://codefinity.com/blog/Understanding-Method-Resolution-Order-in-Python
[6] C3 linearization algorithm in Python - GeeksforGeeks  
    https://www.geeksforgeeks.org/python/c3-linearization-algorithm-in-python
[7] C3 linearization algorithm in Python - GeeksforGeeks  
    https://www.geeksforgeeks.org/c3-linearization-algorithm-in-python
[8] How Python Method Resolution Order (MRO) Works  
    https://www.linkedin.com/pulse/how-python-method-resolution-order-mro-works-ariful-islam-palash--xrwzc
[9] Unraveling the Mystery of Python's MRO: How the C3 Linearization Algorithm Shapes Object-Oriented Programming  
    https://www.linkedin.com/pulse/unraveling-mystery-pythons-mro-how-c3-linearization-algorithm-singh-hqjdc
[10] 30. Classes: Inheritance — Programming for Financial Technology  
    https://fintechpython.pages.oit.duke.edu/jupyternotebooks/1-Core%20Python/26-ClassesAndObjects-Inheritance.html
[11] How Python Handles Multiple Inheritance- MRO Explained - machinelearningplus  
    https://machinelearningplus.com/python/how-python-handles-multiple-inheritance-mro-explained
[12] Python Method Resolution Order and C3 linearization algorithm  
    https://blog.pilosus.org/posts/2019/05/02/python-mro
[13] C3 Linearization and Python MRO(Method Resolution Order) - KK's Blog  
    https://fromkk.com/posts/c3-linearization-and-python-mro--method-resolution-order
[14] Python MRO: Method Resolution Order and super() Explained | Rune Hub  
    https://rune.codes/hub/python/python-method-resolution-order
[15] method resolution order (MRO) | Python Glossary – Real Python  
    https://realpython.com/ref/glossary/mro
[16] https://www.fromkk.com/posts/c3-linearization-and-python-mro--method-resolution-order/  
    https://www.fromkk.com/posts/c3-linearization-and-python-mro--method-resolution-order
[17] Medium  
    https://medium.com/@mehmetyaman/understanding-c3-linearization-the-algorithm-behind-python-and-soliditys-method-resolution-order-f386b9a10696
[18] Inheritance in Python (Guide) – PYnative  
    https://pynative.com/python-inheritance
[19] Medium  
    https://medium.com/@sujathamudadla1213/how-does-python-support-the-concepts-of-superclasses-subclasses-multiple-inheritance-and-98af76f7469d
[20] Medium  
    https://medium.com/@AlexanderObregon/how-pythons-multiple-inheritance-works-e092c7617ef9
[21] Multiple inheritance with ABC: which order? - Python discussion  
    https://discuss.python.org/t/multiple-inheritance-with-abc-which-order/93746
