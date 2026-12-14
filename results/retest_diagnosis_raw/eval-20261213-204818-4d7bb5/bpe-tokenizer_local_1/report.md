# How does byte-pair encoding build the vocabulary of a tokenizer for language models?

Byte-Pair Encoding (BPE) builds a vocabulary of subwords through an iterative process where high-frequency pairs of bytes or tokens are replaced by new symbols not present in the initial dataset [8]. This modified version shifts focus from maximal text compression to encoding plaintext into natural numbers known as tokens, which match varying amounts of source text [8]. All unique tokens found in a corpus are listed in a token vocabulary, which may also include special tokens relative to the use case [8]. The original algorithm replaces the highest-frequency pair of bytes with a new byte, requiring a lookup table to rebuild the initial dataset [8].

In contrast to this, WordPiece does not choose the most frequent symbol pair but selects the one that maximizes the likelihood of the training data once added to the vocabulary [5]. BPE appears to be a greedy algorithm at face value, but the underlying optimization problem it seeks to solve has not yet been laid down [2]. Via submodular functions, the iterative greedy version of BPE is proven to be an approximation of an optimal merge sequence [2]. Empirically, the lower bound of this approximation is approximately 0.37 [2].

For text-to-SQL generation, a novel stopping criterion prevents overfitting the BPE encoding to the training set due to small datasets [11]. Additionally, AST BPE uses the Abstract Syntax Tree of the SQL statement to guide BPE merges, producing encodings that generalize better [11]. In symbolic music, the BPE training process is highly dependent on instrumentation, and supertokens succeed in capturing abstract musical content [1]. For monophonic tunes, BPE enhances performance only within a specific range of BPE merges [1].

To address limitations in standard BPE, several modifications exist [3]. BoundlessBPE relaxes the pretoken boundary constraint, allowing the selective merging of two complete pretokens into a larger unit termed a superword [3]. Picky BPE carries out vocabulary refinement during tokenizer training to eliminate under-trained tokens and improve vocabulary efficiency without compromising text compression [4]. To handle growing text efficiently, exact incremental tokenizers keep the tokenization up to date so a long prompt does not need retokenization each time it grows [9]. An algorithm for incremental BPE processes each input byte in worst-case O(log^2 t) time, incrementally maintaining tokenization results for every prefix of the input text [10]. Finally, LLBPE represents the token sequence as an array-based linked list so that each merge reduces to a constant-time pointer update [6].

## Sources

[1] Analyzing Byte-Pair Encoding on Monophonic and Polyphonic Symbolic Music: A Focus on Musical Phrase Segmentation  
    http://arxiv.org/abs/2410.01448v1
[2] A Formal Perspective on Byte-Pair Encoding  
    https://huggingface.co/papers/2306.16837
[3] Boundless Byte Pair Encoding: Breaking the Pre-tokenization Barrier  
    http://arxiv.org/abs/2504.00178
[4] BPE Gets Picky: Efficient Vocabulary Refinement During Tokenizer Training  
    https://huggingface.co/papers/2409.04599
[5] BPE vs WordPiece Tokenization - when to use / which?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/75304/bpe-vs-wordpiece-tokenization-when-to-use-which
[6] LLBPE: Linked-List Based GPU-Parallel BPE Tokenizer  
    http://arxiv.org/abs/2610.04951v1
[7] From Bytes to Ideas: Language Modeling with Autoregressive U-Nets  
    https://huggingface.co/papers/2506.14761
[8] Byte-pair encoding  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Byte-pair_encoding
[9] Component-Weighted Centroid Search for Exact Incremental BPE  
    http://arxiv.org/abs/2609.40016v2
[10] Incremental BPE Tokenization  
    https://huggingface.co/papers/2605.30813
[11] Byte-Pair Encoding for Text-to-SQL Generation | Papers With Code  
    https://paperswithcode.com/paper/byte-pair-encoding-for-text-to-sql-generation
[12] LZ77 and LZ78  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/LZ77_and_LZ78
[13] Can Identifier Splitting Improve Open-Vocabulary Language Model of Code?  
    https://huggingface.co/papers/2201.01988
