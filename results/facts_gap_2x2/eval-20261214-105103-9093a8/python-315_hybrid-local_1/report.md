# What are the main new features in Python 3.15?

Based on the documentation and sources for Python 3.15 (released on October 9, 2026), the release introduces a variety of new features, interpreter improvements, and performance enhancements across the language and standard library [1].

The main new features and changes in Python 3.15 include:

* **Explicit Lazy Imports:** One of the biggest additions is the support for explicit lazy imports, which help improve startup speed [1, 4, 6]. Developers can configure or trigger lazy imports using mechanisms like `sys.set_lazy_imports('all')` or the `__lazy_import__` equivalent, allowing modules to bind to a `LazyImportType` rather than being loaded eagerly [6].
* **Interpreter and UI Improvements:**
  * **Colored Output:** The interpreter help (`python --help`) and unraisable exceptions are now highlighted with color by default (controlled via environment variables) [3]. Additional color improvements have also been integrated into standard libraries like `argparse`, `ast`, `calendar`, `difflib`, `http.server`, and `pick` [1].
  * **`.start` Files for Executable Code Auditing:** Python 3.15 introduces `.start` files containing entry-point specifications (`pkg.mod:callable`) to audit pre-start executable code [1]. When found, import lines in `.pth` files are silently deprecated and ignored in favor of these startup files [1].
  * **Sentinel Built-in Type (PEP 661):** Added to provide a standard built-in type for sentinels [1, 4].
  * **UTF-8 Mode (PEP 686):** UTF-8 mode is enabled by default [3, 5].
* **JIT Performance:** The CPython Just-In-Time (JIT) compiler has hit significant performance milestones ahead of schedule, showing notable speedups (such as being roughly 11–12% faster on macOS AArch64 and 5–6% faster on x86_64 Linux compared to standard interpreters) [7].
* **Other Features:** Official documentation also highlights additions such as `frozendict` [4].
* **Deprecations and Removals:** Python 3.15 proceeds with cleanups, deprecations, and removals of older APIs (such as specific elements in `http.server`, `ctypes`, and various C-API functions) [1, 5, 8, 9].

## Sources

[1] What's new in Python 3.15 — Python 3.15.3 documentation  
    https://docs.python.org/3/whatsnew/3.15.html
[2] What's new in Python 3.15 — Python 3.15.3 documentation  
    https://docs.python.org/3/whatsnew/3.15.html
[3] What's new in Python 3.15 — Python 3.15.3 documentation  
    https://docs.python.org/3/whatsnew/3.15.html
[4] Python 3.15 Is Almost Here: The Features That Actually Matter  
    https://medium.com/@sumitv8004/python-3-15-is-almost-here-the-features-that-actually-matter-0e5d667ffbf7
[5] kkm-horikawa-blog-content/python-3.15-changes  
    https://github.com/kkm-horikawa-blog-content/python-3.15-changes
[6] Dynamic equivalent to the import statement in Python 3.15+  
    https://stackoverflow.com/questions/80017098/dynamic-equivalent-to-the-import-statement-in-python-3-15
[7] Python 3.15's JIT is now back on track  
    https://fidget-spinner.github.io/posts/jit-on-track.html
[8] Pending removal in Python 3.15  
    http://127.0.0.1:8090/content/devdocs_en_python_2026-10/deprecations/pending-removal-in-3.15
[9] Pending removal in Python 3.15  
    http://127.0.0.1:8090/content/devdocs_en_python_2026-10/deprecations/c-api-pending-removal-in-3.15
