# How do mixture-of-experts language models decide which experts process each token?

Mixture-of-experts language models decide which experts process each token using a small classifier known as a gate. [1] In a standard sparsely-gated MoE layer, this gate computes a score for all parallel FFN modules upon each token. [1] Only the highest-scoring modules are activated. [1] The choice of gating function is often softmax. [7] Instead of performing a weighted sum of all the experts, hard MoE chooses only the highest ranked expert. [7] Some architectures, such as DeepSeek-V2, adopt variants that add shared experts which are always activated. [1] DeepSeek-V3 uses the sigmoid function to compute affinity scores and applies normalization among all selected affinity scores to produce gating values. [5] For routing, the system calculates token-to-expert affinity scores for all routed experts. [6] The set comprising the K highest scores among these affinity scores is selected for the t-th token. [6] Hierarchical MoE designs separate experts in early spatial layers from those in deeper semantic stages using first and second order gating functions. [7] The total prediction in such systems involves weighting functions applied at multiple levels to determine the final output. [7] Load balancing strategies ensure that the expert load on each sequence remains balanced to prevent routing collapse. [6] These mechanisms allow the model to divide the problem space into homogeneous regions where specific experts handle specific tokens. [1]

## Sources

[1] Mixture of experts - Wikipedia  
    https://en.wikipedia.org/wiki/Mixture_of_experts
[2] DeepSeek  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/DeepSeek
[3] [2507.11181] Mixture of Experts in Large Language Models  
    https://arxiv.org/abs/2507.11181
[4] Mixture of Experts in Large Language Models - arXiv.org  
    https://arxiv.org/html/2507.11181v2
[5] DeepSeek-V3 Technical Report - arXiv.org  
    https://arxiv.org/pdf/2412.19437v2
[6] DeepSeek-V3 Technical Report - arXiv.org  
    https://arxiv.org/html/2412.19437v2
[7] Mixture of experts  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Mixture_of_experts
[8] From how many experts does LLM training using a mixture of experts (MoE) start slowing down compared to training LLMs without MoE?  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/45392/from-how-many-experts-does-llm-training-using-a-mixture-of-experts-moe-start-s
