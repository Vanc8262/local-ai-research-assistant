# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) is an algorithm employed to build a vocabulary of subwords [1]. BPE is utilized to create a token dictionary of a prescribed size [5]. The process involves BPE iteratively merging the most frequent token pair found in the text corpus while keeping all tokens that have already been merged in the vocabulary [7]. Because the original BPE algorithm iteratively merges the most frequent token pair in the text corpus, it inadvertently introduces a frequency imbalance for tokens in the text corpus [7]. Furthermore, BPE can be adapted for text-to-SQL generation by using AST BPE, which guides the BPE merges using the Abstract Syntax Tree (AST) of the SQL statement to produce encodings that generalize better [8].

## Sources

[1] Analyzing Byte-Pair Encoding on Monophonic and Polyphonic Symbolic Music: A Focus on Musical Phrase Segmentation  
    http://arxiv.org/abs/2410.01448v1
[2] BPE vs WordPiece Tokenization - when to use / which?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/75304/bpe-vs-wordpiece-tokenization-when-to-use-which
[3] Formalizing BPE Tokenization  
    http://arxiv.org/abs/2309.08715v1
[4] Rethinking Tokenization for Rich Morphology: The Dominance of Unigram over BPE and Morphological Alignment  
    http://arxiv.org/abs/2508.08424v3
[5] Theoretical Analysis of Byte-Pair Encoding  
    http://arxiv.org/abs/2411.08671v2
[6] A Formal Perspective on Byte-Pair Encoding  
    https://huggingface.co/papers/2306.16837
[7] Scaffold-BPE: Enhancing Byte Pair Encoding with Simple and Effective Scaffold Token Removal  
    https://huggingface.co/papers/2404.17808
[8] Byte-Pair Encoding for Text-to-SQL Generation  
    https://huggingface.co/papers/1910.08962
