# What is rotary position embedding (RoPE), and why do many LLMs use it?

Position embeddings serve as a critical backbone for modern Transformers, evolving from early sinusoidal vectors in 2017 to current methods including rotary, bias-based, and Fourier encodings [1]. RoPE, or rotary position embeddings, encodes position by rotating query and key vectors inside self-attention [2]. Unlike learned absolute positional embeddings, which add a fixed vector for every position to the token embedding before the first transformer block, RoPE gives the query-key interaction a useful relative-position structure without a fixed learned position table [2]. This approach allows RoPE to evaluate position indices beyond those used during training, although this capability alone does not guarantee that the model will work well at longer lengths [2]. The move from GPT-2-style absolute embeddings to RoPE represents a change in how attention represents position by supplying relative-offset structure without a learned position table [2]. RoPE supplies this relative-offset structure and is easier to adapt to new context lengths compared to methods relying on a learned position table [2]. Actual extrapolation performance still depends on frequencies, training lengths, scaling method, and evaluation task rather than just the ability to handle new indices [2].

In terms of implementation mechanics, RoPE multiplies pairs of features in queries and keys by position-dependent rotations so that dot products depend on relative distance [4]. Values do not participate in the dot product that determines attention scores, so they are not rotated to preserve the content's representation independent of its position [5]. The original method was introduced in the RoFormer paper [2]. Modern implementations often use split-half pairing versus interleaved pairing, with split-half being the modern default [4]. Head dimensions are sometimes split into a leading non-rotary segment and a trailing rotary segment, where the rotary segment undergoes rotation while the non-rotary segment passes through scaled [6]. For example, the head dim D is split into a leading no-PE segment of size D − rope_dim and a trailing ROPE segment of size rope_dim [6].

From an optimization perspective, RoPE is a first-class backend operation within NVIDIA cuDNN rather than an SDPA attribute [6]. The backend op-graph contains operations like RoPE(Q), RoPE(K), and SDPA(Q', K', V) run as a single execution unit via pattern matching [6]. The kernel takes raw freqs (angles) instead of pre-computed cos+sin values [6]. It computes sincosf(freqs) once per position into shared memory, amortized across heads [6]. One tensor is used instead of two, matching conventions where RotaryEmbedding already caches raw angles [6].

While standard RoPE relies on static, input-independent sinusoidal frequency patterns, newer proposals like CARoPE aim to address limitations regarding context-sensitive relationships [8]. CARoPE is a novel generalization of RoPE that dynamically generates head-specific frequency patterns conditioned on token embeddings [8]. This design introduces token- and context-sensitive positional representations while preserving RoPE efficiency and architectural simplicity [8]. In CARoPE, input-dependent phase shifts are computed using a bounded transformation of token embeddings and integrated into the rotary mechanism across attention heads [8]. Experimental results show that CARoPE consistently outperforms RoPE and other common positional encoding baselines on specific datasets [8]. Other variations include partial RoPE, which rotates only a subset of head dimensions to save small table memory, and NoPE layers, which rely on causal masks without explicit encoding [4]. Some approaches also utilize learned relative bias added to attention logits as a different inductive bias for long gaps [4].

## Sources

[1] Inside RoPE: Rotary Magic into Position Embeddings - LearnOpenCV  
    https://learnopencv.com/rope-position-embeddings/
[2] Rotary Positional Embeddings (RoPE) | Sebastian Raschka, PhD  
    https://sebastianraschka.com/llms-from-scratch/ch04/10_rope/
[3] RoPE, Clearly Explained | Towards Data Science  
    https://towardsdatascience.com/rope-clearly-explained/
[4] RoPE vs NoPE: Modern LLM Position Encoding (2026) - explainx.ai  
    https://explainx.ai/blog/rope-positional-embeddings-modern-llms-raschka-guide-2026
[5] In rotary positional embeddings (RoPE), why do we not rotate the values as well?  
    http://127.0.0.1:8090/content/datascience.stackexchange.com_en_all_2026-10/questions/124224/in-rotary-positional-embeddings-rope-why-do-we-not-rotate-the-values-as-well
[6] RoPE (Rotary Position Embedding) — NVIDIA cuDNN  
    https://docs.nvidia.com/deeplearning/cudnn/latest/operations/RoPE.html
[7] RoPE (Rotary Position Embedding)  
    https://docs.nvidia.com/cudnn/operations/RoPE
[8] [2507.23083] Context-aware Rotary Position Embedding  
    https://arxiv.org/abs/2507.23083
