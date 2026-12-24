# How do mixture-of-experts language models decide which experts process each token?

In Mixture-of-Experts (MoE) language models, the process of deciding which experts process each token is handled by a cornerstone component known as a **router** (or gating network) [1, 2]. Routing is treated as an assignment problem—determining how to assign tokens to a subset of experts while adhering to specific constraints like throughput and load balancing [1].

Depending on the specific architecture and routing algorithm, models use different methods to make this decision:

* **Sparsely-Gated MoE and Top-k Routing:** In traditional sparsely-gated MoE layers (pioneered by Google Brain), a linear-softmax gating network computes a weighted sum of only the top-$k$ experts for a given query or token, rather than routing it through all available feedforward networks [1]. Similarly, models like Yuan 2.0-M32 utilize specialized router networks (such as an "Attention Router") to efficiently select a small subset of active experts—such as choosing only 2 out of 32 experts per token [4].
* **Hard MoE and Alternative Selection:** In hard MoE configurations, the system avoids weighted sums and instead assigns each data point or token exclusively to its highest-ranked expert (i.e., using a hard constraint where $\text{argmax}$ determines the selection) [1].
* **Expert Choice Routing:** Rather than having the router select experts for each token, alternative classes of routing algorithms allow the experts themselves to choose the tokens they want to process [1].
* For example, router rows act as expert proxies by computing their similarity to MoE inputs via dot-products [2]. Advanced training paradigms like Manifold Power Iteration (MPI) align these router rows with the principal singular directions of their associated experts to provide a more expressive and stable mathematical basis for activation decisions [2].

## Sources

[1] Mixture of experts  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Mixture_of_experts
[2] Redesign Mixture-of-Experts Routers with Manifold Power Iteration  
    https://huggingface.co/papers/2606.12397
[3] SJTU-DENG-Lab/AdaMoE  
    https://github.com/SJTU-DENG-Lab/AdaMoE
[4] Yuan 2.0-M32: Mixture of Experts with Attention Router  
    https://huggingface.co/papers/2405.17976
[5] RARE: Decoupling Representation Steering from Expert Routing in Mixture-of-Experts Language Models  
    https://huggingface.co/papers/2608.21236
[6] Not All Experts are Equal: Efficient Expert Pruning and Skipping for Mixture-of-Experts Large Language Models  
    http://arxiv.org/abs/2402.14800v2
[7] [2606.21428] Does Mixture-of-Experts Actually Help Inference on …  
    https://arxiv.org/abs/2606.21428
[8] [2608.06396] TEXAS: Task-Expert-Aware Supervision for Downstream…  
    http://arxiv.org/abs/2608.06396
