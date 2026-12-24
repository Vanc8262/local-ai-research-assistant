# How do mixture-of-experts language models decide which experts process each token?

Mixture-of-experts (MoE) models decide which experts process each token through a gating mechanism that combines individual expert responses [1]. In standard mixture of experts, the individual responses of the experts are non-linearly combined by means of a single gating network [1]. In hierarchical mixture of experts, the individual responses of the individual experts are non-linearly combined by means of several gating networks arranged in a hierarchical fashion [1]. Central to the success of MoE is an adaptive softmax gating mechanism which takes responsibility for determining the relevance of each expert to a given input and then dynamically assigning experts their respective weights [2]. These models provide a flexible framework for learning complex probabilistic input-output relationships by combining multiple expert models through an input-dependent gating mechanism [3]. Large language models (LLMs) with Mixture-of-Experts (MoE) architectures achieve impressive performance and efficiency by dynamically routing inputs to specialized subnetworks, known as experts [4]. In the original sparsely-gated MoE, only the top-k experts are queried, and their outputs are weighted-summed [13]. Instead of performing a weighted sum of all the experts, in hard MoE, only the highest ranked expert is chosen [12]. Generally speaking, routing is an assignment problem: How to assign tokens to experts, such that a variety of constraints are followed (such as throughput, load balancing, etc.)? [13]. There are typically three classes of routing algorithm: the experts choose the tokens ("expert choice") [13]. A review examines the Mixture-of-Experts (MoE) architecture in large language models, detailing its benefits, configurations, and challenges, and highlighting its potential for future advancements [8]. Recently, mixture of experts (MoE) has become a popular paradigm for achieving the trade-off between modal capacity and efficiency of multi-modal large language models (MLLMs) [9]. Different from previous efforts, we are dedicated to exploring the dynamic expert path in an already exist MLLM and show that a standard MLLM can be also a mixture of experts [9]. To approach this target, we propose a novel dynamic expert scheme for MLLMs, termed Routing Experts (RoE), which can achieve example-dependent optimal path routing without obvious structure tweaks [9]. Our pruning method is one-shot, requiring no retraining or weight updates [10]. A pivotal advancement in the progress of large language models (LLMs) is the emergence of the Mixture-of-Experts (MoE) LLMs [11]. Compared to traditional LLMs, MoE LLMs can achieve higher performance with fewer parameters, but it is still hard to deploy them due to their immense parameter sizes [11]. Different from previous weight pruning methods that rely on specifically designed hardware, this paper mainly aims to enhance the deployment efficiency of MoE LLMs by introducing plug-and-play expert-level sparsification techniques [11]. Continual Model Merging (CMM) sequentially integrates task-specific models into a unified architecture without intensive retraining [18]. However, existing CMM methods are hindered by a fundamental saturation-redundancy dilemma: backbone-centric approaches face parameter saturation and representation interference within fixed capacities, whereas Mixture-of-Experts (MoE) variants resort to indiscriminate expansion, incurring expert redundancy and a routing bottleneck reliant on additional data-driven optimization [18]. To resolve these challenges, we propose MADE-IT (Manifold-Aware Dynamic Expert Evolution and Implicit rouTing), an adaptive CMM method that orchestrates expert management and activation by grounding intrinsic expert representations in manifold geometry [18]. Furthermore, to bypass parameterized gating networks, we design a data-free and training-free implicit routing mechanism that activates experts via feature-subspace alignment [18]. Catastrophic forgetting (of old tasks) has been identified as a major issue in CL, as the model adapts to new tasks [19]. The Mixture-of-Experts (MoE) model has recently been shown to effectively mitigate catastrophic forgetting in CL, by employing a gating network to sparsify and distribute diverse tasks among multiple experts [19]. We establish the benefit of MoE over a single expert by proving that the MoE model can diversify its experts to specialize in different tasks, while its router learns to select the right expert for each task and balance the loads across all experts [19]. Our study further suggests an intriguing fact that the MoE in CL needs to terminate the update of the gating network after sufficient training rounds to attain system convergence, which is not needed in the existing MoE studies that do not consider the continual task arrival [19]. Adapting pre-trained vision models using parameter-efficient fine-tuning (PEFT) remains challenging, as it aims to achieve performance comparable to full fine-tuning using a minimal number of trainable parameters [20]. To this end, we propose ParaX, a new adapter-style method featuring a simple mixture-of-experts (MoE) architecture [20]. Specifically, we introduce shared expert centers, where each expert is a trainable parameter matrix [20]. During a feedforward pass, each ParaX module in the network dynamically generates weight matrices tailored for the current module via a simple dynamic parameter routing mechanism, which selectively aggregates parameter matrices in the corresponding expert center [20]. DeepSeekMoE 16B is a Mixture-of-Experts (MoE) language model with 16.4B parameters [24]. It employs an innovative MoE architecture, which involves two principal strategies: fine-grained expert segmentation and shared experts isolation [24].

## Sources

[1] Committee machine  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Committee_machine
[2] Convergence Rates for Softmax Gating Mixture of Experts  
    http://arxiv.org/abs/2503.03213v1
[3] On Bayesian Softmax-Gated Mixture-of-Experts Models  
    http://arxiv.org/abs/2604.20551v1
[4] Who Speaks for the Trigger? Dynamic Expert Routing in Backdoored Mixture-of-Experts Transformers  
    http://arxiv.org/abs/2510.13462v1
[5] RARE: Decoupling Representation Steering from Expert Routing in Mixture-of-Experts Language Models  
    https://huggingface.co/papers/2608.21236
[6] ExpertFlow: Efficient Mixture-of-Experts Inference via Predictive Expert Caching and Token Scheduling  
    http://arxiv.org/abs/2410.17954v2
[7] How to design Mixture of Experts where we want only one active model at a time?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/398427/how-to-design-mixture-of-experts-where-we-want-only-one-active-model-at-a-time
[8] Mixture of Experts in Large Language Models  
    https://huggingface.co/papers/2507.11181
[9] Routing Experts: Learning to Route Dynamic Experts in Multi-modal Large Language Models  
    http://arxiv.org/abs/2407.14093v3
[10] MoE-Pruner: Pruning Mixture-of-Experts Large Language Model using the Hints from Its Router  
    http://arxiv.org/abs/2410.12013
[11] Not All Experts are Equal: Efficient Expert Pruning and Skipping for Mixture-of-Experts Large Language Models  
    http://arxiv.org/abs/2402.14800v2
[12] Mixture of experts  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Mixture_of_experts
[13] Mixture of experts  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Mixture_of_experts
[14] A Survey on Mixture of Experts in Large Language Models  
    https://doi.org/10.1109/tkde.2025.3554028
[15] Highest Voted 'mixture-of-experts' Questions  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/tagged/mixture-of-experts
[16] Highest Voted 'mixture-of-experts' Questions  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/tagged/mixture-of-experts
[17] MoE-LPR: Multilingual Extension of Large Language Models Through Mixture-of-Experts with Language Priors Routing  
    https://doi.org/10.1609/aaai.v39i24.34805
[18] Towards Adaptive Continual Model Merging via Manifold-Aware Expert Evolution  
    https://huggingface.co/papers/2604.22464
[19] Theory on Mixture-of-Experts in Continual Learning  
    https://huggingface.co/papers/2406.16437
[20] Parameters as Experts: Adapting Vision Models with Dynamic Parameter Routing  
    https://proceedings.mlr.press/v306/lou26i.html
[21] Bove Path  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/Bove_Path
[22] TPEG  
    http://127.0.0.1:8090/content/wikipedia_en_all_nopic_2026-06/TPEG
[23] PKU-YuanGroup/MoE-LLaVA  
    https://github.com/PKU-YuanGroup/MoE-LLaVA
[24] deepseek-ai/DeepSeek-MoE  
    https://github.com/deepseek-ai/DeepSeek-MoE
