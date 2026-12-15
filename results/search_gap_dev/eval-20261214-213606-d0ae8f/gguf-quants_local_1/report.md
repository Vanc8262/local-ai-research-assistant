# What do the GGUF quantization types Q4_K_M, Q5_K_M and Q8_0 mean in llama.cpp, and how do they trade size against quality?

The suffix letter describes the mix of precision used across the model's layers, where M stands for Medium and S for Small [1]. The K designation signifies that the method uses a multi-block variable precision scheme known as K-quants, which applies different bit depths to different parts of the network rather than rounding every parameter equally [4]. Specifically, Q4_K_M keeps critical attention layers at higher precision while quantizing massive feed-forward network weights to 4 bits [4]. Similarly, Q5_K_M boosts critical layers to 6 bits while holding general weights at 5 bits [4]. In contrast, Q8_0 stores approximately 8.5 bits per weight, representing a near-lossless option [2].

These types trade file size against quality by altering how many bits are used to store each weight in the neural network [2]. Q4_K_M stores about 4.9 bits per weight, whereas Q5_K_M stores about 5.7 bits per weight, and Q8_0 stores about 8.5 bits per weight [3]. Consequently, Q8_0 results in a file size roughly 1.7 times larger than Q4_K_M for the same model [3]. For example, a Llama 3 8B model quantized as Q4_K_M is approximately 4.58 GiB, while the same model as Q8_0 is approximately 7.96 GiB [1]. The smaller file sizes generally allow for faster token generation because memory bandwidth often limits processing speed [1]. Measurements show that generation speeds scale roughly with the inverse of the file size, rising from about 29 tokens/s at F16 to 51 at Q8_0 and 72 at Q4_K_M on certain hardware [1]. However, prompt processing (prefill) is compute-bound, meaning differences between types in this phase are smaller and depend on backend efficiency [1].

While the jump from Q4_K_M to Q8_0 nearly doubles the size, the quality gain is often considered negligible for casual chat [3]. The step between Q4_K_M and Q5_K_M presents a common trade-off where Q5_K_M offers a small quality margin on tasks sensitive to precision, such as coding and math, but costs about 17% more memory [3]. If the extra memory does not leave comfortable headroom for context, Q4_K_M is preferred over Q5_K_M [3]. Quality drops off noticeably faster when going below Q4 (to Q3 or Q2), making those formats a last resort for fitting models into constrained memory [3]. I-quants like IQ4_XS use complex codebooks and may run slower on some CPU and older GPU paths compared to K-quants of similar size [1].

## Sources

[1] Ralpberry-Labs/llama-cpp-gguf-guide  
    https://github.com/Ralpberry-Labs/llama-cpp-gguf-guide
[2] GGUF Quantization: Q4_K_M vs Q5_K_M vs Q8, GGUF vs MLX - vdf.ai  
    https://vdf.ai/blog/gguf-quantization-levels/
[3] Quantization explained: Q4_K_M vs Q8_0 vs FP16  
    https://localmodel.run/guides/quantization
[4] GGUF Quantization Explained: Q4_K_M vs Q5_K_M vs Q8_0 (2026) · N…  
    https://nadhebe.com/guides/gguf-quantization-explained-q4-k-m-q5-k-m-q8-0/
[5] GGUF Quants Compared: Q4_K_M vs Q4_K_S vs IQ4_XS vs IQ4_NL  
    https://kaitchup.substack.com/p/choosing-a-gguf-model-k-quants-i
[6] GGUF Quants Compared: Q4_K_M vs Q4_K_S vs IQ4_XS vs IQ4_NL  
    https://kaitchup.substack.com/p/choosing-a-gguf-model-k-quants-i
[7] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
[8] GGUF  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/GGUF
