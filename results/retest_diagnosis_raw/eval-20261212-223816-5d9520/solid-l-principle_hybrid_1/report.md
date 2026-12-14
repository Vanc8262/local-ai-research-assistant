# What does the 'L' in the SOLID object-oriented design principles require, and who first stated it?

The 'L' in the SOLID object-oriented design principles stands for the **Liskov Substitution Principle (LSP)** [1, 2, 8].

### What it Requires:
The principle requires that objects of a superclass (or base/parent class) must be replaceable with objects of a subclass (or derived class) without altering the correctness, behavior, or expected functionality of the program [2, 5, 7, 8]. In practical terms, this means:
* A subclass must be able to be used anywhere its parent class is expected, without the client code needing to know the difference [6, 8].
* Subclasses must adhere to the superclass's contract [5], meeting the same preconditions and postconditions as the base class [3].
* A derived class should not violate any capabilities or expected behaviors defined by the parent class (such as throwing unexpected exceptions or breaking existing logic) [3, 6, 7].

### Who First Stated It:
The principle was first introduced and formulated by **Barbara Liskov** in a 1987 conference keynote [1, 3, 8].

## Sources

[1] SOLID Is OOP for Dummies  
    https://www.yegor256.com/2017/03/28/solid.html
[2] Liskov Substitution Principle (LSP) – SOLID Principles in Java  
    https://www.linkedin.com/pulse/liskov-substitution-principle-lsp-solid-principles-java-de-silva-werjc
[3] SOLID Principles: (3) Liskov Substitution Principle - Secture  
    https://secture.com/en/solid-3-liskov-substitution-principle
[4] Mastering SOLID Principles in Python: Understanding Liskov Substitution Principle  
    https://www.linkedin.com/pulse/mastering-solid-principles-python-understanding-liskov-mahdi-jafari
[5] Software Design with SOLID Principles: Understanding the Liskov Substitution Principle  
    https://medium.com/@devpassion7/software-design-with-solid-principles-understanding-the-liskov-substitution-principle-5b40d1251be8
[6] SOLID Object Oriented Design  
    https://www.cs.nmsu.edu/~jcook/posters/SOLID.pdf
[7] Understanding SOLID Principles in Object-Oriented Design – MindStick  
    https://www.mindstick.com/interview/34041/understanding-solid-principles-in-object-oriented-design
[8] SOLID — “L” Liskov Substitution Principle (LSP) Explained  
    https://medium.com/@ShantKhayalian/liskov-substitution-principle-lsp-explained-9d4f66693e50
[9] https://hackernoon.com/solid-principles-of-object-oriented-design-and-architecture-ej2131u2  
    https://hackernoon.com/solid-principles-of-object-oriented-design-and-architecture-ej2131u2
[10] What is the solid principle, and how is it applied in object-oriented programming? - Software Engineering Experiences - Quora  
    https://softwareengineeringexperiences.quora.com/What-is-the-solid-principle-and-how-is-it-applied-in-object-oriented-programming
