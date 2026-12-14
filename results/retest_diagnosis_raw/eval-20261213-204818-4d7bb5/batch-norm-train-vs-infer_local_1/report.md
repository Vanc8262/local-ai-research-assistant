# What does batch normalization do to a neural network layer's inputs, and how does it behave differently at training time and at inference time?

This process enables larger gradient steps, yields faster convergence, and may help bypass sharp local minima [1]. Without batch normalization, large gradient updates can result in diverging loss and activations growing uncontrollably with network depth, which limits possible learning rates [1]. Batch normalization accelerates the training of deep models by centering and scaling activations within mini-batches [2]. The technique uses the distribution of the summed input to a neuron over a mini-batch of training cases to compute a mean and variance which are then used to normalize the summed input to that neuron on each training case [11].

At training time, batch normalization introduces dependence between mini-batch elements because it relies on mini-batch statistics [3]. In contrast, layer normalization performs exactly the same computation at training and test times, whereas batch normalization does not [11]. During inference (test time), batch normalization uses population statistics rather than mini-batch statistics, as the network has been trained and must use the normalization formula $\hat{x} = \frac{x - E[x]}{ \sqrt{Var[x] + \epsilon}}$ based on population estimates [6]. Statistics of NLP data across the batch dimension exhibit large fluctuations throughout training if batch normalization is naively implemented, leading to instability, which is why transformers often prefer layer normalization instead [7]. For spiking neural networks, a re-parameterization technique is proposed to fold the trained batch normalization into the firing threshold so that it will not introduce any extra time burden in the inference [10].

## Sources

[1] Understanding Batch Normalization  
    https://proceedings.neurips.cc/paper_files/paper/2018/hash/36072923bfc3cf47745d704feb489480-Abstract.html
[2] Decorrelated Batch Normalization  
    https://doi.org/10.1109/cvpr.2018.00089
[3] Filter Response Normalization Layer: Eliminating Batch Dependence in the Training of Deep Neural Networks  
    https://doi.org/10.1109/cvpr42600.2020.01125
[4] questions/tagged/batch-normalization_page=3  
    http://127.0.0.1:8090/content/ai.stackexchange.com_en_all_2026-10/questions/tagged/batch-normalization_page%3D3
[5] High-Performance Large-Scale Image Recognition Without Normalization  
    https://huggingface.co/papers/2102.06171
[6] Highest Voted 'batch-normalization' Questions  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/tagged/batch-normalization
[7] Why do transformers use layer norm instead of batch norm?  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/474440/why-do-transformers-use-layer-norm-instead-of-batch-norm
[8] Batch normalization: possible pros and cons in one task  
    http://127.0.0.1:8090/content/stats.stackexchange.com_en_all_2026-10/questions/327703/batch-normalization-possible-pros-and-cons-in-one-task
[9] LieBN: Batch Normalization over Lie Groups  
    http://arxiv.org/abs/2607.08783v3
[10] Membrane Potential Batch Normalization for Spiking Neural Networks  
    https://huggingface.co/papers/2308.08359
[11] Layer Normalization  
    https://huggingface.co/papers/1607.06450
