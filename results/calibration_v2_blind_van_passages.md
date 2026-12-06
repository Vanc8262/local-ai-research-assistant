# Referee calibration v2: blind label check

20 of the v2 holdout pairs, drawn with seed 20261207. Nothing here shows anyone's label or notes. Put `supported`, `not_supported` or `unclear` in the `label` column of `calibration_v2_blind_van.csv` (one of those three words only) and your name in `labeller`.

Rule (agreed 2026-11-29): judge only against the passages of this one source, not against what you know is true. `supported` when the source backs the sentence's main point, unless the sentence adds a specific checkable fact the source doesn't give: a number or range, a version, a named feature, tool or quoted phrase, or something the source contradicts. Vague wording, emphasis and incompleteness don't count against it. A sentence whose main point isn't in this source (including remarks about what other sources say) is `not_supported`. `unclear` only when you can't tell. A quoted phrase must appear in the source, allowing case, punctuation and singular or plural.

The passages are the windows the referee reads from the stored source text. If they don't settle it, the full stored text is in the run folder named in the CSV (`runs/<run_id>/pages/<index>.txt` or `sources.json`).


## v040: source [1] What is the ReAct Agent Pattern? Reasoning and Acting in LLMs | Decagon

Question (react-pattern): What is the ReAct prompting pattern for LLM agents?

Sentence: Tool Call Loops: A common failure is when the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer .

> step's output feeds the next. Unlike ReAct, the sequence is determined at design time rather than dynamically at inference time. See prompt chaining for a direct comparison. Failure modes in ReAct agents ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference. Reasoning trace drift is a

> ructure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results

> it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.

> der_id="8842"). Observation: Order 8842, placed 2026-06-10, status: Shipped, carrier: FedEx, tracking: 794687. Thought: I have the status. The order has shipped. Answer: Order 8842 shipped on June 10th via FedEx with tracking number 794687. Each step is visible in the model's context, creating an interpretable reasoning trail. How the Thought-Action-Observation cycle works The ReAct loop is powered by function calling capabilities in modern LLMs combined with a prompting structure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular too

> xplicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then generates the next Thought based on the updated context. The explicit Thought step is the key differentiator from simpler tool-using patterns. A model that calls tools without generating explicit reasoning may select tools correctly on straightforward tasks but struggles on tasks requiring multi-step logic or error recover

> ol-using patterns. A model that calls tools without generating explicit reasoning may select tools correctly on straightforward tasks but struggles on tasks requiring multi-step logic or error recovery. When the Thought is explicit, the model can recognize inconsistencies in prior observations, decide to retry a failed action with different parameters, or determine that it has reached a dead end and should fall back to a different strategy. ReAct vs other agent architectures ReAct is not the only agent architecture. Understanding when to use it requires contrast with alternatives: Plan-and-Execute: A two-phase approach where the model first generates a complete plan and then executes each st

> The ReAct agent pattern (short for Reasoning and Acting) is an LLM prompting and inference architecture in which the model alternates between generating explicit reasoning traces ("Thought" steps) and executing tool calls ("Action" steps), with the results of those tool calls ("Observation" steps) fed back into the model's context before the next reasoning step. This interleaved loop continues until the model determines it has sufficient information to produce a final answer. First described in [...] The ReAct loop is powered by function calling capabilities in modern LLMs combined with a prompting structure that elicits explicit reasoning before each action. The system prompt instructs the model to produce a Thought before each Action — articulating what it knows, what it needs, and why it is choosing a particular tool. The Action is a structured tool call with typed parameters. The Observation is the tool's return value, injected into the context by the orchestration layer. The model then [...] ReAct agents fail in characteristic ways. Tool call loops are a common failure: the model enters a cycle of calling the same tool repeatedly with slightly different parameters, never converging on an answer. This is especially common when the tool returns unexpected data formats or empty results that the model interprets as requiring further investigation. Production ReAct agents require explicit loop detection and maximum-step limits to prevent runaway inference.

Label: 


## v027: source [6] Understanding AWS Well-Architected Framework | HackerNoon

Question (aws-pillars): What are the pillars of the AWS Well-Architected Framework and what does each one cover?

Sentence: This pillar is a key part of all three pillars .

> mphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions around the world so you can run your business anywhere on Earth without worrying about data center location or distance from customers or partners. Performance Efficiency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your re

> iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your requirements for reliability and cost optimization, then you need to ensure that your application can handle high volumes of data in real-time. The same goes for security: If you want your application to be secure from external threats such as hackers or other intruders (for example), then it's important for them not only to look at their own internal security measures but also make sure they're not vulnerable to attacks from outside sources as well. Cost Optimization Pillar of AWS Well-Architecte

> ons themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions around the world so you can run your business anywhere on Earth without worrying about data center location or distance from customers or partners. Performance Efficiency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your re
> ...
> iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part

> ll three pillars. This means that if you want to meet your re
> ...
> iciency Pillar of AWS Well-Architected Framework The performance efficiency pillar of the AWS Well-Architected Framework is a key part of all three pillars. This means that if you want to meet your requirements for reliability and cost optimization, then you need to ensure that your application can handle high volumes of data in real-time. The same goes for security: If you want your application to be secure from external threats such as hackers or other intruders (for example), then it's important for them not only to look at their own internal security measures but also make sure they're not vulnerable to attacks from outsid

> re & Development Teams (EA&D), Logistics & Supply Chain Management (L&S), Product Engineering & Operations (PE&O), Technology Partnerships & Partnerships Business Units (TP&PBU). Reliability Pillar of the AWS Well-Architected Framework Reliability is a key component of the AWS Well-Architected Framework. Reliability is defined as “the ability to meet service level agreements (SLAs)” in your cloud environment. The AWS Well-Architected Framework has been created with reliability in mind, with an emphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfol

> e applications. What is the AWS Well-Architected Framework The AWS Well-Architected Framework is a set of principles and best practices that help you design, build, and operate applications on AWS. It helps you build applications that are secure, reliable, performant, cost-effective, and easy to operate. The Well-Architected Framework was developed by the AWS Security Team in collaboration with other teams across the company including Data Center Operations (DCOps), DevOps, Enterprise Architecture & Development Teams (EA&D), Logistics & Supply Chain Management (L&S), Product Engineering & Operations (PE&O), Technology Partnerships & Partnerships Business Units (TP&PBU). Reliability Pillar of

> Understanding AWS Well-Architected Framework Too Long; Didn't Read The AWS Well-Architected Framework is a set of best practices for building Amazon Web …
> ...
> mphasis on high availability and resiliency at every layer of your application stack – from the hardware up to infrastructure and applications themselves. The Amazon Web Services (AWS) service portfolio consists of over 150 services that provide highly scalable compute capacity and reliable storage across multiple zones within regions arou

Label: 


## v038: source [5] FlashAttention: Making Attention 7x Faster Without Sacrificing Accuracy

Question (flash-attention): How does FlashAttention speed up attention in transformers?

Sentence: The computation proceeds in a double-loop over blocks of K/V and Q/O .

> he introduction of the Transformer. Alas, as the German saying goes, “Besser spät als nie”, better late than never. Let’s see how FlashAttention fixes this mess. FlashAttention Under the hood, FlashAttention uses 3 tricks, (1) Tiling, (2) Recomputation and (3) kernel fusion. Let’s take a look at how these work next. Tiling The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer

> atest Discussions Ready for more? Subscribe © 2026 Samuel Flender · Privacy ∙ Terms ∙ Collection notice Start your Substack Get the app Substack is the home for writing, podcasting, and media founders.
> 
> The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works:

> s is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: FlashAttention, which computes the attention scores O block by block, without requiring to keep the entire attention matrix in memory. Green blocks are stored on HBM and orange blocks on SRAM. At first, it may be a bit surprising that tiling works for softmax, because softmax requires the knowledge of all inputs for its denominator. Luckily, there is a mathematical trick cal

> e block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: [...] where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout.
> 
> Importantly, even though the inputs and outputs are of dimension Nxd, the intermediate steps (i.e. the attention matrix) are all of dimension NxN, which introduces a memory footprint that scales quadratically with sequence length. [...] ```
> softmax( [A,B] ) = [ a softmax(A) + b softmax(B) ] 
> ```
> 
> where a and b are simply some extra statistics w

> ntion implementation by 7.6x runtime! This was an enormous breakthrough which not only enabled much faster models but also paved the way for even faster attention implementations. FlashAttention was not just an epsilon-improvement, it was a rare paradigm shift, and we’re just beginning to see its implications. Let’s take a look at how it works. Machine Learning Frontiers is a reader-supported publication. To receive new posts and support my work, consider becoming a free or paid subscriber. Subscribe The problem with attention Attention computation steps in standard implementations. From Tri’s presentation . As a very brief reminder, self-attention is a sequence-to-sequence operation that ta

> cribe The problem with attention Attention computation steps in standard implementations. From Tri’s presentation . As a very brief reminder, self-attention is a sequence-to-sequence operation that takes as input three matrices (that are derived from the input token sequence using projections), K, the “key” matrix, Q, the “query” matrix, V, the “value” matrix, all of which have dimension N x d (sequence length x attention dimension). The output is given by O = AV = Dropout(Softmax(Mask(QK^T)))V, where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout. Importantly, even though the inputs and outputs are o

> The strategy in FlashAttention is to simply rewrite the attention computation such that we never have to keep the entire NxN attention matrix in memory in the first place. This is possible with a technique known as Tiling: we divide the inputs (K,Q,V) into blocks, and then compute the output O one block at a time. This can be implemented with a double-loop, where the outer loop runs over blocks of K and V, and the inner loop runs over blocks of Q and O. Here’s an illustration of how it works: [...] where the attention matrix A is simply a sequence of operations consisting of matrix multiplication (QK^T), causal masking, softmax, and dropout.
> 
> Importantly, even though the inputs and outputs are of dimension Nxd, the intermediate steps (i.e. the attention matrix) are all of dimension NxN, which introduces a memory footprint that scales quadratically with sequence length. [...] ```
> softmax( [A,B] ) = [ a softmax(A) + b softmax(B) ] 
> ```
> 
> where a and b are simply some extra statistics we can compute and store as we move through the blocks. This is also known as a “streaming softmax”, contrasting it from a traditional softmax where the entire input is given at once.
> 
> (If my math is right, then a and b are

Label: 


## v037: source [17] CAP Theorem in Distributed Systems

Question (cap-theorem): What does the CAP theorem say about distributed data stores?

Sentence: Other examples include MongoDB (with strong consistency settings) and HBase .

> munication breakdowns between nodes. Database Categories Based on CAP Theorem CP (Consistency and Partition Tolerance) Databases CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include: MongoDB (with strong consistency settings): Type: NoSQL (Document-based) CAP Preference: CP Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency. HBase : Type: NoSQL (Column-family based) CAP Preference: CP Rationale: HBase employs a master-slave architecture that favors consistency, even if it means rejecting some requests during partitions

> between nodes.
> 
> ## Database Categories Based on CAP Theorem
> 
> ### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include:
> 
> MongoDB (with strong consistency settings):
> 
>  Type: NoSQL (Document-based)
>  CAP Preference: CP
>  Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.
> 
> HBase: [...] Skip to content
> 
> 
> 
> # Navigating the CAP Theorem: A Guide to Selecting the Right Database
> 
>  Prachi Kothiyal
> 
> #### Jump to
> 
> The CAP theorem, a fundamental concept in distributed systems,

> consistency settings):
> 
>  Type: NoSQL (Document-based)
>  CAP Preference: CP
>  Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.
> 
> HBase: [...] Skip to content
> 
> 
> 
> # Navigating the CAP Theorem: A Guide to Selecting the Right Database
> 
>  Prachi Kothiyal
> 
> #### Jump to
> 
> The CAP theorem, a fundamental concept in distributed systems, posits that it’s impossible to simultaneously achieve Consistency (C), Availability (A), and Partition Tolerance (P) in a distributed database system. This principle plays a crucial role in guiding developers and architects in selecting the most appropriate database for their specific needs.

> ch as financial services, banking, or e-commerce order processing. CA (Consistency and Availability) Databases CA systems maintain consistency and availability but struggle with partition tolerance. These databases are suitable for environments where partitions are rare or non-existent. Examples include: MySQL (single-node setup): Type: Relational (SQL) CAP Preference: CA Rationale: In single-node configurations, MySQL maintains strong consistency and availability but doesn’t handle partitions due to its non-distributed nature. PostgreSQL (single-node configuration): Type: Relational (SQL) CAP Preference: CA Rationale: Similar to MySQL, PostgreSQL ensures consistency and availability in sing

> tolerance, potentially sacrificing consistency by returning stale or conflicting data. Examples include: Cassandra : Type: NoSQL (Column-family based) CAP Preference: AP Rationale: Cassandra prioritizes high availability and resilience to network issues, allowing for eventual consistency. Amazon DynamoDB : Type: NoSQL (Key-value) CAP Preference: AP Rationale: DynamoDB favors availability and partition tolerance, offering eventual consistency by default with options for strongly consistent reads. Riak : Type: NoSQL (Key-value) CAP Preference: AP Rationale: Riak focuses on maintaining system availability during partitions, allowing temporary data conflicts. AP systems are ideal for application

> ue to its non-distributed nature. PostgreSQL (single-node configuration): Type: Relational (SQL) CAP Preference: CA Rationale: Similar to MySQL, PostgreSQL ensures consistency and availability in single-node setups but lacks partition tolerance. CA systems are well-suited for mission-critical applications like financial systems or enterprise environments where network reliability can be assumed. AP (Availability and Partition Tolerance) Databases AP systems prioritize availability and partition tolerance, potentially sacrificing consistency by returning stale or conflicting data. Examples include: Cassandra : Type: NoSQL (Column-family based) CAP Preference: AP Rationale: Cassandra prioritiz

> 1. Consistency (C): All nodes in the system see the same data simultaneously, ensuring data accuracy.
> 2. Availability (A): The system remains operational and responsive, even if some nodes fail.
> 3. Partition Tolerance (P): The system continues to function despite network partitions or communication breakdowns between nodes.
> 
> ## Database Categories Based on CAP Theorem
> 
> ### CP (Consistency and Partition Tolerance) Databases [...] CP systems prioritize data consistency and can handle network partitions, potentially sacrificing availability during partitions. Examples include:
> 
> MongoDB (with strong consistency settings):
> 
>  Type: NoSQL (Document-based)
>  CAP Preference: CP
>  Rationale: When configured for strong consistency, MongoDB may reject reads or writes during partitions to maintain data consistency.
> 
> HBase: [...] Skip to content
> 
> 
> 
> # Navigating the CAP Theorem: A Guide to Selecting the Right Database
> 
>  Prachi Kothiyal
> 
> #### Jump to
> 
> The CAP theorem, a fundamental concept in distributed systems, posits that it’s impossible to simultaneously achieve Consistency (C), Availability (A), and Partition Tolerance (P) in a distributed database system. This principle plays a crucial role in guiding developers and architects in selecting the most appropriate database for their specific needs.

Label: 


## v085: source [1] What’s new in Python 3.15

Question (python-315): What are the main new features in the latest stable Python release?

Sentence: Frame pointers are enabled by default for improved system-level observability .

> r messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing features: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch

> the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release changes: The official Windows 64-bit binaries now use the tail-calling interpreter The official macOS binaries now install free-threading support by default New features ¶ PEP 810 : Explicit lazy imports ¶ Large Python applications often suffer from slow startup times. A significant contributor to this problem is the import system: when a module is imported, Python must locate the file, read it from disk, compile it to bytecode, and execute all top-level code. For applications with deep dependency

> res: PEP 728 : TypedDict with typed extra items PEP 747 : Annotating type forms with TypeForm PEP 800 : Disjoint bases in the type system C API improvements: PEP 782 : A new PyBytesWriter C API to create a Python bytes object PEP 788 : Protection against finalization in the C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch
> 
> The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling packa

> he C API PEP 803 , 820 , 793 : Stable ABI for free-threaded builds and related C API Build changes: PEP 831 : Frame pointers are enabled by default for improved system-level observability Release ch
> 
> The biggest changes include lazy imports, frozendict and sentinel builtins, UTF-8 as the default encoding, unpacking in comprehensions, and a stable ABI for free-threaded builds. The library changes include a new profiling package with Tachyon, ...
> ...
> What’s new in Python 3.15 — Python 3.15.2 documentation Navigation index modules | next | previous | Python » 3.15.2 documentation » What’s New in Python » What’s new in Python 3.15 | Theme Auto Light Dark | What’s new in Python 3.15 ¶ Editor : Hu

> on-level profiling ( --opcodes ). Shows which bytecode instructions are executing, including specializations from the adaptive interpreter. See profiling.sampling for the complete documentation, including all available output formats, profiling modes, and configuration options. (Contributed by Pablo Galindo and László Kiss Kollár in gh-135953 and gh-138122 .) PEP 831 : Frame pointers enabled by default ¶ CPython is now built with frame pointers by default on platforms that support them. This uses the compiler flags -fno-omit-frame-pointer and -mno-omit-leaf-frame-pointer , making native stack unwinding faster and more reliable for system profilers, debuggers, crash analysis tools, and eBPF-b

> s the compiler flags -fno-omit-frame-pointer and -mno-omit-leaf-frame-pointer , making native stack unwinding faster and more reliable for system profilers, debuggers, crash analysis tools, and eBPF-based observability tools. The flags are exposed through sysconfig , so extension modules built by tools that consume Python’s build configuration inherit frame pointers by default. This propagation is intentional: mixed Python/native profiling needs an unbroken frame-pointer chain through the interpreter, extension modules, embedding applications, and native libraries. Important Third-party build backends and native build systems should preserve these flags when they consume Python’s sysconfig v

Label: 


## v080: source [7] Advanced RAG: Improving Retrieval-Augmented Generation with Hypothetical Document Embeddings (HyDE)

Question (hyde): What is HyDE (Hypothetical Document Embeddings) in retrieval?

Sentence: Bridging the Semantic Gap It effectively addresses the mismatch in vocabulary, structure, and detail between queries and documents, thereby improving the ability to find relevant information for vague, short, or novel queries .

> dings based on the search query and uses them to retrieve relevant documents from the knowledge base. By creating these hypothetical embeddings, HyDE can guide the retrieval process towards documents that are more likely to contain the relevant information, improving the overall performance of the RAG system.
> 
> ## How does HyDE work?
> 
> The process of HyDE is quite simple: [...] HyDE presents an interesting approach to enhancing RAG models, particularly in out-of-domain scenarios where traditional retrieval methods may face challenges. By attempting to bridge the gap between queries and relevant documents, HyDE aims to enable RAG models to access and utilize external knowledge more effectively.

> It becomes a real problem in out-of-domain scenarios, for example with highly technical topics, mainly because the embedding model can't encode the specifics of out-of-domain semantic meaning. HyDE addresses this gap. It generates hypothetical documents from the search query, embeds them, and uses those embeddings to retrieve relevant documents from the knowledge base. The hypothetical embeddings steer retrieval towards documents that are more likely to contain the information you need, which improves the overall performance of the RAG system. How does HyDE work? The HyDE process is quite simple: Use a large language model like GPT-3.5 to generate fake documents based on the search query. GP

> GPT, which writes a generated document, and the Contriever retriever uses that document to find real documents. HyDE process from the paper 'Precise Zero-Shot Dense Retrieval without Relevance Labels' NOTE: The fake documents are only used to find document chunks in your knowledge base. They are not sent to the answer LLM and not used to generate the final response. Example: using HyDE with LlamaIndex In this example, we use the LlamaIndex library to implement HyDE. LlamaIndex is an open-source Python library for building RAG systems over unstructured or semi-structured data. You build an index over your data and then retrieve relevant information with natural language queries, using GPT-st

> n (RAG). Instead of searching your knowledge base with the embedding of the user's question, HyDE first asks a language model to write a fake document that answers the question. It then searches with the embedding of that fake document. Because the fake answer looks more like the real documents than a short question does, the vector search tends to find more relevant chunks. This post explains why plain query-to-document similarity often falls short, how HyDE works, and how to use it in your own RAG system with LlamaIndex's HyDEQueryTransform , including how to customize the prompt that generates the fake documents. If you are new to RAG, start with our introduction to Retrieval-Augmented Ge

> RAG system with LlamaIndex's HyDEQueryTransform , including how to customize the prompt that generates the fake documents. If you are new to RAG, start with our introduction to Retrieval-Augmented Generation . What are Hypothetical Document Embeddings (HyDE)? In a traditional RAG setup, retrieval is based on the similarity between the user's query and the source document chunks. That similarity is mostly calculated with embeddings, which are vector representations of text. To a good approximation, embeddings capture the semantic meaning of both the documents and the search query. Long story short, traditional RAG looks for document chunks whose meaning is similar to the meaning of the searc

> on, embeddings capture the semantic meaning of both the documents and the search query. Long story short, traditional RAG looks for document chunks whose meaning is similar to the meaning of the search query. One problem with this approach is that the semantic meaning of the search query is not always well represented in the document embeddings. A simple example makes this obvious. If you search for "What is the capital of France?", you expect the retrieval system to return chunks that are semantically similar to "capital of France". But document chunks are usually longer than the query and contain much more information, e.g. about the country France, the city of Paris, its population and so

> HyDE is an innovative technique that aims to improve document retrieval in RAG by generating hypothetical document embeddings that represent the ideal documents to answer a given query. By leveraging these hypothetical embeddings, HyDE guides the retrieval process towards documents that are more likely to contain the relevant information, ultimately improving the performance of RAG models. [...] HyDE generates hypothetical document embeddings based on the search query and uses them to retrieve relevant documents from the knowledge base. By creating these hypothetical embeddings, HyDE can guide the retrieval process towards documents that are more likely to contain the relevant information, improving the overall performance of the RAG system.
> 
> ## How does HyDE work?
> 
> The process of HyDE is quite simple: [...] HyDE presents an interesting approach to enhancing RAG models, particularly in out-of-domain scenarios where traditional retrieval methods may face challenges. By attempting to bridge the gap between queries and relevant documents, HyDE aims to enable RAG models to access and utilize external knowledge more effectively.

Label: 


## v077: source [5] GPTQ vs AWQ vs GGUF: Speed, Accuracy & Cost Compared (2026) | Spheron

Question (gptq-awq): How do the GPTQ and AWQ quantization methods for LLM weights differ?

Sentence: It quantizes everything in a single pass after scaling .

> for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper , Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that "AWQ does not rely on any backpropagation or reconstruction, so it generalizes to different domains and modalities without overfitting the calibration set." That last property is why AWQ has a reputation for holding up better on data it wasn't calibrated on: there's no reconstruction loop to o

> s are the ones you can rent here: H100s, H200s, B200s, and more, billed per minute after a 20-minute minimum runtime, with no contracts. Pick one and you are live in under two minutes. Rent a GPU View Pricing → Or talk to our team →
> 
> AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper, Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that

> wing. Verdict: pick GPTQ or AWQ by whichever's Marlin path your vLLM version favors. Compare H200 GPU rental pricing . GPTQ vs AWQ vs GGUF: What Actually Got Benchmarked, and on What GPU Two independent, reproducible benchmarks anchor this comparison, and this post converts both into a cost-per-token view that neither original write-up covered. The first is a 2026 vLLM quantization benchmark run on a single NVIDIA H200 serving Qwen2.5-32B-Instruct. It compares GPTQ and AWQ across two kernel paths each, vLLM's non-Marlin default and the Marlin-accelerated path, and it also quantizes the same model to GGUF Q4 _ K _ M and reports perplexity and HumanEval scores against an FP16 baseline, all on

> meters in approximately four GPU hours, reducing the bitwidth down to 3 or 4 bits per weight, with negligible accuracy degradation relative to the uncompressed baseline." The same paper reports end-to-end inference speedups of roughly 3.25x on an A100 and 4.5x on the cheaper A6000 versus FP16. It's a one-shot, calibration-set-driven method: no retraining, but the reconstruction step is sensitive to which calibration data you feed it. AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own

> GPTQ vs AWQ vs GGUF: Speed, Accuracy & Cost Compared (2026) | Spheron X Discord LinkedIn Share Every "GPTQ vs AWQ" post you'll find describes the Hessian math behind one and the activation-aware scaling behind the other, then declares a winner without ever touching a GPU. That's backwards. The two benchmarks behind this post, run independently on an H200 and an RTX 5090 through vLLM, show something neither format's paper mentions: swapping the serving kernel underneath the same GPTQ or AWQ weights moves throughput by up to 10.9x, while the algorithm choice accounts for a fraction of that. If you're deciding between GPTQ, AWQ, and GGUF for a production deployment, the kernel your inference en

> over the default kernel's 68 tokens/sec. GPTQ's kernel gap is smaller: Marlin-GPTQ hit 712 tokens/sec against the default kernel's 277, a 2.6x jump that converges near AWQ's Marlin speed. Quality: same 2026 benchmark, GGUF Q4 _ K _ M scored 6.74 WikiText-2 perplexity and 51.8% HumanEval Pass@1, best of the three quantized formats versus FP16's 6.56 / 56.1%. Cost: at Spheron's H200 on-demand rate of $5.52/hr (as of 15 Nov 2026), the 10.9x AWQ kernel gap is roughly a 10.9x cost-per-million-token swing. Verdict: pick GPTQ or AWQ by whichever's Marlin path your vLLM version favors. Compare H200 GPU rental pricing . GPTQ vs AWQ vs GGUF: What Actually Got Benchmarked, and on What GPU Two independe

> AWQ starts from a different assumption. Instead of correcting for quantization error after the fact, it decides in advance which roughly 1% of weight channels matter most, by observing activation magnitudes during a calibration pass rather than the weights' own magnitudes, then scales those channels up before quantizing everything to INT4. In the AWQ paper, Lin et al. write that "protecting only 1% salient weights can greatly reduce quantization error," and that "AWQ does not rely on any [...] vLLM's own quantization documentation explains why: the Marlin kernel accelerates GPTQ, AWQ, FP8, and FP4 formats by fusing dequantization into the matrix multiply itself, and it supports GPU architectures from Turing through Hopper. Without that fusion, the default path pays for unpacking INT4 weights back toward full precision as a separate, memory-bound step before the matmul can even start. That's the step Marlin removes, and it's why AWQ's 10.9x jump is larger than GPTQ's 2.6x: AWQ's [...] Every "GPTQ vs AWQ" post you'll find describes the Hessian math behind one and the activation-aware scaling behind the other, then declares a winner without ever touching a GPU. That's backwards. The two benchmarks behind this post, run independently on an H200 and an RTX 5090 through vLLM, show something neither format's paper mentions: swapping the serving kernel underneath the same GPTQ or AWQ weights moves throughput by up to 10.9x, while the algorithm choice accounts for a fraction of

Label: 


## v022: source [6] The best new features in Python 3.15 | InfoWorld

Question (python-315): What are the main new features in the latest stable Python release?

Sentence: The goal is to make Python programs run faster without requiring code changes .

> er than normal. A new profiling module in Python 3.15, profiling.sampling , uses statistical sampling methods to garner useful information about performance at a fraction of the impact on the program’s speed. The existing cProfile profiler is still available—it’s not going away—but has a new alternate name, profiling.tracing . An upgraded JIT CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations. T

> tField Studios / Shutterstock [...] The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT
> 
> CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes

> nts. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT
> 
> CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations.

> de, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations. The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more memory-effici

> ne of the most feature-packed Python releases in many a moon, and the general release has just arrived. Here’s a rundown of the biggest, boldest, and most important innovations, changes, and fixes. Lazy imports A long-asked for feature, lazy imports allow imports to be processed only when they’re actually used by the program. For slow-importing modules that impose a large cost on a program’s startup time, you can defer that cost to when the code of that module will actually be executed. You can use lazy imports explicitly using the new lazy import syntax, but you can also force code with conventional imports to behave lazily, either programmatically or by using an environment variable. This

> use lazy imports explicitly using the new lazy import syntax, but you can also force code with conventional imports to behave lazily, either programmatically or by using an environment variable. This makes it easy to make existing code take advantage of this feature without tons of rewriting. Best of all, there’s no drawback to making imports lazy: they otherwise behave exactly as intended. The frozendict built-in type Only rarely does Python add a new data type, but this is a long-debated and long-desired addition: the frozen dictionary . The frozendict behaves like a regular dictionary, except that it’s immutable (you can’t add, remove, or change elements) and it’s hashable (so you can use

> feature
> 
> Oct 9, 20268 mins
> 
> ## Highlights of Python 3.15 include lazy imports, faster JIT compilation, better error messages, and smarter profiling. The general release is now available.
> 
> happy multicultural programmers developers giving high five while working in office together
> 
> Credit: LightField Studios / Shutterstock [...] The first couple of revisions of the JIT didn’t promise, or deliver, a great deal of additional speed, as they were more about laying a foundation for future improvements. With Python 3.15, though, the JIT is now showing an 8% to 13% geometric mean performance improvement over standard CPython, depending on the platform and workload. The biggest changes include a new tracing front end (to enable more speedups on more kinds of code), the use of register allocation for faster and more [...] ## An upgraded JIT
> 
> CPython’s built-in just-in-time (JIT) compiler debuted in Python 3.13. Its long-term goals are to make Python programs run faster without any changes to code, in something of the same way the alternate Python runtime PyPy can speed things up. And it comes without the cost of changing to a totally different interpreter with some of its own limitations.

Label: 


## v007: source [23] Direct Preference Optimization (DPO): a lightweight counterpart to RLHF

Question (dpo): How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Sentence: Critically, the quality and potential biases of this reward model directly impact the final policy .

> ecting actions that are expected to lead to higher rewards or preferences according to the RM. The process of collecting feedback, training the reward model, and updating the policy is repeated iteratively. With each iteration, the agent's policy becomes more aligned with human preferences, leading to improved performance and higher cumulative rewards over time. DPO Pipeline When applying DPO, the reward model is no longer required. Before fine-tuning with DPO, the model also goes through the SFT phase. After that, a preference dataset is collected. Tolokа сan help you gather high-quality datasets both for SFT as well as for DPO. If you want to know more, talk to us . DPO treats the policy o

> T phase. After that, a preference dataset is collected. Tolokа сan help you gather high-quality datasets both for SFT as well as for DPO. If you want to know more, talk to us . DPO treats the policy optimization task as a binary classification problem, employing a binary cross-entropy objective. In other words, it chooses the best of two answers based on the preference data, thereby directly updating the model's policy for improving its results. In the fine-tuning process, the frozen version of the LMM compares its responses with the responses given by its updating version. The updating version of the LLM, meanwhile, is guided by preference data to enhance itself. The correlations that are o

> However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; Efficiency . DPO is computationally efficient compared to RLHF methods. Since it does not require training an RM or sampling from the language model during optimization, DPO can achieve faster convergence and lower computational overhead; Bias mitigation . DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating

> e studies Research Our expert network Blog Events Partner with us Become a data partner Become an expert Social LinkedIn X YouTube Company About Us Newsroom Security & privacy Responsible AI Contact Careers Brand Guidelines
> 
> Stability. The RLHF approach heavily relies on the accuracy of the trained RM. However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according t

> to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according to the results of several experiments, it can align the LLM just as effectively as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.
> 
> ## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into

> as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.
> 
> ## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into the optimization, DPO ensures that the models learn to prioritize outcomes that are desirable to humans. This approach reduces the risk of unintended biases in the model's behavior by aligning it more closely with human values and preferences.
> 
> ## DPO Implementation Challenges

> Stability. The RLHF approach heavily relies on the accuracy of the trained RM. However, these models can be prone to errors, biases, or inaccuracies, leading to flawed behavior of the language model. Since DPO bypasses the RM entirely, it is less prone to errors in adjusting to human preferences. By directly optimizing the policy based on preference data, DPO offers a more straightforward and stable solution; [...] DPO fulfills the same function as RLHF, yet, according to the results of several experiments, it can align the LLM just as effectively as RLHF, or even better, enhancing the quality of the model outputs in tasks including engaging in dialogue, summarization, sentiment modulation and more. DPO is a more streamlined approach for training language models from human-defined criteria.
> 
> ## Benefits of DPO [...] Bias mitigation. DPO directly leverages human preference data to guide the optimization process. By explicitly incorporating human preferences into the optimization, DPO ensures that the models learn to prioritize outcomes that are desirable to humans. This approach reduces the risk of unintended biases in the model's behavior by aligning it more closely with human values and preferences.
> 
> ## DPO Implementation Challenges

Label: 


## v021: source [4] stefanprodan/k8s-prom-hpa

Question (k8s-hpa): How does the Kubernetes Horizontal Pod Autoscaler decide how many replicas to run?

Sentence: The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics , .

> y registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics. What follows is a step-by-step guide on configuring HPA v2 for Kubernetes 1.9 or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the

> e Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscaler is implemented as a control loop that periodically queries the Resource Metrics API for core metrics like CPU/memory and the Custom Metrics API for application-specific metrics. What follows is a step-by-step guide on configuring HPA v2 for Kubernetes 1.9 or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the
> ...
> vide CPU and memory metrics, in HPA v2

> e HPA can operate independently of your IaaS/PaaS provider. The Horizontal Pod Autoscaler feature was first introduced in Kubernetes v1.1 and has evolved a lot since then. Version 1 of the HPA scaled pods based on observed CPU utilization and later on based on memory usage. In Kubernetes 1.6 a new API Custom Metrics API was introduced that enables HPA access to arbitrary metrics. And Kubernetes 1.7 introduced the aggregation layer that allows 3rd party applications to extend the Kubernetes API by registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the H

> and scales up to ten if the CPU average is over 80% or if the memory goes over 200Mi: apiVersion : autoscaling/v2beta2 kind : HorizontalPodAutoscaler metadata : name : podinfo spec : scaleTargetRef : apiVersion : apps/v1 kind : Deployment name : podinfo minReplicas : 2 maxReplicas : 10 metrics : - type : Resource resource : name : cpu target : type : Utilization averageUtilization : 80 - type : Resource resource : name : memory target : type : AverageValue averageValue : 200Mi Create the HPA: kubectl create -f ./podinfo/podinfo-hpa.yaml After a couple of seconds the HPA controller contacts the metrics server and then fetches the CPU and memory usage: kubectl get hpa NAME REFERENCE TARGETS MI

> README.md README.md namespaces.yaml namespaces.yaml View all files Repository files navigation k8s-prom-hpa Autoscaling is an approach to automatically scale up or down workloads based on the resource usage. Autoscaling in Kubernetes has two dimensions: the Cluster Autoscaler that deals with node scaling operations and the Horizontal Pod Autoscaler that automatically scales the number of pods in a deployment or replica set. The Cluster Autoscaling
> ...
> y registering themselves as API add-ons. The Custom Metrics API along with the aggregation layer made it possible for monitoring systems like Prometheus to expose application-specific metrics to the HPA controller. The Horizontal Pod Autoscale

> or later. You will install the Metrics Server add-on that supplies the core metrics and then you'll use a demo app to showcase pod autoscaling based on CPU and memory usage. In the second part of the guide you will deploy Prometheus and a custom API server. You will register the custom API server with the aggregator layer and then configure HPA with custom metrics supplied by the demo application. Before you begin you need to install Go 1.8 or later and clone the k8s-prom-hpa repo in your GOPATH : cd $GOPATH git clone https://github.com/stefanprodan/k8s-prom-hpa Setting up the Metrics Server The Kubernetes Metrics Server is a cluster-wide aggregator of resource usage data and is the success

> Kubernetes Horizontal Pod Autoscaler with Prometheus custom metrics
> ...
> files Name Name Last commit message Last commit date custom-metrics-api custom-metrics-api diagrams diagrams ingress ingress metrics-server metrics-server podinfo podinfo prometheus prometheus .gitignore .gitignore LICENSE LICENSE Makefile Makefile README.md README.md namespaces.yaml namespaces.yaml View all files Repository files navigation k8s-prom-hpa Autoscaling is an approach to automatically scale up or down workloads

Label: 


## v156: source [5] BM25’s other parameter - WTF is k3?

Question (bm25): What is BM25, and what do its k1 and b parameters control?

Sentence: A higher `k1` means term frequency saturates more slowly, giving more weight to documents with many occurrences of a term .

> BM25’s other parameter - WTF is k3? Don't fill this out if you're human: Doug's search blog and newsletter Subscribe Learn more Check your email to confirm your subscription back home BM25’s other parameter - WTF is k3? March 6th, 2026 You may know BM25 lets you tune two parameters: k1: how quickly to saturate document term frequency’s contribution b: how much to bias towards below average length docs What you may NOT know is there is another parameter k3 What does k3 do? It handles repeated query terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So f

> ry terms. Old papers suggest k3=100 to 1000, which immediately saturates. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8 . So for the query, “Best dog toys for rambunctious dog” Lucene engines count dog twice Terrier, with k3=8, would count in 1.8 times: ((8 + 1) * 2) / (8 + 2) = 18 / 10 = 1.8 Which is right? For traditional search queries, we ignore k3. A few keywords usually don’t have repeated terms. In today’s question answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signup

> or humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky
> 
> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear

> ne ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! This is part of Doug’s Daily Search tips - subscribe here. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of AI-Powered Search. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

> answering world, though, its reasonable to wonder if we should bring k3 back? If you’ve used k3 in search, let me know, I’d love to hear your story! ​ -Doug AI Powered Search has STARTED - late signups available here ​ ​ ​ This is part of Doug’s Daily Search tips - subscribe here Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents Learn the latest AI search skills with the authors of AI-Powered Search . Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents. Explore the course on Maven. Doug Turnbull More from Doug Twitter | LinkedIn | Newsletter | Bsky
> 
> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parame

> # BM25’s other parameter - WTF is k3? You may know BM25 lets you tune two parameters:. * k1: how quickly to saturate document term frequency’s contribution. What you may NOT know is there is another parameter `k3`. It handles repeated query terms. That’s why Lucene ignores k3. It just uses the query term frequency. Some other search engines like Terrier set it to 8. So for the query, “Best dog toys for rambunctious dog”. For traditional search queries, we ignore `k3.`A few keywords usually don’t have repeated terms. If you’ve used k3 in search, let me know, I’d love to hear your story! This is part of Doug’s Daily Search tips - subscribe here. ### Starting in November: AI-Powered Search — Modern Retrieval for Humans & Agents. AI-Powered Search course with Doug Turnbull and Trey Grainger. Learn the latest AI search skills with the authors of AI-Powered Search. Join Doug Turnbull and Trey Grainger to explore modern retrieval for humans and agents.

Label: 


## v152: source [1] How is RLHF different from DPO at a high level?

Question (dpo): How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Sentence: Both methods can utilize the same type of human preference record, which includes a prompt (x), a chosen response ($\text{y}_w$), and a rejected response ($\text{y}_l$) .

> How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that c

> ages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that c
> ...
> eady received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that comparison becomes a policy update. Property Classic RLHF DPO Preference data Rankings or chosen-rejected responses Chosen-rejected responses Separate reward model

> eady received supervised instruction finetuning. They can also use the same kind of human preference record: a prompt (x) a chosen response (y_w) a rejected response (y_l) The difference is how that comparison becomes a policy update. Property Classic RLHF DPO Preference data Rankings or chosen-rejected responses Chosen-rejected responses Separate reward model Yes No Policy training data Responses sampled as the policy is optimized Usually a fixed offline preference dataset Update Reinforcement-learning objective, often PPO Pairwise classification-style loss Reference policy Usually used through a KL penalty Used directly in the preference loss Main systems challenge Coordinating rollout, re

> s relative odds of the chosen response compared with the rejected response, measured against the same odds under the reference policy. This is more specific than increasing the chosen response likelihood alone. The parameter (\beta) sets the scale of this preference logit and comes from the KL-regularized derivation. It needs to be tuned together with the learning rate, data, and number of training steps. The frozen reference policy anchors the update. Some later preference methods remove or alter this reference term, but standard DPO includes it. Standard DPO is an offline method. The preference pairs are fixed before training, so the policy does not have to generate fresh responses inside

> olicy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages....
> ...
> How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages. It updates the language model directly from chosen and rejected responses. Both methods usually begin with a model that has already received supervised instruction finetuning. They can also use

> to a loss over response pairs. For policy (\pi_\theta), frozen reference policy (\pi_{\text{ref}}), and scale (\beta), the standard DPO loss is [ \mathcal{L} {\text{DPO}} = -\log \sigma \left( \beta \left[ \log \frac{\pi \theta(y_w \mid x)} {\pi_{\text{ref}}(y_w \mid x)} - \log \frac{\pi_\theta(y_l \mid x)} {\pi_{\text{ref}}(y_l \mid x)} \right] \right). ] The response probabilities are sequence probabilities, usually represented as sums of token log probabilities. Training increases the policy’s relative odds of the chosen response compared with the rejected response, measured against the same odds under the reference policy. This is more specific than increasing the chosen response likelih

> Classic reinforcement learning ... generated during policy optimization. Direct Preference Optimization (DPO) removes the explicit reward-model and reinforcement-learning stages....
> ...
> How is RLHF different from DPO at a high level? Skip to main content Index Classic reinforcement learning from human feedback (RLHF) trains a separate reward model from preference data and then uses that model to score responses generated during policy optimization. Direct Preference Optimization (DPO) removes th

Label: 


## v082: source [8] Free-threaded Python - nanobind documentation

Question (free-threaded-python): What is free-threaded Python, and what does PEP 703 change?

Sentence: It replaces the GIL with a more fine-grained locking scheme and implements deep structural changes, such as "biased reference counting" and modified C APIs, to ensure thread safety at a lower level , , .

> aks Packaging Typing Utilities Advanced Split mode Free-threaded Python Object ownership, continued Low-level interface Customizing type creation API Reference C++ API Reference (Core) C++ API Reference (Extras) CMake API Reference Back to top View this page Free-threaded Python ¶ Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so

> ing Miscellaneous notes API API stability Wrappers Container bindings GIL scope guards Immortalization Internal data structures Thread sanitizers
> 
> Skip to content
> 
> nanobind documentation
> 
> Back to top 
> 
> View this page
> 
> # Free-threaded Python¶
> 
> Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, wh

> to acquire/release the GIL and enable parallel regions. These remain useful and should not be removed from existing code: while no longer blocking operations, they set and unset the current Python thread context and inform the garbage collector. The gil_scoped_release RAII scope guard class plays a special role in free-threaded builds, since it releases all argument locks held by the current thread. Attaching a thread context can fail while the interpreter is shutting down , which code running on threads that Python did not create must handle. Immortalization ¶ Python relies on a technique called reference counting to determine when an object is no longer needed. This approach can become a b

> cted by the GIL. They will likewise require supplemental locking. The next section explains a Python-specific locking primitive that can be used in binding code besides the solutions mentioned above. Multi-threaded code that concurrently returns the same C++ instance via the nb::rv_policy::reference policy may observe situations, where multiple Python objects are created that all wrap the same C++ instance (however, this is harmless aside from the duplication). Python locks ¶ Nanobind provides convenience functionality encapsulating the mutex implementation that is part of Python (” PyMutex ”). It is slightly more efficient than OS/language-provided synchronization primitives and generally p

> ts unnamed (i.e., nb::arg().lock() instead of nb::arg("name").lock() ) if the function will never be called with keyword arguments. Processing named arguments causes small binding overheads that may be undesirable if a function that does very little is called at a very high rate. Note Python API and locking : When the lock-protected function performs Python API calls (e.g., using wrappers like nb::dict ), Python may temporarily release locks to avoid deadlocks. Here, even basic reference counting such as a nb::object variable expiring at the end of a scope counts as an API call. These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Pyt

> . This safety guarantee also extends to list iterators and item/value/key views of maps. Map iterators raise a RuntimeError when they detect concurrent modification. This detection is best-effort and can miss modifications that preserve both the size and the last visited key. Such a miss affects which elements the iteration visits but never memory safety. GIL scope guards ¶ Prior to free-threaded Python, the nanobind scope guards gil_scoped_acquire and gil_scoped_release would normally be used to acquire/release the GIL and enable parallel regions. These remain useful and should not be removed from existing code: while no longer blocking operations, they set and unset the current Python thr

> Skip to content
> 
> nanobind documentation
> 
> Back to top 
> 
> View this page
> 
> # Free-threaded Python¶
> 
> Free-threading is an experimental new Python feature that replaces the Global Interpreter Lock (GIL) with a fine-grained locking scheme to better leverage multi-core parallelism. The resulting benefits do not come for free: extensions must explicitly opt-in and generally require careful modifications to ensure correctness. [...] These locks will be reacquired following the Python API call. This behavior resembles ordinary (GIL-protected) Python code, where operations like Py\_DECREF() can cause cause arbitrary Python code to execute. The semantics of this kind of relaxed critical section are described in the Python documentation.
> 
> ## Miscellaneous notes¶
> 
> ## API¶
> 
> The following API specific to free-threading has been added: [...] Nanobind can target free-threaded Python since version 2.2.0. This page explains how to do so and discusses a few caveats. Besides this page, make sure to review py-free-threading.github.io for a more comprehensive discussion of free-threaded Python. PEP 703 explains the nitty gritty details.
> 
> ## Opting in¶

Label: 


## v138: source [1] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0

Question (gguf-quants): What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

Sentence: For a 7 billion parameter (7B) model, it typically occupies around 3.9 GB to 4.5 GB , and about 4.8 GB for an 8B model .

> n does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quality scores and speeds, because they depend on the model, the hardware, and the test. What Is Quantization? A language model stores billions of numbers called weights. In the original training format, each weight usually takes 16 bits of space. Quantization stores each weight with fewer bits, so the model file gets smaller and uses less memory. A Simple Analogy Think of a photo. A high-quality image keeps every shade of color, and a compressed copy keeps fewer shades but looks nearly the same to m

> olds the quantized weights, plus the tokenizer and metadata the runtime needs, in a single file. That single-file design makes GGUF easy to share. You download one file, point your runtime at it, and run it. The llama.cpp project documents the format and includes a tool called llama-quantize that converts models to GGUF quantization levels. How to Read GGUF Quantization Names The names look like code, but each part has a meaning. Q means the weights are quantized. The number after Q is the approximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older me

> ximate bit count per weight. Q4 is around 4 bits, Q5 around 5, and Q8 around 8. K means the K-quant method, a newer scheme that groups weights into blocks and handles them with more care than older methods. S, M, and L mean small, medium, and large. They describe a mix of precision across different parts of the model. In a medium mix, some sensitive tensors keep more bits than others. _0 in Q8_0 marks a simpler, older block-based scheme. Q4_K_M vs Q5_K_M vs Q8_0 Compared These three are the names you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M A

> s you will meet most often. The table uses approximate figures, so expect small differences from one model to the next. Format Approx. bits per weight Size for an 8B model Quality Typical use Q4_K_M About 4.8 About 4.8 GB Good for most tasks, with some loss The common default for limited memory Q5_K_M About 5.7 About 5.7 GB Closer to the original A balance when you have a little more room Q8_0 About 8.5 About 8.5 GB Very close to the original When quality matters more than size These bit counts are rounded averages. Quantized formats store small scaling values with each block of weights, so the real average is slightly above the number in the name. Q4_K_M: The Practical Default Q4_K_M uses a

> , neural networks, and the ideas shaping modern AI. Explore BeingNeuron → KEEP EXPLORING Artificial Intelligence LLM Inference Explained: How It Works, Bottlenecks, and Optimization Oct 30, 2026 Artificial Intelligence How to Build a Local AI Agent With an Open-Weight LLM Oct 20, 2026 Artificial Intelligence How to Fine-Tune an LLM Locally With LoRA and QLoRA Oct 20, 2026 Scroll to Top
> 
> | Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
>  ---  --- 
> | Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
> | Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little

> GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Skip to content Home / Artificial Intelligence / GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 Open a model page on Hugging Face and you will often see a long list of files with names like Q4_K_M, Q5_K_M, and Q8_0. They all contain the same model, yet they differ in size, speed, and quality. GGUF quantization is the reason, and understanding it helps you pick the right file without trial and error. This guide explains what quantization does, what the GGUF format is, and how the three most common choices compare. You will also learn how to decide between them and how to test the difference on your own computer. We avoid exact quali

> | Format | Approx. bits per weight | Size for an 8B model | Quality | Typical use |
>  ---  --- 
> | Q4\_K\_M | About 4.8 | About 4.8 GB | Good for most tasks, with some loss | The common default for limited memory |
> | Q5\_K\_M | About 5.7 | About 5.7 GB | Closer to the original | A balance when you have a little more room |
> | Q8\_0 | About 8.5 | About 8.5 GB | Very close to the original | When quality matters more than size | [...] ## Conclusion
> 
> GGUF quantization trades a little precision for a lot of memory, which is why it matters so much for home hardware. Q4\_K\_M is the practical default for most people, Q5\_K\_M is a good upgrade when you have spare memory, and Q8\_0 gives results very close to the original at about twice the size of Q4\_K\_M. Lower formats exist for tight spots, and they cost more in quality. [...] Q6\_K sits between Q5\_K\_M and Q8\_0 and gives near-original quality at a smaller size than Q8\_0.
>  Q3\_K and Q2\_K variants save even more memory but lose noticeable quality. They are a last resort for fitting a large model into a small space.
>  IQ formats, such as IQ4\_XS, use an importance-based approach that tries to keep quality at low bit counts. Their speed on some hardware can differ from K-quants.

Label: 


## v059: source [12] DPO vs PPO: Which RLHF Algorithm to Use for Production LLM Alignment (2026 Decision Guide) | Spheron

Question (dpo): How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Sentence: This can reduce VRAM usage by 40-60% compared to PPO .

> ntirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a learned, general-purpose reward signal for complex or multi-turn outputs. DPO is the right choice for style, tone, instruction-following, and safety alignment where preference pairs can be collected. 02 How much GPU memory does PPO need compared to DPO for a 7B model? For a 7B model, DPO holds two BF16 model copies plus AdamW optimizer state: roughly 14 GB (policy weights) + 14 GB (reference weights) + 84 GB (optimizer states) = ~112 GB total, fitting on 2x H100 80GB GPUs with FSDP. Full PPO holds four model copies: actor (~98 GB wi

> eron spot instances for DPO and for the rollout workers in PPO. FAQ / 05 Frequently Asked Questions 01 What is the difference between DPO and PPO for LLM alignment? PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a learned, general-purpose reward signal

> minute after a 20-minute minimum runtime, with no contracts. Pick one and you are live in under two minutes. Rent a GPU View Pricing → Or talk to our team →
> 
> PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that c

> y. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that closes this gap. The input is a preference signal: humans (or a proxy reward model) label which of two model outputs is better. The goal is to shift the policy toward the preferred outputs without completely breaking what SFT built. DPO and PPO are two different implementations of that shift. [...] Both use a reference model (the frozen SFT checkpoint) as a KL anchor to prevent the policy from diverging too far. The difference is what they do between the preference labels and the gradient update.

> signment Policy (training) 14 GB weights + 84 GB AdamW = 98 GB On-demand or spot Reference (inference) ~14 GB (BF16 only) Shared GPU or spot Total ~112 GB 2x H100 80GB DPO halves the GPU requirement of PPO at 7B scale and removes the reward model training phase entirely. GPU Memory Footprint: PPO vs DPO The formulas for computing total VRAM, unsharded: DPO: text VRAM = ((params * 2 bytes) # policy weights in BF16 + (params * 2 bytes) # reference weights in BF16 + (params * 12 bytes)) # AdamW: FP32 master + first moment + second moment * 1.15-1.20 # activation headroom PPO: text VRAM = ((params * 14 bytes) # actor: BF16 weights + AdamW + (params * 14 bytes) # critic: BF16 weights + AdamW + (p

> 32 master + first moment + second moment * 1.15-1.20 # activation headroom PPO: text VRAM = ((params * 14 bytes) # actor: BF16 weights + AdamW + (params * 14 bytes) # critic: BF16 weights + AdamW + (params * 2 bytes) # reference: BF16 inference only + (params * 2 bytes)) # reward model: BF16 inference only * 1.15-1.20 # activation headroom + rollout buffers Divide by GPU count after applying FSDP or ZeRO-3 sharding. Scaling across model sizes: Model DPO VRAM DPO GPU Count (H100 80GB) PPO VRAM PPO GPU Count (H100 80GB) 7B ~112 GB 2x ~224 GB+ 4x 13B ~208 GB 3x ~415 GB+ 6x 32B ~512 GB 7x ~1,024 GB+ 13x 70B ~1,120 GB 14x ~2,240 GB+ 28x At 70B, DPO already needs 14x H100 80GB GPUs for full-parame

> PPO (Proximal Policy Optimization) runs four model copies simultaneously: actor (the policy being trained), critic (value estimator), reference (frozen SFT checkpoint), and reward (trained scorer). DPO (Direct Preference Optimization) derives a closed-form loss directly from preference pairs, eliminating the reward model and critic entirely. DPO uses two model copies instead of four, reducing VRAM by 40-60% and removing the reward model training phase. PPO is the right choice when you need a [...] RLHF is the post-training phase that closes this gap. The input is a preference signal: humans (or a proxy reward model) label which of two model outputs is better. The goal is to shift the policy toward the preferred outputs without completely breaking what SFT built. DPO and PPO are two different implementations of that shift. [...] Both use a reference model (the frozen SFT checkpoint) as a KL anchor to prevent the policy from diverging too far. The difference is what they do between the preference labels and the gradient update.
> 
> ## PPO Mechanics
> 
> PPO requires four model copies running simultaneously.

Label: 


## v003: source [3] A Critique of the CAP Theorem

Question (cap-theorem): What does the CAP theorem say about distributed data stores?

Sentence: Although there is some truth in the interpretation that eventually consistent databases have better availability properties than strongly consistent databases, more careful reasoning is required , , [1509.05393].

> ted impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which anal

> The CAP Theorem is a frequently cited impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-

> ibuted databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and amb
> ...
> ted impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool fo

> (or arXiv:1509.05393v2 [cs.DC] for this version) https://doi.org/10.48550/arXiv.1509.05393 Focus to learn more arXiv-issued DOI via DataCite Submission history From: Martin Kleppmann [ view email ] 
> 
> The CAP Theorem is a frequently cited impossibility result in distributed systems, especially among NoSQL distributed databases. In this paper we survey some of the confusion about the meaning of CAP, including inconsistencies and ambiguities in its definitions, and we highlight some problems in its formalization. CAP is often interpreted as proof that eventually consistent databases have better availability properties than strongly consistent databases; although there is some truth in this, we

> ility properties than strongly consistent databases; although there is some truth in this, we show that more careful reasoning is required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which anal
> ...
> s required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which analyzes the sensitivity of operation latency to network delay, and which may help practitioners reason about the trade-offs between consistency guarantees and tolerance o

> s required. These problems cast doubt on the utility of CAP as a tool for reasoning about trade-offs in practical systems. As alternative to CAP, we propose a "delay-sensitivity" framework, which analyzes the sensitivity of operation latency to network delay, and which may help practitioners reason about the trade-offs between consistency guarantees and tolerance of network faults. Subjects: Distributed, Parallel, and Cluster Computing (cs.DC) ; Databases (cs.DB) Cite as: arXiv:1509.05393 [cs.DC] (or arXiv:1509.05393v2 [cs.DC] for this version) https://doi.org/10.48550/arXiv.1509.05393 Focus to learn more arXiv-issued DOI via DataCite Submission history From: Martin Kleppmann [ view email ]

Label: 


## v052: source [15] [2310.11511] Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

Question (self-rag): How does Self-RAG differ from standard retrieval-augmented generation?

Sentence: Self-RAG's core innovation focuses on the process of retrieval and generation using self-reflection tokens, rather than the construction of a knowledge graph itself , , .

> fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse tas

> trieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verificati

> nd Critique through Self-Reflection, by Akari Asai and 4 other authors View PDF HTML (experimental) Abstract: Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new f

> its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving factuality and citation accuracy for long-form generations relative to these models. Comments: 30 pages, 2 figures, 12 tables Subjects: Comput

> tted to these values and only works with partners that adhere to them. Have an idea for a project that will add value for arXiv's community? Learn more about arXivLabs . Which authors of this paper are endorsers? | Disable MathJax ( What is MathJax? )
> 
> or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using spe

> f-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, reg

> or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating [...] tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving [...] > Abstract:Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are

Label: 


## v104: source [5] QLoRA and LoRA Explained — Fine-Tune LLMs Efficiently | 123ofAI

Question (lora-vs-qlora): How does QLoRA reduce memory use compared with LoRA when fine-tuning large language models?

Sentence: For instance, a 7B model's base weights might go from ~14 GB to ~3.5-4 GB , , .

> QLoRA (Dettmers et al., arXiv:2305.14314, NeurIPS 2023) builds on LoRA by adding 4-bit quantization to the frozen base model. The adapter matrices (A, B) are still trained in FP16/BF16, but the frozen weights W are stored in 4-bit precision, reducing memory by ~4x.
> 
> ### What Is 4-Bit Quantization?
> 
> Python   3 lines [...] | Component | Full FT (FP16) | LoRA (FP16) | QLoRA (NF4 + FP16 adapters) |
>  ---  --- |
> | Base model weights | 14 GB | 14 GB | 3.5 GB |
> | Adapter params | N/A | ~50 MB | ~50 MB |
> | Optimizer states | 28 GB | ~200 MB | ~200 MB |
> | Gradients | 14 GB | ~50 MB | ~50 MB |
> | Total (7B model) | ~56 GB | ~14.3 GB | ~4 GB |
> 
> > QLoRA allows fine-tuning a 65B parameter model on a single 48GB GPU (Dettmers et al., 2023) — something that required a full GPU cluster with standard fine-tuning. [...] 2. Double Quantization: The quantization constants themselves (one per 64 weights) are also quantized, from FP32 down to FP8. This saves an additional ~0.5 GB on a 7B model — small in absolute terms, but meaningful on consumer GPUs where every MB counts.

Label: 


## v112: source [22] Python 3.15.0（The stable release of the Python language released in 2026.）_Baiduwiki

Question (python-315): What are the main new features in the latest stable Python release?

Sentence: It offers zero-overhead profiling, requires no code modification, and can attach to running processes by PID .

> 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.
> 
> 1
> 
> Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions

> ] 1
> 
> This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% on x86-64 Linux and by 11% to 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.
> 
> 1
> 
> Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling,

> The main new features of Python 3.15.0 include: PEP 686 changes the default encoding to UTF-8; PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy\_imports command-line option and the PYTHON\_LAZY\_IMPORTS environment variable, supports functions such as sys.set\_lazy\_imports(), and allows lazy imports only at module scope; PEP 814 adds the built-in type frozendict , which is immutable, is not a subclass of dict, and preserves [...] 1
> 
> This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8%

> The main new features of Python 3.15.0 include: PEP 686 changes the default encoding to UTF-8; PEP 810 introduces explicit lazy imports to speed up startup time, adds the lazy soft keyword, provides the -X lazy\_imports command-line option and the PYTHON\_LAZY\_IMPORTS environment variable, supports functions such as sys.set\_lazy\_imports(), and allows lazy imports only at module scope; PEP 814 adds the built-in type frozendict , which is immutable, is not a subclass of dict, and preserves [...] 1
> 
> This version uses UTF-8 encoding by default, supports explicit deferred imports, and adds built-in types such as frozendict; the performance of the experimental JIT compiler improved by 7% to 8% on x86-64 Linux and by 11% to 12% on AArch64 macOS. The standard library adds a performance analysis toolkit, Windows 64-bit defaults to the tail-call interpreter, and macOS defaults to free-threading support.
> 
> 1
> 
> Main features [...] In the standard library, PEP 799 adds the profiling module, which contains profiling.tracing and profiling.sampling. Within it, Tachyon is a high-frequency statistical sampling profiler with a sampling rate of up to 1,000,000 Hz. It supports zero-overhead profiling, requires no code modification, can attach to running processes by PID, and provides multiple modes and output formats. Additionally, Python 3.15 improves error messages: AttributeError exceptions provide more helpful suggestions

Label: 


## v033: source [4] DPO vs RLHF: Comparison and When to Use Each | Mercor

Question (dpo): How does Direct Preference Optimization (DPO) differ from RLHF with PPO?

Sentence: Reward models can also be "exploited" by the policy in ways that are hard to detect .

> red less than 2% of the pretraining compute used for GPT-3 . The real cost is often in the human expertise needed, not the technology. Stability DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. Hugging Face's Transformer Reinforcement Learning library, which now ships a dedicated DPO trainer, openly describes RLHF as a complex and often unstable procedure. While DPO removes a whole category of failure, it i

> pler stack, have offline preference data already, or lack the RL expertise to manage PPO. Plus, it slots cleanly into a standard fine-tuning workflow.
> 
> For a closer look, explore how DPO works.
> 
> ## When to use DPO vs. RLHF [...] ### Stability
> 
> DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without tra

> stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without training a separate reward model or running reinforcement learning (RL). It takes pairs of responses, one preferred and one rejected, and adjusts the model directly so the preferred response becomes more likely.
> 
> ## What is RLHF (Reinforcement Learning From Human Feedback)?

> e wrong requests instead of just predicting the next token. What's the difference between DPO and RLHF? The main difference between DPO vs. RLHF is the presence of a reward model. RLHF trains one as a separate stage and then optimizes the policy against it with RL. DPO consolidates both steps into a single loss based on preference pairs. Everything else flows from that one structural decision. The following table compares RLHF and DPO across several key axes: DPO RLHF Cost One reference model, lower compute, simpler stack Three models in play, more compute, more engineering Stability Closer to standard supervised fine-tuning, easier to stabilize RL tuning is sensitive and can be unstable Dat

> model training: Humans compare pairs of model responses and choose the better one. The reward model learns those preferences so it can score future responses automatically. Reinforcement learning (usually PPO): The language model generates new responses, the reward model evaluates them, and PPO adjusts future behavior based on those scores. A Kullback–Leibler penalty keeps the policy close to the original SFT model. This approach is useful when you need to generate fresh responses during training, reuse the reward model across experiments, or optimize for more complex objectives than simple preference pairs. The trade-off is added complexity: RLHF requires multiple models and a set of hyper

> ng, reuse the reward model across experiments, or optimize for more complex objectives than simple preference pairs. The trade-off is added complexity: RLHF requires multiple models and a set of hyperparameters that can be difficult to tune. The DPO approach: optimizing preferences directly DPO trains directly on the same chosen and rejected response pairs without first building a separate reward model. During training, it compares how the policy and a frozen reference model score each response, then adjusts the policy so the preferred response becomes more likely and the rejected response becomes less likely. DPO's key insight is that it can learn directly from human preference data without

> DPO still depends on high-quality human preference data and a frozen reference model during training. What it removes is the separate reward model and the RL loop, resulting in a simpler training pipeline.
> 
> DPO is therefore a good choice when you want a simpler stack, have offline preference data already, or lack the RL expertise to manage PPO. Plus, it slots cleanly into a standard fine-tuning workflow.
> 
> For a closer look, explore how DPO works.
> 
> ## When to use DPO vs. RLHF [...] ### Stability
> 
> DPO is typically easier to stabilize because it behaves much like supervised fine-tuning (SFT), while RLHF inherits the challenges of RL. Proximal policy optimization (PPO), the algorithm most RLHF setups use, is sensitive to its hyperparameters, and reward models can sometimes be exploited by the policy in ways that are hard to detect. [...] Direct preference optimization (DPO) is a method for aligning a language model to human preferences without training a separate reward model or running reinforcement learning (RL). It takes pairs of responses, one preferred and one rejected, and adjusts the model directly so the preferred response becomes more likely.
> 
> ## What is RLHF (Reinforcement Learning From Human Feedback)?

Label:
