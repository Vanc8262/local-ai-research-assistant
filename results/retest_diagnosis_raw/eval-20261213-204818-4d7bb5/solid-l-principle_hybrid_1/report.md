# What does the 'L' in the SOLID object-oriented design principles require, and who first stated it?

The 'L' in the SOLID object-oriented design principles stands for the **Liskov Substitution Principle (LSP)** [5, 9].

### What it Requires
Practically, the Liskov Substitution Principle requires that objects of a superclass (or base class) must be replaceable with objects of its subclasses (derived types) without breaking the application or altering the correctness and behavior of the program [2, 5, 7, 8]. In simple terms, a client consuming a superclass or interface should not need to know or care about the underlying concrete implementation [3, 7].

To achieve this, subclasses must uphold the behaviors, properties, and expectations of their parent class rather than violating them [4, 5]:
* Subclasses must behave in the same general way as the superclass [2].
* Overridden methods in a subclass must accept the same input parameter values (or less restrictive validation rules) without enforcing stricter ones that could trigger unexpected exceptions [2].
* Formally, as defined by Barbara Liskov and Jeannette Wing, if $\Phi(x)$ is a property provable about objects $x$ of type $T$, then $\Phi(y)$ should be true for objects $y$ of type $S$, where $S$ is a subtype of $T$ [2, 3, 6, 7, 9].

### Who First Stated It
The principle was first introduced by computer scientist **Barbara Liskov** in a 1987 conference keynote address titled "Data abstraction and hierarchy" [2, 3, 4, 6, 9]. It was later formally defined in greater detail in a 1994 paper co-authored by Barbara Liskov and Jeannette Wing [2, 3, 6].

## Sources

[1] SOLID Principles Explained With Examples  
    https://vickybytes.com/blog/solid-principles-explained-examples
[2] SOLID Design Principles Explained- Stackify  
    https://stackify.com/solid-design-liskov-substitution-principle
[3] Medium  
    https://medium.com/@SwatiKp/liskovs-substitution-principle-let-s-discuss-something-other-than-squares-and-rectangles-2921ea05c095
[4] Liskov substitution principle | Computer Science | Research Starters | EBSCOhost  
    https://www.ebsco.com/research-starters/computer-science/liskov-substitution-principle
[5] Understanding SOLID Principles in Object-Oriented Design – MindStick  
    https://www.mindstick.com/interview/34041/understanding-solid-principles-in-object-oriented-design
[6] Liskov substitution principle - Wikipedia  
    https://en.wikipedia.org/wiki/Liskov_substitution_principle
[7] Liskov Substitution Principle Explained - SOLID Design Principles | Example Code | InterviewDOT  
    https://www.youtube.com/watch?v=IFyf1vpdm2Y
[8] The Liskov Substitution Principle  
    https://www.cs.utexas.edu/~downing/papers/LSP-1996.pdf
[9] Liskov Substitution Principle - Getting Solid with SOLID – Part 3  
    https://www.seeleycoder.com/blog/solid-part-3-liskov-substitution-principle
