# How does Python decide which parent class to search first when a class inherits from several base classes?

When a class inherits from multiple base classes, Python uses an algorithm called **C3 Linearization** (also known as C3 superclass linearization) to determine the order in which to search for methods and attributes [2, 5]. This ordered sequence is known as the **Method Resolution Order (MRO)**, which is stored in every class's `__mro__` attribute or can be accessed via the `.mro()` method [1, 5].

Python decides which parent class to search first (and the subsequent search path) by adhering to a specific set of rules and constraints defined by the C3 algorithm: [7]

1. **Local Precedence Order and Class Definition:**
   If a class inherits from multiple parent classes, Python respects the exact order in which those parents are listed in the class declaration (from left to right) [3, 14]. For example, in `class D(B, C):`, class `B` is listed before `C`, meaning Python will search `B` before `C` [13].
2. **Children Precede Parents:**
   Furthermore, a class is always the first element in its own MRO [3, 17].
3. **Preservation of Base Class Order & Consistency:**
   The algorithm merges the linearizations of the parent classes alongside the list of parents themselves [12, 19]. It ensures that base classes are extended consistently across the hierarchy without conflicting instructions [16, 18].
4. **Monotonicity:**
   Python guarantees that the MRO is monotonic [12, 15]. This means that if class $A$ appears before class $B$ in a parent class's MRO, $A$ will also appear before $B$ in any child subclass's MRO [7, 15]. This prevents sub-classing from unexpectedly altering the resolution order and causing bugs [15].
5. **Handling Shared Ancestors (The Diamond Problem):**
   If multiple parent classes share a common ancestor (forming a "diamond" shape), the C3 algorithm ensures that the shared ancestor is visited only *after* all of its subclasses have been checked, and it appears only once at the end of the MRO list (just before `object`) [6, 7, 10].

You can inspect this final search path at any time by calling `ClassName.__mro__` or `ClassName.mro()` [1, 13, 14]. Python stops searching and uses the first match it finds as it traverses this sequence [13, 14].

## Sources

[1] Medium  
    https://medium.com/@tihomir.manushev/the-c3-algorithm-how-python-decides-which-method-to-call-f6dead62b00a
[2] C3 linearization algorithm in Python - GeeksforGeeks  
    https://www.geeksforgeeks.org/python/c3-linearization-algorithm-in-python
[3] Method Resolution Order in Python  
    https://www.naukri.com/code360/library/method-resolution-order-in-python
[4] Method Resolution Order in Python 3 - DEV Community  
    https://dev.to/unbalanced-tree/method-resolution-order-in-python-3-1e1m
[5] Mastering the Diamond Problem: How C3 Linearization Solves Inheritance Ambiguities in Python  
    https://jakubkrajewski.substack.com/p/mastering-the-diamond-problem-how
[6] Python MRO: Method Resolution Order Explained | PythonTutorial.org  
    https://pythontutorial.org/oop/python-mro
[7] How Python Handles Multiple Inheritance- MRO Explained - machinelearningplus  
    https://machinelearningplus.com/python/how-python-handles-multiple-inheritance-mro-explained
[8] How Python Handles Multiple Inheritance- MRO Explained - Machine Learning Plus  
    https://www.machinelearningplus.com/python/how-python-handles-multiple-inheritance-mro-explained
[9] Medium  
    https://medium.com/@mehmetyaman/understanding-c3-linearization-the-algorithm-behind-python-and-soliditys-method-resolution-order-f386b9a10696
[10] Unraveling the Mystery of Python's MRO: How the C3 Linearization Algorithm Shapes Object-Oriented Programming  
    https://www.linkedin.com/pulse/unraveling-mystery-pythons-mro-how-c3-linearization-algorithm-singh-hqjdc
[11] Understanding Method Resolution Order in Python  
    https://codefinity.com/blog/Understanding-Method-Resolution-Order-in-Python
[12] How Method Resolution Order works in Python while using Multiple Inheritance  
    https://coderzcolumn.com/blogs/python/method-resolution-order-in-python-while-using-multiple-inheritance
[13] Python Multiple Inheritance and MRO: How It Actually Works | ThePythonBook  
    https://www.pythoncompiler.io/python/python-multiple-inheritance
[14] Inheritance in Python  
    https://www.mygreatlearning.com/blog/inheritance-in-python
[15] Medium  
    https://levelup.gitconnected.com/method-resolution-order-in-python-5afbaecc25e0
[16] Medium  
    https://medium.com/technology-nineleaps/python-method-resolution-order-4fd41d2fcc
[17] Python MRO: Method Resolution Order and super() Explained | Rune Hub  
    https://rune.codes/hub/python/python-method-resolution-order
[18] Medium  
    https://medium.com/@ruitcatarino/understanding-pythons-method-resolution-order-mro-f7cbcec36993
[19] The Python 2.3 method resolution order — Python 3.15.3 documentation  
    https://docs.python.org/3//howto/mro.html
[20] Multiple Inheritance in Python: Complete Method Resolution Order and Super() Implementation Guide | Abdul Wahab Junaid  
    https://awjunaid.com/python/multiple-inheritance-in-python-complete-method-resolution-order-and-super-implementation-guide
[21] The Python 2.3 Method Resolution Order — Python 3.13.18 說明文件  
    https://docs.python.org/zh-tw/3.13/howto/mro.html
[22] Medium  
    https://medium.com/@ajith.atmakuri/inheritance-in-python-80d6d5b2ebc
[23] How Python Handles Multiple Inheritance- MRO Explained - Machine Learning Plus  
    https://www.machinelearningplus.com/python/how-python-handles-multiple-inheritance-mro-explained
