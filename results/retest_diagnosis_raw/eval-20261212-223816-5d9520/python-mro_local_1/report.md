# How does Python decide which parent class to search first when a class inherits from several base classes?

Python uses the Method Resolution Order (MRO) to determine the sequence in which methods are resolved in a class hierarchy [1]. The MRO is a specific algorithm employed by Python to determine the order in which methods are resolved in a class hierarchy, particularly in scenarios involving multiple inheritance [1]. The lookup chain is the sequence of classes that Python traverses during the resolution of attributes and methods [1]. The MRO is related to the lookup chain, as the object-or-type provided to `super()` determines the method resolution order that will be searched [5]. MRO is defined as the order in which Python looks for a method within a hierarchy of classes [3].

## Sources

[1] What is the relation between the Lookup Chain and MRO in Python?  
    https://stackoverflow.com/questions/76570179/what-is-the-relation-between-the-lookup-chain-and-mro-in-python
[2] andrii2g/c3-linearization-tracer  
    https://github.com/andrii2g/c3-linearization-tracer
[3] mosckital/python-mro-language-server  
    https://github.com/mosckital/python-mro-language-server
[4] riga/mermaidmro  
    https://github.com/riga/mermaidmro
[5] Python - how to access instance properties in parent classes with super(<class>, self)?  
    https://stackoverflow.com/questions/66312714/python-how-to-access-instance-properties-in-parent-classes-with-superclass
[6] Alessandro-Vanzellotti/Parenthesis_Checker  
    https://github.com/Alessandro-Vanzellotti/Parenthesis_Checker
[7] Dynamically rethrowing self-defined C++ exceptions as Python exceptions using SWIG  
    https://stackoverflow.com/questions/15006048/dynamically-rethrowing-self-defined-c-exceptions-as-python-exceptions-using-sw
[8] hirarehman161/Gender-and-Parental-Education-Effects-on-Student-Test-Performance  
    https://github.com/hirarehman161/Gender-and-Parental-Education-Effects-on-Student-Test-Performance
