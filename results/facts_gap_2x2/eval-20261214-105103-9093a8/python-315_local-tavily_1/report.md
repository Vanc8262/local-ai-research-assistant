# What are the main new features in Python 3.15?

New features in Python 3.15 include explicit lazy imports following PEP 810 and a new syntax for unpacking in comprehensions according to PEP 798 [1]. The standard library now includes a sampling profiler named Tachyon under profiling.sampling, while cProfile has been renamed to profiling.tracing [1]. Performance tests show that the speed of Python 3.15 is largely comparable to 3.14, though the experimental JIT achieved a 1.2x boost [1]. By introducing explicit lazy imports following PEP 810, modules can be loaded only when they are actually used, which should massively reduce startup costs for applications with heavy dependencies [1]. Additionally, the new unpacking syntax in comprehensions according to PEP 798 allows for more concise code [1]. These adjustments suggest that the language is increasingly focused on increasing efficiency in both program execution and writing [1].

Python 3.15 introduces five notable features: explicit lazy imports (PEP 810) that defer module execution until first use, a new built-in frozendict (PEP 814) for immutable hashable dictionaries, a built-in sentinel (PEP 661) for unambiguous placeholder values, unpacking inside comprehensions (PEP 798) for flattening nested structures, and Tachyon, a high-frequency sampling profiler (PEP 799) that can attach to running processes and sample up to 1,000,000 times per second [2]. Highlights include a built-in `sentinel` type, unpacking in comprehensions, `frozendict`, and an explicit option to import modules lazily [3]. The release also adds typing and C API improvements [3]. Python 3.15 brings a new built-in immutable dictionary, explicit lazy imports, unpacking inside comprehensions, a new Sentinel type, a significantly upgraded JIT compiler, better profiling tools, UTF 8 becomes the default encoding, and even improvements to Python's command line experience [4].

The headline features include PEP 798 for unpacking in comprehensions, PEP 829 for package startup files, PEP 799 adding the Tachyon sampling profiler, PEPs 803, 820, and 793 for free-threaded stable ABI, and PEP 831 for frame pointers turned on by default in builds [5]. Typing gets three changes too: PEPs 728, 747 and 800 [5]. The experimental JIT compiler, error messages and command-line colors were also improved [5]. The UTF-8 change matters most on Windows [5]. Code that relied on the old default encoding can switch back with `PYTHONUTF8=0` [5]. The JIT, a compiler that turns hot Python code into machine code while it runs, is now faster [14]. The official installers changed too [5]. Windows 64-bit builds now use the tail-calling interpreter, a faster way to run Python's main loop [5]. Linux Compatible puts that gain at 15-20%, and up to 40% for small, long-running pure-Python scripts [5]. The official macOS installers now include free-threading support by default [5]. Free threading lets Python run code on several CPU cores at once without the global interpreter lock [5].

Main new features include PEP 686 changing the default encoding to UTF-8 [6]. PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy_imports command-line option and the PYTHON_LAZY_IMPORTS environment variable, supports functions such as sys.set_lazy_imports(), and allows lazy imports only at module scope [6]. PEP 814 adds the built-in type frozendict, which is immutable, is not a subclass of dict [6]. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats [6]. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions when an object does not have a certain attribute but a similar attribute is available through one of its members [6]. The command-line output has richer colors [6].

Python 3.15 introduces explicit lazy imports, built-in immutable dictionaries, a new sentinel type, unpacking in comprehensions, and improvements to the experimental JIT compiler [7]. Explicit Lazy Imports (PEP 810): This allows for significantly faster startup times by deferring the loading of modules until they are actually accessed [11]. Immutable Mappings (PEP 814): The introduction of a `frozendict` built-in provides a native way to handle read-only dictionaries, improving memory safety and hashability [11]. The Sentinel Built-in (PEP 661): A long-awaited feature that standardizes the "missing value" pattern [11]. Unpacking in Comprehensions (PEP 798): Extending the flexibility of list, set, and dict comprehensions [11]. UTF-8 by Default (PEP 686): Removing legacy encoding hurdles across different operating systems [11]. JIT Compiler Optimizations: The Just-In-Time compiler has seen a performance increase of roughly 8–9% on x86-64 Linux architectures [11].

Python 3.15 also removes old modules and APIs such as `sre_compile`, `CGIHTTPRequestHandler` and `typing.ByteString` [14]. Python 3.15 introduces several changes compared with Python 3.14 [15]. Some of the major highlights include explicit lazy imports to defer module loading [15]. A new immutable `frozendict` type [15]. Unpacking support in comprehensions [15]. A built-in `sentinel` type [15]. UTF-8 as the default encoding [15]. Improvements to the experimental JIT compiler [15]. A dedicated profiling package [15]. New typing features and improved error messages [15].

Major new features include PEP 810: Explicit lazy imports for faster startup times [17]. PEP 814: Add `frozendict` built-in type [17]. PEP 661: Add `sentinel` built-in type [17]. PEP 798: Unpacking in comprehensions [17]. PEP 686: Python now uses UTF-8 as the default encoding [17]. PEP 829: Package startup configuration files [17]. PEP 799: Tachyon: High frequency statistical sampling profiler [17]. PEP 799: A dedicated profiling package for organizing Python profiling tools [17]. More color [4]. PEP 728: `TypedDict` with typed extra items [17]. PEP 747: Annotating type forms with `TypeForm` [17]. PEP 800: Disjoint bases in the type system [17]. PEP 803, 820, 793: Stable ABI for free-threaded builds and related C API [17]. PEP 782: A new `PyBytesWriter` C API to create a Python bytes object [17]. PEP 788: Protection against finalization in the C API [17]. PEP 831: Frame pointers are enabled by default for improved system-level observability [17].

The JIT (Just-In-Time) compiler, which was introduced experimentally in Python 3.13, has taken a further leap forward in 3.15 [18]. According to benchmark results, performance improvements in geometric mean have been confirmed at approximately 8-9% on x86-64 Linux environments and 12-13% on AArch64 macOS environments [18]. In addition to adopting LLVM 21 as a build-time dependency, this speedup is supported by optimizations in register allocation and the introduction of a new trace frontend [18]. In particular, a wider range of code paths than before, such as object creation, generators, and overloaded operators, are now targets for the JIT [18]. Furthermore, for 64-bit Windows binaries, a 'tail-calling interpreter' utilizing new features of MSVC 18 has been adopted, with some cases showing up to a 40% speedup in pure Python scripts [18]. These improvements allow developers to benefit from performance gains simply by migrating to the latest interpreter without rewriting their code [18]. The development team is also making flexible policy changes for the sake of stability [18]. The 'Incremental Garbage Collector (GC)', which was introduced experimentally in Python 3.14, has been reverted to the traditional 'Generational GC' in 3.15 [18].

One of the biggest goals of recent Python releases has been performance improvement [26]. Python 3.15 introduces several interpreter optimizations that reduce execution overhead and improve runtime efficiency [26]. Even small performance improvements can translate into significant savings at scale [26]. Python has steadily improved its error reporting, and Python 3.15 takes it further [26]. Developers now receive more precise and actionable feedback when exceptions occur [26]. Better autocomplete [26]. Safer refactoring [26]. Improved code readability [26]. Stronger static analysis [26]. Large codebases especially benefit from these improvements [26]. Asynchronous programming is now a core part of modern backend development [26]. Python 3.15 continues improving the asyncio ecosystem [26].

Among the most important new features in Python 3.15 are delayed imports for faster application startup [24]. Improved experimental JIT compiler [24]. UTF-8 used by default for text encoding [24]. New data types, such as frozendict and sentinel [24]. Advanced tools for identifying performance issues [24]. Clearer error messages [24]. Improvements for parallel execution and Python extensions [24]. Lazy Imports does not guarantee that all applications will be accelerated [24]. Results depend on the project architecture and how modules are used [24]. Version 3.15 brings significant optimizations to the experimental Just-In-Time (JIT) compiler [24]. It aims to speed up the execution of certain code sequences by compiling them at runtime [24]. For example, a developer can use such an object for configurations or parameter sets that should not be accidentally changed [24]. The benefits include more predictable application behavior and reduced risk of unintended changes [24]. Another novelty is the introduction of the sentinel type [24]. This allows the explicit representation of special values used in program logic [24].

## Sources

[1] Python 3.15 Released with New Features and JIT Boost  
    https://ai-brainer.com/news/python-3-15-released-with-new-features-and-jit-boost-2026-10-12
[2] The 5 most exciting new features of Python 3.15 | daily.dev  
    https://daily.dev/posts/the-5-most-exciting-new-features-of-python-3-15-re8ckayf7
[3] Key Features in Python 3.15 · Learning blog  
    https://blog.juanbretti.com/en/posts/2026-10-11_novedades_python_315
[4] Python 3.15 Is About to Change Python 🤯  
    https://www.youtube.com/watch?v=rxaDxyPUoSY
[5] Python 3.15.0 new features: lazy imports, frozendict, JIT  
    https://techaiwire.com/articles/python-3-15-0-released-lazy-imports-frozendict-jit
[6] Python 3.15.0（The stable release of the Python language released in 2026.）_Baiduwiki  
    https://baike.baidu.com/en/item/Python%203.15.0/6706126
[7] Python 3.15 Released: New Features Every Python Developer Should Know ~ Computer Languages (clcoding)  
    https://www.clcoding.com/2026/10/python-315-released-new-features-every.html
[8] Python 3.15 features: The Ultimate Guide to New Changes  
    https://runfreetools.com/blog/python-3-15-features
[9] Python 3.15.0 (final) is here! | Python Insider  
    https://blog.python.org/2026/10/python-3150-final-is-here#this-is-the-stable-release-of-python-3150
[10] Python 3.15.0 beta 1 is here! | Python Insider  
    https://blog.python.org/2026/05/python-3150-beta-1
[11] Python 3.15 Features Locked in June 2026 Feature Freeze | Enterprise Unified LLM API Gateway (One Key for All Models) | n1n.ai  
    https://explore.n1n.ai/blog/python-3-15-feature-freeze-june-2026-updates-2026-06-09
[12] Python 3.15 Release Date, Features & How to Upgrade | Pandromeda  
    https://pandromeda.com/software/python-315-release-date-new-features-and-how-to-upgrade
[13] Episode #313: Python 3.15: Exploring the New Features –...  
    https://daily.dev/posts/episode-313-python-3-15-exploring-the-new-features-the-real-python-podcast-zybohgo0h
[14] Python Release Notes 2026: 5 Best Python 3.15 Features  
    https://www.skakarh.com/blog/python-3-15-0b2-released
[15] Python 3.15.0 Released: New Features, Improvements, and Practical Examples ~ Computer Languages (clcoding)  
    https://www.clcoding.com/2026/10/python-3150-released-new-features.html
[17] Python 3.15.0 (final) is here! | Python Insider  
    https://blog.python.org/2026/10/python-3150-final-is-here#significant-improvements-in-the-standard-library
[18] [Explanation] New Features in Python 3.15｜Yoshi_it  
    https://note.com/natty_toucan386/n/nea217020c1e4?hl=en-US
[19] Python 3.15: New Features & Updates  
    https://www.codetrade.io/blog/python-3-15
[20] Python 3.15: Cool New Features for You to Try – Real Python  
    https://realpython.com/python315-new-features
[21] Medium  
    https://medium.com/@suganthi2496/whats-new-in-python-3-15-features-every-developer-should-know-67e5bfeef6e4
[22] Medium  
    https://medium.com/@sumitv8004/python-3-15-is-almost-here-the-features-that-actually-matter-0e5d667ffbf7
[23] Medium  
    https://medium.com/codetodeploy/python-3-15-is-a-much-bigger-deal-than-it-looks-9-features-worth-using-in-2026-2e4f19d97696
[24] Python 3.15 has been released, find out what's new - Refurbished Computers - ComputerShop.EURefurbished Computers – ComputerShop.EU  
    https://computershop.eu/blog/python-3-15-has-been-released-find-out-whats-new
[26] Medium  
    https://medium.com/@suganthi2496/whats-new-in-python-3-15-features-every-developer-should-know-67e5bfeef6e4
[27] Python 3.15: New Features, Updates & Changes  
    https://www.bacancytechnology.com/blog/python-3-15
[28] Feature freeze for Python 3.15 as first beta released  
    https://theregister.com/devops/2026/05/11/feature-freeze-for-python-315-as-first-beta-released/5237934
[29] Python 3.15.0 alpha 7 | Python Insider  
    https://blog.python.org/2026/03/python-3150-alpha-7
[30] Python 3.15.0 alpha 3 | Python Insider  
    https://blog.python.org/2025/12/python-3150-alpha-3
