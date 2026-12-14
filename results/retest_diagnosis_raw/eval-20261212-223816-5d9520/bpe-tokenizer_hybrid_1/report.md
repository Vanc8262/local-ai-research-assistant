# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) builds the vocabulary of a tokenizer for language models through an iterative training process that acts as a greedy compressor [4, 13]. Rather than using optimizers or gradients, the algorithm learns a sequence of merge rules to construct subwords and words from a foundational base vocabulary [4, 18].

The step-by-step process of building the vocabulary involves:

1. **Initialization:** The training process begins with a base vocabulary [1, 3, 7]. In modern byte-level BPE implementations (such as those used by GPT-2 and major subsequent language models), this initial vocabulary consists of all 256 possible raw UTF-8 byte values [8, 20]. In other simplified conceptual or character-level descriptions, it may start with the unique individual characters and symbols present in the training corpus, often alongside special word-end markers (like `</w>`) to prevent merges from crossing word boundaries [3, 16, 17].
2. **Corpus Representation and Pre-tokenization:** The training text corpus is preprocessed, often split using regular expressions on whitespace and punctuation so that merges never cross word boundaries [2]. Each word or document in the corpus is represented as a sequence of these base symbols or byte IDs [8, 16].
3. **Counting Adjacent Pairs:** The algorithm scans the entire corpus to tally the frequency of every adjacent pair of symbols, weighted by how often each word or sequence occurs [3, 8].
4. **Selecting and Merging the Winner:** BPE identifies the single most frequent adjacent pair in the corpus [2, 3]. It greedily selects the pair whose fusion compresses the corpus the most (i.e., eliminates the highest number of individual token representations) [4, 13].
5. **Updating the Vocabulary and Corpus:** The winning pair is merged to create a brand-new, single token (such as combining `"l"` + `"o"` into `"lo"`, or `"low"` + `"er"` into `"lower"`), which is then added to the vocabulary [1, 2, 4]. Every occurrence of that pair in the corpus text is replaced with the new token ID [1, 2, 6].
6. **Recording Merge Rules:** Each newly learned merge operation and its resulting token is recorded in an ordered list or lookup table (often saved in a merges file) [4, 5, 6].
7. **Repetition:** Steps 3 through 6 are repeated iteratively—recounting pairs, finding the most frequent ones, and adding new tokens—until the vocabulary reaches a pre-defined hyperparameter target size (`vocab_size`) or no more frequent pairs remain [3, 6, 9].

Through this iterative accumulation of frequent pairs, BPE automatically discovers common morphological patterns, roots, prefixes, and suffixes (such as `ing`, `est`, or `ly`) as well as frequent full words, striking a balance between character-level and word-level representations [15, 22].

## Sources

[1] Byte-Pair Encoding tokenization · Hugging Face  
    https://huggingface.co/learn/llm-course/en/chapter6/5
[2] How LLM Tokenization Works: Byte-Pair Encoding | AI/TLDR  
    https://ai-tldr.dev/learn/llm-fundamentals/tokens-and-tokenization/how-tokenization-works
[3] BPE Tokenization: How LLMs Split Text into Tokens | Faculty of Information Technology  
    https://fit.neu.edu.vn/en/post/bpe-tokenization-how-large-language-models-split-text-into-tokens
[4] Byte-Pair Encoding — Llms · Fermi  
    https://fermi.ai/wiki/byte-pair-encoding
[5] GitHub - moralesangel/BPE-tokenizer: A clean, educational implementation of the Byte Pair Encoding algorithm used in modern language models like GPT. · GitHub  
    https://github.com/moralesangel/BPE-tokenizer
[6] BPE Tokenizer From Scratch | Sebastian Raschka, PhD  
    http://sebastianraschka.com/blog/2025/bpe-from-scratch.html
[7] GitHub - EvanDamron/Byte-Pair-Encoding: From scratch implementation of byte pair encoding tokenizer with detailed evaluation. · GitHub  
    https://github.com/EvanDamron/Byte-Pair-Encoding
[8] Implement a minimal trainable byte-pair encoding…  
    https://www.machinoai.in/concepts/forward-deployed-engineering/implement-a-minimal-trainable-byte-pair-encoding-tokenizer-learn-merges-then-encode-and-decode
[9] What Is BPE (Byte Pair Encoding)? How Tokenizers Actually Work (2026)  
    https://www.buildfastwithai.com/blogs/what-is-bpe-byte-pair-encoding-how-tokenizers-actually-work-2026
[10] BPE Tokenizer From Scratch | Sebastian Raschka, PhD  
    https://sebastianraschka.com/blog/2025/bpe-from-scratch.html
[11] GitHub - clabrugere/byte-pair-encoding: Byte pair encoding tokenizer as used in some large language models. · GitHub  
    https://github.com/clabrugere/byte-pair-encoding
[12] Byte-Pair Encoding in NLP  
    https://www.numberanalytics.com/blog/byte-pair-encoding-nlp-guide
[13] Byte-Pair Encoding (BPE) Tokenizers, Explained by Hand | MLQ.ai  
    https://mlq.ai/academy/transformers-and-llms-in-depth/byte-pair-encoding-tokenizers
[14] Medium  
    https://medium.com/@charmainemahachi/byte-pair-encoding-the-algorithm-behind-gpts-tokenization-2b591edc0cae
[15] Byte Pair Encoding (BPE): the tokenizer that made GPTs practical | Learn Code Camp  
    https://learncodecamp.net/bpe
[16] Byte pair encoding: The secret sauce of modern NLP tokenization  
    https://datasciencedojo.com/blog/byte-pair-encoding
[17] Byte-pair encoding | Machine Translate  
    https://machinetranslate.org/byte-pair-encoding
[18] Medium  
    https://medium.com/@oduguwadamilola40/byte-pair-encoding-the-tokenization-algorithm-powering-large-language-models-5055fbdc0153
[19] Medium  
    https://medium.com/@adarshpritam/build-a-byte-pair-encoding-bpe-tokenizer-from-scratch-in-python-0dc32c6410f7
[20] What Is BPE (Byte Pair Encoding)? How Tokenizers Actually Work (2026)  
    https://www.buildfastwithai.com/blogs/what-is-bpe-byte-pair-encoding-how-tokenizers-actually-work-2026
[21] GitHub - clabrugere/byte-pair-encoding: Byte pair encoding tokenizer as used in some large language models. · GitHub  
    https://github.com/clabrugere/byte-pair-encoding
[22] Byte pair encoding - Learn AI  
    https://ai.miraheze.org/wiki/Byte_pair_encoding
[23] Understanding Byte Pair Encoding (BPE) in Large Language Models  
    https://vizuara.substack.com/p/understanding-byte-pair-encoding
