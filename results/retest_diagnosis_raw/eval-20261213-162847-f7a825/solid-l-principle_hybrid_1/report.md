# What does the 'L' in the SOLID object-oriented design principles require, and who first stated it?

The 'L' in the SOLID object-oriented design principles stands for the **Liskov Substitution Principle (LSP)** [2], [3].

### What it Requires
The principle requires that objects of a superclass (or base type) must be replaceable with objects of a subclass (or subtype) without altering the correctness, behavior, or desirable properties of the program, and without breaking the application [2], [3], [4], [6], [7]. In simpler terms:
* Derived classes must retain the functionality of their parent class and fit into any context expecting the parent class without causing unexpected behavior, errors, or requiring the client code to explicitly check for specific derived types [1], [2], [10].
* A subclass must adhere to its superclass's contract, meaning it cannot replace or violate the parent's functionality [1], [6].

### Who First Stated It
The concept was first introduced by computer scientist **Barbara Liskov** during a conference keynote address in 1987 [2], [6], [7], [9]. She later provided a formal mathematical/substitutability definition alongside Jeannette Wing in 1994 [7]. Additionally, Robert C. Martin popularized a more practical, widely understood interpretation of the principle (often phrased as "subtypes must be substitutable for their base types") to help developers map the principle to real-world software projects [4], [9].

## Sources

[1] The Liskov Substitution Principle - SOLID in C#  
    https://www.exceptionnotfound.net/simply-solid-the-liskov-substitution-principle
[2] SOLID — “L” Liskov Substitution Principle (LSP) Explained  
    https://medium.com/@ShantKhayalian/liskov-substitution-principle-lsp-explained-9d4f66693e50
[3] Understanding SOLID Principles in Object-Oriented Design – MindStick  
    https://www.mindstick.com/interview/34041/understanding-solid-principles-in-object-oriented-design
[4] Liskov Substitution Principle | SOLID Principles Succinctly  
    https://www.syncfusion.com/succinctly-free-ebooks/solidprinciplessuccinctly/liskov-substitution-principle
[5] Liskov Substitution Principle in Java | Baeldung  
    https://www.baeldung.com/java-liskov-substitution-principle
[6] Software Design with SOLID Principles: Understanding the Liskov Substitution Principle  
    https://medium.com/@devpassion7/software-design-with-solid-principles-understanding-the-liskov-substitution-principle-5b40d1251be8
[7] Liskov’s Substitution Principle — Let’s discuss something other than Squares and Rectangles.  
    https://www.linkedin.com/pulse/liskovs-substitution-principle-lets-discuss-something-swati-kp
[8] SOLID Principles Explained With Examples  
    https://vickybytes.com/blog/solid-principles-explained-examples
[9] SOLID Principles by Examples: Liskov Substitution Principle  
    https://dzone.com/articles/solid-principles-by-examples-liskov-substitution-p
[10] SOLID: Liskov Substitution Principle  
    https://www.andybutland.dev/2020/07/solid-liskov-substitution-principle.html
