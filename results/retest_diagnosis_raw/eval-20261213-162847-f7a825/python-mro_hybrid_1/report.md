# How does Python decide which parent class to search first when a class inherits from several base classes?

Python uses an algorithm known as **C3 linearization** (also called the Method Resolution Order or MRO) to determine the exact order in which base classes and their methods are searched when a class inherits from multiple parents [2, 3, 5].

### 1. Order Specified in the Class Definition (Left-to-Right)
If a class inherits from multiple parent classes, Python respects the order in which those parents are listed in the class declaration (from left to right) [2, 3, 5, 20]. For example, in a class definition like `class D(B, C):`, Python will search class `D` first, followed by `B` (the first parent listed), and then `C` (the second parent listed) [2, 4, 5].

### 2. Children Precede Parents
A child class is always checked before any of its parent classes [3, 5, 20]. local classes are always visited before their superclasses [3]

### 3. Monotonicity
Python enforces **monotonicity**, which means that the relative ordering of classes in the MRO must remain consistent across the hierarchy [2, 3, 19]. Specifically, if class `A` appears before class `B` in a parent's MRO, `A` must also appear before `B` in any subclass's MRO [3, 19]. If the creation of a subclass would violate this consistency, Python refuses to create the class and raises an exception [8, 9, 18].

### 4. Handling Shared Ancestors (The Diamond Problem)
In scenarios involving multiple paths to a shared ancestor (known as the "diamond problem"), C3 linearization ensures that the shared ancestor is not evaluated prematurely [1, 3]. Instead, the shared ancestor sinks to the end of the search order—appearing only once right before the built-in `object` class—so that all referencing classes are fully processed first [1, 3, 5].

### Mathematical Computation via Merge

The `merge` operation works by inspecting the lists from left to right:
1. It takes the head (first element) of each parent's MRO list [8, 9, 10].
2. A head is selected as valid only if it does not appear in the *tail* (anywhere after the first element) of any other list [8, 9, 10].
3. Once a valid head is found, it is added to the MRO of the child class, removed from all lists in the merge, and the process repeats until all classes are successfully ordered [8, 9, 10].

You can inspect the resulting search path of any class at runtime by accessing its `.__mro__` attribute or by calling its `.mro()` method [4, 5].

## Sources

[1] Python MRO: Method Resolution Order Explained | PythonTutorial.org  
    https://pythontutorial.org/oop/python-mro
[2] Method Resolution Order in Python  
    https://www.naukri.com/code360/library/method-resolution-order-in-python
[3] How Python Handles Multiple Inheritance- MRO Explained - machinelearningplus  
    https://machinelearningplus.com/python/how-python-handles-multiple-inheritance-mro-explained
[4] Python Multiple Inheritance and MRO: How It Actually Works | ThePythonBook  
    https://www.pythoncompiler.io/python/python-multiple-inheritance
[5] Inheritance in Python  
    https://www.mygreatlearning.com/blog/inheritance-in-python
[6] Inheritance in Python (All 5 Types) with Examples | FavTutor  
    https://favtutor.com/blogs/types-of-inheritance-python
[7] Mastering the Diamond Problem: How C3 Linearization Solves Inheritance Ambiguities in Python  
    https://jakubkrajewski.substack.com/p/mastering-the-diamond-problem-how
[8] Medium  
    https://medium.com/@ruitcatarino/understanding-pythons-method-resolution-order-mro-f7cbcec36993
[9] The Python 2.3 Method Resolution Order | Python.org  
    https://www.python.org/download/releases/2.3/mro
[10] The Python 2.3 Method Resolution Order — Python 3.12.16 documentation  
    https://docs.python.org/uk/3.12/howto/mro.html
[11] The Python 2.3 Method Resolution Order — Python 3.13.18 說明文件  
    https://docs.python.org/zh-tw/3.13/howto/mro.html
[12] The Python 2.3 Method Resolution Order — документация Python 3.15.2  
    https://docs.python.org/ru/3/howto/mro.html
[13] The Python 2.3 Method Resolution Order — documentación de Python - 3.14.7  
    https://docs.python.org/es/3/howto/mro.html
[14] The Python 2.3 method resolution order — Python 3.15.3 documentation  
    https://docs.python.org/3//howto/mro.html
[15] The Python 2.3 Method Resolution Order — Dokumentasi Python 3.15.3  
    https://docs.python.org/id/3/howto/mro.html
[16] The Python 2.3 Method Resolution Order — Python 3.14.5 documentation  
    https://docs.pythonlang.cn/howto/mro.html
[17] The Python 2.3 method resolution order — Python 3.15.3 documentation  
    https://docs.python.org/3/howto/mro.html
[18] The Python 2.3 Method Resolution Order  
    http://www.phyast.pitt.edu/~micheles/mro.html
[19] Medium  
    https://levelup.gitconnected.com/method-resolution-order-in-python-5afbaecc25e0
[20] Understanding Method Resolution Order in Python  
    https://codefinity.com/blog/Understanding-Method-Resolution-Order-in-Python
