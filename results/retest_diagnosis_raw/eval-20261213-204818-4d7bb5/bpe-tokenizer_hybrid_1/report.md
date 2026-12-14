# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) is a subword tokenization algorithm used to build a fixed-size, manageable vocabulary for language models [1]. Originally a data-compression technique from 1994, BPE was adapted for neural machine translation and modern large language models (such as GPT-2, RoBERTa, and LLaMA) [1, 13].

The vocabulary construction process follows an iterative, bottom-up approach defined by the following steps:

1. **Initialization:** BPE training begins by processing a training corpus (often after normalization and pre-tokenization steps) [4, 8]. While classic BPE initializes the vocabulary with a set of all unique base characters or characters plus end-of-word markers [2, 8], modern byte-level BPE implementations initialize the base vocabulary with all 256 individual byte values (0–255), ensuring full coverage so that virtually any input or rare word can be represented without encountering unknown (`<UNK>`) tokens [13].
2. **Frequency Counting:** The tokenizer scans the training corpus to compute the co-occurrence frequencies of every adjacent pair of symbols (such as characters or bytes) [2, 13].
3. **Greedy Merging:** The algorithm selects the single most frequent adjacent symbol pair in the corpus and merges them into a brand-new, composite subword symbol [2, 8]. This new symbol is added to the vocabulary, and an ordered merge rule is recorded in a merge table [1, 2].
4. **Corpus Update:** All contiguous occurrences of the merged pair within the corpus representation are replaced with the new composite symbol, and pair-frequency counts are updated accordingly [1, 2].
5. **Iteration and Termination:** Steps 2 through 4 are repeated iteratively—gradually building longer subwords from shorter pieces—until a stopping criterion is met [1, 4]. The most common stopping criterion is reaching a predefined target vocabulary size (or completing a set number of merge operations corresponding to `vocab_size - base_size`) [1, 6, 13].

The final output of BPE training consists of the saved vocabulary and an ordered list of merge rules (the merge table), which together form the trained tokenizer used during inference to encode and decode text [1, 15].

## Sources

[1] What Is Byte-Pair Encoding? BPE Explained  
    https://www.articsledge.com/post/byte-pair-encoding-bpe
[2] BPE & Modern Subword Tokenization | LLMs Blog  
    https://www.llms.blog/posts/byte-pair-encoding-bpe-mathematical-foundations-merge-table-dynamics-byte-level-fallbacks-and-vocabulary-compression-in-large-language-models
[3] BPE Tokenizer From Scratch | Sebastian Raschka, PhD  
    https://sebastianraschka.com/blog/2025/bpe-from-scratch.html
[4] Byte-Pair Encoding tokenization · Hugging Face  
    https://huggingface.co/learn/llm-course/en/chapter6/5
[5] Understanding Byte Pair Encoding (BPE) in Large Language Models  
    https://vizuara.substack.com/p/understanding-byte-pair-encoding
[6] Byte Pair Encoding: Subword Tokenization - Interactive  
    https://mbrenndoerfer.com/writing/byte-pair-encoding-subword-tokenization-guide
[7] Byte Pair Encoding Tokenizer | AndoLogs  
    https://blog.ando.ai/posts/bpe-tokenizer
[8] Byte Pair Encoding (BPE) Explained  
    https://apxml.com/courses/how-to-build-a-large-language-model/chapter-5-tokenization-large-vocabularies/byte-pair-encoding-bpe
[9] Byte-Pair Encoding tokenization · Hugging Face  
    https://huggingface.co/learn/llm-course/en/chapter6/5
[10] BPE Tokenizer From Scratch | Sebastian Raschka, PhD  
    https://sebastianraschka.com/blog/2025/bpe-from-scratch.html
[11] Decoding Text Like a Transformer: Mastering Byte-Pair Encoding (BPE) Tokenization - DEV Community  
    https://dev.to/mshojaei77/decoding-text-like-a-transformer-mastering-byte-pair-encoding-bpe-tokenization-8kh
[12] What Is BPE (Byte Pair Encoding)? How Tokenizers Actually Work (2026)  
    https://www.buildfastwithai.com/blogs/what-is-bpe-byte-pair-encoding-how-tokenizers-actually-work-2026
[13] Byte Pair Encoding from Scratch – Imad Dabbura  
    https://imaddabbura.github.io/posts/nlp/BPE-Tokenizer.html
[14] Byte pair encoding: The secret sauce of modern NLP tokenization  
    https://datasciencedojo.com/blog/byte-pair-encoding
[15] Subword Tokenization and Byte-Pair Encoding — Nlp Large Language Models · Fermi  
    https://fermi.ai/wiki/cs-nlp-subword-tokenization-bpe
[16] Byte-Pair Encoding in NLP  
    https://www.numberanalytics.com/blog/byte-pair-encoding-nlp-guide
[17] GitHub - clabrugere/byte-pair-encoding: Byte pair encoding tokenizer as used in some large language models. · GitHub  
    https://github.com/clabrugere/byte-pair-encoding
[18] Byte-Pair Encoding in LLMs: Tokenization & BPE Guide | LLMs Blog  
    https://www.llms.blog/posts/byte-pair-encoding-in-large-language-models-how-tokenizers-compress-text-shape-context-and-fail
