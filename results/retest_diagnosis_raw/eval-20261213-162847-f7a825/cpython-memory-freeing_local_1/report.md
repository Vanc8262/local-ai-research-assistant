# How does CPython free the memory of objects that are no longer used, including groups of objects that point to each other?

CPython manages memory automatically using both reference counting and garbage collection [5]. Reference counting handles many objects, but because of this, CPython also uses a cyclic garbage collector to address problems with reference cycles [5]. While reference counting handles many objects, it has problems with reference cycles [5]. In an experiment, even after deleting objects 'a' and 'b', both objects might still be alive if they are part of a reference cycle [5]. When `gc.collect()` is manually run, the two unreachable objects are collected after it runs [5]. Leak detectors often repeat calls and look at trends, using `gc.collect()` calls after dropping each reference to ensure that not everything is freed by just the first pass [6].

## Sources

[1] An In-memory Embedding of CPython for Offensive Use  
    https://doi.org/10.1109/spw53761.2021.00055
[2] mehdipanjwani7-glitch/qsbr-cut  
    https://github.com/mehdipanjwani7-glitch/qsbr-cut
[3] CONCURDEP: Event-Guided Analysis of Dependency Invalidation in CPython Concurrency  
    https://arxiv.org/abs/2609.28608
[4] initial-d/pymm-artifact  
    https://github.com/initial-d/pymm-artifact
[5] avalati/cpython-reference-counting  
    https://github.com/avalati/cpython-reference-counting
[6] agentscope-ai-java/pyrefaudit  
    https://github.com/agentscope-ai-java/pyrefaudit
[7] AILSTL/CPython  
    https://github.com/AILSTL/CPython
[8] Instrumenting CPython with DTrace and SystemTap  
    http://127.0.0.1:8090/content/devdocs_en_python_2026-10/howto/instrumentation
[9] mjbryant/python-extension-gdb-example  
    https://github.com/mjbryant/python-extension-gdb-example
[10] wonderingabout/python-2.4-docker  
    https://github.com/wonderingabout/python-2.4-docker
