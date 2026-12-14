# How does Python decide which parent class to search first when a class inherits from several base classes?

Python determines which parent class to search first by using the C3 linearization method to establish the method resolution order (MRO) [2, 5, 7]. According to [2], Python now employs the C3 linearization method specifically to determine the method resolution order (MRO). The MRO must be consistent with the local multiple-inheritance order, and the algorithm incorporates a local parents list to verify this consistency [2]. This C3 algorithm is used predominantly to obtain a stable linearization of a multiple inheritance hierarchy in object-oriented programming [7].

## Sources

[1] method resolution order - how does C3 algorithm for mro in pytho…  
    https://stackoverflow.com/a/59508555
[2] why does python require the preservation of the order in multiple inheritance?  
    https://stackoverflow.com/questions/59972378/why-does-python-require-the-preservation-of-the-order-in-multiple-inheritance
[3] Python multiple inheritance and MRO  
    https://stackoverflow.com/questions/41825723/python-multiple-inheritance-and-mro
[4] The C3 linearization algorithm for method resolution in multiple…  
    http://cs.stackexchange.com/a/80111
[5] pilosus/c3linear  
    https://github.com/pilosus/c3linear
[6] federicobond/c3-linearization  
    https://github.com/federicobond/c3-linearization
[7] maksimr/c3mro  
    https://github.com/maksimr/c3mro
[8] Creating a genetic algorithm crossover function for 1:1 maps  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/47643/creating-a-genetic-algorithm-crossover-function-for-1-1-maps
