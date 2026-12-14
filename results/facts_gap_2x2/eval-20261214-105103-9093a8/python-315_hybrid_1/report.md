# What are the main new features in Python 3.15?

Python 3.15 introduces a wide-ranging set of improvements spanning language syntax, core interpreter performance, standard library tools, and developer experience [1, 14, 25].

### 1. Core Language and Built-in Additions
* **Explicit Lazy Imports (PEP 810):** Developers can now use the new `lazy` keyword or command-line options to defer module execution and loading until it is actually accessed, helping significantly reduce cold-start and startup times for large applications and command-line tools [3, 8, 9, 22].
* **`frozendict` Built-in (PEP 814):** A new built-in immutable, hashable mapping type whose contents cannot be changed after creation, inheriting from `object` rather than `dict` [3, 8, 17].
* **`sentinel` Built-in (PEP 661):** Provides a standardized, unambiguous built-in type to create unique sentinel values, improving default-argument handling and clearing up "no value" cases previously managed with `None` [3, 9, 11].
* **Unpacking in Comprehensions (PEP 798):** Extends Python syntax so that `*` and `**` unpacking operators work inside list, set, dict, and generator comprehensions (e.g., flattening lists or merging dictionaries) [3, 11, 17].

### 2. Interpreter and Performance Enhancements
* **UTF-8 as Default Encoding (PEP 686):** Python now defaults to UTF-8 for text I/O and encoding everywhere, minimizing platform-specific text-encoding surprises—particularly on Windows [1, 11, 12].
* **Upgraded Experimental JIT Compiler:** The experimental Just-In-Time compiler has received significant optimizations, yielding measurable speedups (such as an 8–9% geometric-mean performance boost on x86-64 Linux and 12–13% on AArch64 macOS) [11, 15].
* **Interpreter and Build Optimizations:** Windows 64-bit binaries now utilize a tail-calling interpreter for faster execution of the main loop, and macOS installers include free-threading support by default [1, 4]. Meanwhile, a Stable ABI for free-threaded builds (PEP 803) allows C-extensions to run across versions without recompilation [11, 12]. Frame pointers (PEP 831) are also enabled by default to improve system-level observability [1].

### 3. Standard Library and Developer Experience
* **New Profiling Package & Tachyon (PEP 799):** Standardizes profiling tools into a dedicated package and introduces *Tachyon*, a high-frequency statistical sampling profiler capable of near-zero-overhead sampling up to 1,000,000 times per second on running processes [2, 3, 11].
* **Better Error Messages and REPL:** Error reporting has been enhanced, providing smarter suggestions for missing attributes (including nested attributes or recognizing methods from other languages) alongside a friendlier interactive REPL and richer colors in command-line outputs [1, 8, 10, 14].
* **Typing Improvements:** Features include `TypeForm` for annotating type expressions (PEP 747), `TypedDict` updates supporting closed structures and typed extra items (PEP 728), and disjoint bases in the type system (PEP 800) [2, 11].

## Sources

[1] What’s new in Python 3.15  
    https://docs.python.org/3/whatsnew/3.15.html
[2] Python 3.15.0 (final) is here! | Python Insider  
    https://blog.python.org/2026/10/python-3150-final-is-here#this-is-the-stable-release-of-python-3150
[3] The 5 most exciting new features of Python 3.15 | daily.dev  
    https://daily.dev/posts/the-5-most-exciting-new-features-of-python-3-15-re8ckayf7
[4] Python 3.15.0 new features: lazy imports, frozendict, JIT  
    https://techaiwire.com/articles/python-3-15-0-released-lazy-imports-frozendict-jit
[5] Python 3.15 Released with New Features and JIT Boost  
    https://ai-brainer.com/news/python-3-15-released-with-new-features-and-jit-boost-2026-10-12
[6] Key Features in Python 3.15 · Learning blog  
    https://blog.juanbretti.com/en/posts/2026-10-11_novedades_python_315
[7] Python 3.15 Is About to Change Python 🤯  
    https://www.youtube.com/watch?v=rxaDxyPUoSY
[8] Python 3.15.0（The stable release of the Python language released in 2026.）_Baiduwiki  
    https://baike.baidu.com/en/item/Python%203.15.0/6706126
[9] Python 3.15 Released: New Features Every Python Developer Should Know ~ Computer Languages (clcoding)  
    https://www.clcoding.com/2026/10/python-315-released-new-features-every.html
[10] Python 3.15: Cool New Features for You to Try – Real Python  
    https://realpython.com/python315-new-features
[11] Python 3.15 features: The Ultimate Guide to New Changes  
    https://runfreetools.com/blog/python-3-15-features
[12] Python 3.15 features: The Ultimate Guide to New Changes  
    https://runfreetools.com/blog/python-3-15-features
[13] Python 3.15.0 new features: lazy imports, frozendict, JIT  
    https://techaiwire.com/articles/python-3-15-0-released-lazy-imports-frozendict-jit
[14] Python 3.15: New Features, Updates & Changes  
    https://www.bacancytechnology.com/blog/python-3-15
[15] Python 3.15.0 beta 1 is here! | Python Insider  
    https://blog.python.org/2026/05/python-3150-beta-1
[16] Python 3.15 Features Locked in June 2026 Feature Freeze | Enterprise Unified LLM API Gateway (One Key for All Models) | n1n.ai  
    https://explore.n1n.ai/blog/python-3-15-feature-freeze-june-2026-updates-2026-06-09
[17] Python 3.15 Release Date, Features & How to Upgrade | Pandromeda  
    https://pandromeda.com/software/python-315-release-date-new-features-and-how-to-upgrade
[18] Episode #313: Python 3.15: Exploring the New Features –...  
    https://daily.dev/posts/episode-313-python-3-15-exploring-the-new-features-the-real-python-podcast-zybohgo0h
[19] Python Release Notes 2026: 5 Best Python 3.15 Features  
    https://www.skakarh.com/blog/python-release-notes
[20] Python Release Notes 2026: 5 Best Python 3.15 Features  
    https://www.skakarh.com/blog/python-3-15-0-beta-4
[21] Python 3.15 Released: New Features Every Python Developer Should Know ~ Computer Languages (clcoding)  
    https://www.clcoding.com/2026/10/python-315-released-new-features-every.html
[22] Python 3.15 Release Notes: Key Features and Changes | Umer Ejaz posted on the topic | LinkedIn  
    https://www.linkedin.com/posts/umerejazdev_what-python-315-changes-for-you-activity-7515393564793659392-3gck
[23] Python 3.15 Release Date, Features & How to Upgrade | Pandromeda  
    https://pandromeda.com/software/python-315-release-date-new-features-and-how-to-upgrade
[24] Medium  
    https://medium.com/@virtualik/python-3-15-is-coming-lazy-imports-frozendict-better-profiling-a-faster-jit-and-more-47c7a11efe81
[25] Medium  
    https://medium.com/@suganthi2496/whats-new-in-python-3-15-features-every-developer-should-know-67e5bfeef6e4
[26] Python 3.15 has been released, find out what's new - Refurbished Computers - ComputerShop.EURefurbished Computers – ComputerShop.EU  
    https://computershop.eu/blog/python-3-15-has-been-released-find-out-whats-new
[27] Feature freeze for Python 3.15 as first beta released  
    https://theregister.com/devops/2026/05/11/feature-freeze-for-python-315-as-first-beta-released/5237934
