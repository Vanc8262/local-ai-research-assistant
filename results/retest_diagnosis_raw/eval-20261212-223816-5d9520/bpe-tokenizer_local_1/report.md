# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) is an algorithm utilized in Natural Language Processing to construct a vocabulary of subwords [1]. BPE is a popular algorithm for tokenizing data in NLP [2], [3]. Although BPE is used for tokenization, it was initially devised as a compression method [2], [3]. The algorithm appears to be a greedy algorithm [2], [3]. BPE and similar schemes split text once and build a static vocabulary [4], [5]. BPE can be formalized as a combinatorial optimization problem [2], [3].

## Sources

[1] Analyzing Byte-Pair Encoding on Monophonic and Polyphonic Symbolic Music: A Focus on Musical Phrase Segmentation  
    http://arxiv.org/abs/2410.01448v1
[2] A Formal Perspective on Byte-Pair Encoding  
    http://arxiv.org/abs/2306.16837v3
[3] A Formal Perspective on Byte-Pair Encoding  
    https://huggingface.co/papers/2306.16837
[4] From Bytes to Ideas: Language Modeling with Autoregressive U-Nets  
    https://huggingface.co/papers/2506.14761
[5] From Bytes to Ideas: Language Modeling with Autoregressive U-Nets  
    http://arxiv.org/abs/2506.14761v1
[6] BPE Stays on SCRIPT: Structured Encoding for Robust Multilingual Pretokenization  
    http://arxiv.org/abs/2505.24689
[7] tokenizers.bpe: Byte Pair Encoding Text Tokenization  
    https://doi.org/10.32614/cran.package.tokenizers.bpe
[8] Byte-Pair Encoding for Text-to-SQL Generation  
    http://arxiv.org/abs/1910.08962v2
