# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) builds the vocabulary of a tokenizer for language models in a bottom-up, iterative fashion, starting from a small base set of symbols and progressively growing the vocabulary through a greedy merge process [1, 4, 9].

The step-by-step process of how BPE builds its vocabulary includes:

1. **Defining the Base Vocabulary (Starting Units):**
   - Traditionally, BPE starts with individual characters or subword units [1, 9].
   - However, most modern language model tokenizers use **Byte-level BPE (BBPE)**, which initializes the base vocabulary with the 256 possible byte values of UTF-8 text [1, 11]. Starting from raw bytes ensures that every possible input string can be represented, eliminating out-of-vocabulary tokens because any unknown or rare word can always fall back to its constituent bytes [1, 9, 11].

2. **Frequency Counting:**
   - The algorithm scans the training corpus to count the co-occurrence frequency of every adjacent pair of symbols, typically weighting each pair by how often the containing words or chunks appear in the text [1, 2, 4].

3. **Greedy Merging:**
   - BPE identifies the adjacent symbol pair that appears *most frequently* across the corpus and greedily merges them into a single, new composite symbol (token) [1, 2, 4, 8].
   - This new symbol is added to the vocabulary, and its merge rule is recorded [1].

4. **Iterative Repetition:**
   - The algorithm replaces instances of the merged pair across the corpus, recounts the frequencies of the new adjacent pairs, and repeats the process [1, 2, 4, 10].
   - Each loop typically adds exactly one new token to the vocabulary (making the final vocabulary size equal to the starting alphabet plus the total number of merges, plus any special tokens) [2, 17].

5. **Termination:**
   - The iterative process continues until the vocabulary reaches a predetermined target size (often ranging between 30,000 and 200,000 entries) or a specific merge count threshold is met [1, 8, 12].

**Result of the Process:**
Through this iterative frequency-based merging, common words, frequent subwords (like "ing" or "the"), and common letter combinations naturally collapse into single, efficient tokens [1, 3, 13]. Meanwhile, rare words, names, and typos are systematically split into smaller, reusable pieces that still exist within the vocabulary [1, 3].

## Sources

[1] What is byte pair encoding? | Exabase glossary  
    https://exabase.io/glossary/byte-pair-encoding
[2] Byte Pair Encoding (BPE): How LLM Tokenizers Work, Step by Step | MLQ.ai  
    https://mlq.ai/glossary/byte-pair-encoding
[3] Byte Pair Encoding: How Tokenizers Learn Words - TechCompare  
    https://www.techcompare.app/glossary/byte-pair-encoding
[4] BPE & Modern Subword Tokenization | LLMs Blog  
    https://www.llms.blog/posts/byte-pair-encoding-bpe-mathematical-foundations-merge-table-dynamics-byte-level-fallbacks-and-vocabulary-compression-in-large-language-models
[5] Medium  
    https://medium.com/@charmainemahachi/byte-pair-encoding-the-algorithm-behind-gpts-tokenization-2b591edc0cae
[6] Tokenization and byte pair encoding  
    https://sebastianraschka.com/faq/docs/tokenization-bpe.html
[7] Byte Pair Encoding (BPE): How LLM Tokenizers Work, Step by Step | MLQ.ai  
    https://mlq.ai/glossary/byte-pair-encoding
[8] Analysis of Tokenizer Technology for Large Models - Oreate AI Blog  
    https://www.oreateai.com/blog/analysis-of-tokenizer-technology-for-large-models/178734bd61347664c9b746c940b4ea1c
[9] How Do Large Language Models Turn Text Into Tokens? Subword Tokenization and Byte-Level BPE Explained | EffectStory  
    https://effectstory.com/en/articles/how-llms-tokenize-text-subword-bpe
[10] Byte-Pair Encoding Explained: The Algorithm Powering Modern LLM Tokenization - Philip Müller  
    https://philipmueller.dev/2026/03/08/tokenization-bpe-tokenizers.html
[11] What Is BPE (Byte Pair Encoding)? How Tokenizers Actually Work (2026)  
    https://buildfastwithai.com/blogs/what-is-bpe-byte-pair-encoding-how-tokenizers-actually-work-2026
[12] GitHub - clabrugere/byte-pair-encoding: Byte pair encoding tokenizer as used in some large language models. · GitHub  
    https://github.com/clabrugere/byte-pair-encoding
[13] A Hands-On Guide: Let's Build the GPT Tokenizer and Understand Tokenization in LLMs  
    https://www.linkedin.com/pulse/hands-on-guide-lets-build-gpt-tokenizer-understand-llms-modley-essex-xb3hf
[14] Byte by Byte:Optimizing tokenization for large language models | Benjamin Arnav  
    https://benarnav.github.io/posts/bytephase
[15] Byte-Pair Encoding in NLP  
    https://www.numberanalytics.com/blog/byte-pair-encoding-nlp-guide
[16] 🚀 Understanding Tokenization & Byte Pair Encoding (BPE): The Building Blocks of Modern Language Models  
    https://www.linkedin.com/pulse/understanding-tokenization-byte-pair-encoding-bpe-building-kumar-cviac
[17] Byte-Pair Encoding (BPE) Tokenizers, Explained by Hand | MLQ.ai  
    https://mlq.ai/academy/transformers-and-llms-in-depth/byte-pair-encoding-tokenizers
[19] What Is BPE (Byte Pair Encoding)? How Tokenizers Actually Work (2026)  
    https://www.buildfastwithai.com/blogs/what-is-bpe-byte-pair-encoding-how-tokenizers-actually-work-2026
